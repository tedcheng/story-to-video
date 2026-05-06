---
name: story-to-video
description: >
  End-to-end pipeline that turns a rough story into an animated short. Locks story
  as a markdown spec, generates a reference bible (characters / environments / props)
  with user approval at each stage, writes a storyboard with per-shot reference
  assignments, generates static panels via fal.ai nano-banana-2 (with reference
  images for visual consistency), and finally generates video clips via fal.ai
  Seedance 2.0 in small reviewable batches. Designed to keep the user in the loop
  at every approval gate — never burns video credits without confirmation.
allowed-tools: Bash, Read, Write, Edit, AskUserQuestion, WebFetch, WebSearch
---

# Story to Video Pipeline

Turns a rough story into an animated short through five reviewable stages. The user approves each stage before the next begins. **Critical**: video generation is slow and expensive — never start it without explicit user OK on a small batch first.

## Prerequisites

- `FAL_AI_API_KEY` (fal.ai key) — ask the user to provide via `! export FAL_AI_API_KEY="..."` if not set. Note this **does not propagate** into Bash tool subshells; pass it inline (`FAL_AI_API_KEY="..." python3 ...`) or via `set -a; source ...`.
- `python3` (for fal.ai API calls; uses urllib only, no extra deps)
- `ffmpeg` for concat — if Homebrew ffmpeg is broken, fall back to bundled binary: `python3 -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"` (install via `pip3 install imageio-ffmpeg`)

## Output structure

**One subdirectory per project under a top-level `ai-art/` directory** — keep all
generated content (story, refs, panels, videos) together as a portable unit. Create
`ai-art/<project-name>/` at the start of Stage 1 and put everything inside it. The
project slug becomes the directory name; internal files drop the prefix:

```
ai-art/<project-name>/
  storyline.md              — locked story / character bios / shot list
  reference-bible.md        — reference image catalog + per-shot assignments
  storyboard.md             — full storyboard with embedded panels
  config.json               — locked prompts read by gen_image.py / gen_video.py
  reference-images/         — character / env / prop refs (PNGs)
  storyboard-images/        — generated panel PNGs
  videos-480p/              — clip MP4s + concatenated batch outputs (incl. final-480p.mp4)
```

Replace `<project-name>` with a slug from the user's story (e.g. `yufu`, `alien-movie`,
`broom-and-stag`). If `ai-art/` doesn't exist yet at the repo root, create it — this is
the canonical home for all story-to-video projects. **Always run the generation scripts
from inside the project directory** (`cd ai-art/<project-name>/`); the scripts
auto-detect `config.json` in cwd, and the relative paths in `ref_dir` / `panel_dir` /
`video_dir` are resolved against cwd.

Markdown image links inside the docs are relative to the project directory (e.g.
`![](reference-images/A1-canonical.png)`), so the docs render correctly when opened
directly or moved as a unit.

---

## Stage 1: Lock the storyline

**Goal**: turn the user's rough idea into a written spec the rest of the pipeline points back to.

1. Ask the user (using AskUserQuestion if helpful):
   - **Source material** — original text? rough plot? title only? Pull the source if it's a known work.
   - **Length** — **default suggestion: ~30s**. This is short enough to validate style, character consistency, and motion in one inexpensive pass. Frame anything longer as a deliberate upsell: "we can extend after the 30s pilot proves out the look." Discourage going long on a first run — most of the cost (and most of the regret if the style is off) is in video gen, and a 3-minute first attempt locks in ~$40 before you've seen if the look survives animation. Shot count and per-shot durations are the user's call (Seedance offers 5s and 10s clips; mix freely to fit the story).
   - **Visual style** — concrete reference (e.g. "Chinese ink-wash animation like 《山水情》", "pencil storyboard sketch in Spielberg/Nolan tradition", "Studio Ghibli watercolor", "Pixar-style 3D"). Style preamble for image gen lives or dies on specificity.
   - **Color palette** — monochrome? muted? vibrant? Specific named colors?
   - **Aspect ratio** — almost always `16:9` for short film.

2. Create the project directory `<project-name>/` (this is where every file from now on lives). Write `<project-name>/storyline.md` containing:
   - Source text / synopsis
   - Character roster with concrete physical/clothing descriptions
   - Environment list
   - Key props
   - **Shot list table**: number, duration, visual content one-liner, dialogue/SFX, beat. This is the spine.

3. **Read it back to the user. Ask for changes.** Do not move on without an explicit OK.

---

## Stage 2: Reference bible — characters first, then environments, then props

**Why this stage matters**: once these images exist and are approved, every subsequent storyboard panel passes them as `image_urls` to nano-banana-2's `/edit` endpoint. That's what gives the final film visual consistency. Skip this stage and you get 17 different-looking protagonists.

### Step 2.1: Plan the bible

Write `<project-name>/reference-bible.md` with sections for:
- **A. Characters** — for each main character, plan 4–6 reference shots: canonical front (the visual anchor), profile, 3/4 angle, special-state (e.g. court-formal, mid-action), expression variants
- **B. Environments** — for each location, 2–3 plates (wide / mid / detail)
- **C. Props** — one combined prop sheet showing each key item in isolation against rice paper / white background

