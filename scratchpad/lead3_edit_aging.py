import sys
P = sys.argv[1]
s = open(P, encoding='utf-8').read()
head717 = ''.join(s.splitlines(True)[:717])
R = []
def r(old, new):
    R.append((old, new))

# ---- O10
r("""`heightLoss` 0.01875 mm × (P − 30)², following the study past 70 (3 cm by 70; 46.9 mm by 80, about 3 mm under [S1]'s 5 cm, E) with no budget cap (lead ruling H1, FR 5, §15.14); plus a **daily cycle** of about 1.7 cm [S2], centred on canon at `spineLoad` 0.5, which the model reaches about 1 h after waking; he is 7–8 mm under canon from mid-morning on, so "canon is his midday height" and "centred" (H3) cannot both hold, and the lead chooses (§15.7.4, §15.14); and a two-way **posture** part (§15.7.4).""",
  """`heightLoss` 0.01875 mm × (P − 30)² + 0.03125 mm × max(0, P − 70)², following the study (3 cm by 70, 5.0 cm by 80, about 2 mm a year through the 70s) with no budget cap (lead rulings H1, FR 5, and FV, §15.14); plus a **daily cycle** of about 1.7 cm [S2] with canon 6'1" as his midday height (lead ruling FV, H3 reading B): canon is drawn at `spineLoad` `s_c` = 0.9375 (4 h up), so he wakes about 16 mm taller, settles in the first hours, and is about 1 mm under canon by evening (§15.7.4); and a two-way **posture** part (§15.7.4).""")
# ---- O15
r("""**Skeleton-length** rows (`heightLoss`, `lateGrowth`, `footLength`) use a budget relative to their length instead of §4.5's pixels (§15.7.3; lead ruling H1). |""",
  """**Skeleton-length** rows (`heightLoss`, `lateGrowth`) use a budget relative to their length instead of §4.5's pixels (§15.7.3; lead ruling H1). `footLength` stays on §4.5's pixels (lead ruling FV): the foot lengthens from the arch and soft tissue, not bone. |""")
# ---- O24
r("""T11 (§9) checks the skeleton-length rows (`heightLoss`, `lateGrowth`, `footLength`) with the `length` measure kind (§15.7.3, T45; DELTAS AG-36), not §4.5's pixels; every other row keeps §4.5. |""",
  """T11 (§9) checks the skeleton-length rows (`heightLoss`, `lateGrowth`) with the `length` measure kind (§15.7.3, T45; DELTAS AG-36), not §4.5's pixels; every other row, `footLength` included (lead ruling FV), keeps §4.5. |""")
# ---- §15.7.2 heightLoss row
r("""| 0.01875 × (P−30)² mm, no cap (30.0 mm at 70, 46.9 at 80; 1.5 mm a year at 70, about 1.9 at 80) | 0.012 / 0.37 px at 70; length budget: at most 0.0062 / 0.185 mm to 90, against 0.124 / 3.71 mm (§15.7.3) | spine segment lengths (lumbar and thoracic) | L [S1] (3 cm by 70, 5 by 80; lead ruling H1) |""",
  """| 0.01875 × (P−30)² + 0.03125 × max(0, P−70)² mm, no cap (30.0 mm at 70, 50.0 at 80; 1.5 mm a year at 70, 2.0 at 75, 2.5 at 80, so 2.0 a year on average through the 70s) | 0.012 / 0.37 px at 70; length budget: at most 0.0096 / 0.288 mm to 90, against 0.124 / 3.71 mm (§15.7.3) | spine segment lengths (lumbar and thoracic) | L [S1] (3 cm by 70, 5 by 80; lead rulings H1, FV) |""")
# ---- footLength row
r("""| `ramp(45, 60) → 4 mm` (about half a men's size; half a veteran cohort went up a size, mostly 45–60) | foot piece scale;""",
  """| `ramp(45, 60) → 4 mm` (about half a men's size; half a veteran cohort went up a size, mostly 45–60); on §4.5's pixel rule like every other row, not the length budget (lead ruling FV: the foot lengthens as the arch lowers and the soft tissue spreads, not from bone): at most 0.0033 px a day and 0.099 px in 30 days at 2× | foot piece scale;""")
# ---- §15.7.3
r("""the figure §4.5 already uses [N25]). For `heightLoss`, `lateGrowth` and `footLength`:""",
  """the figure §4.5 already uses [N25]). For `heightLoss` and `lateGrowth`:""")
