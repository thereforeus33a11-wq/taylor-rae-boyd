# Front view, method B: level head + straight ahead

Input: `fly_closed/final/clothed_front.png` (md5 f1824978...), read only.
Output: `v3/level/B/front.png` (md5 44109268...). Reference images: `face_2x.png` (before | after, face at 2x) and `full_thumb.png` (before | after, full body).
Script: `v3/tools/level_B.py IN.png OUT.png [--debug DIR]`. It is deterministic and builds every mask from the input, so it can be run again after the mouth change.
Measuring: `v3/tools/measure_B.py IMG --json OUT`. Results are in `measure_base.json` and `measure_front.json`.
Spend: $0. Everything is pixel and vector work, and no image-model call was made.

## Method

1. **Split.**
   - **Head layer:** hair, face, ears and ear pieces, nape tips, and the top of the long strand down to where it leaves the side hair.
   - **Fixed layer:** neck and both neck outlines, choker (including its ends), shoulders, tee, background, and the free strand.
2. **Roll.** The head layer turns **5.75 deg clockwise on screen about (846, 500)**, the chin/neck junction.
   - The measured best was 5.58 (range 5.2-5.9). The eye features alone gave 5.6-6.1, and the eye line is what reads as level, so I used 5.75. The jaw axis still lands at -0.1 deg.
3. **Straight ahead.** Two warps are applied in the levelled frame and combined with the rotation into one Lanczos resample. A 4x-up/cubic/area route was tested and lost about 6% edge sharpness, so it was not used.
   - **Feature cluster** (nose, septum ring, mouth, bites, chin point): moved **+5.0 px toward image-right**.
     - Full shift between x 820-878 on the face rows. Below y 470-490 that band narrows to x 836-860 at the chin.
     - The shift falls to 0 at the cheek outlines (52 / 50 px tapers) and at the two jaw/neck corners (x 805 and 892), so the neck lines still meet the jaw.
     - It is 0 above y 383 (eyes untouched) and full from y 400.
     - Feature shapes and sizes are unchanged. The cheeks between the features and the outline take the strain, at most about 10%.
   - **Gaze:** both irises moved **-2.0 px (toward image-left)** inside their openings.
     - Full shift over each iris ±(r+2) px. It tapers to 0 at the eye corners, from 24 px above to 17 px below the iris centre, with a further 10 px taper.
     - The corners, lid shape and lashes stay put. The liner moves sideways by at most 2 px along its length.
     - This removes the 2 px shared sideways look and keeps the canon slight convergence, now even: 4.3 px nasal in each eye.
4. **Fixed-layer fills.**
   - **Background under the old head:** a smooth plane fitted to the nearby grey, plus the image's own mottle.
   - **Neck:** each neck column (x 802-894) is stretched from the new jaw line down to the choker top. The neck sits in front of the nape hair, as in the base.
5. **Long strand.**
   - **Path:** it is re-hung plumb at **x 954.5** from y 425 down to the shoulder. Its right edge meets the levelled lobe hoop exactly as in the base.
     - It leaves the side hair at (971.5, 364) and bends in smoothly.
     - It is rebuilt by row-shifting its own pixels, so its width, outline and white-to-crimson change at choker level are unchanged.
     - The curl on the shoulder is moved +16.8 px whole, so the tip is now about (988, 598), still on the shoulder.
   - **Old path refilled:**
     - Ear-front skin is continued from the ear side, up to 4 px wide at y 375-430.
     - The nape wisps blend out to the background.
     - Background, the shoulder outline (joined across the gap) and shoulder skin fill the rest.
6. **Re-stamp.** The 2 px pupil catchlight is pasted back from the base pixels (peak 137; rotation alone gave 115). The nose glint survived the resample (243 vs 244).

## Measurements (before -> after)

Roll is in deg, + = image-right side higher. "Before" for turn and gaze is from MEASURE.md, whose jaw-axis fit was the reliable one on the rolled face. "After" is from `measure_B.py`.

