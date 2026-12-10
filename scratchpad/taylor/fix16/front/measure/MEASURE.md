# Front face: v14 measurements and shared tools (fix16, Measure step)

Scope: the FRONT view head only. Source images: `fix14/front/clothed_v14.png` and `bare_v14.png` (1696x2528).
L = IMAGE-left (her right side). R = IMAGE-right (her left side). Coordinates are image pixels, x right, y down.
No image model was used. Nothing in fix14, fix15 or the repo was changed.

## 0. Files

Tools (`fix16/front/tools/`):
- `qgate.py`: the M1c quality gate. `python qgate.py <cand.png> [--ref REF] [--mask MASK] [--json out.json] [--dots dots.png]`.
  The reference defaults to v14 clothed, or v14 bare when the file name contains "bare". The exit code is 0 only on PASS.
- `straight.py`: the square-on check. `python straight.py <cand.png> [--landmarks lm.json] [--json out.json] [--overlay out.png]`.
  The json format is documented in the file header (and in section 9 below).
- `make_mask.py`: rebuilds `measure/allowed_mask.png` and its overlays.
- `make_targets.py`: rebuilds `measure/target_landmarks.json` and `target_outline.csv` from `v14_landmarks.json`.
- `validate_qgate.py`: re-runs qgate on the validation set (section 7) and writes `measure/validate/summary.json`.

Data (`fix16/front/measure/`):
- `v14_landmarks.json`: hand-checked v14 landmarks. One set serves clothed and bare (section 3). Picture: `v14_landmarks_overlay.png`.
- `target_landmarks.json`, `target_outline.csv`: suggested square-on positions (section 8). Picture: `target_landmarks_overlay.png`.
- `v15face_landmarks.json`: used only to validate straight.py. Picture: `v15face_landmarks_overlay.png`.
- `allowed_mask.png`: white = may change. Pictures: `allowed_mask_overlay_clothed.png`, `allowed_mask_overlay_bare.png`.
- `v14_freckle_dots.json`: the 83 freckle dots qgate finds on v14 (position, area, contrast).
- `qgate_*.json`, `straight_*.json`: the tool results for v14, v15face and the target.
- `validate/`: test images (blurs, rotations) and `summary.json`.
- `z/`: zoom crops used for the hand annotation (a_* = v14, b_* = v15face).

## 1. Figure axis

**x = 800.0.**
- Neck edges (skin side): 756.5 and 843.5 at every row from y 424 to 452. Centre 800.0. Neck width 87.
- Collarbone notch: (800.0, 482.5).
- Shoulders: the silhouette at y 470 spans 567-1033, at y 520 it spans 555-1045. Centre 800.
- The gap between the legs at y 1300 is centred near 800.

## 2. Roll and yaw cues (from `straight_v14_clothed.json`)

### Roll (negative angle = the line rises toward image-right; the head tilts toward image-left)

| cue | v14 |
|---|---|
| eye line, iris centres (749.5, 275.1) to (852.5, 266.1) | **-4.99 deg** (R iris 9.0 px higher) |
| outer eye corners (721.0, 269.5) to (877.5, 256.5) | -4.75 deg |
| inner eye corners (L is hidden, estimate) | -7.4 deg |
| liner wing tips (699.5, 260.5) to (898.5, 249.5) | -3.16 deg |
| brow outer ends (707, 241) to (888, 228) | -4.11 deg |
| mouth line (793.0, 358.0) to (833.0, 353.3) | **-6.70 deg** |
| visor brim tips (667, 230) to (910, 190) | about -9.3 deg |
| face midline, iris midpoint (801.0, 270.6) to chin (803.0, 405.5) | **+0.85 deg from vertical** (nearly upright) |
| skull top arc (column pairs 760/880: y 92/91; 720/920: 116/116; 700/940: 138/138) | **level** |
| neck lines | vertical, centred on 800 |

Finding: the roll is in the features (eyes, brows, mouth) and in the visor. The skull, the neck and the face's own vertical axis (eyes to chin) are upright.
So a rigid 5 degree rotation of the whole face is the wrong fix: rotating about the iris midpoint pushes the chin about 12 px left; rotating about the chin pushes the eyes about 12 px right.
De-roll the features in place instead (each eye with its brow, the mouth), and re-draw the jaw symmetric.

### Yaw (turn). The cues do not agree on one direction. This mismatch is what reads as "glitching".

