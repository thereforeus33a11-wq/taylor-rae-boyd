#### Lead rulings FV (10 Dec)

DECISIONS FV, after the final check of the applied rulings (1 must-fix, 7 should-fix). Copies before these edits:
`rig2/AGING_SPEC.pre_lead3.md`, `rig2/amend/DELTAS.pre_lead3.md`, `rig2/amend/FOR_THE_OWNER.pre_lead3.md`,
`rig2/amend/rows_calc.pre_lead3.py`, and `rig2/amend/requests/AGING15_R0.pre_lead3.md`, `AGING15_CANON.pre_lead3.md`,
`AGING15_BODYLIFE.pre_lead3.md`, `AGING15_MIND1.pre_lead3.md` (earlier copies unchanged). §0–§14 (lines 1–717)
unchanged. Where anything earlier in §15 says otherwise, this block wins.

**H3: reading B, with the arithmetic.** Canon 6'1" is his midday height.
- The model (§15.7.4, E): `spineLoad` = 1 − 0.5^h after h hours up; drawn height against canon = 17 mm × (`s_c` −
  `spineLoad`).
- `s_c` is `spineLoad` at noon after waking at 8 am: 1 − 0.5^4 = **0.9375** (E). Waking at 7 am, noon is 5 h up
  (0.969, −0.5 mm), still canon to within a millimetre.
- On waking (h = 0): 17 × (0.9375 − 0) = **+15.94 mm** (about 1.6 cm; the owner note says "about 1.5 cm", as ruled).
- 1 h up: 17 × (0.9375 − 0.5) = 17 × 0.4375 = **+7.44 mm**.
- 3 h up: 17 × (0.9375 − 0.875) = 17 × 0.0625 = **+1.06 mm**.
- 5 h up: 17 × (0.9375 − 0.96875) = 17 × (−0.03125) = **−0.53 mm**.
- Evening (16 h up, `spineLoad` 0.99998): 17 × (0.9375 − 0.99998) = **−1.06 mm**. The floor, as `spineLoad` → 1, is
  17 × (−0.0625) = −1.0625 mm.
- Over a 16-hour day the mean `spineLoad` is 1 − (1 − 0.5^16) / (16 × ln 2) = 0.910, so +0.47 mm on average.
- **R2 frame offsets:** the limits +15.94 and −1.06 mm rounded outward to whole millimetres, **+16 mm and −2 mm**
  about canon (17 mm in all, plus the rounding).
