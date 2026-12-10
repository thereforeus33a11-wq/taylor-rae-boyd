# Fix A: his-left bulge (9 Dec)

ROOT = `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad`. Spec: `ROOT/bulge_match/SPEC.md`, section 2.

## Result

| | path | md5 |
|---|---|---|
| output | `ROOT/bulge_match/final_bulge/clothed_hisleft.png` (1664x2496 RGB) | c6316057100667febd08147575cbd37b |
| input his-left (read only) | `ROOT/fly_closed/final/clothed_hisleft.png` | 1cf8ff4978b14c4bdbd15a4df6871ca1 (unchanged after the run) |
| input his-right (read only) | `ROOT/fly_closed/final/clothed_hisright.png` | a7de8129d7517121ae98c504ebe5606c (unchanged) |
| front (not touched) | `ROOT/fly_closed/final/clothed_front.png` | f1824978ec4b3082edc38d9d9d88a561 (unchanged) |
| back (not touched) | `ROOT/fly_closed/final/clothed_back.png` | 98c11659462eda3d3cf262c72bd8c7be (unchanged) |

His-left now has his-right's rounded, moderate bulge under the closed fly, on the same rows as his-right and the front
view. Only the jeans front at the crotch changed. Face, expression, A-pose, hands, arms, rips, seams, waistband, belt
loops, rivets and all shading outside the mask are byte-identical. Two runs give the same md5.

**Diff.** Mask 4,488 px, box x 661-712, y 1180-1302 (52 x 123 px). Changed 3,364 px, box x 664-708, y 1182-1300.
Changed outside the mask: 0. The largest channel change (182) is background turned into the new outline in front of
the old edge.

**Spend.** $0. No image generation was used and `vimg.py` was not run.

## Method (procedural, `tools/fix_bulge.py`)

1. **Source.** S(x, y) = mirrored his-right at (x + 5, y): dx -5, dy 0, whole pixels, no resampling.
2. **Target edge.** His-right's mirrored front edge minus 5 on rows 1180-1292; his-left's own edge from row 1293.
   The two edges are 684.7 and 684.5 at row 1293.
3. **Mask M_A.** Rows 1180-1302. Front limit: the target edge minus 5 px. Back limit: x 712 on rows 1180-1214, a
   straight line 712 -> 701 on rows 1214-1244, x 701 on rows 1244-1302. His-left's dark near-thigh line, light rim,
   light streak, rips, waistband and everything above row 1180 lie outside it.
4. **Outline.** His-right's outline is copied with its dark core. The anti-alias pixels in front of the core are
   re-matted: alpha comes from luma between his-right's background and the core, and the rest is his-left's own
   background on that row. At rows 1286-1292, his-left's own light rim in front of its old thigh line stays in front of
   the new outline, so the corner at row 1293 runs straight into his-left's thigh line and its rim.
5. **Rows 1293-1302.** His-left keeps its outline and background. Behind the outline (x 686 and more), the mound's
   under-shadow fades out from row 1290 to row 1302. On those rows the source is re-aligned row by row with whole-pixel
   shifts of 0-8 px, so that his-right's outline sits on his-left's outline.
