# Right arm/hand match: measurements (9 Dec)

All numbers come from code in `tools/` (run from `tools/` in this order): `arm_main.py` -> `_arm.json`,
`arm_fb.py` -> `_arm_fb.json`, `arm_rebuild.py` -> `_arm_rebuild.json`, `arm_extra.py` -> `_arm_bands.json`,
`_arm_waistgap.json`, `arm_assemble.py` -> `ARM.json`, `arm_overlays.py` -> the three `overlay_arm_*.png`.
Working crops viewed while measuring (display set only) are in `arm_work/`. Shared functions: `armlib.py`, `common.py`. No input was changed
(md5 after the runs: his-left 1cf8ff49..., his-right a7de8129..., front f1824978..., back 98c11659...).
Only the display set (`fly_closed/final/`) was read. The OG set was not opened.

**Frame.** Side views: his-right mirrored (x_m = 1663 - x_orig), y unchanged, both face image-left, smaller x =
further forward. Where a box is for editing his-right, the original-image x is given too (x_orig = 1663 - x_m).

**Masks.** Skin: R > 120, R - B > 18, luma > 85. Glove/tee/nails: neutral black (chroma <= 3.5, |B - R| <= 2,
luma < 80, 5x5 majority). Denim is told apart by its blue cast (B - R = 3, chroma 5). Arm = tracked skin run per row.
Nails = dark, non-blue px grown from each finger's skin tip, each px owned by the nearest finger.

## Headline numbers

| | his-left (reference) | his-right today | R - L | front view (his R / his L) | back view (his R / his L) |
|---|---|---|---|---|---|
| elbow row (blush centroid) | **956** | 896 | -60 | 903 / 906 | 912 / 909 |
| elbow back point (most posterior back edge), row | 949 (x 957) | 886 (x 949) | -63 | - | - |
| wrist = glove cuff top, mid row | **1226** | 1103 | -123 | 1106 / 1105 | 1115 / 1116 |
| glove rows (top-bottom) | 1211-1390 | 1095-1219 | | 1080-1225 / 1081-1223 | 1089-1232 / 1103-1231 |
| knuckle row (finger skin tops) | **1385** | 1219 | -166 | - | - |
| lowest fingertip (nail tip) row | **1465** | 1298 | -167 | 1291 / 1289 | 1304 / 1300 |
| forearm angle from vertical | -2.6 deg | -6.6 deg | | | |
| forearm length, elbow -> cuff mid | 270.3 | 208.5 | -61.8 | | |
| hand length, cuff mid -> mean fingertip | 221.9 | 172.2 | -49.7 | | |

(Angle sign: + = lower end further back; - = lower end further forward. Both forearms lean slightly forward.)

**The front and back views agree with his-right today, not with his-left.** Elbow 903-912, cuff 1105-1116,
fingertips 1289-1304 in the front/back views; his-right side view 896 / 1103 / 1298 (within 3-13 rows); his-left side
view 956 / 1226 / 1465 (44-176 rows lower). Moving his-right's arm to his-left's rows makes both side views disagree
with the front and back views by about 120 rows at the wrist and 160-175 rows at the fingertips. See
`overlay_arm_four_views.png`.

## Landmarks, side views (mirrored frame)

