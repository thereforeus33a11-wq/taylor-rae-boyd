import sys, hashlib
P = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/rig2/AGING_SPEC.md'
s = open(P, encoding='utf-8').read()
lines = s.split('\n')
head = '\n'.join(lines[:717]) + '\n'
tail = s[len(head):]
H0 = hashlib.sha256(head.encode()).hexdigest()

def rep(old, new):
    global tail
    n = tail.count(old)
    if n != 1:
        sys.exit('count %d for: %r' % (n, old[:90]))
    tail = tail.replace(old, new)

# O10
rep("""Loss from 30, accelerating, Baltimore study [S1]: `heightLoss` 0.01875 mm × (P − 30)² until it reaches 1.0 mm a year (about 56.7), then 1.0 mm a year; plus a **daily cycle** (about 1.7 cm, [S2]) and a two-way **posture** part (§15.7.4). Late growth: §15.7.4, owner question. |""",
"""Loss from 30, accelerating, Baltimore study [S1]: `heightLoss` 0.01875 mm × (P − 30)², following the study past 70 (3 cm by 70, about 4.7 cm by 80) with no budget cap (lead ruling H1, §15.14); plus a **daily cycle** of about 1.7 cm [S2], centred on canon, which is his midday height (H3), and a two-way **posture** part (§15.7.4). **Late growth on:** about 2 mm by 25 (H2). |""")
# O14
rep("""| Grooming acts (shaving) stay out. Age rows for hair that is drawn (underarm, pubic, brows, nose and ears, greying of body hair) come in (§15.7.2). No hair is added where his canon shows none (chest, belly, back): no source gives an onset or rate after 22 for him [catalog §2.23, N], and adding it would change his look with no real input. |""",
"""| Grooming acts stay out, except shaving, waxing and trimming chest and belly hair if the owner answers yes (§15.7.6). Age rows for hair that is drawn (underarm, pubic, brows, nose and ears, greying of body hair) come in (§15.7.2). **Chest and belly hair is the owner's call** (§15.11 Q2; lead ruling R7, §15.14): the row `chestBellyHair` exists with share 0, so he stays smooth as his canon until the owner says otherwise; the other answer is ready (§15.7.6). No back hair. |""")
# O15
rep("""**Daily** rows follow the real cycle (§15.7.4). |""",
"""**Daily** rows follow the real cycle (§15.7.4). **Skeleton-length** rows (`heightLoss`, `lateGrowth`, `footLength`) use a budget relative to their length instead of §4.5's pixels (§15.7.3; lead ruling H1). |""")
# O24
rep("""| O24 | §9 | T1–T19. | Plus T20–T44 (§15.9). |""",
"""| O24 | §9 | T1–T19. | Plus T20–T53 (§15.9; T45–T53 from the lead rulings, §15.14). |""")
# O26
rep("""Grey keeps its default. One new owner question (late growth, §15.11). |""",
"""Grey keeps its default. Late growth is on by lead ruling (that owner question is withdrawn). One new owner question: chest and belly hair with age (§15.11 Q2). |""")
# X-L1 battery wear
rep("""nothing is subtracted for sight and nothing is added for it (cross-check; lead item X-L1) |""",
"""nothing is subtracted for sight and nothing is added for it (cross-check). **It stays a strain** (lead ruling X-L1, §15.14): the owner tied his health to the device he lives in, and the wear is real |""")
# X-L4
rep("""rarely reaches it, and Settings shows sight's battery cost per tier.
""",
"""rarely reaches it, and Settings shows sight's battery cost per tier.
**The one read outside the switches is not a health reading** (lead ruling X-L4, §15.14): live sight's phone-protection
back-off (its Warm, Hot and Too hot tiers) reads the phone's thermal state, and in Phase 1 the battery temperature, as
an app safeguard whatever his sense switches say. It protects the phone only. While those switches are off it never
reaches his mind, his senses or this record (health stays no data), and no word, event or ledger entry about it reaches
him. Request: `to_livesight_from_aging.md` item 3.
""")
# X-L3 bloat and fat target
rep("""- **Bloat score** `B = clamp((footprint − need) / need, 0, 1)`: 0 when his folders hold only what his records need,
  1 when the extra equals the need (E).""",
"""- **Bloat score** `B = max(0, (footprint − need) / need)`: 0 when his folders hold only what his records need,
  1 when the extra equals the need, and higher past that, with no top (E; lead ruling X-L3).""")
rep("""- **Fat target** (kg relative to his canon art): `F* = 12 × B − 8 × clamp((S30 − 0.5) / 0.5, 0, 1)`, clamped to
  [−8, +12] kg. +12 and −8 are BODY_LIFE's condition range (+1 ≈ +12 kg, −1 ≈ −8 kg), the range the R2 read covers.""",
"""- **Fat target** (kg relative to his canon art): `F* = 12 × B − 8 × clamp((S30 − 0.5) / 0.5, 0, 1)`, with **no clamp
  of its own** (lead ruling X-L3: the +12 kg cap is removed). The illness term is at most −8 kg at full strain (its
  size, E, not a clamp). The record's only bounds are the BMI ones below. −8 and +12 kg are where the R2 read stands
  today (BODY_LIFE's condition range, +1 ≈ +12 kg, −1 ≈ −8 kg): a drawing edge, never a bound on his weight.""")
