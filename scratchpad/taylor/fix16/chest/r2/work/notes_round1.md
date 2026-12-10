# fix16 chest: final notes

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
