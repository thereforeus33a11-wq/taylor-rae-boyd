# Fix B: his-right forearm and hand from his-left

Request: "Match his right hand and arm with his left one."

## Files

| what | path (under bulge_match/) | md5 |
|---|---|---|
| output | final_arm/clothed_hisright.png (1664 x 2496) | c1fdcadd1bdabfa693557a5c024d0ec3 |
| input, his-right (unchanged) | ../fly_closed/final/clothed_hisright.png | a7de8129d7517121ae98c504ebe5606c |
| source, his-left (unchanged) | ../fly_closed/final/clothed_hisleft.png | 1cf8ff4978b14c4bdbd15a4df6871ca1 |
| front (unchanged) | ../fly_closed/final/clothed_front.png | f1824978ec4b3082edc38d9d9d88a561 |
| back (unchanged) | ../fly_closed/final/clothed_back.png | 98c11659462eda3d3cf262c72bd8c7be |
| proof | PROOF_arm.json (copy of work_arm/proof_arm.json) | |
| check images | check/arm_*.png | |
| tools | tools/fix_arm.py, tools/armfix_core.py, tools/proof_arm.py, tools/arm_checks.py, tools/pair.py | |

Commands (run from the scratchpad folder):

```
python3 bulge_match/tools/fix_arm.py fly_closed/final/clothed_hisleft.png fly_closed/final/clothed_hisright.png bulge_match/measure/tools/_arm_masks.pkl bulge_match/final_arm/clothed_hisright.png bulge_match/work_arm
python3 bulge_match/tools/proof_arm.py fly_closed/final/clothed_hisleft.png fly_closed/final/clothed_hisright.png bulge_match/final_arm/clothed_hisright.png fly_closed/final/clothed_front.png fly_closed/final/clothed_back.png bulge_match/work_arm/fixarm_state.npz bulge_match/work_arm/fixarm_log.json bulge_match/measure/tools/_arm_fb.json bulge_match/measure/tools bulge_match/work_arm/proof_arm.json
python3 bulge_match/tools/arm_checks.py fly_closed/final/clothed_hisleft.png fly_closed/final/clothed_hisright.png bulge_match/final_arm/clothed_hisright.png fly_closed/final/clothed_front.png fly_closed/final/clothed_back.png bulge_match/work_arm/proof_arm_masks.npz bulge_match/check
```

The fix is procedural and deterministic (seeded noise); a rerun gives the same md5.

## Method

All work is in his-right's mirrored frame, x_m = 1663 - x. The source is S(x_m, y) = his-left(x_m - 2, y), so dx is +2 and dy is 0.

1. **Source core and matte (his-left).**
   - Core: his-left's arm runs from row 790, plus the hand mask, closed with a radius-3 disk and with holes filled.
   - 271 px were added where the hand mask had a notch in the black glove: dark px (luma < 20) inside a radius-6 closing, on the hand rows. Without this, the glove showed a grey denim speck at x 713-727, rows 1362-1378 (original orientation).
   - 51 core boundary px holding denim were peeled.
   - Alpha has three parts:
     - the inner outline ridge is traced along rays on the outline normal;
     - luma alpha is used where the surround contrasts by 14 or more;
     - redness alpha is used on rows 790-910, and over dark denim from row 1000.
   - On rows 978-992 and 1036-1079, the outer edge of the front line is rebuilt at the line's own width. There, his-left's waist contour and waistband touch the line.
   - On rows 858-912, the front line is drawn as a solid line. It goes from his-right's width and colour (3.61 px, RGB 39/2/1) to his-left's (5.1 px, RGB 58/15/15).
2. **Composite.**
   - new = A_w + (1 - a)(Dest - S_w): his-left's arm over his-right's rebuilt background.
   - The source surround under the outline's anti-alias is swapped for his-right's.
3. **Seam.**
   - The seam is a minimum-difference path on rows 825-835 at x_m 856-952, inside B4's 825-865, with a 3 px feather.
   - Above the seam his-right is kept: the tee sleeve, the upper-arm skin and the freckles.
   - A per-row edge warp on rows 820-900 matches the arm edges to his-right's at the seam and eases them to the source's own by row 900.
   - His-right's own outline cross-fades into the new one on rows 825-885.
   - Rule 5 tone offset at the seam: clipped to ±6 levels and faded over 45 rows. The applied median is RGB (-3.9, -6, -6).
4. **Rebuild of what the old forearm and hand covered,** from his-right's own surroundings:
   - background behind the arm;
   - waist gap (lens) and waist skin;
   - waistband: directional copy along the band slope y = -0.287x + 1272.8;
   - band lower seam: drawn from its fit y = -0.2887x + 1343.4 through 15 visible points at x_m 804-818, using the sampled line profile and colour (RGB 27/22/29);
   - hip denim: model plus screened membrane, with the pocket line;
   - Z4, the dark band below the old fingertips: x_m 795-832, rows 1297-1320, 761 px, a linear blend between the rows above and below.

   Each zone is grain-matched to the untouched ring around it.