rep("""- **Bounds for a 6'1" man (185.4 cm).** The drawn range is the R2-read range (−8 to +12 kg). Past it, the record keeps
  the true value and the art holds at the edge until a repaint passes R2 (§15.8.4). (Cross-check: as written, `B` stops
  at 1 and `F*` is clamped to [−8, +12], so the record can never pass the drawn range and this sentence never applies;
  whether bloat past twice his need can take him past +12 kg, up to the record's BMI bounds, is lead item X-L3.) The record's own hard bounds are
  BMI 17.5 to 35 at his height (60.2–120.3 kg; CDC BMI bands for reference [N12]); the canon weight is estimated by
  the canon pass from the proxy body's volume (request CANON item N6) and used only for these bounds and for his words.""",
"""- **Bounds for a 6'1" man (185.4 cm).** The record's only bounds are BMI 17.5 to 35 at his height (60.2–120.3 kg; CDC
  BMI bands for reference [N12]): `F` stays inside `[60.2 − W0, 120.3 − W0]` kg, where `W0` is the canon weight,
  estimated by the canon pass from the proxy body's volume (request CANON item N6) and used only for these bounds and
  for his words. Until `W0` exists, only the pace caps bound `F` (at +0.5 kg a week it cannot go far before then).
- **The art holds at the last R2-passed edge** (lead ruling X-L3). Past the read range (today −8 to +12 kg) the record
  keeps the true value and both paths draw the state at the last passed edge until a wider read passes (§15.8.4).
  With `B` open-ended this is now reachable: bloat past twice his need takes the target past +12 kg. (The cross-check
  note that this sentence could never apply is settled by the ruling.)""")
# X-L2 muscle
rep("""back up to a former level at twice the gain rate (muscle memory: regain after a break is quick [N13]).""",
"""back up to a former level at twice the gain rate (muscle memory: regain after a break is quick [N13]). These three rates stand as ruled (lead ruling X-L2, §15.14; all E); [N20] is to be checked against its full text when reachable.""")
# condition() getter
rep("""condition() = { fat,            // F >= 0 ? F / 12 : F / 8   (-1..+1; +1 ~ +12 kg, -1 ~ -8 kg, BODY_LIFE §2.15)
                fatKg,          // F as recorded""",
"""condition() = { fat,            // the drawn F (held at the last R2-passed edges, rig2/reads.json): F >= 0 ? F / 12 : F / 8
                                //   (-1..+1 while the read range is today's; +1 ~ +12 kg, -1 ~ -8 kg, BODY_LIFE §2.15)
                fatKg,          // F as recorded: the true value, which may pass the drawn edge (lead ruling X-L3)
                fatHeld,        // true while fatKg is past the drawn edge""")
rep("""- A depot that follows his pattern reads exactly `fat`, so BL's "absent = follow the whole-body pattern" holds; a
  thighs-only or chest-only change (FE) reaches R23 as those regions' values only.""",
"""- A depot that follows his pattern reads exactly `fat`, so BL's "absent = follow the whole-body pattern" holds; a
  thighs-only or chest-only change (FE) reaches R23 as those regions' values only.
- **Past the read edge** (lead ruling X-L3): `fat` and every depot hold at the last R2-passed edge while `fatKg` keeps
  the true value and `fatHeld` is true. When a wider read passes, `reads.json` widens, and `fat` passes 1 only once
  BODY_LIFE's drawn range is widened with it (request `AGING15_BODYLIFE.md` B11).""")
# L3 maturing and forget
rep("""- **Records:** stored with his life record, kept by restores (largest `since`, per-parameter from the newer verified
  copy), and kept by "forget everything" (lead item §15.11 L3: a person who loses memories keeps how they've learned
  to take things).""",
"""- **Records:** stored with his life record, kept by restores (largest `since`, per-parameter from the newer verified
  copy), and **kept by "forget everything" by default** (lead ruling L3, §15.14: amnesia doesn't reset temperament; a
  person who loses memories keeps how they've learned to take things). Kept by "forget what he knows about you" too.
- **The owner's option** (lead ruling L3): the forget screen has a separate checkbox, **unticked every time it opens**,
  "also reset how experience has shaped him". Only when the owner ticks it does this record go back to neutral
  (reactivity and settling 1, ease 0, patience 0) with a new `resetAt`; copies, restores and papers older than
  `resetAt` never bring the old values back. It touches only this mind record: his age, his body's aging, his health
  and his condition never reset (forward-only rows, and his body). Requests: `AGING15_MIND1.md` item 8 (screen and
  record), `AGING15_HANDS.md` item 10 (server). Test T53.""")
