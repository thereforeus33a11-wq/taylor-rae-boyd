# Front view, head levelled: Method A (rigid roll)

Input: `fly_closed/final/clothed_front.png` (md5 f1824978...), read only.
Output: `v3/level/A/front.png` (md5 eab8e834...), 1664 x 2496.
Re-run: `python3 v3/tools/level_A.py --in <front.png> --out <out.png> [--angle 5.58] [--pivot 846 500] [--debug <dir>]`
Spend: $0 (pixel work only, no image-model calls; logged in `v3/spend.jsonl`).

## Method

1. **Backdrop model.** A quadratic plane per channel plus a local correction (normalised Gaussian averages at 20 and 60 px). Backdrop mask = residual < 9, in components of at least 150 px. The backdrop mottle sd is about 1.3 per channel.
2. **Long strand.** Traced row by row from outline to outline (width 9.9-13.5 px), with the centre and edges smoothed. Its footprint from orig row 444 to the curl is refilled:
   - above y 530: the left half mirrors the left side and the right half mirrors the right side;
   - below y 530: the two edge columns are carried along a smooth curve joining the shoulder outline on each side (slopes 0.42 and 0.19), cross-faded, with skin grain borrowed from clean skin 22 px to the left.
3. **Neck.** For each column x 802-895, the jaw cut `y_j(x)` (the first neck row under the jaw line) and the choker top `y_c(x)` are found. The neck polygon between them stays put. The choker is the dark component through (846, 528), plus a 2 px edge.
4. **Head layer.** The non-backdrop component that holds the face: hair, crimson lock, face, ears, all ear pieces, nape tips, and the strand down to orig row 444. Its alpha ramps over 3 px into the backdrop only.
5. **Rotation.** 5.58 deg clockwise on screen about (846, 500), affine old to new `[[0.995261, -0.097235, 52.626601], [0.097235, 0.995261, -79.891929]]`.
   - Two routes were run: one-step Lanczos-4, and 4x Lanczos up, cubic rotate, area down.
   - The kept route is the one whose eye, brow and liner edge strength is closest to the input. Lanczos-4 lost 1.1%; the 4x route lost 6.3% (softer), so it was not used.
6. **Base.** The strand-free copy, with the old head area and its faint 3 px edge ring replaced by backdrop: the smooth estimate plus real mottle borrowed from pure backdrop 350 px further out.
7. **Neck strip.** Each column is remapped from `[y_j, y_c]` to `[y_j', y_c]`, so the cast shadow under the jaw keeps its profile.
   - x 810: the jaw cut moves 493 -> 489 (strip 4 px longer).
   - x 846: 508 -> 507.
   - x 885: 482 -> 487 (strip 5 px shorter).
   - The two edge columns of the neck polygon let the rotated nape hair overlap them by 2 px, so no backdrop sliver shows at the neck sides.
8. **Composite.** Base, then the rotated head (kept off the neck, choker and body), then the strand. The strand is drawn through one smooth warp:
   - down to final row 460 it is identical to the head rotation, so it keeps exactly the drawn relation to the cheek edge, eye wing, ear front and lobe hoop;
   - over rows 460-482 it blends into a per-row shift;
   - it hangs plumb at x 948.4 from row 482 to the shoulder line (row 548);
   - the shift then tapers to 0 by row 580, so the curled crimson tip on the shoulder is unchanged.
   - Shift by row: 444: +1.2 / 484: +5.6 / 516: +9.2 / 548: +10.5 / 564: +5.2 / 580: 0 px.
9. **Re-stamped highlights.** The pupil catchlight (773, 374) -> (786, 367), peak luma 132.7 -> 132.7, and the nose glint (836, 413) -> (845, 412), peak luma 243.8 -> 244.4.
10. **Everything else untouched.** Every pixel outside the touched masks is copied from the input.
    - 153,543 px changed, all inside x 559-1167, y 0-580.
    - Outside the masks the output is byte-identical.

## Warp amounts

| Part | Before | After |
|---|---|---|
| Crown spike | (883, 72) | (925, 77), 42 px right |
| Hair, row 260 | x 621-1063, centre 842 | x 639-1051, centre 845 |
| Hair, widest row | | y 311, x 611-1051, centre 831; body midline about 840 |
| Irises (rotation of the measured centres) | (775.9, 375.5) / (898.7, 363.4) | (788.3, 369.2) / (911.8, 369.2) |
| Chin tip | | moves under 1 px (pivot) |
| Nape tips, lowest point, his right / his left | y 516 / 506 (10 px apart) | 509 / 512 (3 px apart) |
| Strand, choker height | x 937-948 | x about 942-955, 43-49 px outside the choker end (899) |

The strand is plumb (centre 948.4 ± 0.1 over rows 482-548, lean 0.0 deg).

**Rigid check.** Aligning the face region of the output to the input finds a rotation of 5.578 deg with correlation 0.9997. The pivot maps to (846.00, 500.00). The face itself is unchanged apart from resampling.

## Measurements

