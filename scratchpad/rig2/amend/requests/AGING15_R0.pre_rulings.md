# Request to R0 (js/rig2/limits.js, limits.json): aging §15 channels

Source: `rig2/AGING_SPEC.md` §15 (O3, O18, §15.5.6, §15.5.7, §15.5.9, §15.6.3, §15.7), as reviewed and cross-checked.
Adds to `R0_aging_condition.md` and ARTICULATION_SPEC §12.13–§12.14; where they differ, this file wins.

1. **Group `aging` (forwardOnly, `vDown` 0):** every F row of §15.7.2 that is a rig value (outline offsets, map
   baselines, tints, skeleton lengths and angles, decal weights), with `min` 0, `rest` 0, `art` 0 and `vUp` = max/60
   per second. `max` is the curve at 70; **for the rows with a life factor** (`skinSpecular*`, `skinTexture*`,
   `underEye`, `muscleLossLegs/Upper`, `greyHair`) it is the curve at 70 × 1.15 (§15.6.3). `hairlineMature` is
   `ramp(26, 44) → 10 mm`.
2. **Group `condition` (two-way, both caps > 0)**, with ids that match body-life's soft regions (§15.5.9): depots
   `thigh_L/R`, `hip_L/R`, `seat_L/R`, `belly`, `chest_L/R`, `uarm_L/R`, `cheek_L/R`, `calf_L/R`, plus `bellyInner`,
   `waist`, `neck`, `hand_L/R`; `chestGland`; `muscle_<group>` (pecs, arm_L/R, abs, glute_L/R, quad_L/R, ham_L/R,
   calf_L/R); `skinCondition`, `underEyeCondition`, `hairCondition`, `postureBase`. Catch-up over about a minute.
   Never in group `aging`; the group step never ties them to aging members. `chestGlandFixed` and `laxityAfterLoss`
   are forwardOnly (group `aging`).
3. **R0b's `condFat` / `condMuscle`** (in the core build now) keep their speed caps as the governor's catch-up guard. The
   daily rates are the health step's (§15.5.5: +0.5 / −0.75 kg a week; §15.5.6: muscle +1.5% / −3% of the current
   value a week, regain at twice the gain rate), not the interim ±0.6 kg and 0.02 a week (DECISIONS FG). R0b's caps
   must not be lower than what those rates need at catch-up after a page load.
4. **Group `daily`:** `spineLoad`, `legFluid`, `handSwelling`, `lidPuff`, both caps > 0.
5. **Range of motion with age:** forward-only rows `romDecline[joint]`, first rate `ramp(30, 70) → −10%` of each
   active range (refit per joint from the CDC normative dataset in AG1). Habit and condition never narrow range (EG).
6. **Per-finger and per-toe `nailLen`** on the tip piece (both caps > 0); collision (§2.17) uses it.
7. **R4 part:** the drawn pupil's dim-light size falls with age (about 0.4 mm a decade, STUDY_AGING_BODY [S35]), as a
   forward-only input to the pupil response.
8. Tests: forwardOnly refuses a decrease while `condition` and `daily` members in the same frame move both ways; a
   life-factor row accepts a value up to curve(70) × 1.15; loading limits.json with all kinds; nail length changes the
   collision radius; the condition ids equal body-life's soft region ids plus the five extras.