5. **Kept byte-identical:** everything outside M_B, including the back tab, the welt, the rips and the side seam.

## Landmarks

Mirrored frame (x_m, y). Target = his-left + 2 px in x.

| landmark | his-right before | his-right after | target | delta |
|---|---|---|---|---|
| elbow row (blush centroid) | 896 | 956 | 956 | 0 |
| elbow back point | (945.5, 942) | (959, 953) | (959, 949) | 4.0 |
| cuff top mid | (882, 1103) | (899.5, 1226) | (899.5, 1226) | 0 |
| cuff top front | (857, 1103) | (875, 1220) | (875, 1220) | 0 |
| cuff top back | (907, 1108) | (924, 1225) | (924, 1225) | 0 |
| knuckle row | 1219 | 1385 | 1385 | 0 |
| thumb tip | (798.5, 1208) | (810.5, 1391) | (811, 1391) | 0.5 |
| fingertip 1 (front to back) | (846, 1261) | (884.5, 1456) | (884.5, 1456) | 0 |
| fingertip 2 | (862.5, 1292) | (905, 1465) | (905, 1465) | 0 |
| fingertip 3 | (881, 1298) | (927, 1450) | (927, 1450) | 0 |
| fingertip 4 | (895, 1286) | (936.5, 1419) | (936.5, 1419) | 0 |
| fingertip 5 | (907, 1239) | (not separate) | | |
| forearm angle (deg) | -6.6 | -2.6 | -2.6 | 0 |
| forearm length | 208.5 | 270.3 | 270.3 | 0 |
| hand length | 172.2 | 221.9 | 221.9 | 0 |
| glove px | 9649 | 15033 | 15036 | -0.02% |
| nail px | 770 | 1058 | 1053 | +0.5% |
| blush row peak / half-max rows | 895 / 866-925 | 961 / 919-992 | 961 / 919-992 | |

## Pass bars (B9)

| bar | value | limit | result |
|---|---|---|---|
| 1 landmarks | max delta 4.0 px; angle -2.6; forearm 270.3; hand 221.9 | 6 px; -2.6 ±1; 270 ±6; 222 ±6 | pass |
| 2 cuff mid, back edge - x vs his-left | -2.8 | ±6 | pass |
| 2 thumb tip, back edge - x vs his-left | +6.2 | ±6 | **fail** |
| 2 lowest fingertip, back edge - x vs his-left | +4.9 | ±6 | pass |
| 2 elbow x - abdomen front | 233.1 (his-left 228.8) | 228.8 ±6 | pass |
| 3 front edge step, rows 815-910 | 1 | ≤ 2 | pass |
| 3 back edge step, rows 815-910 | 6 | ≤ 2 | **fail** (identical steps in the input) |
| 3 seam luma step, mean per column | 5.1 (5-column mean 3.7; untouched noise floor 2.2 / 1.7) | ≤ 4 | **fail** per column; 3.7 on 5-column means |
| 3 redness, rows 800-880 | 44 (his-right rows 760-800: 42) | ≤ 45 | pass |
| 3 blush centroid | 955.8 | 956 ±6 | pass |
| 3 peak redness p99 | 92 (his-right old: 94 measured) | ±4 | pass |
| 4 lit skin vs his-right upper arm | (226, 187, 178) vs (228, 185, 179); max 2 | ±4 | pass |
| 4 glove / nails vs his-left | -0.02% / +0.5% | 3% | pass |
| 4 freckles (reported) | new 25; his-left 25; his-right old 18 | | |
| 5 halo ring 2-5 px | mean 0.2; max lighter 6; none over 10 | mean ≤ 3; none > 10 | pass |
| 5 Z1 waist | mean p95 32.8 (median 1.0, 82% ≤ 8); grain 0.82; Sobel 0.93 | ±8; 0.7-1.3; ≤ 1.2 | mean **fail**; grain and Sobel pass |
| 5 Z2 band | mean p95 11.2 (median 0.8, 91% ≤ 8); grain 0.97; Sobel 0.53 | same | mean **fail**; grain and Sobel pass |
| 5 Z3 hip | mean p95 19.6 (median 3.3, 73% ≤ 8); grain 0.84; Sobel 0.79 | same | mean **fail**; grain and Sobel pass |
| 5 Z4 dark band | mean p95 33.2 (median 2.5, 75% ≤ 8); grain 1.31; Sobel 1.08 | same | mean **fail**; grain **fail** (1.31); Sobel pass |
| 5 band lower seam vs its fit | max 0.5 px, mean 0.2 px (rebuilt x_m 837-862) | ≤ 1.5 px | pass |
| 5 pocket line gap | 0 px (x_m 820-866) | ≤ 2 | pass |
| 6 placement | tab 29 px, welt 14 px, rips 34 px away; waist gap covered 0 of 199 px | no cover, no touch | pass |
| 7 diff | 0 changed px outside M_B | 0 | pass |
| 8 front and back | md5 unchanged | identical | pass |