| landmark | his-left | his-right today | R - L |
|---|---|---|---|
| shoulder joint (circle fit to the deltoid rim, r 68 / 69 px) | (904.1, 609.4), resid 2.9 | (880.9, 592.0), resid 1.2 | (-23.2, -17.4) |
| shoulder specular highlight | (888.2, 590.7) | (876.9, 557.2) | (-11.3, -33.5) |
| deltoid rim top row above the highlight | 544.7 | 522.4 | -22.3 |
| tee hem on the arm: rows min/median/max (columns) | 742 / 758 / 777 (858-951); front col 777, back col 758 | 712 / 714 / 734 (850-939); front col 721, back col 713 | -44 (median) |
| first full-width bare-arm row | 790 | about 750 | |
| upper arm angle (fit rows) | -0.1 deg (768-941) | +3.4 deg (724-881) | |
| upper arm width at rows 800 / 850 / 900 | 98 / 89 / 81 | 86 / 79 / 82 | -12 / -10 / +1 |
| upper arm centre x at 800 / 850 / 900 | 910.0 / 910.0 / 909.9 | 900.5 / 903.5 / 906.5 | |
| elbow (blush centroid row, arm centre x) | (914.5, 956); edges 872-957, width 85 | (907.0, 896); edges 866-948, width 82 | (-7.5, -60) |
| elbow blush: centroid / half-max rows | (930.9, 955.8) / 919-992 | (922.8, 895.8) / 866-925 | |
| forearm centre x at elbow / +80 / +160 / +240 | 910.8 / 907.2 / 903.7 / 900.1 (rows 956/1036/1116/1196) | 907.2 / 898.0 / 888.7 (rows 896/976/1056) | |
| forearm width at elbow+40 / +120 / +200 | 88 / 78 / 60 (rows 996 / 1076 / 1156) | 87 / 69 / 54 (rows 936 / 1016 / 1096) | |
| forearm width 10 px above the cuff | 47 | 53 | +6 |
| cuff top: front / back / mid | (873, 1220) / (922, 1225) / (897.5, 1226) | (857, 1103) / (907, 1108) / (882.0, 1103) | mid (-15.5, -123) |
| cuff top slope (+ = back end lower) | 4.4 deg | 6.6 deg | |
| glove box x0,y0,x1,y1 | 831, 1211, 952, 1390 (121 x 179) | 810, 1095, 923, 1219 (113 x 124) | |
| cuff top -> knuckle | 159 px | 116 px | -43 |
| glove front/back x by row | 855/941 (1221-1261), 846/938 (1281), 832/941 (1301), 831/951 (1321), 855/951 (1351), 855/935 (1371) | 839/921 (1105), 828/912 (1145), 812/912 (1165), 839/914 (1195), 846/902 (1215) | |
| thumb skin box | 815-845, 1332-1378 | 800-824, 1174-1205 | |
| thumb nail tip lowest / front-most | (809, 1391) / (801, 1383) | (798.5, 1208) / (796, 1203.5) | |
| finger tips front -> back (nail tips) | (882.5, 1456), (903, 1465), (925, 1450), (934.5, 1419) | (846, 1261), (862.5, 1292), (881, 1298), (895, 1286), (907, 1239)* | |
| lowest fingertip | (903, 1465) | (881, 1298) | (-22, -167) |
| hand box (glove + thumb + fingers + nails) | 801, 1211, 952, 1465 | 796, 1095, 923, 1298 | |
| hand axis, cuff mid -> mean fingertip | 221.9 px, 1.7 deg tips back | 172.2 px, 0.9 deg tips forward | |
| shoulder joint -> elbow | 346.7 | 305.1 | -41.6 |
| shoulder highlight -> lowest tip, rows | 874.3 | 740.8 | -133.5 |

\* his-right's fifth skin piece (903-912, 1214-1236) is a short sliver at the back of the hand under the glove edge.

The his-left glove is a knit with a folded ribbed cuff; the his-right glove is smooth and glossy with a cuff fold.
Both show the thumb forward through a thumb hole and four fingers down with black pointed nails.

## Hand vs hip / butt / thigh

| | his-left | his-right today |
|---|---|---|
| waistband top at the front (MEASURE) | 1078 | 1068 |
| waistband top 8 px in front of the arm / behind it | 1039 (x 857) / 1041 (x 955) | 1028 (x 851) / 1033 (x 924) |
| butt back-most row (x) | 1215 (1041.9) | 1183 (1047.8) |
| butt crease (back-edge max concave bend) row (x) | 1326 (990.2) | 1300 (994.1) |
| cuff mid row - butt back-most row | +11 | -80 |
| cuff mid row - butt crease | -100 | -197 |
| knuckle row - butt crease | +59 | -81 |
| lowest fingertip row - butt crease | +139 | -2 |
| cuff mid: x - front edge / back edge - x / depth fraction | 216.1 / 143.7 / 0.60 | 201.1 / 145.1 / 0.58 |
| knuckle mid: same | 202.2 / 85.7 / 0.70 | 185.2 / 176.0 / 0.51 |
| lowest fingertip: same | 198.2 / 62.3 / 0.76 | 187.3 / 112.5 / 0.63 |
| thumb tip: same | 118.8 / 167.5 / 0.42 | 114.9 / 246.9 / 0.32 |
| waist: background gap between torso back and arm front | rows 905-970, x 839-868 (max 29 px at 935-940) | rows 880-885 only (x 855-864) |

His-left: the glove sits on the back/side of the upper thigh, cuff level with the fullest part of the butt, fingers
ending 139 rows below the crease. His-right: the glove sits on the hip just under the waistband, fingertips level
with the crease.

## Registration between the side views (R - L)

| anchor | his-left | his-right | R - L |
|---|---|---|---|
| head top row | 74 | 71 | -3 |
| deltoid rim top row | 544.7 | 522.4 | -22.3 |
| shoulder highlight (x, y) | 888.2, 590.7 | 876.9, 557.2 | -11.3, -33.5 |
| shoulder joint (x, y) | 904.1, 609.4 | 880.9, 592.0 | -23.2, -17.4 |
| navel barbell rows | 990-998 | 960-975 | about -27 |
| waistband top at front | 1078 | 1068 | -10 |
| butt back-most row (x) | 1215 (1041.9) | 1183 (1047.8) | -32 (+5.9) |
| butt crease row | 1326 | 1300 | -26 |
| back of knee row | 1627 | 1624 | -3 |
| sole bottom row | 2453 | 2453 | 0 |
| abdomen front edge 1100-1200 (MEASURE fit) | | | dy -8, x +5.5 |
| upper arm edges rows 790-880 (mean) | | | front +1.5, back -8.2, centre -3.4 |

