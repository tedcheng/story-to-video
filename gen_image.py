#!/usr/bin/env python3
"""Generate still images via fal.ai nano-banana-2.

Two modes:
  canonical <name>           — text-to-image (uses STYLE preamble + scene description from config)
  shot <shot_num> [<n>...]   — image-to-image edit (sends refs as image_urls)
  edit <name> --refs <p,p>   — generic image-to-image edit (specify refs explicitly)

Reads <project>-config.json from cwd to get:
  - style_preamble: shared prompt prefix
  - ref_dir, panel_dir: paths
  - canonical: dict of {name: scene_description}
  - shots: dict of {N: {slug, refs: [filenames], scene}}

Usage:
  FAL_AI_API_KEY=... python3 gen_image.py canonical A1-front
  FAL_AI_API_KEY=... python3 gen_image.py shot 1 2 3 4
"""
import argparse
import base64
import json
import os
import sys
import time
import urllib.request
import urllib.error


def load_config(path: str = None) -> dict:
    if path is None:
        for cand in ("config.json", *(f for f in os.listdir(".") if f.endswith("-config.json"))):
            if os.path.exists(cand):
                path = cand
                break
        if path is None:
            sys.exit("No config json found. Pass --config <path> or place a *-config.json in cwd.")
    with open(path) as f:
        return json.load(f)


def get_key() -> str:
    k = os.environ.get("FAL_AI_API_KEY") or os.environ.get("FAL_KEY")
    if not k:
        sys.exit("FAL_AI_API_KEY not set")
    return k


def to_data_uri(path: str) -> str:
    with open(path, "rb") as f:
        b = f.read()
    return "data:image/png;base64," + base64.b64encode(b).decode()


def post_t2i(prompt: str, key: str) -> str:
    payload = {
        "prompt": prompt,
        "aspect_ratio": "16:9",
        "resolution": "1K",
        "output_format": "png",
        "num_images": 1,
    }
    req = urllib.request.Request(
        "https://fal.run/fal-ai/nano-banana-2",
        data=json.dumps(payload).encode(),
        headers={"Authorization": f"Key {key}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read().decode())["images"][0]["url"]


def post_edit(prompt: str, ref_paths: list, key: str) -> str:
    payload = {
        "prompt": prompt,
        "image_urls": [to_data_uri(p) for p in ref_paths],
        "num_images": 1,
    }
    req = urllib.request.Request(
        "https://fal.run/fal-ai/nano-banana-2/edit",
        data=json.dumps(payload).encode(),
        headers={"Authorization": f"Key {key}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read().decode())["images"][0]["url"]


def download(url: str, path: str) -> int:
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=120) as r:
        data = r.read()
    with open(path, "wb") as f:
        f.write(data)
    return len(data)


def gen_canonical(cfg: dict, name: str, key: str):
    out_dir = cfg["ref_dir"]
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f"{name}.png")
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        print(f"[skip] {name} exists", file=sys.stderr)
        return
    scene = cfg["canonical"].get(name)
    if not scene:
        sys.exit(f"No canonical entry for '{name}' in config")
    prompt = cfg["style_preamble"] + "\n\nSCENE: " + scene
    print(f"[gen ] canonical {name}", file=sys.stderr)
    try:
        url = post_t2i(prompt, key)
    except urllib.error.HTTPError as e:
        print(f"  HTTP {e.code}: {e.read().decode()[:300]}", file=sys.stderr)
        return
    n = download(url, out)
    print(f"[ok  ] {name}  {n//1024}KB", file=sys.stderr)


def gen_shot(cfg: dict, shot_num: int, key: str):
    shot = cfg["shots"].get(str(shot_num))
    if not shot:
        print(f"[skip] no shot {shot_num} in config", file=sys.stderr)
        return
    out_dir = cfg["panel_dir"]
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f"{shot['slug']}.png")
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        print(f"[skip] {shot_num:02d} {shot['slug']} exists", file=sys.stderr)
        return
    ref_paths = [os.path.join(cfg["ref_dir"], r) for r in shot.get("refs", [])]
    for p in ref_paths:
        if not os.path.exists(p):
            print(f"[err ] {shot_num:02d} missing ref: {p}", file=sys.stderr)
            return
    discipline = cfg.get(
        "ref_discipline",
        "CRITICAL: Maintain the EXACT visual identity of any characters, environments, "
        "or objects shown in the provided reference images. Same face, same clothing, "
        "same body type for any characters; same landscape elements; same prop shapes. "
        "Do NOT redesign anything that appears in the references."
    )
    prompt = cfg["style_preamble"] + "\n\n" + discipline + "\n\nSCENE: " + shot["scene"]
    print(f"[gen ] {shot_num:02d} {shot['slug']}  refs={shot.get('refs', [])}", file=sys.stderr)
    try:
        url = post_edit(prompt, ref_paths, key) if ref_paths else post_t2i(prompt, key)
    except urllib.error.HTTPError as e:
        print(f"[err ] HTTP {e.code}: {e.read().decode()[:300]}", file=sys.stderr)
        return
    n = download(url, out)
    print(f"[ok  ] {shot_num:02d} {shot['slug']}.png  {n//1024}KB", file=sys.stderr)


def gen_edit(cfg: dict, name: str, ref_paths: list, prompt_extra: str, key: str):
    out = os.path.join(cfg["ref_dir"], f"{name}.png")
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        print(f"[skip] {name} exists", file=sys.stderr)
        return
    discipline = cfg.get(
        "ref_discipline",
        "Maintain EXACT visual identity of the character/object in the reference image."
    )
    prompt = cfg["style_preamble"] + "\n\n" + discipline + "\n\n" + prompt_extra
    print(f"[gen ] edit {name} refs={[os.path.basename(p) for p in ref_paths]}", file=sys.stderr)
    try:
        url = post_edit(prompt, ref_paths, key)
    except urllib.error.HTTPError as e:
        print(f"[err ] HTTP {e.code}: {e.read().decode()[:300]}", file=sys.stderr)
        return
    n = download(url, out)
    print(f"[ok  ] {name}  {n//1024}KB", file=sys.stderr)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", default=None)
    sub = p.add_subparsers(dest="cmd", required=True)

    s_can = sub.add_parser("canonical", help="text-to-image canonical reference")
    s_can.add_argument("name")

    s_shot = sub.add_parser("shot", help="image-to-image storyboard panel")
    s_shot.add_argument("nums", nargs="+", type=int)

    s_edit = sub.add_parser("edit", help="generic image-to-image edit")
    s_edit.add_argument("name")
    s_edit.add_argument("--refs", required=True, help="comma-separated paths in ref_dir")
    s_edit.add_argument("--prompt", required=True)

    args = p.parse_args()
    cfg = load_config(args.config)
    key = get_key()

    if args.cmd == "canonical":
        gen_canonical(cfg, args.name, key)
    elif args.cmd == "shot":
        for n in args.nums:
            gen_shot(cfg, n, key)
            time.sleep(1)
    elif args.cmd == "edit":
        ref_paths = [
            os.path.join(cfg["ref_dir"], r.strip()) for r in args.refs.split(",")
        ]
        gen_edit(cfg, args.name, ref_paths, args.prompt, key)


if __name__ == "__main__":
    main()
