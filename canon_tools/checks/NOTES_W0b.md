# W0b notes: rig2 sweeps and checks

Branch `work/canon-W0b`, from `work/canon-tools` (65cafb6), with `work/canon-W0a` (5f98a74, which carries `work/canon-tools` 98398ed and the rig2 core snapshot) merged in. The checks run against W0a's format, validator and atlas budget, and against R0's own limits table and governor. Code only. Tests use made-up figures of ellipses and capsules (`synth.py`); no image of him is used or added, and there are no keys.

Run everything: `sh canon_tools/checks/run_tests.sh` (python3 with numpy, scipy, Pillow, which it installs if missing; Node 22 for R0's governor).

## What is built

| File | What |
|---|---|
| `sweep.py` | **1. Joint sweep.** Every channel that moves a bone or drives a z-switch or variant goes art → max → min → art through its full 2D range (limits table, `min2d`/`max2d`, the drive's `carry`, then the governor). At every step the rig is rendered with its pieces and checked for gaps, tears, the body coming apart, draw order against depth, switch flicker and two variants on at once. Hidden parts are checked at rest. Every failure carries its pose. |
| `poke.py` | **2. Outfit poke-through.** Every garment state alone, all garments together, and each other state with the rest, across the sweep and the pose library: no skin through and no garment sinking. |
| `combos.py` | **3. Combination harness.** A JSON list of wardrobe stacks (any subset, any style, including none). Each stack: input rules, recomposite at rest (and against a reference picture if given), hidden parts, joints and draw order at rest, then a reduced sweep (and library poses) with poke, gap and z-order checks. |
| `readiness.py` | **4. The §4.10 runner.** Items 0–6 with PASS/FAIL per item (below). |
| `synth.py` | **5. Synthetic test figure.** Schema-true rig2.json v1 (passes `validate_rig2.py` with file checks and R0's names), its pages, R0's limits.json and limits.js beside it, a pose library and a stack list. 11 injectable faults. `--own-limits` writes a small stand-in table (R0 names) and drive map instead. |
| `ck_rig.py` | Loads rig2.json, pages, limits.json and the drive map. The one place a format change is fixed. |
| `ck_pose.py` | R0's governor through node (`R0Governor`), the lite stand-in, 2D forward kinematics with depth, z-switch and variant state machines. |
| `gov_r0.mjs` | Bridge to R0's `js/rig2/limits.js`: each target is held with EFFORT and stepped until it settles, so every swept pose is the governor's own output. It attaches R0's check hooks (armHip_L/R, thighs, balance, feetPlanted) and reports where they stop a target. |
| `ck_render.py` | CPU renderer: skinned triangle meshes, painter's order by z, 8-bit GPU-style blend, per-pixel top-piece label, extra channels carried through the warp. Unmoved pieces are not re-warped (cache keyed on their bones' transforms). |
| `ck_checks.py` | The checks. |
| `ck_sweep.py` | Sweep paths and the per-frame loop; library poses. |
| `ck_cli.py` | Arguments, report JSON, summary, exit code. |
| `landmarks_required.json` | **The single source of the face landmark names** rig2.json must carry: §2.2's R and E rows, verbatim (a test re-reads §2.2 and compares). The cut writer uses these names. |

Every CLI takes `--rig --limits [--drives] [--governor auto|lite|limits.js] [--hooks auto|none|hooks.mjs] [--view front] [--settings S.json] [--out report.json] [--quiet]`, prints a summary, writes the full report with `--out`, and exits 1 on any failure. Notes (`level: info`) never fail a run.

```
python3 canon_tools/checks/synth.py /tmp/fig                         # a test figure
python3 canon_tools/checks/sweep.py   --rig /tmp/fig/rig2.json --limits /tmp/fig/limits.json
python3 canon_tools/checks/sweep.py   ... --stack '{"pants":"unfastened","tube":"up"}' --channels hipFlex_R,kneeFlex_R
python3 canon_tools/checks/poke.py    ... --poses /tmp/fig/poses.json
python3 canon_tools/checks/combos.py  ... --stacks /tmp/fig/stacks.json [--full]
python3 canon_tools/checks/readiness.py ... --poses /tmp/fig/poses.json [--reduced]
```

## Inputs

**rig2.json**: W0a's format v1 (`canon_tools/SCHEMA.md`). Used: views (frame, bg, base, pArt), bones (pivot, parent, length, restLean), pieces (kind, bone, z, zSwitch, depth, restVisible, page, rect, frameRect, texScale, mesh v/uv/tri, skin bones/j/w, garment, state), garments (outfit, states, wornWith), variants, face, pages, bases.

**limits.json**: R0's table (`js/rig2/limits.json`: channels, derived, constraints, checks, levels, clothes). Channel names are read from it, never copied. Used per channel: `min`, `max`, `maxActive`, `min2d`/`max2d`, `art` (a view's `pArt` wins), `comfort`, `draw`, `carry2d`; and `levels`.

**Governor.** `--governor auto` (default) uses R0's own `limits.js` through node: the file beside limits.json, else the app's or the rig2 core snapshot's copy when the table is R0's. Every swept or library pose is a target held with EFFORT and stepped until it settles, so the checks see exactly what the governor allows: combined limits over derived quantities (straight-leg raise, overhead arm), the active caps and the 2D drawing caps. If the governor moves P_art itself, that is a failure (`governor/art_not_legal`).

**Check hooks.** R0's `checks` (armHip_L/R, thighs, balance, feetPlanted) are attached to the governor through `gov_r0.mjs`. With `--hooks auto`, until R2's skeleton exists, that is R0's planar stand-in `standin_body.mjs`, found beside limits.js or in the rig2 core tests; `--hooks path.mjs` takes any module exporting `standinChecks(gov)` or `checks(gov)`. Where a hook stops a target that is inside its range and the combined limits, the stop is its own kind, `governor/check_stop`, with the hooks that fail at the target. In a sweep it is a note: the sweep goes on from the pose the governor allows, and the joint's drawable range ends there. For a library pose it is a failure: that pose cannot be reached. Stops are never mixed with draw-order findings. `--governor lite` is a Python stand-in (box, 2D caps, plain `linear` constraints with `channels`/`a`/`b`) for tables without R0's governor.

**Drive map** (channel → how it moves the 2D skeleton). R0b's `drives` per body channel (`{bone, axis, signFront}`, one or a list; axis `inPlane`/`toward`, and synonyms) is used when the table has it. Without it, the drive is read from R0's names: the §2.14 bone by name (`elbowFlex_R` → `forearm_R`, `fingerPIP_ring_L` → `ring2_L`, `hipFlex_L` → `thigh_L`, `clavProt_R` → `clav_R`, `pelvisShift` → `pelvis`), the method by `draw` (R in-plane rotation, F toward the viewer; P, V and X move no bone here), and the whole-neck and whole-trunk channels split over their two bones by `levels` with R0's proportional rule (separate shares for + and −). Signs follow R0 `meta.signs` mapped to the front view; in-plane signs mirror between sides. Where the table declares drives, they are compared with the reading of the names, and every disagreement (bone, method or sign) is a failure, `drives/disagree`: the declared drive is used, and nothing is resolved quietly. `--drives` JSON `{"drives": {channel: [drive, ...]}}` overrides both. A drive is `{bone, mode, gain=1, sign=1, pos?, neg?, carry?}`; modes `rot`, `fore`, `depth` (mm), `tx`/`ty` (px). Every move is a delta from P_art, so P_art reproduces the art.

**Sweep range** of a channel: the governor's range in 2D (min to maxActive, inside min2d/max2d), cut to the 2D carry: R0b's `carry2dRange [lo, hi]` when present (a range that disagrees with its `carry2d` words is a failure, `drives/carry_disagree`); else, for F and P channels, R0's `carry2d` text read for its angles ("forward about 20°, back about 15°" → [−15, 20]; "about 45–50°" → 45), else ±60° for F (spec §4.5: carried while within 60° of the picture plane). Past the carry the spec draws variants or nothing (V, X), which these sweeps do not reach. Channels whose bones carry no piece still sweep (cheaply: unmoved pieces are not re-warped).

**Stacks** (combos.py):
```
{"stacks": [{"name": "nude", "garments": []},
            {"name": "open", "garments": [{"id": "jeans", "style": "unfastened"}, "belt"], "reference": "open.png"}],
 "sweep": {"reduced": true, "channels": ["..."]},      optional; default reduced, every moving channel
 "poses": "poses.json"}                                  optional; a path or an inline list
```
A garment is its id (style = its first state) or `{id, style}`; a style is one of the garment's `states`. Unknown garments or styles, a garment listed twice, or a broken `wornWith` fail that stack as `stack/invalid`. `reference` is optional: the rest composite of that stack must match it within 1 level.

**Poses**: `{"poses": [{"id": "armsUp", "values": {channel: value}}]}`. Each pose is reached in a straight line from P_art, so switches see a path.

**Settings** (`--settings`; the tolerances are tuned on the synthetic figure and get re-tuned on the first real test cut, lead 10 Dec): `depth_tol_mm` 15, `min_overlap_px` 6, `min_hole_px` 2, `joint_cover` 0.995, `joint_rmax` 40, `joint_rmin` 2, `poke_edge_px` 1, `poke_min_px` 3, `recomp_max` 1, `step_deg` 5, `steps_other` 12.

## How each check decides

- **Gap** (`joint/gap`). At rest, each joint (a bone with pieces on it and on its parent) gets the largest disc round its pivot that one side's paint covers alone: the paint past the joint. At every pose that disc, carried by the covering side's bone (so it rotates and foreshortens with it) and 1 px smaller for antialiasing, must stay ≥ 99.5% covered by the two sides together. A joint where neither side is painted past the pivot fails `joint/no_overlap` at rest and is then swept with the disc both sides cover together, so the gap that opens has a pose.
- **Tear** (`joint/tear`): a hole of ≥ 2 px inside the two sides' union within 3 disc radii of the pivot. **Separated**: the two sides fall into more than one piece. **Detached**: the whole body falls into more parts than at rest.
- **Draw order** (`zorder/wrong_order`). Wherever two pieces overlap and the upper one is visible over the lower one (≥ 6 px), each piece's depth is taken at that spot: its bone's depth along the bone (from the `fore` pitch and `restLean`) plus the piece's `depth`. A parent's toward-the-viewer turn tips a child by the child's component along the parent (a forearm under the upper arm tips fully; an arm hanging from the clavicle barely). If the lower one is nearer by more than 15 mm, the order is wrong. This catches a missing z-switch, a switch at the wrong angle, and a switch whose new z doesn't clear another piece. Depth is rest-relative: P_art is depth 0 plus each piece's `depth`.
- **Switches** (`switch/*`). For every z-switch and angle variant: hysteresis > 0, channel in the limits table, the firing angle (`at ± hysteresis`) inside the swept range (else `unreachable`), a band wider than 2 × hysteresis, and no toggling when the value dithers ±0.9 h round the threshold. In sweeps: at most one flip per direction for a switch (two for a band), and never two variants replacing the same piece at once. Semantics: SCHEMA §4 for z-switches; variants with a number `at` are on past `at + h` and off below `at − h`; a band `[lo, hi]` turns on strictly inside `(lo + h, hi − h)` and off outside `[lo − h, hi + h]` (the rule, lead 10 Dec; sent to R5 as a request), so adjacent bands hand over at the same angle each way with no gap and no overlap. `pose: true` variants stay off in sweeps.
- **Hidden parts** (`hidden/*`): every `hidden` piece (and any other `restVisible: false` piece that is not a variant or map) has paint, and the rest composite with it is identical to the one without it (each hidden piece taken out on its own), nude and with every garment on. Hidden paint must be fully covered at rest (lead, 10 Dec). A piece with W0a's optional `clip {stencil: name}` is drawn only inside that stencil and is counted after clipping. The stencil is the union of pieces marked `stencil: name` (masks, never paint) and of `face.stencils[name]` polygons `{bone, points}`. With neither (the mouth closed) it is empty, so the mouth interior shows 0 px, with a note that the stencil is undefined. This is supported behind a presence check until W0a's field is merged. A variant switched on at P_art but marked `restVisible: false` also fails.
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
| 5 landmarks | at stage `final`: a required face block, or a landmark of `landmarks_required.json` (by its verbatim §2.2 name, or its own SCHEMA block where it has one) missing; any landmark value not finite points inside the frame. At stage `test`, missing ones are notes. |
| 6 atlas budget | W0a's `atlas2.budget` for every garment worn, and per outfit: caps 64 MB RGBA / 16 MB ETC2 (`--budget-rgba-mb`, `--budget-etc2-mb`). |

## The synthetic figure

420 × 760 frame, 0.4 px/mm. The 53 body bones of SCHEMA §2 (pieces on 21 of them), 28 pieces on 3 pages (body, and one outfit page per garment): pelvis, two torso pieces and two garment pieces on one frame-aligned 8 px lattice with two-bone blends at the trunk joints; rigid capsule limbs painted past every pivot; clavicle caps that stay on the chest through a full shrug; two hidden armpits under the upper arms; palm-state variants (edge-on, palm forward on `forearmSup_R`) replacing his right hand; z-switches for the arm going behind the body (`shoulderFlex`, `clavProt`, `trunkFlex`; upper arm over forearm over hand), the hand going back with the wrist (`wristFlex`), thighs, shins, feet and pants legs lifting (`hipFlex`: over the pelvis and the other leg), and his left thigh going back behind his right. Garments: `tube` (states `down`, `up`) and `pants` (`fastened`, `unfastened` with a V cut at the waist; a rip window in the right thigh). It is checked with R0's table and governor: 66 channels sweep (every R0 body channel whose bone is in the rig).

Faults (`--fault`): `pose_through_hip` (a library pose drives his right hand into his hip: the drawing stays fine because the governor stops it, so only the armHip_R hook can catch it), `gap_elbow` (flat ends at the elbow, no paint past it), `tear_elbow` (two forearm cells missing), `hidden_visible` (armpits stick out from under the arms), `missing_hidden` (an armpit with no paint), `no_zswitch` (his right arm never goes behind the body), `unreachable_switch` (a thigh switch past the 2D carry), `narrow_band` (a palm band narrower than its hysteresis), `poke_tube` (the tube skinned to the wrong bone), `sink_pants` (his right pants leg doesn't follow the thigh's switch), `recomp_uv` (a 1 px uv shift), `atlas_budget` (6 extra pages loaded always). All 13 rigs pass `validate_rig2.py`: the faults are ones only the sweeps and renders see.

Building the good figure was itself a test of the checks: the first versions failed for real reasons (linear-blend elbows collapse at 120°; shins drawn over thighs at a knee bend; a garment on a different lattice from the skin under it pokes at a side bend; a foot needs to come over the shin when the leg lifts; with R0's ranges, a 40° shrug lifts a small shoulder cap off the chest, and arching back, pulling the shoulders back or bending the wrist puts the hand behind the hip). Each was fixed in the figure, not by loosening a check.

## Test counts

61 tests in 6 modules (`run_tests.sh`; about 10 minutes here, most of it full sweeps of 66 channels through R0's governor): pose 19 (lite governor, switches, kinematics; R0 names to bones, `levels` splits, `carry2d`; R0's governor settling straight-leg and overhead limits; declared drives agreeing with the names today and a disagreement reported, not resolved; check hooks attached and stopping a hand at the hip), render 7, sweep 13 (also: governor stops as their own kind; hidden paint clipped by a closed stencil), poke 9 (also: a library pose only the hooks catch), combos 7, readiness 7 (also: the landmark names are §2.2's R and E rows verbatim). All 13 synthetic rigs pass W0a's validator with R0's names.

Cross-check: on W0a's own synthetic cut (`pipeline.py synth`: quadtree meshes, a 2× face page) the renderer reproduces their rest composite (item 1 PASS).

## Deviations and choices

1. **CPU renders, not a browser.** §4.10.3 says a browser test sweeps each joint. These sweeps draw the same meshes, weights and z on the CPU (Python), so they run in CI and report pixels and poses. R5's WebGL path should match these reports; a browser harness can replay the same pose lists. No JS was needed here: nothing in this set runs in the app.
2. **Governor.** R0's governor settles each target pose (speed and group steps run, but only the settled pose is checked). `check` hooks (collisions, balance, planted feet) are R0's to attach; they are not attached here, so arms passing through hips are reported by draw order, not stopped. Sweeps run with EFFORT on every channel (the full range).
3. **Depth.** Bone depth comes from the `fore` pitch and `restLean`; there is no 3D twist. Thick parts need their piece `depth` (mm) set in the cut, or the 15 mm tolerance does the work.
4. **Joint disc** is measured on the art, not read from `overlaps[].pastPx`, so it also works where pastPx is missing or stale.
5. **Maps** are not drawn (opacity 0 at rest; their drive is W0a's formula, R5's to draw).

## For the cut work order

What building the synthetic figure on R0's real ranges showed a cut will need too (pass to the canon lane):

1. **Arm behind the body when the back arches** (`trunkFlex` below about −1°, hysteresis 0.5): upper arm, forearm and hand drop behind the pelvis, thighs and torso, with the upper arm over the forearm over the hand.
2. **Arm behind the body when the shoulders pull back** (`clavProt` below about −1.5°, hysteresis 0.5): the same three pieces; the shoulder cap goes behind the chest but stays over the arm.
3. **Arm behind the body when the arm goes back** (`shoulderFlex` below about −0.5°, hysteresis 0.5): the same order. A hand hanging at the hip is about 450 mm from the shoulder, so a few degrees put it 15 mm behind the hip, and the switch angles are small.
4. **Hand behind the hip when the wrist bends toward the palm** (`wristFlex` past the art's 5° by about 6°): the hand goes under the hip, thigh and forearm. The back of the hand faces the viewer, so the fingers go back.
5. **Clavicle cap through a 40° shrug** (`clavElev` to 40°): a cap painted only round the shoulder lifts off the chest. Paint it from the sternoclavicular pivot out to the shoulder, so it stays joined to the chest through the full shrug.
6. Also found on the way, and already in the figure: thighs, shins, feet and pants legs go over the pelvis and the other leg once the hip lifts (`hipFlex` past about 7°; the foot past about 13°); his left thigh goes behind his right when it goes back; shins go under thighs at a knee bend; garment meshes need the same lattice and weights as the skin under them, or they poke at a side bend.

The angles are for the synthetic figure's proportions (0.4 px/mm). The cut sets its own from its pivots and depths, and the sweep will say if they are off.

## Lead answers (10 Dec), and what is still open

- Drives and carry: R0b adds `drives` and `carry2dRange`. Both are read when present, today's inference is the fallback, and disagreements are reported (done).
- Hidden paint is fully covered at rest; the mouth interior is clipped by the mouth stencil (done, behind a presence check).
- Landmark names: verbatim from §2.2; `landmarks_required.json` is the single source (done).
- Variant band rule: as above, sent to R5 as a request.
- Tolerances: settings with the synthetic defaults, to be tuned on the first real test cut, run locally.
- Check hooks: attached (done). Until R2's skeleton exists they are R0's planar stand-in, which knows nothing of the rig's pieces; swap in R2's module with `--hooks` when it lands.

Still open:
1. **Speed on the real cut.** About 25–45 ms per frame here for 28 pieces on 420 × 760. The front cut (about 2000 × 2900, 150+ pieces) will be slower; `--reduced`, `--channels` and `step_deg` bound it.
2. **The stencil format** is my reading (mask pieces with `stencil: name`, or `face.stencils[name]` polygons). If W0a's `clip` lands with a different way to define the stencil, `stencil_mask()` in `ck_render.py` is the one place to change.
3. **The `drives` axis vocabulary** is a guess until R0b lands. `inPlane`/`toward` and synonyms are accepted; an unknown axis is reported.
