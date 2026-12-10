# Artist C: feature transplant (front head, v16face)

## Result

- `clothed_v16face.png` and `bare_v16face.png` (1696 x 2528). Both images have the same face.
- qgate: PASS on both (`qgate_bare.json`, `qgate_clothed.json`). Nothing changed outside the mask (0 px).
- straight.py with the landmark files: PASS on both (`straight_bare.json`, `straight_clothed.json`).
- No image model was used. Every face pixel comes from v14's own pixels. The OG images and v15face were used only to compare.
- cb07da2d was not opened. a86af2a7 and 5c2650c6 were not used.

## How to rebuild

`bash scripts/run_all.sh` (about 45 s). It runs the steps below, then the checks and the compare sheets.
A second run gave the same images, pixel for pixel.

## Steps

1. **Trace** (`scripts/annot.py`). I traced polygons by hand on 9-12x zooms. They cover the clean image-right (R) eye, the R brow, the nose and the mouth (`src_*`), the old image-left (L) eye and L brow (`rm_*`), and the hair lock.
2. **Base without features** (`scripts/s2_base.py`).
   - It finds v14's 86 freckle dots and saves each dot's own pixel deltas (`work/dots.json`).
   - It cuts out the features and the freckles.
   - Holes over hair are filled along the strand direction, one angle per zone. A small clean-up then removes loose dark specks of 6 px or less.
   - Holes over skin get a Laplace fill from the skin around them. Ink and hair do not bleed in.
   - Output: `work/B0_bare.png`.
3. **Feature layers** (`scripts/s3_features.py`). Each layer is an additive matte over B0.
   - R eye: the iris and sclera move 3 whole pixels toward the inner corner, inside the eye opening, so the iris is centred. The eye then turns +4.99 deg (Lanczos at 4x) and the iris lands at (849.3, 270.6). The L eye is its mirror about x 800.
   - R brow: only the dark brow ink is kept, without the hair lines under it. Small gaps along the brow are closed. It turns +3 deg and lands at (854.0, 234.8). The L brow is its mirror.
   - Nose: an exact copy, moved (+10, -1) px. Mouth: turned +6.7 deg and centred on x 800.
   - Layer edges get an edge-limited sharpen, so there are no halos.
