# W0a notes: rig2 cut tools and file format

Branch `work/canon-W0a`, from `work/canon-tools` (65cafb6). This is code only. The tests use a made-up figure of ellipses (`synth.py`). There are no images of him and no keys in this branch.

Run everything with `sh canon_tools/run_tests.sh`. It needs python3 with numpy, scipy, Pillow and jsonschema, and Node 22.

## What is built

| File | What |
|---|---|
| `SCHEMA.md`, `rig2.schema.json` | rig2.json format v1 (spec §4.9). Pushed first, so W0b can build against it. |
| `skeleton.py` / `.mjs` | The 53 body bones of spec §2.14 by name and parent. `_R` = his right, `_L` = his left. These match R0 (`limits.json` `levels`: head/neckLow, lumbar/chest), and the validators check that. |
| `cut.py` | CUT: label map in, soft-edge unmix (`split_labels`), unmix of one layer over a known base (`unmix_over_known`, for garments over the nude base), the recomposite gate, the hidden-part bookkeeping (`merge_hidden`, `hidden_report`, `joint_overlap`) and `crop_box`. It also has a CLI (`split`, `unmix`, `gate`). |
| `mesh.py` | The skinned mesh: a balanced quadtree, denser at joints, with no T-junctions. Also lattice and strip meshes, `place`, and the bone-weight writer (`joints_for`, `bone_weights`). |
| `atlas2.py` | Packer for 2048² pages with 32 px tiles. Gives an md5 per tile, per page file and per decoded page. The face goes on its own page; each garment gets its own pages, loaded only while it is worn. Also the phone budget (`loaded`, `budget`). |
| `registry.py` | Piece registry: each piece is keyed to its base's md5. A base or piece change flags every piece that depends on it. CLI included. |
| `rig2_write.py` | Assembles and writes rig2.json plus its pages, then validates. `skeleton_bones()` fills the 53 bones. |
| `validate_rig2.py` / `.mjs` | The same checks in Python and JS, with the same codes and paths. `validate(rig, schema, limits)` in JS is synchronous with no Node imports, so the app can run it; the file checks (`validateWithFiles`) are for Node. Channel names are checked against R0's `limits.json` (`channels[].id` + `derived[].id`) when it is present: read from the file, never a copy. The CLI finds `$RIG2_LIMITS`, then `app/js/rig2/limits.json`, then the snapshot at `_work/canon/rig2_core/js/rig2/limits.json`. Without it, names are checked for form only. |
| `formula.py` / `.mjs` | The drive-expression grammar for maps (SCHEMA §7). |
| `pipeline.py` | The chain from base to rig2.json. `python3 pipeline.py synth OUT` writes a schema-true synthetic test cut. R5 can develop against it now, and the lead's real test cut uses the same calls. |

## How each spec rule is met

