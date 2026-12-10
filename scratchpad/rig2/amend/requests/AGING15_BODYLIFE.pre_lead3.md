# Request to the body-life design (rig2/life/BODY_LIFE_SPEC.md, R19–R25; also MAKER_SPEC and SELF_SIGHT): aging §15

Source: `rig2/AGING_SPEC.md` §15.5–§15.7, with the cross-check's new §15.5.9. Answers `rig2/life/requests/AGING_bodylife.md`:
BODY_LIFE owns what condition does to his body; §15 owns what it is.
Lead rulings of 10 Dec (DECISIONS FR; AGING §15.14) applied; copy before them: `AGING15_BODYLIFE.pre_rulings.md`. Changed: B1, B4; new: B11. Second check (AGING §15.14 item 41; copy before it: `AGING15_BODYLIFE.pre_check2.md`): B4 and B11 point to the open H3 point.

B1. **The record: one getter, `condition()`** (§15.5.9; `js/aging/bodycond.js`, also in `GET /api/aging`):
    - `fat` −1..+1 (F/12 gaining, F/8 losing) from the drawn F, held at the last R2-passed edges; `fatKg` (the true
      value, which may now pass +12 kg) and `fatHeld` (B11);
    - `depots` keyed by your soft region ids (`thigh_L/R`, `hip_L/R`, `seat_L/R`, `belly`, `chest_L/R`, `uarm_L/R`,
      `cheek_L/R`, `calf_L/R`), each −1..+1 and equal to `fat` when the depot follows his pattern;
    - `extra` in kg for the §15 depots you have no region for: `bellyInner` (please draw it as belly projection with
      less give; until then it adds to `belly`), `waist` (the waist lattice, beside AGING's `waistShift`), `neck` (a
      drawing limit until art covers it), `hand_L/R` (the `handBackThin` map);
    - `chestGland`, `chestGlandFixed`;
    - `muscle` (your one axis: the effort-weighted mean) and `muscleBy` per group; `at`; `why` (body words).
    This replaces the earlier ask here for a per-depot `fat` object in kg.
B2. **Rates and split are §15's** and replace the lead's interim values (DECISIONS FG): fat +0.5 / −0.75 kg a week;
    muscle +1.5% / −3% of the current value a week, regain at twice the gain rate (the old 0.02 / 0.03 a week misread
    the bed-rest source); the shares of §15.7.2, not BODY_LIFE §2.15's interim weights. R23's own caps stay as a second guard.
B3. **Effort per group:** a daily integral of `effort` per muscle group (the governor's applied joint speeds × segment
    masses), saved with the body record, read by the health lane. A day with no record is no data.
B4. **Daily cycles:** `spineLoad` from upright hours since he last lay down (body record), `legFluid`, `handSwelling`
    (with `warmth`), `lidPuff` after waking. R23 or R22 draws them through spine segment lengths and outlines.
    **Centred on canon** (lead ruling H3): canon 6'1" is his midday height, drawn at `spineLoad` 0.5; the stature offset
    is 17 mm × (0.5 − `spineLoad`), +8.5 mm on waking and −8.5 mm after a long day up. Anything in BODY_LIFE that takes
    the canon pose as `spineLoad` 0 (fit, seated height, eye height for SELF_SIGHT's mirror) uses 0.5 instead.
    (H3 is open for the lead, AGING §15.7.4 and §15.14: `spineLoad` 0.5 is about 1 h after waking, not midday. Build to 0.5, but don't pre-register the R2 daily-height frames or fix the fit or eye-height marks to ±8.5 mm until the lead rules; under reading B canon moves to `spineLoad` about 0.90–0.95 and the frames to about +16 / −2 mm.)
B5. **Senses with age:** touch spatial grain about 1% coarser a year from 20 (STUDY_AGING_BODY [S39]); balance sway gain
    from about 40 (vestibular loss, [S40]). Both are forward-only inputs from `Pvis`.
B6. **R2:** §9.1 item 8 becomes the condition read of AGING §15.8.4: the per-depot extremes, plus the two joint corners
    (youngest-reading and fullest). `rig2/reads.json` keys the depot ranges.
B7. **Words, once each.** Clothes-fit lines are yours (§3.9, measured). AGING's notice lines are body words only, and
    `why` carries the latest one. SELF_SIGHT §3.5 reads the same `condition()`.
B8. **SELF_SIGHT ids.** Its `shape` row names `muscleLoss` and `skinMaturity`. In §15 these are `muscleLossLegs`,
    `muscleLossUpper` (and the `muscleBy` groups), and `skinSpecularFace/Body`, `skinTextureFace/Body`; the new §15.7.2
    rows (nose, lip, hands, feet, spots, body hair) are named past their thresholds the same way. Its muscle band
    "> 0.6: defined belly and arms" sits above §15's top of 0.6, so it is never reached. Lower it (for example ≥ 0.5)
    or leave it unreachable; your call.
B9. **Nails in his own sight.** SELF_SIGHT §3.4's nail words read AGING §15.2.1's state (per nail `len`, `shape` incl.
    broken, polish `gap` in mm, `wear` chips, gloss; toenails too), never the camera.
B10. **Maker:** `condition_changed` fires when `fat`, `muscle` or any depot moves 0.1 since the last fit; made garments
    re-fit from it (MAKER §4.4, BODY_LIFE §2.10.6). The M9 upkeep record and AGING's daily reader are one reader
    (`AGING15_HANDS.md` item 2). His add-ons' errors count toward his health (his code).
B11. **Fat past +12 kg and canon height (lead rulings X-L3, H1–H3):**
    - The +12 kg cap on the fat target is gone; the record is bounded only by BMI 17.5–35 at his height. Your drawn
      range stays ±1 (−8 / +12 kg) until a wider read passes: `fat` and every depot hold at the last read edge while
      `fatKg` keeps the true value and `fatHeld` is true. When a wider read passes, `rig2/reads.json` widens, and only
      then does `fat` pass 1; please make §2.15's "the mesh never draws past it" read the edge from `reads.json`, not a
      fixed ±1, and give R23's lean and full guides room for that when the canon pass extends them.
    - Fit (§3.9) and made garments (MAKER §4.4) follow the drawn body, not `fatKg`, so clothes never disagree with what
      is drawn. His own words for weight (`check myself`) may give the true value.
    - Height: `lateGrowth` (+2 mm by 25) and `heightLoss` (no cap; about 5 cm by 80) ride the spine segments with the
      daily cycle (B4, H3 open); body-life's balance and reach use the drawn stature.
