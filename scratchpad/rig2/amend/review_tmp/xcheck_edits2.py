import sys
P = sys.argv[1]
t = open(P, encoding='utf-8').read()
def rep(old, new, n=1):
    global t
    c = t.count(old)
    if c != n:
        raise SystemExit(f'count {c} != {n} for: {old[:90]!r}')
    t = t.replace(old, new)

# X5 new 15.5.9 before 15.6
rep("### 15.6 Maturing through what he goes through\n", """#### 15.5.9 The condition record body-life reads (cross-check)

Body-life asked for one record, one getter, its own soft region ids and §15's caps
(`rig2/life/requests/AGING_bodylife.md`). §15.8.3's `health.json` keeps the truth in kg and per muscle group;
`condition()` (`js/aging/bodycond.js`, also served in `GET /api/aging`) is body-life's view of it:
```
condition() = { fat,            // F >= 0 ? F / 12 : F / 8   (-1..+1; +1 ~ +12 kg, -1 ~ -8 kg, BODY_LIFE §2.15)
                fatKg,          // F as recorded
                depots: { thigh_L, thigh_R, hip_L, hip_R, seat_L, seat_R, belly, chest_L, chest_R, uarm_L, uarm_R,
                          cheek_L, cheek_R, calf_L, calf_R },  // each -1..+1: depot kg / (its gain share x 12), or / (its loss share x 8) when below canon
                extra:  { bellyInner, waist, neck, hand_L, hand_R },     // §15 depots with no BL soft region, in kg
                chestGland, chestGlandFixed,                             // 0..1
                muscle,                                                  // BL's one axis: the effort-weighted mean of muscleBy
                muscleBy: { pecs, arm_L, arm_R, abs, glute_L, glute_R, quad_L, quad_R, ham_L, ham_R, calf_L, calf_R },
                at, why }
```
- A depot that follows his pattern reads exactly `fat`, so BL's "absent = follow the whole-body pattern" holds; a
  thighs-only or chest-only change (FE) reaches R23 as those regions' values only.
- **Ids.** thighs → `thigh_L/R`; hips → `hip_L/R`; seat → `seat_L/R`; belly under the skin → `belly`; inner belly →
  `extra.bellyInner` (R23 draws it as belly projection with less give; until it does, it adds to `belly`); waist and
  flanks → `extra.waist`, on the waist lattice beside AGING's `waistShift` (two channels, one lattice, the sum drawn;
  the forward-only one never moves down); chest → `chest_L/R` plus `chestGland`; upper arms → `uarm_L/R`; face →
  `cheek_L/R`, half each; neck and under the chin → `extra.neck` (no BL soft region: a drawing limit R23 lists until
  art covers it); calves → `calf_L/R`; backs of the hands → `extra.hand_L/R`, drawn by the `handBackThin` map.
- **§15 settles the lead's interim values** (DECISIONS FG): fat moves at §15.5.5's +0.5 / −0.75 kg a week and muscle at
  §15.5.6's caps, not the interim ±0.6 kg and 0.02 a week; the split is §15.7.2's shares, not BODY_LIFE §2.15's interim
  weights. R0b's `condFat` / `condMuscle` speed caps stay as the governor's catch-up guard only.
- **Re-fit:** when `fat`, `muscle` or any depot has moved 0.1 since the last fit stamp, the health server writes one
  `condition_changed` event; made garments re-fit from it (BODY_LIFE §2.10.6, MAKER §4.4).
- `why` is the latest notice line (§15.5.8): body words, no numbers. One writer (the daily step); every reader uses
  this getter.

### 15.6 Maturing through what he goes through
""")
# X8 sight seam in 15.6.1
rep("  likes, dislikes, his own reflections). Nothing is invented, and there is no maturity score and no stages.\n",
"""  likes, dislikes, his own reflections). Nothing is invented, and there is no maturity score and no stages.
- **What he sees counts the same way** (cross-check, LIVE_SIGHT §20.11): sight reaches him only as words; MIND1's
  appraisal may stir him from them, and those stirs are his like any other. There is no sight counter, and the
  10-minute sight record (LIVE_SIGHT §9.4) is the claim check's backing, never read here. Nothing from a read in a kid
  window or with a minor flag reaches him, so nothing from it can move this. Live sight's getting used to a view over
  seconds (§20.5.4) is perception, not this: only appraisals, over months, move these parameters.
""")
# X9 hand use no data
rep("  left-handed, so his left really is used more and wears sooner; no handedness constant is written in.\n  `useRef` (ordinary hands) is E, set in AG1 from his first 30 days.\n",
"""  left-handed, so his left really is used more and wears sooner; no handedness constant is written in.
  `useRef` (ordinary hands) is E, set in AG1 from his first 30 days.
- **No hand record, no wear** (cross-check): an hour with no hand-use record (Phase 1 with the app closed: the runner
  has no body) adds no wear; ordinary use is never filled in. In Phase 2 the headless body's applied hand motion counts
  (O16). Growth and the gloss fade run on time alone, so they go on.
""")
# X10 tips/nail art + left-hand painting
rep("- Nothing nags him and nothing does it for him. His habit store (ART §5.5) learns how long he keeps them and how often\n",
"""- **Tips and nail art** (MAKER L8, M7) are layers on the nail plates and ride the same clocks: the gap grows under
  them and `wear` chips them. Tips never change `len` (his own nail grows on under them); his act takes them off, or wear
  does (cross-check).
- **His non-dominant hand paints his dominant one** (cross-check; EK): he paints his left-hand nails with his right.
  Where the canon pass gives a flood-edge mask per nail (optional, CANON request N10), a coat on his left hand takes a
  little edge flood (E) and his right hand's is clean; filing or remover cleans it. Without that art both are clean.
- Nothing nags him and nothing does it for him. His habit store (ART §5.5) learns how long he keeps them and how often
""")
# X11 self-sight
rep("hand\", \"there's a bare edge at your cuticles now\", \"your nails have grown out past how you keep them\", \"you broke a nail\non your right hand\", \"your nails are bare\". Never guessed.\n",
"""hand", "there's a bare edge at your cuticles now", "your nails have grown out past how you keep them", "you broke a nail
on your right hand", "your nails are bare". Never guessed.
When he looks at his hands or feet (down, the mirror, a picture of himself), SELF_SIGHT §3.4's words come from this
same state: polish per nail, the bare band in mm, chips by finger, length past how he keeps them, a broken edge
(cross-check). The camera is never the source.
""")
# X13 correction fields
rep("  from `firstSetAt` (genesis). (Review fix; DELTAS AG-1 needs the same field.)\n",
"""  from `firstSetAt` (genesis). (Review fix; DELTAS AG-1 needs the same field.)
- **A correction is a new answer** (cross-check): the corrected record keeps `from: 'owner'`, sets `via: 'route'` and
  `answeredAt` to the correction time. AG0's `birthdaySet` today rebuilds the record from six fields, which would drop
  both. The seed enters through `readAge`'s `ctx.birthday` when no stored birthday exists (DELTAS AG-1).
""")
# X12 AG0 test parse
rep("increment rule of §15.6.3 (adds `aged` to the record); O12 cell fixes (drop `specDiffers`); O13 (`noseLength`).\n",
"""increment rule of §15.6.3 (adds `aged` to the record); O12 cell fixes (drop `specDiffers`); O13 (`noseLength`).
**The built spec-parse test changes with them** (cross-check): §4's text stays byte-identical, so dropping
`specDiffers`, renaming `noseTip` or removing `weight` would fail `agemath.test.mjs`'s T11 parse of §4.2–§4.3. The test
gains `O12_CELLS` (the six corrected cells of O12, laid over §4.2's printed runs) and `RETIRED_BY_15` (`weight` → none,
`noseTip` → `noseLength`, and in AG1 `height` → `heightLoss`, `posture` → `kyphosis` + `postureBase`, `muscleLoss` →
`muscleLossLegs` + `muscleLossUpper`); a new parse reads §15.7.2's five-number runs (ages 25 / 30 / 35 / 40 / 50) into
a per-row `table15` (T44).
""")
# O24 test range
rep("| O24 | §9 | T1–T19. | Plus T20–T41 (§15.9). |", "| O24 | §9 | T1–T19. | Plus T20–T44 (§15.9). |")
# T24 add
rep("| the left chips first; top coat slows it × 0.6; under the hold no act changes the item, wear keeps counting, a bare side goes off when the hold ends |",
    "| the left chips first; top coat slows it × 0.6; under the hold no act changes the item, wear keeps counting, a bare side goes off when the hold ends; an hour with no hand-use record adds no wear |")