- **§4.1.1 cut from the nude base, dress on top, nothing baked into skin.** Garments are their own `outfit` pieces with a `garment`. `unmix_over_known` gives a garment's alpha against the known nude base exactly. Outfit pages load only `{worn: garment}` (E_PAGE_LOAD), and a skin piece can never carry a garment (E_GARMENT).
- **§4.1.2–3 hidden paint and paint past every joint.** `merge_hidden` adds PAINT's continuation only where the pieces above cover it fully at rest. Anything that would show is refused and counted as a leak. `hidden`, `map` and `variant` pieces must have `restVisible: false` (E_HIDDEN). `joint_overlap` measures how far each piece is painted past its joint into `overlaps[].pastPx`; anything under `minPx` (default 6 px at 1×) fails E_OVERLAP. `hidden_report` lists present / shows / covered px per piece (§4.10.2).
- **§4.1.4 the rest stack reproduces the base.** The gate is proof2's float and GPU (per-step rounding) composites: max 1 level, 0 px off by 2+, and it fails closed. On the synthetic figure the cut is exact (0 levels). It stays exact after the hidden paint, and again when rebuilt from the written atlas pages (`pipeline.rest_gate`).
- **§4.1.5 per-piece pivot, depth, z, z-switches and rest angles.** These are schema fields. A z-switch has `channel`, `at`, `hysteresis` (> 0), `z` and `dir`, and it switches without a fade. Base z values must be unique per view (E_Z_DUP), and a switch z may not land on a base z (E_Z_SWITCH).
- **§4.1.6 face at 2×.** `texScale` 2 pieces go on the single face page, and only they do (E_FACE_PAGE). The rect is frameRect × texScale (E_RECT).
- **§4.9 meshes and bone weights.** The kinds are `strip`, `lattice` and `skinned`. Each vertex has at most 2 bones, the weights sum to 1, and the second bone must be the parent or child of the first (E_SKIN, E_SKIN_JOINT). Bone names must match the spec skeleton exactly (E_SKELETON).
- **§4.9 atlas, md5s and §6.2 loading.** Pages are 2048² with a 64×64 tile md5 table (null = empty). The page carries its file md5 and decoded-RGBA md5, and each piece carries the md5 of its rect bytes. Every piece's cell starts on the 32 px grid with a ≥ 2 px gutter (E_RECT_OVERLAP).
- **Names (align round, from the lead).** Channels are R0's ids (`elbowFlex_R`, `fingerMCP_index_R`, `neckRoll`, ...). An unknown one is E_CHANNEL wherever it appears: z-switch, variant, map drive, `pArt`. Bones are spec §2.14's; a §2.14 name that does not exist (for example `elbow_R`, `skull`) is E_BONE_REF, and a `levels` bone in limits.json that is not a spec bone is E_SKELETON.
- **Page loading for later views.** `load` can be `{worn, view}`: a garment's pages for a side, back or other view, loaded only while it is worn and that view is drawn. The packer makes these pages (`outfit_<g>_<view>0`) for outfit pieces outside the front. A piece must sit on a page loaded for its own view (E_PAGE_LOAD).
- **Variants (§4.6) and maps (§4.7).** A variant has channel, switch angle or [lo, hi] band, hysteresis and fadeMs 60–100. A map has a `drive` expression that both languages parse and evaluate the same way.
- **§4.10.5 landmarks.** At stage `final` the face block (§2.2 landmarks, lid splines, lip columns, TMJ, depth map, labiomental fold, outer-iris verticals, eyes for live sight per CANON_PLAN §8.2), each view's `pArt` and the body bones' rest angles are required (E_FINAL). At stage `test` they may be partial.
- **§4.10.6 phone budget.** `atlas2.budget(pages, worn, view)` counts only the pages loaded together. The default caps are 64 MB RGBA and 16 MB ETC2 (spec's estimate: about 56 / 14 MB).
- **Piece registry (CANON_PLAN §8.3).** A base md5 change flags every piece cut from it and, through `dependsOn`, every piece built on those, such as a garment unmixed against B1. Refreshing is refused while a piece's inputs are still stale. `check_rig` compares a rig2.json against the registry.

## Deviations and choices

1. **Atlas layout.** body2d's `atlas.py` scattered deduplicated tiles of full-frame layers. rig2 meshes need one contiguous rect per piece, so pieces are shelf-packed into 32 px–aligned cells. The tile md5s are kept, so changed tiles can still be found, but tiles are no longer shared between pieces.
2. **frameRect is whole mesh cells.** It is the alpha bbox + 1 px, rounded up to the mesh cell (16 px body, 8 px face), and shifted to stay inside the frame. The extra margin is transparent.
3. **Triangle winding.** The rule is (x1−x0)(y2−y0) − (x2−x0)(y1−y0) > 0 in frame px, which is clockwise on screen. R5 sets its front face to match, or disables culling.
4. **Secondary bone ids** are `<bodyBone>.<name>` with an optional `_R/_L` (for example `head.hoop_R`). The schema pattern was widened to allow the side suffix after the dot, after the first push.
5. **The overlap minimum** (6 px at 1×) is an estimate, kept as the default by the lead. Measure it at the first real cut; per-piece `minPx` overrides it.
6. **Ink-aware unmix.** At an outlined edge, the upper colour candidate is the part's ink as well as its fill, which is split.py's line-art case in a simpler form. The mean alpha error on the synthetic soft edges is about 0.05. The refill of skin under face piercings is not ported, because rig2 piercings are their own pieces over painted skin.
7. **JS file checks** use a small built-in PNG decoder (8-bit RGBA, non-interlaced, every filter), so Node needs no packages.
8. **`unmix_over_known`** treats the hard mask's 1 px rim plus 2 px outside it as the soft band. A garment with a wider soft edge (for example blur) shows up in `unexplained_px`, which makes the gate fail rather than lose pixels.

## Review round (lead's FIX W0a list, 10 Dec)

| # | Item | What changed | Test |
|---|---|---|---|
| 1 | split_labels memory | Colour fields are float32, made one part at a time over that part's band crop (band bbox + 31 px), and only their values at the band pixels are kept. The halo distance map works in the crop around the off-background pixels. Layers can be returned as `Crop`s (`crop=True`), and the gate composites in 512-row strips. At master size (3872×5806, the made-up figure drawn at that size) the peak RSS is **0.84 GB**, with split 5.7 s and gate 7.0 s (the old version was OOM-killed at 13.55 GB). | `test_master_size_memory` (child process, peak RSS < 6 GB, field crop < a quarter of the frame); `test_crop_mode_matches_full` |
| 2 | NaN / Infinity | Rigs are read with a strict parser (`validate_path`, `parseRig`); a file JSON.parse would refuse is one E_SHAPE at `''`. Any non-finite number in memory is E_SHAPE at its path, in both languages. | corpus `json_nan`, `json_inf`; `test_non_finite_numbers_in_memory`; JS API test |
| 3 | non-PNG page crashed Python | Every decode is wrapped, giving E_FILE `pages[i].file` "not a PNG" in both. | corpus `png_text`, `png_corrupt` |
| 4 | deep formulas | Both parsers cap expressions at 512 characters and 32 levels of nesting (parentheses, calls, unary minus, `not`), giving the same E_FORMULA. | corpus `formula_deep`, `formula_long`; formula tests in Py and JS; parity |
| 5 | registry.check_rig | Now also reports "piece md5 differs" and "piece base differs". | `test_check_rig_piece_md5_and_base` |
| 6 | add_piece and refresh order | A piece added on a stale dependency is itself stale; re-adding a stale piece is refused (use refresh). | `test_add_on_stale_dep_is_stale`, `test_readd_stale_refused` |
| 7 | paths | The schema requires page files `^pages/…\.png$` and base files `^bases/…\.png$`. Both validators resolve links and refuse anything outside the rig folder. The `cut.py split` CLI checks part names against `^[a-z][A-Za-z0-9_]*$` (and uniqueness) before writing and refuses to write outside `--out`. | corpus `path_page_pattern`, `path_base_pattern`, `path_symlink`, `base_symlink`; `CutCli` |
| 8 | PNG header first | Both read the IHDR and require 2048² 8-bit RGBA non-interlaced before anything is decoded or inflated. JS also checks chunk CRCs, length, filter types and data size. | corpus `png_small`, `png_interlaced`, `png_corrupt` |
| 9a–h | rule misses | (a) two pieces in one view switching to the same z; (b) a view with no pieces; (c) a garment in its own offNeeds/wornWith, or on a cycle; (d) a variant replacing its own piece; (e) a map whose piece is not kind `map`; (f) ids unique across all collections (code changed, and the synthetic ids renamed: `skin.<part>`, `top.band`, `variant.fist_R`, `map.*`); (g) repeated triangles, plus array caps (tri ≤ 600k entries, v/uv/j/w ≤ 400k) checked before items are walked; (h) a bone pivot more than one frame outside its view (new code E_PIVOT). | one corpus case each (`z_switch_same_target`, `view_empty`, `garment_self`, `garment_cycle`, `variant_replaces_own`, `map_not_map`, `dup_across`, `dup_bone_piece`, `mesh_dup_tri`, `mesh_too_big`, `pivot_far`) |
| 10 | atlas budget | `worn` is coerced to a set, and a str raises. The always (front) pages count in every view. `transition_from` counts both views during a swap. Default caps are 96 MB RGBA / 24 MB ETC2 (arguments). | `test_budget`, `test_budget_transition`, `test_budget_defaults_match_the_ruling`, `test_worn_must_be_a_set` |
| 11 | empty pieces | `pack` raises on a 0-sized or fully transparent piece, naming it. | `test_empty_or_clear_piece_refused` |
| 12 | R5 fields (optional in v1) | (a) `zSwitch.when`: a §7 condition (the grammar gained comparisons and and/or/not); a switch needs `when` or all of channel/at/hysteresis. (b) `clip {stencil}` and `face.stencils`. (c) `pin {piece, vertex | u}`. (d) `spline` binding strips to lidSplines/lipColumns. (e) `rides` for maps on a lattice. (f) deformer bones' `drive`, `axis`, `scale`. (g) top-level `viewSwitches`. New codes: E_FACE, E_PIN, E_DEFORMER. Strap slide, hair–shoulder collision and tear/saliva paths are listed in SCHEMA §9 as R5 items. The synthetic rig uses every one of these fields. | corpus `z_switch_incomplete`, `z_switch_when_bad`, `z_switch_when_channel`, `clip_unknown`, `stencil_spline`, `spline_gone`, `spline_not_strip`, `pin_vertex`, `pin_u_lattice`, `pin_both`, `rides_not_lattice`, `rides_not_map`, `deformer_on_body`, `deformer_axis`, `deformer_channel`, `view_switch_view`, `view_switch_channel`; `test_r5_fields_present_and_valid` |
| 13 | weights between fingers | Where two joints pull on a vertex, the second bone is the stronger one, tapered by the other's pull (w1 − w2), so weights are continuous. | `test_neighbouring_children_taper` (max step < 0.05 along a sweep across two finger joints) |
| 14 | garment rim holes | `unmix_over_known` keeps alpha ≥ 1/255 everywhere inside the mask. | `test_unmix_rim_never_holes` |
| 15 | x/0 | Written into SCHEMA §7 (x / 0 = 0; a missing channel reads 0). | formula tests |
| 16 | assert | `solve_alpha` raises `CutError` (a ValueError). | `test_solve_alpha_raises` |
| 17 | gate CLI | Requires exactly one of `--bg` / `--under` (exit 2 otherwise). | `CutCli` |
| 18 | exact corpus sets | `tests/corpus_expected.json` holds every case's exact (code, path) set. Python must equal it (`test_each_case_exact`), and JS must equal Python (parity), so over-flagging fails too. | 111 cases incl. clean |

## Hardening round 2 (lead, 10 Dec; on top of 261e251)

| # | Item | What changed | Test |
|---|---|---|---|
| 1a | fail fast on a noisy label map | `split_labels(max_band_frac=0.10)` raises CutError with band_px, the figure's pixel count and the share when the soft-edge band is over that share of the figure. A real master is under 1%; the tiny 320×480 synthetic figure is 17%, so its calls pass `synth.BAND_FRAC` = 0.25. The cut CLI has `--max-band-frac`. | `test_noisy_labels_fail_fast` (30% random labels: refused in well under 10 s), `test_band_guard_is_settable` |
| 1b | pipeline on crops | `pipeline.cut_stack` cuts with `crop=True`; hidden paint uses `merge_hidden_crop` and a crop-aware `cover_above` (skipping layers that don't touch the box). `make_piece` takes a Crop. At 3872×5808, 17 parts, the full path (split, hidden paint, both gates, meshes, weights and overlaps for every part) peaks at **0.97 GB**, in about 24 s. Measured, not estimated, at **150 parts** (a 15×10 grid of ellipses at master size, cut_stack with paint): **0.99 GB**, 90 s, gate passes. The peak is the frame-sized int maps of the split (about 0.84 GB) plus the crops (215 MB at 150 parts), so it grows with the parts' boxes, not with parts × frame. | `test_master_size_pipeline_memory` (child process, < 2 GB), `test_merge_hidden_crop_matches_full` |
| 2a | pin cycles | Every piece on a pin cycle (A→B→A, or longer) is E_PIN. | corpus `pin_cycle`, `pin_cycle_long` |
| 2b | rides itself | E_MAP. | corpus `rides_self` |
| 2c | constant when | A `when` reading no channel is E_FORMULA "needs a channel", for z-switches and view switches. | corpus `when_constant`, `when_constant_view` |
| 2d | when with channel/at/hysteresis | The zSwitch schema is two exclusive forms; mixing them is E_SHAPE "when and channel/at/hysteresis are exclusive" (in SCHEMA §4). A message on a oneOf (`x-message`, ignored by other schema tools) gives both interpreters the same text. `shape_hysteresis` and `z_switch_incomplete` now report E_SHAPE at the switch itself. | corpus `when_and_channel`, `when_and_at`; JS API test |
| 3 | landmark forms | `face.landmarks` values are a point, 2+ points in order, or `{L, R}` (exactly those keys, at least one; each a point or points). This is written in SCHEMA §1. The synthetic rig uses all forms (noseTip, mouthCorners, brow L/R ×3, nasolabialFold paths, earLobe R only). | corpus `landmark_empty_list`, `landmark_one_in_list`, `landmark_bad_key`, `landmark_extra_key`, `landmark_empty_sided`, `landmark_nan_path`; `test_landmark_forms` (Inf inside a path is E_SHAPE at the landmark); JS API test |
| 4 | transition cap | `budget(transition_from=…)` checks against `transition_cap_mb` (128 RGBA / 32 ETC2). Steady views keep 96 / 24. The result says which cap applied. The R5 rule is in the atlas2 docstring and SCHEMA §5: the incoming view's pages load while the outgoing view's are resident, and the outgoing pages are freed after the incoming view's first frame. | `test_budget_transition` (front→side_r 100.7 MB ok under the transition cap, not ok under 96 / 24) |
| 5 | halo_dist | Carried in the split stats (`halo_dist`, plus `max_band_frac` and `figure_px`), so it is in `cut_stack`'s report and the cut CLI's output. The CLI has `--halo-dist` (set it from the measured edge width). | `test_halo_dist_in_report`, CutCli |

## Hardening round 3 (lead, 10 Dec; on top of 6dfc69b)

| # | Item | What changed | Test |
|---|---|---|---|
| 1 (S1) | the memory test could not see a revert | `merge_hidden_crop` refuses a full-frame cut (TypeError), so a frame-sized layer cannot slip into the crop path. `big_pipeline.py` checks that every layer after merging is a `cut.Crop`, and that the summed layer bytes are at most 1.5× an independent crop total (each part's label bbox grown by halo + 1, joined with its paint box; 68.9 MB of layers against 69.8 MB). `test_pipeline` also checks the types (with and without paint). **Mutation check, run:** with `pipeline.cut_stack` reverted to `crop=False` in a scratch edit, `test_master_size_pipeline_memory` fails (the class setup errors) and `big_pipeline.py` exits 1 with that TypeError. The edit was then restored, and git shows no diff. | `test_master_size_pipeline_memory`, `test_cut_stack_layers_are_crops` |
| 2 (S2) | pin + rides cycles | Cycles are found over the union of valid pin and rides links. Each piece on one is reported at the link it starts: E_PIN at its pin, E_MAP at its rides (SCHEMA §3). Pure pin cycles give the same findings as before. | corpus `mixed_cycle_2` (forehead pinned to foreheadLines, which rides forehead), `mixed_cycle_3` (brow_L → foreheadLines → forehead → brow_L) |
| 3 (N1) | absolute band cap | `max_band_px` (default 3,000,000) next to the share cap; `cut.band_guard` fires on either (split_labels, unmix_over_known, cut CLI `--max-band-px`). | `test_band_px_cap_guard` (2.05 M px at 9.1% passes; 3.1 M px raises under a 0.20 share), `test_band_px_cap_in_split` (a backdrop-filled master-size frame with a 3.1 M px striped block: refused within seconds) |
| 4 (N2) | true / false | Reserved constants 1 and 0 in both grammars, never channels. `when: 'true'` is E_FORMULA "needs a channel". A z-switch channel, variant channel or pArt key named true / false / and / or / not is a bad channel name. Same in both languages, with and without limits.json. | corpus `when_true`, `when_true_or_false`, `channel_named_true`, `channel_named_and`, `part_named_false`; formula tests in both; parity formulas |
| 5 (N3) | third-party tools | A line in SCHEMA §8: jsonschema alone accepts Inf (1e999); use the strict readers or check that numbers are finite. | — |
| 6 (N4) | unmix guard | `unmix_over_known` runs the same `band_guard`, measured against the mask. Its share default is 0.5, not 0.10, because a thin garment's band is a big share of it (a 17 px strap is about 35%) while a noisy mask's band is several times its size. | `test_unmix_noisy_mask_refused` (a 30% speckled mask is refused; a 17 px strap passes the gate) |

## Tidy round 4 (lead, 10 Dec; on top of afcf005)

Docs, a message and a warning only; no pass/fail behaviour changed.

- **N1.** SCHEMA §3 (E_PIN) now says the pin/rides cycle graph leaves out links that are already invalid (their own E_PIN or E_MAP): such a rig fails anyway, and its cycle shows once the link is fixed.
- **N2.** `split_labels(max_parts=cut.MAX_PARTS)` (1000) issues a `cut.CutWarning`, never a refusal, when there are more parts than that, and the stats carry `parts` and `max_parts`. The setting sits in cut.py with a comment, next to the band caps. It is not in limits.json because that file is R0's (a snapshot here) and JSON has no comments. Test: `test_max_parts_warns_not_refuses`.
- **N3.** The unmix guard's message now names the garment mask ("the garment mask is too noisy"); split_labels' still says "label map". Tests: `test_unmix_noisy_mask_refused`, `test_label_map_message`.

## Test counts

- Python: see the last line of `sh run_tests.sh` (counts per module are in the READY replies). The corpus has 130 broken-rig cases plus the clean rig, covering all 34 codes in SCHEMA.md. Each case has a frozen exact (code, path) set. Python and JS findings are identical with R0's limits.json and without it, and structure agrees with the jsonschema library (except the not-JSON cases, which are refused before any schema).
- JS: 8 `node:test` tests of the app-facing API.
- Synthetic rig: 27 pieces over 2 views (front and tq_l), 4 pages (body0, face, outfit_top0, view_tq_l0), every R5 field in use. It passes both validators with file checks.

## Open points

- **Branch.** The lead's FIX message said to fix on work/canon-tools; my brief allows pushing only to work/canon-W0a, so the fixes are there (from 5f98a74).
- **R0 is still in its fix round.** The names are read from limits.json at validation time, so a renamed channel shows up as E_CHANNEL in the synthetic rig's test rather than going stale silently. The synthetic rig uses `elbowFlex_R`, `fingerMCP_index_R` and `neckRoll`.
- **ETC2.** Pages keep an optional `etc2 {file, md5}`. There is no encoder for now, as the lead decided.
- **Joint sweep and outfit poke-through browser tests** belong to W0b, which builds against this schema and `pipeline.synth_rig`.