Include a "decisions to lock with user" checklist at the bottom (age, color tolerance, whether faces are shown, etc.) — get answers before generating anything.

### Step 2.2: Generate canonical character first → approve → derive other angles

This pattern is **mandatory** for character consistency:

1. **Canonical (text-to-image)**: generate the front-facing definitive view of the character on a plain background using `gen_image.py canonical <name>` with a detailed text prompt.
2. **Show it to the user. Ask for OK.** This is the visual anchor for the entire film.
3. **Derived angles (image-to-image edit)**: generate other angles using `gen_image.py edit <name> --refs canonical.png` with prompts that say "Maintain EXACT visual identity of the character in the reference image: same face, same beard, same robe…".

Same pattern for any character. Environments and props can usually be one-shot text-to-image (no canonical needed) but ask for approval after each set.

### Step 2.3: Style preamble

Every image generation prompt should start with a shared STYLE preamble that locks the visual language. For Chinese ink-wash, this looks like:

```
A still frame from a traditional Chinese ink-wash animation (水墨动画) in the style of
Shanghai Animation Film Studio classics like 《山水情》(1988) and 《小蝌蚪找妈妈》(1960).
Hand-painted look: black ink (墨) brush strokes on off-white rice paper (宣纸), soft
tonal washes, visible brush texture, generous negative space (留白). Mostly monochrome
with at most a touch of pale ochre or muted indigo. NO Western photo-realism, NO 3D,
NO anime/manga line art, NO bright saturated colors, NO text/captions/subtitles in
the image. 16:9 widescreen.
```

Adapt the named references and explicit-negatives to the user's chosen style. **The negatives matter more than the positives** — without them, models drift toward digital photo-realism.

### Step 2.4: Lock the bible

Update `<project-name>/reference-bible.md` to embed every approved reference image with a path relative to the project directory (e.g. `![](reference-images/A1-canonical.png)`) and document any locked-in decisions (with date). This file is the canonical reference for everything downstream.

---

## Stage 3: Storyboard with per-shot reference assignments

**Goal**: a markdown table where each row says "for shot N, generate using these references".

For each shot in the shot list, decide which characters / environments / props appear, and list the reference image filenames. Example row:

| 12 | 1:53–2:07 | Qu Yuan with eyes closed, droplet falls into dark swirl | A1-canonical · B2-dark-swirl · B2-deep-current | `屈原："宁赴湘流..."` |

Common patterns:
- Static landscape opener → 1 environment ref (wide plate)
- Character on location → 1 character pose + 1 environment plate
- Multi-panel montage → all the elements (e.g. character close-up + court flashback + city gate)
- Pure character close-up → just the canonical character ref
- Final empty shot → 1–2 environment refs

**Ask the user to review the storyboard table before generating.** This is the cheapest place to catch missing/wrong refs.

---

## Stage 4: Generate storyboard panels (nano-banana-2)

Use `gen_image.py shot <N>` with the per-shot prompt + ref list. Each call sends:
- Style preamble (locked in stage 2.3)
- A "reference discipline" instruction: "CRITICAL: Maintain the EXACT visual identity of any characters/environments/objects shown in the reference images…"
- The scene-specific motion-free description for that shot

Run shots in **parallel batches of 4–5** (independent API calls; each takes ~30–90s). With ~17 shots total, dispatch 4 batches of `python3 gen_image.py shot 1 2 3 4 &` etc., then `wait`. Saves ~3–4× wall time vs sequential.

If nano-banana-2 produces something off-style (e.g. drifts to photo-realism, gets character wrong), regenerate that single shot with a more explicit prompt. Don't redo the whole batch.

When all panels are saved, write `<project-name>/storyboard.md` embedding each panel image inline (e.g. `![](storyboard-images/shot-01-...png)`). **Show the user the markdown.** Ask: any panels to redo?

---

## Stage 5: Video generation (Seedance 2.0) — small batches only

**Costs at 480p standard**: ~$0.14/sec of generated video. For a 3-min film (180s) that's ~$25. **Always start with a 1-shot pilot before committing to a batch.**

### Step 5.1: Pilot — single shot first

Generate the first shot only via `gen_video.py 1`. This validates:
- API auth works
- The motion prompt produces sensible animation
- The static-frame style survives animation (some models 3D-ify ink wash)
- Audio policy doesn't reject the output (see Pitfalls below)

Open the result and ask the user for feedback before continuing.

### Step 5.2: Small batches

After pilot is approved, generate **3–4 shots per batch**. Concatenate after each batch via `concat.sh` so the user can preview cumulative progress and stop early if quality drops.

Pseudocode for one batch:

```
python3 gen_video.py 2 > log_2.txt 2>&1 &
python3 gen_video.py 3 > log_3.txt 2>&1 &
python3 gen_video.py 4 > log_4.txt 2>&1 &
wait
bash concat.sh shot-{02,03,04}*.mp4 > batch-2.mp4
open batch-2.mp4
# ask user OK before continuing
```

