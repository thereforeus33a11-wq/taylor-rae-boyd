# Adult-cues study: plan (clothed only)

Base folder: `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/`. All paths below are inside it.

**Goal.** Find the smallest set of changes that makes Taylor read unmistakably adult at FULL-BODY size, while he keeps:
- his OG face;
- his hair, piercings, makeup and style;
- his deadpan expression;
- his femboy look.

There are 4 clothed options, A to D, from lightest to strongest. Each one builds on the one before. You pick one.

**Measurements.** They are in `BASELINE.md`. The key finding: his skeleton is already adult (about 7.3 heads by the skull). The "5.5 heads" read comes from the big spiky hair plus a narrow neck and shoulders. So the biggest single lever is the size of the whole head with its hair, scaled as one piece, so the face and the hair stay exactly as drawn. The face cues that still show at small size (eye size, blush, pout) come next.

## Rules every option follows

- **Clothed only.** Nothing nude or explicit.
- **Protected areas stay byte-identical to the canon** in every option:
  - front: x 600-1100, y 1000-1340, the open fly with the pubic hair, the zipper and the crotch;
  - his left: x 600-790, y 1000-1340;
  - the lower-belly blush is never touched.
- **Chest.** A separate job is giving the chest a slight soft swell, and its result is merged later. In every option, every **tee-fabric** pixel stays byte-identical inside these boxes:
  - front: x 640-1030, y 600-850;
  - his left: x 580-840, y 590-850.
  Skin pixels in those boxes may change (collarbones, upper chest skin).
