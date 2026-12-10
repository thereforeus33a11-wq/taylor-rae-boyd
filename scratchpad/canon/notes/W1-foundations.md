# W1 foundations: anchor table v2, tattoos, skin replays, item checker, owner drafts (10 Dec; fix round 2)

All of this is code only: numpy, OpenCV and PIL. No image-model call was made, no pod was used, and no Venice call was made. Spend is $0 (round 0, fix round 1 and fix round 2).

## Fix round 2 (verify round 2 failed: 2 must-fix, 9 should-fix)

Every script was re-run after the fixes, in order: A2, then A1, then the registry, then O1, plus A4, the A6 spec suite and A6 main. Scratch went to `/dev/shm/w1f2`, under 1 MB, and was removed at the end. Copies of this round's starting files were kept there until the end. Nothing was written outside `canon/`. This is still code only. No pod was used, no image-model call was made and nothing went to Venice, so spend is $0.

**Disk: below the stop line. `checks/a6_checks.json` is stale.** Free space on `/` is 1.15 GB (1,149,648,896 bytes). Other jobs drove that; this round's writes are KB-sized. The A6 main run finished every test, but its final JSON write was refused by the disk guard in `common.out_path`. So `checks/a6_checks.json` on disk is still the fix round 1 file: it has no edge gates and no soft cases. The results below come from the run's log. Once the disk is back above 1.2 GB, re-run it from `found/code` with `nice -n 19 python3 -B a6_checker.py`. Only this notes section (a few KB) was written after the stop line was hit.

### Must-fix 1: A6 missed softened metal (fixed)
- **New gate.** `a6_checker.item_check` now gives each item an edge-energy ratio: the sum of |Laplacian(L*)| over the item mask grown 2 px, candidate over reference, at the matched shift. It fails as `softened` below 0.85 and as `sharpened` above 1.60. Both gates only run when the item's NCC is at least 0.68, so a missing item reads as missing and not as soft.
- **Tuning on the art's 22 metal items:**

  | Case | Ratio |
  |---|---|
  | Benign probes | 0.880–1.385 |
  | Blur sigma 0.6 | 0.823 or less |
  | Blur sigma 0.8 | 0.724 or less |
  | Blur sigma 1.0 | 0.640 or less |

  The low benign end is the Lanczos round trip on choker_spike_out_R. The high end is the unsharp probe on ear_hoop_R. Gradient ratio and p95 ΔE did not separate benign from blurred, so they are output as info only.
- **Known-bad suite.** It now covers blur sigma 0.8 and 1.0 in place on each of the 22 metal items, with the blur inside the item mask grown 2 px. It also has an unsharp 2.0 on the nose hoop, which must read `sharpened`. Each case must be caught by the item's own gate, not by some other item.
- **Results (A6 main run, 13 min):**
  - false alarms: 0, across the 4 other looks, 3 face-crop restores, 9 whole-frame probes, 6 restore-mode probes and the self-check;
  - known-bad caught: 76 of 76;
  - soft metal cases: 45 of 45 caught by the item's own gate (44 blurs plus the unsharp case);
  - drawn extra items: 14 of 14 caught at their place;
  - the worst blur case reads 0.724, against the 0.85 gate.
  The new `softened` and `sharpened` gates also fire on the 4x upscalers and on the old Venice crops; those were already failing before this round.

### Must-fix 2: swoosh lower ends and the left fit A (fixed)
- **Gate.** For every fit and both sides, every lower end must sit at y 1186 or less, so it stays above the waistband. The bottom row of the rendered sprite must be 1187 or less (waistband at 1190, ends kept in 1176–1186). The fit penalises every end, not only `p[5]`, and also penalises the outline's lowest point.
- **Refit of the left A.** It is now a true arch. Both prongs end on the hip: 1181.4 and 1185.2. The sprite's bottom row is 1186, which leaves 3 skin rows above the waistband. Its IoU against the whole visible tattoo is 0.839. Fit B stays the default on the right.
- **Visible mask fix.** The belt's anti-aliased top line, up to 2 rows above the belt, had been counted as swoosh ink. It is now dropped when a row is more than 4 L* darker than the row above it.
- **Self-crossings.** The outline is now a swept stroke: the union of each segment's hull plus discs, traced back to one contour (`vec.sweep_outline`). Every fit has 0 self-crossings, and this is now gated.
- A1, the registry and O1 were re-run.

