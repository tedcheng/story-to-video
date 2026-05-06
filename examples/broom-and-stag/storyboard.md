# Storyboard — The Broom and the Stag

For each shot below: **what's in frame**, **which reference images get sent to nano-banana-2 as `image_urls`**, and the **scene prompt** the model edits over those refs.

Before any panels are generated, this table is the cheapest place to catch a missing/wrong reference assignment.

---

## Shot 1 — Establishing (10s)

**Refs**: `A1-running-3q.png` · `E1-highlands-wide.png`

**Scene**: Pre-dawn highlands establishing shot. Wide painterly landscape — rolling
heather hills, churning low cloud, first amber light cracking through from the right
edge, silver birch silhouettes on a far ridge, distant lochs catching indigo sky. The
witch is a *tiny silhouetted figure* running across the middle distance, lower-left
third of frame, moving toward the right.

*Ref logic*: env plate sets the wide vista, character ref locks her shape so the tiny
silhouette is recognizably her.

---

## Shot 2 — Pursuit (10s)

**Refs**: `A1-running-3q.png` · `E2-heather-field.png`

**Scene**: Mid-low tracking shot. Witch sprinting forward through wet purple heather,
hair whipping, scarf trailing, gaze fixed off-screen right. Twisted rowan tree on
left edge. Camera angle slightly low, dynamic motion. Knee-high mist.

*Ref logic*: same character ref drives the running pose; env plate provides the
heather + rowan landscape.

---

## Shot 3 — Discovery (10s)

**Refs**: `A1-face-awe.png` · `B1-bow.png` · `E3-misty-clearing.png` · `C-broom-sheet.png`

**Scene**: Witch (back/three-quarter back, lower-left of frame) has skidded to a stop
at the edge of a misty clearing. Through the mist in centre/right of frame: the
forest-spirit stag stands motionless, head slightly bowed, the broomstick snagged
crosswise in its antlers. Pale shafts of dawn light filter through gnarled trees.

*Ref logic*: full ensemble — witch face anchor, stag-bow pose, clearing env, broom shape.

---

## Shot 4 — Eye Contact (5s)

**Refs**: `A1-face-awe.png` · `B1-eye-closeup.png`

**Scene**: Two-shot composition (or near-symmetric split): left half — extreme close-up
of witch's face, looking up in stunned awe, lips parted, single raindrop on her cheek.
Right half — extreme close-up of the stag's amber-gold eye, faint reflection of the
witch in the iris, mist drifting.

*Ref logic*: pure character/eye refs; no environment needed because frame is filled
with skin and fur.

---

## Shot 5 — Release & Mount (10s)

**Refs**: `A1-mounted-profile.png` · `B1-bow.png` · `E3-misty-clearing.png` · `C-broom-sheet.png`

**Scene**: Medium shot in misty clearing. Stag has lowered head with grace, antlers
tipped forward; broom has just slid free and floats mid-air toward the witch's
outstretched hand. She stands beside the stag, half-turned, expression calm and
reverent. Soft amber pre-dawn light filters through mossy trees.

*Ref logic*: full ensemble again — A1-mounted-profile gives her flying-ready pose
shape that the model can adapt to a "mounting" stance.

---

## Shot 6 — Sky Launch (10s)

**Refs**: `A1-mounted-profile.png` · `B1-galloping-side.png` · `E4-dawn-sky.png`

**Scene**: Wide cinematic ending. Witch on broom and stag mid-air, ascending together
from lower-left toward upper-right, silhouetted-but-detailed against exploding dawn
sky. Stag galloping through the air, mist trailing from hooves; witch leaning forward,
hair and scarf streaming. Distant flock of birds in upper background.

*Ref logic*: A1-mounted-profile for her in-flight pose; B1-galloping-side for stag's
running motion; E4 dawn-sky env for the triumphant background.

---

## Approval

- [x] Storyboard table approved (2026-05-05)
- [x] All 6 panels generated and reviewed

## Generated panels

### Shot 1 — Establishing Highlands (10s)
![shot-01](storyboard-images/shot-01-establishing-highlands.png)

### Shot 2 — Pursuit Through Heather (10s)
![shot-02](storyboard-images/shot-02-pursuit-heather.png)

### Shot 3 — Discovery in the Clearing (10s)
![shot-03](storyboard-images/shot-03-discovery-clearing.png)

### Shot 4 — Eye Contact (5s)
![shot-04](storyboard-images/shot-04-eye-contact.png)

### Shot 5 — Release & Mount (10s)
![shot-05](storyboard-images/shot-05-release-mount.png)

### Shot 6 — Sky Launch (10s)
![shot-06](storyboard-images/shot-06-sky-launch.png)
