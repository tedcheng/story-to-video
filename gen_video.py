#!/usr/bin/env python3
"""Generate video clips from storyboard panels via fal.ai Seedance 2.0 image-to-video.

Reads <project>-config.json from cwd to get:
  - panel_dir: where storyboard PNGs live
  - video_dir: where MP4s should be saved
  - resolution: "480p" / "720p" / "1080p" (default 480p)
  - aspect_ratio: "16:9" (default)
  - generate_audio: bool (default true; turn off if Seedance audio triggers 422 content-policy or conflicts with planned soundtrack)
  - shots_video: dict of {N: {slug, duration_seconds, motion_prompt}}
  - style_tail: short style reminder to append to motion prompt

Usage:
  FAL_AI_API_KEY=... python3 gen_video.py 1 2 3
  FAL_AI_API_KEY=... python3 gen_video.py cancel <request_id>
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
            sys.exit("No config json found.")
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


def submit(prompt: str, image_path: str, duration: int, key: str,
           resolution: str = "480p", aspect: str = "16:9",
           generate_audio: bool = True) -> str:
    payload = {
        "prompt": prompt,
        "image_url": to_data_uri(image_path),
        "resolution": resolution,
        "aspect_ratio": aspect,
        "duration": str(duration),
        "generate_audio": generate_audio,
    }
    req = urllib.request.Request(
        "https://queue.fal.run/bytedance/seedance-2.0/image-to-video",
        data=json.dumps(payload).encode(),
        headers={"Authorization": f"Key {key}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode())["request_id"]


def poll(request_id: str, key: str, timeout: int = 900) -> dict:
    """Poll until COMPLETED or FAILED. Returns final result dict on success."""
    base = "https://queue.fal.run/bytedance/seedance-2.0"
    deadline = time.time() + timeout
    while time.time() < deadline:
        req = urllib.request.Request(
            f"{base}/requests/{request_id}/status",
            headers={"Authorization": f"Key {key}"},
        )
        with urllib.request.urlopen(req, timeout=30) as r:
            s = json.loads(r.read().decode())
        status = s.get("status", "")
        print(f"  status: {status}", file=sys.stderr)
        if status == "COMPLETED":
            req = urllib.request.Request(
                f"{base}/requests/{request_id}",
                headers={"Authorization": f"Key {key}"},
            )
            with urllib.request.urlopen(req, timeout=60) as r:
                body = r.read().decode()
            return json.loads(body)
        if status in ("FAILED", "ERROR"):
            raise RuntimeError(f"job failed: {s}")
        time.sleep(10)
    raise RuntimeError(f"poll timeout for {request_id}")


def cancel(request_id: str, key: str):
    req = urllib.request.Request(
        f"https://queue.fal.run/bytedance/seedance-2.0/requests/{request_id}/cancel",
        headers={"Authorization": f"Key {key}"},
        method="PUT",
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        print(r.read().decode())


def download(url: str, path: str) -> int:
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=300) as r:
        data = r.read()
    with open(path, "wb") as f:
        f.write(data)
    return len(data)


def gen(cfg: dict, shot_num: int, key: str):
    shots = cfg.get("shots_video") or cfg.get("shots", {})
    shot = shots.get(str(shot_num))
    if not shot:
        print(f"[skip] no shot {shot_num} in config", file=sys.stderr)
        return
    out_dir = cfg.get("video_dir", "videos-480p")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f"{shot['slug']}.mp4")
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        print(f"[skip] {shot_num:02d} {shot['slug']}.mp4 exists", file=sys.stderr)
        return
    panel = os.path.join(cfg["panel_dir"], f"{shot['slug']}.png")
    if not os.path.exists(panel):
        print(f"[err ] panel missing: {panel}", file=sys.stderr)
        return
    duration = shot.get("duration_seconds", 8)
    motion = shot["motion_prompt"]
    style_tail = cfg.get("style_tail", "")
    prompt = motion + (" " + style_tail if style_tail else "")

    resolution = cfg.get("resolution", "480p")
    aspect = cfg.get("aspect_ratio", "16:9")
    audio = cfg.get("generate_audio", True)
    print(f"[gen ] {shot_num:02d} {shot['slug']}  {duration}s @{resolution}", file=sys.stderr)
    try:
        rid = submit(prompt, panel, duration, key, resolution, aspect, audio)
        print(f"  request_id: {rid}", file=sys.stderr)
        result = poll(rid, key)
    except urllib.error.HTTPError as e:
        body = e.read().decode()[:500]
        print(f"[err ] HTTP {e.code}: {body}", file=sys.stderr)
        if "content_policy_violation" in body and audio:
            print("  ↑ audio safety filter rejected output. Retry with generate_audio=False?", file=sys.stderr)
        return
    video_url = result.get("video", {}).get("url") or result.get("video_url")
    if not video_url:
        print(f"[err ] no video url in result: {result}", file=sys.stderr)
        return
    n = download(video_url, out)
    print(f"[ok  ] {shot_num:02d} {shot['slug']}.mp4  {n//1024}KB", file=sys.stderr)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", default=None)
    p.add_argument("nums_or_cmd", nargs="+",
                   help="shot numbers to generate, OR 'cancel <request_id>'")
    args = p.parse_args()

    key = get_key()

    if args.nums_or_cmd[0] == "cancel":
        for rid in args.nums_or_cmd[1:]:
            cancel(rid, key)
        return

    cfg = load_config(args.config)
    for n in args.nums_or_cmd:
        gen(cfg, int(n), key)


if __name__ == "__main__":
    main()