| cue | v14 | reads as |
|---|---|---|
| iris widths (bright disc / with dark ring) | 28 / 28 px, 30 / 30 px | no turn |
| iris visible heights | L 19, R 21 px (the L upper lid sits lower) | lid asymmetry, not a turn |
| eye outer corners from the face midline (de-rolled) | L 79.6, R 77.4 | slight turn toward image-right |
| cheek half-width at eye-nose height (de-rolled, target_outline.csv v 31) | L 87.3, R 85.0 | slight turn toward image-right |
| cheek half-width at nose-tip height (de-rolled) | L 82.8, R 88.6 | turn toward image-left |
| cheek half-width at mouth height (de-rolled) | L 64.7, R 74.2 | turn toward image-left |
| nose tip from the face midline (de-rolled) | -16.6 px | turn toward image-left |
| mouth centre from the face midline (de-rolled) | +4.6 px | turn toward image-right |
| chin from the face midline (de-rolled) | -9.8 px | turn toward image-left |
| brow inner ends from the face midline (de-rolled) | L 30.1, R 16.2 | R brow reaches 14 px closer to the centre |
| skull top centre | x 820 (20 px right of the axis) | the face sits left inside the head |
| visor centre (crown peak, brim tips) | x 785-789; its image-left side band shows | turn toward image-left |
| hair silhouette at y 300 | L edge 153 px, R edge 187 px from the axis | more hair mass on the right |

In the image frame (what the user sees): nose tip **-10.5 px** (left of the axis), mouth centre **+13.0 px** (right), chin **+3.0 px**, eye midpoint +1.0 px.
Cheek width ratio (axis to outline): 0.95 at y 300 (L 85.3, R 89.8), **0.83** at the nose tip y 330 (L 78.2, R 94.0), **0.80** at the mouth y 356 (L 61.0, R 76.8). R is wider.
Jaw mirror error (L outline mirrored about x 800 vs R outline, mouth to chin): rms **14.5 px**, max 15.7 px (R side wider and lower).
Gaze: both irises sit right of centre. R iris is 3.0 px right of its opening centre (5.1 % of the eye width). Outer-corner method: the irises sit 1.1 px toward image-right on average. She looks slightly to image-right.

## 3. Clothed vs bare heads

- Below the visor's cast shadow, the face is pixel-identical: eyes, brow ink, freckles, nose, mouth, jaw, wedge, neck (at most 1 level of difference, at rows 432-439 in the neck shadow).
- The skull and hair silhouette, including the ahoge, are identical.
- Clothed only: the red visor (changed area x 649-939, y 89-255) and its shadow on the hair and forehead.
  The lowest changed row per column: x 640: 245, 660: 255, 680: 251, 700: 241, 720: 233, 740: 221, 760-780: 214, 800: 217, 820: 220, 840: 227, 860: 231, 880: 230, 900: 223, 920: 220.
  So the shadow edge reaches the brow line and is lower on the image-left. It follows the roll too and must be made level and centred.
- Bare only: lit hair crown strands with white highlights where the visor is (about y 170-200), and a lit forehead.
- So: build one face and use it in both images. Then handle the visor (clothed) and the hair under it (bare) separately, as v14 does.

## 4. Which half is cleaner

| feature | cleaner side | why |
|---|---|---|
| eye | **R** | Fully visible. The L inner corner is hidden under the hair lock (visible white ends at x 769.5). The L iris is more covered by its upper lid (19 vs 21 px visible). |
| brow | **R** | Longer (74 vs 61 px) and more complete. Both are crossed by two hair strands (L at x 715-722 and 738-748; R at x 812-816 and 868-872). |
| cheek | **R** | No lock. It has more and stronger freckles: 43 dots, mean contrast 46.6, y 284-325. L: 32 dots, contrast 35.7, y 291-347. Nose: 8 dots, contrast 48.8, y 288-310. |
| jaw | **L** | A thin tapered line, 2-3 px, from (742, 360) to the chin. R is the black wedge, 8-10 px thick, from (895, 330) to (822, 421). |
| outline at cheek | both clean | L ink at x 713-724 (y 292-336) with a pale rim band inside; R ink at x 885-896 (y 282-346). |
| neck | both | Exact mirror about x 800. The R neck line is hidden above y 421 by the wedge. |

## 5. Where the hair lock covers the face