- **Size and framing.** Every image stays 1664 x 2496 RGB with the canon framing. The soles stay at y 2453. When the head shrinks, the crown just sits lower.
- **Method.** All edits are deterministic pixel work in Python (PIL, numpy, OpenCV), and canon pixels are pasted wherever nothing changes.
  - **No image-model calls are planned ($0).**
  - If one ever becomes unavoidable (for example a hand crease that won't sit right), it works only inside a small mask (256 px or less) and is composited over the canon. The spend cap is $5, and the balance must never drop under $25: check `status` before and after.
- **Off limits.** Never write to `venice_help/turnaround/final/` or to anything under `taylor/live/`. Never open the excluded files or refs.
- **Views.** The options are built on the front and his-left views (the two views in the study). The back and his-right get the picked option later, in the canon v3 pass.

## The four options

The numbers are for the front view. His left gets the same changes in profile.

### Summary

| | A | B | C | D |
|---|---|---|---|---|
| Heads tall (counting the hair) | 5.47 (as canon) | **about 6.1** | about 6.1 | **about 6.4** |
| Head scale (head and hair, one piece) | 1.00 | 0.88 | 0.865 | 0.81 |
| Hair mass ÷ shoulders | 0.89 | 0.79 | 0.77 | 0.69 |
| Face width ÷ shoulders | 0.47 | 0.42 | 0.41 | 0.36 |
| Neck ÷ face width | 0.47 | 0.54 | 0.55 | 0.58 |
| Hips ÷ shoulders | 1.14 | 1.14 | 1.14 | 1.08 |
| Face blush, share of canon | 50% | 50% | 30% | 15% |
| Shoulder and elbow blush | canon | canon | -30% | -50% |
| Iris, as seen on the sheet (px) | 36 | 32 | 28 | 25 |
| Lower face (nose to chin) ÷ brow to chin | 0.44 | 0.44 | 0.46 | 0.47 |

How the heads count is worked out:
- heads = (2453 − 507 + neck extra + s·H) ÷ (s·H);
- H is the head's height (hair tips to chin) at canon scale after the face edits: 435 px in A and B, 442 in C, 445 in D;
- s is the head scale.
- C's scale is chosen so the head on the sheet is the same size as in B, which keeps C's longer chin from undoing B.

### A: body and neck cues, face untouched

- **Face blush at 50%.**
  - Only the even, soft redness is lowered: a blurred redness layer is taken down by half, so the freckles, the 2 moles, the rose-brown band under the eyes and the lips keep all their detail.
  - Front box (700, 378, 960, 460); his left (660, 325, 820, 485).
- **Adam's apple.**
  - Front: a soft bump, about 18 x 14 px, just under the lower edge of the choker at about (846, 546). It gets a highlight arc on top and a curved shadow below, in colours sampled from his throat.
  - His left: a 4-5 px bump on the throat outline just below the front of the choker (about x 800, y 538-556), with the same shading.
- **Neck tendons.**
  - Front: two tendon lines, 1.5-2 px wide, from under the choker ends (about (805, 538) and (890, 538)) down to the base of the throat (837, 583). Each gets a 3 px soft highlight on its outer side. The canon's faint V lines get stronger.
  - His left: one diagonal tendon line from behind the choker (about (885, 536)) down and forward to the base of the throat (about (810, 578)).
- **Collarbones.**
  - Front: his left collarbone, from (837, 583) out to about (1000, 600), and the inner half of his right one, from (837, 583) to (770, 565). Each line is about 25% darker, with a 3 px highlight above it, a soft 5-6 px shadow under it, and a small notch shadow at the base of the throat. Only skin pixels change.
  - His left: a short collarbone line at the front of the shoulder (about x 800-845, y 560-578).
- **Adult hands.** The palms face the viewer, so these are palm-side cues:
  - two thin, low-contrast crease lines across each finger, at its 1/3 and 2/3 points, and one at the thumb joint;
  - the finger edges bulge 1 px at the joints;
  - the pink on the fingertips is cut by 40%;
  - two faint tendon lines on the inner forearm just above the glove cuff: his right at about x 380-450, y 1040-1095, mirrored on his left at about x 1215-1290;
  - his left view: knuckle creases on the visible fingers;
  - boxes are as in BASELINE item 9.
- **Midriff, only above y 1000.**
  - The belly midline is about 20% stronger.
  - One faint, short line on each side at y about 905 and about 950 suggests upper ab segments.
  - Down each flank (x about 705-725 and 960-990, y 880-990) goes an oblique edge line with a soft shadow.
  - Short, tapered hip lines start at y 950-995, near the flanks.
  - His left view: an oblique edge line and a soft shadow from the ribcage to the hip (x 660-800, y 880-995).
- **Unchanged:** face shape, eyes, mouth, hair, piercings, choker, and the blush on the shoulders, elbows and belly.

### B: A + a smaller head, same face

- **The head shrinks to 0.88** (5.47 to about 6.1 heads).
  - What scales: a layer holding the hair, face, ears and every piercing, cut above the choker line.
  - It is resampled once and anchored at the chin: front (846, 507); his left at the top of the neck, about (860, 490).
  - The crown moves from y 72 to about y 124.
- **The choker stays canon** (it belongs to the neck).
  - The neck keeps its canon width of 99 px, so next to the smaller face it now reads sturdier: neck ÷ face goes from 0.47 to 0.54.
  - The neck side lines are redrawn from the smaller jaw to the top corners of the choker, with the canon outline and the neck-shadow colours.
  - The 11 px neck gap above the choker is kept.
- **The long strand.**
  - Its upper part (above about y 470) scales with the head.
  - Its lower part stays exactly where it is, so it still ends at his left shoulder.
  - A short smooth warp joins the two, and no shoulder skin has to be repainted.
- **The background** where the hair used to be is filled with canon background copied from clean areas in the same rows. That keeps the grain, and the edge is feathered by 2 px.
- **His left:** the same scale. The throat line from the chin to the front of the choker is redrawn.

### C: B + small face cues

All face edits are made on the canon head at full size first. The head is then scaled only once.
- **A relaxed, closed mouth instead of the pout.**
  - The lower lip goes from about 10 px tall to 7-8 px, without the shine at its top centre.
  - The corners are level, not turned down, and the mouth widens from 44 to 48 px.
  - Still no teeth and no smile.
  - In profile, the lips are pulled back about 4 px toward the nose-to-chin line.
- **A slightly longer lower face.**
  - Mouth to chin goes from 50 to 57 px. That takes nose to chin from 75 to 82 px, and the lower third from 0.78 to 0.85 of the middle third.
  - The point of the chin is rounded into a short flat base, about 14 px wide.
  - The vampire bites move with the skin.
  - The head is re-anchored so the new chin sits at y 507, which keeps the 11 px neck gap.
- **Eyes a touch smaller.**
  - The iris and pupil shrink to 0.89 (36 to 32 px) around their centre, and the white of the eye fills in.
  - The upper lid sits 2 px lower, so the lids are a little heavier and the deadpan stays.
  - The inner corner moves 3 px in (eye width 61 to 58 px).
  - Liner, wing, shadow and lashes are kept as canon, and so is the catchlight in his right eye.
- **Blush.** The face blush drops to about 30% of the canon, and the shoulder and elbow blush to 70%.
- **Head scale 0.865**, so the head is the same size on the sheet as in B (about 6.1 heads).

### D: C pushed further

- **Head scale 0.81, with 12 px more neck below the choker** (about 6.4 heads; the crown is at about y 135).
  - The choker moves up with the head and still sits right under the jaw.
  - The neck between the choker and the base of the throat is stretched by 12 px, and the stretch fades out into the slope of the shoulders.
- **A slightly firmer jaw.**
  - Each jaw corner below the ear gets a defined angle and moves out about 5 px, at full size.
  - The lower cheek line between the cheekbone and the jaw corner is straightened.
  - The flat chin base widens to about 22 px, and mouth to chin goes from 57 to 60 px.
  - In profile, the jaw line is straighter, with an angle under the ear.
- **Eyes.** The iris shrinks to 0.85 (36 to 31 px) and the upper lid sits 3 px lower.
- **Blush almost gone.** The face blush is at about 15%, with the freckles kept. The shoulder and elbow blush drop to 50%.
- **Broader shoulders, front view only.**
  - Shoulder width grows by 24 px (443 to 467), which takes hips ÷ shoulders from 1.14 to 1.08.
  - A smooth sideways push moves the shoulder caps, arms and hands out 12 px on each side.
  - No tee-fabric pixel in the chest box moves. The outer half of each upper arm and its sleeve get about 10 px fuller, an adult cue too.
  - The background that opens up between the arms and the torso is filled from the same rows.
  - His left view: no width change (it can't be seen in profile).
- **Fallback.** If the likeness score drops below 8, or the head looks too small, re-run D at a head scale of 0.84 (about 6.2 heads).

## Shared tools (`tools/`)

- `canon.py`
  - loads the canon views read-only;
  - checks that each saved image is 1664 x 2496 RGB;
  - builds the figure mask;
  - fills the background from the same rows (copied from clean areas of the canon, so the grain matches);
  - composites with a soft mask.
- `guards.py` stops the run if any of these fail:
  - a protected area is not byte-identical;
  - a tee-fabric pixel in a chest box changed (tee = everything in the box that is not skin coloured, taken from the canon);
  - a pixel changed outside the option's declared edit boxes;
  - it also writes a diff mask for each view.
- `paint.py`
  - draws anti-aliased lines at 4x size and scales them down, with colours sampled from nearby canon pixels;
  - draws soft highlight and shadow strokes;
  - lowers blush by subtracting a share of the blurred redness, so the freckles keep their detail.
- `warp.py` does smooth local warps (OpenCV remap with smooth fields) for:
  - the lip and chin;
  - shrinking the iris;
  - lowering the lid;
  - pushing the jaw out;
  - stretching the neck;
  - pushing the shoulders out.
- `headscale.py`
  - cuts out the head layer (hair, face, ears and piercings above the choker line, with the strand split at about y 470);
  - scales it once;
  - pastes it at the anchor;
  - rejoins the neck and the strand;
  - fills the background behind it.
- `measure.py` re-runs `measure/baseline.py` on each option and writes a table of heads and ratios for every option.
- `sheet.py`
  - makes comparison sheets: canon, A, B, C and D side by side for each view, at 1/3 size (full body, the size the reviewers judge at), plus head crops for the likeness check;
  - makes coded copies for the blind review;
  - makes callout images from `measure/boxes.py`.

**Output.**
- `opt_A/` to `opt_D/`: each holds `front.png`, `hisleft.png`, `diff_front.png`, `diff_hisleft.png` and `NOTES.md`.
- `compare/`: the comparison sheets.
- `review/`: the coded images for the blind review.

## Order and checks

1. Build `tools/`. Run the guards on the canon itself: every check must pass with zero difference.
2. Build A on both views, then B (A + head scale), then C, then D. After each one:
   - run the guards;
   - run the measure table;
   - go through the identity checklist from the "never drift" list in HIM_DETAILS:
     - hair colours: the black fringe over his right eye, the crimson lock above his left temple, and the strand ending at his left shoulder;
     - straight low brows;
     - the freckles, the 2 moles under his left eye and the mole on his neck;
     - the septum ring and both vampire bites;
     - the barbell in his left brow, 3 ear piercings on his left and 2 on his right;
     - the matte choker with no hardware;
     - the deadpan expression and the winged liner.
3. Build the comparison sheets (full body at 1/3 size).
4. Merge the chest. Paste the chest job's result into each option over the tee-fabric pixels; they are identical in every option, so one mask does it. Check the neckline edge for a 1-2 px seam.
5. Review, after the chest merge, so the reviewers judge exactly what you would get (same as DECISIONS BD):
   - 3 blind reviewers see coded full-body images only, with the current canon mixed in as a hidden control.
   - 1 likeness reviewer compares them with the canon.
   - To pass, all three must say "unmistakably adult", the lowest age estimate must be 20 or more, and likeness must be 8 or more.
6. You pick an option. Nudes can only come from a picked option that passed, and each one still gets a fresh review.

## Risks and notes

- **B to D: the head shrinks.** It is the same face and the same hair, but at D (0.81) the face is about 19% smaller and the piercings and freckles shrink with it. His skull-based height goes past 8 heads, which is a fashion-figure look. The likeness reviewer is asked about this directly.
- **C and D change the face a little** (mouth, chin and eyes) while staying his face. You chose the OG face before, so A and B are the "face untouched" choices.
- **The chest swell is merged before the review, so the reviewers judge it too.** If more chest softness makes the full-body read softer, the review will show it.
- **The canon front's open fly with pubic hair stays exactly as it is.**
  - Earlier reviewers called it already a little explicit for a general reference sheet, and the blind reviewers will see it.
  - Nothing in this study changes it.
