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

## Test counts

- Python: 70 tests in 8 modules (`sh run_tests.sh`): cut 12, mesh 15, atlas 9, registry 9, validators 9, parity 4, pipeline 9, formula 3. The corpus has 70 broken-rig cases plus the clean rig, including unknown channels (z-switch, variant, map, pArt) and unknown bones (piece, skin). Each case is checked to be caught by the Python validator, to agree with the jsonschema library on structure, and to give the JS validator the same (code, path) multiset, both with R0's limits.json and without it. All 30 error codes in SCHEMA.md have at least one case; `test_every_code_has_a_case` keeps it that way.
- JS: 4 `node:test` tests of the app-facing API.
- Synthetic rig: 21 pieces (17 skin, 1 garment, a 2× hidden mouth piece, a fold map and a fist variant), 5,868 triangles, and 3 pages (body0, face, outfit_top0). It passes both validators with file checks, and jsonschema.

## Open points

- **R0 is still in its fix round.** The names are read from limits.json at validation time, so a renamed channel shows up as E_CHANNEL in the synthetic rig's test rather than going stale silently. The synthetic rig uses `elbowFlex_R`, `fingerMCP_index_R` and `neckRoll`.
- **ETC2.** Pages keep an optional `etc2 {file, md5}`. There is no encoder for now, as the lead decided.
- **Joint sweep and outfit poke-through browser tests** belong to W0b, which builds against this schema and `pipeline.synth_rig`.
