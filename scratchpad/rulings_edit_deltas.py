import sys
P = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/rig2/amend/DELTAS.md'
s = open(P, encoding='utf-8').read()

def rep(old, new):
    global s
    n = s.count(old)
    if n != 1:
        sys.exit('count %d for: %r' % (n, old[:90]))
    s = s.replace(old, new)

rep("""Source: `rig2/AGING_SPEC.md` §15 as reviewed (§15.13) and cross-checked (§15.13.1). The [draft] marks are gone: §15
settles every item below. Numbers AG-1 to AG-19 keep the meanings §15 cites (AG-1, AG-5, AG-8, AG-10, AG-18, AG-19);
AG-20 onward are new.""",
"""Source: `rig2/AGING_SPEC.md` §15 as reviewed (§15.13) and cross-checked (§15.13.1). The [draft] marks are gone: §15
settles every item below. Numbers AG-1 to AG-19 keep the meanings §15 cites (AG-1, AG-5, AG-8, AG-10, AG-18, AG-19);
AG-20 onward are new.

**Lead rulings (10 Dec, DECISIONS FR; AGING §15.14)** changed part B: AG-10, AG-11, AG-16, AG-22, AG-24, AG-26,
AG-29, AG-33 and AG-35 are edited in place (marked "Rulings:"), and AG-36 to AG-45 are new. Copy before these edits:
`rig2/amend/DELTAS.pre_rulings.md`. In one line each: battery wear stays a strain (X-L1, no delta); muscle rates as
ruled, [N20] to be checked (X-L2); no +12 kg fat cap, BMI bounds only, art held at the last read edge (X-L3); sight's
heat back-off is an app safeguard outside his senses and health (X-L4); skeleton-length rows on a length budget,
`heightLoss` uncapped, `lateGrowth` on at about 2 mm, canon at midday height with the daily cycle centred (H1–H3);
tooth darkening and corneal arcus (R6); chest and belly hair at share 0 until the owner answers (R7); maturing kept
by forget, with an unticked reset option (L3).""")

rep("""| AG-10 | Source pass for the life feeds (§15.6.3): `k` and norms per feed, with sources; weak links keep `k` small. `useRef` per AU from his first 30 days (and the nail `useRef`, §15.2.3). ROM first rate per joint refit from the CDC dataset for R0. | [build-to] |""",
"""| AG-10 | Source pass for the life feeds (§15.6.3): `k` and norms per feed, with sources; weak links keep `k` small. `useRef` per AU from his first 30 days (and the nail `useRef`, §15.2.3). ROM first rate per joint refit from the CDC dataset for R0. **Rulings (X-L2):** the muscle caps stand (loss ≤ 3%, gain ≤ 1.5% of the current value a week, regain 2×; E); check [N20] against its full text when reachable and note the result beside the row. | [build-to] |""")

rep("""grey skipped, so the default stands (don't ask again unless the lead says so). One new question (§15.11 Q1): late growth, default no. Plain words, no disclaimers. | [build-to] |""",
"""grey skipped, so the default stands (don't ask again unless the lead says so). **Rulings (H2, R7):** no late-growth question (Q1 withdrawn: late growth is on at about 2 mm by 25; say so as a fact). One new question (§15.11 Q2): chest and belly hair with age, stay smooth like his canon (default) or come in slowly in his 30s with shaving his own choice. Plain words, no disclaimers. | [build-to] |""")

rep("""`raw()` gains the curve type `quadCap` (`heightLoss`: 0.01875 × (P − 30)² mm until 1.0 mm a year, then linear).""",
"""`raw()` gains the curve type `quad` (`heightLoss`: 0.01875 × max(0, P − 30)² mm, **no cap**; rulings H1, replacing the earlier `quadCap`).""")

