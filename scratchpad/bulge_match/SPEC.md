# Bulge match and right-arm match: spec (9 Dec)

This spec covers two pixel fixes to the display (fly-closed) side views. They are independent and neither reads the other's output.

- **Fix A** changes his-left's jeans front at the crotch so that it matches his-right and the front view.
- **Fix B** changes his-right's right arm and hand so that they match his-left's left arm and hand, mirrored.

The front and back views do not change.

ROOT = `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad`. The paths below are relative to ROOT.

Sources: `bulge_match/measure/MEASURE.md`, `bulge_match/measure/ARM.md`, their JSON files, and `venice_help/him/HIM_DETAILS.md`. From HIM_DETAILS this spec uses "Male bulge", items 30-32, the bulge size table and the proportions line: "His elbows line up with his narrowest waist and his wrists with the waistband. His fingertips reach the crotch line." Numbers marked (S) were measured for this spec from display-set pixels only.

## 0. Inputs, outputs, frames

| | path | md5 |
|---|---|---|
| his-left (Fix A input) | `ROOT/fly_closed/final/clothed_hisleft.png` | 1cf8ff4978b14c4bdbd15a4df6871ca1 |
| his-right (Fix B input) | `ROOT/fly_closed/final/clothed_hisright.png` | a7de8129d7517121ae98c504ebe5606c |
| front (no change) | `ROOT/fly_closed/final/clothed_front.png` | f1824978ec4b3082edc38d9d9d88a561 |
| back (no change) | `ROOT/fly_closed/final/clothed_back.png` | 98c11659462eda3d3cf262c72bd8c7be |

All four images are 1664x2496 RGB. The display set is only read, never written.

**Outputs.** All outputs are new files:

- `bulge_match/out/clothed_hisleft.png`: Fix A.
- `bulge_match/out/clothed_hisright.png`: Fix B.
- `bulge_match/out/clothed_front.png` and `bulge_match/out/clothed_back.png`: byte copies, with the md5s above.
- `bulge_match/check/`:
  - `mask_bulge_hisleft.png` and `mask_arm_hisright.png`: 0/255, original orientation.
  - `diff_hisleft.png` and `diff_hisright.png`.
  - `PROOF.json`.
  - Review crops: `crotch_after_pair.jpg` (his-left new | his-right mirrored), `arm_after_pair.jpg` (his-left | his-right new mirrored | his-right new) and `four_views_after.jpg` (rows 820-1500 with the elbow, cuff and fingertip lines, like `overlay_arm_four_views.png`). Before/after crops can be added. Crops are cut from the display set and the new outputs only.
- `bulge_match/tools/`: `fix_bulge.py`, `fix_arm.py` and `proof.py`. They import the read-only helpers in `bulge_match/measure/tools/`: `common.py` (`front_edge`, `back_edge`) and `armlib.py` (masks, `track_arm`, `glove_and_hand`, `blush_centroid`, `elbow_from_edges`). Nothing in `measure/` is modified.
- `bulge_match/RESULT.md`.

**Frames.**
- His-left is used as stored; it faces image-left.
- His-right is worked in the mirrored frame (x_m = 1663 - x) and flipped back for writing.
- In both frames a smaller x is further forward and y is unchanged.
- Fix B coordinates give the original x in brackets.

**Not opened by the fix tools.** The OG set (`venice_help/turnaround/final/`) is not opened by the fix tools, and neither are any of the paths excluded in the task.

## 1. Shared rules

1. **Masks.** Only mask pixels change. Every pixel outside the mask equals the input, byte for byte.
2. **Shifts.** Transplanted pixels move by whole-pixel shifts with no resampling. The one exception is Fix B's junction rows (825-900), which are warped per row.
3. **Feathers.**
   - Feathers stay inside the mask.
   - There is no feather (crisp) where the mask edge meets background or skin.
   - Between denim and denim the feather is soft: 7 px erode and 2.0 px blur. Where the boundary lies on a dark drawn line, it is 3 px erode and 1.0 px blur.
   - These are the closed-fly rules (`fly_closed/MEASURE.md`).