4. **Compose the bare head** (`scripts/s4_compose.py`).
   - The face outline is new and symmetric. Its half-widths are the Measure target (the mean of v14's two sides), with a blunt chin at y 405.4.
   - The outline is drawn at 4x as a fitted stroke: 2.8 px on the cheek, 1.8 px on the jaw. It has v14's lavender rim and the dark-red form band.
   - The black under-chin V hugs the jaw. It grows to 9 px at the chin, with no wedge.
   - The image-right hair and neck are pulled in with a smooth warp (backward map at 4x) to fill where the face got narrower.
   - Skin: v14 skin, extended by a Laplace fill, then averaged with its mirror below the eyes.
   - Freckles: v14's own dots, turned with the eyes. They are not mirrored. 71 dots are placed, plus 25 copied from nearby band dots, so the count is 96.
   - Paint order: nose, mouth, outline, eyes, the hair lock (v14 pixels, in place), brows.
5. **Centre the crown** (`scripts/s5_crown.py`).
   - In v14 the skull sat at x 820, so the face sat left in the head.
   - A smooth sideways warp moves the crown 20 px left. The image-left hair edge eases from 20 px to 0 by y 330. The image-right edge moves 20 px, plus up to 6 px at visor height, and fades out by the shoulders.
   - The face, the lock below the brows, the neck and the shoulders do not move.
   - The field is defined on the output, so it cannot fold. Lanczos at 4x, edge-limited sharpen.
   - Output: `work/bare_full.png`, which becomes `bare_v16face.png`.
6. **Clothed image** (`scripts/s6_clothed.py`).
   - Visor: cut from clothed v14 (the red body and its black outline, with a soft matte edge).
     - It turns +5 deg about (785, 180) and its arch centre is placed on x 800. Its width is scaled by 0.97.
     - Its image-right half is then mirrored about x 800. The turned side panel is gone, so the brim reads frontal.
     - Brim tips are level at y 208.
   - Shadow: a band under the new brim, 31 px deep at the centre and 26 px near the ends, with rounded ends.
     - The multiplier is measured from v14: about (0.87, 0.81, 0.74) on skin and (0.79, 0.74, 0.71) on hair.
     - It has a hard edge with 1 px anti-aliasing. White hair sheen inside the shadow is removed.
   - The base is the new bare image, so the old visor and its tilted shadow are gone. Outside the mask the result is clothed v14 exactly.
7. **Checks and sheets** (`scripts/landmarks.py`, `scripts/s7_compare.py`).

## Checks

| check | bare | clothed |
|---|---|---|
| qgate a: ink edge median / p75 (px) | 1.481 / 1.599 (ref 1.478 / 1.600) | 1.488 / 1.601 (ref 1.470 / 1.596) |
| qgate b: Laplacian variance | 112.9 % of v14 | 109.4 % of v14 |
| qgate c: freckles | 87 dots, contrast 43.31 (ref 83, 42.64) | same |
| qgate d: skin / iris saturation | -1.3 % / +1.8 % | -1.0 % / +1.8 % |
| qgate e: px changed outside mask | 0 | 0 |
| straight (landmarks) | all PASS: eye line 0.0 deg, eye/iris/cheek ratios 1.00, gaze +-0.002, nose -0.5 px, mouth 0, chin 0, jaw mirror rms 0, neck 0 | same |

- The landmark files come from the construction: each v14 landmark is moved by the transform that placed its feature. I checked them against the pixels:
  - Iris colour centroids are (750.52, 270.51) and (849.48, 270.51), so the eye line is 0 deg and the midpoint is 800.0.
  - Walking outward from the axis, the R ink edge matches the target half-width at every row from y 290 to 404. Below the lock (y 368-402) the L edge equals the R edge to the pixel.
  - On the axis column, skin ends at y 405 and the black V runs y 406-413.
- straight.py without landmark files (automatic) fails 7 checks (`work/straight_auto_*.txt`). They all come from the hair lock or the flat chin:
  - The L eye's inner corner is under the lock. So the automatic L opening is short (52 vs 61 px) and the L gaze reads +4.5 px. The outer-corner gaze check passes at 0.5 px.
  - The automatic L cheek edge at y 327 and y 356 is the lock's edge. This also gives the jaw mirror numbers.
  - The automatic chin x is 794, the left end of the 12 px flat chin bottom. The centre of the chin is 800.
  - v14 also failed the automatic run.

## Files

- `compare_head_clothed.png`, `compare_head_bare.png`: 3x head, v14 | C | v15face, nearest-neighbour.
- `compare_whole.png`: whole figure, clothed row and bare row, v14 | C | v15face.
- `guides_clothed.png`, `guides_bare.png`: 3x, v14 and C, with these guides:
  - centre line x 800 (magenta);
  - eye line through the measured iris centres (cyan);
  - mouth line (green);
  - image-right outline (orange) mirrored onto the image-left (yellow).
- `guides_straight_*.png`: straight.py's own overlay.
- `landmarks_*.json`, `qgate_*.json`, `straight_*.json`.
- `scripts/`: every step. `work/`: intermediate layers and masks. `z/`: zoom checks.

## Known limits

- The L eye and L brow are mirrors of the R ones. So the two eyes and the two brows have the same shape. The freckles are not mirrored.
- The visor is its own right half mirrored, so it is fully symmetric.
- The crown is centred (x 800-801 at y 90-160). Lower down, the hair still falls wider on the image-right: its centre is at x 804-812 between y 200 and 350, against 816-825 in v14. Pulling it in more would squeeze the strands too much, so I kept it as hair style.
- The brow tails thin out into the hair with a few wisps, as v14's R brow does.
- The shadow's lower edge on the hair is a smooth curve. In v14 it followed the strand edges.
