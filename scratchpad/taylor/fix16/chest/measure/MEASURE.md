# fix16 chest - measure step

Goal: make the front bust match the side bust in size and proportion.
This step only measures. It sets the target and builds the gate.
No v14, fix15, fix16/front or side file was changed.
cb07da2d was never opened.

All paths below are relative to `taylor/fix16/chest/`.

## 1. Alignment (align.json)

Common frame = her-left side, in pixels. Each view maps as `y_side = s * y_view + t`.
The scale is uniform, so x distances scale by `s` too.
Front axis x = 800. Back axis x = 836. Her-right = her-left mirrored (`x_hr = 1663 - x_hl`, same y).

Landmarks (y):

| landmark | front | her-left | back | how |
|---|---|---|---|---|
| crown | 79 | 89 | 80 | top ink row of the skull, ahoge excluded (auto check 78 / 89) |
| chin | 410 +-4 | 423 | - | eye; the front face is being rebuilt |
| shoulder top | 444 | 452 | 447 | outer ink edge |
| jugular notch | 490 | 485 | - | clavicles meet / neck meets chest |
| navel | 852 | 890 | - | cavity centre |
| band-aid (knee) | 1640 | 1668 | knee crease 1693 | centre |
| sole | 2401 | 2381 | 2407 | last silhouette row (auto) |

Fits into the side frame:

| view | fit | s | t | residuals (px) |
|---|---|---|---|---|
| front | upper (crown, chin, shoulder) | 1.0004 | 10.2 | -0.2, 2.6, -2.4 |
| front | global (crown, shoulder, band-aid, sole) | 0.992 | 15.6 | -4.9, -4.0, +25.5, -16.5 |
| front | crown-sole | 0.987 | 11.0 | - |
| front | **chest** (notch anchor, upper scale) | 1.0004 | -5.19 | notch 0 |
| back | upper (crown, shoulder) | 0.989 | 9.9 | 0, 0 |
| her-right | identity | 1 | 0 | - |

The front does not fit the side as one rigid body.
- With the head aligned, the front notch is 15 px low, the front navel 27 px high and the band-aid 17 px high.
- Notch to navel is 362 px on the front and 405 px on the side.
- The front neck is about 18 px longer than the side's.
- This is the known RULES_V15 G1-C torso compression. It is out of scope here.

Why the chest transform:
- The bust hangs from the ribcage, not from the head.
- The notch is the nearest solid landmark on the front's own torso.
- The head is being rebuilt, and the navel is a known outlier.
- The chin only feeds the scale. A 4 px chin change moves the scale by about 1 %, which is about 1 px across the bust.

Sensitivity: the side levels in front pixels under each fit.

| level | side px | chest (used) | crown-sole | upper | global |
|---|---|---|---|---|---|
| breast top | 530 | 535 | 526 | 520 | 519 |
| nipple | 576 | 581 | 572 | 566 | 565 |
| hem top at apex | 600 | 605 | 597 | 590 | 589 |
| hem bottom at apex | 613 | 618 | 610 | 603 | 602 |
| tan line at front | 629 | 634 | 626 | 619 | 618 |
| underbust fold | 646 | 651 | 643 | 636 | 635 |

The upper fit puts every level 15.4 px higher. Crown-sole puts them 8.6 px higher.
Only the chest fit agrees with the front's own nipples (579 now, 581 predicted).

## 2. Measurements (measurements.json)

Head height (HH) = chin - crown: front 331 px, side 334 px.

### Side (her-left, side px)

| item | value | HH from crown |
|---|---|---|
| breast top | y 530 +-4 (x 723); steepest point 526, inflection 534 | 1.32 |
| apex | (663, 572) | - |
| nipple | (667, 576) (RULES_V15 5.1) | 1.46 |
| hem top / bottom at the front contour | 600 / 613 (x 660) | 1.53 / 1.57 |
| bare tan line at the front | about 629 (x 708-726) | 1.62 |
| underbust fold | (676, 646); lowest underbust ink 646.5 | 1.67 |
| projection | 43.0 px horizontal at the apex; 39.8 px normal to the top-fold chord | - |
| base height (top to fold) | 116 px; top to nipple 46, nipple to fold 70 | - |
| upper-pole fraction | 0.40 | - |