4. **Cel outlines.**
   - A transplanted outline keeps its own dark core.
   - Its outer 1-2 anti-alias pixels are re-matted against the destination. The alpha comes from the luma between the outline core and the destination's surround, so none of the source's background or denim colour comes along.
   - Silhouette lines are 3-4 px wide like the lines around them. Interior lines are 1-2 px.
5. **Colour.**
   - Compare source and destination medians on matched regions.
   - If a channel differs by more than 2 levels on denim, or more than 4 on skin, correct it with a smooth offset: a harmonic membrane fitted to the boundary differences, at most 6 levels.
   - The offset applies only to denim and skin pixels, never to outlines, the black glove or the nails.
6. **Drawn lines.** Seams, stitching, the pocket edge and the waist contour are drawn at 4x and downsampled. The luma profile across each line is sampled from a visible part of the same line in the same view.
7. **Procedural first.** Image generation is used only when a fix fails its bars after two procedural attempts.
   - Run `python3 ROOT/venice_help/turnaround/tools/vimg.py edit` on a crop and keep only the mask pixels of the result.
   - The budget is $2 at most for both fixes together.
   - Run `vimg.py status` before and after.
   - Make no call when last_balance minus the call cost would be under $25.
   - The tools never read or print the key.

## 2. Fix A: the jeans front at the crotch, his-left

### A1. What is off

- **His-left.** From the band to the thigh, the jeans front is a straight line: rms 0.83 px off a line over rows 1180-1340, with no peak.
- **His-right.** It has a rounded, moderate bulge on the front view's bulge rows (front U-crease 113-115 px wide, rows 1205-1296).
- **Canon.** His-right and the front view match canon: centred, rounded and moderate under taut smooth denim, with a single centre seam and no lean.
- **Earlier versions.** The OG side views show the same left/right difference, so the closed-fly edit did not cause it. The closed-fly edit only moved his-left's front by up to 6.8 px, in rows 1210-1272.

### A2. Registration (decision)

**Decision: his-left x = his-right mirrored x - 5, on the same row (dx -5, dy 0).**

- The fly line is at x 678.5 on his-left and 683.8 on his-right mirrored, a difference of -5.3. The two front edges are equal at dx -5.0 on rows 1180-1190.
- (S) At dx -5 the three light fly-stitch and rim lines on rows 1140-1196 fall on the same columns. His-left has them at x 683-685, 689-691 and 693-695. His-right shifted by -5 has them at 683-685, 689-690 and 693-694. So the top of the transplant joins without a jump.
- dy 0 keeps the bulge on the same rows as his-right's and the front view's. The legs, knee and sole give dy 0 to +4.
- The whole-pixel -5 is 0.3 px from -5.3 and needs no resampling.

Options not chosen:
- **Matching his-right's chord projection.** The peak would land at x 657.4, 21 px past the fly line, which is bigger than his-right relative to the belly.
- **A rigid copy of the whole crotch.** His-left's thigh is 21.8 px further forward than his-right's, so one copy cannot match both the fly line and the thigh.

### A3. Target front edge (his-left x, sub-pixel, MEASURE method)