Proposal: **dy 0** (head, knee, sole within 3 rows; the request is for the same rows). **dx +2** (arm front edges
at the junction rows 790-880) or **dx +5** (torso front +5.5, butt back +5.9). His-right's shoulder, navel,
waistband, butt and crease sit 10-33 rows higher than his-left's, so with dy 0 the hand lands at his-left's rows
but 26-32 rows lower relative to his-right's butt than it sits on his-left. A butt-crease registration (dy -26)
keeps the hand-to-butt relation and puts every row 26 above his-left's (`targets_on_hisright` has all three).

## Target landmarks on his-right (dx +2, dy 0)

| landmark | mirrored (x, y) | his-right original (x, y) |
|---|---|---|
| elbow (arm centre at blush row) | 916.5, 956 | 746.5, 956 |
| elbow back point | 959, 949 | 704, 949 |
| cuff top front / mid / back | 875, 1220 / 899.5, 1226 / 924, 1225 | 788, 1220 / 763.5, 1226 / 739, 1225 |
| glove box | 833, 1211, 954, 1390 | 709, 1211, 830, 1390 |
| knuckle row | 1385 | 1385 |
| thumb tip lowest / front-most | 811, 1391 / 803, 1383 | 852, 1391 / 860, 1383 |
| finger tips | 884.5,1456; 905,1465; 927,1450; 936.5,1419 | 778.5,1456; 758,1465; 736,1450; 726.5,1419 |
| hand box | 803, 1211, 954, 1465 | 709, 1211, 860, 1465 |

x relative to his-right's own body at these rows (target vs his-left):

| | his-left: x - front / back - x | target on his-right: x - front / back - x / x - seam(875) |
|---|---|---|
| cuff mid (1226) | 216.1 / 143.7 | 221.1 / 140.9 / +23.9 |
| thumb tip (1391) | 118.8 / 167.5 | 98.8 / 173.2 / -63.5 |
| lowest fingertip (1465) | 198.2 / 62.3 (seam +58) | 176.3 / 67.2 / +31.0 |
| elbow (956), x - abdomen front | 228.8 | 233.1 |

Against the back edge (butt/thigh back line) every point is within 6 px (worst +5.7, thumb). Against the front edge
the thumb and fingertip are 20-22 px off because his-right's thigh is that much thinner at those rows (MEASURE: leg
depth L - R +18..+25). Against the side seam the fingertip is 27 px off (his-left seam x 845 at 1465, his-right 874).

## What today's right forearm/hand covers on his-right (rebuild after a dx +2, dy 0 transplant)