r("""- `Lref` is his stature for `heightLoss` and `lateGrowth` (1854 mm, 6'1", re-measured by the canon pass at `spineLoad`
  0.5, §15.7.4) and his foot length for `footLength` (E 270 mm until the canon pass measures it): for stature
  3.71 mm a month and 0.124 mm a day; for the foot 0.54 mm a month and 0.018 mm a day.""",
  """- `Lref` is his stature (1854 mm, 6'1", re-measured by the canon pass at his midday `spineLoad` `s_c` = 0.9375,
  §15.7.4): 3.71 mm a month and 0.124 mm a day.
- **`footLength` is not in this budget** (lead ruling FV). A foot lengthens with age because the arch lowers and the
  soft tissue spreads, not because bone grows, so it is not a skeleton length. It is back on §4.5's visibility rule
  like every other row: at most 0.0033 px a day and 0.099 px in 30 days at the 2× art, inside 0.01 and 0.25.""")
r("""- **Inside it** (`rig2/amend/rows_calc.py`, to 90): `heightLoss` follows [S1] with no cap, 30.0 mm at 70 and 46.9 mm at
  80 (about 5 cm), 1.5 mm a year at 70 and about 1.9 mm (about 2 mm) at 80, at most 0.185 mm a month (5% of the
  budget); `lateGrowth` at most 0.099 mm a month (2.7%); `footLength` at most 0.033 mm a month (6%). His height already
  swings about 17 mm every day (§15.7.4), so none of this shows day to day. A pure quadratic from 30 cannot hit both
  [S1] points, 30 mm at 70 (k = 0.01875) and 50 mm at 80 (k = 0.02); k is set by 70, so 80 is about 3 mm short (E, O10).
- These rows are still drawn through spine segment lengths and the foot piece. T45 checks them on this budget at both""",
  """- **Inside it** (`rig2/amend/rows_calc.py`, to 90): `heightLoss` follows [S1] with no cap, 30.0 mm at 70 and 50.0 mm at
  80, 1.5 mm a year at 70, 2.0 at 75 and 2.5 at 80 (2.0 a year on average through the 70s), at most 0.288 mm a month
  to 90 (7.8% of the budget); `lateGrowth` at most 0.099 mm a month (2.7%). His height already swings about 17 mm every
  day (§15.7.4), so none of this shows day to day. The curve is 0.01875 × (P − 30)², which gives 30 mm at 70, plus
  0.03125 × max(0, P − 70)², which adds 20 mm more by 80 (lead ruling FV), so it meets both [S1] points (O10).
- These rows are still drawn through spine segment lengths. T45 checks them on this budget at both""")
# ---- §15.7.4 daily cycle row
r("""| about 17 mm a day, **centred on canon** (lead ruling H3): about +8.5 mm on waking (`spineLoad` 0) and −8.5 mm after a long day up (`spineLoad` 1); most of the loss in the first 1–2 hours upright;""",
  """| about 17 mm a day; **canon 6'1" is his midday height** (lead ruling FV, H3 reading B), drawn at `spineLoad` `s_c` = 0.9375: about +16 mm on waking (`spineLoad` 0) and about −1 mm after a long day up (`spineLoad` 1); most of the change in the first 2–3 hours upright;""")