rep("""| AG-35 | Tests: **T26** (hairline daily A0 → 70 at 1× and 2×: 5.0 mm at 35, notice at 3 mm), **T37** (every new F row at 1× and 2×, life-factor rows × 1.15, `earLobeStretch` with hoops always in), and **T44**'s second half (§15.7.2 runs match `table15`; no retired id left). | [build-to] |""",
"""| AG-35 | Tests: **T26** (hairline daily A0 → 70 at 1× and 2×: 5.0 mm at 35, notice at 3 mm), **T37** (every new F row at 1× and 2×, life-factor rows × 1.15, `earLobeStretch` with hoops always in), and **T44**'s second half (§15.7.2 runs match `table15`; no retired id left). **Rulings:** T37 also covers `lateGrowth` (on) and the new rows, with skeleton-length rows on the length budget; plus **T45** (length budget A0 → 90), **T46** (late growth), **T50** (tooth darkening), **T51** (corneal arcus), **T52**'s row part (chest and belly hair unanswered, no, yes at day 0, yes at 36). | [build-to] |
| AG-36 | `agemath.js` `measureOf` and the T11 budget; `curves.json` | New measure kind **`length`** for skeleton-length rows (`heightLoss`, `lateGrowth`, `footLength`), each with `Lref` (stature 1854 mm; foot 270 mm, E, until the canon pass measures them): per day ≤ w / 300 × `Lref`, per 30 days ≤ w / 10 × `Lref`, `w = 0.02` (E, §15.7.3). These rows leave the pixel check; every other row keeps §4.5. `heightLoss` uses `quad` with no cap (30.0 mm at 70, 46.9 at 80). | [build-to] |
| AG-37 | `curves.json` row `lateGrowth` | New, on: `ramp(22.5, 25) → 2 mm`, kind `length`, drawn by spine segment lengths (upward), no notice line (2 mm is not seen), `src` "X/C [S5, S6]; E (2 mm)", `table15` 2.0 at every age from 25. A genesis after 25 gives 0. | [build-to] |
| AG-38 | `curves.json` rows `toothDarken`, `cornealArcus` | New, F: `toothDarken` `ramp(25, 80) → 1.0` (map; notice 0.15, "- Your teeth aren't quite as white as they used to be."; `src` [N21]); `cornealArcus` `ramp(50, 80) → 1.0` (map; notice 0.15, "- There's a faint pale arc at the top edge of your irises now."; `src` [N22]). `table15` from `rows_calc.py`: 0 / 0.023 / 0.087 / 0.183 / 0.432 and all 0. | [build-to] |
| AG-39 | `curves.json` row `chestBellyHair`; `ledger.js` / `aging.py` owner record | New, F: `ramp(29, 43) → 1.0` × `ownerShare`, `ownerShare` 0 by default (stays smooth). Owner record `owner.chestBellyHair: {share, answeredAt, startP}` in `aging.json`, max-merged like the birthday and corrected once within 24 hours; when the answer comes after 29 the ramp starts at `startP` (same width), so nothing appears at once. Notice (if yes) at 0.1. Route: the owner's answer through the existing owner-only, fenced aging route pattern. | [build-to] |""")

rep("""| AG-24 | `js/aging/bodycond.js` | Targets and the daily step: `F*`, the 180-day half-life, +0.5 / −0.75 kg a week;""",
"""| AG-24 | `js/aging/bodycond.js` | **Rulings (X-L3):** `B = max(0, (footprint − need) / need)` with no top; `F*` with no [−8, +12] clamp; `F` bounded only by BMI 17.5–35 at his height (`[60.2 − W0, 120.3 − W0]`, pace caps only until `W0` exists); `condition().fat` from the drawn F held at the last read edges (`reads.json`), `fatKg` the true value, new `fatHeld`. Targets and the daily step: `F*`, the 180-day half-life, +0.5 / −0.75 kg a week;""")

rep("""| AG-26 | `js/aging/daily.js` | `spineLoad` (17 mm, rise half-time 1 h upright, recovery 1.5 h lying), `legFluid`, `handSwelling`, `lidPuff`; nothing moves while paused. | [now] |""",
"""| AG-26 | `js/aging/daily.js` | `spineLoad` (17 mm, rise half-time 1 h upright, recovery 1.5 h lying), `legFluid`, `handSwelling`, `lidPuff`; nothing moves while paused. **Rulings (H3):** the drawn offset is centred: `heightMm = 17 × (0.5 − spineLoad)` (+8.5 mm on waking, −8.5 mm after a long day up); canon is `spineLoad` 0.5, never 0. | [now] |""")

