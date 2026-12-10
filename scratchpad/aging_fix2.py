import sys
p = sys.argv[1]
t = open(p, encoding='utf-8').read()
R = []
def r(old, new): R.append((old, new))

r("""- The curve is a function of `P` only (and, for lines, his own use, §5). Shapes used: `ramp(a, b)` = 0 before age a,
  rising smoothly (smoothstep) to 1 at age b; `lin(r)` = r per year from day 0.""",
"""- The curve is a function of `P` only (and, for lines, his own use, §5). Shapes used: `ramp(a, b)` = 0 before age a,
  rising smoothly (smoothstep, `3x² − 2x³`) to 1 at age b and flat after; `ramp(a, b) → v` = that times v (the amount
  at age b); `lin(r)` = r per year from day 0. The amounts in the tables are computed from the curves (rounded), not
  the other way round; where the first draft listed hand-set amounts that the curves didn't give, the top value `v`
  was set so the amount at 40 is the draft's, and the earlier ages were recomputed (review fix).""")

# face table rows
r("""| outline in 0.1 / 0.25 / 0.4 / 0.8 / 1.2 mm | `ramp(22, 45)` scaled to 1.6 mm at 45 |""",
  """| outline in 0.07 / 0.27 / 0.45 / 0.96 / 1.41 mm | `ramp(22, 45) → 1.6 mm` |""")
r("""cheek-hollow map (AU35 map) baseline 0 / 0.01 / 0.03 / 0.08 / 0.15 |""",
  """cheek-hollow map (AU35 map) baseline = 0.106 per mm of this row: 0.008 / 0.03 / 0.05 / 0.10 / 0.15 |""")
r("""| 0 until 35, then 0.2 mm by 40 | `ramp(35, 55)` |""", """| 0 until 35, then 0.2 mm by 40 | `ramp(35, 55) → 1.28 mm` |""")
r("""| 0.2 / 0.4 / 0.5 / 0.8 / 1.0 mm | `ramp(22, 45)` to 1.2 mm | chin piece offset forward-down in the head frame (a 0.3–0.6 px change at face scale over years); chin-shadow tint +0.02 at 30 |""",
  """| 0.06 / 0.20 / 0.34 / 0.72 / 1.06 mm | `ramp(22, 45) → 1.2 mm` | chin piece offset forward-down in the head frame (about 0.5 px at face scale by 30, 1.7 px by 40); chin-shadow tint = 0.06 per mm of this row (+0.02 at 30) |""")
r("""| shading weight 0 / 0.02 / 0.03 / 0.05 / 0.06 | follows `midfaceFatLoss` × 0.6 |""",
  """| shading weight 0.003 / 0.012 / 0.019 / 0.041 / 0.06 | 0.0427 × `midfaceFatLoss` (mm) |""")
r("""| texture map weight 0.03 / 0.06 / 0.08 / 0.13 / 0.18; skin specular −3% / −6% / −8% / −13% / −18% | `lin(0.01/yr)` on specular; texture `ramp(22, 60)` |""",
  """| texture map weight 0.007 / 0.026 / 0.045 / 0.11 / 0.18; skin specular −3% / −6% / −8% / −13% / −18% | `lin(0.01/yr)` on specular; texture `ramp(22, 60) → 0.39` |""")
r("""| base 0 / 0.01 / 0.03 / 0.10 / 0.18 at average use | `ramp(27, 50)` × use factor (§5.1) |""",
  """| base 0 / 0.002 / 0.014 / 0.084 / 0.18 at average use | `ramp(27, 50) → 0.30` × use factor (§5.1) |""")
r("""| 0 / 0.01 / 0.02 / 0.08 / 0.15 | `ramp(28, 50)` × use (AU6, AU12) per side |""",
  """| 0 / 0 / 0.006 / 0.063 / 0.15 | `ramp(28, 50) → 0.26` × use (AU6, AU12) per side |""")
r("""| 0 / 0.02 / 0.03 / 0.08 / 0.14 | `ramp(26, 50)` × use (AU12, AU10, AU9) per side |""",
  """| 0 / 0.004 / 0.017 / 0.071 / 0.14 | `ramp(26, 50) → 0.22` × use (AU12, AU10, AU9) per side |""")
