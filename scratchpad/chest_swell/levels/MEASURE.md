# Chest swell levels: measurements (8 Dec)

Three swell levels, s1 to s3, for the front and his-left views. Each one is built from the approved flat canon. Every number below was measured with code: `tools/measure_levels.py`, with raw output in `levels/measure.json`. The levels were built with `tools/solve_side.py` and `tools/solve_front.py` (parameters in `side_w.json` and `front_params.json`).

- **Files:** `levels/<s1|s2|s3>/front.png` and `hisleft.png`. All six are 1664x2496 RGB with the canon framing.
- **Side by side:** `levels/compare.png` shows flat | s1 | s2 | s3 | old, with the same front-chest and his-left-chest crops at 1x and half scale.
- **Method:** deterministic pixel work only. No generative editing was used, so the spend is $0.
- **Canon unchanged:** the canon files in `final/` were only read, never written.

**Rebuilding:** run `python3 solve_side.py && python3 solve_front.py && python3 measure_levels.py && python3 make_compare.py` from `tools/`. Re-running it gave byte-identical level files; I checked the md5s.

## Summary per level

| Level | Side bow (px) | Bow peak y | Front tee width at y 790 (px) | Front print shift, max (px) | What you see |
|---|---|---|---|---|---|
| flat (canon) | 9.4 | 677 | 288 | 0 | flat, faint pec softness |
| **s1** | **16.0** | 692 | **290** | 0.66 | a hint of fullness; in front almost only the tone under the pecs changes |
| **s2** | **21.9** | 693 | **292** | 1.26 | soft, slightly full pecs; two gentle lobes show in front |
| **s3** | **28.0** | 707 | **294** | 1.88 | fullest soft chest; still reads as pecs, with no mound outlines, cleavage or crease |
| old bust | 71.7 | 725 | 296 | (n/a) | bust (reference only) |

## His left (side profile)

How it was measured:
- The front contour is the first run of at least 4 non-background pixels from the left in each row. This is the same method as `chest_flat/review_r2/prof.py`.
- The chord is the one the flat review used: (768,600) to (662,835).
- The flat canon reproduces the review's numbers exactly: 9.36 px at y 677, and the same deviation list.

| Measure | flat | s1 | s2 | s3 | old |
|---|---|---|---|---|---|
| Bow, perpendicular to the chord (px) | 9.36 | 15.95 | 21.92 | 28.02 | 71.66 |
| Bow, horizontal (px) | 10.27 | 17.50 | 24.05 | 30.74 | 78.62 |
| Largest inward deviation (px) | -0.82 | -0.82 | -0.82 | -0.82 | +1.41 |
| Largest 2nd difference, y 606-830 (px) | 2 | 1 | 2 | 2 | 3 |
| Lean, through the contour at y 600 and y 835 (deg) | 24.28 | 24.28 | 24.28 | 24.28 | 24.28 |

- **Inward deviation:** -0.82 px is the canon's own value at the same spot. The swell adds no concavity anywhere.
- **Second difference:** over all rows the largest is 7. That is at the neck/tee-top corner, y 602-603, where all five versions are identical canon pixels.

Deviation from the chord every 15 rows (y 600, 615, ... 825):
- s1: 0, 4.8, 7.7, 10.7, 11.8, 14.7, 15.9, 15.2, 13.6, 11.0, 9.4, 8.7, 7.1, 5.5, 2.1, 0.5
- s2: 0, 5.7, 8.6, 13.4, 15.4, 19.3, 21.3, 21.5, 19.9, 18.3, 16.7, 14.2, 11.7, 8.2, 3.9, 1.4
- s3: 0, 6.6, 10.5, 15.2, 19.1, 23.9, 26.8, 27.9, 26.3, 24.7, 22.2, 20.6, 16.2, 11.9, 5.7, 1.4

**Geometry.**
- The target outline is flat + w x (old - flat), with w = 0.130 / 0.233 / 0.333 for s1 / s2 / s3. The flat-to-old gap is smoothed with sigma 3 rows. It tapers to 0 at the tee top (y 598-616) and into the original hem (y 812-836).
- The flat canon's pixels are pushed forward by up to 9.6 / 17.2 / 24.5 px, using a per-row stretch with slope 1 at both ends:
  - the outline, rim light and halo move rigidly;
  - the back of the band is the same protected limit the flat build used, so the sleeve, arm, shoulder and hair strand are untouched.
- The swell only covers background and never exposes any, so there is no ghost of an old outline.