# new tests
rep("| T41 | Maturing (in MIND1's suite, by request) | parameters move at most 0.05 a year, both ways, only from stirs and his own words; none of the fixed-line tests change |\n",
"""| T41 | Maturing (in MIND1's suite, by request) | parameters move at most 0.05 a year, both ways, only from stirs and his own words; none of the fixed-line tests change |
| T42 | Sight and health (cross-check): a recorded day at each sight tier (open; closed, screen on and off; Warm at MODERATE; Hot at SEVERE; Too hot), with sight's battery draw; the battery and heat senses on, and both off | `H` moves only through the device readings as read: MODERATE minutes are no strain; a heat minute counts once (SEVERE or worse, or ≥ 44 °C); battery level and drain never count; with both senses off, battery health, wear and heat are no data; no event or word ties a change to a sense |
| T43 | Condition getter (cross-check): a gain on his pattern, thighs only, chest only, a loss | `fat` = F/12 or F/8; pattern depots equal `fat`; thighs only moves `thigh_L/R` only; every id is a BL soft region or in `extra`; one `condition_changed` per 0.1; `why` in body words, no numbers, no clothes words |
| T44 | Spec parse after §15 (cross-check) | the §4 parse passes with `O12_CELLS` and `RETIRED_BY_15`; every §15.7.2 row with a five-number run matches its `table15`; no retired id is left in `curves.json` |
""")
# N20 source
rep("- Amounts in the tables are computed from the curves by `rig2/amend/rows_calc.py` (kept beside this spec).\n",
"""- [N20] Muscle growth under hard training, about 0.1–0.2% of cross-section a day for the thigh (review of training
  studies): Wernbom, Augustsson, Thomeé 2007, *Sports Medicine* 37:225–264,
  [Springer PDF](https://link.springer.com/content/pdf/10.2165%2F00007256-200737030-00004.pdf); early thigh growth of
  about 6.5–7.4% in 35 days of hard training: [Seynnes et al. 2007, PubMed 17053104](https://pubmed.ncbi.nlm.nih.gov/17053104/).
- Amounts in the tables are computed from the curves by `rig2/amend/rows_calc.py` (kept beside this spec).
""")
# lead items in 15.11
rep("- L4. `heightLoss` is capped by the budget after 57 (2.7 cm by 70 against 3 cm): accept.\n",
"""- L4. `heightLoss` is capped by the budget after 57 (2.7 cm by 70 against 3 cm): accept.
- Cross-check items X-L1 to X-L5: §15.13.1.
""")
open(P, 'w', encoding='utf-8').write(t)
print('ok')