| Side | Fit | IoU | Lower ends | Sprite bottom | Seam tone ΔE mean / p90 | Blend step ΔE p90 |
|---|---|---|---|---|---|---|
| R | A | 0.553 | 1184.7 | 1185 | 1.31 / 2.63 | 1.21 |
| R | B (default) | 0.95 | 1182.1 | 1183 | 1.31 / 2.63 | 1.70 |
| L | A (default, arch) | 0.839 | 1181.4, 1185.2 | 1186 | 1.10 / 1.76 | 1.31 |
| L | B | 0.911 | 1182.9 | 1184 | 1.10 / 1.76 | 1.39 |

Rendered default sprite boxes (x0, y0, x1, y1): swoosh_R [762, 1139, 791, 1183]; swoosh_L [1089, 1140, 1129, 1186]. Overlap with the art's visible swoosh is 0. Seam column mismatches are 0 (R 25/25, L 40/40).

### Should-fixes
1. **Seam tone (fixed).** The completion's colour now starts from the art's own ink at the seam. Per column, the mean of the last two visible ink rows is unstamped, using the inverse of the stamp (0.55 multiply + 0.45 normal). That colour then runs to the vector colour over 12 rows with a smoothstep. Alpha blends over 6 rows. Two new gates: seam tone mean ΔE00 ≤ 2, and blend step p90 ≤ 2. The numbers are in the table above. The max step is up to 3.6, at the vector's rim, so it is info only.
2. **Self-crossing loop (fixed).** See must-fix 2.
3. **`design_anchors.swooshes.full_rows` (fixed).** It now comes from the same function as `rows.hip_swooshes.y_full`. Both read [1139, 1186]; the right is [1139, 1183] and the left [1140, 1186].
4. **Crown row (named).** `crown_skull_top.y` stays 159.3 as the key. The table adds `y_refit` 157.74 and `known_exception: true`, with a note on why. `meta.one_px_line` lists the known exceptions: the crown (1.56), sole_R against measure.json, and the shoulder tops (info).
5. **A1 width table (added).** `anchors_v2.json` has a `widths` block. For each row it lists each run as `x0-x1k`, where the edge kind k is b (background), c (cloth/other) or m (skin meeting skin), plus every-10-row summaries. Checks:
   - the outer silhouette, final vs T5, differs by 0 px (gated ≤ 1);
   - interior widths differ by up to 2 px on 86 rows, where the T8 skin paint reached the outline's anti-aliasing (info);
   - edge kind counts are b 506, c 4953, m 511 (info).
   The table is now 180 KB.
6. **upperArm pivots (fixed).** Both sides now use the mean arm radius (55.85) instead of each side's own radius. The pivots are R (725.47, 611.85) and L (1177.45, 621.85). Each moved about 3.7 px, and the mean is unchanged. The L−R y gap is 10. That equals the gap between the 45° shoulder tangent points (R 566, L 576; T5 the same), and a check holds it within 3. The own-side radius is kept as `radius_own_side`, with a ±12 px note.
7. **Eye line and eye centres (measured).** The catchlight is a bright blob of 3–40 px ringed by L < 40. x is the dark slit pupil column, and y is the catchlight row. Results:
   - right eye (899.05, 348.67) against spec (898.5, 348);
   - left eye (1002.0, 339.6) against spec (1002, 339);
   - final_E2_MA gives the same values;
   - the eye line is 344.13.
   They are now conf M, gated against the spec (tol 1) and against MA (tol 0.5). Head roll now uses them. Must-re-measure is down from 26 to 23. The registry has 16 key rows usable now, with eye_line added.