Made with `v3/tools/measure_level.py` (the measure-step detectors with widened windows, run identically on input and output). JSON: `measure_before.json`, `measure_after.json`. Roll sign: + = image-right higher.

**Roll, after.**

| Measure | Roll (deg) |
|---|---|
| Eye corners, outer | 0.15 |
| Eye-opening midpoints | 0.54 |
| Iris circles | 0.74 |
| Eye corners, inner | 1.66 |
| Vampire bites | -0.85 |
| Lobe hoops | -0.74 |
| Jaw-V mirror axis, y 440-500 | 0.4 (rms 1.08 px) |
| Jaw-V mirror axis, y 455-500 | 0.3 (rms 1.20 px) |
| Jaw-V side-line bisector | 0.4 |

- These automatic detectors have about ±0.7 deg pixel noise: on the input they read the inner corners at 7.02 against the manual 5.58.
- Since the rotation is exact, the residual from the measure step's manual input angles is: iris +0.01, outer corners +0.28, inner corners 0.00, eye midpoints +0.21, brows +0.17. **Eye line 0 ± 0.3 deg.**
- The lobe hoops (-0.57) and bites (-0.75) were drawn slightly flatter than the eyes.

**Jaw axis.** Vertical (0.3-0.4 deg) through x 848.75 at y 450. The neck centre is 849, against a target of x 848 ± 2.

**Turn: not changed by this method.**
- The nose glint, septum, lips, bites and chin sit 4.0-7.5 px (mean 5.9) left of the levelled jaw axis; the eye midpoint is +1.7.
- That is the same drawn lower-face offset as before (the measure step found 3-6 px, mean 4.6), a turn read of about 2.5-3.4 deg toward his right.
- This method keeps the face exactly as drawn. If he still reads turned, the follow-up is plan step 7: a graded shift of about 4 px to the right on the nose, septum and chin. Or the mouth job centres the new mouth at x about 848.

**Gaze: unchanged (rigid).**
- Detectors after: his right iris 0.60 along the opening from the outer corner (6.4 px toward the nose), his left 0.52 (1.4 px).
- Vergence about 3.9 px per eye; conjugate shift +2.5 px toward image-right.
- Before, with the same detectors: 3.1 / +1.5. The difference is corner-detection noise.
- He looks at the viewer with the canon slight convergence.

**Line crispness.** The strength of the top 2% of edges, before -> after (same content):

| Region | Before | After | Change |
|---|---|---|---|
| Eyes and liner | 889.4 | 879.2 | -1.1% |
| Lower face | 780.1 | 772.4 | -1.0% |
| Hair top | 657.9 | 653.2 | -0.7% |
| Ear | 806.2 | 789.8 | -2.0% |

The darkest line luma stays within 1 level. At 4x no halos, seams, ghost outlines or doubled strands are visible: see `look_4x.png` (neck, strand, his right hair edge, before | after). The backdrop fill sits within about 1 level of the backdrop around it, and at 10x contrast its mottle matches.

## Files

`front.png`, `face_2x.png` (before | after face at 2x), `full_thumb.png` (before | after full body at 0.25x), `look_4x.png`, `level_A_info.json` (all script numbers), `measure_before.json`, `measure_after.json`.
New tools in `v3/tools/`: `level_A.py`, `measure_level.py`, `landmarks_lv.py` (landmarks.py with widened windows), `jaw_axis_lv.py` (jaw_axis.py with the row range as arguments).

## Not done here, and caveats

- **Strand above the jaw.**
  - The strand is plumb only where it hangs free, from y 482 down. From where it leaves the temple to the jaw (final y about 350-460) it stays rigid with the head and lies along the cheek edge as drawn, leaning about 12.7 deg on screen. It eases to vertical over y 460-482.
  - Hanging it plumb from y 400, as the plan suggested at x 953, would uncover drawn cheek-edge, ear-front and lobe-hoop pixels it now covers. Those would have to be redrawn, which this method avoids.
  - `--plumb-x` only sets the free part's x.
- **Measure-step jaw-axis numbers.** The jaw-V mirror-axis values of 5.2/5.5 could not be reproduced from the saved `jaw_axis.py` and `raw/j_outline.json`: they give 1.0-1.1 with rms 2.4-3.4 px on the input. On the levelled output the same fit is clean (rms 1.1 px).
- **Piercings.**
  - This run used the unlevelled fly_closed front, without the piercing recipe. The intended order is: piercings on the unlevelled front, then `level_A.py`.
  - The script re-stamps only the catchlight and nose glint. The four black beads ride in the head layer and are resampled once, so re-stamp them procedurally at the moved centres afterwards if they need to be crisp.
- **Re-running after the mouth job.**
  - The script finds the strand, jaw cut, choker, catchlight (±4 px around (773, 374)) and nose glint (±4 px around (834, 414)) from the input itself.
  - The jaw cut scan starts at y 478, so a new mouth or bites reaching below y 478 between x 808 and 889 would need that start moved down.
  - Check `level_A_info.json` (`jaw_on_neck`, `strand`, `outside_touched_identical`) after each re-run.
