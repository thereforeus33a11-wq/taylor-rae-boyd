# fix16 chest: notes (round 2 = current files)

Round 2 fixes the review findings on round 1. Only the front view changed, bare and clothed.
The head, neck, hair, collar and logo are untouched. No AI image model was used.
Round 1 files are kept in final/. Round 2 code is in r2/tools.

## Delivered (fix16/chest/)

- clothed_v16chest.png md5 db96ca901a89c47f58c7378cc937243b
- bare_v16chest.png md5 1a0ad0612526af487633c1fcb2e8db45
- mask_v16chest.png (union, 34889 px, x 643-957, y 505-659), mask_bare_v16chest.png (34000 px), mask_clothed_v16chest.png (15740 px)
- clothed_v16chest_shade0.png: fallback without the new shirt shadow. It also passes qgate.
- compare_3x_v14_r1_r2.png, gestalt_1x_r1_r2.png, gestalt_1p5x_r1_r2.png: v14, round 1, round 2
- compare_3x_v14_v16chest.png, band_6x_v14_v16chest.png, levels_front_side_v16chest.png, gestalt_1x/1p5x_v16chest.png, upper_pole_stretch_v16chest.png (refreshed)
- qgate_bare_v16chest.json, qgate_clothed_v16chest.json, check_v16chest.json (refreshed)

## What round 2 changed

1. Sleeve specks (quality, medium). Fixed. The cause: v14 hem curves read garbage at x < 648, so the clothed copied bare pixels there. The curves are now clamped. (643,554), (643,555) and (957,555) are v14 again. 0 clothed px change at x < 648 or x > 952 above y 600.
2. Lateral S-wobble (quality and anatomy, medium). Fixed. The bulge is gone. The contour leaves v14's line at y 583, its slope eases to 0 by y 592 (one inflection, as v14's line already bends), then one convex superellipse quarter runs to the lowest point (717, 651). It fits target.json with 0.8 px rms. The ink edge x now only grows from y 588 to 628.
3. Fold ink (anatomy and clothed, medium). The medial third is open. The stroke ends at x 760 (y 642), 12 px below the tan line, so it never reaches the strip. It thins to nothing over the last 30 px. Width 3.0 at v14's line, 2.5 down the side, 1.9 at the bottom. The lowest point stays at 651. The lower-pole crescent closes with the stroke, and past the stroke end the lit tan fades into the chest tan, so no shading edge carries the old hook either. Same in clothed (clothed = bare there).
4. Dark lateral crescent (quality, low). Fixed. The core crescent now tapers to a point up the lateral side (0 at y 612, full by y 642). The flat dark band next to the ink is now 2 px, not 5.
5. Hem band elbow (quality, medium). Fixed. The arch now leaves v14 at x 668 with v14's value and slope. It has constant curvature up to the apex (radius 71 px), then a gentler curve to the centre. The 31 degree turn is spread over 44 px. Columns 668-694 use per-column v14 band profiles (the maroon armpit shading is kept), then the +-8 median. No bright line where the side wedge meets the band (x < 676), as in v14.
6. Band thickness (clothed, low). Fixed. The band is v14's own thickness, 13.75 px perpendicular, so it no longer pinches at the join.
7. Shirt form (crossview, anatomy and clothed, medium). New. The drag blades and the lens are gone. One flat shadow in v14's lighter shirt step (202,198,207), 4x AA, with v14 shirt grain, darken-composited so v14's wedge and creases stay. Its top edge is the terminator under each breast's lit dome: it rises round the lateral side into a crescent that meets v14's side wedge, sits about 6 px above the hem under the apex, and rises between the breasts to a cusp at (800, 575). So the shirt reads as two round lit forms with shadow under and between them. Shirt luma p5/p25/p50 over the bust is now 199.9/233.2/235.2 (v14 232.3/234.3/235.4; side 192.7/226.4/237.3).
8. Logo. The shadow edge stays at y >= 590.6 over x 684-773, the mirror of the logo box, so the logo box (x 828-915, y 528-589) has 0 changed px.
9. Bright line. Under the shirt shadow the hem's bright line is toned 60 % toward the shadow. It reads as a lit hem rim, not a white ghost edge.
10. Medial flank trough (anatomy, low). Softer: the rim term went from 30 to 18. At row 575 the trough is 191 (round 1: 186).
11. Clothed below the band (quality, nit). The clothed takes the bare paint only where the bare changed (plus 2 px). Elsewhere v14's clothed pixels stay. The left-only block at x 680-800, y 655-676 is gone.

