# Bulge match and right-arm match: result (9 Dec)

Set: `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/bulge_match/final/` (MANIFEST.json). Proof: `bulge_match/check/PROOF.json`.

## What changed

| view | md5 before | md5 after | changed px | box (x0, y0, x1, y1) | outside mask |
|---|---|---|---|---|---|
| his left (Fix A, bulge) | 1cf8ff49... | c6316057... | 3,364 | 664, 1182, 708, 1300 | 0 |
| his right (Fix B, arm v2) | a7de8129... | 6592ea7d... | 72,438 | 698, 824, 872, 1479 | 0 |
| front | f1824978... | same bytes | 0 | | |
| back | 98c11659... | same bytes | 0 | | |

- **Fix A.** His-left's jeans front at the crotch is his-right's, mirrored, at dx -5, dy 0, over rows 1180-1292. His-left keeps its own thigh line from row 1293.
- **Fix B (v2).** His-right's forearm, knit glove and hand come from his-left, mirrored, at dx +3, dy 0, below a minimum-difference seam on rows 825-835.
  - His-right keeps its shoulder, tee sleeve, upper arm, freckles above the seam, waistband, back tab, back pocket welt and rips.
  - The waist, band, hip denim and the old hand's cast-shadow band are rebuilt from his-right's own pixels.
  - A contact shadow under the new hand is fitted on his-left: Gauss sigma 4, offset 6 px down and 6 px forward, strength 0.555.
- **v1 arm** (`bulge_match/final_arm/clothed_hisright.png`, c1fdcadd...) is kept for reference and is no longer in the set.

## Review items

| item | result |
|---|---|
| Z4 dark line, rows 1319-1326 | gone. Row means 48.0 / 50.5 / 49.2 for rows 1310-1318 / 1319-1326 / 1328-1334. Largest row-to-row step 2.6 (untouched rows below: 1.1). |
| B9.5 zone stats | restated with one method (proof section 5b). Grain and Sobel pass except Z1 Sobel 1.44. The p95 mean bar fails in all four zones. Both are recorded as exceptions. |
| B9.2 thumb tip | dx +3. On hand pixels only, delta 3.6 px (pass). The original nail rule reads 11.3 because it takes in his-left's pink denim under the nail. |
| Bulge A7.4 outline | restated: equal to his-right mirrored ±1 on rows 1180-1292 (max 0.9), and his-left's own line ≤ 14 on rows 1293-1302 (max 10.6). Pass. |
| Contact shadow | added. Front of fingers -13.5 (his-left -16.0, his-right before +2.7). Under thumb -13.0 (his-left +1.4: his-left has lit denim right under the nail). |
| Band next to the back tab, x_m 837-845, rows 1092-1101 | was flat 29-30. Now 23-52, mean 33.6 (input 33.4). Band gradient: rows 1086-1095 minus rows 1060-1080 is 5.7 (input 5.8). The lower band seam runs through on the visible seam's line (max deviation 0.2 px). |
| Check images | `check/mask_arm_hisright.png`, `check/diff_hisright.png`, `check/mask_bulge_hisleft.png`, `check/diff_hisleft.png`, all in original orientation. |
| Sheet | `sheet/SHEET_clothed.png` |

## Pass bars

**Fix A** (bulge_PROOF via PROOF.json):

| bar | value | his-right mirrored | pass |
|---|---|---|---|
| profile vs target, rows 1193-1290 | max 0.05 px | | yes |
| protrusion over fly line | 11.3 px | 11.6 | yes |
| peak row | 1248 | 1248 | yes |
| rows ahead of fly line | 75 | 77 | yes |
| circle-fit radius | 45.4 | 45.5 | yes |
| shading depth 2-8, upper / lower | 30.0 / 16.3 | 30.0 / 15.6 | yes |
| outline (restated) | max diff 0.9 | | yes |
| ring in front, feather, stitches, front view rows | | | yes |

**Fix B** (proof_arm_v2):

