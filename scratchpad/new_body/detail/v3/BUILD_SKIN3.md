# BUILD_SKIN3: skin/body polish round 3 (cand_A -> cand_A3)

Base: `detail/cand_A.png` (round-2 result). Spec: `detail/SPEC.md`. Eyes: T5 pixels exactly (0 px differ in the eye boxes).
Everything was painted in code (numpy/OpenCV/PIL). **No image-model calls, $0.00 spend, nothing added to spend.jsonl, vimg.py not used.**
The owner's references were not opened, used, or placed in any output. I looked at the existing zoomed word-study crops in `detail/crops/` only to calibrate the look.

## Files (all in `detail/v3/`)
- `cand_A3.png`: 1936x2903 RGB. Only the IHDR, IDAT and IEND chunks are present.
- `cand_A3_sheet.jpg` (2400x4348): T5 | cand_A | cand_A3. Rows: full figure, torso, abdomen, face freckles, image-left upper arm/elbow, image-left hand, neck.
- Code (deterministic, fixed seeds):
  - `build3.py`: the build
  - `common.py`: masks, same thresholds as A2
  - `s_cel.py`, `s_arms.py`, `s_belly.py`, `s_face.py`, `paint.py`: the stages
  - `measure3.py` writes `work/measure_skin3.json`
  - The build log is `work/build_skin3_log.json` (face dot list)
- Inspection crops are in `view/`. The 4x crops in `view/` are named `f_*.png`.