# ---- §15.7.4 paragraphs (slice)
a = s.index("**Canon and the daily cycle** (lead ruling H3, DECISIONS FR 5; one point open, §15.14).")
b = s.index("Clothes ride the skeleton (WV2 bands), so the jeans' hem and waistband\nfollow.")
new_par = """**Canon and the daily cycle** (lead ruling FV: H3 reading B, canon 6'1" is his midday height). All parts add: drawn
height = canon + 17 mm × (`s_c` − `spineLoad`) − `heightLoss` − posture + `lateGrowth`, with `s_c` = 0.9375, the
model's `spineLoad` at noon after waking at 8 am (4 h up; E). The canon art is drawn at `spineLoad` `s_c` (that
channel's `art` and `rest` value, `AGING15_R0.md` item 4), and the canon pass measures 6'1" and 8 heads at that level.

**What this model draws over a day.** With the rise half-time of 1 h upright (E, row above), `spineLoad` = 1 − 0.5^h
after h hours up from 0 on waking, and the drawn height against canon is 17 mm × (0.9375 − `spineLoad`):

| Hours up | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 8 | 16 |
|---|---|---|---|---|---|---|---|---|---|
| `spineLoad` | 0 | 0.50 | 0.75 | 0.875 | 0.9375 | 0.969 | 0.984 | 0.996 | 1.000 |
| Drawn height vs canon | +15.9 mm | +7.4 mm | +3.2 mm | +1.1 mm | 0 | −0.5 mm | −0.8 mm | −1.0 mm | −1.1 mm |

So he wakes about 1.6 cm over 6'1", settles within the first few hours, is 6'1" at midday and about 1 mm under it by
evening; over a 16-hour day his mean `spineLoad` is 0.910 (+0.5 mm). The cycle's limits are +15.9 mm (`spineLoad` 0)
and −1.1 mm (`spineLoad` 1), 17 mm in all, and he gets it back lying down overnight. The R2 read covers them with
frames at +16 and −2 mm about canon (the limits rounded outward to whole millimetres, §15.8.4). The arithmetic is in
§15.14, "Lead rulings FV". """
s_before = s
s = s[:a] + new_par + s[b:]
# ---- §15.7.6 chest and belly hair
r("""- **If the answer comes late**, the ramp starts on the answer day (start = max(29, P at the answer), same 14-year
  width), so nothing appears at once. Once any has come in, the row is forward-only like the rest; the owner's answer
  is recorded once in `aging.json` (`owner.chestBellyHair: {share, answeredAt, startP}`), corrected like the birthday
  within 24 hours.
- **Shaving, waxing and trimming are his own acts** (look state, beside the nails, AG11), only when the answer is yes,""",
  """- **The owner can change the answer at any time** (lead ruling FV), in Settings → His age and health or through the
  lead. The new answer applies from that day forward. The row counts time under a yes: its amount is `ramp(0, 14) → 1.0`
  of the years spent with the answer yes since 29, so a yes from day 0 gives exactly `ramp(29, 43)`, and a yes at 36
  starts the ramp at 36 with nothing appearing at once.
  - A change to no stops new hair from that day. **Hair already grown follows the forward-only rule** (it stays), **and
    he can shave it**: his acts stay open while any has grown.
  - A yes again later picks up from where it stopped, with no jump.
  - Every answer goes into `aging.json` (`owner.chestBellyHair: {share, answeredAt, history}`; the latest answer wins);
    the amount reached is kept in `aged.chestBellyHair` (max-merge, §15.8.3).
- **Shaving, waxing and trimming are his own acts** (look state, beside the nails, AG11), whenever the answer is yes or
  any hair has grown,""")
r("""- **He notices** (if yes), from the state: at 0.1 (E, about 32)""",
  """- **He notices** (once any has come in), from the state: at 0.1 (E, about 32)""")
# ---- §15.7.7
r("""- `toothDarken` notice at 0.15 (E, about 39):""", """- `toothDarken` notice at 0.15 (E, about 38; lead ruling FV):""")
# ---- §15.8.1 paint list
r("""the canon measured at `spineLoad` 0.5 (midday height);""",
  """the canon measured at his midday height (`spineLoad` `s_c` = 0.9375, lead ruling FV);""")
# ---- §15.8.3
r("""`owner.chestBellyHair` (the owner's answer, §15.7.6);""",
  """`owner.chestBellyHair` (the owner's answer, changeable at any time, the latest `answeredAt` wins; §15.7.6);""")
r("""nails (§15.2.1); `bodyHair` grooming state if the owner says yes (§15.7.6)""",
  """nails (§15.2.1); `bodyHair` grooming state once any chest or belly hair has grown (§15.7.6)""")
# ---- §15.8.4
r("""daily height top and bottom (+8.5 and −8.5 mm about canon);""",
  """daily height top and bottom (+16 and −2 mm about canon: the cycle's limits +15.9 and −1.1 mm rounded outward, lead
  ruling FV, §15.7.4);""")
# ---- §15.9 tests
r("""| between +8.5 and −8.5 mm about canon (17 mm range at most); most lost in the first 2 h up;""",
  """| between +15.94 and −1.06 mm about canon (17 mm range at most; inside the R2 frames +16 / −2 mm); most lost in the first 2 h up;""")