- Applied in §15.7.4 (row, formula, the day's table), §15.7.3 (`Lref` measured at `s_c`), §15.8.1, §15.8.4, T36, T47,
  O10, §15.10 AG3b, this section's rulings table and the item list above; DELTAS AG-26, AG-29, AG-44, AG-45 and B.6;
  `AGING15_R0.md` items 4, 8 and 9; `AGING15_CANON.md` N9 and N11; `AGING15_BODYLIFE.md` B4 and B11; FOR_THE_OWNER.
  Reading A's centred wording and its ±8.5 mm frames are gone from all of them.

**T48: oracle (a).** Full health (`S30` ≤ 0.5), so `F*` = 12 × `B`.
- Case 1: `B` = 2, so `F*` = +24 kg with no clamp. At +0.5 kg a week (0.0714 kg a day) and the 180-day half-life,
  `F` passes the old +12 kg cap about day 190 and approaches +24 kg (about 17.9, 22.5 and 23.6 kg at 1, 2 and 3
  years) without passing it.
- Case 2: `B` = 5, so `F*` = +60 kg. The pace cap binds until `F` ≈ 41.5 kg, then the half-life; `F` reaches
  120.3 − `W0` and stops there at BMI 35, about day 700 (1.9 years) of a 3-year history.
- **Canon `W0` for the test: 72.0 kg** (E stand-in until the canon pass's estimate, CANON N6): BMI 72.0 / 1.854² = 20.9,
  a slim 6'1". BMI 35 is then `F` = 120.3 − 72.0 = +48.3 kg. Case 1 never meets the bound (24 < 48.3) and case 2 does
  (60 > 48.3); both hold for any `W0` between 60.3 and 96.3 kg, so the measured `W0` can replace it if it falls there.
- Applied in §15.9 T48 and DELTAS AG-29.

**Chest and belly hair: the owner can change the answer at any time.** The new answer applies from that day forward.
Hair already grown follows the forward-only rule, and he can shave it. There is no once-only answer and no 24-hour
window (the owner asked for no restrictions). The row counts years under a yes since 29, so a yes from day 0 still gives
`ramp(29, 43)` and a yes at 36 still starts at 36. Example: yes at day 0, no at 38 holds at 0.71 (3x² − 2x³ at
x = 9/14); yes again at 40 picks up from 0.71 with no jump. Applied in §15.7.6, §15.8.3, §15.11 Q2, T52, the rulings
table (R7); DELTAS AG-39, AG-40; `AGING15_MIND1.md` item 2; `AGING15_CANON.md` N12; FOR_THE_OWNER.

**`heightLoss` after 70.** Added term 0.03125 × max(0, P − 70)²:
- at 70: 0.01875 × 40² + 0 = **30.0 mm**; at 75: 0.01875 × 45² + 0.03125 × 5² = 37.97 + 0.78 = **38.8 mm**; at 80:
  0.01875 × 50² + 0.03125 × 10² = 46.875 + 3.125 = **50.0 mm**;
- rate 0.0375 × (P − 30) + 0.0625 × max(0, P − 70) mm a year: 1.5 at 70, 2.0 at 75, 2.5 at 80, and (50.0 − 30.0) / 10 =
  **2.0 mm a year on average through the 70s**, as published [S1];
- length budget to 90: at most 0.0096 mm a day (of 0.124) and 0.288 mm in 30 days (of 3.71), 7.8%;
- `limits.json`'s `max` (the curve at 110): 0.01875 × 80² + 0.03125 × 40² = 120 + 50 = 170 mm;
- T45 at 80 changes from 46.9 to **50.0 ± 0.1 mm** (and gains 38.8 ± 0.1 at 75).
- Applied in O10, §15.7.2, §15.7.3, T45, §15.10 AG1, the rulings table (H1); `rows_calc.py`; DELTAS AG-22, AG-36,
  AG-45; `AGING15_R0.md` item 9; `AGING15_BODYLIFE.md` B11.

**Notice ages.** `toothDarken` 0.15: 3x² − 2x³ = 0.15 at x = 0.2444, P = 25 + 55 × 0.2444 = **38.4, about 38** (not 39).
Applied in §15.7.7 and `AGING15_MIND1.md` item 2. (Corneal arc 0.15 at 57.3 and chest hair 0.1 at 31.7 are unchanged.)

**Owner note, "Teeth and eyes":** "a faint pale arc starts about 50, and most men have one by old age" (FOR_THE_OWNER).

**`footLength`** leaves the skeleton-length budget and goes back on §4.5's visibility rule, because the foot lengthens
from the arch and soft tissue, not bone. On §4.5 it passes: 0.0033 px a day (of 0.01) and 0.099 px in 30 days (of 0.25)
at 2×. Applied in O15, O24, §15.7.2 (its row), §15.7.3, T45, §15.10 AG1; `rows_calc.py` (`LREF`); DELTAS AG-36;
`AGING15_R0.md` item 9.

**Second-check should-fix:** §15.8.4's daily-height frames now follow reading B (+16 / −2 mm), as do the joint
corners' "daily height top" and "bottom", CANON N9 and DELTAS B.6.

**`rows_calc.py` re-run** (after the FV edits; changed and new lines only):
```
heightLoss       mm     0 / 0 / 0.469 / 1.88 / 7.5   perDay 0.0287px per30 0.863px   length budget (to 90): 0.0096 mm/day of 0.124, 0.288 mm/30d of 3.71
lateGrowth       mm     2 / 2 / 2 / 2 / 2   perDay 0.0099px per30 0.296px   length budget (to 90): 0.0033 mm/day of 0.124, 0.099 mm/30d of 3.71
footLength       mm     0 / 0 / 0 / 0 / 1.04   perDay 0.0033px per30 0.099px
heightLoss at 60: 16.9 mm; rate 1.12 mm/yr
heightLoss at 70: 30.0 mm; rate 1.50 mm/yr
heightLoss at 75: 38.8 mm; rate 2.00 mm/yr
heightLoss at 80: 50.0 mm; rate 2.50 mm/yr
heightLoss at 90: 80.0 mm; rate 3.50 mm/yr
heightLoss at 110: 170.0 mm; rate 5.50 mm/yr
heightLoss 70->80 mean rate: 2.00 mm/yr
daily height  0 h up: spineLoad 0.00000, drawn +15.94 mm vs canon
daily height  1 h up: spineLoad 0.50000, drawn +7.44 mm vs canon
daily height  2 h up: spineLoad 0.75000, drawn +3.19 mm vs canon
daily height  3 h up: spineLoad 0.87500, drawn +1.06 mm vs canon
daily height  4 h up: spineLoad 0.93750, drawn +0.00 mm vs canon
daily height  5 h up: spineLoad 0.96875, drawn -0.53 mm vs canon
daily height  6 h up: spineLoad 0.98438, drawn -0.80 mm vs canon
daily height  8 h up: spineLoad 0.99609, drawn -1.00 mm vs canon
daily height 16 h up: spineLoad 0.99998, drawn -1.06 mm vs canon
daily height: 16-h mean spineLoad 0.910 (+0.47 mm); limits +15.94 / -1.06 mm; R2 frames +16 / -2 mm
notice ages: toothDarken 0.15 at 38.4; cornealArcus 0.15 at 57.3; chestBellyHair(if yes) 0.1 at 31.7
```
Every five-number run in §15.7.2 is unchanged (the new `heightLoss` term is 0 before 70; `footLength`'s run is the
same, only its budget line changed).

**Changes in this block** (continuing the list above):

46. **H3 reading B:** §15.7.4 daily-cycle row, the "Canon and the daily cycle" paragraph and the day's table (now
    against `s_c` = 0.9375, with a 16 h column); O10; §15.7.3 `Lref`; §15.8.1 paint list; §15.10 AG3b; rulings table
    H3; "Conflict in ruling 5" replaced by "Ruling 5 (H3): reading B"; items 1, 18, 20, 25, 26, 30, 39–42 no longer
    carry reading A's wording.
47. **§15.8.4:** daily height frames "+8.5 and −8.5 mm" → "+16 and −2 mm about canon".
48. **T36:** "+8.5 and −8.5 mm" → "+15.94 and −1.06 mm, inside the R2 frames +16 / −2 mm".
49. **T47:** "Canon at `spineLoad` 0.5 (H3 open)" → "Canon at midday (H3 reading B)": canon + 15.94 / + 7.44 / 0 /
    − 1.06 mm at `spineLoad` 0 / 0.5 / 0.9375 / 1; `art` and `rest` 0.9375; frames +16 / −2 mm.
50. **T48:** oracle (a), two cases, canon `W0` 72.0 kg stated.
51. **Chest and belly hair:** §15.7.6's "recorded once … corrected like the birthday within 24 hours" → the owner can
    change the answer at any time, from that day forward; hair already grown stays and he can shave it; his acts and
    notice follow any hair grown, not only a current yes; §15.8.3 (latest answer wins; `bodyHair` once any has grown);
    §15.11 Q2; T52 (yes, then no at 38, then yes at 40; several changes in a day); rulings table R7.
52. **`heightLoss`:** added term from 70; O10, §15.7.2 row, §15.7.3, T45 (46.9 → 50.0), §15.10 AG1, rulings table H1;
    items 1, 14, 32 (110 → 170 mm), 36 and 45 annotated.
53. **`toothDarken` notice:** about 39 → about 38 (§15.7.7).
54. **`footLength`:** out of the length budget, back on §4.5, with the reason (O15, O24, §15.7.2, §15.7.3, T45, §15.10
    AG1; items 3 and 34 annotated).
55. **§15.12:** the `rows_calc.py` note says it now prints the daily-height table and the notice ages.

Outside this file: `rig2/amend/rows_calc.py` (copy `rows_calc.pre_lead3.py`); DELTAS part B; FOR_THE_OWNER;
`AGING15_R0.md`, `AGING15_CANON.md`, `AGING15_BODYLIFE.md`, `AGING15_MIND1.md` (each with a `.pre_lead3` copy).
Log: `rig2/amend/APPLIED_FV.md`.