## Gates (round 2)

- qgate bare PASS: a1 1.523 (ref 1.516), a2 1.639 (limit 1.751), a3 12.9, b1 1.062 on 30 tiles, c +0.4 %, d 0, e 3/0.
- qgate clothed PASS: a1 1.444 (ref 1.395), a2 1.587 (ref 1.580), a3 12.9, b1 0.985 on 61 tiles, c -1.5 %, d 0, e 1/0.
- qgate shade0 fallback PASS (b1 0.985 on 71 tiles).
- 0 px changed outside allowed_mask, 0 above y 505, 0 in the logo box.
- Bare mirror about x = 800: 0 px differ where v14 is symmetric.
- Clothed = bare below the band on every changed px (max difference 0). Overall max 1, which is v14's own.
- Band against v14 (x 690-910): top ink 1.60 vs 1.61, bottom ink 2.84 vs 2.78, core luma 11.9 vs 13.7, edge 1.36 vs 1.48. The bright-line count is 0 % by design (it is toned under the shadow; v14 itself had 70 %).
- Deterministic: re-running paint.py gives the same md5.

## Levels (front px, left breast; right is the mirror)

| item | target | round 2 | round 1 |
|---|---|---|---|
| visible top (x 709-720) | 535 +- 4 | 535 | 535 |
| nipple | 579 | 579.7 | 579.7 |
| hem top / bottom at the apex | 605 / 618 | 605.0 / 618.8 | 604.9 / 618.1 |
| tan line | 627 +- 2 | 627.6 | 627.0 |
| fold, lowest | 651 +- 2 | 650.9 | 650.9 |
| width (outline / visible at y 593) | 132 +- 3 | 130.1 / 129.6 | 131.0 / 129.4 |
| top to fold | 116 +- 4 | 115.9 | 115.9 |

## How to rebuild

1. python r2/tools/paint.py (uses r2/work/proxy.npz and band_calib.json, copied from final/work)
2. python r2/tools/paint.py --tag shade0 --params r2/var/shade0.json (fallback)
3. python r2/tools/check.py, then python tools/qgate_chest.py <image> --json <out>
4. python r2/tools/deliver.py (sheets and copies)

## Still open

- The front bust is level-matched with the notch anchor. With the crown-sole fit it sits 7-9 px low, with the head fit 15 px (G1-C front torso compression). Not changed here.
- Strip is 9 px against a 13.8 px band (0.65x). That is the v15 9 px rule.
- The lower-middle of the bare breast is about 199 luma, a little darker than v14 (205) and the side breast. A brighter dome (k_dome 10.5) was tried and passes, but was not adopted.
- The right nipple (892, 580) sits on the E of DELIVERY. The v15 logo move (G7) has to settle this before the K5 bumps go on.
- v15 still to do: logo move G7, K5 piercings and shirt bumps, the soft crop-tan ramp, the PALE_R retone.
- The expression and viseme sheets and the rig still use the v14 chest.

---

# Round 1 notes (superseded, kept for the record)


The front chest now matches the side view in size, shape and levels.
Only the front view changed: bare and clothed.
The head, neck, hair, collar and logo are untouched.
No AI image model was used. Every pixel comes from code in final/tools.

## Outputs (fix16/chest/)