**Roll**

| Measure | Before | After |
|---|---|---|
| Outer eye corners | 5.86 | **0.07** |
| Eye-opening midpoints | 5.79-6.09 | **0.24** |
| Inner eye corners | 5.58-6.76 | 0.74 |
| Iris-circle centres | 5.59 | 1.14 (1x fit) / 1.41 (4x fit) |
| Lobe hoops | 5.01 | -0.45 |
| Bites | 4.83 | -0.85 (the mouth is being redesigned) |
| Jaw-V mirror axis, y 440-500 | 5.2 | **-0.1** (rms 0.86 px) |
| Jaw-V mirror axis, y 455-500 | 5.5 | -0.9 (rms 1.0 px) |
| Median of the rigid features | 5.4-5.7 | **0.15** |

- The iris-circle fit is unreliable at about ±0.8 deg because the lids clip the iris. On the same base it gives 5.59 at 1x and 4.84 at 4x. The iris centres predicted from the transform give -0.16 deg.
- The jaw axis is at **x 848.7** (neck centre 849). The chin tip is at 849.5.

**Turn** (px from the jaw axis, + = image-right)

| Feature | Before | After |
|---|---|---|
| Nose glint | -5.7 | -0.3 |
| Septum | -3.6 | +1.6 |
| Lip centre | -3.2 | +1.3 |
| Bites | -5.4 | -0.8 |
| Chin | -5.2 | +0.8 |
| Eye midpoint | +1.3 | -1.0 |

- The lower face now sits within ±1.6 px of the axis (mean +0.5) and 1.5 px from the eye midpoint (before: 6-7 px left).
- Where the cheek/jaw outline is visible on both sides (y 420-492), its centre per row is 848-849.5, so the outline is balanced to ±1 px.
- At the nose row the right cheek edge is hidden behind the strand. Half-widths measured to the strand are 89.5 / 101.5 px; before, 92.4 / 106.6.

**Gaze**

| Measure | Before | After |
|---|---|---|
| Shared sideways offset | 2.0-2.1 px toward image-right (about 4 deg) | **0.0** |
| Nasal offset per eye (his right / his left) | 6.4 / 2.2 px | 4.28 / 4.28 px |

He looks straight at the viewer, keeping the canon slight convergence.

**Other checks**

| Check | Before | After |
|---|---|---|
| Nape tips (his right lower by) | 10 px | -4 px (his left 4 px lower) |
| Strand lean, y 400-545 | -5.84 deg | -0.36 deg |
| Strand lean, y 430-545 | | +0.28 deg |
| Strand centre x | | 954.6-954.8 |

- **Lines:** the 99th-percentile edge gradient keeps 98-100% of the base in the eyes, hair, jaw and nose/mouth. The darkest liner and hair-outline levels are unchanged.
- **Untouched pixels:** 151,562 px changed, all inside x 587-1089, y 65-607. Every other pixel is byte-identical to the input, including the tee and chest.
- **Looked at:** 1x, 4-8x on the neck junctions, hair edges, crown, ear and hoop, strand and shoulder crossing, and the full-body thumbnail.
  - No seams, halos, ghost lines or doubled strands.
  - Two faint traces show only at 4x or more: the grey nape wisps right of the jaw now fade out softly where the old strand crossed them, and the small ear-front strip next to the strand is continued skin.

## Re-running after the mouth change
- The mouth sits inside the feature-shift band, so a new mouth is shifted with the cluster (+5 px). Its shape is not changed.
- The jaw-line finder searches below y 480 between x 812-870. A new lip piece lower than that would need a look at the neck junction.
- The piercing recipe is not part of this step. The plan order is to run it on the unlevelled picture first and then run this script on the result. The ear pieces ride with the head. The black beads would need re-stamping at their new spots, which are in measure.json.