r("""| T45 | Length budget (§15.7.3): `heightLoss`, `lateGrowth`, `footLength` daily from A0 to 90 at 1× and 2×, with `Lref` 1854 and 270 mm and with the canon pass's measured values | each inside w / 300 × `Lref` a day and w / 10 × `Lref` in 30 days (w = 0.02); `heightLoss` 30.0 ± 0.1 mm at 70 and 46.9 ± 0.1 mm at 80, no cap anywhere; every other row still checked on §4.5; T11 applies this `length` kind to these three rows (O24) |""",
  """| T45 | Length budget (§15.7.3): `heightLoss` and `lateGrowth` daily from A0 to 90 at 1× and 2×, with `Lref` 1854 mm and with the canon pass's measured value | each inside w / 300 × `Lref` a day and w / 10 × `Lref` in 30 days (w = 0.02); `heightLoss` 30.0 ± 0.1 mm at 70, 38.8 ± 0.1 at 75 and 50.0 ± 0.1 mm at 80, no cap anywhere; every other row, `footLength` included, still checked on §4.5; T11 applies this `length` kind to these two rows (O24) |""")
r("""| T47 | Canon at `spineLoad` 0.5 (H3 open): `spineLoad` 0, 0.5 and 1; a seeded day | drawn height = canon + 8.5 mm, canon, canon − 8.5 mm; the rig's `spineLoad` `art` value is 0.5; the R2 frames for daily height are ±8.5 mm; no code path treats `spineLoad` 0 as canon |""",
  """| T47 | Canon at midday (H3 reading B, lead ruling FV): `spineLoad` 0, 0.5, `s_c` = 0.9375 and 1; a seeded day waking at 8 am | drawn height = canon + 15.94, + 7.44, 0 and − 1.06 mm (± 0.01); canon at 12:00 on the seeded day; the rig's `spineLoad` `art` and `rest` values are 0.9375; the R2 frames for daily height are +16 and −2 mm; no code path treats `spineLoad` 0 or 0.5 as canon |""")
r("""| T48 | Fat past +12 kg: a bloat history with `B` = 2 for 18 months, then a clean-up; `W0` known and unknown | `F*` passes +12 kg with no clamp; `F` approaches it at the pace caps and stops at BMI 35 (`120.3 − W0`); without `W0` only the pace caps apply; both paths draw at the last read edge, `fatKg` true, `fatHeld` true, no shape change on undressing; after the clean-up `F` comes back at the half-life and `fatHeld` clears; the ledger replay accepts it |""",
  """| T48 | Fat past +12 kg (oracle (a), lead ruling FV). Full health (`S30` ≤ 0.5, so the illness term is 0); daily steps as §15.5.5; canon `W0` = 72.0 kg, the test's stand-in until the canon pass's estimate (CANON N6; E: BMI 20.9 at 185.4 cm), so BMI 35 is `F` = 120.3 − 72.0 = +48.3 kg. **Case 1:** `B` = 2 for 3 years, then a clean-up (`B` = 0); run with `W0` 72.0 and with `W0` unknown. **Case 2:** `B` = 5 (`F*` = +60 kg) for 3 years | **Case 1:** `F*` = 12 × 2 = +24 kg with no clamp; `F` passes +12 kg (the old cap) about day 190 and approaches +24 kg without passing it (about 17.9 kg at 1 year, 22.5 at 2, 23.6 at 3); the BMI bound never acts (24 < 48.3), so both runs match; after the clean-up `F` comes back at the half-life and `fatHeld` clears. **Case 2:** `F` reaches 120.3 − `W0` = +48.3 kg (BMI 35) about day 700 (1.9 years) and stays there exactly. **Both:** while `F` is past +12 kg both paths draw at the last read edge, `fatKg` true, `fatHeld` true, no shape change on undressing; the ledger replay accepts every day |""")
r("""| T52 | Chest and belly hair: unanswered; answered no; yes at day 0; yes at 36; shave, wax, trim; under the minor hold | unanswered or no: drawn 0 at every age, no line, no act; yes at day 0: the table values; yes at 36: the ramp starts at 36 with no jump;""",
  """| T52 | Chest and belly hair: unanswered; answered no; yes at day 0; yes at 36; yes at day 0, then no at 38, then yes again at 40; several changes in one day; shave, wax, trim; under the minor hold | unanswered or no: drawn 0 at every age, no line, no act; yes at day 0: the table values; yes at 36: the ramp starts at 36 with no jump; yes then no at 38: the amount holds at its value that day (0.71) and never goes down, no more comes in, his shave, wax and trim acts still work on it; yes again at 40: growth picks up from 0.71 along the ramp, 2 years behind, with no jump; several changes in one day: each is accepted and the last applies from that day;""")