- clothed_v16chest.png, bare_v16chest.png
- mask_v16chest.png (changed pixels, union), mask_bare_v16chest.png, mask_clothed_v16chest.png
- compare_3x_v14_v16chest.png: v14 against the new chest, clothed and bare, x 620-980, y 490-690, 3x
- levels_front_side_v16chest.png: v14, the new chest and the side view, aligned, with the target levels and the measured levels
- band_6x_v14_v16chest.png: the hem band and tan line at 6x
- gestalt_1x_v16chest.png, gestalt_1p5x_v16chest.png: v14, the new chest and the side view, Lanczos
- upper_pole_stretch_v16chest.png: the upper slope, contrast stretched
- qgate_bare_v16chest.json, qgate_clothed_v16chest.json, check_v16chest.json
- final/: tools, work files, compare_bare_3x.png, compare_clothed_3x.png and the FOLDS=0 build (clothed_v16chest_folds0.png)

## Levels (front px, left breast; the right breast is the mirror)

| item | target | new | v14 |
|---|---|---|---|
| visible top (x 709-720) | 535 ± 4 | 535 | 545 |
| nipple | 579 | 579.7 | 579 |
| hem top / bottom at the apex | 605 / 618 ± 1 | 604.9 / 618.1 | 600 / 613 |
| tan line at the apex | 627 ± 2 | 627.0 | 623 |
| fold, lowest | 651 ± 2 | 650.9 | 645 |
| width | 132 ± 3 | 131.0 outline, 129.4 at y 593 | 133 |
| top to fold | 116 ± 4 | 115.9 | 100 |

The side view's levels were mapped with the chest transform from align.json (y_front = y_side + 5.187).

## Gates

- qgate_chest.py, bare: PASS. a1 1.52 (ref 1.516), a2 1.618 (limit 1.751), b1 1.149 on 28 tiles (need 25), c +0.40 %, d 0, e 3/0.
- qgate_chest.py, clothed: PASS. a1 1.448, a2 1.587, b1 0.992 on 68 tiles, c -1.46 %, d 0, e 4/0.
- The FOLDS=0 clothed build also passes.
- Band against v14 over x 690-910:
  - top ink weight 1.61 against 1.61;
  - bottom ink weight 2.83 against 2.78;
  - top ink core luma 11.9 against v14's 13.7;
  - edge width 1.46 against 1.48;
  - bright line on 95 % of the columns;
  - the weight change across the x 668-693 join is the same as v14's own.
- 0 px changed outside allowed_mask.png. 0 px changed above y 505. 0 px changed in the logo box.
- Below the band, clothed = bare (max difference 0).
- Mirror: the bare chest is an exact mirror about x = 800 (pixel i ↔ 1600 - i). The exceptions are the 57 px where v14 itself is not mirrored, plus a 2 px ring around them. They are at the arm line (x 640-659, y 550-559) and a few fold-line px. The clothed shirt is not mirrored, because v14's shirt grain and logo are not.
- Deterministic: re-running proxy.py and paint.py gives the same md5 values.
  - bare 774d3e3c60cb41011461494e2e710939
  - clothed 3939070de7b1033276e498be6ef98aa7
- Upper slope: the largest luma step along a column from y 505 to 545 is 1.0. There is no ring.

## Steps

1. Copied B's curves.py, proxy.py and paint.py to final/tools and changed the copies. B/ was not written to.
2. `python final/tools/proxy.py` builds the side-derived height field (work/proxy.npz).
3. `python final/tools/band.py` calibrates the C band renderer on clean shirt and skin (work/band_calib.json).
4. `python final/tools/paint.py` paints the left half, then runs the same code on the mirrored image for the right half. It then copies the left half onto the right where v14 is mirrored.
5. `python final/tools/paint.py --tag folds0 --params final/work/p_folds0.json` makes the FOLDS=0 build.
6. `python final/tools/check.py` measures the levels, mirror, masks and clothed = bare.
7. `python final/tools/deliver.py` makes the sheets and copies the outputs here.
8. `python tools/qgate_chest.py <image> --json <out>` runs the quality gate.