Lower curve, apex to fold, x offset from the apex at 10 % steps:
0, 1, 2, 3, 3.6, 5, 6, 7, 8.2, 10.6, 13 px.
So the lower pole is full and nearly vertical, then it tucks in at the fold.
The upper slope is long and soft (60 px of run over 42 px of rise).
The hem band runs backward and down about 0.33 px per px.
The side's pale strip under the hem is 14-16 px.

### Front v14 (front px)

| item | value | HH from crown |
|---|---|---|
| breast top (soft, no ink) | about 545 | 1.41 |
| nipples / areolae | (709, 579) and (891, 579); areola 16-18 x 19 | 1.51 |
| hem top / bottom at x 708 | 600 / 613 (band 13 px); peak 594 at x 736-764 | 1.57 / 1.61 |
| pale strip | 9 rows; tan from 623 (clothed and bare agree) | 1.64 |
| lowest outline point | (702, 645) | 1.71 |
| lateral ink | x 655-662 for y 585-620; joins the torso contour at (641, 549-553) | - |
| medial ink end | x 774-790 | - |
| width per breast | 133 px | - |
| torso contour | x 635-640 and 960-965 | - |
| collar lower edge | x 700: 505, 720: 514, 760: 529, 800: 542 | - |

Front HH numbers run about 0.1 HH lower than the side's. That is the high front head, not the bust.

Front v14 vs the side, in front px under the chest transform:
- Nipple: matches (579 vs 581).
- Breast top: 10 px too low (545 vs 535).
- Fold: 6 px too high (645 vs 651).
- So the front mound is 100 px tall. The side's is 116 px. It reads squat and squared.
- Hem and tan line: 5 px too high (600/613/623 vs 605/618/627).
- Lower pole: lit. The front reveal is #E79E87. The side shows core shadow there (#C6785E / #C2775C).
- Width: fine (133 now, 132 target).

Palette (bare front): pale mid #F0C9AC, pale upper #EEC6AA, lateral edge #E0B89B, medial #DEB292, areola #DC9983, nipple #C07062, tan reveal #E79E87, rib tan #E3A086.

### Back (aligned with the back upper fit)

| level | back y | back torso width | front torso width |
|---|---|---|---|
| breast top | 526 | 292 | - (no contour yet) |
| nipple | 572 | 333 | 321 |
| fold | 643 | 353 | 331 |

The back is wider at these levels (lats). The front bust stays inside the front torso contour.
So the back silhouette agrees with the target. Nothing to change there.

### OG panels and spec

Checked: OG uploads 33a7fbe2, f0e82b9e and 9a2d88df, and the spec ("small bust").
- Small bust: the side agrees. 43 px of projection on a 116 px base is a small, round bust.
- Width: in the OG front panels each breast is 0.82-0.90 of the inter-nipple distance. They are wide and close-set.
  v14 is near 0.73. The target uses 0.725, widened from a first 118 px draft.
  Going wider would close the 28 px gap between the mounds or push past the existing lateral ink, which matches the side.
- Hem crossing: in the clearest OG panel the hem top sits about 5 px under the nipple (about 16 % of nipple-to-fold).
  The bare underside is about 61 % of nipple-to-fold.
  The side has the hem top at 34 % and the bare underside at about 47 %.
- Pale strip: 14-16 px on the side, 9 px on the front. RULES_V15 sets 9.
- The hem at the side seam agrees between the side and the front within about 4 px.

Verdict: the sides do not seriously disagree with the OGs.
- The side hem sits lower on the bust than in the OG.
- The side strip is wider than the front's.
These are minor. The sides were not changed.
The target follows the side for levels and the v15 rule for the 9 px strip.

## 3. Target (target.json)

Front px, v14 frame. Image-left breast = her right. Mirror about x = 800.

| level | v14 now | target | tol |
|---|---|---|---|
| breast top (soft, no ink) | 545 | 535 | 4 |
| nipple | 579 | 579 (kept) | 0 |
| hem top at apex | 600 | 605 | 3 |
| hem bottom at apex | 613 | 618 | 3 |
| bare tan line at apex | 623 | 627 | 2 |
| lowest fold | 645 | 651 | 3 |

