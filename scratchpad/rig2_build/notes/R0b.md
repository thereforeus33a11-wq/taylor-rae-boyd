# R0b: the body-life additions to the limits table

R0b builds on the passed R0. It adds his visible body states and body condition to the limits table (BODY_LIFE_SPEC
§5.1, §5.2, the §2 rows that name softDepth, and §8.4's R0 row; DECISIONS FG). It also adds the fields the canon tools
asked for (W0b open points 1–2, DECISIONS FI).

Everything is an addition. No channel, bone, key, constraint, check, level or clothes entry of R0 is renamed, moved or
removed. Every R0 test file is unchanged and still runs.

## What is built

| File | New or changed | What it holds |
|---|---|---|
| `tools/rig2/make_limits_r0b.mjs` | new | `addR0b(table)`: the drives fields, the carry2d ranges, the soft lists on the checks, the bones and soft-region lists, the body-life rows, and the meta notes. It also exports `DRIVES_VOCABULARY`, `axisSigns`, `mirrorSign`, `isBodyChannel` and `bodyBones` for the tests. |
| `tools/rig2/make_limits.mjs` | 2 lines added | The import, and `return addR0b({...})` in place of the plain return. Nothing else changed. |
| `js/rig2/limits.json` | regenerated | R0's table plus R0b's additions. R0's table test still pins it byte for byte to the generator. |
| `js/rig2/limits.js` | additive | The MINOR flag and its hold, the opt-in body-life rows, and softDepth for the checks. |
| `tests/unit/rig2/r0b_table.test.mjs` | new, 11 tests | The table: additions only, the names listed here, the spec rows, drives, carry2dRange and the soft regions. |
| `tests/unit/rig2/r0b_governor.test.mjs` | new, 9 tests | The governor: property runs from new seeds, the per-day caps over 30,000 frames, MINOR, softDepth, R0 bit for bit, determinism. |
| `tests/unit/rig2/r0b.browser.mjs` | new, 1 test | Body life, MINOR and softDepth in Chromium give the same bits as in node. |
| `tests/unit/rig2/lib/r0b_specs.mjs` | new | Reads the spec rows for the tests. Spec folder: `RIG2_SPEC_DIR`, default `../rig2`. |
| `tests/unit/rig2/lib/r0_frozen/limits.json` | new fixture | Copy of the passed R0 table, taken before any change. |
| `tests/unit/rig2/lib/r0_frozen/limits.mjs` | new fixture | Copy of the passed R0 governor, taken before any change. |
| `tests/unit/rig2/lib/canon_98398ed_names.json` | new fixture | Every name in the canon tools' snapshot 98398ed: top-level keys, meta, channels, channel keys, derived, constraints, checks, levels and clothes. |

`tests/run_rig2.sh` already picks up new test files by glob, so it was not edited.

### The body-life rows (opt-in)

The new rows live in a new top-level section, `bodyLife`. Its key `channels` holds 61 rows. A second key, `events`,
lists the one-off events that are not channels. A third key, `what`, says in plain words what the section is.

The rows join the governor only when it is made with `createGovernor(table, { bodyLife: true })`, or the same option
on `compileLimits`. They are added after R0's channels, so every R0 index, frame and log entry stays the same. A
governor made the R0 way does not have them: `index('tumesce')` is −1.

Every row has a unit of `layer`, a range, a rest value, a rise cap `vUp` (1/rise time) and a fall cap `vDown`
(1/fall time). Every row also has `src` entries naming the spec section, the row and the numbers it was taken from.
The rows by kind:

| Kind | Rows | Range, rest | Rise / fall (full range) | Spec |
|---|---|---|---|---|
| sweat, by zone | `sweatBody_chest`, `sweatBody_belly`, `sweatBody_back`, `sweatBody_neck`, `sweatBody_armpits`, `sweatBody_upperLip`, `sweatBody_forehead` | 0–1, rest 0 | 30 s / 180 s | BL §5.1 sweat |
| flush | `flushBody`, `flushBodySpread` | 0–1, rest 0 | 15 s / 120 s | BL §5.1 flush |
| goosebumps | `pilo` | 0–1, rest 0 | 3 s / 10 s | BL §5.1 |
| nipple state | `nipple_L`, `nipple_R` | 0–1, rest 0, MINOR rest | 8 s / 120 s | BL §5.1, §1.5 |
| genital state | `tumesce` | 0–1, rest 0, MINOR rest | 20 s / 120 s; half the range falls in 60 s | BL §5.1, §1.5 |
| genital state | `scrotTight` | 0–1, rest 0, MINOR rest | 1 s / 60 s | BL §5.1, §1.5 |
| genital state | `coldShrink` | 0–1, rest 0, MINOR rest | 60 s / 120 s | BL §5.1, §1.5 |
| skin tint | `tintWarm`, `tintCold` | 0–1, rest 0 | 60 s / 120 s | BL §5.1 tint |
| tension | `tense_abs`, `tense_pecs`, `tense_glutes_L`, `tense_glutes_R`, `tense_quads_L`, `tense_quads_R`, `tense_hams_L`, `tense_hams_R`, `tense_calves_L`, `tense_calves_R`, `tense_arm_L`, `tense_arm_R` | 0–1, rest 0 | 0.06 s / 0.5 s | BL §5.1, §2.5 |
| shiver | `shiver` | 0–1, rest 0 | 60 s / 30 s | BL §5.1 shiver |
| tremor | `tremor_arm_L`, `tremor_arm_R` | 0–1, rest 0 | 10 s / 1 s | BL §5.1 tremor |
| whole-body fat | `condFat` | −1 to 1, rest 0 | per day: up 0.0107, down 0.0134 | BL §5.2, AGING §15.5.5–15.5.9, FG |
| fat by depot | `condFat_belly`, `condFat_chest_L`, `condFat_chest_R`, `condFat_hip_L`, `condFat_hip_R`, `condFat_thigh_L`, `condFat_thigh_R`, `condFat_uarm_L`, `condFat_uarm_R`, `condFat_calf_L`, `condFat_calf_R`, `condFat_cheek_L`, `condFat_cheek_R`, `condFat_seat_L`, `condFat_seat_R` | −1 to 1, rest 0 | per day: up 0.0214, down 0.0268 | same |
| whole-body muscle | `condMuscle` | 0–1, rest 0.2 | per day: 0.00286 both ways | same |
| muscle by group | `condMuscle_pecs`, `condMuscle_arm_L`, `condMuscle_arm_R`, `condMuscle_abs`, `condMuscle_glute_L`, `condMuscle_glute_R`, `condMuscle_quad_L`, `condMuscle_quad_R`, `condMuscle_ham_L`, `condMuscle_ham_R`, `condMuscle_calf_L`, `condMuscle_calf_R` | 0–1, rest 0.2 | per day: 0.00286 both ways | same |

Fields that only body-life rows have:
- `minor`: `'rest'` on the five rows held under MINOR.
- `ratePerDay` {up, down}: on the condition rows. `vUp` and `vDown` are these divided by 86,400.
- `measure`: on the condition rows. It says what one unit means (fat: 8 kg below canon and 12 kg above; muscle: the share of the build).
- `params`: on `shiver`, its beat rate.

The other keys on these rows (`group`, `pair`, `side`, `uni`, `draw`, `name`, `conf`, `note`, `speedNote` and the rest)
are R0's own row keys, with R0's meanings.

The events in `bodyLife.events` are `sweatDrop`, `climax`, `fluid`, `blanch` and `pressureRedness`. They are one-off
happenings with their own timing in the spec, not values held frame to frame. The driver fires them and the governor
does not cap them.

### The condition rows are two-way

None of the condition rows is forwardOnly. Fat and muscle go both ways. The aging and health lane sets their targets
later; until then they sit at rest. The per-day caps are guards, not the rates he changes at:
- They are never lower than AGING §15's rates (+0.5 / −0.75 kg a week, muscle ≤ 0.018 a week) or FG's interim caps.
- Fat: the larger of the kg-a-week caps (0.6 interim, 0.5 gain, 0.75 loss), over 7 days. It is turned into units at 1/8 of a unit per kg (one unit is 8 kg below canon and 12 kg above, and 1/8 is the larger of 1/8 and 1/12), so no side is ever held below its kg cap. The guard is looser than the real rate above canon: there one unit is 12 kg, so it allows about 0.9 kg a week of gain and 1.125 kg a week of loss. That is allowed, because AGING §15.5.9 calls these caps a catch-up guard only; below canon the guard is exactly the kg cap (see lead item on headroom).
- Each depot's cap is twice the whole-body cap. AGING §15.5.7 lets a depot move about 0.1 px a day while the whole body moves about 0.05.
- Muscle: 0.02 a week each way.

At page load the governor's start takes any legal value, as R0's start does (AGING §6.1). No catch-up waits on these
caps.

### MINOR (flag 32)

`FLAG.MINOR` is 32. The controller stamps it on every channel while a minor is present (BODY_LIFE §1.5). On a row
marked `minor: 'rest'` (whose rest is its minimum), MINOR caps the top of the frame's gate at the row's current value.
So the row can fall at its own fall cap along its driver's curve, but it can never rise.

A rise that is asked for is refused and logged with the new reason `minor` (REASONS index 16, appended after R0's 16
reasons). `gateOf` gives the same answer, and the debug frame check throws if a row rises under MINOR. Rows without
the mark (sweat, flush, goosebumps, tension, shiver, tremor, tint and condition) are not touched. `minorRest(i)` on
the governor says whether row i is held.

A reset (`reset(values)`, `reset('art')`, `reset('rest')`) cannot get round the hold. While the last frame's flags
carried MINOR on a held row, a reset never sets that row above where it is now: a lift asked for is refused and logged
`minor`, the same way a reset never takes a forward-only row below its value. A reset may still bring a held row down,
and once a frame without MINOR has run, a reset takes the record again. The guard sits in the start's clamp, in its
fall-back poses, and as a last check before the values are written. The first page-load start has no frame yet, so it
takes the record as it is (the record follows its own fall, §1.5).

### softDepth

Option: `createGovernor(table, { softDepth(region, at) })`. The physics lane's flesh says how many mm it gives at a
point (BODY_LIFE §2.8). Without the option it is 0 everywhere, and nothing changes.

Each collision check now gets a third argument: `fn(V, index, soft)`. `soft(region, at)` answers:
- 0 for any region not in that check's own `soft.regions` list. A hand on his hip never sinks into his cheek.
- Otherwise the injected value, made finite and kept in [0, the region's `dentCapMm`]. A throw, NaN, a non-number or a negative value counts as 0. A value above the cap is held at the cap.

Each value that had to be mended is counted in `softMended`. `softDepth(region, at)` on the governor gives the same
clamped value. R0's checks take two arguments and ignore the third, so their results do not change.

The soft lists on R0's checks:

| Check | Regions |
|---|---|
| `armHip_L` | hip_L, thigh_L, belly, uarm_L |
| `armHip_R` | the mirror |
| `thighs` | thigh_L, thigh_R |

The 16 regions are in a new top-level list, `softRegions`. Each entry has these keys:
- `id`
- `bones`: the bones it rides
- `h0Mm`: its tissue depth range, from BL §2.2
- `dentCapMm`: 0.6 × the thin end of that depth (BL §2.4: "Hard cap: dent ≤ 0.6 h")
- `dentCapSrc`: where the cap's rule comes from (BL §2.4's hard-cap line, and the rule `0.6 × the thin end of h0Mm`)
- `src`
- `note`

| Region | h0Mm (thin–thick) | dentCapMm = 0.6 × thin |
|---|---|---|
| belly | 25–40 | 15 |
| chest_L, chest_R | 10–20 | 6 |
| hip_L, hip_R | 25–40 | 15 |
| thigh_L, thigh_R | 20–50 | 12 |
| uarm_L, uarm_R | 15–25 | 9 |
| calf_L, calf_R | 10–20 | 6 |
| cheek_L, cheek_R | 10–15 | 6 |
| seat_L, seat_R | 40–60 | 24 |
| genital | — | 0 (no depth, so no sink) |

SP §2.5's "hand on his hip sinks 5–12 mm" (BL §2.8) fits under the hip's 15. Where §2.2's 3 N dent column asks for
more than the cap (belly 18–25, seat 25–30), that dent lands on thicker tissue; the governor does not know where in the
region a contact lands, so it keeps the cap that is safe everywhere, and R9's flesh holds 0.6 h per vertex itself.

### For the canon tools (W0b open points 1–2, DECISIONS FI)

All 77 body channels gain `drives` {bone, axis, signFront}. Body channels are the deg channels that are not eye
channels, plus pelvisShift.
- `bone` is one of the 53 bones in the new top-level `bones` list. Each entry has an id, a parent and a side; the ring and little finger bones ride palmArch.
- A channel split down the spine or neck by R0's levels table also has `bones`, listing every bone it moves, and `split: 'levels'`.
- `fingerSpread_*` lists index1, ring1 and little1.

The vocabulary is in `meta.drivesVocabulary`:
- Frame: the front view at anatomical zero. His left is image right.
- Axes:
  - `x`: his left-right axis (flexion);
  - `y`: his up-down axis (twist and rotation);
  - `z`: front-back, toward the viewer (a turn in the picture plane);
  - `tx`: a slide along his left-right axis.
- signFront: `cw`, `ccw`, `toward`, `away`, `imageUp`, `imageDown`, `imageLeft`, `imageRight`. Each says what a positive value does in the front view.
- His right side mirrors his left: cw↔ccw and imageLeft↔imageRight swap; the others stay.

Every row with a `carry2d` text gains two keys, placed right after the text:
- `carry2dRange` [lo, hi] in degrees;
- `carry2dFrom`, naming where the numbers come from.

The `carry2d` text is unchanged. The ranges:

| Rows | carry2dRange |
|---|---|
| trunkFlex | [−15, 20] |
| trunkTwist | [−20, 20] |
| shoulderFlex_L/R | [−55, 60] |
| hipFlex_L/R | [−20, 50] |
| kneeFlex_L/R | [−4, 45] |

New meta keys:
- `drivesVocabulary`
- `softDepth`: plain words on the option
- `bodyLife`: plain words on the opt-in
- `flags.MINOR` and `flagNotes.MINOR`

## How each rule is met

| Rule | How it is met | Test |
|---|---|---|
| The §5.1 channels, each with a range, rest and speed caps | 61 rows as above, each with `src` naming its spec row | r0b_table "life rows are well formed"; "speed caps match the spec rows" (more than 100 rows and 120 numbers read back from the spec text) |
| condFat_\<region\> and condMuscle_\<region\> with per-day caps, two-way, not forwardOnly | `ratePerDay` up and down. No row is forwardOnly; muscle groups come from AGING §15.5.9 | r0b_table "condition caps" (parses §15.5.9's depots and muscle groups); r0b_governor "rate caps" |
| softDepth(region, at) injected, default 0 | The `softDepth` option, the per-check `soft` argument and the clamp. Default 0 | r0b_governor "softDepth" and "R0 unchanged" |
| Additions only; every added name listed here | Rows are in `bodyLife`, R0's arrays are untouched, and the fixtures are compared | r0b_table "additions only" (against the R0 fixture and snapshot 98398ed's names); "every added name is listed in notes/R0b.md" |
| `drives` on every body channel; the bone is one of the 53 | As above | r0b_table "drives" (53 bones, 77 channels, the mirror rule, spot signs) |
| `carry2dRange` agrees with its text | 8 rows. The text is kept | r0b_table "carry2dRange" (parses each text, and checks against ART §4.5's rows) |
| Every new channel stays in range under the property test with new seeds | Three seeds no R0 test uses (RIG2_SEED + 1001, 2002, 3003), 30,000 frames each, body life on | r0b_governor "property" ×3 |
| Rate caps hold over 30,000 frames | Every frame's step and every 1,000-frame window stay within the per-day cap × time | r0b_governor "rate caps" |
| The softDepth default leaves every R0 test result unchanged | R0's tests are untouched and pass. 12,000 frames match R0's frozen governor on R0's frozen table bit for bit | r0b_governor "R0 unchanged"; the full R0 suite |
| Capability vs habit (§5.5) | No habit field narrows a range. dominantHand stays unset and hypermobility stays off; no R0b row adds either | r0b_table "capability vs habit defaults" |
| §7.2 house rules | No bare word for seeing (gaze, pose are used), no innerHTML-style writes, no model names, and no fields of aims or chores for him | scan of the new files; R0's table test scan still passes |
| Deterministic, no dependencies, node and browser | No randomness or clock in the logic; plain ES modules | r0b_governor "determinism"; r0b.browser |

What the property runs check, frame by frame, across R0's channels and the 61 new rows:
- Every value is finite and in range. A value outside a just-narrowed range moves inward at its full capped step.
- Every move is inside its rise and fall caps.
- A held row never rises under MINOR.
- Every constraint and stand-in check holds.
- softDepth stays in [0, cap] when fed garbage: NaN, negative, 1e6 and infinite values.

The targets include values inside the range, far outside it, infinite, NaN and missing. Frame times run from 1 ms
to 250 ms. Each body-life row swings between its two ends, and every new row is checked to have moved. Every row that
can cross its range in under 150 s must visit both its low and its high third.

## Deviations, with reasons

1. **The body-life rows are in `bodyLife.channels`, not in `channels`, and join on opt-in.** R0's table and governor
   tests hard-code R0's channel set:
   - A2 looks every row's `src` up in ARTICULATION_SPEC;
   - A1's unit list is closed;
   - B5 and the forward-only liveness use a fixed physiology id list.

   New rows in `channels` would have meant editing R0's tests and moving every R0 index. Opt-in keeps R0 bit for bit.
   R5 or the body-life driver turns the rows on with `{ bodyLife: true }`.
2. **`tint` is split into `tintWarm` and `tintCold`.** The governor's caps are per direction (rise, fall). A signed
   tint would need a different speed toward warm and toward cold from rest, which one row cannot hold. The driver
   draws tint as tintWarm − tintCold.
3. **`coldShrink` is a channel.** §5.1 names cold shrinkage with its own timing, and it must be MINOR-held like the
   other genital states.
4. **The nipples are MINOR-held.** This is a strict reading of §1.5 ("sexual state at rest"). If the lead rules that
   cold-driven nipple change is not sexual state, drop the mark on `nipple_L` and `nipple_R`; nothing else changes.
5. **Tension uses BL §2.5's tone-group names; condMuscle uses AGING §15.5.9's names.** The two specs name the groups
   differently (for example `tense_glutes_L` but `condMuscle_glute_L`). Each keeps its own spec's name so each row can
   be found in its spec. A shared name map is a lead item.
6. **Each depot's fat cap is twice the whole-body cap.** This follows AGING §15.5.7 (E: a depot moves about 0.1 px a
   day against the body's 0.05).
7. **The condition rows use unit `layer`.** R0's A1 unit list is closed. `measure` says what a unit means.
8. **signFront is defined at anatomical zero, not at the art pose.** The art pose changes with the canon pass; zero
   does not. R2's projection maps zero onto the art pose. Signs at the art pose (`signArt`) are not provided: a lead
   item, for the canon tools to say if they need it.
9. **softDepth's dent cap is 0.6 × the thin end of each region's tissue depth.** BL §2.4 sets the hard cap: dent
   ≤ 0.6 h. The governor's cap is per region, not per point, so it takes the thinnest h in the region: no dent it lets
   through passes 0.6 h anywhere there, and no bone can reach a bone. (The first R0b build used the whole thin-end depth,
   1.0 × h, which was over the spec's cap in every region; fixed in R0b fix 1.) The cap may need narrowing for a
   thinner body (R23). §2.2's 3 N dents for the belly (18–25) and the seat (25–30) are above this cap; they happen over
   thicker tissue, where R9's flesh keeps its own per-vertex 0.6 h. Whether R2 should get a per-point cap from R9 is a
   lead item.
10. **The curves inside the caps belong to the driver.** That covers the tumesce two-stage fall (half the range in
    60 s) and the cremaster and dartos timing of scrotTight. The governor holds only the outer caps: per row, one
    rise speed and one fall speed.
11. **Sweat drops, climax, fluid, blanch and pressure redness are events**, listed in `bodyLife.events`, not
    channels.
12. **The R0b axis vocabulary is defined here** (DECISIONS FP: "the R0b axis vocabulary arrives with R0b"). No W0b
    code was available to copy from.

### Lead items

- AGING15_R0 item 2's `condition` group should reuse `condFat_*` and `condMuscle_*`, not define its own copies.
- Whether the canon tools need `signArt` alongside `signFront`.
- The softDepth caps for a thinner body (R23).
- Whether cold-driven nipple change counts as sexual state (deviation 4).
- Whether R2 needs a per-point dent cap from R9 (0.6 × local h) so the belly's and seat's 3 N dents (BL §2.2) can be
  reached at the governor; until then the governor's cap is 0.6 × the thinnest h (deviation 9).
- Fat-loss headroom below canon: the guard there is exactly 0.75 kg a week ÷ 8, and every frame longer than 0.1 s
  loses governor time, so in a long-lived page the drawn condFat can fall behind the record until the next start. A
  2× margin is an option (verifier's note).
- If the AGING condition group reuses condFat_* and condMuscle_*, its "catch up over about a minute" (AGING §15.5.7)
  conflicts with these per-day caps; needs a ruling.
- fingerSpread has one machine signFront; the opposite sign for ring and little is only in a note. W0b may need a
  sign per bone.
- Flush, sweat and tension are partly arousal-driven and not held under MINOR; their drivers (R20, R24) must zero the
  arousal part of their targets under MINOR.

## Added names

Every name R0b adds to the table or to the governor's surface.

**Top-level table keys:** `bones`, `softRegions`, `bodyLife`

**`bodyLife` keys:** `what`, `channels`, `events`

**Meta keys:** `drivesVocabulary`, `softDepth`, `bodyLife`. Flag `MINOR` (32) is added to `flags` and `flagNotes`.

**Keys on R0's channel rows:** `drives` (with `bone`, `axis`, `signFront`, and on split rows `bones` and `split`),
`carry2dRange`, `carry2dFrom`

**Key on R0's checks:** `soft` (with `regions`, `why`, `src`)

**Soft-region keys:** `id`, `bones`, `h0Mm`, `dentCapMm`, `dentCapSrc`, `src`, `note`

**Keys only body-life rows have:** `minor`, `ratePerDay`, `measure`, `params`

**Body-life rows (61):**
- Sweat: `sweatBody_chest`, `sweatBody_belly`, `sweatBody_back`, `sweatBody_neck`, `sweatBody_armpits`, `sweatBody_upperLip`, `sweatBody_forehead`
- Flush and goosebumps: `flushBody`, `flushBodySpread`, `pilo`
- Nipple and genital state: `nipple_L`, `nipple_R`, `tumesce`, `scrotTight`, `coldShrink`
- Tint: `tintWarm`, `tintCold`
- Tension: `tense_abs`, `tense_pecs`, `tense_glutes_L`, `tense_glutes_R`, `tense_quads_L`, `tense_quads_R`, `tense_hams_L`, `tense_hams_R`, `tense_calves_L`, `tense_calves_R`, `tense_arm_L`, `tense_arm_R`
- Shiver and tremor: `shiver`, `tremor_arm_L`, `tremor_arm_R`
- Fat: `condFat`, `condFat_belly`, `condFat_chest_L`, `condFat_chest_R`, `condFat_hip_L`, `condFat_hip_R`, `condFat_thigh_L`, `condFat_thigh_R`, `condFat_uarm_L`, `condFat_uarm_R`, `condFat_calf_L`, `condFat_calf_R`, `condFat_cheek_L`, `condFat_cheek_R`, `condFat_seat_L`, `condFat_seat_R`
- Muscle: `condMuscle`, `condMuscle_pecs`, `condMuscle_arm_L`, `condMuscle_arm_R`, `condMuscle_abs`, `condMuscle_glute_L`, `condMuscle_glute_R`, `condMuscle_quad_L`, `condMuscle_quad_R`, `condMuscle_ham_L`, `condMuscle_ham_R`, `condMuscle_calf_L`, `condMuscle_calf_R`

**Body-life events:** `sweatDrop`, `climax`, `fluid`, `blanch`, `pressureRedness`

**Governor additions (`js/rig2/limits.js`):**
- `FLAG.MINOR` = 32
- REASONS entry `minor` (index 16)
- options `bodyLife` and `softDepth`
- the check's third argument, `soft`
- api members `bodyLife`, `minorRest`, `softDepth` and `softMended`
- `compileLimits` returns `bodyLife`, `minorRest` and `softCap`

## Test counts

`sh tests/run_rig2.sh`: green.
- node: 64 tests, 64 pass, 0 fail. These are R0's 44 (unchanged), r0b_table's 11 and r0b_governor's 9.
- Chromium: 2 tests, 2 pass. These are R0's limits.browser and r0b.browser.
- `node --check` is clean on js/rig2/*.js.

The r0b_governor tests also pass from RIG2_SEED=1 and RIG2_SEED=987654 (and, after fix 1, from 7 and 424242).

What the r0b_governor tests cover:
- 3 property runs × 30,000 frames.
- 1 rate-cap run × 30,000 frames. It also checks a full step at the cap and the page-load start.
- MINOR.
- MINOR through a reset: a reset under MINOR never lifts a held row (plain and debug builds), may still lower it, and takes the record again once MINOR has lifted; the first start takes the record.
- softDepth: the default, 8 mm, past the cap (held at 0.6 × 25 = 15 mm on the hip), garbage, and a region that is not the check's own.
- R0 unchanged: 12,000 frames × 5 set-ups against R0's frozen governor.
- Determinism with the debug check.

## Checksums

R0 files that R0b did not edit (md5, the same before and after R0b):

| File | md5 |
|---|---|
| tests/unit/rig2/forward_only.test.mjs | 43cdb03f454d0a580943de1eba96970d |
| tests/unit/rig2/governor.test.mjs | 710c78b5c5d13cd0abfac9cb6b58c9ef |
| tests/unit/rig2/limits.browser.mjs | 6c0ef4e4cf06892e2ec800945900619e |
| tests/unit/rig2/table.test.mjs | 4e966e4a560c67242a3c7af13c82b239 |
| tests/unit/rig2/lib/table.mjs | fb01ce23c94cb2a50ec66f79d795d5bb |
| tests/unit/rig2/lib/standin_body.mjs | 1cc8651d0cc22fcd587478dc145e6433 |
| tests/unit/rig2/lib/rng.mjs | 4a030a5c15416922a49b47109e6f34ff |

R0 files that R0b changed, and the frozen copies kept as fixtures:

| File | R0 md5 (= fixture) | R0b md5 |
|---|---|---|
| js/rig2/limits.json | 10d5fc55816b4a07a8c4540bfe44a695 | f5062d879ef42545e935b7cf07b24b46 |
| js/rig2/limits.js | c78e066213d452ab8f29d44eebfb5c37 | f7a24b3fb2492ab8c6d3299b45ff5c98 |
| tools/rig2/make_limits.mjs | 90c3e9f160112b30082bf57539b83b25 | 3c71de623b4af3ab736743c2e40ecf33 |

## Fix 1 (verifier round 1)

1. **Dent caps now keep BODY_LIFE §2.4's hard cap, dent ≤ 0.6 h.** `dentCapMm` = 0.6 × the thin end of `h0Mm`
   (was the whole thin-end depth, 1.0 × h). New caps: belly 15, hip 15, thigh 12, chest 6, uarm 9, calf 6, cheek 6,
   seat 24, genital 0. Each region gains `dentCapSrc` naming the §2.4 line. Tests: r0b_table "dent caps" (new; reads
   the factor from the §2.4 line, then checks dentCapMm ≤ 0.6 × h0Mm[0] for every region, and that the hip's cap
   holds SP §2.5's 12 mm); r0b_governor "softDepth" now pins 15 mm on the hip and [15, 4, 12, 0, 0], and checks the
   governor's own softDepth never passes 0.6 h in any region.
2. **MINOR can no longer be bypassed through reset().** `startAt` refuses to lift a held row above its current value
   while the last frame's flags carried MINOR, in the clamp, in the fall-back poses and as a last check; each refusal
   is logged `minor`. The first page-load start is unchanged. Test: r0b_governor "MINOR: a reset while MINOR holds"
   (new). The verifier's repro (tumesce and nipple_L asked at 1 through reset under MINOR) gave 1, 1 before the fix
   and 0, 0 after.
3. **Wording:** the fat-cap sentence under "The condition rows are two-way" now says the guard is looser than the
   real rate above canon (about 0.9 kg a week up, 1.125 kg a week down), which AGING §15.5.9 allows.
4. The verifier's lead notes (fat-loss headroom, the condition group's one-minute catch-up, fingerSpread's per-bone
   sign, arousal-driven flush, sweat and tension under MINOR) are added to the lead items.

R0's checksums above are unchanged; limits.json and limits.js have new R0b md5s. A governor built the R0 way is still
R0's bit for bit (r0b_governor "R0 unchanged" passes).