6. **Feathers.**
   - Top: rows 1180-1192, alpha 0 -> 1 (smoothstep). The front edges are within 0.3 px there and the three
     fly-stitch lines fall on the same columns.
   - Back, rows 1180-1240: 7 px erode, 2.0 px blur, ending at the back limit. Blended over rows 1240-1248 into the
     dark-line setting.
   - Back, rows 1248-1302 (on his-left's dark line): 1 px erode, 1.0 px blur.
   - Front: no feather, only the re-matted anti-alias.
7. **Colour.** The denim in his-left is 3-4 levels lighter than in his-right: median (27,25,30) against (24,21,27)
   on rows 1150-1185, x 686-715. A harmonic membrane offset is solved inside the denim part of the mask and clamped
   to +-6 levels. Its boundary values are:
   - top row and upper back edge (rows 1180-1244): local 9x9 median differences, smoothed along the edge;
   - lower back edge (on the dark line) and bottom row: the global denim difference (4,3,3);
   - the outline: 0.

   Interior mean offset: (0.9, 0.6, 0.6). It is not applied to the outline core or the 2 px behind it.

### Where this differs from SPEC A4-A5

- **Back feather on the dark-line rows.** It is 1 px erode instead of 3. With 3 px, his-left's old fly-stitch line at
  x 698-700 (rows 1248-1278) stays as a light line, luma 35-45, right in front of the dark line. With 1 px it fades
  to a faint line, luma 26-29, about what his-right has at the same place (20-22).
- **Top ramp.** It covers the outline as well as the interior. The edges coincide there, so this leaves no seam at
  row 1180.
- **Membrane on the lower back edge and bottom row.** The global denim difference is used there instead of local
  differences. Local differences there compare his-left's dark line with his-right's under-shadow, which is content,
  not tone.
- **Outputs.** Paths follow this task: `final_bulge/` and `check/bulge_*`, instead of SPEC section 0's `out/` and
  `check/` names.

## Before / after (his-left frame; his-right mirrored for reference)

| | his-left before | his-left after | his-right mirrored |
|---|---|---|---|
| fly line x (median rows 1150-1190) | 678.5 | 678.5 | 683.8 |
| most forward x / row | 677.0 / 1150 (no peak) | 667.2 / 1248 | 672.2 / 1248 |
| protrusion over the fly line | 1.5 px | 11.3 px | 11.6 px |
| rows ahead of the fly line (run around the peak) | none | 1209-1284 (75) | 1207-1284 (77) |
| circle-fit radius, peak +-20 rows | 35.4 px (a near-straight edge with the kink) | 45.4 px | 45.5 px |
| swell top / thigh junction | none | 1193 / 1293 | 1193 / 1310 |
| chord projection (band corner -> row 1400), reported | 3.4 px | 16.2 px | 26.3 px |
| undercut, peak -> junction, reported | - | 16.8 px | 29.4 px |
| mound depth, front -> near-thigh dark line, rows 1240-1265, reported | - | 30-38 px | 50-52 px |
| last fly-stitch row (MEASURE light tracks) | 1278 | 1240 | 1243 |
| kink at rows 1265-1271 | yes | gone | - |

The chord projection, undercut and mound depth are smaller than his-right's. His-left's thigh and near-thigh line sit
21.8-23 px further forward than his-right's, and they were kept, as the spec sets out.

Front edge every 10 rows (new / target = his-right mirrored - 5 / before):

| y | 1180 | 1190 | 1200 | 1210 | 1220 | 1230 | 1240 | 1250 | 1260 | 1270 | 1280 | 1290 | 1300 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| new | 679.3 | 679.6 | 679.4 | 678.3 | 675.9 | 672.5 | 669.1 | 667.4 | 668.1 | 671.0 | 676.0 | 682.6 | 684.2 |
| target | 679.3 | 679.6 | 679.4 | 678.2 | 675.9 | 672.4 | 669.1 | 667.4 | 668.1 | 671.0 | 675.9 | 682.5 | (his-left 684.2) |
| before | 679.3 | 679.6 | 680.3 | 680.8 | 681.3 | 681.4 | 681.6 | 682.4 | 683.0 | 685.7 | 685.2 | 684.6 | 684.2 |

The full table, every 5 rows, is in `check/bulge_PROOF.json` -> `profile_rows_every5`.

## Pass bars (SPEC A7), measured by `tools/proof_bulge.py`

| bar | value | his-right / reference | bar | result |
|---|---|---|---|---|
| 1a edge vs his-right mirrored -5, rows 1193-1290 | max 0.05 px, mean 0.01 | - | <= 3 px | pass |
| 1b rows 1291-1302 between the two lines; row step | between; max step 0.82 px | - | <= 1.5 px | pass |
| 2a protrusion over the fly line (678.5) | 11.3 px | 11.6 | 10.4-12.8 | pass |
| 2b peak row | 1248 | 1248 | 1243-1253 | pass |
| 2c rows ahead of the fly line | 75 (1209-1284) | 77 (1207-1284) | 65-79 | pass |
| 2d circle-fit radius | 45.4 px | 45.5 | 41-50 | pass |
| 3a upper half, depth 2-8, mean luma | 30.0 | 30.0 | +-3 | pass |
| 3b lower half, depth 2-8 | 16.3 | 15.6 | +-3 | pass |
| 3c lower half, depth 8 to B(y)-2 | 19.3 | 17.6 | +-3 | pass |
| 3d crease tracks starting on the mound (depth 3-25, rows 1213-1285) | 0 | 0 | none | pass |
| 3e last fly-stitch row | 1240 | 1243 | 1238-1248 | pass |
| 4 outline: min luma every row 1180-1302 | max 14.1 (row 1220), mean 9.3 | 14.1 on the same row | <= 14 | **fail by 0.1** |
| 4 outline: line width (luma < 40) | 3-4 px on rows 1190-1231, 6 px on row 1232 | the same on every row | 3-5 px | **fail on row 1232** |
| 5a ring 1-6 px in front, rows 1181-1292 | mean +0.31 vs background 10-20 px out | before, same pixels: +0.57 | +-2 | pass |
| 5b mean Sobel across feathers (top / back / bottom) | 4.43 / 1.58 / 3.30 | his-left denim p90 19.55 | <= p90 | pass |
| 5c stitch lines continuous, rows 1180-1196 | max 1 px row to row | - | <= 1 px | pass |
| 6 changed outside the mask; input md5 | 0; unchanged | - | 0 | pass |
| 7 mound rows cover the front view's bulge rows 1205-1296 | 1193-1293, 96.7 % | - | >= 90 % | pass |

**Bar 4, why not.** Both shortfalls are his-right's own outline pixels, copied unchanged as rule 4 requires ("a
transplanted outline keeps its own dark core").
- On row 1220 his-right's core is luma 14.1 against 9-13 on the rows around it.
- On row 1232 the core is 3 px (21, 13, 21). The 36-38 luma denim right behind it is under 40, so the "< 40" run
  counts 6 px.

No pixel was changed to pass the bar.

How the measurements are defined:
- **Bar 4 line width.** Measured on rows where denim of luma 40 or more lies within 6 px behind the line (rows
  1190-1232). On the other rows the denim right behind the outline is itself under 40 (the stitch lines at 36-39 on
  rows 1181-1189, and the lower under-shadow), on his-right as well.
- **Bar 5a.** The 10-row blocks at rows 1191-1200 (-2.2) and 1291-1292 (+4.5) are his-left's own background, the same
  values before the edit (-2.1 and +4.9 on the same pixels). The edit changes ring pixels by at most 5 luma, on the
  re-matted anti-alias.
- **Bar 3d.** The one light track on the mound rows enters from above at row 1213. It is the fly stitching and the
  mound-top sheen, and his-right has the same track (rows 1213-1250). No track starts on the mound.

## Files

- `ROOT/bulge_match/tools/fix_bulge.py`: the fix (`--hisleft --hisright --out --mask-out [--weight-out --json
  --dark-erode]`).
- `ROOT/bulge_match/tools/proof_bulge.py`: the pass bars (`--before --after --hisright --front --back --mask --weight
  --json --diff-out`).
- `ROOT/bulge_match/tools/crops_bulge.py`: the review crops.
- All three import only `front_edge`, `luma` and `smooth1d` from `ROOT/bulge_match/measure/tools/common.py`. Nothing in
  `measure/` was modified.
- `ROOT/bulge_match/check/bulge_mask_hisleft.png` (0/255) and `bulge_weight_hisleft.png` (blend weight x 255).
- `ROOT/bulge_match/check/bulge_diff_hisleft.png`: red = change x4, green = mask unchanged, blue = changed outside the
  mask (none).
- `ROOT/bulge_match/check/bulge_PROOF.json`: md5s, diff, profile rows, every bar value, tracks.
- `ROOT/bulge_match/check/bulge_before_after.jpg`: his-left before | after | his-right mirrored, box x 450-1250, y
  1050-1650, 1x.
- `ROOT/bulge_match/check/bulge_before_after_zoom.jpg`: the same three panels, box x 610-770, y 1150-1330, 3x, gamma
  0.7.
- `ROOT/bulge_match/check/bulge_crotch_after_pair.jpg`: his-left after | his-right mirrored, 1x.
- `ROOT/bulge_match/check/bulge_diff_zoom.png`: change and mask edge, x 640-730, y 1165-1315, 4x.
- `ROOT/bulge_match/work_bulge/`: working files (v1, v2 = final, peeks).

Rerun:

```
D=ROOT/fly_closed/final; cd ROOT/bulge_match
python3 tools/fix_bulge.py --hisleft $D/clothed_hisleft.png --hisright $D/clothed_hisright.png \
  --out final_bulge/clothed_hisleft.png --mask-out check/bulge_mask_hisleft.png \
  --weight-out check/bulge_weight_hisleft.png --json work_bulge/final_fixinfo.json
python3 tools/proof_bulge.py --before $D/clothed_hisleft.png --after final_bulge/clothed_hisleft.png \
  --hisright $D/clothed_hisright.png --front $D/clothed_front.png --back $D/clothed_back.png \
  --mask check/bulge_mask_hisleft.png --weight check/bulge_weight_hisleft.png \
  --json check/bulge_PROOF.json --diff-out check/bulge_diff_hisleft.png
```

## Images read and viewed

| image | how |
|---|---|
| `fly_closed/final/clothed_hisleft.png`, `clothed_hisright.png` | read by the tools; viewed as crops |
| `fly_closed/final/clothed_front.png`, `clothed_back.png` | md5 only |
| `final_bulge/clothed_hisleft.png` | read by the tools; viewed as crops |
| `bulge_match/peek/crotch_pair.jpg`, `measure/overlay_crotch_profiles.png` | viewed (display-set crops made earlier) |
| `bulge_match/check/bulge_*` and `work_bulge/*` crops | viewed (made from the display set and the output only) |
| OG set (`venice_help/turnaround/final/`) | not opened |
| `SPEC.md`, `measure/MEASURE.md`, `MEASURE.json`, `measure/tools/*.py` | read |