The tan line is 627, not the side's 634. It sits one 9 px strip under the hem (618 + 9).

Shape, per breast:
- Superellipse mound. Centre (720, 593) and (880, 593). Semi-axes 66 x 58.
- Exponent 2.3 on the lower half (fuller lower pole) and 1.9 on the upper half.
- Lateral edge x 654, medial edge x 786. Gap between the mounds 28 px.
- Width 132, height 116 (w/h 1.14). Upper-pole fraction 0.38 (side 0.40).
- Nipple kept at (709, 579) and (891, 579). It sits 11 px lateral and 14 px above the mound centre.

Ink:
- Lower contour ink: from the existing junction (641, 553), a short curve into the mound, round the lower pole, ending near (782, 616).
- Core width 1.8 to 2.8 px at the entry, 3.0-3.5 px at the lower-lateral pole, tapering to 0.8 px at the medial end.
- The first 3 path points sit on the junction ink, just outside the mask. That ink stays as it is; the redraw joins it.
- No ink on the upper slope. A soft gradient only.
- No ink between the mounds. The sternum valley is a little darker.

Hem (clothed):
- Top edge anchors x 640-800: 637, 629, 621, 613, 608, 605.5, 605, 605.5, 606.5, 607.5, 608.5, 609 (PCHIP).
- Band 13 px. Pale strip 9 rows under it. The strip's lower edge is the bare tee-tan line.
- One arch over each breast, peaking at x 713-720 / 880-887, a gentle dip at the centre.
- The side-seam ends stay at x 640 / 960. The last bottom-edge points fall outside the mask, so they stay unchanged.

Shading:
- Lower-pole core shadow between the tan line and the fold. Target #C67A60.
- Cast shadow under the fold: #BA7256 at the ink, fading to #E3A086 in about 10 px.
- Thin reflected-light band 2-3 px above the lower ink.
- Light from the upper front, as in v14. Cel shading.

Keep:
- The logo stays where it is (bbox 845-913 x 540-587). A warp of up to 2 px to follow the mound is allowed. v15 G7 moves it later.
- K5: no nipple piercings and no shirt bumps.

Overlays and guide:
- `measure/target_overlay_bare.png`, `measure/target_overlay_clothed.png` (3x, box 620,500-980,690), and the `_2x` versions.
- `measure/guide_front_side.png`: front | side (chest transform) | back, bare and clothed rows, with level lines.

## 4. Allowed mask (allowed_mask.png)

- 48,899 px. Bbox x 639-961, y 505-676. White = may change.
- Top: 5 px under the collar trim's lower edge, and never above y 505.
  So the clavicles, the notch and the tan neck V stay out.
- Bottom: y 676 (the cast shadow under the new fold plus a margin).
- Sides: 2 px inside the torso contour ink. Above y 552 (no contour yet) it starts at x 641.
- The sleeve band is cut out (no sleeve pixel was inside).
- Mirror-symmetric about x = 800.
- Never the head, neck or hair.
- Overlays: `measure/allowed_mask_overlay_bare.png` and `_clothed.png`.
- The same mask serves both the clothed and the bare front.

## 5. Quality gate (tools/qgate_chest.py)

Usage:

    python qgate_chest.py <candidate.png> --ref <v14 same type> [--mask allowed_mask.png] [--json out.json]

`--ref` defaults by file name ("bare" in the name picks bare_v14). Exit 0 = PASS, 1 = FAIL.
Measured region = the mask dilated 3 px.

| check | rule |
|---|---|
| a1 ink edge width, median 10-90 % rise | <= v14 + 0.15 px |
| a2 ink edge width, 75th percentile | <= v14 + 0.15 px |
| a3 ink blackness, dark-end luma | <= v14 + 8 |
| b1 Laplacian variance, unchanged-style tiles | >= 95 % of v14, over >= 20 matched tiles |
| c skin saturation at matched luma | within 3 % |
| d pixels changed outside the mask | 0, boxes listed |
| e seams along the mask edge | longest run < 6 px, no flagged 15 px window |

How b1 picks "unchanged-style areas":
- 12 x 12 tiles inside the region.
- A tile counts if its mean colour moved 6 or less per channel and its dark-pixel count is within x0.5-1.6 of v14.
  A blur keeps tile means. A moved or new line does not.