The lock comes down from the forehead between the eyes and crosses the image-left half diagonally.
- Over the L eye: a band of three strands from x 773-799 (y 256-272) to x 769-781 (y 284). It hides the L inner eye corner.
- Across the L cheek: a band 13-16 px wide (non-skin run). Row 296: x 762-774. 304: 757-770. 316: 749-762. 328: 740-755. 336: 734-751. 340: 732-748. From y 344 down it meets the face edge, so the outline there is hidden.
  Thin strand lines also run just right of it (x 772-781 at y 298-312).
- Over the L cheek-jaw corner: rows 337-359 of the face outline are hidden (`face_L` points there are interpolated).
- Below the face: it continues over the jaw corner (x 715-745, y 340-365) and down beside the neck (x 690-745, y 365-440).
- It does not cover the nose (the nose stroke is at x 783-790) or the mouth.
This lock and the ahoge are the only allowed asymmetries. Keep the lock crossing from between the eyes to the L cheek.

## 6. Allowed-change mask (`allowed_mask.png`, built by `make_mask.py`)

- White = may change: 156,803 px, bbox x 619-1022, y 0-485.
- It covers the head, the visor, the hair framing the face down to the shoulders, and the neck down to the collarbone notch.
- Movement allowance: the union of the v14 head silhouette rotated -7..+7 deg (about (800, 400) and (800, 440)) and sheared -7..+7 deg about y 440, dilated 6 px. The background inside the ahoge curve is included.
  This allows the hair crown to shift up to about 44 px sideways at the top (needed if the skull is centred, section 2).
- Bottom boundary (`P` in make_mask.py): just above the shoulder and shirt outline (y 435 for x < 636 and x > 933), just below the hair-bottom lines (y 446-454), and down the neck to the notch at y 485, above the collarbone lines.
- Everything else must stay pixel-identical to v14: shirt, collar trim, shoulders, tan V, arms, body. qgate check (e) counts changed pixels outside the mask (tolerance 0).
- For reference: v15face changed 3,511 px outside it (the L collar corner and the collarbone area).

## 7. The quality bar (v14) and what operations cost

v14 numbers in qgate (clothed / bare):
- ink edge width, median 10-90 %: 1.470 / 1.478 px. 75th percentile: 1.596 / 1.600 px. Ink blackness (median luma at the dark end): 15.7 / 16.7.
- Laplacian variance (face box minus the wedge zone): 4145.7 / 4181.5.
- freckles in the cheek band: 83 dots, mean contrast 42.6 (both).
- skin saturation 0.4371 / 0.4363. Iris saturation 0.8756 (both).

qgate boxes: face box x 682-918, y 207-432 (v14 features plus 8 px). Cheek band x 690-919, y 276-351. Wedge zone polygon in `qgate.py` (`WEDGE_ZONE`).

Changes to the plain M1c recipe (all documented in qgate.py):
- (a) The M1c median alone does not catch v15face. Its median is only +0.08 px wider, because about half of all edges sit at the measuring floor of a 1-px anti-aliased edge.
  v15face's softness is in its softer quarter of edges (+1.1 px at the 75th percentile) and in grey ink (27.8 vs 15.7).
  So (a) also gates the 75th percentile (ref + 0.15 px) and the ink blackness (ref + 8 levels).
- (b) The black wedge alone carries about 5 % of the Laplacian variance. Removing it, which the goal asks for, would fail (b) on that alone (simulated: 94.6 %).
  So (a) and (b) skip a fixed wedge zone in both images. The full-box value is printed as INFO.
- (c) Contrast is the mean over the strongest K dots, K = the v14 count (83). Missing dots count as 0. So added faint dots cannot pull it down, and lost dots cannot hide.
  Dots must sit 3 px or more from hair, ink or eye pixels, and away from larger strokes (nose line, mouth). This drops shading fragments along the lock edge and outlines.
- (d) Two-sided: within 3 % of v14 either way.

Validation (`validate_qgate.py`; a = median / p75 / ink, P = pass, F = fail):

