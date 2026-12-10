# W0b notes: rig2 sweeps and checks

Branch `work/canon-W0b`, from `work/canon-tools` (65cafb6). It merges `work/canon-W0a` at 261e251 (the verified fix round, which carries `work/canon-tools` 98398ed and the rig2 core snapshot). The checks run against W0a's format, validator and atlas budget, and against R0's own limits table, governor and check hooks. Code only: the tests use made-up figures of ellipses and capsules (`synth.py`); no image of a person is used or added, and there are no keys.

Run everything: `sh canon_tools/checks/run_tests.sh` (python3 with numpy, scipy and Pillow, which it installs if missing; Node 22 for R0's governor).

## What is built

| File | What |
|---|---|
| `sweep.py` | **1. Joint sweep.** Every channel that moves a bone or drives a z-switch or variant goes art → max → min → art through its full 2D range, plus every switch's firing point ± 0.5 in both directions of travel. At every step the rig is rendered and checked for gaps, tears, the body coming apart, draw order against depth, switch flicker, two variants on at once, and channels that fall short of their range. Hidden parts are checked at rest. Every failure carries its pose. |
| `poke.py` | **2. Outfit poke-through.** Every garment state alone, all garments together, and each other state with the rest, across the sweep and the pose library: no skin through and no garment sinking. |
| `combos.py` | **3. Combination harness, v1 wardrobe rules only.** A JSON list of wardrobe stacks. The v2 combination test (WARDROBE_V2) is its own package, W0c. |
| `readiness.py` | **4. The §4.10 runner.** The run's mode, then items 0–6, with PASS/FAIL per line (below). |
| `synth.py` | **5. Synthetic test figure.** Schema-true rig2.json v1 under W0a 261e251 (pages in `pages/`, the base in `bases/`, ids `skin.<part>` and `<garment>.<part>`), with R0's limits.json, limits.js and check-hook stand-in beside it, a pose library and a stack list. 17 injectable faults. |
| `ck_rig.py` | Loads rig2.json, pages, limits.json and the drive map. The one place a format change is fixed. |
| `ck_pose.py` | R0's governor through node (`R0Governor`), the lite stand-in, 2D forward kinematics with depth, z-switch (`when` too) and variant state machines. |
| `gov_r0.mjs` | Bridge to R0's `js/rig2/limits.js`: each target is held with EFFORT and stepped until it settles (or reported `notSettled`). It can attach R0's check hooks. |
| `ck_render.py` | CPU renderer: skinned triangle meshes, painter's order by z, 8-bit GPU-style blend, per-pixel top-piece label, extra channels carried through the warp, W0a's face stencils. Pieces that did not move are not re-warped. |
| `ck_checks.py` | The checks and their settings. |
| `ck_sweep.py` | Sweep paths, firing points, coupled re-sweeps, the per-frame loop, and library poses. |
| `ck_cli.py` | Arguments, report JSON, summary, exit code. |
| `landmarks_required.json` | **The single source of the face landmark names** rig2.json must carry: §2.2's R and E rows, verbatim. A test re-reads §2.2 and compares. The cut writer uses these names. |

Every CLI takes `--rig --limits [--drives] [--governor auto|lite|limits.js] [--hooks auto|none|hooks.mjs] [--view front] [--settings S.json] [--out report.json] [--quiet]`. It prints a summary, writes the full report with `--out` (including the governor's path and md5), and exits 1 on any failure. Notes (`level: info`) never fail a run.

```
python3 canon_tools/checks/synth.py /tmp/fig                         # a test figure
python3 canon_tools/checks/sweep.py   --rig /tmp/fig/rig2.json --limits /tmp/fig/limits.json
python3 canon_tools/checks/sweep.py   ... --stack '{"pants":"unfastened","tube":"up"}' --channels hipFlex_R,kneeFlex_R
python3 canon_tools/checks/poke.py    ... --poses /tmp/fig/poses.json
python3 canon_tools/checks/combos.py  ... --stacks /tmp/fig/stacks.json [--refs DIR] [--full]
python3 canon_tools/checks/readiness.py ... --poses /tmp/fig/poses.json
```

## Inputs

**rig2.json**: W0a's format v1 at 261e251 (`canon_tools/SCHEMA.md`). Nothing assumes a piece's id is its bone's: the bone is the piece's `bone` and `skin.bones`.

**limits.json**: R0's table (channels, derived, constraints, checks, levels). Channel names are read from it, never copied.

**Two governors.** `--governor auto` (default) uses R0's own `limits.js` through node. It looks first for the app's copy (`app/js/rig2/limits.js`, when the table is R0's), then the one beside the table, then the rig2 core snapshot's. The path and md5 go in the report.
- The **paint governor** has no check hooks. The joint, draw-order and poke sweeps and the library poses run on it, because they test paint, not balance.
- The **reach governor** has R0's check hooks (`--hooks auto`: R0's planar stand-in `standin_body.mjs` until R2's skeleton exists; `--hooks path.mjs` takes any module exporting `standinChecks(gov)` or `checks(gov)`). It only reports where a hook would stop a joint: `governor/check_stop`, a note (reachability).
- If the governor moves P_art itself, that is a failure (`governor/art_not_legal`).
- A target that does not settle in 200 s of steps is `governor/not_settled`: a failure at stage final, a note at stage test.
- `--governor lite` is a Python stand-in (box, 2D caps, plain `linear` constraints) for tables without R0's governor. At stage final, `auto` falling back to lite is a failure.

**Unreached channels.** A channel whose applied range falls short of its 2D sweep range by more than one step fails `sweep/unreached`. The exception is a coupled sweep that reaches it: the channel is swept again with its partner at the relieving value, taken from the yielding constraint's own derived terms (linear terms, and hinges of channels). On the synthetic figure that is `shoulderAbd` to 175° with `shoulderRot` +30.5. Coupled sweeps are rendered and checked like any other (`sweep/coupled` note).

**Library poses** (`{"poses": [{"id", "values": {...}, "variants": [pose variant ids]?}]}`) are reached from P_art in a straight line on the paint governor. Every library pose must be legal: ANY clamp of one of its values fails `governor/library_clamp`, whatever the reason. A pose may turn pose variants on (`pose: true`: chosen by a pose, never by an angle).

**Drive map** (channel → how it moves the 2D skeleton):
- R0b's `drives` per body channel (`{bone, axis, signFront}`, one or a list; axis `inPlane`/`toward` and synonyms) is used when the table has it.
- Without it, the drive is read from R0's names: the §2.14 bone by name; the method by `draw` (R in-plane rotation, F toward the viewer; P, V and X move no bone); the whole-neck and whole-trunk channels split by `levels` with R0's proportional rule.
- Where the table declares drives, they are compared with the reading of the names on bone, method, sign, gain and the +/− split. All disagreements go in one summary finding, `drive/disagree` (a failure). The declared drive is used, and nothing is resolved quietly.
- A declared drive with an axis or bone this reader does not know is refused: that channel gets no drive and is not swept on an inferred one.
- `drive/missing` is one finding listing every body channel (draw R/F, in the groups R0's names map to bones) that has no declared drive and no inferred drive or explicit sign. Today: `fingerSpread_L/R` and `thumbCMCAbd_L/R`. It fails at stage final and is a note at stage test.
- When R0b's `drives` and `carry2dRange` land, the plan is to delete `_R0_BONE`, the sign tables and the carry-text parser, and fail on any body channel that lacks them.

**Sweep range**: the governor's 2D range (min to maxActive, inside min2d/max2d), cut to the carry:
- R0b's `carry2dRange [lo, hi]` when present.
- Else the sides R0's `carry2d` words state. "forward about 20°, back about 15°" gives [−15, 20]. "about 45–50°" gives a high side of 45 (its low end); the low side stays at the range's own. Nothing is invented for a side the words do not state.
- A `carry2dRange` that disagrees with a side its words state is one summary finding, `drive/carry_disagree`.

**Stacks** (combos.py):
- Format: `{"stacks": [{"name", "garments": [id | {id, style}], "reference"?}], "sweep"?: {"reduced", "channels"}, "poses"?}`.
- `reference` resolves only inside the stack list's folder, or `--refs DIR`; absolute paths and paths leaving it are refused (`stack/invalid`).
- The report says "v1 wardrobe rules only; the v2 combination test is W0c".

**Settings** (`--settings`). Lengths are mm on his body, × the rig's `scales.bodyPxPerMm` (0.4 on the synthetic figure, 1.5 on the front master). A patch threshold in px is its length in px. The report prints both mm and px. The defaults are tuned on the synthetic figure; tune them on the first real test cut.

| Setting | Default |
|---|---|
| `depth_tol_mm` | 15 |
| `min_overlap_mm` | 15 |
| `min_hole_mm` | 5 |
| `joint_cover` | 0.995 |
| `joint_rmax_mm` | 100 |
| `joint_rmin_mm` | 5 |
| `poke_edge_mm` | 2.5 |
| `poke_min_mm` | 7.5 |
| `recomp_max` | 1 level |
| `step_deg` | 5 |
| `steps_other` | 12 |
| `min_hysteresis_deg` | 2.0 |
| `dither_deg` | 1.0 |

## How each check decides

- **Gap** (`joint/gap`). At rest, each joint (a bone with pieces on it and on its parent) gets the largest disc round its pivot that one side's paint covers alone: the paint past the joint. At every pose that disc must stay ≥ 99.5% covered by the two sides together. The disc is carried by the covering side's bone and is 1 px smaller for antialiasing. A joint where neither side is painted past the pivot fails `joint/no_overlap` at rest, and is swept with the disc both sides cover together, so the opening gap gets a pose.
- **Tear** (`joint/tear`): a hole inside the two sides' union near the pivot. **Separated**: the two sides fall apart. **Detached**: the body falls into more parts than at rest.
- **Draw order** (`zorder/wrong_order`). Wherever two pieces overlap visibly, each piece's depth is taken at that spot: its bone's depth along the bone plus the piece's `depth`. If the lower piece is nearer by more than 15 mm, the order is wrong. This catches a missing z-switch, a switch at the wrong angle, and a switch whose new z doesn't clear another piece. A parent's toward-the-viewer turn tips a child by the child's component along the parent.
- **Switches** (`switch/*`):
  - **Rules:** hysteresis > 0, and ≥ `min_hysteresis_deg` (`switch/hysteresis_small`); the channel is in the table; the firing angle is inside the swept range (`switch/unreachable`); a band is wider than 2h.
  - **Dither:** the channel is dithered ±`dither_deg` about every firing point, from either side, for 20 cycles (idle sway and tremor, ART §5.13). Any toggle beyond the one crossing fails `switch/flicker`.
  - **In sweeps:** at most one flip per direction for a switch (two for a band), and never two variants replacing the same piece at once (`switch/double_variant`).
  - **Semantics:** SCHEMA §4. A z-switch starts at the base z unless the start value is already past its firing point. `when` conditions are evaluated with W0a's `formula.py`; with only `when` the switch follows it at once, and with both, both must hold. Variants with a number `at` are on past `at + h` and off below `at − h`. A band turns on strictly inside `(lo + h, hi − h)` and off outside `[lo − h, hi + h]` (the rule; sent to R5 as a request).
- **Hidden parts** (`hidden/*`): every hidden piece has paint, and the rest composite with it is identical to the one without it (each hidden piece on its own), nude and with every garment on. Hidden paint must be fully covered at rest.
- **Stencils** (W0a 261e251): a piece with `clip {stencil: eye_L | eye_R | mouth, invert}` is drawn only inside the region between the two splines `face.stencils[name] = {upper, lower}` names (outside it with `invert`).
  - Spline names bind as SCHEMA §4 (`lidUpper_R` → `lidSplines.R.upper`, `lipUpperInner` → `lipColumns.upperInner`).
  - Each spline is carried by the bone of the piece bound to it (`spline`), else by the head.
  - Hidden pixels are counted after clipping. With the lips closed the mouth interior shows 0 px.
  - A clipped piece whose stencil is undefined fails `hidden/stencil_undefined`; it is never treated as closed.
- **Poke-through** (`poke/skin_through`): the skin each garment fully covers at rest (eroded by `poke_edge_mm`) must stay covered at every pose. Rip windows are holes in the garment's alpha, so they never count. Hidden pieces are exempt.
- **Garment sinks** (`poke/garment_sinks`): skin a garment lay over at rest is drawn over it and visible, without being clearly nearer.
- **Recomposite / art match**: at P_art the skinned render equals the straight paste of every piece (clipped the same way), within 1 level with 0 px off by 2+. With a reference picture, the same bar against it. Pivots match within 1 px.

## The readiness lines

At stage final nothing fails open. The mode line prints stage, reduced or full, step, governor, limits.js path and md5, and hooks.

| Line | What fails it |
|---|---|
| mode | at stage final: `--reduced`, `--skip-file`, or governor `auto` falling back to lite. Notes at stage test. |
| 0 file | any `validate_rig2.py` finding, with R0's names (E_CHANNEL). At stage final, the validator missing. |
| 1 art match | recomposite or base mismatch; a pivot off by more than 1 px. At stage final, the base file missing. |
| 2 hidden parts | missing paint, a hidden part showing at rest (nude or dressed), an undefined stencil. |
| 3 joint sweep | any sweep failure, nude, plus the drive findings. |
| 4 outfits | a garment on an unknown bone; and every non-note finding of the dressed sweeps and library poses for each outfit (`canon`, `temp`) in its default and other states: draw order, joints, switches, hidden parts, poke-through, library clamps. |
| 5 landmarks | at stage final, a required face block, or a landmark of `landmarks_required.json` (by its verbatim §2.2 name, or its own SCHEMA block where it has one), missing. Any landmark that is not finite points inside the frame. |
| 6 atlas budget | `atlas2.budget`'s own caps (96 MB RGBA / 24 MB ETC2) unless `--budget-*` is given; per outfit and with every garment. At stage final, atlas2 missing. |

Full readiness (not reduced) on the good synthetic figure takes about 6 minutes here: 2,696 nude frames plus 8,088 dressed frames, with the library poses.

## The synthetic figure

420 × 760 frame, 0.4 px/mm. It has the 53 body bones and 30 pieces on 3 pages:
- pelvis, two torso pieces and two garment pieces on one frame-aligned 8 px lattice, with two-bone blends at the trunk joints;
- rigid capsule limbs painted past every pivot, and clavicle caps that stay on the chest through a full shrug;
- two hidden armpits, and a hidden mouth interior over the head, clipped to the mouth stencil (closed lips);
- palm-state variants on `forearmSup_R`, and a fist pose variant;
- z-switches, all with h = 2° (h 3° for the feet).

Garments: `tube` (`down`, `up`) and `pants` (`fastened`, `unfastened` with a V cut; a rip window in the right thigh). R0's table and governor drive it: 66 channels plus 2 coupled sweeps.

The library: armsUp (with the outward rotation overhead needs), handsBack, kneeLift_L, contrapposto (pelvis drop, hipAbd_R 4, weight shifted to his right foot), shrugPalms (with clavicle elevation), and fist_R (the pose variant). Every pose is legal under the governor.

Faults (`--fault`):
- `gap_elbow`: flat ends at the elbow.
- `late_gap`: a bent-arm variant past about 103° of elbow flexion, not painted past the elbow. R0's armHip hook stops the elbow at 88.9°, so only a hookless sweep finds it.
- `tear_elbow`: forearm cells missing.
- `hidden_visible`, `missing_hidden`.
- `no_zswitch`: his right arm never goes behind the body.
- `late_switch`: switches at the wrong angle.
- `unreachable_switch`.
- `narrow_band`.
- `double_variant`: overlapping palm bands.
- `tiny_hysteresis`: h 0.01.
- `poke_tube`: the tube on the wrong bone.
- `sink_pants`: a pants leg that doesn't follow its thigh.
- `library_clamp`: a library pose past the governor.
- `library_only`: the fist pose variant off the wrist; only a library pose shows it.
- `recomp_uv`.
- `atlas_budget`.

All 18 rigs (good and faults) pass `validate_rig2.py` with R0's names.

## Test counts

76 tests in 6 modules: pose 22, render 7, sweep 18, poke 12, combos 7, readiness 10. Every test runs at default settings (step 5°), and the suite passes twice on the merged tree. Readiness keeps one full (not reduced) run of the good figure.

Each of the independent checker's faults has its own test at default settings:
- the missing z-switch;
- a switch at the wrong angle;
- a double variant;
- a hidden part at rest;
- pants sinking;
- a library-only defect;
- a late gap past the hook stop;
- flicker at h 0.01.

There are also tests for a library clamp, an unreached channel (a combined limit with no partner) and an undefined stencil.

## For the cut work order

What building the synthetic figure on R0's real ranges showed a cut will need too (passed to the canon lane). The angles are for the synthetic proportions (0.4 px/mm) with the 2° hysteresis floor. The cut sets its own from its pivots and depths, and the sweep says if they are off.

1. **Arm behind the body when the back arches** (`trunkFlex`, firing at −1.5°: at 0.5, h 2, below): upper arm, forearm and hand drop behind the pelvis, thighs and torso, with the upper arm over the forearm over the hand.
2. **Arm behind the body when the shoulders pull back** (`clavProt`, firing at −1.5°): the same three pieces. The shoulder cap goes behind the chest but stays over the arm.
3. **Arm behind the body when the arm goes back** (`shoulderFlex`, firing at −1.5°): the same order. A hand hanging at the hip is about 450 mm from the shoulder, so 2° puts it 15 mm back.
4. **Hand behind the hip when the wrist bends toward the palm** (`wristFlex`, firing 4° past the art's 5°): the back of the hand faces the viewer, so the fingers go back.
5. **Clavicle cap through a 40° shrug**: paint it from the sternoclavicular pivot out to the shoulder, so it stays joined to the chest.
6. **Legs lifting** (`hipFlex`, centred on 0 with h 2, firing at ±2°): thighs, shins and pants legs go over the pelvis and the other leg; his left thigh goes behind his right when it goes back. The feet come over the shins past about 13°. Shins go under thighs at a knee bend.
7. Garment meshes need the same lattice and weights as the skin under them, or they poke at a side bend.

## Still open

1. **Speed on the real cut.** About 25–45 ms per frame here for 30 pieces on 420 × 760. The front cut (about 2000 × 2900, 150+ pieces) will be slower; `--channels` bounds a run, and `--reduced` is for quick looks (a failure at stage final).
2. **R0b's axis vocabulary** (inPlane/toward and synonyms accepted today).
3. **W0a's next round** (band guard, crop, landmark forms xy | xy[] | {L, R}): not merged until the lead says. The synthetic face keeps single-point landmarks; the multi-point forms are tested in memory, not through the schema, until then.
4. **The check hooks** are R0's planar stand-in until R2's skeleton exists.