# ---- §15.10
r("""From the lead rulings (§15.14): `heightLoss` uncapped, the `length` budget kind (`heightLoss`, `lateGrowth`,
`footLength`), `lateGrowth` on, `toothDarken`, `cornealArcus`, `chestBellyHair` with `ownerShare` 0 and its start rule;""",
  """From the lead rulings (§15.14): `heightLoss` uncapped with its added term from 70 (FV), the `length` budget kind
(`heightLoss`, `lateGrowth`; `footLength` stays on §4.5, FV), `lateGrowth` on, `toothDarken`, `cornealArcus`,
`chestBellyHair` with `ownerShare` 0 and its answer-any-time rule (FV);""")
r("""`spineLoad` centred on canon; T47, T48.""",
  """`spineLoad` with canon at its midday value `s_c` = 0.9375 (lead ruling FV, H3 reading B); T47, T48 (oracle (a)).""")
# ---- §15.11 Q2
r("""Default until answered: stays as
  canon (smooth). Both answers are built (§15.7.6).""",
  """Default until answered: stays as
  canon (smooth). Both answers are built (§15.7.6). The owner can change the answer at any time; it applies from that
  day forward, hair already grown stays (forward-only) and he can shave it (lead ruling FV).""")
# ---- §15.12 rows_calc note
r("""(kept beside this spec; it now also
  prints the new rows and the length budget).""",
  """(kept beside this spec; it now also
  prints the new rows and the length budget, and since FV the daily-height table and the notice ages).""")
# ---- §15.14 title and intro
r("""### 15.14 Lead rulings (10 Dec, DECISIONS FR)""", """### 15.14 Lead rulings (10 Dec, DECISIONS FR and FV)""")
r("""these rulings, this section wins. Every new value is E unless a source is given; new sources are [N21]–[N25] (§15.12).""",
  """these rulings, this section wins. Every new value is E unless a source is given; new sources are [N21]–[N25] (§15.12).
The FV rulings (H3 reading B and the rest) are applied at the end ("Lead rulings FV"); where an item below says
otherwise, that block wins.""")
# ---- rulings table rows
r("""`heightLoss` follows [S1] past 70 (about 2 mm a year, about 5 cm by 80). L4 is rejected (withdrawn). | O10, O15; §15.7.2 `heightLoss` row; §15.7.3; §15.11 L4; T45; DELTAS AG-22, AG-36; `AGING15_R0.md` item 9; `rows_calc.py`. |""",
  """| `heightLoss` follows [S1] past 70 (about 2 mm a year, 5 cm by 80; FV adds the term 0.03125 × max(0, P − 70)²). L4 is rejected (withdrawn). `footLength` leaves the length budget (FV). | O10, O15; §15.7.2 `heightLoss` row; §15.7.3; §15.11 L4; T45; DELTAS AG-22, AG-36; `AGING15_R0.md` item 9; `rows_calc.py`. |""")
r("""| H3 (FR 5) | Canon 6'1" is his midday height; the daily cycle is centred (about +8.5 / −8.5 mm). **The two halves conflict under the spec's own model; open for the lead** (below). |""",
  """| H3 (FR 5, FV) | Canon 6'1" is his midday height. The two halves of FR 5 conflicted under the spec's own model; **the lead chose reading B** (DECISIONS FV): canon at `spineLoad` `s_c` = 0.9375, about +16 / −1 mm about canon, R2 frames +16 / −2 mm (below, and "Lead rulings FV"). |""")
r("""| R7 (FR 7) | Chest and belly hair with age is the owner's call. Default until answered: stays as canon (smooth). Other answer: it comes in slowly in his 30s; shaving or waxing is his own act. |""",
  """| R7 (FR 7, FV) | Chest and belly hair with age is the owner's call. Default until answered: stays as canon (smooth). Other answer: it comes in slowly in his 30s; shaving or waxing is his own act. FV: the owner can change the answer at any time, from that day forward; hair already grown stays and he can shave it. |""")