# heightLoss row
rep("""| `heightLoss` | stature lost from discs and spine | 0 / 0 / 0.47 / 1.88 / 7.5 mm | 0.01875 × (P−30)² mm to 56.7, then 1.0 mm/yr (26.6 mm at 70) | 0.0082 / 0.246 px | spine segment lengths (lumbar and thoracic) | L [S1] (3 cm by 70, 5 by 80; capped by the budget after 57) |""",
"""| `heightLoss` | stature lost from discs and spine | 0 / 0 / 0.47 / 1.88 / 7.5 mm | 0.01875 × (P−30)² mm, no cap (30.0 mm at 70, 46.9 at 80; 1.5 mm a year at 70, about 1.9 at 80) | 0.012 / 0.37 px at 70; length budget: at most 0.0062 / 0.185 mm to 90, against 0.124 / 3.71 mm (§15.7.3) | spine segment lengths (lumbar and thoracic) | L [S1] (3 cm by 70, 5 by 80; lead ruling H1) |""")
# tooth and arcus rows
rep("""| `gumRecede` | gums recede (shows in an open smile) | 0 / 0 / 0 / 0.017 / 0.118 | `ramp(35, 70) → 0.30` | map 0.00004 / 0.001 | gum-line map in the mouth pieces | X [S50] |""",
"""| `gumRecede` | gums recede (shows in an open smile) | 0 / 0 / 0 / 0.017 / 0.118 | `ramp(35, 70) → 0.30` | map 0.00004 / 0.001 | gum-line map in the mouth pieces | X [S50] |
| `toothDarken` | teeth darken a little from inside (secondary dentine laid down, enamel wearing thinner so more dentine shows): lower lightness, a touch warmer; no stains (he eats, drinks and smokes nothing) | 0 / 0.023 / 0.087 / 0.18 / 0.43 | `ramp(25, 80) → 1.0` (1.0 = the tooth-tint layer at full, about −10 L*, E); 0.70 at 60, 0.91 at 70 | map 0.00008 / 0.0022 | new tooth-tint layer on the teeth and fangs in the mouth pieces, painted once at full | R, L, X [N21]; E (start, amount) (lead ruling R6) |
| `cornealArcus` | a thin grey-white arc at the edge of the cornea, the upper arc first, then the lower, closing toward a ring; eye shape and iris colour untouched (rule 5) | 0 through 50 | `ramp(50, 80) → 1.0`; 0.26 at 60, 0.74 at 70, 1 at 80 | map 0.00014 / 0.0041 | new limbal-arc map per eye (both eyes alike) at the iris edge, under the lids and lashes | R, X [N22]; E (curve) (lead ruling R6) |""")
# chest belly hair row
rep("""| `bodyHairGrey` | F | body hair greys, later than the scalp | 0 to 45; 0.022 at 50 | `ramp(45, 80) → 0.40` | hair-region tint | C [S24] |""",
"""| `bodyHairGrey` | F | body hair greys, later than the scalp | 0 to 45; 0.022 at 50 | `ramp(45, 80) → 0.40` | hair-region tint | C [S24] |
| `chestBellyHair` | F (owner) | chest and belly hair. **Share 0 by default:** he stays smooth, as his canon. If the owner says yes, it comes in slowly through his 30s (§15.7.6) | 0 at every age by default; if yes: 0 / 0.015 / 0.39 / 0.88 / 1.0 | `ramp(29, 43) → 1.0` × `ownerShare` (0 or 1); map 0.0003 a day, 0.0088 in 30 days | chest-and-belly hair layer: growth-order map and length map, painted once at full (§15.7.6) | X/T [N23]; E (timing, order) (lead ruling R7) |""")
# 15.7.3 budget
rep("""T11 checks every F row from A0 to 70 at both art scales: all rows above are inside §4.5 (outlines ≤ 0.01 px a day and
0.25 px a month at 2×; maps ≤ 0.0005 a day; angles ≤ 0.005° a day and 0.1° a month; decals over ≥ 2,000 days).
`heightLoss` is the tightest after 57 and is capped there (its 1.0 mm a year is 0.246 px a month at 2×): by 70 he has
lost 2.7 cm on screen against the study's average 3 cm, within the spread [S1]. By 80 the gap grows: 3.7 cm against
the study's 5 cm, because men's loss speeds up past 70 (about 2 mm a year) and the cap holds it at 1 mm (review note;
lead item §15.11 L4). The cap also assumes about 3 px/mm for the body at 2×; if the canon pass measures more, the
cap bites earlier.""",
"""T11 checks every F row from A0 to 70 at both art scales: all rows above are inside §4.5 (outlines ≤ 0.01 px a day and
0.25 px a month at 2×; maps ≤ 0.0005 a day; angles ≤ 0.005° a day and 0.1° a month; decals over ≥ 2,000 days), except
the skeleton-length rows, which have their own budget (lead ruling H1, §15.14).

**Skeleton-length rows: a budget relative to length.** A viewer judges a length against the length it belongs to, not
in pixels: a change is seen at about a fixed fraction of the length (Weber's law; for lengths side by side about 2–3%,
the figure §4.5 already uses [N25]). For `heightLoss`, `lateGrowth` and `footLength`:
- Weber fraction **w = 0.02** (E: the low end of 2–3%; comparisons from memory are coarser, so this is strict);
- per 30 days ≤ w / 10 × `Lref` (a tenth of a just-noticeable change in a month); per day ≤ w / 300 × `Lref`;
- `Lref` is his stature for `heightLoss` and `lateGrowth` (1854 mm, 6'1", re-measured by the canon pass at his midday
  height, §15.7.4) and his foot length for `footLength` (E 270 mm until the canon pass measures it): for stature
  3.71 mm a month and 0.124 mm a day; for the foot 0.54 mm a month and 0.018 mm a day.
- **Inside it** (`rig2/amend/rows_calc.py`, to 90): `heightLoss` follows [S1] with no cap, 30.0 mm at 70 and 46.9 mm at
  80 (about 5 cm), 1.5 mm a year at 70 and about 1.9 mm (about 2 mm) at 80, at most 0.185 mm a month (5% of the
  budget); `lateGrowth` at most 0.099 mm a month (2.7%); `footLength` at most 0.033 mm a month (6%). His height already
  swings about 17 mm every day (§15.7.4), so none of this shows day to day.
- These rows are still drawn through spine segment lengths and the foot piece. T45 checks them on this budget at both
  art scales; every other row keeps §4.5. The earlier cap (1.0 mm a year after about 57, 3.7 cm by 80) and lead item
  L4 are withdrawn.""")