| case | verdict | a | b lap % | c count | c contrast | d skin / iris | e |
|---|---|---|---|---|---|---|---|
| v14 clothed vs itself | PASS | PPP 1.47 / 1.60 / 15.7 | P 100 | P 83 | P 42.6 | P +0.0 / P +0.0 % | P |
| v14 bare vs itself | PASS | PPP | P 100 | P 83 | P 42.6 | PP | P |
| v15face clothed | FAIL | P F F 1.55 / 2.69 / 27.8 | F 61.0 | F 75 | F 22.6 | F +3.2 / P +2.1 % | F 3,511 px |
| v15face bare | FAIL | P F F 1.57 / 3.22 / 28.4 | F 59.3 | F 75 | F 22.6 | P +2.7 / P +2.1 % | F |
| v14, 1 px Gaussian blur in the mask | FAIL | FFF 2.51 / 3.36 / 44.1 | F 6.8 | F 39 | F 10.2 | P / F -6.8 % | P |
| v14, wedge filled with neck colour (simulated fix) | PASS | PPP | P 100 | P 84 | P 42.6 | P +0.9 % | P |
| 4x Lanczos up and down, no rotation | FAIL | PPP 1.51 / 1.60 / 16.1 | **F 79.1** | P 83 | **F 38.8** | PP | P |
| 4x Lanczos rotate 5 deg | FAIL | PPP 1.54 / 1.62 / 15.3 | **F 77.0** | F 78 | F 31.3 | PP | P |
| 4x rotate 5 deg, area downsample | FAIL | P F P | F 61.5 | F 73 | F 28.5 | PP | P |
| rotate 5 + edge-limited sharpen 0.8 | FAIL | PPP 1.42 / 1.56 / 8.4 | P 121 | F 76 | F 35.6 | P / P +2.0 % | P |
| rotate 5 + edge-limited sharpen 1.5 | FAIL | PPP | P 146 | F 75 | F 38.4 | P / **F +3.2 %** | P |
| rotate 5 + sharpen 0.8 + v14 dots copied as exact pixels (`clothed_v14_rot5_els0.8_dots2.png`) | FAIL (count only) | PPP 1.42 / 1.56 / 8.4 | P 121.7 | F 81 | **P 43.9** | P / P +2.0 % | P |

