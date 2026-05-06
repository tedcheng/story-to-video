# Story to Video

> Turn a one-line idea into a hand-painted animated short — with characters that stay consistent across every shot.

![Hero — sky launch from "The Broom and the Stag"](examples/broom-and-stag/storyboard-images/shot-06-sky-launch.png)

> *A frame from the included example: "The Broom and the Stag" — a 55-second Studio Ghibli-flavored Harry Potter side story, generated end-to-end in about 12 minutes for ~$15.*

A [Claude Code](https://claude.com/claude-code) skill that runs an end-to-end pipeline:

| Stage | What happens | Output |
|---|---|---|
| 1 | Lock the story | `storyline.md` — synopsis, characters, shot list |
| 2 | Build a **reference bible** | `reference-bible.md` + ~10–15 canonical character/env/prop PNGs |
| 3 | Storyboard with per-shot reference assignments | `storyboard.md` — table of "for shot N, edit these refs" |
| 4 | Generate static panels with [fal.ai nano-banana-2](https://fal.ai/models/fal-ai/nano-banana/edit) | one PNG per shot |
| 5 | Animate panels with [fal.ai Seedance 2.0](https://fal.ai/models/fal-ai/bytedance/seedance) | MP4 clips + final concatenated film |

The user approves at every gate — the skill never burns video credits without explicit confirmation on a small batch first.

---

## Why this exists

Image and video generators have a consistency problem: ask them to make the same character in 17 different shots and you'll get 17 different-looking people. The fix isn't a different model — it's a different *workflow*.

This skill enforces a discipline:

1. Generate one **canonical reference image** per character on a plain background. Lock it.
2. Derive other angles via image-to-image edits that pass the canonical as `image_urls`. Maintain the same face/hair/wardrobe.
3. For every storyboard panel, send the relevant character + environment + prop reference PNGs to nano-banana-2's `/edit` endpoint along with the scene prompt. The model paints a new scene but **preserves the visual identity** of everything you marked as canonical.

That's it. That's the secret. The rest of the skill is structure around making sure you don't skip steps and don't burn $30 on video before you know whether the look survives animation.

---

## What it produces

Here are the six storyboard panels generated for the example, **using the same witch and the same stag in every shot**:

| Shot 1 — Establishing | Shot 2 — Pursuit | Shot 3 — Discovery |
|---|---|---|
| ![](examples/broom-and-stag/storyboard-images/shot-01-establishing-highlands.png) | ![](examples/broom-and-stag/storyboard-images/shot-02-pursuit-heather.png) | ![](examples/broom-and-stag/storyboard-images/shot-03-discovery-clearing.png) |
| **Shot 4 — Eye Contact** | **Shot 5 — Release & Mount** | **Shot 6 — Sky Launch** |
| ![](examples/broom-and-stag/storyboard-images/shot-04-eye-contact.png) | ![](examples/broom-and-stag/storyboard-images/shot-05-release-mount.png) | ![](examples/broom-and-stag/storyboard-images/shot-06-sky-launch.png) |

The **reference bible** is what holds character identity across all six. Here's what locked the witch in place:

| Canonical (text-to-image) | Running pose (image edit) | Awe close-up (image edit) | Mounted on broom (image edit) |
|---|---|---|---|
| ![](examples/broom-and-stag/reference-images/A1-canonical.png) | ![](examples/broom-and-stag/reference-images/A1-running-3q.png) | ![](examples/broom-and-stag/reference-images/A1-face-awe.png) | ![](examples/broom-and-stag/reference-images/A1-mounted-profile.png) |

And the stag:

| Canonical | Bow (with broom in antlers) | Eye close-up | Galloping side |
|---|---|---|---|
| ![](examples/broom-and-stag/reference-images/B1-canonical.png) | ![](examples/broom-and-stag/reference-images/B1-bow.png) | ![](examples/broom-and-stag/reference-images/B1-eye-closeup.png) | ![](examples/broom-and-stag/reference-images/B1-galloping-side.png) |

The final assembled 55-second film is at [`examples/broom-and-stag/videos-480p/final-480p.mp4`](examples/broom-and-stag/videos-480p/final-480p.mp4).

---

## Quickstart

### Prerequisites

- A [fal.ai](https://fal.ai) API key with credits (this is the only paid dependency)
- Python 3.9+ (only stdlib + optional `imageio-ffmpeg` for the concat helper)
- `ffmpeg` for assembling clips into the final film. If your Homebrew ffmpeg is broken, the bundled `imageio-ffmpeg` works as a fallback (`pip install imageio-ffmpeg`)

### Install as a Claude Code skill

```bash
# Clone into your Claude Code skills directory
git clone https://github.com/tedcheng/story-to-video.git ~/.claude/skills/story-to-video

# Set your fal.ai key
export FAL_AI_API_KEY="..."

# In Claude Code, invoke:
#   /story-to-video <your story idea>
```

### Or run the scripts directly

```bash
# Make a project directory
mkdir -p ai-art/my-story && cd ai-art/my-story

# Copy the example config and edit prompts/shots
cp /path/to/skill/config.example.json config.json
$EDITOR config.json

# Generate the canonical character reference
python3 /path/to/skill/gen_image.py canonical A1-canonical

# Generate derived character angles (image-to-image edit)
python3 /path/to/skill/gen_image.py edit A1-running --refs A1-canonical.png \
    --prompt "Same character as the reference, mid-stride running pose..."

# Generate environments and storyboard panels
python3 /path/to/skill/gen_image.py canonical E1-establishing
python3 /path/to/skill/gen_image.py shot 1 2 3 4 5 6

# Animate (~10s per shot, ~$0.14/sec at 480p)
python3 /path/to/skill/gen_video.py 1 2 3 4 5 6

# Concat with audio
bash /path/to/skill/concat.sh final.mp4 shot-*.mp4
```

The scripts auto-detect `config.json` in the current directory.

---

## How it works (more detail)

### Stage 1 — Lock the story

Get a written spec the rest of the pipeline points back to: synopsis, character physical descriptions, environment list, props, and a shot list table (number, duration, content one-liner, beat). The shot list is the spine; if you don't lock it now you'll regret it during video gen.

### Stage 2 — The reference bible

For each major character: generate **one canonical text-to-image reference** on a plain rice-paper background. Get user approval. Then derive other angles (running, face close-up, mounted, etc.) as image-to-image edits that pass the canonical as a reference. Same pattern for the stag, environments, and props.

The skill includes a hardcoded "reference discipline" instruction it appends to every panel prompt:

> CRITICAL: Maintain the EXACT visual identity of any characters, environments, props, or atmosphere shown in the provided reference images. Same face, same hair, same wardrobe, same body type for any characters; same landscape elements; same prop shapes; same painted style. Do NOT redesign anything that appears in the references.

### Stage 3 — Storyboard with reference assignments

A markdown table where each row says "for shot N, generate using these reference filenames". The cheapest place to catch a missing or wrong reference is here, *before* you spend money generating panels.

### Stage 4 — Static panels

Run all panels in parallel batches (independent API calls). Each panel call: style preamble + reference discipline + scene prompt + the assigned reference PNGs as `image_urls`. ~30–90s per panel.

### Stage 5 — Video generation

**Always pilot one shot first** before committing the rest. Costs are real here (~$0.14/sec at 480p). The pilot validates that:
- The motion prompt produces sensible animation
- The painted style survives animation (some models 3D-ify watercolor)
- The audio safety filter doesn't trip on innocent scenes

After the pilot is approved, generate in small batches of 3–4 with cumulative concatenated previews, and stop early if quality drops.

---

## Costs (rough, 480p standard)

| Length | Image gen | Video gen | Total |
|---|---|---|---|
| **30s short — recommended starter** | ~$0.20 | $4.20 | **~$5** |
| 60s pilot (broom-and-stag was here) | ~$0.30 | $8.40 | ~$10 |
| 2 min vignette | ~$0.60 | $17 | ~$20 |
| 3 min film (~17 shots) | ~$0.85 | $30 | ~$31 |
| With ~30% retry waste | × 1.3 | × 1.3 | × 1.3 |

**Default to the 30s short on first runs.** Most regret comes from committing to a long film before validating the style: if the painted look 3D-ifies under animation, you find out after $5 instead of after $30.

The included `broom-and-stag` example came in at ~$15 (audio mid-run flip caused a partial regen — see the project's own commit history for the full story).

---

## Pitfalls and how to mitigate

| Pitfall | Fix |
|---|---|
| **Audio safety filter (HTTP 422)** — Seedance auto-generated audio sometimes triggers ByteDance's safety check on innocuous scenes (mist, footsteps). | Default `generate_audio: true`. Retry the offending shot once; if still failing, set `false` for that shot only. |
| **Stuck IN_PROGRESS for >10 min on 10s clips** — fal queue occasionally hangs. | Poll timeout is 10 min by default. Cancel via `python3 gen_video.py cancel <request_id>` and retry. |
| **480p is plenty for review** — uses ~50% the cost of 720p, ~20% of 1080p. | Always preview at 480p; only re-render to 720p/1080p when the cut is locked. |
| **Don't skip the reference bible** — without canonical anchors, every panel will drift. | Every multi-shot project should generate canonical refs before any panels. |
| **Don't audio-generate if the storyboard already specs music/SFX** — Seedance audio will conflict with your planned soundtrack. | Set `generate_audio: false` per project when audio is being composed separately. |

---

## Repository layout

```
story-to-video/
├── SKILL.md                    Claude Code skill definition + workflow guidance
├── gen_image.py                fal.ai nano-banana-2 wrapper (text + edit modes)
├── gen_video.py                fal.ai Seedance 2.0 wrapper (queue submit + poll)
├── concat.sh                   ffmpeg concat-filter helper
├── config.example.json         schema for per-project configs
└── examples/broom-and-stag/    full reference run (story → bible → panels → film)
```

Each project the skill creates lives in its own subdirectory and is self-contained — config, refs, panels, and videos all sit beside the markdown specs.

---

## Project conventions (when running the skill)

- **One subdirectory per project**, named after a slug from the story (e.g. `broom-and-stag`, `yufu`, `alien-trailer`).
- Keep all artifacts together: storyline, reference bible, storyboard, config, ref-images, storyboard-images, videos-480p.
- Always run the gen scripts from inside the project directory — they auto-detect `config.json` in cwd, and `ref_dir` / `panel_dir` / `video_dir` are resolved relative to cwd.
- Markdown image links are relative to the project directory so docs render correctly when opened directly or moved as a unit.

See [SKILL.md](SKILL.md) for the full workflow guidance — including how to brief Claude on the gate-by-gate approval pattern.

---

## Credits

- [nano-banana-2](https://fal.ai/models/fal-ai/nano-banana/edit) — Google DeepMind's image edit model, hosted via fal.ai. The `image_urls` reference passing is what makes character consistency possible.
- [Seedance 2.0](https://fal.ai/models/fal-ai/bytedance/seedance) — ByteDance's image-to-video model.
- Inspired by classical pre-production: storyboards, reference sheets, "model packs" — the techniques human animators have used for decades to keep large teams visually coherent.

Built as a [Claude Code skill](https://docs.claude.com/en/docs/claude-code/skills) but the scripts are ordinary Python and runnable on their own.

---

## License

MIT — see [LICENSE](LICENSE).