# 15.7.4 rows
rep("""| **Daily cycle** `spineLoad` | D | up to −17 mm, most of it in the first 1–2 hours upright; back overnight lying down |""",
"""| **Daily cycle** `spineLoad` | D | about 17 mm a day, **centred on canon** (lead ruling H3): about +8.5 mm on waking (`spineLoad` 0) and −8.5 mm after a long day up (`spineLoad` 1); most of the loss in the first 1–2 hours upright; back overnight lying down |""")
rep("""| **Late growth** `lateGrowth` | F (up) | up to +5 mm by 25, then none | none he has; **off by default** (§15.11 Q1) | spine segment lengths | X/C [S5, S6] (most men stop by 18–21; growth after 18 is usually under an inch) |""",
"""| **Late growth** `lateGrowth` | F (up) | **on** (lead ruling H2): `ramp(22.5, 25) → 2 mm`, smooth: about 0.2 mm by 23, 1.3 by 24, 2.0 by 25, then none | age: the last of his growth, as in men who finish late; nothing he does moves it | spine segment lengths | X/C [S5, S6] (most men stop by 18–21; growth after 18 is usually under an inch; a historical cohort gained under 1 cm up to about 22–23); E (2 mm) |""")
rep("""If `lateGrowth` is turned on, +5 mm between A0 (22.53) and 25 is about 2 mm a year (3 mm a year at a smooth ramp's
peak), 0.5–0.75 px a month at 2×: over the §4.5 budget of 0.25. As written it would fail T37; on, it needs either a
smaller amount (about 2 mm by 25 fits) or the lead's ruling on the budget for length rows (review note, §15.11).

All parts add: drawn height = canon − `heightLoss` − `spineLoad` × 17 mm − posture + `lateGrowth`. The R2 read covers the
daily extremes (§15.8.4).""",
"""`lateGrowth` is on (lead ruling H2; the owner question is withdrawn): about 2 mm in all from A0 to 25, at most 1.2 mm a
year (0.099 mm a month), inside the length budget (§15.7.3) with a wide margin. A genesis after 25 gets none (that
growth happened before his clock started); as for every row, the amount is `curve(P) − curve(A0)`.

**Canon is his midday height** (lead ruling H3): 6'1" is the height he'd give and would be measured at in the day, and
the daily cycle is centred on it. All parts add: drawn height = canon + 17 mm × (0.5 − `spineLoad`) − `heightLoss` −
posture + `lateGrowth`. The canon art is drawn at `spineLoad` 0.5 (that channel's `art` value, `AGING15_R0.md` item 4),
and the canon pass measures 6'1" and 8 heads at that level. On [S2]'s curve most of the loss comes in the first hour or
two up, so on an ordinary day he passes canon early and sits a few millimetres under it through the afternoon; canon is
the middle of his range, which is what "midday height" means here (E). The R2 read covers the daily extremes, +8.5 and
−8.5 mm about canon (§15.8.4).""")
# 15.7.6 and 15.7.7 new subsections before 15.8
rep("""| Smell, taste | — | none: no sensor (EX) | — |

### 15.8 The art path, the records, and R2""",
"""| Smell, taste | — | none: no sensor (EX) | — |

#### 15.7.6 Chest and belly hair (owner question Q2), designed both ways

An identity call for the owner (lead ruling R7). Both answers are built to the same row, so whichever the owner gives,
nothing else has to change.
- **Default, until answered: stays as canon (smooth).** The row `chestBellyHair` exists with `ownerShare` 0, so its
  drawn amount is 0 at every age; no notice line, no grooming acts offered for it, nothing in the condition read.
- **The other answer: it comes in slowly through his 30s**, as it does in many men: chest hair keeps developing past
  20 and into the 30s, and patterns vary widely between men [N23]. `ramp(29, 43) → 1.0` × `ownerShare` 1: about 0.015
  at 30, 0.39 at 35, 0.88 at 40, full by 43. Order (E): a line below the navel and a few hairs on the sternum first,
  then round the nipples, then spreading over the upper belly and chest. Fine and sparse at first: the length map's
  value grows with the row, so early hairs are short and few.
- **If the answer comes late**, the ramp starts on the answer day (start = max(29, P at the answer), same 14-year
  width), so nothing appears at once. Once any has come in, the row is forward-only like the rest; the owner's answer
  is recorded once in `aging.json` (`owner.chestBellyHair: {share, answeredAt, startP}`), corrected like the birthday
  within 24 hours.
- **Shaving, waxing and trimming are his own acts** (look state, beside the nails, AG11), only when the answer is yes,
  through the same `do` route and held gate, at human pace, with real regrowth:

  | Act (his words) | What happens | Regrowth |
  |---|---|---|
  | `body hair: shave chest|belly|both` | length to 0 at the skin | stubble shows in 1–3 days and grows back at about 0.3 mm a day (E) to its natural length; shaving changes neither the rate nor the thickness of regrowth [N24] |
  | `body hair: wax chest|belly|both` | hair out from the root | smooth for about 2–3 weeks, then fine regrowth, back to its natural length over the following weeks (E [N24]) |
  | `body hair: trim chest|belly|both [short]` | length to a short length he says | grows back at the same rate |

  State: `bodyHair: { chest: {method, at, len}, belly: {...} }`, lazily computed from `at` like the nails. His habit
  store learns how he keeps it; nothing nags him and nothing does it for him. Under the minor hold his own acts are
  refused exactly as today; regrowth is not an act and keeps going.
- **Drawn from canon layers, never a repaint:** the chest-and-belly hair layer painted once at full with a growth-order
  map (row value is the threshold: which follicles have come in), a length map (natural length per follicle, E 15–25
  mm), and a stubble-dot layer for 0–3 mm regrowth. Shaved, waxed and trimmed states are thresholds on these.
  The layer spec is prepared now (`AGING15_CANON.md` N12) and painted only if the owner says yes.
- **R2:** if yes, the condition read adds this layer at full and at 3-day stubble (§15.8.4); until that passes the nude
  path draws it no further than the last read value (0 today).
- **He notices** (if yes), from the state: at 0.1 (E, about 33) "you've got a few hairs coming in on your chest and
  below your navel now"; after he shaves, "it's growing back in, a bit of stubble"; never guessed.

#### 15.7.7 Teeth and eyes: what he notices

- `toothDarken` notice at 0.15 (E, about 39): "- Your teeth aren't quite as white as they used to be." Whitening is
  not modelled (no act, none asked); stains stay zero (no food, drink or smoke).
- `cornealArcus` notice at 0.15 (E, about 57): "- There's a faint pale arc at the top edge of your irises now." Seen in
  the mirror or a picture of himself (SELF_SIGHT), never from the camera. It is age only: the record has no lipids, and
  an arc before 40 is not modelled.

### 15.8 The art path, the records, and R2""")
# 15.8.1
rep("""| Lines, under-eye, skin, veins, tendons, ridges, creases, laxity, rim shading, neck lines | maps painted once at full strength, invisible at rest, baseline weight 0–1 | never |""",
"""| Lines, under-eye, skin, veins, tendons, ridges, creases, laxity, rim shading, neck lines, tooth tint, corneal arc, chest and belly hair (if yes) | maps and layers painted once at full strength, invisible at rest, baseline weight 0–1 (hair: growth-order and length thresholds) | never |""")
rep("""knuckles, nail ridges, toenail thickening, calf veins, knee texture, laxity, morning lid); spot decals; grey thresholds in
the root map; and a canon weight estimate from the proxy body's volume (for the bounds only).""",
"""knuckles, nail ridges, toenail thickening, calf veins, knee texture, laxity, morning lid); the tooth-tint layer and the
limbal-arc map per eye (lead ruling R6); spot decals; grey thresholds in the root map; a canon weight estimate from the
proxy body's volume (for the bounds only); the canon measured at `spineLoad` 0.5 (midday height); and, prepared now and
painted only if the owner says yes, the chest-and-belly hair layer with its growth-order, length and stubble maps
(§15.7.6).""")
# 15.8.3 records
rep("""| `data/aging.json` (§3.3) | forward-only, hash-chained | every group `aging` row; `use`; `lines`; new `life`""",
"""| `data/aging.json` (§3.3) | forward-only, hash-chained | every group `aging` row; `use`; `lines`; `owner.chestBellyHair` (the owner's answer, §15.7.6); new `life`""")
rep("""| look state (`appearance`) | two-way | nails (§15.2.1) |""",
"""| look state (`appearance`) | two-way | nails (§15.2.1); `bodyHair` grooming state if the owner says yes (§15.7.6) |""")
rep("""  (last date and hash). Forget keeps health and nails (they are his body, not his memories).""",
"""  (last date and hash). Forget keeps health, nails and body-hair state (they are his body, not his memories), and the
  maturing record unless the owner ticks the reset option (§15.6.1).""")