## What changed, by the owner's points
1. **Face freckles: natural, not stamped.**
   - A's 30 dots were removed. That area was rebuilt as T5 plus A's own flush layer, which A2 saved; it matches A within 2 levels away from the old dots.
   - 58 new dots, placed by a clustered process: 15 cluster centres, each with 2-5 children, plus sparse singles.
     - The density peaks on the nose bridge (the lit plane between the nose line and the hair strand) and on both inner upper cheeks.
     - It thins toward the outer cheek. There is no grid and no even spacing.
   - Size and shape:
     - 1.5-5.7 px, median about 2.4, mostly small.
     - Each dot has its own eccentricity and edge blur (0.25-0.9 px).
     - About 45% of the dots above 3.4 px have a lobe or a bite in the outline.
     - Dots above 4 px are lighter (×0.68) and never the darkest tone, so no blob stands out.
   - Colour: each dot is mixed between terracotta (SPEC #f0a08c / #de877d / #cf8068 / #bd6763) and warm brown (#c88f74 / #b47a62 / #a26a55 / #8f5d4b), with jitter.
   - Opacity is 0.2-0.74. The blend is 70% multiply and 30% normal.
   - The shadowed (image-left) cheek gets fewer, lighter dots (opacity ×0.72).
   - Clipped to skin (under the hair), with the eye boxes, nostril-stud ring and brow stud kept clear.
2. **Abdomen depth and body lines.** All of it sits on skin only.
   - **Hem shade:** a warm band under the tee hem, 8-13 px, deeper at the flanks, with a slightly uneven soft lower edge.
   - **Obliques:** soft-cel side planes that turn away, with the waist pinched slightly and rolling out to the hips. The image-left side is lit and lighter. Each plane gets darker toward the contour and has a narrow cream ridge on its inner edge.
   - **Lower belly:** shaded outside a lit oval under the navel, so it rounds into the hips. A soft fold sits above the belt at the centre.
   - **Hip creases:** soft V shadows, 11 px blurred, run down toward the belt and under the tattoos. Each has a broken 1.6 px warm line (#502726, 20%) and a cream ridge inside.
   - **Centre line:** a narrow groove from under the hem to the navel, plus a wider soft shade and a lit edge on the image-left.
     - The barbell ball covers most of this short span (the hem is at about y 1063 and the ball spans y 1064-1084), so at full figure the groove reads mainly as shade around the ball.
   - **Upper abs:** two very faint upper-ab highlight planes. There are no horizontal ab lines.
   - **Navel:** a deeper warm halo.
   - **Metal and tattoos:** neither was repainted. Their anti-aliased edge pixels take the new skin shading in proportion to how much skin each holds, so there is no pale ring around the ball, ring or tattoos.
   - **Measured:** mean belly L, centre vs flanks:
     - A: 86.8 / 86.1 / 87.3
     - A3: 86.8 / 76.6 / 75.6
     - Belly L std: T5 6.4, A 5.0, A3 7.5. It reads at full figure (sheet rows 1-3).
   - **Form lines:** in #502726 at low opacity, with tapered Bezier strokes.
     - The elbow crook: one crease on T5's own crook tick each side (26%) plus a soft wedge.
     - Wrist creases parallel to each cuff (20%) with a soft fold shade.
     - Small knuckle arcs at the finger bases (17%).
     - The neck/sternum (see 4).
3. **Body freckles and flush.**
   - **Arm freckles:** 42 new dots in all (21 a side), 1.5-5 px, on the upper arms.
     - Clustered and densest just below each sleeve hem, fading by mid upper arm (distance from the hem is weighted with exp(-d/20)).
     - Same palette as the face.
     - A's faint forearm dots were absorbed by the cel pass (SPEC wants the fade to end high).
   - **Flush:** +5% on the elbow points, +4% in the crooks, +4.5% on the knuckles and fingertips (#f08a80, skin only). Nothing was added on the flat back of the hand.
4. **Earlier open notes.**
   - **Neck:** the two straight reddish strokes were found (211 px) and cleared. Each was replaced, in an 11 px corridor, by a normalised blur of the surrounding skin, so no ghost is left.
     - New tendon strokes curve and taper toward the sternum notch at 21%, in two broken pieces each, with a faint soft shade beside them.
     - A small soft U-shaped warm shade marks the notch.
   - **Red elbow dash:** pixels on the arms that became redder than T5 by more than 7 a* (L 44-72, below the armpit, 1,035 px) were re-inked toward #502726 at 0.78 of their coverage. Dark contour cores (L<40) are never lightened.
   - **Forearm cel steps:** T5's own plane map (4-level k-means on T5's lightness, majority-cleaned) was used to average A's colours within each plane.
     - Result: crisp T5-shaped steps that keep A's warm palette, with plane contrast ×1.3 below the lit plane.
     - Applied at 80%, held off the lines, and kept off T5's small creases.
   - **Elbow crooks:** no longer smudgy at 4x. They now show clean planes, a single crisp crease and a soft wedge.

## Protection checks (`work/measure_skin3.json`)
| Check | Result |
|---|---|
| Eye boxes vs T5 | 0 px changed |
| Tee, jeans, belt, cuffs, nails, choker (dark objects) vs T5 | 0 |
| Grey outline | 0 |
| Background | 0 |
| T5 near-black pixels | 0 |
| Below y 1470 | 0 |
| Chest/tee box | 0 |
| Silhouette pixels flipped vs A | 0 (so widths and head count are unchanged) |
| Navel metal, neutral grey pixels vs A | 0 |
| Navel metal, part-skin anti-aliased edge pixels vs A | 5 changed (up to 14 levels) |
| Tattoo ink cores vs A | 0 |
| Pixels changed vs A | 121,751 |

Changed vs A by region:

| Region | Pixels changed |
|---|---|
| Face | 2,077 |
| Neck | 2,250 |
| Left arm | 43,371 |
| Right arm | 40,932 |
| Hands | 2,067 |
| Belly | 30,665 |

Base skin tone is kept: the belly centre L is identical to A.

## Looked at
- 1x: the full figure and a 1x torso crop.
- 2x: the abdomen, hands and face.
- 4x: face, navel, both hips, both elbows, both wrists, neck and upper arms.

## Known flaws / judgement calls
- At 4x the crook and hip crease strokes read slightly grey-brown on the pink skin. They are #502726 at low opacity, as asked.
- A faint trace of A's old V-line dashes still sits beside the new hip creases at 4x.
- The centre line is short and mostly hidden by his barbell. This is the geometry of the piercing, not paint.
- 418 body pixels are now more than 2 b* cooler than T5 (A had 118). They are lit-plane pixels from the cel averaging (mean db -2.4, dL +1.9). There is no visible cool cast.
- The flank shade is warm salmon. If the owner finds it too pink, `SH` in `s_belly.py` and the `k` factor turn it down in one place.

## Fix round 1 (checker must-fix items)
Painted in code only. No image-model calls, $0.00 spend, nothing added to spend.jsonl. The output paths are the same (`v3/cand_A3.png`, `v3/cand_A3_sheet.jpg`). The round-0 output and scripts are kept for rollback in `v3/fix1/cand_A3_r0.png` and `v3/fix1/src_r0/`. Crops and the measuring script are in `v3/fix1/`.

1. **Hip creases** (`s_belly.py`):
   - The upper segment was dropped, so the V shadow carries the form.
   - The lower segment (t 0.52-0.90) is now a multiply in `#b8705f` at 0.30, blurred 0.7 px, with taper 1.4. It was an `over` in `#502726` at 0.20.
   - Measured: mean core dL went from 4.4 to 3.1 (about 30% less contrast), and core R-B is now 65 on the left and 69 on the right.
   - **cand_A's dash ghosts:** the new `clear_A_dashes()` rebuilds cand_A's own A2 iliac dash alpha (3 pieces a side, `over #8a4a44` at 0.18) and divides it back out before the belly stage. 305 px are affected. At 4x no ghost remains.
2. **Elbow-crook creases** (`s_arms.py`, `crook_stage`):
   - They are now a red-brown multiply (`#b8705f`, 0.36, blur 0.6), 1.8 px, taper 1.8, so both ends are fine.
   - The image-left one covers t 0.06-0.92. The image-right one was cut to t 0.24-0.80, about 21 px, and the soft wedge does the rest.
   - Core R-B is now 74 on the left and 73 on the right (was 64 and 62). Max dL went from 11.4 to 9.3 on the left and from 11.3 to 8.5 on the right.
3. **Nose bridge** (`s_face.py`):
   - The rng draws are unchanged, so every other face dot stays where it was.
   - Of the 15 dots in x 925-951, y 366-393, only 4 are kept. They are 1.6-2.4 px, opacity 0.30-0.36, in terracotta (`#de877d` to `#cf8068`), and all sit at y ≥ 378.
   - The dark ochre dot at (939,383) and the two dots cut by the eye box at y 371.7 are gone.
   - Measured hue at the 4 dot centres is 28-41 deg. No dot pixel is above y 376, and the eye boxes are still T5 pixels exactly.
   - There are now 47 face dots (was 58).
4. **Neck tendons** (`neck_stage`):
   - The shape, taper and breaks are the same.
   - The ink is now a red-brown multiply (`#b8705f`, 0.30, blur 0.5). It was an `over` in `#502726` at 0.21.
   - Core R-B is now 70-75 (was 61-64), and the core dL dropped by about 20%.
5. **Dark contour pixels** (`build3.py`):
   - Every pixel with T5 grey < 60 outside the eye boxes now takes cand_A's value. Now 0 dark pixels differ from cand_A, and the forearm contour is back to cand_A's weight.
   - For example, (559,1099) is (136,89,85) again.
6. **Nit, done along the way:** the arm freckles' brown mix is capped at t ≤ 0.6, so the image-right cluster is warmer and no longer muddy. Positions and sizes are unchanged.

**Protections after the fix** (`work/measure_skin3.json`): the following are all 0 changed:
- eye boxes vs T5
- objects
- outline
- background
- near-black
- below y 1470
- chest/tee box
- tattoo ink cores vs A
- silhouette flips

Changed vs A: 121,603 px, all inside x 158-1772, y 364-1430. Changed vs round 0: 2,350 px, in x 496-1417, y 372-1170. The belly L numbers are unchanged (centre 86.8, flanks 76.6 / 75.6).

**Looked at:**
- 1x: full figure and torso
- 2x: abdomen
- 3x: face
- 4x: both hips, both crooks, neck, the image-right upper-arm cluster and the forearm contour
- 6x: nose bridge

Side note: `work/sheet3.py` (the eyes sheet) was re-run once by mistake. Its inputs are unchanged, so `eyes_v3_sheet.jpg` was rewritten with the same content.

## Fix round 2 (checker must-fix items)
Painted in code only: no image-model calls, $0.00 spend, nothing added to spend.jsonl. The output paths are the same (`v3/cand_A3.png`, `v3/cand_A3_sheet.jpg`, the sheet re-rendered). Round-1 output and scripts are kept for rollback in `v3/fix2/cand_A3_r1.png` and `v3/fix2/src_r1/`. Crops and the measuring script are in `v3/fix2/` (`meas.py`, `wristL6/wristR6/knuL6/knuR6/tick14/tick4/handL2/handR2/hands1x/wL4/wR4/full_half.png`; each comparison is cand_A | round 1 | round 2, the tick crops are T5 | cand_A | round 1 | round 2).

1. **Wrist creases** (`s_arms.py`, `crease_stage`):
   - Was an `over` in `#502726` at 0.20, blur 0.45, which made the grey scratches. Now a red-brown multiply at 0.25, blurred 0.6 px, width 1.6, segment t 0.04-0.96, taper 1.8, so both ends fade to a hairline.
   - Colour: `#b8705f` at 0.30 was tried first. On this very pale wrist skin (about (249,229,212)) it gives max dL 12.6 and core R-B 58, which fails both targets. That is because the base is paler than the crooks. The wrists and knuckles now use `CREASE_PALE = #ee8862`, a lighter colour in the same red-brown multiply family.
   - The soft fold shade is kept. It moved 1 px further from the crease (offset 3.5 instead of 2.5) and went from 0.16 to 0.14, so it no longer stacks on the crease core.
   - Measured vs cand_A, image-left: max dL 8.1, core R-B 62 mean over the dL>0.6·max core, and 64-67 on the centre-line pixels. Image-right: max dL 7.2, core R-B 66. Before: 14.5 / 47 and 13.4 / 49.
   - 2 px wider than before; still a fine line at 4x. At 4-6x both now read as a soft warm fold line, not a grey stroke.
2. **Knuckle arcs** (`crease_stage`):
   - Now the same red-brown multiply (`CREASE_PALE`, 0.24, blur 0.6, taper 1.6). They were an `over` in `#502726` at 0.17.
   - Max dL vs cand_A is now 3.7-5.7. Core R-B: image-right 54 / 67 / 80, image-left 57 / 85. Before: 35 / 51 / 62 and 40.
   - At 6x they are small warm commas. No grey left.
3. **Tattoo tick at x 761-764, y 1149** (`s_belly.py`, new `tick_fix`, called in `build3.py` right after `restore_tattoos`):
   - x 763-764 are T5's tattoo pixels. They are back to T5's values, with the hip shade applied only by skin fraction, using the same ratio and ink-alpha rule as `restore_tattoos`. Now (177,134,119) and (176,132,119), matching the ink in the rows above and below.
   - x 761-762: restoring T5 here too was tried. It left a 2 px mauve notch cut into the skin edge at 14x, because rows 1148 and 1150 hold skin at those x (cand_A's own edge). These two pixels now take the mean of rows 1148 and 1150, so the tattoo's left edge is one straight line as on the rows around it.
   - At 4x, 10x and 14x the coral tick is gone, and the ink stays on top.

**Protections after round 2:**
- Changed vs round 1: 881 px. 877 are inside the two hand/wrist boxes, 4 are the tick row, and 0 are anywhere else.
- 0 changed on the eye boxes vs T5, the grey outline, T5 grey < 90, and dark T5 pixels vs cand_A.
- 0 silhouette flips vs round 1.
- Everything the checker passed (face, arms, neck, crooks, hips, belly, navel) is byte-identical to round 1.

**Looked at:** 1x full figure and hands strip; 2x both hands; 4x both wrists and the tattoo edge; 6x both wrists and all knuckle arcs; 10x and 14x the tick.