Uncovered (today's arm/hand outside the target, 3 px line margin): **8,741 px**, one main piece, mirrored box
793, 879, 872, 1264 (original 791, 879, 870, 1264). x-runs every 20 rows (mirrored):

| rows | uncovered x | what is next to it on his-right |
|---|---|---|
| 900-1000 | 862-868 (900), 857-871 (920), 855-872 (940), 854-869 (960), 855-865 (980) | torso skin (waist); his-right has no background gap here, his-left has one (x 839-868) |
| 1000-1090 | 856-865 (5-10 px sliver) | torso skin to about 1027, then waistband |
| 1100-1200 | 837-867, 836-868, 829-870, 813-871, 800-871, 793-819 + 837-870 | old glove front half + thumb: denim (hip sheen, front pocket curve, waistband lower edge) |
| 1220-1264 | 845-853, 839-853, 842-852 | old index finger: denim |

Newly covered (target outside today's arm, 27,650 px): back edge of the upper arm/elbow x 945-961 (rows 800-1000,
background behind the arm today), waistband/butt top x 916-957 (1020-1100), hip/butt denim x 904-946 (1100-1280),
and x 803-956 from 1300 to 1465 (glove, thumb, fingers).

Structures on his-right around the hand (mirrored; original in brackets):

- **Waistband top**, measured where clear of the arm: x 770 -> 1057, 780 1053, 790 1048, 800 1044, 810 1041, 820
  1037, 830 1034, 840 1032, 850 1028 | 960 1012, 970 1017 (back silhouette starts curving down at 980+). Under the
  arm (x 856-947) it runs about 1028 -> 1013 (11 deg rising backward). Lower seam (front columns 770-830):
  1102-1110, fit 1106 at x 840-880. At the band rows (1013-1106) today's forearm hides x 857-927; the target
  forearm hides x 865-953. The strip x 857-870, rows 1028-1106 must be rebuilt from his-right's band at x 840-855;
  x 924-953 of the band (and the butt top behind it) becomes covered.
- **Back tab** (tan, mean RGB 122/98/83): box 821, 1080, 835, 1101 [828, 1080, 842, 1101], 220 px. Not covered
  today (2 px from today's cuff corner) or by the target (31 px clear). Keep as is.
- **Back pocket welt**: light ridge from (962, 1120) to (1008, 1106), -17 deg (back end higher); box 962, 1104,
  1008, 1124 [655, 1104, 701, 1124]. 36 px behind today's arm, 17 px behind the target arm. Keep as is.
- **Side seam**: visible rows 1320-1540, x 873.8-876.5 (vertical, -0.7 px per 100 rows) [x 787-789]. Not visible
  above 1310. On the extrapolated line it is under today's arm/hand rows 1040-1298 and under the target rows
  1040-1450, so after the transplant it shows again only below the fingertips (1450+). His-left's seam (mirror
  guide) runs x 824 (1080) -> 830 (1180) -> 835 (1240) -> 836 (1300) -> 842 (1400) -> 850 (1500), 33-50 px further
  forward than his-right's; with dx +2 it would fall at x 826-838 inside the rebuild zone (x 793-872), where
  his-right's own straight seam line does not pass. His-right's tab (x 821-835) sits where
  his-left's seam meets its belt loop; whether his-right's seam bends forward to the tab under the old glove is not
  visible.
- **Front pocket curve** (light ridge): visible x 775-805 at rows 1140-1150 and at x 825 (1143); under today's thumb
  at x 810-820 and 830-850 (rising toward the band). Continue it through the rebuild zone to the band.
- **Denim luma** (5x5 mean), his-right: hip sheen in front of the old glove x 810-830, rows 1100-1160, luma 50-88;
  front of that x 760-800 luma 32-44; behind the hand x 920-960 luma 41-67 (rows 1120-1200) falling to 22-35 by
  1260; above the cuff x 860-930 luma 20-24. His-left at the same places: sheen streak x 790-815, rows 1120-1260,
  luma 62-121. Full grid in `ARM.json -> rebuild_on_hisright -> hisright_structures_2 -> denim_luma_grid`.
- **Dark band** below today's fingertips: rows 1302-1318 are 5-7 luma darker than 1290-1298 and 1322-1334 (x
  800-925 means 36 / 26 / 33), columns 796-826, 870-876, 901-926 darker by 3+; box 790, 1300, 926, 1320 [737, 1300,
  873, 1320]. The seam ridge is lost in it. 70% of its columns 790-925 fall under the target glove.
- **Rips**: nearest rip px (792, 1317) is 33.8 px from the target (41.0 from today's hand). No rip is covered.

Sleeve junction: his-right's tee hem crosses the arm at rows 712-734; his-left's bare arm is full width from 790.
Rows 790-880: front edges agree (R - L 0..+3), his-left's back edge is 12 px further back at 790-810, 6 at 860, 1 at
880 (widths 98 vs 86 at 800). Rows 734-790 are his-right's own arm; the step at the back edge closes by 880.

## Front and back views (reference only, untouched)

| | his right hand | his left hand |
|---|---|---|
| front: glove box | 284, 1080, 430, 1225 (image-left) | 1245, 1081, 1391, 1223 (image-right) |
| front: cuff top median (range) | 1106 (1087-1118) | 1105 (1087-1119) |
| front: lowest fingertip | 1291 | 1289 |
| front: elbow blush centroid row | 902.8 | 906.4 |
| back: glove box | 1217, 1089, 1365, 1232 (image-right) | 287, 1103, 431, 1231 (image-left) |
| back: cuff top median (range) | 1115 (1096-1125) | 1116 (1097-1124) |
| back: lowest fingertip | 1304 | 1300 |
| back: elbow blush centroid row | 911.8 | 908.9 |

## Overlays (display set only)

- `overlay_arm_sides.png`: x 700-1100, y 470-1500 at 0.8x. Both side views (his-right mirrored): arm edges (cyan
  dots), deltoid rim points + circle + joint (orange), tee hem (yellow), elbow line + back point (red), forearm
  centre line (green), cuff top (white), glove box (gold), hand outline + box + nail tips (cyan), butt back-most and
  crease (violet). On his-right: his-left's arm/hand outline at dx +2, dy 0 (magenta).
- `overlay_arm_rebuild_hisright.png`: his-right x 740-1030 (mirrored) and the same area in the original
  orientation, y 760-1480 at 1x. Magenta = arm/hand today, cyan = target outline, orange = to rebuild; tab, welt,
  dark band boxes; seam line (solid where visible, faint where extrapolated); waistband top points; pocket curve.
- `overlay_arm_four_views.png`: front, his-left, his-right (mirrored), back, rows 820-1500 at 0.5x, with elbow,
  cuff and lowest fingertip rows.