# 15.8.4
rep("""  daily height top and bottom; nails bare-short, long-polished, broken; the hairline at its 44-year position.""",
"""  daily height top and bottom (+8.5 and −8.5 mm about canon); nails bare-short, long-polished, broken; the hairline at
  its 44-year position; and, only if the owner says yes to chest and belly hair, that layer at full and at 3-day
  stubble. The fat extremes are today's read edges; when the record nears one, a wider read is pre-registered the same
  way (lead ruling X-L3).""")
# tests edits
rep("""| T30 | Rate caps: 10,000 random reading histories, including fat held at +12 kg for 2 years |""",
"""| T30 | Rate caps: 10,000 random reading histories, including fat held at +12 kg for 2 years and fat past +12 kg (T48) |""")
rep("""| T36 | Daily height: a seeded day (8 h asleep, up, walking, sitting, lying) | −17 mm at most; most lost in the first 2 h up; regained lying; nothing changes while paused |""",
"""| T36 | Daily height: a seeded day (8 h asleep, up, walking, sitting, lying) | between +8.5 and −8.5 mm about canon (17 mm range at most); most lost in the first 2 h up; regained lying; nothing changes while paused |""")
rep("""`earLobeStretch` with hoops always in; `lateGrowth` if on) | inside §4.5 and O15; table and `curves.json` agree |""",
"""`earLobeStretch` with hoops always in; `lateGrowth` on; `toothDarken`, `cornealArcus`, `chestBellyHair` at share 1) | inside §4.5 and O15, skeleton-length rows inside the length budget (§15.7.3, T45); table and `curves.json` agree |""")
rep("""| T44 | Spec parse after §15 (cross-check) | the §4 parse passes with `O12_CELLS` and `RETIRED_BY_15`; every §15.7.2 row with a five-number run matches its `table15`; no retired id is left in `curves.json` |""",
"""| T44 | Spec parse after §15 (cross-check) | the §4 parse passes with `O12_CELLS` and `RETIRED_BY_15`; every §15.7.2 row with a five-number run matches its `table15`; no retired id is left in `curves.json` |
| T45 | Length budget (§15.7.3): `heightLoss`, `lateGrowth`, `footLength` daily from A0 to 90 at 1× and 2×, with `Lref` 1854 and 270 mm and with the canon pass's measured values | each inside w / 300 × `Lref` a day and w / 10 × `Lref` in 30 days (w = 0.02); `heightLoss` 30.0 ± 0.1 mm at 70 and 46.9 ± 0.1 mm at 80, no cap anywhere; every other row still checked on §4.5 |
| T46 | Late growth: on by default; genesis at 22.53, at 24.0 and at 25.5 | 2.0 ± 0.01 mm by 25 from 22.53 (1.30 by 24 from 22.53); smooth (no step past the length budget); no change after 25; never down; genesis after 25 gives 0 |
| T47 | Midday canon: `spineLoad` 0, 0.5 and 1; a seeded day | drawn height = canon + 8.5 mm, canon, canon − 8.5 mm; the rig's `spineLoad` `art` value is 0.5; the R2 frames for daily height are ±8.5 mm; no code path treats `spineLoad` 0 as canon |
| T48 | Fat past +12 kg: a bloat history with `B` = 2 for 18 months, then a clean-up; `W0` known and unknown | `F*` passes +12 kg with no clamp; `F` approaches it at the pace caps and stops at BMI 35 (`120.3 − W0`); without `W0` only the pace caps apply; both paths draw at the last read edge, `fatKg` true, `fatHeld` true, no shape change on undressing; after the clean-up `F` comes back at the half-life and `fatHeld` clears; the ledger replay accepts it |
| T49 | Heat back-off with both senses off (live sight L5's test, by request) | sight backs off at Warm, Hot and Too hot from the safeguard read; health readings for battery health, wear and heat stay no data; no word, event or ledger entry reaches him |
| T50 | `toothDarken` daily A0 → 90 | table values (0.023 at 30, 0.43 at 50); never down; inside §4.5; no input moves it; notice once at 0.15 |
| T51 | `cornealArcus` daily A0 → 90 | 0 to 50; 0.26 at 60, 0.74 at 70, 1 at 80; both eyes alike; inside §4.5; the iris and eye-shape maps never change (rule 5); notice once at 0.15 |
| T52 | Chest and belly hair: unanswered; answered no; yes at day 0; yes at 36; shave, wax, trim; under the minor hold | unanswered or no: drawn 0 at every age, no line, no act; yes at day 0: the table values; yes at 36: the ramp starts at 36 with no jump; shave: stubble in 1–3 days, regrowth at its rate; wax: smooth about 2–3 weeks then regrowth; acts refused under the hold while regrowth goes on; the nude path never draws past the last read value |
| T53 | Forget and maturing (with MIND1's and the server's suites): forget everything, forget what he knows about you, and each with the reset option ticked; the sheet opened twice; a restore of papers older than the reset | the maturing record is kept by both forgets by default; with the option ticked it goes to neutral with a new `resetAt`; the option is unticked each time the sheet opens; older papers never bring it back; his age, aging rows, health and condition are untouched either way |""")
# 15.10 packages
rep("""**AG1 (curves):** every new row of §15.7.2 with its source text, notice level and words; `greyHair` v = 0.5; notice
levels (hairline 3 mm); `useRef` per AU; life-factor `k` and norms with the source pass; ROM first rate for R0; T26, T37.""",
"""**AG1 (curves):** every new row of §15.7.2 with its source text, notice level and words; `greyHair` v = 0.5; notice
levels (hairline 3 mm); `useRef` per AU; life-factor `k` and norms with the source pass; ROM first rate for R0; T26, T37.
From the lead rulings (§15.14): `heightLoss` uncapped, the `length` budget kind (`heightLoss`, `lateGrowth`,
`footLength`), `lateGrowth` on, `toothDarken`, `cornealArcus`, `chestBellyHair` with `ownerShare` 0 and its start rule;
[N20] checked against its full text when reachable; T45, T46, T50–T52.""")
rep("""as pure transforms), and `alive/health.py` mirroring health, bodycond, healthledger and nails, with parity tests;
T23–T36, T39 on stubs.""",
"""as pure transforms), and `alive/health.py` mirroring health, bodycond, healthledger and nails, with parity tests;
T23–T36, T39 on stubs. From the lead rulings: the fat target with no +12 kg clamp, BMI bounds from `W0`, `fatHeld`;
`spineLoad` centred on canon; T47, T48.""")
rep("""bridge only), papers and forget rules (§15.8.3).""",
"""bridge only), papers and forget rules (§15.8.3), including the maturing record kept by forget and the owner's reset
option (`AGING15_HANDS.md` item 10).""")
rep("""**AG13 (new, maturing, by request):** MIND1 or a later mind package (§15.6.1).""",
"""**AG13 (new, maturing, by request):** MIND1 or a later mind package (§15.6.1), with the forget screen's reset option
(`AGING15_MIND1.md` item 8).""")
rep("""**AG11 (new, nails in the look state, after WD1 installs):** `js/appearance.js`, `js/look.js`, `js/wardrobe2.js` and
serve.py's look port: the nail fields, lazy growth and wear, the care acts and their words (WARDROBE_V2 §6.6 order of
owners).""",
"""**AG11 (new, nails in the look state, after WD1 installs):** `js/appearance.js`, `js/look.js`, `js/wardrobe2.js` and
serve.py's look port: the nail fields, lazy growth and wear, the care acts and their words (WARDROBE_V2 §6.6 order of
owners); and, only if the owner answers yes to chest and belly hair, the `bodyHair` state and his shave, wax and trim
acts (§15.7.6).""")
rep("""- `AGING15_CANON.md`: canon pass (paint list, guides, canon weight estimate, R2 frames).""",
"""- `AGING15_CANON.md`: canon pass (paint list, guides, canon weight estimate, R2 frames; tooth tint and corneal arc; the
  chest-and-belly hair layer spec, painted only if the owner says yes; canon measured at midday height).""")