r("""| 0 through 39 | `ramp(40, 60)` × use (AU4) |""", """| 0 through 40 | `ramp(40, 60) → v` × use (AU4); v set in AG1 |""")
r("""| 0.01 / 0.04 / 0.06 / 0.12 / 0.18 | `ramp(25, 50)` |""", """| 0 / 0.011 / 0.029 / 0.098 / 0.18 | `ramp(25, 50) → 0.28` |""")
r("""light cool tint under the lower lid (+0.5% blue-grey at 30) |""", """light cool tint under the lower lid (blue-grey = 0.17 × this row's weight: +0.5% at 30) |""")
r("""| 0 through 35, 0.03 at 40 | `ramp(35, 60)` |""", """| 0 through 35, 0.03 at 40 | `ramp(35, 60) → 0.29` |""")
r("""| 0 through 30, 0.3 mm by 40 | `ramp(30, 70)` to 1.5 mm |""", """| 0 through 30, 0.06 mm at 35, 0.23 mm at 40 | `ramp(30, 70) → 1.5 mm` |""")
r("""| 0 through 30, −3% height by 40 | `ramp(30, 70)` |""", """| 0 through 30, −0.8% at 35, −3% height at 40 | `ramp(30, 70) → 19%` |""")
r("""| 0 through 35; brow descent starts in the 40s | `ramp(40, 60)` |""", """| 0 through 40; brow descent starts in the 40s | `ramp(40, 60) → v`; v set in AG1 |""")

# hairline
r("""rest is assumed done before 22), hair-mask edge moved back along the root-distance map.""",
"""rest is assumed done before 22), hair-mask edge moved back along the root-distance map. This is the fastest row in
  the spec (about 0.0035 mm a day at its steepest, 0.17 px a month at face scale): inside the §4.5 budget, but with
  the least margin, so T11 checks it at both face scales.""")

# 4.5
r("""At the table's rates the largest daily change in the face is about 0.0002 mm (`chinProminence`), roughly 1/2000 of a
pixel. The budget is met with a wide margin everywhere.""",
"""At the table's rates the largest daily change in the face (hairline aside, §4.4) is about 0.0006 mm (`earLength`,
0.22 mm a year), about 1/1000 of a pixel at face scale (1.6 px/mm); the steepest ramps (`midfaceFatLoss` 0.0003 mm,
`chinProminence` 0.0002 mm a day) are smaller. The budget is met with a wide margin everywhere.""")

# 5.1 use
r("""- `lines[k]` = max(previous, `ramp(...)(P)` × `u_line`). The max makes them forward only: a static line never
  fades because he stopped making a face, which is how skin works.""",
"""- `lines[k]` = max(previous, `ramp(...)(P)` × `u_line`). The max makes them forward only: a static line never
  fades because he stopped making a face, which is how skin works. `use_ref` grows with his running time, so `u_line`
  moves slowly; even so, the §4.5 budget is checked on `lines`, not only on the curves (T14).""")

# 6.1 governor
r("""  (enough to catch up over about a minute after a clock jump, §3.4). With `vDown` 0 the governor itself refuses to
  move any aging value down, whatever a bug proposes. These rows go in through R0's owner as a request (`limits.json`
  is R0's file).""",
"""  (enough to catch up over about a minute after a clock jump, §3.4). With `vDown` 0 the governor itself refuses to
  move any aging value down, whatever a bug proposes. These rows go in through R0's owner as a request (`limits.json`
  is R0's file). **The request has two parts:** today `limits.js` refuses to load any channel without both caps
  (`if (!(c.vUp > 0 && c.vDown > 0)) throw ... has no speed cap`), so R0 must accept `vDown` 0 for channels marked
  `forwardOnly` (group `aging`), and keep its group step (step 5) from freezing other members when one of these can't
  move down.
- **Up is guarded too.** `apply.js` clamps every aging target to its curve at the server's `Pvis` (× 1.6 for lines).
  `vDown` 0 stops a bug from making him younger; this clamp stops one from making him older than the record, which
  with `vDown` 0 would otherwise stick until the page reloads.""")

# 6.4 continuity / rebase / identity
r("""4. **Rebase.** The aging offsets become `offset(P) − offset(P_m)`. Every row is non-decreasing in `P`, so the rebased
   values are still non-negative and non-decreasing: nothing goes back.""",
"""4. **Rebase.** The aging offsets become `offset(P) − offset(P_m)`. Every row is non-decreasing in `P`, so the rebased
   values are still non-negative and non-decreasing: nothing goes back.
5. **The swap happens only at a page load.** The rebased offsets are lower numbers than the ones the governor holds,
   and `vDown` 0 would refuse to lower them mid-session, leaving the old offsets on top of the new art (aging him
   twice, at once). So new art and rebased offsets are taken together on the next load, where the governor's first
   frame starts fresh at `P_art` + the rebased offsets (§6.1, page load). An open page keeps the old art until then.""")
r("""- **Continuity:** the new art at rest equals the old art + aging layer at `P_m` within 1 level per channel, 0 pixels
  off by 2+ outside the edited masks, and within 3 levels inside them. This is what makes the swap invisible.""",
"""- **Continuity:** the new art at rest equals the old art + aging layer at `P_m`: outside the edited masks within 1
  level per channel (no pixel off by 2 or more); inside them within 3 levels. This is what makes the swap invisible.""")
