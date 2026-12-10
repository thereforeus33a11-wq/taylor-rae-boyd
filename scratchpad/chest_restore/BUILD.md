# His breasts back, clothed (DECISIONS GB, DA, DB): build notes, 10 Dec

Target (GB): the breasts from the owner's own image of this body, `new_body/user_front_clothed_51489.png`. They are
large, full, round and high-set, set wide apart, and they keep the same size, shape, height and spacing relative to his
torso. He wears his plain black short-sleeve crop tee over them. The tee stretches over the bust and hangs from it.
No nipple point and no barbell ridge shows through it (AS/CQ). The rose tattoo stays hidden.
Base: `new_body/detail/mouth/final_E2_MB.png` (1936x2903). Only the tee/chest region changes.

## Result
- **Pick: H1 (the Venice edit's breasts, scaled with route W's measured local scale to 51489's width).**
  - `now_B.png`: full 1936x2903.
  - `patch_B.png`: RGBA in final_E2_MB coordinates. RGB is the chest layer and alpha is the changed region with its soft edge.
  - `now_B.png` is built by applying `patch_B.png` to final_E2_MB, so the patch reproduces it exactly.
- **Changed region (now_B vs final_E2_MB):** 145,457 px. The bbox is x 691-1205, y 636-978 (inclusive, xyxy).
  - Patch alpha > 0 covers 153,141 px (117,547 of them at 255). Its bbox is 688-1209 x 633-980.
  - Every changed pixel is inside the tee fabric mask (`work/tee_mask.npy`). 0 px changed outside it.
- `assemble_h32B.py` applies the patch to `new_body/head_sweep/h32.png` at a +208 px offset and writes `h32_B.png` (1936x3111).
  - It changes 145,457 px, bbox 691-1205 x 844-1186.
  - It refuses to write unless the h32 pixels under the patch and a 12 px ring around it equal final_E2_MB.
  - It refuses to write unless every pixel outside the patch is unchanged.
  - The same patch fits any head-sweep canvas. For example: `python3 assemble_h32B.py --src .../head_sweep/h21.png --out .../chest_restore/h21_B.png`.
    The body below source row 544 is identical in all of them (head_sweep/NOTES.md). I did not run it for h21: the task named h32.
- **Checks by code** (`code/verify.py` re-reads every file; results in `work/verify.json`):
  - now_B == final_E2_MB outside the patch: true. Rows above y 633 and below y 980 are identical.
  - h32_B == h32.png outside the patch: true.
  - h32_B's chest == now_B's chest: true.
  - h32's base under the patch == final_E2_MB: true.
- **Side outline:** the tee's side silhouette and the arm-to-torso gaps are unchanged in every candidate.
  - Per-row torso widths from the armpits (y 887/893) to the hem are identical to final_E2_MB (`tee_side_silhouette_same_as_E2MB` = true).
  - The bust's lower outer curve meets each armpit at the apex of the existing gap, as it does in 51489.
  - So no sticker outline was redrawn: every outline pixel is the original.

## Frames
- **S frame:** 51489 and T0, 1664x2496. T0 was built in this frame: align.py ECC on the head, then fit_body.py's per-row width fit to 51489.
- **T frame:** T5 and final_E2_MB, 1936x2903. Below the neck base, T = S scaled by k = 1.21489 about (830.5, 536), plus 120 px in x (`tall5/work/build_params.json`).
  `code/common.py` `s2t`/`t2s`/`to_T` implement exactly that map. As a check, T0 mapped by `to_T` differs from T5 inside the tee by a mean abs of 1.04 (bicubic only).
- Inside the tee, final_E2_MB equals T5 (the detail passes touched skin only), so the T5 transform carries straight onto final_E2_MB.

## 51489 reference (measured, never edited)
- I measured its outer bust contour as the darkest line per row (σ 1.5), checked on 2.5x zooms (`work/z_51489_L.png`, `z_51489_R.png`, `z_51489_C.png`, `z_51489_pitL/R.png`):
  - widest at S rows 756-764: outer edges x 619 / 1032, so the width is 413 S px = **501.7 T px**;
  - the bulge starts at about S 692;
  - the outer-lower contour meets the armpit gaps at S (640, 825) / (1012, 823);
  - the cleavage bottom (the true underbust, at the blouse knot) is S 815;
  - the gap apexes are at S (642, 840) / (1009, 834);
  - the navel bead is at S (826, 997);
  - the right shoulder top (x = centre + 180) is at S 543.
- Mapped to T:
  - outer edges 693.6 / 1195.3;
  - fullest row 808.1;
  - underbust 875.0;
  - each outer edge sits 27.9 px outside its armpit line;
  - width / armpit span = 1.125.

## Route W (warp, $0): the T0 first-pass edits
1. I ran `new_body/work/tools/fit_body.py` (unchanged; it runs align.py's ECC head alignment itself) on `work/e_qwen.png` and `work/e_grok.png`.
   This gave `work/fit_qwen.png` and `fit_grok.png` in the S frame. ECC on the head: qwen 0.99905, with its ~1.2% horizontal stretch removed (a = 1.0126); grok 0.99797.
2. `common.to_T` gave `work/T_fit_*.png`. Outside the old flat-chest polygon, qwen in T matches final_E2_MB to a mean abs of 0.61 inside the tee.
   That is expected: T0's tee, sleeves and hem are qwen's own, so qwen lines up with his current tee almost exactly.
3. **Did the edit models shrink them?** Yes.
   - qwen came out at **0.941** of 51489's width (472 vs 501.7 T px), and its outer contour ran 8-20 px inside 51489's.
   - grok came out at **0.983** (493 px), about 6 px high.
4. `code/build_W.py` traces each source's own outer bust contour (S frame tables in the script, checked on `work/contour_qwen.png` / `contour_grok.png`).
   It applies a **controlled local scale about the bust centre**, then layers the result over final_E2_MB:
   - **Mask:** the traced polygon plus a 3 px pad, so the dark contour line comes along. It also runs down the drape to above the hem.
   - **Edges:** sharp (σ 2) at the outer contour, where the bust overlaps the inner sleeve as an occlusion edge, as in 51489.
   - **Fades:** 45 px vertical fades below the neckline and above the hem.
   - **Limits:** clipped to the tee interior eroded 3 px. Any skin, outline or background in the source layer is excluded.
   - **W_qwen:** scale **1.0727** (= 413/385, the source edges at S 635/1020) about (827.5, 762), with dy -2 S px.
   - **W_grok:** scale **1.018** about (828.5, 755), with dy +5. Grok's fabric is matched in mean and contrast to the tee: it is glossier and stripier than his tee.

## Route V (Venice edit, clothed only)
- **Input:** a crop of final_E2_MB, x 430-1470, y 470-1250 (`venice/in_torso.png`). It runs from just above the choker down to the belt; of the head it holds only the chin's lower edge and a few hair tips.
  Nothing outside the chest region of the result is used.
- **Prompt** (`venice/prompt_v1.txt`, no age number):
  > Edit only the chest of this adult man. He is a femboy with large, full, round, high-set breasts, set wide apart. Give him those breasts under his same plain black short-sleeve crop t-shirt: the t-shirt stretches over the bust and hangs from it, with soft tension folds, drawn in the same soft anime illustration style and shading. The fabric over the bust is smooth and plain. Keep everything else exactly the same: the neckline, the spiked choker, the shoulders, the sleeves, the arms, the skin and freckles, the length of the crop hem, the navel ring, the belt, the jeans, the black background and the light grey sticker outline.
- **Calls** (tool: this job's copy of the turnaround `vimg.py` in `code/`, cap $4, floor $25; ledger `chest_restore/spend.jsonl`, each row mirrored to `new_body/spend.jsonl` with `"job": "chest_restore"`):

  | # | model | request | result |
  |---|---|---|---|
  | 1 | seedream-v5-5-edit 2K | prompt_v1, torso crop | 422 content policy, no charge |
  | 2 | qwen-image-3-pro-edit 2K | prompt_v1, torso crop | 422 content policy, no charge |
  | 3 | grok-imagine-image-2-0-edit 2K | prompt_v1, torso crop | **ok**, 2368x1776, not blurred, $0.10, balance 125.55 |
  | 4 | grok-imagine-image-2-0-edit 2K multi-edit | `prompt_v2_multi.txt` + a clothed chest crop of 51489 (`venice/ref_51489_chest.png`: blouse and bandeau, collar to above the navel; nothing below) | 422, no charge |
  | 5 | grok-imagine-image-2-0-edit 2K | prompt_v1 re-roll | 422, no charge |

  - No prompt was reworded to get past a refusal, as in T0's build. After call 5 I stopped calling.
  - I did not try the uncensored model.
- **Alignment back:** `code/align_V.py` fits an ECC affine only on what must not change (arms, cuffs, choker, belly, belt; the tee is dilated 30 px and excluded).
  ECC = 0.99874, with scale 1.0048 / 1.0012 and a shift of -2.7 / +0.5 px. The mean abs residual on the fit region is 6.4: the model re-rendered the arms slightly. Only the chest is taken.
- **V_venice:** the result layered at native size, with its contour traced into build_W.py's table. It is **1.050** of 51489's width: too big by 5%.
- **H1_venice_scaled** (hybrid, the pick): the same layer with route W's controlled local scale, **0.952** about (829, 761.5) in S, which gives 51489's width.

## Measurements (T px; all in `cand/measure.json`; overlays in `cand/overlays/`)
51489 mapped: width 501.7, fullest row 808.1, each outer edge 27.9 outside its armpit line, width / armpit span 1.125.

| candidate | width (x 51489) | fullest row | outer L / R | outside armpit L / R | width / armpit span | outer contour vs 51489, S rows 700-796 (mean dL / dR) | tee shadow line L / C / R |
|---|---|---|---|---|---|---|---|
| W_qwen unscaled | 472 (0.941) | 791 | 714.5 / 1186.5 | 14.5 / 10.5 | 1.056 | +20.1 / -8.2 | 913 / 895 / 912 |
| W_grok unscaled | 493 (0.983) | 802 | 702 / 1195 | 27 / 19 | 1.103 | +11.9 / +0.4 | 892 / 869 / 897 |
| **W_qwen** (x1.0727) | 501.5 (1.000) | 809 | 696 / 1197.5 | 33 / 21.5 | 1.122 | +2.7 / +4.1 | 919 / 899 / 916 |
| **W_grok** (x1.018) | 489 (0.975)* | 788* | 708 / 1197 | 21 / 21 | 1.094 | +12.7 / -1.0 | 898 / 877 / 904 |
| **V_venice** (native) | 527 (1.050) | 809 | 685 / 1212 | 44 / 36 | 1.179 | -8.0 / +17.2 | 924 / 908 / 927 |
| **H1 = now_B** (x0.952) | 501 (0.999) | 810 | 698 / 1199 | 31 / 23 | 1.121 | +4.6 / +4.8 | 919 / 903 / 921 |

\* Grok's rim light confuses the darkest-line detector, so its row reads are the least reliable.

- **Shared yardsticks** (unchanged by every candidate):
  - his armpit gap apexes are at (729, 887) / (1176, 893);
  - the navel bead is at (945, 1099);
  - the right shoulder top is at y 557;
  - the body centre line is x 950.5.
- **Height of the fullest row.** The yardsticks disagree by a few px, and H1's row (810) sits between them:
  - mapped with T5's own transform, 51489's fullest row is 808.1, and H1 is at 810 (+1.9);
  - on his own shoulder→navel span, 51489's ratio (0.478) would put it at 816; H1 is at 0.467;
  - on his armpits, 51489's 93.5 px above the armpits would put it at 797; H1 is 80 above.
  - The disagreement comes from the body, not the bust: his tee shoulders sit 12 px lower than 51489's blouse collar, and his armpits 13 px higher than 51489's blouse armpits.
- **Centre:** the bust centre is 2 px left of the body centre line (x 948.5).
  - That is 4 px right of 51489 mapped (944.4).
  - It is 4 px left of the middle of his armpits (952.5). 51489's bust centre sits exactly on its own armpit middle.
- **Centre gap:** under a crew-neck tee there is no visible cleavage. The fabric bridges the breasts, with horizontal tension folds between them.
  - The separation shows as a dip in the tee's shadow line at the centre: it sits 17 px higher at the centre (903) than under each breast (919 / 921).
  - 51489 shows cleavage only because its blouse is open.
- **Tee shadow line vs underbust:** under the tee the visible lower contour is the tee's shadow line, where it leaves the bust, at about 919.
  - That is below 51489's true underbust (875 mapped, the cleavage bottom at the knot).
  - The bust's outer-lower contour itself meets the armpit apex, as in 51489.
- **Tee side silhouette:** identical to final_E2_MB on every row, y 880-1060, in all candidates. The table is in measure.json.

## The pick and why
- **H1 (now_B) and W_qwen tie on the numbers.** Both are at 0.999-1.000 of 51489's width, their fullest row is within 2 px of it, and their outer contours are within about 5 px of 51489's on every row from S 700 to 796.
  W_qwen is about 1.5 px closer on the contour. That is below what the detector can resolve.
- **By eye, H1 is clearly closer to the owner's breasts.**
  - They are full, round and high-set, with the tee stretched over two distinct rounded forms. They have soft form shading, a clean contour where each breast overlaps the inner sleeve, and the tee hanging from the bust.
  - W_qwen reads as one broad, flatter shelf, with less projection.
  - W_grok is round, but its fabric has stripy dark fold bands that are not his tee's style, and it sits about 4% small.
  - V_venice is 5% wider than 51489.
- I looked at every candidate at 1x, 2x, and brightened 3-5x (`work/vd_*.png`, `apex_V095.png`, `z2_*_pits.png`, `seam_check.png`).
  - Even brightened 5x, H1 shows **no nipple point and no barbell ridge**: only smooth fabric and horizontal tension folds.
  - Its fabric grain (high-pass std) is 1.23, against 1.32 on the rest of his tee.

## Rose tattoo
- Hidden. In 51489's geometry, the visible rose sits at S x 875-950, y 585-670, which maps to T x 1005-1096, y 595-699.
- Over those columns, his tee fabric starts at T y 556-580. The neckline is therefore 15-40 px above the top of the rose, and the whole rose is under the tee.
- The vine runs up and outward over the shoulder, which is under the tee's shoulder. No part of it falls on the neck skin the crew neck leaves bare.
- No tattoo was drawn.

## Known imperfections
- The Venice fabric over the bust is a little darker on average than the rest of the tee (mean luminance 30.9 vs 34.6).
  It reads as form shadow at 1x. The grain matches.
- The upper chest fades from the base tee into the layer over about 45 px, at T y 629-674, on plain fabric. Brightened 4x it is visible as a smoothness change. At 1x it is not.
- At each armpit the layer mask has small notches. They are where the source's own skin pixels were excluded, and the base tee, armpit and arm show through.
  No seam is visible at 2x (`work/z2_V095_pits.png`).
- The bust centre is 2 px left of the body centre line; see the yardstick spread above.
- With 8-bit alpha, now_B differs from the float composite by at most 1 level on 4,791 px.
- **Measurement caveats:**
  - The detector jumps where the contour enters the armpit fold, so those rows (S 804-828) are listed in measure.json but not averaged.
  - Grok's reads are the least reliable.
  - 51489's own landmarks were read through a loose blouse.

## Files
- **Deliverables:**
  - `now_B.png`, `patch_B.png`, `assemble_h32B.py`, `h32_B.png`;
  - `cand/` candidates: W_qwen, W_grok, V_venice, H1_venice_scaled;
  - `cand/candidates.json`, `cand/measure.json`, `cand/compare_sheet.png` (51489 mapped, final_E2_MB, all candidates);
  - `cand/crops/*_1x.png` and `*_2x.png`, and `cand/overlays/`.
- **Code** (`code/`): `common.py`, `build_W.py` (routes W, V and H layer builds), `align_V.py`, `measure.py`, `measure_contour.py`, `finalize.py`, `verify.py`, `grid.py`, and `vimg.py` / `vrun.py` (Venice calls).
- **Venice** (`venice/`): `in_torso.png`, `ref_51489_chest.png` (the clothed chest crop, sent in the one refused multi-edit call), `prompt_v1.txt`, `prompt_v2_multi.txt`, `v1_grok.png`.
- **Working files** (`work/`): fits, masks, layers, zooms and checks.
- `h21_t9_wf.js` in this folder was not written by this job.

## Spend
- **Venice:** 5 calls, 1 billed: **$0.10**. 4 were refused at no charge.
- **Balance:** 125.55 after the billed call, against a floor of 25 and a job cap of 4.00.
- Everything else is code: numpy, OpenCV, SciPy and PIL, at $0.