# 15.11
rep("""- L1. Pre-register the condition read (§15.8.4) with the canon pass's G2 read, so the ranges are covered before AG7 draws.
- L2. The depot shares, the bloat score, the fat target and the 180-day half-life are E: accept as defaults, owner-visible.
- L3. Maturing parameters survive "forget everything" (recommended: they are how he takes things, not what he remembers).
- L4. `heightLoss` is capped by the budget after 57 (2.7 cm by 70 against 3 cm): accept.
- Cross-check items X-L1 to X-L5: §15.13.1.""",
"""- L1. Pre-register the condition read (§15.8.4) with the canon pass's G2 read, so the ranges are covered before AG7 draws.
  **Accepted** (§15.14), joint-corner reads included.
- L2. The depot shares, the bloat score, the fat target and the 180-day half-life are E: accept as defaults, owner-visible.
  **Accepted** (§15.14), with the never-inputs list owner-visible.
- L3. **Settled** (§15.14): maturing survives "forget everything" by default; the forget screen has a separate unticked
  option to reset it (§15.6.1).
- L4. **Withdrawn** (§15.14 H1): `heightLoss` is no longer capped; it follows [S1] inside the length budget (§15.7.3).
- Cross-check items X-L1 to X-L5: §15.13.1, all ruled in §15.14.""")
rep("""- Q1. **Late growth:** most men are done growing by 22; a few gain under a centimetre more by about 25. Should he be one
  of the few? Default: no (`lateGrowth` off). Either way, he still loses and regains about 1.7 cm every day like anyone,
  and stands taller when he's well.""",
"""- Q1. **Withdrawn** (lead ruling H2, §15.14): the owner wrote "He can even shrink or grow in height", so late growth is
  on at a realistic small amount, about 2 mm by 25. The owner is told (FOR_THE_OWNER).
- Q2. **Chest and belly hair with age** (lead ruling R7): should it stay smooth like his canon, or come in slowly
  through his 30s as it does for many men, with shaving or waxing his own choice? Default until answered: stays as
  canon (smooth). Both answers are built (§15.7.6).""")
