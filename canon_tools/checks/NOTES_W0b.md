# W0b notes: rig2 sweeps and checks

Branch `work/canon-W0b`, from `work/canon-tools` (65cafb6), with `work/canon-W0a` (4d5a599) merged in so the checks run against W0a's format, validator and atlas budget. Code only. Tests use made-up figures of ellipses and capsules (`synth.py`); no image of him is used or added, and there are no keys.

Run everything: `sh canon_tools/checks/run_tests.sh` (python3 with numpy, scipy, Pillow; it installs them if missing).

## What is built

| File | What |
|---|---|
| `sweep.py` | **1. Joint sweep.** Every channel that moves a bone or drives a z-switch or variant goes art → max → min → art through its full 2D range (limits table, `min2d`/`max2d`, the drive's `carry`, then the governor). At every step the rig is rendered with its pieces and checked for gaps, tears, the body coming apart, draw order against depth, switch flicker and two variants on at once. Hidden parts are checked at rest. Every failure carries its pose. |
| `poke.py` | **2. Outfit poke-through.** Every garment state alone, all garments together, and each other state with the rest, across the sweep and the pose library: no skin through and no garment sinking. |
| `combos.py` | **3. Combination harness.** A JSON list of wardrobe stacks (any subset, any style, including none). Each stack: input rules, recomposite at rest (and against a reference picture if given), hidden parts, joints and draw order at rest, then a reduced sweep (and library poses) with poke, gap and z-order checks. |
| `readiness.py` | **4. The §4.10 runner.** Items 0–6 with PASS/FAIL per item (below). |
| `synth.py` | **5. Synthetic test figure.** Schema-true rig2.json v1 (passes `validate_rig2.py` with file checks), its pages, limits.json, drive map, pose library and stack list. 11 injectable faults. |
| `ck_rig.py` | Loads rig2.json, pages, limits.json and the drive map. The one place a format change is fixed. |
| `ck_pose.py` | Governor (lite), 2D forward kinematics with depth, z-switch and variant state machines. |
| `ck_render.py` | CPU renderer: skinned triangle meshes, painter's order by z, 8-bit GPU-style blend, per-pixel top-piece label, extra channels carried through the warp. Unmoved pieces are not re-warped (cache keyed on their bones' transforms). |
| `ck_checks.py` | The checks. |
| `ck_sweep.py` | Sweep paths and the per-frame loop; library poses. |
| `ck_cli.py` | Arguments, report JSON, summary, exit code. |
| `landmarks_required.json` | Default required face blocks and landmark names for item 5. |

Every CLI takes `--rig --limits [--drives] [--view front] [--settings S.json] [--out report.json] [--quiet]`, prints a summary, writes the full report with `--out`, and exits 1 on any failure. Notes (`level: info`) never fail a run.

```
python3 canon_tools/checks/synth.py /tmp/fig                         # a test figure
python3 canon_tools/checks/sweep.py   --rig /tmp/fig/rig2.json --limits /tmp/fig/limits.json --drives /tmp/fig/drives.json
python3 canon_tools/checks/sweep.py   ... --stack '{"pants":"unfastened","tube":"up"}' --channels hipFlex_R,kneeFlex_R
python3 canon_tools/checks/poke.py    ... --poses /tmp/fig/poses.json
python3 canon_tools/checks/combos.py  ... --stacks /tmp/fig/stacks.json [--full]
python3 canon_tools/checks/readiness.py ... --poses /tmp/fig/poses.json [--reduced]
```

## Inputs

**rig2.json**: W0a's format v1 (`canon_tools/SCHEMA.md`). Used: views (frame, bg, base, pArt), bones (pivot, parent, length, restLean), pieces (kind, bone, z, zSwitch, depth, restVisible, page, rect, frameRect, texScale, mesh v/uv/tri, skin bones/j/w, garment, state), garments (outfit, states, wornWith), variants, face, pages, bases.