**Changed pixels, compared with the flat canon:**

| | s1 | s2 | s3 |
|---|---|---|---|
| Any change: pixels | 18,448 | 21,416 | 23,391 |
| Any change: box | x 659-826, y 601-832 | x 657-826, y 601-833 | x 656-827, y 600-833 |
| Changed by more than 8 levels: box | x 662-804, y 604-829 | x 660-808, y 602-830 | x 661-813, y 602-831 |
| Everything outside the box identical | yes | yes | yes |

**Identical crops (SHA-1), all three levels:**
- head, face, piercings and choker (0,0,1664,594);
- sleeve, arm and butt (833,0,1664,2496);
- below the hem (0,842,1664,2496);
- the background far in front (0,0,593,2496).

No red-hair pixel changed. The neckline, its two torn slits and a strip of upper-chest skin (x 780-800, y 601-644) come forward with the chest surface, and the slits are slightly less squeezed than in the flat.

**Background in front of the new edge.** These are distance-matched against the canon at the same distance from its own edge:

| Distance from edge | Level mean (s1 / s2 / s3) | Canon mean | Level grain, high-pass sigma 1.5 (s1 / s2 / s3) | Canon grain |
|---|---|---|---|---|
| 5-14 px | 180.1 / 179.6 / 179.3 | 180.9 | 1.17 / 1.14 / 1.12 | 1.57 |
| 14-30 px | 177.1 / 177.1 / 177.2 | 177.6 | 0.41 / 0.41 / 0.40 | 0.42 |

The background is the canon's own pixels, apart from a 6 px halo strip that moves with the edge and a 6 px cross-fade. At 6x contrast (`look/side_bg6x_s3.png`) no seam shows. It is a little cleaner than the canon's streaky near-edge background, because the new edge now covers part of it.

## Front

**Width.** Measured with the same method as `review_r2/width2.py` (scanning out from x 840).

| y | flat | s1 | s2 | s3 | old |
|---|---|---|---|---|---|
| 780 | 327 | 328 | 330 | 331 | 350 |
| 785 | 290 | 292 | 294 | 296 | 324 |
| **790** | **288** | **290** | **292** | **294** | **296** |
| 795 | 287 | 287 | 287 | 288 | 289 |
| 800-805 | 282 / 271 | same | same | same | same |

**Edges.**
- Both tee sides move outward only. Image-left moves at most 2 / 3 / 5 px; image-right at most 1 / 2 / 3 px. No edge pixel moves inward.
- The largest 2nd difference of either edge is 1 px at every level, the same as the canon.
- The easing runs over rows 767-801 (image-left) and 777-798 (image-right). It ends before the hem corners, which stay byte-identical.

**Wedge background.** Only 25-37 background pixels more than 2 px from the edge changed, by at most 6 levels. These are where the halo cross-fades. The far side of each wedge (the sleeve tip and the arm line) is never touched.

**Width-table artifact at y 770.** At y 770 the width reads 375 instead of 347. This is not a widening. The wedge between the torso and the sleeve tip was only 3 px wide there, and the narrower gap no longer counts as background, so the scan runs on to the sleeve. The wedge tip now starts 1-2 rows lower.

**Shading.** Low-frequency fabric tone, in levels: a blur with sigma 10, fabric only, print masked out.

| Sample point | flat | s1 | s2 | s3 | old |
|---|---|---|---|---|---|
| his-right lobe (770,725) | 32.8 | 33.9 | 35.3 | 36.6 | 34.1 |
| his-left lobe (915,725) | 29.7 | 31.0 | 32.2 | 33.4 | 32.3 |
| sternum (842,725) | 27.1 | 28.0 | 28.8 | 29.4 | 29.1 |
| under his-right lobe (770,800) | 19.5 | 18.3 | 16.9 | 15.8 | 15.3 |
| under his-left lobe (915,800) | 20.3 | 19.0 | 17.2 | 15.6 | 17.2 |
| sternum, low (842,795) | 21.9 | 21.7 | 21.4 | 21.1 | 20.1 |

- The lobes get lighter and the tone under each pec gets darker, step by step. The sternum stays level, so there is no cleavage cue.
- The multiplier applied to the fabric stays in the range 0.88-1.11 (s1), 0.74-1.21 (s2) and 0.59-1.31 (s3). Nothing is crushed to black.