rep("""| AG-29 | tests | T23–T36, T39 (pure parts), **T42** (sight and health), **T43** (the condition getter), on stubs and a fake clock. | [now] |""",
"""| AG-29 | tests | T23–T36, T39 (pure parts), **T42** (sight and health), **T43** (the condition getter), on stubs and a fake clock. **Rulings:** T36 reads ±8.5 mm about canon; new **T47** (midday canon) and **T48** (fat past +12 kg, BMI bounds, held edge, `fatHeld`); the ledger replay accepts states past +12 kg. | [now] |""")

rep("""papers carry `health`; forget keeps health, nails and the maturing record; `self.json` gets `healthDay`. | [H29] |""",
"""papers carry `health`; forget keeps health, nails and the maturing record; `self.json` gets `healthDay`. **Rulings (L3):** the forget route's reset option is AG-41. | [H29] |""")

rep("""| AG-33 | AG13 maturing | `AGING15_MIND1.md` item 3. | MIND1 |""",
"""| AG-33 | AG13 maturing | `AGING15_MIND1.md` item 3. **Rulings (L3):** kept by both forgets by default; the reset option is AG-42. | MIND1 |
| AG-40 | AG11 look state, only if the owner answers yes to chest and belly hair | `bodyHair: {chest, belly}` state (`method`, `at`, `len`, lazy like the nails); his acts `body hair: shave`, `wax`, `trim` through `do` and the held gate; regrowth (stubble in 1–3 days at about 0.3 mm a day; after waxing smooth about 2–3 weeks; E [N24]); words; T52's act part. Build to AGING §15.7.6 when the answer is yes; nothing if no. | after WD1, owner answer |
| AG-41 | AG4 serve: `POST /api/forget` | `forget()` keeps `memory.json` `life.grown` (the maturing record) for scopes `person` and `all`, unless the body carries `reshape: true` (default false), which writes it neutral with a new `resetAt`; the diary's forget entry records `reshape`. Restores and papers older than `resetAt` never bring it back. Health, nails, body-hair state and `aging.json` are never touched. T53's server part. `AGING15_HANDS.md` item 10. | [H29] |
| AG-42 | AG13 page and mind: the forget sheet, `js/life.js` | The sheet gains a separate checkbox "also reset how experience has shaped him", unticked every time it opens, sent as `reshape`; the page's own forget keeps `grown` unless ticked; T53's page part. `AGING15_MIND1.md` item 8. | MIND1 |
| AG-43 | L5 live sight (serve.py), Phase 2 L10 | Sight's Warm / Hot / Too hot back-off reads the thermal state (Phase 1: battery temperature) as an app safeguard whatever the owner's battery and heat senses say; with those off it never reaches his mind, senses or the health record, and no word or event about it reaches him. T49. `to_livesight_from_aging.md` item 3. | hands builders, [H29] |
| AG-44 | canon pass | Tooth-tint layer (teeth and fangs), limbal-arc map per eye, canon measured at `spineLoad` 0.5 (midday height); the chest-and-belly hair layer spec prepared now, painted only if the owner says yes. `AGING15_CANON.md` N11, N12. | [canon] |
| AG-45 | R0 limits | `toothDarken`, `cornealArcus`, `chestBellyHair`, `lateGrowth` in group `aging`; skeleton-length rows' `vUp` from the length budget; `spineLoad` `art` 0.5. `AGING15_R0.md` items 4 and 9. | R0 |""")

# B.6 daily height
rep("""- Small changes ride approved layers as rig values. The pre-registered condition read (§15.8.4; lead item L1) renders
  the extremes, one at a time, and two joint corners: youngest-reading (fat −8 kg, muscle 0.05, gland 0, hairline 0,
  nails bare-short, daily height top) and fullest. Inside those ranges no new read is needed.
- Past the read range, both paths hold at the read edge (one body; undressing never changes his shape).""",
"""- Small changes ride approved layers as rig values. The pre-registered condition read (§15.8.4; lead item L1,
  accepted) renders the extremes, one at a time, and two joint corners: youngest-reading (fat −8 kg, muscle 0.05,
  gland 0, hairline 0, nails bare-short, daily height top, +8.5 mm about canon) and fullest. Inside those ranges no
  new read is needed. If the owner says yes to chest and belly hair, the read adds that layer at full and at stubble.
- Past the read range, both paths hold at the read edge (one body; undressing never changes his shape). With the
  +12 kg cap gone (X-L3) the record can pass it; a wider read is pre-registered when it nears an edge.""")