**limits.json** (spec §3.2): a list of channel rows, or `{"channels": [...], "constraints": [...]}`. A row needs `id`, `min`, `max`; uses `min2d`, `max2d`, `art` (else `rest`, else 0), `comfort`, `unit`, `draw`. A view's `pArt` overrides `art`. Constraints of kind `linear` are enforced (`channels`, `a`, `b`, `yield`: a·x ≤ b, the yielding channels move the least distance); `check` constraints are not.

**Drive map** (channel → how it moves the 2D skeleton). rig2.json v1 does not carry this, so it is taken from, in order: `--drives` JSON `{"drives": {channel: [drive, ...]}}`; a limits row's own `drives`; a channel named `<bone>.<dof>` whose bone exists, with its `draw` letter (R → rot, F → fore, P → depth). A drive is `{bone, mode, gain=1, sign=1, carry=[lo, hi]?}`. Modes: `rot` (in-plane degrees), `fore` (degrees toward the viewer: foreshortens along the bone by cos and moves depth), `depth` (mm), `tx`/`ty` (px, root moves). Gains split one channel over bones (trunk bend: lumbar 45 / chest 25). Every move is a delta from P_art, so P_art reproduces the art.

**Stacks** (combos.py):
```
{"stacks": [{"name": "nude", "garments": []},
            {"name": "open", "garments": [{"id": "jeans", "style": "unfastened"}, "belt"], "reference": "open.png"}],
 "sweep": {"reduced": true, "channels": ["..."]},      optional; default reduced, every moving channel
 "poses": "poses.json"}                                  optional; a path or an inline list
```
A garment is its id (style = its first state) or `{id, style}`; a style is one of the garment's `states`. Unknown garments or styles, a garment listed twice, or a broken `wornWith` fail that stack as `stack/invalid`. `reference` is optional: the rest composite of that stack must match it within 1 level.

**Poses**: `{"poses": [{"id": "armsUp", "values": {channel: value}}]}`. Each pose is reached in a straight line from P_art, so switches see a path.

**Settings** (`--settings`): `depth_tol_mm` 15, `min_overlap_px` 6, `min_hole_px` 2, `joint_cover` 0.995, `joint_rmax` 40, `joint_rmin` 2, `poke_edge_px` 1, `poke_min_px` 3, `recomp_max` 1, `step_deg` 5, `steps_other` 12.

## How each check decides