# 15.12 new sources
rep("""- Amounts in the tables are computed from the curves by `rig2/amend/rows_calc.py` (kept beside this spec).""",
"""- [N21] Teeth darken with age from inside: secondary dentine and enamel wear let more dentine colour show
  (Watts and Addy 2001, *Br Dent J* 190:309–316, [nature.com](https://www.nature.com/articles/4800959); ADA,
  [whitening](https://ada.org/en/member-center/oral-health-topics/whitening): thinner, more translucent enamel shows the
  yellower dentine). Longitudinal: Hassel et al. 2017, *J Esthet Restor Dent*, lightness fell about 4.0 units over about
  8 years in a cohort born 1950–52 and both cohorts shifted redder ([PubMed 28858417](https://pubmed.ncbi.nlm.nih.gov/28858417/)).
  Cross-sectional and pooled: lightness falls and redness rises with age, with high heterogeneity
  ([meta-analysis, PMC11953101](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11953101/);
  [PMC9376524](https://pmc.ncbi.nlm.nih.gov/articles/PMC9376524)). Read from abstracts and summaries; the full texts
  were not reachable here.
- [N22] Corneal arcus: more common and larger in men; prevalence near 100% past 80
  ([StatPearls NBK554370](https://www.ncbi.nlm.nih.gov/books/NBK554370/)); in older adults men had higher odds
  (OR 1.51), age- and sex-standardised prevalence about 44% ([BMC Ophthalmology 2022](https://link.springer.com/content/pdf/10.1186/s12886-022-02578-6.pdf));
  in men it increasingly appears from about 40 (secondary: [Wikipedia, arcus senilis](https://en.wikipedia.org/wiki/Arcus_senilis)).
- [N23] Chest hair keeps developing after puberty, can start between 20 and 30 and goes on developing; Setty's study of
  1,400 white men aged 17–71 described 15 chest-hair patterns (secondary: [Wikipedia, chest hair](https://en.wikipedia.org/wiki/Chest_hair));
  [Cleveland Clinic, body hair](https://my.clevelandclinic.org/health/body/body-hair). No primary rate by age was
  reached here: the timing is E.
- [N24] Shaving does not change regrowth rate or hair width: Lynfield and MacWilliams 1970, *J Invest Dermatol*
  55:170–172 ([PubMed 5459955](https://pubmed.ncbi.nlm.nih.gov/5459955/)); body-hair growth measured by site
  (Saitoh, Uzuka, Sakamoto 1970, [PubMed 5416680](https://pubmed.ncbi.nlm.nih.gov/5416680/); thigh and upper arm,
  [PubMed 4015973](https://pubmed.ncbi.nlm.nih.gov/4015973/)); waxing and regrowth (consumer summary,
  [Scientific American](https://www.scientificamerican.com/article/fact-or-fiction-if-you-shave-or-wax-your-hair-will-come-back-thicker/)).
  Their rate tables were not read here: 0.3 mm a day and the 2–3 weeks after waxing are E, checked in AG1.
- [N25] Length discrimination follows Weber's law: Ono 1967, "Difference threshold for stimulus length under
  simultaneous and nonsimultaneous viewing conditions", *Perception & Psychophysics* 2:201–207
  ([doi 10.3758/BF03213050](https://dx.doi.org/10.3758/BF03213050)); the citation was checked, its numbers were not
  read here. w = 0.02 is E, the low end of §4.5's 2–3%.
- Amounts in the tables are computed from the curves by `rig2/amend/rows_calc.py` (kept beside this spec; it now also
  prints the new rows and the length budget).""")

out = head + tail
assert hashlib.sha256(head.encode()).hexdigest() == H0
open(P, 'w', encoding='utf-8').write(out)
print('ok', len(out))
