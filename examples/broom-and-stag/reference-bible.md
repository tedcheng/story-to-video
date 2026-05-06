# Reference Bible — The Broom and the Stag

This file is the canonical source for every image referenced by the storyboard.
Each row below is a planned reference image. Once generated and approved, the
embedded image and filename below become the source of truth — every storyboard
panel will pass these as `image_urls` to nano-banana-2's `/edit` endpoint to
preserve visual identity across shots.

## Locked decisions (2026-05-05)

- **Robe**: Generic / Ghibli-coded (no house insignia). Deep navy outer cloak,
  knee-length tunic, rust-ochre knit scarf, leather belt, mud-spattered boots.
- **Stag**: Forest-spirit-dominant. Mononoke Shishigami × patronus hybrid.
  Pearl-white luminous coat, faintly translucent at edges, mist trailing,
  silver hooves, deep amber-gold eyes, twelve-tine antlers draped in moss/mist.
- **Style**: Studio Ghibli / Miyazaki, Spirited Away + Mononoke saturated palette.
- **Aspect ratio**: 16:9 throughout.
- **Faces shown**: yes for the witch, fully expressive Ghibli-style.
- **Color**: high saturation; avoid grey/muddy mist.

## A. Characters

### A1 — The Witch

| Filename                  | Type      | Purpose                                               | Used in shots |
|---------------------------|-----------|-------------------------------------------------------|---------------|
| `A1-canonical.png`        | Canonical (text-to-image) | Definitive front-facing visual anchor. Plain background. | (anchor for all derivations) |
| `A1-running-3q.png`       | Derived (edit) | 3/4 tracking pose, mid-stride, hair whipping. Plain background. | 1, 2          |
| `A1-face-awe.png`         | Derived (edit) | Close-up, looking up in awe, hair plastered by rain. Plain background. | 3, 4          |
| `A1-mounted-profile.png`  | Derived (edit) | Side profile mounted on broom, ready to take off. Plain background. | 5, 6          |

### B1 — The Stag

| Filename                  | Type      | Purpose                                                | Used in shots |
|---------------------------|-----------|--------------------------------------------------------|---------------|
| `B1-canonical.png`        | Canonical (text-to-image) | Definitive standing pose, head turned 3/4 toward camera. Plain background. | (anchor) |
| `B1-bow.png`              | Derived (edit) | Head lowered gracefully, antlers tipped forward, broom snagged in antlers. | 3, 5          |
| `B1-eye-closeup.png`      | Derived (edit) | Extreme close-up on the ancient gold eye, mist drift. | 4             |
| `B1-galloping-side.png`   | Derived (edit) | Side profile mid-gallop, mist trailing from hooves.   | 6             |

## B. Environments

| Filename                  | Type      | Purpose                                                | Used in shots |
|---------------------------|-----------|--------------------------------------------------------|---------------|
| `E1-highlands-wide.png`   | Text-to-image | Pre-dawn rolling highlands, churning clouds, first amber light. | 1             |
| `E2-heather-field.png`    | Text-to-image | Closer terrain, wet heather, knee-high mist, rowan tree. | 2             |
| `E3-misty-clearing.png`   | Text-to-image | Hollow surrounded by gnarled mossy trees, thick mist. | 3, 4, 5       |
| `E4-dawn-sky.png`         | Text-to-image | Parting clouds, sunbeams, deep indigo edges, amber centre. | 6             |

## C. Props

| Filename            | Type      | Purpose                                            | Used in shots |
|---------------------|-----------|----------------------------------------------------|---------------|
| `C-broom-sheet.png` | Text-to-image | Plain hand-cut wood broomstick, three angles on a clean rice-paper-style sheet. | 3, 5, 6       |

## Generation order

1. **A1-canonical** (text-to-image) → user approval — this is the visual anchor for the
   whole film.
2. **A1 derived angles** (image-to-image edit, parallel) — running, face-awe, mounted.
3. **B1-canonical** (text-to-image) → user approval — visual anchor for the stag.
4. **B1 derived angles** (image-to-image edit, parallel) — bow, eye, galloping.
5. **Environments E1–E4** (text-to-image, parallel) → user approval as a set.
6. **Props** — broom sheet (text-to-image) → quick approval.

Total ~13 images at ~create.05 each = ~create.65.

## Approvals

- [x] A1-canonical approved (2026-05-05)
- [x] A1 derived angles approved (2026-05-05)
- [x] B1-canonical approved (2026-05-05)
- [x] B1 derived angles approved (2026-05-05)
- [x] Environments approved (2026-05-05)
- [x] Prop sheet approved (2026-05-05) — note: model added incidental Japanese annotation text on the sheet; won't transfer since shots reference shape only.
- [x] Bible locked (2026-05-05)

## Reference image gallery

### A. Characters

**A1-canonical** (visual anchor for the witch)
![A1-canonical](reference-images/A1-canonical.png)

**A1-running-3q** (used in shots 1, 2)
![A1-running-3q](reference-images/A1-running-3q.png)

**A1-face-awe** (used in shots 3, 4)
![A1-face-awe](reference-images/A1-face-awe.png)

**A1-mounted-profile** (used in shots 5, 6 — multi-pose sheet)
![A1-mounted-profile](reference-images/A1-mounted-profile.png)

**B1-canonical** (visual anchor for the stag)
![B1-canonical](reference-images/B1-canonical.png)

**B1-bow** (used in shots 3, 5)
![B1-bow](reference-images/B1-bow.png)

**B1-eye-closeup** (used in shot 4)
![B1-eye-closeup](reference-images/B1-eye-closeup.png)

**B1-galloping-side** (used in shot 6)
![B1-galloping-side](reference-images/B1-galloping-side.png)

### B. Environments

**E1-highlands-wide** (shot 1)
![E1-highlands-wide](reference-images/E1-highlands-wide.png)

**E2-heather-field** (shot 2)
![E2-heather-field](reference-images/E2-heather-field.png)

**E3-misty-clearing** (shots 3, 4, 5)
![E3-misty-clearing](reference-images/E3-misty-clearing.png)

**E4-dawn-sky** (shot 6)
![E4-dawn-sky](reference-images/E4-dawn-sky.png)

### C. Props

**C-broom-sheet** (shots 3, 5, 6)
![C-broom-sheet](reference-images/C-broom-sheet.png)