- Flat skin tiles are skipped (v14 Laplacian variance < 20).
- Fewer than 20 matched tiles fails b1. That means too much was replaced to vouch for it. It needs a human look.

Why not a whole-region Laplacian ratio:
- It falls when ink/skin contrast falls (a new shadow) and when the line mix changes.
- A clean redraw with the target's 2.5-3.5 px lines read 8-10 % low on it.
- It is still printed as INFO, with the ink-band ratios, plain saturation and grain.

v14 reference values: bare a1 1.516, a2 1.601, a3 12.9. Clothed a1 1.395, a2 1.580, a3 16.9.

Validation (`tools/validate_qgate_chest.py`, images in `measure/validate/`):

| case | expected | got | a1 | a2 | b1 (tiles) | c | d | e run/win |
|---|---|---|---|---|---|---|---|---|
| v14 clothed vs itself | PASS | PASS | 1.395 | 1.580 | 1.000 (164) | 0.00 | 0 | 0/0 |
| v14 bare vs itself | PASS | PASS | 1.516 | 1.601 | 1.000 (94) | 0.00 | 0 | 0/0 |
| clothed, 1 px blur in mask | FAIL | FAIL a,b,e | 2.394 | 2.519 | 0.086 | -0.37 | 0 | 12/0 |
| bare, 1 px blur in mask | FAIL | FAIL a,b,e | 2.357 | 2.452 | 0.114 | -0.12 | 0 | 28/0 |
| bare, 0.6 px blur in mask | FAIL | FAIL a,b,e | 1.795 | 1.939 | 0.319 | -0.02 | 0 | 8/0 |
| bare, 48 px changed at the neck | FAIL d | FAIL d | 1.516 | 1.601 | 1.000 | 0.00 | 48 | 0/0 |
| bare, +12 lift in mask | FAIL e | FAIL a3,b,c,e | 1.536 | 1.646 | 0 (0) | +6.23 | 0 | 431/73 |
| bare + crisp target stroke | PASS | PASS | 1.463 | 1.583 | 1.101 (61) | -0.02 | 0 | 0/0 |
| bare, old line removed + crisp stroke | PASS | PASS | 1.478 | 1.600 | 1.113 (44) | +0.01 | 0 | 0/0 |
| bare, old line removed + 1 px soft stroke | FAIL | FAIL a,b | 2.251 | 2.484 | 0.603 (43) | -0.11 | 0 | 0/0 |
| clothed + crisp stroke, old line kept | info | PASS | 1.397 | 1.576 | 1.005 (146) | -0.01 | 0 | 0/0 |
| clothed, old line removed + crisp stroke | PASS | PASS | 1.417 | 1.578 | 0.995 (126) | -0.04 | 0 | 0/0 |
| bare, feathered lower-pole shadow x0.84 | PASS | PASS | 1.536 | 1.631 | 0.986 (51) | -0.49 | 0 | 0/0 |

v14 passes against itself. A 1 px blur fails. So does a 0.6 px blur.
The outside-mask case lists the box (793,463)-(806,474).
The gate cannot see style or anatomy. A doubled line passes it. Look at the result too.

## 6. Open items

- Front torso compression (G1-C): notch to navel 362 vs 405 px. Not fixed here.
- Front head and neck sit 13-18 px high vs the notch. fix16/front owns the head.
- The logo sits next to her left nipple. v15 G7 moves it up.
- v15 later tapers the pale strip to 4 px between x 770 and 830. The target keeps 9 rows.
- The OG hem sits higher on the bust than the side's. Reported only.
- The b1 tile rule fails a full repaint of the chest on purpose. Such a candidate needs a human review.

## 7. Files

- `tools/common.py`: paths, landmarks, fit helper.
- `tools/measure_chest.py`: writes `measure/align.json` and `measure/measurements.json`.
- `tools/make_target.py`: writes `measure/target.json`, the overlays and the guide sheet.
- `tools/make_mask.py`: writes `measure/allowed_mask.png`, `.json` and the overlays.
- `tools/qgate_chest.py`: the gate.
- `tools/validate_qgate_chest.py`: builds the test images and writes `measure/validate/summary.json`.