| y | now | target | | y | now | target |
|---|---|---|---|---|---|---|
| 1180 | 679.3 | 679.3 | | 1245 | 682.2 | 667.5 |
| 1185 | 679.5 | 679.5 | | 1250 | 682.4 | 667.4 (peak about 667.2 at 1248) |
| 1190 | 679.6 | 679.6 | | 1255 | 682.6 | 667.7 |
| 1195 | 679.9 | 679.6 | | 1260 | 683.0 | 668.1 |
| 1200 | 680.3 | 679.4 | | 1265 | 683.5 | 669.3 |
| 1205 | 680.6 | 678.8 | | 1270 | 685.7 | 671.0 |
| 1210 | 680.8 | 678.2 | | 1275 | 685.5 | 673.2 |
| 1215 | 681.0 | 677.3 | | 1280 | 685.2 | 675.9 |
| 1220 | 681.3 | 675.9 | | 1285 | 684.8 | 679.0 |
| 1225 | 681.4 | 673.7 | | 1290 | 684.6 | 682.5 |
| 1230 | 681.4 | 672.4 | | 1293 | 684.5 | 684.5 (meets his-left's thigh line) |
| 1235 | 681.6 | 670.7 | | 1295 | 684.3 | 684.3 (his-left's own from here) |
| 1240 | 681.6 | 669.1 | | 1300 | 684.2 | 684.2 |

Target = his-right mirrored front edge - 5 for rows 1180-1292. From row 1293 down the target is his-left's own edge.

The largest move is 15.0 px, at row 1250. The kink at rows 1265-1271 is the lower edge of the closed-fly mask. It lies inside the mask and is replaced.

Expected after the fix:
- Protrusion over the fly line: 11.3 px (his-right 11.6).
- Peak at row 1248.
- Ahead of the fly line on rows 1213-1285.

Three more numbers are smaller than his-right's because his-left's thigh and near-thigh line sit 21.8-23 px further forward. They are reported, not bars:

| | his-left after | his-right |
|---|---|---|
| undercut, peak to thigh | about 17 px | 29.4 px |
| mound depth, front edge to his-left's near-thigh dark line | 33-38 px | 52 px |
| chord projection | about 16 px | 26.3 px |

### A4. Mask M_A (his-left coordinates)

- **Rows:** 1180-1302.
- **Front limit:** the target edge minus 5 px. This takes in the moved outline and its anti-alias. Background further forward stays his-left's own.
- **Back limit B(y):**
  - Rows 1180-1214: x 712.
  - Rows 1214-1244: a straight line from 712 to 701.
  - Rows 1244-1302: x 701.
  - (S) x 701 is the front side of his-left's dark near-thigh line, whose minima are at x 701-705 on rows 1244-1300.
  - (S) x 712 stays in front of his-left's light streak (x 735 -> 711, rows 1205-1236) and light rim (x 706-718, rows 1235-1338).
- **Size:** box about x 662-712, y 1180-1302; about 3,500-4,200 px.

These stay untouched next to the mask:
- his-left's dark near-thigh line and light rim (x 701 and behind), and the light streak;
- the rips (x 720 and behind on rows 1240-1330);
- the waistband, brass button, pocket and the stitching above row 1180;
- the thigh front below row 1302;
- the background more than 5 px in front of the new outline.

### A5. Method (procedural)

1. **Source.** S(x, y) = mirror(his-right)(x + 5, y).
2. **Silhouette.** The new front edge is S's front edge for rows 1180-1292 and his-left's own from row 1293. The two meet at 1293 in a concave corner, like his-right's thigh junction at row 1310.
3. **Composite inside M_A.**
   - Alpha is 1 on the jeans and the outline.
   - The outline's outer anti-alias is re-matted against his-left's background (rule 4).
   - Background in front of the outline stays his-left's.
4. **Feathers.**
   - Top, rows 1180-1192: interior alpha goes from 0 to 1. The stitch lines coincide here.
   - Back, rows 1180-1244: 7 px / 2.0 px blur, ending at B(y).
   - Back, rows 1244-1302: 3 px / 1.0 px blur, ending on his-left's dark line.
   - Bottom, rows 1290-1302 and x 686 or more: alpha goes from 1 to 0.
   - The outline comes from S on rows up to 1292 and from his-left on rows 1293 and below; the x positions are equal at 1293.
5. **Colour.**
   - (S) The median denim on rows 1150-1185 is (27, 24, 30) on his-left (x 686-715) and (23, 21, 27) on S at the same x.
   - Apply the membrane offset (rule 5) from the top, back and bottom feather boundaries. The mound then meets his-left's denim with no step and keeps his-right's own internal shading.
6. **What S brings, and what goes.**
   - S brings:
     - the fly stitching ending at the mound top (row 1243, as on his-right);
     - the lit upper half (luma 35-48 at 4-16 px behind the front edge);
     - the flat lower under-shadow (luma 15-17, #121013);
     - no crease on the mound surface;
     - his-right's outline weight.
   - His-left's straight stitch lines at x 686-702, rows 1244-1292, are inside the mask and are replaced.
7. **Write** `out/clothed_hisleft.png`, then run the proof.

### A6. Fallback (only if A7 fails twice)

1. Crop his-left x 520-840, y 1060-1380 from the procedural result.
2. Run `vimg.py edit --model seedream-v5-5-edit --extra '{"resolution":"1K"}'` with a single image.
3. Resize the result back to the crop and keep only the M_A pixels, with the same feathers.
4. Run A7 again.

Prompt:

> Cel-shaded anime character sheet, side view of black glossy skinny jeans with the fly closed. Change only the front
> of the jeans just below the fly: a smooth, rounded, moderate curve forward under taut smooth denim, about 11 pixels
> past the line of the fly, from just below the fly stitching down to where the thigh begins. Same near-black denim, a
> soft grey sheen on the upper part of the curve and a flat darker shade on the lower part, a thin dark outline the same
> weight as the rest of the figure, no wrinkles, no stitching on the curve. Keep everything else exactly as it is.

### A7. Pass bars

1. **Profile.**
   - Compare the new front edge with mirrored his-right shifted by -5 (dy 0): at most 3 px apart on every row from 1193 to 1290. The expected gap is about 0.5 px or less.
   - Rows 1291-1302: the edge lies between his-left's thigh line and S's, with no row-to-row step over 1.5 px.
2. **Projection** (his-right ±10%).
   - Protrusion over his-left's fly line (678.5, the median over rows 1150-1190): 10.4-12.8 px.
   - Peak row: 1243-1253.
   - Rows ahead of the fly line: 65-79 (his-right 72).
   - Circle-fit radius over the peak ±20 rows: 41-50 px (his-right 45.5).
3. **Shading.** Use MEASURE's patch method, with depth measured from the new front edge.
   - Upper half, rows 1193-1251: mean luma at depth 2-8 px within ±3 of his-right's 30.0.
   - Lower half, rows 1252-1293: depth 2-8 px within ±3 of his-right's 15.6. Depth 8 px to B(y)-2 within ±3 of his-right's mean over the same depths.
   - No dark or light crease track of 12 rows or more on the mound (depth 3-25 px, rows 1213-1285).
   - The last fly-stitch row falls between 1238 and 1248.
4. **Outline.** The minimum luma of the front contour is 14 or less on every row from 1180 to 1302, and the line (luma under 40) is 3-5 px wide.
5. **No seam or halo.**
   - Ring 1-6 px in front of the new outline: within ±2 luma of his-left's background 10-20 px further out.
   - Mean |Sobel| across each feather: no more than his-left's p90 in the surrounding denim.
   - The stitch-line x stays continuous within 1 px through rows 1180-1196.
6. **Diff.** Pixels change only inside M_A, with 0 outside. Report the count and the box. The input md5 is unchanged afterwards.
7. **Front view.** The mound rows on his-left run from the swell top (1193) to the thigh junction (1293). They cover at least 90% of the front view's bulge rows, 1205-1296; the expected cover is 97%.

## 3. Fix B: his right arm and hand (his-right view)

### B1. Direction and the four views

The user said: "Match his right hand and arm with his left one." So his-right's forearm and hand move to his-left's rows and pose, mirrored.

Measured landmarks (ARM.md); the his-right "after" row is the target:

| view | elbow (blush centroid row) | wrist (glove cuff top) | lowest fingertip |
|---|---|---|---|
| front, his right / his left | 903 / 906 | 1106 / 1105 | 1291 / 1289 |
| back, his right / his left | 912 / 909 | 1115 / 1116 | 1304 / 1300 |
| his-left side | 956 | 1226 | 1465 |
| his-right side today | 896 | 1103 | 1298 |
| his-right side after Fix B | 956 | 1226 | 1465 |

- **Canon.** In canon his wrists line up with the waistband and his fingertips reach the crotch line.
- **Today.** The front view, the back view and his-right today follow that. His-left sits 120 rows lower at the wrist and about 165 rows lower at the fingertips.
- **After Fix B.** Both side views sit below the front and back views: the elbow by 44-53 rows, the wrist by 110-121 rows and the fingertips by 161-176 rows.
- **Glove.** Today his-right's glove is smooth and glossy with a cuff fold. After Fix B it is his-left's knit glove with a folded ribbed cuff, as asked ("same glove").
- **Reverse direction.** Moving his-left's arm to his-right's rows would make all four views agree with each other and with canon. It is not part of this spec.

### B2. Registration (decision)

**Decision: in the mirrored frame, the source is his-left shifted 2 px back, on the same rows (dx +2, dy 0): S_B(x_m, y) = his-left(x_m - 2, y).**

- **dy 0.** Head, knee and sole rows agree within 3. The request is for his-left's rows, and the pass bar compares rows.
- **dx +2.**
  - The arm front edges agree at the junction rows (his-right minus his-left-shifted is 0 to +1 px on rows 830-870), so the transplant joins his-right's own upper arm with no front-edge warp.
  - Every landmark then lands within 6 px of his-left's distance to the body's back edge.

Options not chosen:
- **dx +5** (the torso fit). The front edge would be 2-3 px off at the junction, and the cuff 5.8 px off its back-edge relation.
- **dy -26** (registered on the butt crease). Every row would sit 26 rows above his-left's.

With dy 0 the hand lies 26 rows lower relative to his-right's butt crease than his-left's hand does, because his-right's butt is drawn 26-32 rows higher. This is reported, not a bar.

### B3. Targets on his-right (dx +2, dy 0)

| landmark | mirrored (x, y) | original (x, y) |
|---|---|---|
| elbow (arm centre at the blush row) | 916.5, 956 | 746.5, 956 |
| elbow back point | 959, 949 | 704, 949 |
| cuff top front / mid / back | 875, 1220 / 899.5, 1226 / 924, 1225 | 788, 1220 / 763.5, 1226 / 739, 1225 |
| glove box | 833, 1211, 954, 1390 | 709, 1211, 830, 1390 |
| knuckle row | 1385 | 1385 |
| thumb tip lowest / front-most | 811, 1391 / 803, 1383 | 852, 1391 / 860, 1383 |
| fingertips, front to back | 884.5, 1456; 905, 1465; 927, 1450; 936.5, 1419 | 778.5, 1456; 758, 1465; 736, 1450; 726.5, 1419 |
| hand box | 803, 1211, 954, 1465 | 709, 1211, 860, 1465 |

- Forearm angle: -2.6 deg. Forearm length (elbow to cuff mid): 270.3 px. Hand length (cuff mid to mean fingertip): 221.9 px.
- Hand pose: thumb forward through the thumb hole, four fingers down, black pointed nails.
- The rigid copy carries all of this over unchanged.

### B4. Junction with his-right's upper arm

- **What his-right keeps.** His shoulder, the tee sleeve on his right shoulder (hem rows 712-734), and the upper arm with its freckles down to the seam.
- **Seam.**
  - The seam is a minimum-difference path across the arm between rows 825 and 865, found by dynamic programming over the columns between the arm edges. The cost is the squared RGB difference between his-right and the warped source.
  - It has a 3 px feather around it.
  - It lies above his-right's old elbow blush (half-max rows 866-925, peak 895), so none of the old blush is left above the new arm.
- **Edge warp, rows 825-900.**
  - On each row, the source columns between its front and back edges are remapped linearly so that both edges equal his-right's on rows 825-865. They then ease (smoothstep) to the source's own edges by row 900.
  - Back edge: his-right is at 942-946 on rows 825-865 against the source's 952-954. That is an 8-12 px squeeze, down to 0 by row 900.
  - Front edge: the difference is 0-2 px.
  - From row 900 down the source is a rigid copy.
- **Skin.** (S) Lit-skin medians:
  - upper arm: his-right (rows 770-830) 229/187/181, his-left (rows 800-860) 229/191/182;
  - forearms: 226/186/178 against 226/187/179.
- **Blush.** (S) Peak redness (R - G) is 96 on his-right (row 874) and 95 on his-left (row 959).
- No gain is expected; the check in rule 5 still runs.
- **Upper arm length.** Shoulder joint to elbow becomes 364 px on his-right (his-left 347), because his-right's shoulder is drawn 17 rows higher. Reported, not a bar.

### B5. Masks (mirrored frame; original x in brackets)

- **T, the transplant matte.**
  - Contents: his-left's arm skin, glove, thumb, fingers and nails, from the seam row down, dilated 3 px for the cel line.
  - Source: `ARM` tools, `measure/tools/_arm_rebuild.pkl` -> `MA`. Shifted +2 it equals `T2`; cut at the seam and warped as in B4.
  - Extent: rows about 825-1468, x 800-962 [701-863].
- **O, the old arm.** His-right's arm and hand today (`MB`), from the seam down, dilated 3 px. Rows up to 1301, x 793-952 [711-870].
- **Rebuild set = O minus T.** It is 8,741 px with a junction at row 790; recompute it at the actual seam. Zones:
  - **Z1, waist.** Rows from the seam to 1027, between the old and new arm front lines: x about 855-876 [787-808].
  - **Z2, waistband strip.** Rows 1013-1110, x about 857-871 [792-806].
  - **Z3, hip denim** (old glove front half, thumb and index finger). Rows 1100-1264, x 793-872 [791-870].
  - **Z4, dark band** below the old fingertips. Rows 1300-1320, x 790-832 [831-873]. Included only if the band still contrasts by 3 luma or more after the transplant.
- **M_B = (T ∪ O ∪ Z4) dilated 4 px, plus the seam band.** Box about x 790-966 [697-873], rows 820-1472.

These stay untouched; they are outside M_B and checked byte-identical:
- the shoulder, tee and sleeve, and the upper arm and its freckles above the seam;
- the waist gap and its contour above row 885, except where Z1 continues the contour;
- the back tab at 821-835, 1080-1101 [828-842]; it stays 31 px clear;
- the back pocket welt at 962-1008, 1104-1124 [655-701]; it stays 17 px clear;
- the rips (the nearest is 33.8 px from T);
- the side seam from row 1466 down, at x 874-876 [787-789];
- the waistband outside Z2;
- the legs below row 1472.

### B6. Rebuild of what the old forearm and hand covered

The rebuild uses his-right's own surroundings, with his-left mirrored as a guide only.

**Z1, waist.**
- **Rows 885 to about 905.**
  - His-right has a small background gap between the waist contour and the arm (rows 855-890). Its lower contour runs down and back, about 1.2 px per row, into the old arm outline at about (860, 895).
  - Continue that contour on the same line until it meets the new arm's front outline, at about rows 903-906 and x 871-873.
  - Behind it, fill with background sampled at least 9 px from the figure, with matched grain. In front of it, fill with his-right's waist skin.
- **Rows about 905-1027.**
  - Extend his-right's waist skin row by row from x (old front edge - 14) to (old front edge - 4), up to the new arm outline.
  - Use a per-row linear colour fit and matched grain, with no freckles or moles and none of the old arm's outline or rim.
  - (S) This skin is the mauve shadow band on the side of the waist. Today it runs up to the arm, and it still does after the fix.
- **Not copied from his-left.** His-left's wider gap (rows 905-978) is not copied. His-right's skin reaches the old arm edge on rows 895-1000, so his-right's waist contour lies behind that edge.

**Z2, waistband.** Continue his-right's band from x 840-855:
- the top line at its fitted 11.1 deg (y 1037.5 at x 840, 1033.5 at 860, 1029.6 at 880);
- the band body, sampled along the band slope;
- the lower seam at y 1106.1-1107.1 (x 840-880);
- the topstitching as it is at x 840-855.

Above the top line, fill with skin as in Z1.

**Z3, hip denim.**
- **Base.** Normalised convolution of the median-filtered denim ring (rows 1090-1280, x 760-880, leaving out T, O and the rips). Clamp it to the jeans range and match the grain.
- **Then draw:**
  - **Band lower seam:** from x 840 to the new forearm outline, at y about 1106-1107.
  - **Front pocket curve** (stitched double line):
    - It is visible at (775, 1140), (780, 1143), (790, 1147), (805, 1150) and (825, 1143).
    - Continue it on a smooth fit to the band's lower seam or to the forearm outline, whichever it meets first.
    - Sample the across-line profile at x 780-800.
    - ARM.json flags the ridge points detected under the old hand; do not use them.
  - **Hip sheen:**
    - His-right's visible streak runs at x 810-830 on rows 1100-1160 (luma 63-88) and at x 800-820 on rows 1200-1240.
    - Join the two parts through the covered rows at his-right's own luma.
    - His-left's streak (x 800-810, rows 1120-1240, luma up to 121) is used only for direction.
  - **No side seam.** His-right's seam line (x 874-876) lies under the new forearm, glove and fingers from row 1040 to 1465.

**Z4.** Apply a per-column offset so that rows 1300-1320 match the mean of rows 1288-1298 and 1322-1334. Apply it only to columns not under T.

### B7. Method (procedural)

1. Load both side views and mirror his-right.
2. Build S_B (his-left shifted +2) and the masks T and O with the ARM tools, as `arm_rebuild.py` does.
3. Find the seam and apply the junction warp (B4).
4. Rebuild Z1-Z4 on his-right (B6). This gives his-right without the old forearm and hand.
5. Composite the warped source through T, re-matting the outline (rule 4).
6. Run the colour check (rule 5); no correction is expected.
7. Flip back, write `out/clothed_hisright.png`, then run the proof.

### B8. Fallback (only if Z1-Z3 fail B9.5 twice)

The arm, hand, glove and nails are never generated; they are an exact transplant. The fallback covers the Z3 denim only:

1. Crop his-right original x 690-900, y 1060-1300, with the rebuild area filled flat.
2. Run `vimg.py edit --model seedream-v5-5-edit --extra '{"resolution":"1K"}'`.
3. Keep only the Z3 pixels.

Prompt:

> Cel-shaded anime character sheet, side view of black glossy skinny jeans at the hip. Fill the flat dark patch with
> the same denim as around it: continue the waistband's lower seam, the thin stitched front-pocket curve rising toward
> the waistband, and the soft vertical sheen on the hip. No hand, glove, fingers or new objects. Keep everything else
> exactly as it is.

### B9. Pass bars

1. **Landmarks.** Measure the new his-right with the ARM tools in the mirrored frame. Each must be within 6 px of its B3 target:
   - elbow row 956 (blush centroid);
   - elbow back point (959, 949);
   - cuff top mid (899.5, 1226), front (875, 1220) and back (924, 1225);
   - knuckle row 1385;
   - thumb tip (811, 1391);
   - each fingertip, with the lowest at (905, 1465).

   Also: forearm angle -2.6 ±1 deg, forearm length 270 ±6 px, hand length 222 ±6 px.
2. **Against the hip line** (the body's back edge on the same row). Back edge minus x must be within 6 px of his-left's:

   | point | his-left | target (expected) |
   |---|---|---|
   | cuff mid | 143.7 | 140.9 |
   | thumb tip | 167.5 | 173.2 |
   | lowest fingertip | 62.3 | 67.2 |

   For the elbow, x minus the abdomen front edge must be within 6 of 228.8 (expected 233.1).

   Reported, not bars:
   - x minus the front edge: thumb 98.8 against 118.8, fingertip 176.3 against 198.2. His-right's thigh is 18-25 px thinner.
   - x minus the side seam: fingertip +31 against +58.
3. **Junction.**
   - Arm edges are continuous on rows 815-910, with no row-to-row step over 2 px.
   - Across the seam, the mean |luma step| per column is 4 or less.
   - On rows 800-880, arm redness (lit-skin median of R - G) is no more than his-right's level on rows 760-800 plus 3, so no old blush is left.
   - New blush centroid at row 956 ±6, with peak redness within ±4 of his-right's old 96.
4. **Kept look.**
   - The new forearm's lit-skin median is within ±4 per channel of his-right's upper arm.
   - Glove and nail pixel counts equal his-left's within 3%.
   - Reported, not a bar: the freckle count on the new forearm (his-left's pattern, mirrored) next to his-right's old forearm count. Canon is about 20 on the outer forearm.
5. **No seam or halo.**
   - Ring 2-5 px outside the new arm outline:
     - mean |new - rebuilt surround| is 3 levels or less;
     - no pixel is more than 10 luma lighter than its surround.
   - Rebuild zones:
     - the 5x5 mean luma is within ±8 of the ring expectation away from drawn lines;
     - the grain std is 0.7-1.3 times the ring's;
     - the mean |Sobel| on each zone boundary is no more than 1.2 times the ring's;
     - the band's lower seam y is within 1.5 px of its fit through x 770-855;
     - the pocket line has no gap over 2 px.
6. **Placement.**
   - The new arm and hand lie inside his-right's figure or over the background behind it.
   - They do not cover the waist gap, except for the outline, and do not touch the tab, the welt or the rips.
7. **Diff.** Pixels change only inside M_B (original orientation), with 0 outside. Report the count and the box. The input md5 is unchanged afterwards.
8. **Front and back views.** They stay byte-identical (f1824978..., 98c11659...). Report the four-view hand table from B1 with the measured his-right values.

## 4. Proof and report

**PROOF.json**, for each fix:
- input and output md5s;
- the mask px count and box;
- the changed px count and box, and the changed px outside the mask (must be 0);
- every pass-bar value with pass or fail;
- the front/back md5s;
- for Fix A, the profile rows every 5 (new, S, his-right);
- for Fix B, the landmark table (target, measured, delta) and the seam path's row range.

**RESULT.md**, plain facts:
- what changed (counts, boxes, md5s);
- the pass-bar table;
- the four-view hand table;
- the images read and viewed (display set, outputs, crops);
- the Venice spend (0 if not used) with the status lines from before and after;
- the reverse arm direction, as a fact for the user.

**Sheet.** After both fixes pass, rebuild the clothed turnaround sheet from `bulge_match/out/`, using a copy of the fly_closed sheet tool with only `FIN` changed. Write it to `bulge_match/sheet/SHEET_clothed.png` with the same layout and title.

## 5. Decisions

1. **Fix A** changes his-left only. It is a rigid transplant of mirrored his-right at dx -5, dy 0 over rows 1180-1292, inside a mask about 50 x 122 px, and keeps his-left's own thigh line from row 1293.
   - The projection bar is the protrusion over the fly line: 10.4-12.8 px against his-right's 11.6.
   - Chord projection, undercut and mound depth are reported, not bars, because his-left's thigh sits 21.8 px further forward.
2. **Fix B** changes his-right only, in the direction the user asked.
   - It is a transplant of mirrored his-left at dx +2, dy 0, below a minimum-difference seam on rows 825-865, with a back-edge warp on rows 825-900.
   - His-right keeps its own shoulder, sleeve, upper arm and freckles above the seam.
   - The forearm, blush, glove, hand and nails come from his-left.
   - "Hip line" for the 6 px bar means the body's back edge on the same row.
3. **His-right's waist.** The visible waist-gap contour is extended to the new arm outline at about row 905. Below that, his-right's waist skin runs up to the arm. His-left's wider gap is not copied.
4. **Hip denim.** It is rebuilt from his-right's own denim:
   - the band lower seam at y about 1106;
   - the pocket curve continued from its visible points;
   - the sheen streak joined at his-right's luma;
   - no side seam in the zone.
5. **Image generation.** Fallback only: Fix A inside M_A, and the Z3 denim in Fix B. At most $2 in total, with the balance kept at $25 or more.