Versions: Python 3.13.18, numpy 2.5.3, scipy 1.18.1, Pillow 12.3.0, opencv 5.1.0.

## What changed against B

- Upper slope: the footprint top is lower (R_UP 62, so the top is 517 and the shading leaves the wall at 535).
  - The wall residual on the upper chest is a harmonic fill, so no ring can form.
  - The dome ramps in over 15 px on the upper and medial edges.
- No facet seams. The up and down profiles blend smoothly over angle, on the profile parameters, not as a pixel blur.
- Lateral third: a gradient, not one flat shadow. At row 580 it runs from luma 179 next to the ink (x 658) to 201 at x 697.
- Lateral ink: it bulges out 2.0 px, widest at y 607. It follows v14's line down to y 590. It stays inside the torso contour.
- Lower pole: one cel terminator, offset 11-13 px inside the U.
  - It sits at y 638 at the apex column and crosses the tan line.
  - Tan below it is the tan core #C47A5F. Pale below it is the lit pale times the tan core ratio.
  - There is no deep-core band and no rim band.
- Fold ink: v14's ink colour (18, 11, 9).
  - Width 2.8 px at the join, 2.2 px at the lowest point, 1.4 px near the medial end.
  - Round taper over the last 6 px. 8x stroke, box filtered. It ends at x 782.
- Cast shadow: one flat tone (luma 158), at most 6 px tall, AA at 4x.
- Strip: lit pale, luma 196-198 at x 705-745. The strip is 9 px at the apex and 4 px between the breasts.
- Hem band: C's column renderer at 8x8, with a ±8 column median of v14's profile. B's bare pixels are used below the bottom ink.
- Shirt fill: A's clean-shirt median plus v14 grain. No row tiling.
- Shirt form:
  - one lens in the lighter step above the bright line on each breast;
  - two drag blades in v14's wedge tone, grown out of v14's lateral wedge, with tips at x ≤ 684 (mirror x ≥ 916).
- Skin grain: A's grain_field, with a flat tan donor patch, on tan fills only.

## Deviations from the plan

- Grain: A's abdomen donor made streaks in the pale skin. v14's pale skin has almost no grain (std 0.12). I used a structure-free tan patch and added grain to the tan fills only.
- Valley (11c): dropped. At 1x and 1.5x it read as a spike or decal, not as fabric.
- Lens (11b): moved just above the bright line. On top of the line it widened the measured band edge to 3.3 px.
- Cast shadow luma 158: a darker tone sat within 6 px of the fold ink and pushed bare a2 over its limit (1.774).
- Bright line width 1.6 px, not the calibrated 1.4. At 1.4 the line was present on 73 % of the columns, under the 75 % gate.
- Lateral bulge: widest at y 607, not 603. The ink stays on v14's line to y 590 to avoid a kink at the join.
- Mirror: the right half keeps its own paint at v14's 57 asymmetric px.

## Open items

- The tan crescent under the fold is 24 px tall. On the side it is 17 px. This comes from the v15 choice of a 9 px strip.
- Strip luma at x 700 is 194, 2 under the 196 aim. The lateral wrap shading reaches it.
- 1-luma high-pass ridges remain: one radial ridge, like B's, and a soft crease on the medial flank near x 780. Both are low severity.
- Shirt drape is only the lens and the blades. There is no valley.
- G1-C: with a head-aligned fit the front bust sits about 15 px low (front torso compression). Report it for the crown-aligned turnaround sheet.
- v15 still to do: logo move G7, K5 piercings and their shirt bumps (not added here), the soft crop-tan ramp, and the PALE_R retone.
- The expression and viseme sheets and the rig still use the v14 chest. Rebuild them from this front.