# ---- conflict section (slice)
a2 = s.index("#### Conflict in ruling 5 (H3), for the lead")
b2 = s.index("#### What changed in §15 (old → new)")
new_conf = """#### Ruling 5 (H3): reading B (DECISIONS FV)

Ruling 5's last line had two halves, "Canon 6'1\\" is his midday height" and "the daily cycle is centred". Under the
spec's own `spineLoad` model (rise half-time 1 h upright, §15.7.4, E) they could not both hold: a cycle centred on canon
reaches canon about 1 h after waking. The lead chose **reading B** (DECISIONS FV): canon 6'1" is his midday height,
drawn at the model's midday `spineLoad` `s_c`; he wakes about 15–16 mm taller, settles within the first hours, and sits
near canon (−1 to −2 mm by evening). The R2 daily-height frames are about +16 / −2 mm. §15.7.4, §15.8.1, §15.8.4, T36,
T47, DELTAS AG-26, AG-29, AG-44, AG-45, `AGING15_R0.md` item 4, `AGING15_CANON.md` N9 and N11 and
`AGING15_BODYLIFE.md` B4 and B11 now say this; the numbers are in "Lead rulings FV" below.

"""
s = s[:a2] + new_conf + s[b2:]
# ---- historical items: take reading A's wording out
r("""late growth "owner question" → `heightLoss` 0.01875 × (P − 30)² with no cap; the daily cycle
   centred on canon, his midday height; late growth on, about 2 mm by 25.""",
  """late growth "owner question" → `heightLoss` 0.01875 × (P − 30)² with no cap (FV: plus 0.03125 × max(0, P − 70)²);
   the daily cycle about canon, his midday height (FV: reading B); late growth on, about 2 mm by 25.""")
r("""3. **O15** (budgets): one pixel budget for aging rows → skeleton-length rows (`heightLoss`, `lateGrowth`,
   `footLength`) use the length budget of §15.7.3.""",
  """3. **O15** (budgets): one pixel budget for aging rows → skeleton-length rows (`heightLoss`, `lateGrowth`) use the
   length budget of §15.7.3 (FV: `footLength` back on §4.5).""")
r("""no cap (30.0 mm at 70, 46.9 at 80), "0.012 / 0.37 px at 70; length budget …", "lead ruling H1".""",
  """no cap (30.0 mm at 70; FV: 50.0 at 80), "0.012 / 0.37 px at 70; length budget …", "lead ruling H1".""")
r("""18. **§15.7.4 daily cycle row**: "up to −17 mm" → about 17 mm centred on canon, +8.5 mm at `spineLoad` 0 and −8.5 mm at 1.""",
  """18. **§15.7.4 daily cycle row**: "up to −17 mm" → about 17 mm about canon (FV, reading B: +15.9 mm at `spineLoad` 0,
    −1.1 mm at 1).""")
r(""""drawn height = canon − `heightLoss` − `spineLoad` × 17 mm − posture + `lateGrowth`" → "canon + 17 mm × (0.5 −
    `spineLoad`) − `heightLoss` − posture + `lateGrowth`", canon art at `spineLoad` 0.5, measured there.""",
  """"drawn height = canon − `heightLoss` − `spineLoad` × 17 mm − posture + `lateGrowth`" → canon plus the daily offset
    (FV: 17 mm × (`s_c` − `spineLoad`), `s_c` = 0.9375) − `heightLoss` − posture + `lateGrowth`, canon art and its
    measurement at `s_c`.""")
r("""25. **§15.8.4**: daily height "top and bottom" → "+8.5 and −8.5 mm about canon"; chest and belly hair frames if yes;""",
  """25. **§15.8.4**: daily height "top and bottom" → frames about canon (FV: +16 and −2 mm); chest and belly hair frames if yes;""")
r("""26. **§15.9**: T30 adds fat past +12 kg; T36 "−17 mm at most" → "+8.5 to −8.5 mm about canon"; T37""",
  """26. **§15.9**: T30 adds fat past +12 kg; T36 "−17 mm at most" → a range about canon (FV: +15.94 to −1.06 mm); T37""")
r("""T47 (canon at `spineLoad` 0.5, H3 open), T48 (fat past +12 kg),""",
  """T47 (canon at midday; FV: `s_c` = 0.9375), T48 (fat past +12 kg; FV: oracle (a)),""")
r("""30. **Daily cycle vs "midday height"** (H3): §15.7.4's paragraph now prints the model's day (canon about 1 h after
    waking; canon − 7.4 to − 8.0 mm at noon) and both readings; this section's "Conflict in ruling 5" puts the choice to
    the lead, with reading A standing meanwhile; O10 and §15.7.3's `Lref` line say `spineLoad` 0.5 instead of "midday".
    FOR_THE_OWNER matched reading A (replaced by item 39).""",
  """30. **Daily cycle vs "midday height"** (H3): §15.7.4's paragraph printed the model's day and put the choice between
    the two readings to the lead. Settled by FV (reading B); see "Lead rulings FV".""")