Lessons for the artists (measured above):
- Any resampling, even a 4x round trip with no rotation, loses about 21 % of the Laplacian variance and about 9 % of freckle contrast. Re-sharpen after every resample.
- Edge-limited sharpening (unsharp, sigma 0.8, amount 0.8, clamped to each pixel's 3x3 input min/max) restores the ink and the Laplacian with no halo. Above amount 1.5 the irises over-saturate (fails d).
- Do not resample freckles. Rotate or warp the skin, clear the soft dots to the local skin colour, then copy v14's own dots as exact pixel values at whole-pixel positions. That gave contrast 43.9 (pass) and 81 of 83 dots.
  Re-placing the band naturally (rule M1c) should add the missing two from v14's own dots. Do not mirror the dot pattern.
- Area downsampling is softer than Lanczos (ink p75 fails). Use Lanczos.
- The 3x side-by-side with v14 is still required. qgate does not replace looking.

## 8. Suggested target landmarks (square-on, v14 scale)

Built by `make_targets.py`. Method: de-roll v14 by +4.99 deg about the iris midpoint (801.0, 270.6). Symmetrise each L/R pair about the face midline (mean of both sides; the hidden L inner eye corner uses the R value).
Put the midline on x 800. Keep the eye line at y 270.6 so the eyes move least. Centre each iris in its eye opening. The neck and notch stay.
straight.py run with `target_landmarks.json` passes every check (`straight_target.json`).

| landmark | v14 | target | move |
|---|---|---|---|
| iris L / R centre | (749.5, 275.1) / (852.5, 266.1) | **(750.7, 270.6) / (849.3, 270.6)** | (+1.2, -4.5) / (-3.2, +4.5) |
| eye opening L out / in | (721.0, 269.5) / (779.0, 279.0) est. | (721.5, 262.9) / (779.8, 275.3) | |
| eye opening R in / out | (821.5, 273.5) / (877.5, 256.5) | (820.2, 275.3) / (878.5, 262.9) | |
| opening top / bottom (both) | L 264.5 / 285.5; R 255.5 / 277.5 | 260.0 / 281.5 | |
| liner wing tips L / R | (699.5, 260.5) / (898.5, 249.5) | (700.4, 254.9) / (899.6, 254.9) | |
| brow L out / in | (707, 241) / (768, 239) | (709.3, 234.3) / (776.8, 235.3) | |
| brow R in / out | (814, 233) / (888, 228) | (823.2, 235.3) / (890.7, 234.3) | |
| nose tip / nostril dash | (789.5, 329.5) / (800.5, 323.0) | **(800.0, 328.3)** / (811.5, 322.8) | (+10.5, -1.2) |
| mouth L / R | (793.0, 358.0) / (833.0, 353.3) | **(779.9, 356.4) / (820.1, 356.4)** | centre moves -13.0 |
| chin | (803.0, 405.5) | **(800.0, 405.2)** | (-3.0, -0.3) |
| neck edges, notch | 756.5 / 843.5, (800, 482.5) | unchanged | |

Face outline half-widths (distance from x 800 to the skin-side edge, both sides), from `target_outline.csv`:
y 289.6: 86.0. y 301.6-313.6: 86.1. y 329.6: 85.5. y 337.6: 82.3. y 345.6: 77.6. y 353.6: 72.0. y 361.6: 64.3. y 369.6: 55.8. y 377.6: 46.5. y 385.6: 36.4. y 393.6: 25.7. y 401.6: 13.2. y 404.2: 6.7. Chin bottom y 405.2 (blunt, about 8 px flat, as in v14).
`half_taper` in the csv is a sharper alternative: a straight V from the mouth line to the chin (35 deg below horizontal).

Notes on the targets:
- IOD becomes 98.6 px (v14 103.4) because each iris moves to its opening centre. If you would rather not move the irises, move each eye opening 2.3 px outward instead (inner corners at plus or minus 22.5 px, outer at 80.8 px from the axis).
- The brows differ in length in v14. The table uses the mean (inner ends 23.2 px from the axis). Option: mirror the cleaner R brow (inner ends 16.2, outer 90.4 px from the axis).
- The nose tip is the lowest point of the nose stroke; the dash is the nostril on its right, as in v14. Keep the wedge stroke on the left of the tip.
- Suggested sources: the R eye, R brow and R cheek are the clean halves to mirror or copy from. The L jaw line is the clean stroke for the jaw (redraw it as a fitted tapered stroke on both sides, 2-3 px, matching its profile). The lock stays over the L eye's inner corner and L cheek.
- Visor (clothed): centre its crown peak and brim on x 800, with the brim tips level (now about -9 deg). Make the visor's cast shadow edge level too (section 3).
- Skull: the crown arc is centred on x 820. For a square-on head, centre it on x 800 (shift the crown about 20 px left, fading to 0 at the shoulder line). The mask allows this. The hair mass is also wider on the right (153 vs 187 px at y 300); decide whether that is a style choice.

## 9. straight.py notes

- Checks: eye line within 1 deg; iris width, eye opening width and eye opening height ratios 0.95 or more; cheek width ratio 0.95 or more at three heights; eye midpoint, nose tip, mouth centre and chin within 2.5 px of the axis; mouth line within 2 deg; jaw mirror rms 2.0 px and max 3.5 px or less; gaze within 5 % of the eye width per eye; neck centre and notch within 2 px.
  Extra lines: an outer-corner gaze check (works when the lock hides the L inner corner), and face-frame values (de-rolled) that separate a turn from a tilt.
- Lines that use a hand estimate of a hidden point say so ("uses hidden-point estimate").
- Automatic detection is reliable for the irises, eye whites, mouth (including a mouth line that fades in the middle) and chin.
  It is rough for brows, nose and the neck. The L face outline is usually wrong because the lock crosses the cheek.
  For any review, pass `--landmarks` and look at `--overlay`. A partial json is fine: keys in it replace the automatic values.
- Landmark json keys: `axis_x`; `iris_L`/`iris_R` {c, w, h} (bright disc, no dark ring); `eye_L`/`eye_R` {out, in, top, bot, wing};
  `brow_L`/`brow_R` {out, in}; `nose` {tip, dash}; `mouth` {L, R}; `chin`; `face_L`/`face_R` (skin-side outline points, top to bottom);
  `neck_L`/`neck_R`; `notch`; `occluded` (list, e.g. "eye_L.in", "face_L rows 337-359"); `notes`.

v14 result (clothed = bare): FAIL on 10 checks: eye line -4.99 deg; gaze R +0.051; nose -10.5 px; mouth +13.0 px and -6.7 deg; chin +3.0 px; cheek ratio 0.83 and 0.80; jaw rms 14.5, max 15.7. Neck and notch pass.
v15face result: eye line -0.04 deg and mouth centred, but it FAILS 5 narrow checks (eye opening width 0.93, gaze L 0.055, nose -3.0 px, cheek 0.94 at eye-nose height, jaw rms 2.11). Its quality fails qgate anyway.