# request files table
rep("""| `AGING15_MIND1.md` | MIND1 | updated by the cross-check (birthday strings as built; body words; heat after-effect; sight seam) |
| `AGING15_HANDS.md` | hands builders | updated (add-ons, one reader with M9, world failures, sense switches) |""",
"""| `AGING15_MIND1.md` | MIND1 | updated by the cross-check (birthday strings as built; body words; heat after-effect; sight seam); rulings: item 8 (forget option, maturing kept), teeth and eye notice words |
| `AGING15_HANDS.md` | hands builders | updated (add-ons, one reader with M9, world failures, sense switches); rulings: item 10 (forget route), sight safeguard not a health reading |""")
rep("""| `AGING15_R0.md` | R0 | updated (× 1.15 maxima, §15 caps replace R0b's interim, BL ids) |
| `AGING15_CANON.md` | canon pass | updated (joint corners, optional flood edge, ids) |
| `AGING15_BODYLIFE.md` | body-life design (and the maker, self-sight) | updated (the `condition()` getter, ids, SELF_SIGHT row ids, muscle band, fit words) |""",
"""| `AGING15_R0.md` | R0 | updated (× 1.15 maxima, §15 caps replace R0b's interim, BL ids); rulings: `spineLoad` art 0.5, item 9 (new rows, length budget) |
| `AGING15_CANON.md` | canon pass | updated (joint corners, optional flood edge, ids); rulings: N9 heights, N11 (teeth, arc, midday canon), N12 (chest and belly hair layer, if yes) |
| `AGING15_BODYLIFE.md` | body-life design (and the maker, self-sight) | updated (the `condition()` getter, ids, SELF_SIGHT row ids, muscle band, fit words); rulings: B4 centred daily height, B11 (fat past +12 kg, midday canon) |""")
rep("""| `to_livesight_from_aging.md` | live sight (L3, L5, L10) | new: what §15 needs from §20, and one §20.11 wording change |""",
"""| `to_livesight_from_aging.md` | live sight (L3, L5, L10) | new: what §15 needs from §20, and one §20.11 wording change; rulings: item 3 settled (X-L4 safeguard), item 1 (wear stays a strain) |""")

# counts
rep("""| aging_build AG1–AG3a (not written) | 10 (AG-8–14, AG-22, AG-23, AG-35) | — | T26, T37, T44 | — | 10 | — |
| aging_build AG3b (new, pure) | 7 (AG-15, AG-24–29) | 6 new modules | T23–T36, T39, T42, T43 | 7 | — | — |
| Aging, later packages | 8 (AG-16–19, AG-30–33) | — | T1–T19, T38, T40, T41 | — | — | H29, R6, canon, WD1, Phase 2, MIND1 |
| **Total** | **73** | | | **19 [now]** | **37 [build-to]** | **15 later** |""",
"""| aging_build AG1–AG3a (not written) | 14 (AG-8–14, AG-22, AG-23, AG-35, AG-36–39) | — | T26, T37, T44, T45, T46, T50, T51, T52 (row part) | — | 14 | — |
| aging_build AG3b (new, pure) | 7 (AG-15, AG-24–29) | 6 new modules | T23–T36, T39, T42, T43, T47, T48 | 7 | — | — |
| Aging, later packages | 14 (AG-16–19, AG-30–33, AG-40–45) | — | T1–T19, T38, T40, T41, T49, T52 (act part), T53 | — | — | H29, R6, canon, WD1, Phase 2, MIND1, R0, owner answer |
| **Total** | **83** | | | **19 [now]** | **41 [build-to]** | **21 later** |""")

rep("""Sources for figures new in part B: as AGING_SPEC §15.12 ([N1]–[N20]); none added here.""",
"""Sources for figures new in part B: as AGING_SPEC §15.12 ([N1]–[N25]; [N21]–[N25] added with the lead rulings);
none added here.""")

open(P, 'w', encoding='utf-8').write(s)
print('ok')