8. **A6 spec items (added: `code/a6_spec.py`, `checks/a6_spec_checks.json`).** It gates the rose, the heart, the tally (each stroke's presence and ink class, the next two marker places, stray marks, the inked count of 12 and the marker count) and the tongue and both nipple barbells. Each item has gates for placement (masked NCC for metal, item-signal NCC for ink), colour, fade, size, edge ratio and mirror side.
   - Fixture: each spec place is replaced by a smooth skin field, and the items are stamped in order.
   - False alarms: 0 of 6 benign.
   - Known-bad caught: 44 of 44. The cases are:
     - each item removed, moved 2 px, blurred at 0.8 and at 1.0, or scaled 0.88;
     - mirrored rose and tally;
     - heart at 1.12;
     - blue rose;
     - gold left barbell;
     - faded heart;
     - missing inked or marker strokes;
     - a 17th mark;
     - swapped stroke classes;
     - a stray dot;
     - wrong marker counts.
   - Edge ratio here: benign 0.823–1.107, blur 0.6 at most 0.684. The soft bar for code renders is 0.78.
   - **The barbells are code stand-ins until A3 lands.** The nipple bars are 14 mm long, 1.6 mm wide, with 4.5 mm balls, at 1.4481 px/mm, at the E anchors. **The tongue stand-in only tests the gate mechanics: the tongue anchor is still pending W3.**
9. **A4 flush strength (gated) and belly strength (recorded).**
   - The uncalibrated port carries 0.735 of the front's mean flush (0.834 as a mean of site ratios). The 9 sites below 0.7 are listed. This is info.
   - A per-kind gain for other views (crook 1.598, elbow 1.364, fingertip 1.117, knuckle 1.59; opacity capped at 0.6) is gated to a 0.85–1.15 ratio per kind. It passes: crook 0.976, elbow 0.99, fingertip 0.994, knuckle 0.979. The gain is fitted on the same sites, so this is a calibration, not an out-of-sample test.
   - The belly depth strength (port alone over final) is 1.031, as info.
   - Both are saved in `skin/skin_ops.json` as `flush.view_gain` and `belly.view_strength`.

### O1
- **Swoosh section re-drawn.** Left A is the two-prong arch. Every option ends above the waistband with skin below it. Right A is a thin crescent that curls back left (not the default).
- **Text.** It is now three lines and adds: "Both end a little above the waistband, with skin showing under them."
- The panels use the shared `A2.hip_bare_skin`.

### For the lead
- **Runtime anchors changed for the proxy track:**
  - upperArm pivots moved about 3.7 px each, in opposite directions, with the mean unchanged;
  - the eye centres moved 0.6 px or less;
  - `hip_swooshes` rows are now [1139, 1186].
  Re-read `anchors_v2.json`.
- **The rose's lowest leaves (ink to y 816) overlap 37 of the left nipple barbell's 144 px at the E anchor (1079.75, 812).** O1 or B1 should confirm whether the leaf runs under or beside the bar.
- The default left swoosh (A, arch) is new in this round, so the owner sees a changed option A on O1.

### Check totals now
- A1: 60 gated, 0 fail.
- A2: 35 gated, 0 fail.
- A4: 10 gated, 0 fail.
- A6 spec suite: 0 of 6 false alarms; 44 of 44 known-bad caught.
- A6 main: 0 false alarms; 76 of 76 known-bad caught; 45 of 45 soft-metal cases caught by the item's own gate; 14 of 14 drawn items caught at their place. This comes from the log; the JSON is not written, because of the disk.

---

## Fix round 1 (superseded where fix round 2 says so; verify round 1 failed: 3 must-fix, 8 should-fix)

Every script was re-run after the fixes, in order A2 → A1 → registry → O1, plus A4 and A6. Scratch went to `/dev/shm/w1fix` (under 1 MB, removed at the end). Nothing was written outside `canon/`. Free disk here ended at 2.2 GB.

### Must-fix 1: A6 missed dark items and items inside the reference's grey areas (fixed)

Cause, as the verifier found: the v1 extra-item scan only looked at neutral blobs with L* > 40, and it skipped any blob that overlapped the reference's own grey areas (nose shading, the undercut, the ears, the mouth line).

Two scans were added in `a6_checker.py`. The v1 neutral scan is kept beside them.
- **diff:** per-pixel ΔE2000 against the reference. The reference is the base when one is passed, otherwise the final; `diff_ref=` overrides it. A blob counts when:
  - its changed pixels (ΔE > 8) became neutral (C* < 18: metal, black, grey ink), or became darker by more than 12 and less coloured (ink on skin);
  - it is at least 6 px;
  - its mean ΔE is at least 14 (item-level contrast).

  Known item masks (grown 5 px) are left to the per-item gates.
- **dark:** a compact dark-neutral blob (L* < 48, C* < 18, 6–600 px) at least 60% ringed by skin, and not lying on the reference's own dark pixels. This scan also covers skin that has no reference content (`new_zone=`, for skin first shown on B1). For that skin, pass `allow=` for the nails, nipples and body hair.

Other changes:
- `look=` declares zones where a candidate is a different look by design. The diff scan skips them.
- `set_reference(path)` re-points the checker; see should-fix 7.

**Known-bad suite: 31 / 31 caught** (it was 17). The 14 drawn new items must be reported as an extra item **at the place they were drawn**; 14 / 14 are. They are drawn in code (anti-aliased, ink stamped like the tattoos):
- the verifier's 8 misses, all now caught:
  - a silver septum ring at (935,420);
  - a silver lip stud at (955,455);
  - silver helix rings on his left ear at (1062,360), (1068,350), (1070,372) and (1058,345);
  - a black lip stud;
  - a black ink star on his right forearm at (520,1080);
- two black studs under the lip (the old drift item);
- a silver stud on the nose bridge;
- a silver stud on the grey undercut;
- a grey ink dot on belly skin;
- a blue-black marker dot on his left arm;
- a small 2 px silver stud on the cheek.

One known limit is reported in `a6_checks.json` under `limits` and not counted: a near-black ring on the near-black undercut. It changes ΔE by 13 at most, which is under the blob gate, and it is close to invisible in the art.

**False alarms: 0.** The clean set is now listed honestly:
- 4 other looks (E1 / MA / T8 mouth). They share every item pixel with the reference, and the diff scan skips their own eye and mouth drawing (`look_zone`).
- 1 self-check.
- **3 real face-crop restores.**
- **9 new whole-frame benign probes** in paste mode:
  - Lanczos 2x round trip;
  - +3 and −3 levels;
  - grain σ 1.5;
  - Lanczos + grain;
  - JPEG q92;
  - belly retint +3% and belly shade −6% (feathered, outside the item masks);
  - unsharp 0.5.
- 6 of those probes also run in restore mode (grain and unsharp add texture or edges by definition, so they run in paste mode only).

**Margins:**
- diff scan: the closest benign blob is the unsharp probe at mean ΔE 10.1, against the gate of 14. Every other probe has no blob at all.
- restore: the worst benign case is 1 new edge in a tile (gate 8) and a new-edge share of 0.0 (gate 0.01).

**Restore gate changed (found while adding the probes).**
- The problem: in v1, whole-frame +3 levels put 29 "new" edges in one tile, against the limit of 24. Edges that only crossed the fixed edge-detector threshold counted as invented.
- The new rule: an edge is new only where the base had no edge within 1 px AND the base gradient there is below 0.9x the candidate's.
- With that rule every benign case scores 0–1, so the gates drop to the plan's 1% share and 8 per tile.
- Every bad case is still caught. Venice c3 now fails on many extra items, plus invented edges locally (13) and outline ΔE 4.04.
- Judge-failed methods flagged: still 2 of 4 (both CUGAN runs).

### Must-fix 2: A4 hollow checks (fixed)

Three checks are demoted to info, each with the reason in `a4_checks.json`. **A4 now has 9 real gated checks, 0 fail.**
- "T5 x ratio reproduces the final": an identity, since ratio = (F+1)/(T+1).
- "per-region ratio replay error": the same identity.
- "port + measured tone field, mean 1.20": the tone field is taken from the final itself, so this only measures blur loss.

The real belly test is the parametric port alone. It now records its gate and margin: mean ΔE **2.69** against a gate of 2.86 (0.6 x the 4.77 baseline), so the **margin is 0.18**, and p95 is 5.79. That margin is thin.

`skin_ops.json` now states that the ratio map covers only skin visible in the final. Skin first shown on B1 takes the parametric ops (belly port, flush, freckle rules) and its own checks there.

### Must-fix 3: the hip swooshes are on O1 (fixed)

`owner/O1_drafts.png` is now 2400x3120. It has a new bottom section that shows:
- his whole picture with both hips boxed;
- for each hip, at 3.4x with a centimetre bar:
  - the art as drawn;
  - completion **A**;
  - completion **B**.

In A and B, everything above the blue dashes is his picture, kept as is. Below the dashes is my completion, laid on bare skin continued from the art's own skin shading. The words say plainly that the lower part is new and ask the owner to pick A or B for each hip, or to describe the shape. My pick is stated: **his right hip B, his left hip A.**
- A is the round-0 fit to the dark rim ink. On the right hip it is a thin crescent; on the left hip it is the two-prong arch.
- B is a new fit to the whole visible tattoo (rim + the lighter grey wash), with both ends kept above the canon waistband (y 1190).

**Stamping is held until O1.**

### Should-fixes

1. **Rose caption:** it now reads "five small thorns and seven leaves (three at the bloom, four on the vine)". That matches the drawing (and `O1_drafts.json` `rose_parts`).
2. **Tally slit:** the check now counts every stroke (both inks, all characters).
   - The spec rows y 1480–1560 show the second 正's top stroke in full and 27% of its vertical. That is recorded as info.
   - A fitted almond replaces them for E3: centre (1205, 1506), 150 x 48, tilted 8° up toward the outside, **rows 1480–1532**. It shows strokes 5 (100%), 4 (43%) and the lower 34% of stroke 2 of the first 正, and no ink of any other character (share ≤ 0.005). This one is gated and passes.
   - It is in `tattoos.json` `tally_slit_fit` and in `registry/pieces.json`. OUTFIT §0 says the tattoo wins over the number.
3. **Swoosh vector vs art:**
   - The front rule is now to keep the art's own swoosh pixels and stamp only the completion, the part the belt hides in the art. The completion files are `found/tattoos/swoosh_{R,L}_completion_{A,B}_1x.png`, with origins in `tattoos.json`.
   - Just under the seam, the completion starts from the art's own run and blends into the vector over 6 rows.
   - The gates are: 0 px overlap with the art's visible swoosh place, and 0 seam columns mismatched (R 27/27, L 40/40).
   - R was also refit closer. Against the whole visible tattoo, the IoU is R **0.948** (B; A is 0.531) and L **0.839** (A; B is 0.946). The bar is 0.80. Other views take the whole vector through the projection.
4. **Anchor rows:**
   - The knee is now tagged `M-jeans` with `key_row: false`. The note says R 1991 vs L 1960 cannot key across views, so re-measure it on B1.
   - `hip_swooshes.y_full` now comes from A2's drawn extent in `tattoos.json`: **[1138, 1189]** (R 1138–1182, L 1140–1189). It replaces [1110, 1185].
5. **Must-re-measure list:** `anchors_v2.json` `meta.must_remeasure_on_B1` and **`canon/registry/pieces.json`** (`anchors.must_remeasure_on_B1`, built by `found/code/registry.py`) list **26 entries**. These are every row, pivot and design anchor tagged S, E, S/E, S-derived, E-design or M-jeans:
   - rows: eye line, armpit, pec line, the navel spec row, crotch, knee and ankle;
   - pivots: head, both eye centres, both TMJs, chest, lumbar, pelvis, both clavicles, both hips (thigh) and both feet;
   - design anchors: both nipples, rose, heart and tally.

   The registry also lists the 15 key rows usable now (M, M0, M-geom or M-code). The stated rule is that no view registers against a listed value until B1 measures it. If another track later creates `pieces.json`, `registry.py` replaces only its `anchors` block.
6. **A6 false-alarm tuning:** done in must-fix 1. The full-frame Lanczos round trip now scores 0 new edges per tile, against a gate of 8.
7. **A6 reference and views:**
   - `set_reference(path)` re-points the checker once A3 rebuilds the navel top ball (finding 1). It still points at the final today, because A3 has not landed.
   - `diff_ref=` lets a view check new items against its own registered base, which needs pixel registration.
   - Per-view item anchors are still open: they need the views.
8. **Body freckles on other views:** `skin_ops.json` `body_freckles` now holds:
   - the front stats: 37 dots, a density per 1000 skin px, and the size and depth lists;
   - a seeded generator (`body_freckle_gen` in `a4_skin.py`);
   - a view rule. Dots on skin the front shows are carried through that view's x-map with the A2 cylinder wrap. Skin the front doesn't show gets generated dots with the front stats: seed 31012 plus a fixed region index, at half density on the inner arm. His left side is never a mirror of his right.

   The generator's count check is info only, because it matches by construction.

### Check totals now
- A1: 53 gated, 0 fail. The anchors changed on purpose: the knee tag, y_full and the must-re-measure list.
- A2: 17 gated, 0 fail.
- A4: 9 gated, 0 fail.
- A6: 0 false alarms; 31 of 31 known-bad caught; 14 of 14 drawn items caught at their place.

---

## Round 0 notes (as delivered; superseded where fix round 1 says so)


- **Inputs read:** T5 (`new_body/tall5/T5.png`), `final_E2_MB.png`, the three other finals, and T8_E2 (for checker tuning only).
- **Clean-master outputs, read for the known-bad set:** `clean/work/models_t400/*` and `clean/trial_B/*_1x.png`.
- **Excluded inputs:** none was opened. A guard in `found/code/common.py` refuses any excluded path and allows only these art inputs.
- **Where things were written:** only under `canon/`. Scratch went to `/dev/shm/w1` (13 MB).
- **Size of the new files:** `found/` 2.9 MB and `owner/` 0.6 MB.
- **Disk:** free space fell from 2.7 to 1.9 GB during the run, through other jobs. This work's own outputs are about 3.5 MB.

## Files

| Path (under `canon/`) | What |
|---|---|
| `found/code/common.py` | Paths, the input guard, output guard (canon only, stops below 1.2 GB free), Lab, ΔE2000 |
| `found/code/items_def.py` | The 24 item definitions (window, seed, thresholds, side, group) plus 6 spec-only items |
| `found/code/detect.py` | Frame (figure, outline ring, inner mask, enclosed pockets), item detector, metal-blob scan, freckle detector |
| `found/code/vec.py` | Bezier curves, variable-width strokes (split at sharp corners with round joins), and anti-aliased 4x-supersampled canvas |
| `found/code/a1_anchors.py` → `found/anchors_v2.json`, `found/checks/a1_checks.json`, `found/checks/a1_overlay_half.jpg` | A1 |
| `found/code/a2_tattoos.py` → `found/tattoos/*_{1x,2x}.png`, `found/tattoos/tattoos.json`, `found/checks/a2_checks.json` | A2 |
| `found/code/a4_skin.py` → `found/skin/skin_ops.json`, `found/skin/t8_skin_ratio.npz`, `found/skin/belly_tone_front.npz`, `found/checks/a4_checks.json`, `found/checks/a4_T5_port_final_third.png` | A4 |
| `found/code/a6_checker.py` → `found/checks/a6_checks.json` | A6 (`check(cand, base, edit_mask, mode)` is the API) |
| `found/code/o1_drafts.py` → `owner/O1_drafts.png` (2400x3120 since fix round 1), `owner/O1_drafts_half.png`, `owner/O1_drafts.json` | O1 |
| `found/code/registry.py` → `registry/pieces.json` | must-re-measure list, key rows usable now, slit fit, swoosh front rule (fix round 1) |
| `found/tattoos/swoosh_{R,L}_completion_{A,B}_1x.png` | front-frame swoosh completions (only the part the belt hides in the art; fix round 1) |

## A1: anchor table v2 (measured on final_E2_MB)

**Contents.** Rows, pivots, fingers, rest angles, the 24 items, the spec items, design anchors (rose, heart, tally, nipples), per-view frames, provisional depths, face landmarks (from the spec), and OUTFIT_SPEC targets. Each value carries a confidence tag:
- M: measured;
- M-geom: geometry-derived;
- S: from the spec;
- E: estimated.

**Checks: 53 gated, 0 fail.**
- Final vs T5 are identical, within 1 px, for:
  - every row (choker edges at sub-pixel 50% crossings: 494.9 / 526.9);
  - soles (2842 / 2846);
  - elbows, knees and outline extents.
- All 24 items reproduce in T5 by template match: every shift is ≤ 0.2 px and NCC is ≥ 0.985.
- Heads = 7.997. That matches tall5 BUILD.md.
- Extents vs `build_params.json` are within 0.5 px.
- Chin is 492 (the build gives 492–493).
- The skull-top refit is 157.7, against measure.json's 159.3. It is inside the ±3 that file states.
- **Info only:**
  - Shoulder tops and the widest row differ from measure.json by 3.4–4.7 px, because tall5 redrew the outline.
  - Threshold centres of the navel and swooshes vs T5 move 1–3 px, because the T8 pass repainted the skin there. The template shift is the gate for these.

**Key pivots.**
- Upper arm: R (726.9, 608.2), L (1178.8, 625.5).
- Elbow: R (600, 939), L (1296.5, 944).
- Wrist (cuff centre): R (396.8, 1225), L (1492.8, 1228.7).
- Knee rows: R 1991, L 1960.
- Hips (817.5 / 1083.5, 1421.1). Tag E.

**Rest angles.**
- Head roll −4.97°.
- Shoulder abduction R 28.2° / L 27.5°. The spec says about 34°.
- Elbow in-plane R 11.5° / L 11.0°. The spec says about 24°.
- Thighs about ±7.3°.

## A2: tattoos as vector code

The tattoos are layers of fills and strokes in the front frame. They render at any scale and stamp onto skin as 0.55 multiply plus 0.45 normal. `tattoos.json` holds every path, so other views can re-project them. **Status: DRAFT until the owner answers O1.**

**Checks: 13 gated, 0 fail.**

| Tattoo | Result |
|---|---|
| Swooshes, fitted to the visible art ink | Round 0: IoU R 0.821, L 0.934 on the dark rim ink only. Fix round 1: against the whole visible tattoo, R 0.948 (fit B) and L 0.839 (fit A); front stamps only the hidden completion. |
| Rose | Bloom centre (1118, 750), r 44. 30% of the bloom is below the bandeau top. The vine clears the left strap line by 37.5 px. 157x225 px = **10.8 x 15.5 cm**. |
| Heart | Bottom point at 1233 (target 1230). Centred at −0.5 px. 66x59 px = **4.5 x 3.9 cm**. |
| 正 tally | 12 inked marks fill characters 1–2, plus strokes 1–2 of character 3. Two strokes of the first character fall in the almond-slit rows; §3.5 wants 2–3. Marker marks (13+) are a blue-black felt line 3.2 px wide. The inked 12 are 99x308 px. |

The visible share per view uses a provisional cylinder wrap, where + means his left side turns toward the viewer:
- rose: 1.0 at +37 and +90, 0.82 at −37, 0 at −90;
- tally: 0.78 at −37;
- heart: 0.36 at +90 and 0.64 at −90.

Fixes this round:
- the heart showed notches at its two sharp corners, so strokes are now split at sharp corners with round joins;
- the projection sign was wrong;
- the tally was moved up 20 px;
- the bloom was moved to y 750.

## A4: skin replays (T8 build ported)

**1. Exact replay on the same frame.** `t8_skin_ratio.npz` holds the final/T5 ratio over the body skin. The face zone, items, clothes and outline are left out.
- T5 x ratio gives back the final with **max error 0 levels**, and 100% of the pixels are exact.
- The T8 paint changed 187,087 pixels in that map.
- Another 3,456 changed pixels (the anti-aliased edges of metal, tattoos and lines) stay with the art.
- Per region, mean ΔE2000 T5→final: arms 2.29, hands 2.05, belly 4.77, neck 3.22. The replay error is 0 in every region.
- B1 (same frame) can take it as `(base+1)*ratio−1` inside the mask.

**2. Face freckles.** The generator is ported exactly (seed 31012, BRIDGE_KEEP), with the round-4 recolour and opacity: 80% toward terracotta, opacity 1−(1−a)^1.5, normal share 0.55.
- It yields **47 dots**, as built.
- 97.9% of them sit on a darker spot in the final. At 300 random points in the same band the rate is 29%.
- The correlation of the ported alpha with the final's darkening is 0.68 (darkening only, skin L > 60).

**3. Body freckles.** The round-3 arm generator sampled image masks of an intermediate file I may not read. So the dots are taken from the final instead: **20 on his right arm and 17 on his left** (positions, size and colour are in `skin_ops.json`).

**4. Flush.** The elbow, crook, knuckle and fingertip discs are ported: round 3 strength, then round 4 (elbows 0.17, crooks 0.10, knuckles 0.17, fingertips 0.24).
- At 100% of the 20 sites the final is redder than T5.
- The per-site a* shift of the port correlates with the final at 0.656.
- New nude sites are **proposed and not applied**: knees, chest centre, neck base and ears. They are for review on B1.

**5. Belly depth.** belly_stage is ported with the tee-hem band and belt fold as options; pass none for the nude. The round-4 flank tone is included.
- The port alone on T5 gives mean ΔE2000 **2.69** vs the final, against a 4.77 baseline (p95 5.79).
- Port plus a measured smooth tone field (`belly_tone_front.npz`, sigma 8) gives **mean 1.20, p95 2.82**.
- Nude mode changes 0 pixels outside the belly skin.

**Checks (round 0): 12 gated, 0 fail.** Fix round 1: 3 of those were hollow and are now info, so there are **9 real gated checks**.

## A6: per-item checker v2

**Gates.**
- **Per item:**
  - present: template NCC ≥ 0.93 within ±4 px;
  - centre: shift ≤ 1 px;
  - colour: on the item core, per-pixel ΔE2000 ≤ 4 and mean colour ΔE ≤ 2.5;
  - size: best template scale within ±10%;
  - side: a mirror test on the asymmetric items.
- **Extra-item scan:** new neutral blobs of at least 20 px that are not line anti-aliasing and have a highlight or rim. Fix round 1 adds the diff and dark scans.
- **Outside the edit mask:** zero changed pixels.
- **`restore` mode** (a step that claims to keep the design):
  - invented edges ≤ 6% (and ≤ 24 new edge pixels in any 16 px tile). Fix round 1: the gradient-ratio rule, then ≤ 1% and ≤ 8 per tile;
  - fewer than 3 tiles with new fine texture;
  - the sticker outline band ΔE ≤ 3;
  - no ringed freckles.

**False alarms (round 0): 0 on 8 clean cases.** Fix round 1: 5 of those 8 were trivial; the suite now adds 9 whole-frame benign probes, see above. These are the four finals, T8_E2, the two waifu2x-swin 2x restores, and a Lanczos 2x round trip.
- Worst clean values: NCC 1.0, shift 0.08 px, ΔE 0.
- The closest benign case is the Lanczos round trip, with a tile edge count of 20 against the limit of 24.

**Caught (round 0): 17 / 17 known-bad.** Fix round 1: 31 / 31, see above.
- **Real outputs:**
  - APISR and 4x-AnimeSharp on the face crop: item colour, an extra item, invented edges, outline;
  - all 5 Venice trial crops. c3 (hand and cuff) is caught only by the region gates: invented edges locally (30) and outline ΔE 4.04.
- **Synthetic breaks:**
  - nose hoop removed, cuff spike removed;
  - choker stud moved 2 px, navel bead moved 3 px, brow stud moved 1+2 px;
  - nose hoop mirrored (the side-swap test fires);
  - cuff dome recoloured gold;
  - ear ball shrunk 20%;
  - an extra stud on the belly;
  - the swooshes swapped.

**Info.** Of the 4 methods the judge failed, the checker flags 2: both CUGAN runs (ear hoop colour, outline). The other two (waifu2x-cunet and AnimeSharpV4-RCAN) pass the checker. The judge failed those on rater scores, not on numbers this checker reads.

**T5 is not a final.** It shows one real flag, below.

## O1: owner drafts (`owner/O1_drafts.png`)

The sheet has flat line art on a plain swatch of his belly skin colour (241,202,186). Each tattoo is shown at actual front-view size and enlarged, with centimetre bars, and the words are plain:
- the rose (10.8x15.5 cm);
- the heart (4.5x3.9 cm);
- the tally with 12 inked plus 4 marker marks (7.8x23.5 cm as drawn);
- the tongue barbell (1.6 mm bar, 16 mm long, 6 mm balls; side and top views; at face scale and enlarged 9x);
- both nipple barbells as jewellery only (1.6 mm horizontal bar about 14 mm long, 4.5 mm balls, the part inside dotted; at body scale and enlarged 12x).

It ends with a one-line reminder that the nose hoop is on his right nostril. There are no model names and no age number.

## Deviations and findings for the lead

1. **The top navel ball in every final carries belly shading.** It is up to 45 levels darker than T5. The T8 belly groove pass shaded it because that pass's metal mask missed the ball's warm pixels. The A3 metal kit should rebuild this ball, from T5 or from geometry. The checker uses the final as its reference, so it accepts the current ball. Re-point its reference once A3 has landed.
2. **The swooshes are not mirror images in the art.** The L fit is an arch. A joint mirrored fit only reaches IoU R 0.74 / L 0.88, so each is fitted on its own. The hidden lower halves are my completion. Since fix round 1 they are on O1 as options A and B.
3. **The tally is large.** The anchor gives 6.8 cm per character, so 16 marks make about 23.5 cm. The owner should confirm the size on O1.
4. **Pivots and rest angles are tagged E or M-geom** (hips, knee asymmetry R 1991 vs L 1960, shoulder and elbow angles below spec). Re-measure on B1. Iris centres come from the spec, because the red lock confounds detection.
5. **The belly port is not standalone on the front.** The pre-round-3 belly paint lives only in an intermediate file outside the allowed inputs. So the front needs port plus tone (ΔE 1.20); other views take the port and a tone fitted there.
6. **Body freckles are extracted, not regenerated** (see A4 point 3). Fix round 1 adds a seeded generator and a view rule for the other views.
7. **The face freckle detector in `detect.py` finds 24 of the 47 dots.** It is conservative, so the A4 test uses the ported positions instead.

## Waiting

- **A3 (metal kit) and A5 (finish tool) wait for `clean/RESULT.md`.** It does not exist yet. `clean/JUDGE.md` has landed and reports no winner: no method passed, and no 2x master is built.
