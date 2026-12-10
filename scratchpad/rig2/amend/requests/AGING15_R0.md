# Request to R0 (js/rig2/limits.js, limits.json): aging §15 channels

Source: `rig2/AGING_SPEC.md` §15 (O3, O18, §15.5.6, §15.5.7, §15.5.9, §15.6.3, §15.7), as reviewed and cross-checked.
Adds to `R0_aging_condition.md` and ARTICULATION_SPEC §12.13–§12.14; where they differ, this file wins.
Lead rulings of 10 Dec (DECISIONS FR; AGING §15.14) applied; copy before them: `AGING15_R0.pre_rulings.md`. Changed: item 4 (midday canon); new: item 9. Check of the rulings (copy before it: `AGING15_R0.pre_rulings_check.md`): item 9's `vUp` and `heightLoss` `max` corrected; item 4 notes the open H3 point. Lead rulings FV (copy before them: `AGING15_R0.pre_lead3.md`): item 4 takes reading B (`art` and `rest` 0.9375); item 8 follows; item 9 gains the `heightLoss` term from 70 (`max` 170 mm) and moves `footLength` back to §4.5's pixels.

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
4. **Group `daily`:** `spineLoad`, `legFluid`, `handSwelling`, `lidPuff`, both caps > 0. **`spineLoad`** (lead ruling
   H3, reading B by DECISIONS FV): `min` 0 (waking), `max` 1 (a long day up), **`art` 0.9375 and `rest` 0.9375**: canon
   6'1" is his midday height, drawn at `spineLoad` 0.9375 (4 h up, noon after waking at 8 am; E). The drawn offset is
   17 mm × (0.9375 − `spineLoad`): +15.94 mm on waking, +7.44 at 1 h, +1.06 at 3 h, −0.53 at 5 h, −1.06 by evening
   (AGING §15.7.4, §15.14). Nothing may treat `spineLoad` 0 or 0.5 as the canon pose.
5. **Range of motion with age:** forward-only rows `romDecline[joint]`, first rate `ramp(30, 70) → −10%` of each
   active range (refit per joint from the CDC normative dataset in AG1). Habit and condition never narrow range (EG).
6. **Per-finger and per-toe `nailLen`** on the tip piece (both caps > 0); collision (§2.17) uses it.
7. **R4 part:** the drawn pupil's dim-light size falls with age (about 0.4 mm a decade, STUDY_AGING_BODY [S35]), as a
   forward-only input to the pupil response.
8. Tests: forwardOnly refuses a decrease while `condition` and `daily` members in the same frame move both ways; a
   life-factor row accepts a value up to curve(70) × 1.15; loading limits.json with all kinds; nail length changes the
   collision radius; the condition ids equal body-life's soft region ids plus the five extras. From the rulings: the
   canon pose has `spineLoad` 0.9375 (AGING T47, reading B); the new rows of item 9 load and refuse a decrease.
9. **New channels and the height budget (lead rulings H1, H2, R6, R7; AGING §15.7.2–§15.7.4, §15.7.6):**
   - group `aging`, forwardOnly: `toothDarken` (map, `ramp(25, 80) → 1.0`, max 1), `cornealArcus` (map, per eye, both
     alike, `ramp(50, 80) → 1.0`, max 1), `chestBellyHair` (map, `ramp(29, 43) → 1.0` × `ownerShare` (a function of the years under a yes since 29, §15.7.6; equals `ramp(29, 43)` for a yes from day 0); `ownerShare` 0 by
     default, so its max is 0 until the owner says yes, then 1), `lateGrowth` (skeleton length, +2 mm, `ramp(22.5, 25)`,
     drawn upward on the spine segments beside `heightLoss`);
   - **skeleton-length rows** (`heightLoss`, `lateGrowth`) are budgeted relative to their length, not in pixels: per
     30 days ≤ w / 10 × `Lref`, per day ≤ w / 300 × `Lref`, w = 0.02 (E), `Lref` stature 1854 mm. `footLength` is not
     one of them (lead ruling FV): the foot lengthens from the arch and soft tissue, not bone, so it is an ordinary
     aging row on §4.5's pixels. `heightLoss` has no cap (`0.01875 × (P − 30)² + 0.03125 × max(0, P − 70)²` mm: 30 mm
     at 70, 50.0 at 80), so its `max` follows the curve: `limits.json` carries the curve at 110 (170 mm) and `apply.js` clamps
     to the curve at `Pvis` (AGING §6.1), so no age caps the loss;
   - their `vUp` is `max`/60 per second, as for every aging row (item 1): the catch-up speed after a page load. The
     length budget (0.124 mm a day for stature, about 1.4e-6 mm a second) is a limit on the **curves**, checked by
     AGING T45 and T11's `length` measure kind (DELTAS AG-36), never a rig speed cap: used as `vUp` it would leave the
     drawn height unable to catch up to the aging value;
   - the drawn stature on the spine segments is canon + 17 mm × (0.9375 − `spineLoad`) − `heightLoss` − posture +
     `lateGrowth`;
   - the chest-and-belly hair grooming state (once the owner answers yes, and for as long as any has grown; AGING
     §15.7.6) is look state, not a rig channel: it thresholds the same layer.