- **Gap** (`joint/gap`). At rest, each joint (a bone with pieces on it and on its parent) gets the largest disc round its pivot that one side's paint covers alone: the paint past the joint. At every pose that disc, carried by the covering side's bone (so it rotates and foreshortens with it) and 1 px smaller for antialiasing, must stay ≥ 99.5% covered by the two sides together. A joint where neither side is painted past the pivot fails `joint/no_overlap` at rest and is then swept with the disc both sides cover together, so the gap that opens has a pose.
- **Tear** (`joint/tear`): a hole of ≥ 2 px inside the two sides' union within 3 disc radii of the pivot. **Separated**: the two sides fall into more than one piece. **Detached**: the whole body falls into more parts than at rest.
- **Draw order** (`zorder/wrong_order`). Wherever two pieces overlap and the upper one is visible over the lower one (≥ 6 px), each piece's depth is taken at that spot: its bone's depth along the bone (from the `fore` pitch and `restLean`) plus the piece's `depth`. If the lower one is nearer by more than 15 mm, the order is wrong. This catches a missing z-switch, a switch at the wrong angle, and a switch whose new z doesn't clear another piece. Depth is rest-relative: P_art is depth 0 plus each piece's `depth`.
- **Switches** (`switch/*`). For every z-switch and angle variant: hysteresis > 0, channel in the limits table, the firing angle (`at ± hysteresis`) inside the swept range (else `unreachable`), a band wider than 2 × hysteresis, and no toggling when the value dithers ±0.9 h round the threshold. In sweeps: at most one flip per direction for a switch (two for a band), and never two variants replacing the same piece at once. Semantics: SCHEMA §4 for z-switches; variants with a number `at` are on past `at + h` and off below `at − h`; a band `[lo, hi]` turns on inside `[lo + h, hi − h]` and off outside `[lo − h, hi + h]`, so adjacent bands hand over at the same angle each way with no gap and no overlap. `pose: true` variants stay off in sweeps.
- **Hidden parts** (`hidden/*`): every `hidden` piece (and any other `restVisible: false` piece that is not a variant or map) has paint, and the rest composite with it is identical to the one without it, nude and with every garment on. A variant switched on at P_art but marked `restVisible: false` also fails.
- **Poke-through** (`poke/skin_through`). Per stack, at rest: the skin of each body piece under a garment drawn above it, where the garment is fully opaque, eroded by 1 px. Rip windows and other holes are holes in the garment's alpha, so their skin is never counted. That mask is carried through the body piece's own mesh to every pose; wherever it is the top piece, skin is showing where a garment covered it. Hidden pieces are exempt (ride-up reveals are what they are painted for).
- **Garment sinks** (`poke/garment_sinks`): skin a garment lay over at rest is now drawn over the garment and visible there, and is not clearly nearer (a lifted thigh over the waistband is fine; a thigh drawn over its own pants leg is not).
- **Recomposite / art match** (`recomposite`, `art`): at P_art the skinned render equals the straight paste of every piece's rect at its frameRect (2× pieces averaged), 8-bit blend per layer as body2d's GPU path: max 1 level, 0 px off by 2+. With a reference (stack `reference`, or the view's base file in readiness) the same bar against it. Pivots at P_art within 1 px.

## The readiness items

| Item | What fails it |
|---|---|
| 0 file | any `validate_rig2.py` finding (structure, cross-references, page, tile and piece md5s). Skipped with a note if W0a's validator is absent; `--skip-file` skips it. |
| 1 art match | recomposite or base mismatch; a pivot off by > 1 px. The base comparison is skipped with a note when the base file is not next to the rig. |
| 2 hidden parts | missing paint, or a hidden part showing at rest (nude or fully dressed). |
| 3 joint sweep | any sweep failure, nude (full sweep, or `--reduced`). |
| 4 outfits | a garment on an unknown bone; poke-through or sinking for each outfit (`canon`, `temp`) in its default states and each other state, over the sweep and the pose library. |
| 5 landmarks | at stage `final`: a required face block or landmark missing, or any landmark not a finite point inside the frame. At stage `test`, missing ones are notes. |
| 6 atlas budget | W0a's `atlas2.budget` for every garment worn, and per outfit: caps 64 MB RGBA / 16 MB ETC2 (`--budget-rgba-mb`, `--budget-etc2-mb`). |

## The synthetic figure

420 × 760 frame, 0.4 px/mm. The 53 body bones of SCHEMA §2 (pieces on 21 of them), 28 pieces on 3 pages (body, and one outfit page per garment): pelvis, two torso pieces and two garment pieces on one frame-aligned 8 px lattice with two-bone blends at the trunk joints; rigid capsule limbs painted past every pivot; two hidden armpits under the upper arms; palm-state variants (edge-on, palm forward) replacing his right hand; z-switches for arms going back (behind the body, upper arm over forearm over hand), thighs, shins, feet and pants legs lifting (over the pelvis and the other leg), and his left thigh going back behind his right. Garments: `tube` (states `down`, `up`) and `pants` (`fastened`, `unfastened` with a V cut at the waist; a rip window in the right thigh). 15 channels plus the twist channel; a straight-leg linear limit.

Faults (`--fault`): `gap_elbow` (flat ends at the elbow, no paint past it), `tear_elbow` (two forearm cells missing), `hidden_visible` (armpits stick out from under the arms), `missing_hidden` (an armpit with no paint), `no_zswitch` (his right arm never goes behind the body), `unreachable_switch` (a thigh switch past the 2D carry), `narrow_band` (a palm band narrower than its hysteresis), `poke_tube` (the tube skinned to the wrong bone), `sink_pants` (his right pants leg doesn't follow the thigh's switch), `recomp_uv` (a 1 px uv shift), `atlas_budget` (6 extra pages loaded always). All 12 rigs pass `validate_rig2.py`: the faults are ones only the sweeps and renders see.

Building the good figure was itself a test of the checks: the first versions failed for real reasons (linear-blend elbows collapse at 120°; shins drawn over thighs at a knee bend; a garment on a different lattice from the skin under it pokes at a side bend; a foot needs to come over the shin when the leg lifts). Each was fixed in the figure, not by loosening a check.

## Test counts

40 tests in 6 modules (`run_tests.sh`; about 4–5 minutes here): pose 11 (governor, switches, kinematics), render 7 (exact at rest, rotation, 2× texture, extra channels, recomposite), sweep 11 (good figure full sweep, CLI exit codes, and every sweep fault caught with its pose), poke 8 (every garment state, rip windows, skin through, sinking, library poses), combos 7 (parsing and rules, every synthetic stack, references, a broken garment failing only its stacks), readiness 6 (good passes all 7 lines; items 1, 2, 5, 6 each fail alone on their fault; all 12 synthetic rigs pass W0a's validator).

Cross-check: on W0a's own synthetic cut (`pipeline.py synth`: quadtree meshes, a 2× face page) the renderer reproduces their rest composite (item 1 PASS).

## Deviations and choices

1. **CPU renders, not a browser.** §4.10.3 says a browser test sweeps each joint. These sweeps draw the same meshes, weights and z on the CPU (Python), so they run in CI and report pixels and poses. R5's WebGL path should match these reports; a browser harness can replay the same pose lists. No JS was needed here: nothing in this set runs in the app.
2. **Governor (lite).** Steps 1–3 of spec §3.3 (sanitise, gate, project: box, 2D caps, linear constraints twice through). Speed and group steps (4–5) don't apply to target poses; `check` constraints (collisions, balance) are not enforced. Sweeps run with EFFORT on (full range).
3. **Depth.** Bone depth comes from the `fore` pitch and `restLean`; there is no 3D twist. Thick parts need their piece `depth` (mm) set in the cut, or the 15 mm tolerance does the work.
4. **Joint disc** is measured on the art, not read from `overlaps[].pastPx`, so it also works where pastPx is missing or stale.
5. **Maps** are not drawn (opacity 0 at rest; their drive is W0a's formula, R5's to draw).

## Open points

1. **The rig2 core snapshot is not in the branch** (`_work/canon/rig2_core/` is named in the README but not committed at 65cafb6, as W0a also found). So: the limits.json shape is read from spec §3.2; the governor is a stand-in; and **the channel → bone drive map has no home in rig2.json v1 or in what I could see of limits.json.** The checks take it from `--drives`, a row's `drives`, or `<bone>.<dof>` names. R0 or W0a should pick one home (a `drives` field per limits row, or `dofs` per bone in rig2.json) so the cut and R5 use the same one.
2. **Channel names disagree.** The spec uses `shoulderAbd_R`; W0a's examples use `elbow_R.flex` (and `elbow` is not a bone). R0's limits.json should settle it; the checks accept any name the drive map resolves.
3. **Hidden semantics.** On W0a's synthetic cut, `mouthInside` (kind `hidden`, z 900, above the head) shows 125 px at rest under check 2. Under my reading of §4.10.2 and W0a's own `merge_hidden`, hidden paint is drawn and covered at rest. If the mouth interior is instead meant to be drawn only when the jaw opens, it should be a map or variant, or R5 needs a rule for it. One of the two should change; the lead decides.
4. **Landmark names** in `landmarks_required.json` are my reading of §2.2's R and E rows. The cut's writer and this list must use the same names (W0a's writer has none fixed yet).
5. **Variant `at` semantics** (number and band, above) are my reading; R5 must switch the same way or the sweeps test a different rig than it draws.
6. **Speed on the real cut.** About 45 ms per frame here for 28 pieces on 420 × 760. The front cut (about 2000 × 2900, 150+ pieces) will be slower; `--reduced`, `--channels` and `step_deg` bound it. A downscale option can be added if needed.
7. **Tolerances** (15 mm depth, 99.5% joint cover, 1 px garment edge) are set on the synthetic figure. Tune them on the first schema-true test cut of `final_E2_MB.png`, run here, not in the cloud.