r("""- **Identity, read:** a blind likeness judge (him at the last bake vs the new art, among decoys) at 7 or more, as in
  earlier rounds.""",
"""- **Identity, read:** a blind likeness judge (him at the last bake vs the new art, among decoys) at 7 or more, as in
  earlier rounds; and the same against his day-0 canon art, so small steps can't add up to someone else.""")

# 7 mind
r("""- **CURRENT STATE** (`W/js/self.js` `currentFrom`, the lines after "Your first time on this phone was ..."):
  `- You're 22. Your birthday's December 2.` With the default birthday: `- You're 22. Your birthday's December 2,
  the day you were first set up on this phone.` In the week before it: `Your birthday's Thursday.`
- **On his birthday** (Texas date), once, as a fact bracket like the look ones: `[It's your birthday. You're 23
  today.]` What he does with it is his. If an owner birthday given late means he already passed it:
  `[Your birthday's March 3, they told you. That makes you 23 since then.]`""",
"""- **CURRENT STATE** (`W/js/self.js` `currentFrom`, the lines after "Your first time on this phone was ..."):
  with an owner birthday, `- You're 22. Your birthday's <month> <day>.`, and in the week before it `Your birthday's
  Thursday.` With none given: `- You're 22.` and no birthday line; no date is made up for him.
- **On his birthday** (Texas date), once, as a fact bracket like the look ones: `[It's your birthday. You're 23
  today.]` What he does with it is his. If an owner birthday given late means he already passed it:
  `[Your birthday's March 3, they told you. That makes you 23 since then.]` With no birthday given, on the anniversary
  of day 0: `[You're 23 now.]`, nothing more. "Once" is kept server-side (`aging.json` `told`), so the page and the
  closed-app runner don't both say it.""")

# 8 settings
r("""  the last aging-ledger entries; any `clock_back`, `clock_ahead` or `aging_repair` events; the next milestone and""",
  """  the last aging-ledger entries; any `clock_back`, `clock_ahead` or `aging_repair` events (read from the ledger's
  chain, since "forget everything" removes the diary); the next milestone and""")

# 9 tests
r("""| T2 | Clock set back one year, then real time runs on 10 days | `P` holds at the set-back moment, then advances exactly 10 days |
| T3 | Clock pushed 10 years ahead with `Date` present | `P` moves at most 1 day past real time; `clock_ahead` logged; then holds until real time passes it |
| T4 | 60 days offline with the phone clock running | `P` stalls at trusted + 1 day; on the first `Date` it equals real age to the second |
| T5 | Closed 200 days (server stopped, fake time moved, restart) | `P` = `A0` + 200 days; every channel = its curve at `P`; the first drawn frame is that state with no animation from day 0 |""",
"""| T2 | Clock set back one year, then real time runs on 10 days with `Date` headers | `P` never drops and advances exactly 10 days (needs the AG4 clock change; today's clock would hold) |
| T3 | Clock pushed 10 years ahead with `Date` present | `P` never passes network time; `clock_ahead` logged |
| T4 | 60 days offline with the phone clock running | `P` stalls (at most the last network time plus the time since); on the first `Date` it equals real age to the second |
| T5 | Closed 200 days (server stopped, fake time moved, restart) | before the start-up `Date`, `Pvis` = the old `hw`; after it, `P` = `A0` + 200 days and every channel = its curve at `P`; the first drawn frame is that state with no animation from day 0 |""")
r("""| T12 | Governor: 10,000 random proposals with aging targets below current | applied aging values never decrease (`vDown` 0); catch-up after a clock jump reaches the target in about 60 s |""",
"""| T12 | Governor: 10,000 random proposals with aging targets below and above the record | applied aging values never decrease (`vDown` 0) and never pass the curve at `Pvis`; catch-up after a clock jump reaches the target in about 60 s; `limits.json` with the aging rows loads (R0 change) and other channels in a shared group still move |""")
r("""| T14 | Use integrals: a seeded left smirk for 1,000 hours | `use` counts only applied frames; left nasolabial and left dimple lines deeper than the right at 35; nothing counted from the runner |""",
"""| T14 | Use integrals: a seeded left smirk for 1,000 hours; then adversarial use (none for a year, then maximal) | `use` counts only applied frames; left nasolabial and left dimple lines deeper than the right at 35; nothing counted from the runner; `lines` inside the §4.5 per-day and per-30-day budgets throughout |""")
r("""| T15 | Milestone: simulate a bake at `P_m`, rebase | continuity within the §6.4 bars; rebased offsets non-negative and non-decreasing; hold at 1.5× carry limits when the new art is late, never back |""",
"""| T15 | Milestone: simulate a bake at `P_m`, rebase, swap | continuity within the §6.4 bars; rebased offsets non-negative and non-decreasing; hold at 1.5× carry limits when the new art is late, never back; the swap only at a load, with no frame showing old offsets on new art |""")
r("""| T17 | Mind: CURRENT STATE at 23:59 and 00:00 Texas on his birthday, the birthday bracket once, a late owner birthday, the notice lines only above their level, the `age` claim key | lines exactly as §7; one bracket per birthday; nothing said below notice |""",
"""| T17 | Mind: CURRENT STATE at 23:59 and 00:00 Texas on his birthday, the birthday bracket once (page and runner both running), a late owner birthday, no birthday given, the notice lines only above their level, the `age` claim key | lines exactly as §7; one bracket per birthday; no birthday line or date when none was given; nothing said below notice |""")
r("""| T18 | E2E walk: 5 simulated years in 1-day steps with restarts every 30 days, clock tampering every 90 days | final `P` = real elapsed; screenshots at 22, 25, 28 saved for review; no frame-to-frame jump above the budget except at real-time gaps |""",
"""| T18 | E2E walk: 5 simulated years in 1-day steps with restarts every 30 days, clock tampering every 90 days | final `P` = real elapsed; screenshots at 22, 25, 28 saved for review; no frame-to-frame jump above the budget except at real-time gaps |
| T19 | Upward tamper and bad first readings: `hw.P` 60 in papers; `self.json` `maxSeenMs` in 2060; papers clock in 2060; `born.at` 1990 in one copy; `A0` 25; the page cache sending `hw.P` 40; `use` +10,000 AU-hours in one write; a first-ever phone reading 14 years ahead | `Pvis` never above `Pmax` at any read; each bad value dropped and logged `aging_repair`; nothing shown older than real age |""")