### Step 5.3: Concat with the concat filter (re-encode), not the demuxer

Demuxer (`-f concat -c copy`) sometimes produces non-monotonic-DTS warnings and audio glitches at clip boundaries. Always use the concat filter:

```bash
ffmpeg -i shot-01.mp4 -i shot-02.mp4 -i shot-03.mp4 \
  -filter_complex "[0:v][0:a][1:v][1:a][2:v][2:a]concat=n=3:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset medium -crf 20 -c:a aac -b:a 192k \
  output.mp4
```

CRF 20 is high quality and usually shrinks the file vs the source.

### Pitfalls observed and how to mitigate

| Pitfall | Mitigation |
|---|---|
| **Audio safety filter (HTTP 422 `content_policy_violation`)** — Seedance auto-generated audio sometimes triggers ByteDance's safety check even on innocuous scenes (mist, walking). | Default `generate_audio: true`. If 422 happens on a specific shot, retry once; if it fails again, set `generate_audio: false` for that shot only. |
| **Stuck IN_PROGRESS for >10 min on 10s clips** — fal queue occasionally hangs. | Set poll timeout to ~10 min. If it exceeds, hit the cancel endpoint (`PUT /requests/<rid>/cancel`) and retry. |
| **Image inputs as data URI** — works for nano-banana-2 and Seedance image-to-video. No need to upload to fal storage first. | Use `data:image/png;base64,...` directly. |
| **480p is plenty for review** — uses ~50% the cost of 720p and 20% of 1080p. | Always preview at 480p; only re-render to 720p/1080p once the cut is locked. |
| **Don't audio-generate if the storyboard already specs music/SFX** — Seedance audio will conflict with planned soundtrack. | Set `generate_audio: false` in the project config when audio is being composed separately. |

### Step 5.4: When all shots done — final concat

`concat.sh shot-*.mp4 > <project>-final-480p.mp4`

If quality is approved, optionally re-render at 720p (~2× cost) by changing `resolution` in the script and rerunning. Keep the 480p version as a working file.

---

## Cost calculator (rough, 480p standard)

| Length | Image gen (~$0.05/panel) | Video gen ($0.14/s) | Total |
|---|---|---|---|
| **30s short — recommended default** | **~$0.20** | **$4.20** | **~$5** |
| 60s pilot | ~$0.30 | $8.40 | ~$10 |
| 2 min vignette | ~$0.60 | $17 | ~$20 |
| 3 min film (~215s) | ~$0.85 | $30 | ~$31 |
| With ~30% retry waste | × 1.3 | × 1.3 | × 1.3 |

**Default to the 30s short on first runs.** Most regret comes from committing to a long
film before validating the style: if the painted look 3D-ifies under animation, or the
character drifts across shots, you find out after $30 instead of after $5. Only scale
up to the longer rows when the user has a specific reason (existing locked spec,
trusted style, return-customer using a proven reference bible).

Reference budgets are larger because canonical+derived means ~5 character images + ~10 environment/prop images = ~$0.75. Trivial vs video.

---

## Bundled scripts

The skill ships three Python scripts and one shell script alongside this SKILL.md:

- [`gen_image.py`](gen_image.py) — wraps fal.ai nano-banana-2; supports text-to-image (`canonical`) and image-to-image edit (`shot`/`edit` with `--refs`)
- [`gen_video.py`](gen_video.py) — wraps fal.ai Seedance 2.0 image-to-video, with queue submit + poll + cancel
- [`concat.sh`](concat.sh) — ffmpeg concat-filter helper (auto-detects bundled imageio-ffmpeg if Homebrew ffmpeg broken)
- [`config.example.json`](config.example.json) — example shot/ref config schema the scripts read

The scripts read `config.json` from cwd (or any `*-config.json` as fallback) — so always invoke them from inside the project directory: `cd ai-art/<project-name>/ && python3 ../../.claude/skills/story-to-video/gen_image.py shot 1`. The config defines style preamble, ref/panel/video dirs (relative paths inside the project), and the per-shot data. Edit this JSON to adapt the skill to a new story; the scripts don't need modification.

## How Claude should run this skill

1. Ask the user for the story / source material.
2. **Default the length suggestion to ~30s** unless the user has explicitly asked for longer. Frame longer films as a follow-on once the 30s pilot validates the style. The first run's job is to prove the look survives animation; ambition comes later.
3. Walk through Stages 1–5 sequentially. **Stop and confirm at every stage gate.**
4. Use TaskCreate / TaskUpdate to track progress through stages.
5. Create files (storyline, bible, storyboard) as the canonical record — these survive across sessions, conversation context does not.
6. Default to 480p, audio on, small batches. Be cost-conscious. (Turn audio off only when the storyboard specs a separate soundtrack, or after a 422 retry fails.)
7. When in doubt about a creative call (color, style, character age, face visibility), ask the user — don't guess.