**Print.**
- Each letter's y extent stays within 1 px of the canon. Letter tops and bottoms, flat → s3:
  - E 672-780 → 671-780
  - R 682-772 → 681-772
  - A 674-774 → 673-773
  - S with tick 671-788 → 671-787
- Edge sharpness (mean gradient along the stroke edges) is 221.3 (flat) against 220.4 / 217.6 / 215.7 (s1 / s2 / s3). That is at most -2.5%, from cubic resampling.
- Mean print brightness is 120.1 against 120.1 / 119.9 / 119.7 (s1 / s2 / s3).
- **S tick:** the S and its tick form one connected component (luminance > 60, x 884-920, y 660-692) in the flat and in every level. The only other component in that box is 3 px of the last E, clipped by the box edge, and the canon has it too.

**Changed pixels, compared with the flat canon:**

| | s1 | s2 | s3 |
|---|---|---|---|
| Any change: pixels | 38,001 | 43,988 | 46,505 |
| Any change: box | x 668-1004, y 640-823 | x 666-1006, y 632-825 | x 665-1007, y 627-827 |
| Changed by more than 8 levels: box | x 687-987, y 665-799 | x 684-988, y 665-800 | x 680-991, y 664-805 |
| Everything outside the box identical | yes | yes | yes |

All boxes sit inside the flat build's own box (x 660-1013, y 618-833).

**Identical crops (SHA-1), all three levels:**
- head, face, all piercings and choker (0,0,1664,600);
- both arms and gloves;
- midriff, navel skull, hips, jeans and boots (0,850,1664,2496). This includes the open-fly area, which is untouched;
- neckline band (640,560,1060,617);
- both sleeves;
- hem band (640,834,1060,880).

## How the front was built (`tools/swell_front.py`, `tools/pec_lobes.py`)

1. **Print and panel warp (geometry).** The flat build had moved the canon print by a smooth field, from the old print positions to the flat ones (`chest_flat/front/pt/v2_flow.npy`). Here the panel is moved back a fraction p = 0.18 / 0.34 / 0.50 of that field, so the print follows the surface by 0.7 / 1.3 / 1.9 px. The field fades to 0 well inside the panel edge, so the neckline band, sleeves and hem are not resampled.
2. **Side easing (geometry).** A per-row outward push of each tee side edge, shaped as a smooth bump. The edge, its outline and its halo move rigidly, and the tee interior stretches over 30 px.
3. **Low-frequency tone.** Two parts:
   - The old-minus-flat fabric difference at gain g = 0.24 / 0.45 / 0.67. It is measured only on fabric that is fabric in both images, with both prints and all ink lines excluded. It is blurred with sigma 12 and soft-clipped at 4.5 levels, so the old's strong rim-light crescent cannot come through as a highlight.
   - A soft two-lobe pec field, anchored on the flat build's own lower-pec line and rounded a little per lobe as the level rises:
     - the shade under each pec starts over 12 px and fades over about 18 px, so it is never a line;
     - it fades out at the sternum and at the armpit;
     - a broad lift sits on each lobe.
   - Print strokes are protected and keep their pixels.

Never done: no line art, outline or print pixel was alpha-blended between the flat and the old.

## Honest notes

- **The front cues are soft by design.** On a black tee the front reads mostly through tone, so at 1x the s1 front is barely different from flat. s2 and s3 show two gentle lobes and a soft darker zone under each pec. They are clearest with the darks lifted (`look/front_levels_b3.png`).
- **The side profile carries most of the swell, as in the flat set.** The front cues scale with the side bow: front strength = (bow - 9.4) / 18.6 = 0.35 / 0.67 / 1.0, so each front matches its side level.
- **Why the lower curve is a shading field rather than taken from the old.** The old's lower curve is an arch: highest at the sternum and falling toward the sides. That is the bottom edge of a bust, the opposite curvature to a pec line. Interpolating toward it would have muddled the shape. So the soft lower curve is the shading field described above, based on the flat build's own pec line. The broad lighting still comes from the old's low-frequency shading.
- **The s3 side tents slightly.** Below the fullest point, the s3 tee falls nearly straight down to the original hem tooth. That is how a tee hangs off a fuller chest, and the bend into the hem tooth is smooth (largest 2nd difference 2 px).
- **Some print-edge pixels change slightly.** At s3 about 5% more pixels around the letters pass luminance 60. This comes from the lift on the fabric between the dry-brush strokes. The letter shapes, sizes and brightness are unchanged.
- **Out of scope:** his right and the back were not built in this pass. His right would mirror the his-left method with the same w values.