### Bars not met, and why

- **Thumb tip, back edge - x: 6.2 against 6.**
  - The thumb sits at x_m 810.5, against a target of 811 (dx +2 is fixed by B2).
  - The back edge is his-right's own. His-right's thigh is 18-25 px thinner than his-left's (B9.2 notes).
- **Back edge step 6 on rows 815-910.**
  - The tracker steps over 2 px are on rows 817-818 and 833-835. The input has the same steps on rows 817-818 and 833-836: tracker 942 → 938 → 942 and 942 → 948 → 943.
  - That outline is his-right's own, at and above the seam.
  - From row 836 to 910 the largest step is 1.
- **Seam step 5.1 per column.**
  - His-right's lit skin at rows 825-835 is RGB (225, 177, 171). His-left's is (228, 189, 179).
  - Rule 5 caps the offset at 6 levels, so about G 6 and B 2 levels stay. That is about 3.7 luma, matching the 5-column mean of 3.7.
  - B4 allows the seam down to row 865. With the full range, the path went down to row 858 at the back and left a faint diagonal seam there.
  - So the path is kept to rows 825-835. There the G gap between the arms is smallest: about -10, against -16 to -25 lower down.
- **Zone 5x5 mean, p95.**
  - The medians are 0.8-3.3, and 73-91% of the checked px are within 8.
  - The tail sits on tone edges in his-right's own image that run into the zone boundary:
    - Z1: the waist shadow-strip edge (x_m about 850, rows 933-945 and 1008-1024).
    - Z3: the hip sheen edge (x_m 825-839, rows 1103-1146).
    - Z4: the blend ends and the rip fringe (x_m 795-798).
    - Z2: the tail was not traced to one edge.
- **Z4 grain 1.31 against 1.3.**
  - The ring's robust grain is 0.34 luma and the zone's is 0.44, both under half a level.
  - On 8-bit values this measure only takes a few discrete values. Over 31 grain amplitudes (0-1.5) it gave 0.17, 0.44 or 0.53-0.76, and nothing between 0.18 and 0.43.
  - 0.44 is the closest available value.

## Diff

- M_B = (T ∪ O ∪ Z4) dilated 4 px, plus the seam band ±3 rows.
  - 74,419 px.
  - Box in the original orientation: x 695-876, rows 820-1470.
- Changed: 67,647 px.
  - Box in the original orientation: x 699-872, rows 824-1466.
  - 0 changed px outside M_B.
- Overlay: check/arm_mask_diff.png. The M_B outline is cyan and the changed px are magenta.

## Four views, hand table

| view | elbow (blush centroid row) | wrist (glove cuff top) | lowest fingertip |
|---|---|---|---|
| front, his right / his left | 903 / 906 | 1106 / 1105 | 1291 / 1289 |
| back, his right / his left | 912 / 909 | 1115 / 1116 | 1304 / 1300 |
| his-left side | 956 | 1226 | 1465 |
| his-right side before | 896 | 1103 | 1298 |
| his-right side after (measured) | 956 (955.8) | 1226 | 1465 |

- Both side views now match each other.
- Both sit below the front and back views:
  - the elbow by 44-53 rows;
  - the wrist by 110-121 rows;
  - the fingertips by 161-176 rows.
- His-right now wears his-left's knit glove with the folded ribbed cuff.

**Reverse direction.** Moving his-left's arm to his-right's old rows would make all four views agree with each other and with canon. In canon, the wrists line up with the waistband and the fingertips reach the crotch line. That direction was not done here.

## Spend

- $0. Venice was not used, so vimg.py status was not run.

## Images read and viewed

- **Viewed:** crops cut from his-left and his-right (display set) and from the new output: check/arm_*.png and work_arm/t*.png.
- **Front and back:** read by code (md5, and the hand table from the ARM tools). They appear at 1/4 size in check/arm_overview.png.
- **OG set:** not opened and not read.

## Check images (bulge_match/check/)

- arm_before_after.png: his-right before | after | his-left mirrored, full forearm and hand, 1x.
- arm_junction.png: seam and elbow, 4x.
- arm_waist.png: waist gap and front line, 4x.
- arm_band.png: waistband and back tab, 3x.
- arm_hand.png: glove, hand and nails, 2x.
- arm_hip_z4.png: hip, pocket line and the Z4 band, 3x.
- arm_mask_diff.png: M_B outline and changed px.
- arm_overview.png: front | back | his-left | his-right after, at 1/4 size.