| bar | value | pass |
|---|---|---|
| landmarks vs dx +3 targets | elbow row 0, elbow back 4.0, cuff 0, knuckle 0, fingertips 0, forearm angle / length / hand length 0 | yes |
| thumb tip (hand px only) | 3.6 px | yes |
| hip line (back edge) | cuff -3.8, thumb -2.6 (hand px only 1.1), lowest tip 3.9, elbow 5.3 | yes |
| skin colour / blush / peak redness | max channel diff 2; redness 44 vs 42; p99 92 vs 94 | yes |
| glove / nail px vs his-left (hand px only) | -0.3% / -1.8% | yes |
| freckles on forearm | 25 (his-left 25) | yes |
| halo ring | mean 0.2, max lighter 5.6, 0 px over 10 | yes |
| junction front step | 1 | yes |
| junction back step | 6 (input: same rows 817-818, 833-836) | exception |
| seam step per column / 5-col mean | 5.1 / 3.7 | exception / yes |
| zones (5b) grain Z1-Z4 | 0.93 / 0.76 / 0.97 / 1.01 | yes |
| zones (5b) Sobel Z1-Z4 | 1.44 / 0.72 / 1.17 / 1.14 | Z1 exception |
| zones (5b) mean median / p95 | Z1 1.0 / 15.4, Z2 2.3 / 19.4, Z3 4.8 / 23.8, Z4 5.2 / 14.7 | p95 exception |
| band lower seam, pocket line | 0.2 px, gap 0 | yes |
| diff only inside mask | 0 outside | yes |
| front and back | unchanged | yes |

## Hands in the four views (rows)

| view | elbow (blush) | wrist (cuff top) | lowest fingertip |
|---|---|---|---|
| front, his right / his left | 903 / 906 | 1106 / 1105 | 1291 / 1289 |
| back, his left / his right | 909 / 912 | 1116 / 1115 | 1300 / 1304 |
| his-left side | 956 | 1226 | 1465 |
| his-right side, before | 896 | 1103 | 1298 |
| his-right side, after | 956 | 1226 | 1465 |

- Both side views now sit below the front and back: the elbow by 44-53 rows, the wrist by 110-121 and the fingertips by 161-176.
- Relative to the butt, his-right's hand sits about 26 rows (24-28) lower than his-left's, because his-right's butt is drawn 26-32 rows higher.
- **Reverse direction.** Moving his-left's arm up to his-right's old rows would make all four views agree with each other and with canon (wrists at the waistband, fingertips at the crotch line).

## Images read and viewed

- **Viewed:**
  - the display set `fly_closed/final/` (crops of the side views);
  - the outputs and work versions (crops and pairs);
  - the new sheet at 1600 px;
  - the Drive JPEGs.
- **OG set** (`venice_help/turnaround/final/` side views): pixels read by code only for the crotch profile. Never viewed, cropped, saved or printed.

## Venice

Not used. Spend $0.

## Drive

The display set is in 08 Turnaround - him (clothed) > "Display set - bulge and arm matched (9 Dec)": https://drive.google.com/drive/folders/1pnFaP9Ut3j5cCpE4lniwEJ4544f9srXb

| file | link |
|---|---|
| SHEET_clothed.jpg | https://drive.google.com/file/d/1Kfvtqdxg2Q56fvSfItgrM0_tPG0l4S8g/view |
| clothed_hisleft.jpg | https://drive.google.com/file/d/1wH3JoBnj8JWlXJvwkpHyTgJPL6isGBdn/view |
| clothed_hisright.jpg | https://drive.google.com/file/d/1kRnexrwqb7XTuiuPeOhMaJaioDKC9e9H/view |
| bulge_before_after.jpg | https://drive.google.com/file/d/13awcptVJPBoLtVedmnrrnH32MoTCv-MY/view |
| arm_before_after.jpg | https://drive.google.com/file/d/1fLcXWw57s8guOSlMyBd8WPAbx-2JUHcx/view |
| clothed_hisleft.png (1.2 MB) | https://drive.google.com/file/d/1kHd6tGSRtg1c0sOCIUT9ZBCT4eEMAlwv/view |
| clothed_hisright.png (1.2 MB) | https://drive.google.com/file/d/1F7BNdt20KijUENcKonHihBvl2F37BPzp/view |
| NOTES - bulge and arm matched (9 Dec) (Doc) | https://docs.google.com/document/d/1jyemzxjEchwVEJTTNTqEmeaXR1cWbi35rnJyhMm_044/edit |

The HIM_DETAILS section is in 06 > notes as "HIM_DETAILS - side views matched (9 Dec)" (Doc): https://docs.google.com/document/d/1px6vtVcoV3SbEcv1UC_pq4-qAZuVAKfD2pTCG-pbnSQ/edit