r("""39. **FOR_THE_OWNER and H3:** its "When he's 6'1\\"" bullet gave reading A as settled, against DECISIONS FR 5 ("Canon
    6'1\\" is his midday height") and the open point above. The bullet is dropped; the note keeps only what holds under
    both readings (about 1.7 cm lost over every day, back overnight, in its "rest of his body" bullet). "Conflict in
    ruling 5" says so and what it adds once the lead rules.
40. **H3 put to the lead with the numbers** (load 0.5 / 0.875 / 0.9375 / 0.969 at 1 / 3 / 4 / 5 h; 16-hour mean 0.910,
    −7.0 mm; B's range), before the canon pass pre-registers the R2 daily frames; X-L5's recommendation for B noted.
41. **Pointers to the open point:** `AGING15_CANON.md` N9 and N11 and `AGING15_BODYLIFE.md` B4 and B11 gave "midday =
    `spineLoad` 0.5" as fact; each now points to §15.7.4 and this section, as R0 item 4 and DELTAS AG-26 already did; so does DELTAS
    AG-44.
42. **T47's label:** "Midday canon" → "Canon at `spineLoad` 0.5 (H3 open)" in §15.9, item 26 and DELTAS AG-29.""",
  """39. **FOR_THE_OWNER and H3:** its "When he's 6'1\\"" bullet gave one reading as settled before the lead ruled; it was
    dropped. Since FV the note gives reading B in plain words.
40. **H3 put to the lead with the numbers** (load 0.5 / 0.875 / 0.9375 / 0.969 at 1 / 3 / 4 / 5 h; 16-hour mean 0.910),
    before the canon pass pre-registers the R2 daily frames; X-L5's recommendation for B noted. The lead chose B (FV).
41. **Pointers to the open point:** `AGING15_CANON.md` N9 and N11, `AGING15_BODYLIFE.md` B4 and B11, R0 item 4 and DELTAS
    AG-26 and AG-44 pointed here while H3 was open; since FV they state reading B.
42. **T47's label:** relabelled while H3 was open; since FV it is "Canon at midday (H3 reading B)" in §15.9 and DELTAS AG-29.""")
r("""§15.7.3 notes that a
    pure quadratic from 30 cannot hit both 30 mm at 70 (k = 0.01875) and 50 mm at 80 (k = 0.02); k is set by 70 (E, O10).""",
  """§15.7.3 noted that a
    pure quadratic from 30 cannot hit both 30 mm at 70 and 50 mm at 80; FV adds a term from 70 so the curve meets both.""")
r("""36. **`heightLoss` at 80:** O10 says once that the quadratic gives 46.9 mm, about 3 mm under [S1]'s 5 cm (E); "about
    5 cm" elsewhere is that approximation.""",
  """36. **`heightLoss` at 80:** O10 said the quadratic gave 46.9 mm, about 3 mm under [S1]'s 5 cm. Since FV the added term
    gives 50.0 mm.""")
r("""32. **`heightLoss` `max`:** "the curve at 90 (67.5 mm)" brought back a cap after 90. `max` now follows the curve:
    `limits.json` carries the curve at 110 (120 mm),""",
  """32. **`heightLoss` `max`:** "the curve at 90 (67.5 mm)" brought back a cap after 90. `max` now follows the curve:
    `limits.json` carries the curve at 110 (170 mm since FV),""")
r("""34. **T11 and the length kind:** O24 and T45 say T11 checks `heightLoss`, `lateGrowth` and `footLength` with the
    `length` kind,""",
  """34. **T11 and the length kind:** O24 and T45 say T11 checks `heightLoss` and `lateGrowth` (since FV; `footLength` is
    back on §4.5) with the `length` kind,""")

for old, new in R:
    n = s.count(old)
    if n != 1:
        print("COUNT", n, "for:", old[:120]); sys.exit(1)
    s = s.replace(old, new)

# ---- FV block appended at the end of §15.14 (end of file)
fv = open(sys.argv[2], encoding='utf-8').read()
if not s.endswith('\n'):
    s += '\n'
s += '\n' + fv
assert ''.join(s.splitlines(True)[:717]) == head717
open(P, 'w', encoding='utf-8').write(s)
print("ok", len(R), "replacements")