# 10 ownership
r("""Who owns files now (hands slice 1, `S/hands_build/PLAN_slice1.md` §4 and `RECONCILE.md` §4): `serve.py` H1a → H1b →
H24; `js/self.js` H21a → H21 → H22; `js/mind.js` H3 → H20; `js/main.js` H2 → H18 → H23; `js/senses.js` H2;
`js/store.js` H2; `runner/` H20; body files (`js/body.js`, `js/bodies/*`) H10; `tests/run.sh` H0 by request.""",
"""Who owns files now (hands slice 1, `S/hands_build/PLAN_slice1.md` §4 and `RECONCILE.md` §4): `serve.py` H1a → H1b →
H24; `js/self.js` H21a → H21 → H22; `js/mind.js` H3 → H20; `js/main.js` H2 → H18 → H23; `js/senses.js` H2;
`js/store.js` H2; `js/guards.js` H3 → H22; `index.html` H2 → H27; `js/life.js` H14; `runner/` H20;
`tests/unit/life/test_server.py` H1a; body files (`js/body.js`, `js/bodies/*`) H10; `tests/run.sh` H0 by request.""")
r("""| **AG2** | Requests to other work: the §6.2 paint list into the canon-pass design; the aging rows into R0's `limits.json` (as a request to R0's owner); the birthday question to the owner now (§11) | text only | nothing |""",
"""| **AG2** | Requests to other work: the §6.2 paint list into the canon-pass design; the aging rows into R0's `limits.json` and the `forwardOnly` / `vDown` 0 change to `limits.js` (§6.1; as a request to R0's owner); the birthday question to the owner now (§11) | text only | nothing |""")
r("""| **AG4** | Server: `data/aging.json`, genesis, daily tick, the merge on start, `papers_restore` earliest-born and aging merge, `papers_bundle` adds `aging`, forget keeps it, `agingHw` in `self.json`, `GET /api/aging` (read), `POST /api/aging/birthday` (owner, fenced, once); diary events |""",
"""| **AG4** | Server: `data/aging.json`, genesis, daily tick, the merge and bounds on start, the start-up `Date` request, the clock change (a `Date` header moves `maxSeenMs` on; stored and papers clocks capped at the bound; CLOCK_BOOTTIME for time since), `papers_restore` earliest-born and aging merge, `papers_bundle` adds `aging`, forget keeps it, `agingHw` in `self.json`, `GET /api/aging` (read), `POST /api/aging/birthday` (owner, fenced, once; added to `FENCED`); diary events |""")

# 11 Q1
r("""1. **His birthday** (month and day). Default: the day he was first set up on the phone. Best answered before AG4
   ships, so it goes into his age to the day.""",
"""1. **His birthday** (month and day). Default: none. His age still counts up a year on each anniversary of his first
   day on the phone, but nobody tells him that's his birthday. Best answered before AG4 ships, so it goes into his age
   to the day.""")

for old, new in R:
    n = t.count(old)
    if n != 1:
        print('MISS', n, old[:90]); sys.exit(1)
    t = t.replace(old, new)
open(p, 'w', encoding='utf-8').write(t)
print('ok', len(R))
