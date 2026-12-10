# Bulge match: measurements (9 Dec)

All numbers come from code: `tools/measure.py` -> `_part1.json`, `tools/measure2.py` -> `MEASURE.json`,
`tools/overlays.py` (adds `summary`, writes the overlays). Run in that order from `tools/`. Two full re-runs gave
byte-identical `MEASURE.json` and overlays. No input was changed (display md5s after the runs: his-left 1cf8ff49...,
his-right a7de8129..., front f1824978..., back 98c11659...).

**Frame.** His-right is mirrored (x' = 1663 - x), so both side views face image-left and a smaller x is further
forward. y is unchanged. Front edge = sub-pixel crossing of the midpoint between the row's background luma and the
denim just inside the edge.

## Images read

| Image | How |
|---|---|
| `fly_closed/final/clothed_hisleft.png` (1cf8ff49...) | measured and viewed (crops) |
| `fly_closed/final/clothed_hisright.png` (a7de8129...) | measured and viewed (crops, mirrored) |
| `fly_closed/final/clothed_front.png` (f1824978...) | measured and viewed (crotch crop) |
| `venice_help/turnaround/final/clothed_hisleft.png` (OG, 93646a83...) | pixels read by code only; no view, crop, save or print |
| `venice_help/turnaround/final/clothed_hisright.png` (OG, c01e08fc...) | pixels read by code only; no view, crop, save or print |
| `bulge_match/peek/crotch_pair.jpg`, `sides_small.jpg` | viewed (display-set crops made earlier) |
| `venice_help/him/HIM_DETAILS.md` | read: "Male bulge", items 30-32, size table |
| `fly_closed/MEASURE.md`, `NOTES.md`, `check/views.json` | read: edit masks of the closed fly |

## Verdict

**His-left (`clothed_hisleft.png`) is the side that is off.** Its jeans front from the band to the thigh is a straight
line (rms 0.83 px off a line over rows 1180-1340). His-right has a rounded moderate bulge whose rows match the front
view's bulge. The OG side views have the same left/right difference, so it was not caused by the closed-fly edit.

## Bulge profile, side views

| | his-left | his-right | front view |
|---|---|---|---|
| fly line x above (median rows 1150-1190) | 678.5 | 683.8 | - |
| most forward x, rows 1150-1340 | 677.0 (row 1150: no peak) | **672.2 at row 1248** | - |
| protrusion over the fly line | 1.5 px | **11.6 px** | - |
| max projection off the waistband-corner -> thigh (y 1400) chord | 3.4 px (row 1334) | **26.3 px (row 1257)** | - |
| chord | (674.4,1080) -> (691.5,1400) | (680.2,1070) -> (713.9,1400) | - |
| rows: top / peak / junction with thigh | none (x 679.8 / 682.3 / 684.0 at R's rows) | **1193 / 1248 / 1310** | top 1199-1205, U bottom 1296, gap 1301 |
| rows ahead of the fly line | none | 1213-1285 (72 rows) | - |
| curvature at peak (1/px) | -0.008 (flat) | 0.083 | - |
| circle fit radius, peak +-20 rows | 131 px (near straight) | **45.5 px** (centre 717.8, 1251.6) | - |
| undercut peak -> thigh | - | 29.4 px at 1310, 35.1 px at 1360 | - |
| mound depth, front -> dark line behind it | - | 51.8 px (line at x 724) | - |
| size | - | height 117 (1193-1310) / 72 ahead of fly line | **width 113-115 (rows 1235-1245), 107 at 1260, 95 at 1270; height 91 (1205-1296)** |

Canon front (HIM_DETAILS): centred, x about 770-880, y about 1205-1298, about 100-120 wide x about 90 tall. Front
view measured: centre seam x 829, U-crease 779-894 at row 1235 (centre 836.5, 7.5 px toward image-right), U bottom
1296, thigh gap starts 1301, fly J-stitch ends 1199. His-right's bulge rows (swell from 1193-1213, peak 1248,
junction 1310) sit on the same rows as the front bulge (1205-1296). His-left has nothing there.

His-left kink: the front edge steps from 683.5 (row 1265) to 685.7 (row 1270), concave curvature -0.11 at row 1270:
the lower end of the closed-fly edit mask (rows to 1271).

### Row by row (mirrored frame; diff = his-left x - his-right x; proj = px in front of that side's chord)

| y | his-left x | his-right x | diff | proj L | proj R |
|---|---|---|---|---|---|
| 1180 | 679.3 | 684.3 | -5.0 | 0.5 | 7.0 |
| 1190 | 679.6 | 684.6 | -5.0 | 0.7 | 7.8 |
| 1200 | 680.3 | 684.4 | -4.1 | 0.5 | 9.0 |
| 1205 | 680.6 | 683.8 | -3.3 | 0.6 | 10.0 |
| 1210 | 680.8 | 683.2 | -2.5 | 0.6 | 11.2 |
| 1215 | 681.0 | 682.3 | -1.4 | 0.7 | 12.6 |
| 1220 | 681.3 | 680.9 | +0.4 | 0.7 | 14.5 |
| 1225 | 681.4 | 678.7 | +2.7 | 0.8 | 17.0 |
| 1230 | 681.4 | 677.4 | +4.0 | 1.0 | 19.0 |
| 1235 | 681.6 | 675.7 | +5.9 | 1.2 | 21.1 |
| 1240 | 681.6 | 674.1 | +7.5 | 1.3 | 23.3 |
| 1245 | 682.2 | 672.5 | +9.7 | 1.1 | 25.3 |
| 1250 | 682.4 | 672.4 | +10.0 | 1.1 | 26.1 |
| 1255 | 682.6 | 672.7 | +9.9 | 1.2 | 26.3 |
| 1260 | 683.0 | 673.1 | +9.8 | 1.0 | 26.3 |
| 1265 | 683.5 | 674.3 | +9.2 | 0.6 | 25.7 |
| 1270 | 685.7 | 676.0 | +9.8 | -0.9 | 24.4 |
| 1275 | 685.5 | 678.2 | +7.2 | -0.6 | 22.7 |
| 1280 | 685.2 | 680.9 | +4.2 | 0.0 | 20.5 |
| 1285 | 684.8 | 684.0 | +0.8 | 0.6 | 17.9 |
| 1290 | 684.6 | 687.5 | -3.0 | 1.0 | 15.0 |
| 1295 | 684.3 | 691.4 | -7.1 | 1.6 | 11.7 |
| 1300 | 684.2 | 695.4 | -11.2 | 2.0 | 8.3 |
| 1305 | 684.1 | 698.9 | -14.8 | 2.4 | 5.2 |
| 1310 | 684.0 | 701.9 | -17.9 | 2.7 | 3.0 |
| 1320 | 684.0 | 702.7 | -18.7 | 3.2 | 3.0 |
| 1330 | 684.4 | 703.5 | -19.1 | 3.3 | 3.1 |
| 1340 | 684.9 | 704.6 | -19.7 | 3.4 | 3.1 |

Every 5 rows from 1060 to 1460 are in `MEASURE.json` -> `profile_rows_every5`. Largest gap: his-left is 10.8 px behind
his-right at row 1249; his-right's chord projection exceeds his-left's by up to 25.4 px.

## Registration between the side views

| anchor | his-left | his-right (mirrored) | L - R |
|---|---|---|---|
| head top row | 74 | 71 | +3 |
| waistband top at the front, row | 1078 | 1068 | **+10** |
| waistband front corner x | 674.9 | 679.1 | -4.2 |
| waistband lower seam row (front +25 px) | 1122 | 1111 | +11 |
| waistband depth / top angle | 44 px / 9.1 deg | 43 px / 9.6 deg | +1 / -0.5 |
| his-right bulge rows (top/peak/junction) | - | 1193 / 1248 / 1310 | - |
| butt, back-most row (x) | 1215 (1041.9) | 1183 (1047.8) | +32 (-5.9) |
| butt-thigh junction row (back edge bend) | 1326 | 1300 | +26 |
| back of knee row (x) | 1627 (936.7) | 1624 (944.2) | +3 (-7.5) |
| kneecap row (front bump) | 1665 | 1670 | -5 |
| calf back-most row | 1829 | 1836 | -7 |
| boot top, front, row | 2003 | 2009 | -6 |
| toe front-most x (row) | 613.9 (2356) | 636.3 (2341) | -22.4 |
| heel back-most x (row) | 1012.5 (2415) | 1004.3 (2404) | +8.2 |
| sole bottom row | 2453 | 2453 | 0 |

Profile fits (best dy, mean dx at that dy, residual): legs front edge 1330-1990: dy +4, dx -25.9, 1.97 px; legs back
edge 1300-2000: dy +1, dx -4.7, 3.48 px; boots back edge: dy -4, dx +6.0. Thigh front 1320-1460: his-left 21.8 px
further forward. Near-thigh line (thin dark line + light rim running down the thigh front, rows 1270-1340): his-left
dark 701 / light 706, his-right dark 724 / light 729 (-23).

**For a transplant (his-right mirrored -> his-left):** dy +2 (legs, knee, sole give 0..+4; the band corner's +10 is
the band drawn lower, not a global shift). dx -5.3 at the fly line, but -21.8 at the thigh: a rigid copy cannot match
both. Target if the mound is put on his-left's fly line with his-right's shape (`hisleft_target_profile` in the JSON):

| y | his-left now | target (fly-line registered) |
|---|---|---|
| 1203 | 680.5 | 678.8 |
| 1213 | 680.9 | 677.4 |
| 1223 | 681.3 | 674.4 |
| 1233 | 681.5 | 671.2 |
| 1243 | 681.9 | 667.8 |
| 1248 | 682.3 | **666.9 (peak)** |
| 1258 | 682.8 | 667.6 |
| 1268 | 684.8 | 670.0 |
| 1278 | 685.3 | 674.5 |
| 1288 | 684.7 | 680.9 |
| 1293 | 684.5 | 684.5 (meets his-left's thigh line; keep his-left below) |

With that target: protrusion 11.6 px over the fly line (same as his-right), undercut to his-left's thigh 17.6 px
(his-right 29.4), mound depth to his-left's near-thigh line 34-39 px (his-right 52). Matching his-right's chord
projection instead puts the peak at 657.4 (21 px over the fly line), which is bigger than his-right relative to the
belly.

## Creases and shading (rows 1153-1340, 3-90 px inside the front edge, rips excluded)

Row-valley/ridge tracks (luma sigma 1.2, prominence >= 7, >= 12 rows): dark 5 (his-left) / 6 (his-right), light 9 / 5.

- **His-right:** fly stitching at x 686-711 ends at row 1243 (mound top). One dark stretch crease runs down-forward
  from the hip into the mound top (x 740 -> 728, rows 1191-1215, with a light streak beside it at 733 -> 724). A dark
  line behind the mound at x 723-726 (rows 1226-1326, luma 6-9) with a light rim behind it at 729-731 (rows
  1237-1288). **No crease on the mound surface.** Upper half lit: luma 35-48 at depth 4-16 px, rows 1202-1245,
  brightest (smoothed 47.3) at (688, 1231), 10.7 px inside the front. Lower half (rows 1256-1300, depth 0-45) a flat
  under-shadow, luma 15-17, #121013, std 2.2. Front contour line min luma 9.6 (max 14.1).
- **His-left, same rows:** fly stitching runs straight down to row 1278. A light streak runs down-forward (x 735 -> 711,
  rows 1205-1236) and turns into a vertical light rim at x 706-718 (rows 1235-1338, luma 80-92, brightest smoothed 79.9
  at (708, 1282)), with a dark line in front of it at x 700-705 (rows 1249-1340). Front strip (684-700) luma 14-30.
  No mound, no under-shadow, no stretch crease ending in a mound. Front contour line min luma 8.7 (max 27.2: weaker in
  places).

Patch luma (mean / p10 / p90), his-left vs his-right:

| patch | upper half (1193-1251) L | R | lower half (1252-1310) L | R |
|---|---|---|---|---|
| depth 2-8 px | 30.4 / 10.1 / 46.6 | 30.0 / 10.9 / 46.2 | 26.3 / 12.1 / 34.0 | **15.6 / 10.9 / 17.9** |
| depth 8-30 px | 25.0 / 18.2 / 34.2 | 28.6 / 20.2 / 42.1 | 40.3 / 12.9 / 87.2 | **17.0 / 15.9 / 18.9** |
| depth 30-60 px | 29.8 / 16.9 / 42.2 | 23.7 / 16.2 / 31.2 | 68.8 / 27.2 / 143.9 | 23.0 / 8.2 / 47.7 |

Front view: mean luma rows 1215-1280 image-left of the seam (his right) 27.7, image-right (his left) 31.0; sheen peak
(smoothed 44.3) at (849, 1202), image-right of the seam, upper part.

## OG side views (numbers only)

| front edge x | OG his-left | OG his-right (mirrored) |
|---|---|---|
| rows 1110-1209 | 634.2-679.0 (open flap) | 634.0-688.9 (open flap) |
| rows 1210-1272 | 674.0-686.4 | 672.5-686.6 |
| rows 1273-1340 | 684.0-685.6 | 677.3-704.6 |
| most forward, bulge zone | 684.0 at row 1314 (rows 1273-1340) | **672.6 at row 1254** |
| max chord projection, rows 1210-1340 | 8.4 px at row 1210 (flap edge) | **28.3 px at row 1257** |

- OG L - R: +11.6 (1250), +13.3 (1260), +9.9 (1270), +4.2 (1280), -11.2 (1300), -17.9 (1310); thigh 1320-1460 mean
  -21.8. **Same left/right difference as the display set.**
- OG = display: 0 differing px in x 600-899 for his-left rows 1273-1459 and his-right rows 1251-1459; front edges
  identical there. Inside the closed-fly masks the display front moved by at most 6.8 px (his-left, rows 1210-1272:
  OG 677 at rows 1215-1245 = bottom of the open flap, display 681-682) and 3.4 px (his-right, rows 1210-1250).
- The OG his-left never had a bulge: below the flap it is 684-686 from row 1250 down.

## Other left/right mismatches in the display side views (measured, not fixed)

| item | his-left | his-right (mirrored) | L - R |
|---|---|---|---|
| glove top (forearm skin ends), row | 1220 | 1104 | **+116** |
| finger skin top (glove bottom), row | 1385 | 1219 | **+166** |
| fingertip skin lowest row | 1453 | 1291 | **+162** |
| glove length | 165 px | 115 px | +50 |
| thumb skin | x 815-845, y 1332-1378 | x 800-823, y 1174-1205 | +158 rows |
| fingers x | 864-946 | 844-912 | +20 |
| navel barbell | x 675-682, y 990-998 | x 686-695, y 960-975 | about +27 rows |
| waistband top at front | 1078 | 1068 | +10 |
| leg depth front-to-back, rows 1350 / 1600 / 1800 / 2000 | 299 / 197 / 203 / 161 | 281 / 178 / 180 / 136 | +18 / +19 / +23 / +25 |
| boot length toe-heel | 398.6 px | 368.0 px | +30.6 |
| butt back-most row | 1215 | 1183 | +32 |
| outseam x (rows 1400 / 1600 / 1800) | 843 / 863 / 918 | 874 / 881 / 924 | -31 / -18 / -6 |
| rips (skin windows / clusters) | 9 / 6: rows 1302-1317, 1344-1392, 1436-1486, 1567-1623, 1683-1729, 1754-1767 | 12 / 4: rows 1263-1268, 1288-1354, 1453-1530, 1612-1721 (knee hole) | per canon each side view shows a different leg |
| fly stitching ends | row 1278 (straight) | row 1243 (at the mound top) | - |

The brass tab on his right belt loop shows only in his-right, as in canon. Head and hair differ by side, as in canon.

## Overlays (display set only)

- `overlay_crotch_profiles.png`: x 610-800, y 1050-1420 at 3x, gamma 0.6. Left: his-left with its front edge (cyan),
  his-right's front edge mirrored on top (magenta), chord (yellow), his-right bulge rows (green), band tops. Right:
  his-right mirrored with its edge and chord.
- `overlay_front_bulge.png`: front x 720-950, y 1170-1320 at 3x: U-crease valleys every 5 rows, seam, J-stitch end,
  canon top 1205, U bottom, gap top.
- `overlay_registration_sides.png`: both side views (his-right mirrored), x 450-1250, y 40-2470 at 0.5x: anchor rows,
  hand boxes, rip clusters.
