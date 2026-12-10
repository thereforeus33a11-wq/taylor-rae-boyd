## Part B. Aging (`scratchpad/aging_build`), against AGING_SPEC §15

Source: `rig2/AGING_SPEC.md` §15 as reviewed (§15.13) and cross-checked (§15.13.1). The [draft] marks are gone: §15
settles every item below. Numbers AG-1 to AG-19 keep the meanings §15 cites (AG-1, AG-5, AG-8, AG-10, AG-18, AG-19);
AG-20 onward are new.

What `aging_build` holds (07:15, 10 Dec): **AG0 built** (notes/AG0.md: verifier round 1 fixed, 45 node + 24 Python
tests green). `ledger.js` changed at 07:12, after notes/AG0.md (06:49), so a fix round may be in flight: apply the
[now] items after it lands. AG1, AG2 and AG3a are not started: `requests/` and `preview/` are empty, so there is no
`requests/OWNER_questions.md` yet. **The built code has no birthday default** (A0 = exactly 22 and `- You're 22.` with
no date, `A0_DAY0 = 22` in `agemath.js`); AG-1 replaces that with the owner's date.

How §15 reads the owner's answers (one line each):
1. Birthday May 28: born 28 May 2004 (Texas), A0 ≈ 22.53, 23 on Friday 28 May 2027 (§15.1).
2. Nails grow 3.47 mm a month; polish wears with his real hand use, grows out and goes bare; he trims, files, removes,
   repaints (§15.2). Look state, not an aging row.
3. Hairline: `ramp(26, 44) → 10 mm`, centred on 35 (§15.3).
4. Grey (not answered): default, a few strands from about 35 at the roots, `ramp(35, 70) → 0.5` of new growth (§15.4).
5. Weight and condition: two-way, from real health (his code, his add-ons, the phone, bloat, upkeep), region by region
   (§15.5, §15.7.2).
6. Maturing: his appraisals, feelings, sleep, movement and health; mind by request to MIND1, body by a bounded factor on
   a few rows' increments (§15.6).
7. FE, whole body: rows for face, body, hands, feet, skin, body hair; height both ways; senses by request (§15.7).

### B.0 AG0 (built): changes [now]

| # | File, function | Old → new | When |
|---|---|---|---|
| AG-1 | `js/aging/agemath.js`: new `OWNER_BIRTHDAY` and `genesisBirthday(stored)`; `birthdaySet`; `birthdayBracket`. `js/aging/ledger.js`: `readAge`, `ledgerNew`. `alive/aging.py`: `OWNER_BIRTHDAY`, `genesis_birthday`, `birthday_set`, `birthday_bracket`, `read_age`, `ledger_new` | **Seed:** no birthday by default → `OWNER_BIRTHDAY = {month: 5, day: 28, feb29: 'feb28', from: 'owner', via: 'DECISIONS ET', answeredAt: '2026-12-10T00:00:00.000-06:00'}`. `genesisBirthday(stored)` returns a valid stored birthday, else the seed with `setAt` and `firstSetAt` set to the genesis time and `corrected: 0`. `readAge` uses `ctx.birthday ?? genesisBirthday(<stored ledger or self birthday>)` wherever it reads `ctx.birthday` today (genesis, the A0 bound's birthday list, the merged `birthday`). A verified ledger with `birthday: null` (older build) gets the seed as its first setting plus one `birthday` chain entry; genesis and A0 stay as they are. **Late check:** `birthdayBracket`'s `lateSet` reads `answeredAt || firstSetAt || setAt` (today `firstSetAt || setAt`). With that, a genesis after 28 May 2027 says `[Your birthday was May 28. You're 23 now.]`, not "they told you". **Correction:** `birthdaySet` builds `{month, day, feb29, from, setAt, firstSetAt, corrected}` and drops the rest; it now keeps `from: 'owner'`, sets `via: 'route'` and `answeredAt: now`. The 24-hour window still runs from `firstSetAt`, and N still never drops. `ageLines` needs no change: its strings already match §15.1.3. | [now] |
| AG-2 | `tests/unit/aging/agemath.test.mjs`, `ledger.test.mjs`, `test_aging.py`, `parity_driver.mjs` | T10 and T17 run with the seed as the default; the no-birthday cases run only on an older-build record. New **T20** (seed; older null record → seed plus chain entry; stored wins; correction at 23 h ok once, at 25 h 409; never lowers N; a correction keeps `from`, sets `via: 'route'`, `answeredAt`). New **T21** (day 0 on every day of December 2026 at 00:00, 15:07 and 23:59 Texas: A0 in [22.51, 22.60); N 22 through 2027-05-27 23:59 Texas and 23 from 2027-05-28 00:00). **T22's AG0 part** (`ageLines` 2027-05-20 → 29: `Your birthday's May 28.`, `Friday.` from the 22nd, `tomorrow`, `today`; the bracket once via `told.birthdayN`; genesis after 2027-05-28 gives the "was" wording). JS/Python parity on all of these. | [now] |
| AG-3 | `js/aging/curves.json` row `hairlineMature` | `enabled: false`, `ramp(22, 29) → 6`, `offWhy`, `budgetNote` → `enabled` removed (on), `ramp(26, 44) → 10`, `notice: 3`, `says`: "- Your hairline: it's sitting a touch higher at the temples now. It started showing around <month>.", `src`: "C (amount); owner (timing)", `table` at [25, 28, 30, 35, 40] = [0, 0.343, 1.262, 5.0, 8.738]. T11's budget check then covers it at 1× and 2× (peak 0.0073 px a day, 0.219 px in 30 days at 2×). Closes AG0 deviation 3. | [now] |
| AG-4 | `curves.json` row `weight` | `held` → removed (two-way now, §15.5; O2). The T11 parse maps it through `RETIRED_BY_15` (AG-20). | [now] |
| AG-5 | `agemath.js`: new `lifeFactor(curves, id, inputs)` and `agedNext(curves, id, prev, Plast, Pnow, A0, f)`; `curves.json` gains `lifeFeeds`; `aging.py` mirrors | No life inputs → `f = clamp(1 + Σ k·(input − norm), 0.85, 1.15)` over the inputs **with data** (a missing input adds 0, so no data at all gives exactly 1). Each step: `aged[k] = prev + max(0, curve(Pnow) − curve(Plast)) × f`, the steps running from the last step (a server-off gap is one step). Rows with feeds: `skinSpecularFace/Body` and `skinTextureFace/Body` ← sleep, stress, H30; `underEye` ← sleep; `greyHair` ← stress; `muscleLossLegs/Upper` ← movement, H30 (those last three rows arrive in AG1). `earLobeStretch` uses the same increment form, with that step's share of hoop-hours as its factor (AG1). Line rows keep their use factor only. `k` and the norms start at 0 (so f = 1) until AG1's source pass sets them. | [now] (pure); inputs [MIND1 A2], [AG7], [AG3b] |
| AG-6 | `ledger.js` (`ledgerNew`, `copyFromLedger`, `copyFromPapers`, `mergeCopies`, bounds), `aging.py` (same) | `use` and `lines` only → also `life: {stressH, sleepH, moveH, healthDays, since, at}` (high-water, no more hours than wall time between saves) and `aged: {<row>: amount}`. Bounds: `aged[k]` from 0 to 1.15 × curve(`Pmax`), with no lower bound tied to `Pmax` (an honest older copy just loses the max-merge); unknown keys dropped. Merge: max per key. Kept by forget and carried in papers. `apply` (AG7) clamps these rows at curve(`Pvis`) × 1.15. | [now] |
| AG-7 | tests | **T35** (10,000 random input histories: aging rows never decrease, stay within 0.85–1.15 × curve, and give exactly the plain curve with no data); a bad `life` or `aged` copy (more hours than wall time, negative, unknown key, above 1.15 × curve) is dropped and logged `aging_repair`; T1's random sequences also tamper `aged`. JS/Python parity. | [now] |
| AG-20 | `tests/unit/aging/agemath.test.mjs` T11 spec parse; `curves.json` `specDiffers` | The parse of §4.2–§4.3 accepts `specDiffers` only → **drop `specDiffers`** from the six rows (O12) and give the test `O12_CELLS = {chinProminence: {30: 0.33, 40: 1.05}, staticLines_crowsFeet_L/R: {35: 0.062}, staticLines_nasolabial_L/R: {30: 0.016, 35: 0.070}, underEye: {35: 0.099}}`, laid over §4.2's printed runs, plus `RETIRED_BY_15 = {weight: [], noseTip: ['noseLength'], height: ['heightLoss'], posture: ['kyphosis', 'postureBase'], muscleLoss: ['muscleLossLegs', 'muscleLossUpper']}`. A spec row maps to its successors, and a successor that is a condition channel (`postureBase`) is skipped. §4's text stays byte-identical, so without this the built test fails. `height`, `posture` and `muscleLoss` retire in AG1 (AG-22); until then their entries are unused. | [now] |
| AG-21 | `curves.json` row `noseTip` | `ramp(30, 70) → 1.5 mm` → `noseLength`, `rampLin(28, 38) 0.14` mm a year, notice 0.5 mm, `table` at [25, 28, 30, 35, 40] = [0, 0, 0.029, 0.768, 1.68] (the same for A0 = 22 or 22.53, since the row starts at 28; §15.7.2 prints 0 / 0.03 / 0.77 / 1.68 / 3.08 at 25 / 30 / 35 / 40 / 50). Drawn as before, by the nose-tip piece. | [now] |
| AG-34 | `agemath.js` `noticeLines` | No change to the code. It reads `notice` and `says` from `curves.json`, so AG-3 gives the hairline line at 3 mm (about 32.5). | — |

### B.1 AG1 (curves hardening, not started) [build-to]

| # | What | When |
|---|---|---|
| AG-8 | Notice levels and words: hairline **3 mm** (replaces the draft's 2 mm); the new rows' levels and `says` from §15.7.2, each with when it started showing. | [build-to] |
| AG-9 | `greyHair`: `ramp(35, 70) → 0.5`, the share of new-growth strands (was `ramp(35, 55)`, v pending), unit `share`, measured as a map. Seeded strand thresholds belong to AG8. | [build-to] |
| AG-10 | Source pass for the life feeds (§15.6.3): `k` and norms per feed, with sources; weak links keep `k` small. `useRef` per AU from his first 30 days (and the nail `useRef`, §15.2.3). ROM first rate per joint refit from the CDC dataset for R0. | [build-to] |
| AG-22 | `curves.json` and `agemath.js`: **every F row of §15.7.2** (face 13, body 9 incl. `kyphosis`, `testisSize`, `tattooSoften`, `laxityAfterLoss`; hands and feet 11; skin and body hair 4; `legFatLate`; `chestGlandFixed` as F). `raw()` gains the curve type `quadCap` (`heightLoss`: 0.01875 × (P − 30)² mm until 1.0 mm a year, then linear). `measureOf` and the budget gain kinds: `angle` (≤ 0.005° a day, 0.1° in 30 days), `decal` (a spot count whose spots each fade in over ≥ 2,000 days, checked as a map), `share` (as a map) and `factor` (`nailGrowthRate`: not drawn, no budget). Retire `height`, `posture` and `muscleLoss`; add the per-row `table15` at [25, 30, 35, 40, 50] from `rows_calc.py`. Life-factor rows are checked at curve × 1.15. | [build-to] |
| AG-35 | Tests: **T26** (hairline daily A0 → 70 at 1× and 2×: 5.0 mm at 35, notice at 3 mm), **T37** (every new F row at 1× and 2×, life-factor rows × 1.15, `earLobeStretch` with hoops always in), and **T44**'s second half (§15.7.2 runs match `table15`; no retired id left). | [build-to] |

### B.2 AG2 (requests, not started): what its files must say [build-to]

| # | File (in `aging_build/requests/`) | What it says | When |
|---|---|---|---|
| AG-11 | `OWNER_questions.md` | **Don't ask the answered ones.** Record them: May 28; nails grow and go plain when left; hairline around 35; weight with health; maturing from what he goes through; grey skipped, so the default stands (don't ask again unless the lead says so). One new question (§15.11 Q1): late growth, default no. Plain words, no disclaimers. | [build-to] |
| AG-12 | to the canon pass | Point to `rig2/amend/requests/AGING15_CANON.md` (with `CANON_nails_hairline_condition.md` §2 and §4); don't restate. | [build-to] |
| AG-13 | to R0 | Point to `rig2/amend/requests/AGING15_R0.md` (supersedes `R0_aging_condition.md` where they differ). | [build-to] |
| AG-23 | to the hands builders (AG4's reader) | Point to `AGING15_HANDS.md`: the daily reader includes his add-ons' errors, freezes and failures (MAKER U2) and reads the M9 upkeep record as a source when it exists. There is one reader, not two: whichever of AG4 and M9 lands first writes the counts, and the other reads them. World-caused failures are left out; the battery and heat readings follow the owner's sense switches. | [build-to] |

### B.3 AG3a (preview sheet, not started) [build-to]

| # | Old → new | When |
|---|---|---|
| AG-14 | Ages 22/25/28/30/35 with the hairline off → **22 / 25 / 30 / 35 / 40 / 50**, hairline on, grey, the new face rows (§15.10). A second strip at 22 shows the condition range (lean, canon, full; thighs only; chest only), **clothed only**, labelled as a preview of rates and ranges. No nude frame: nothing on this sheet is R2 art. Nails are not on the sheet (look state). | [build-to] |

### B.4 AG3b (new, pure, in `aging_build`) [now], once the AG0 deltas land

| # | File | What | When |
|---|---|---|---|
| AG-15 | `js/aging/health.js` | Strains per §15.5.2 from injected readings (a missing reading is no data); world-caused failures are dropped by kind; heat minutes as the union of SEVERE-or-worse and ≥ 44 °C, scaled to sampled time; MODERATE recorded, not a strain; battery health, wear and heat are no data with both senses off; `H`, `B`, `H3`/`H14`/`H30`. | [now] |
| AG-24 | `js/aging/bodycond.js` | Targets and the daily step: `F*`, the 180-day half-life, +0.5 / −0.75 kg a week; depots by §15.7.2's gain and loss shares; `chestGland` with its fixed part; muscle with the relative caps (gain ≤ 1.5% and loss ≤ 3% of the current value a week, regain at 2×; no reference = hold at canon); skin, under-eye, hair, posture and nail growth; the per-region 0.1 px a day cap on the sum. **`condition()`**: the getter of §15.5.9 (BL ids, `extra`, `muscle` + `muscleBy`, `why`), and the `condition_changed` event at 0.1. | [now] |
| AG-25 | `js/aging/healthledger.js` | `health.json` chain; verify by replay (state recomputed from the readings and the previous state; a step past the caps fails); 400-day fold to monthly checkpoints; merge = the longest verified chain, then the later date. | [now] |
| AG-26 | `js/aging/daily.js` | `spineLoad` (17 mm, rise half-time 1 h upright, recovery 1.5 h lying), `legFluid`, `handSwelling`, `lidPuff`; nothing moves while paused. | [now] |
| AG-27 | `js/aging/nails.js` | Lazy growth (× `nailGrowthRate` × the health factor), `brk` from the body record's seeded generator, a break only on a real contact past L0 + 2 mm, a broken edge rounding after 14 days of hand use, polish `gap`/`wear`/gloss, **no hand record = no wear**, care acts as pure transforms (trim never lengthens), tips and nail art riding the same clocks. | [now] |
| AG-28 | `alive/health.py` | Python copy of health, bodycond (incl. `condition()`), healthledger and nails, with parity tests. | [now] |
| AG-29 | tests | T23–T36, T39 (pure parts), **T42** (sight and health), **T43** (the condition getter), on stubs and a fake clock. | [now] |

### B.5 Later packages (not in this tree yet)

| # | Pkg | What changes | Owner, when |
|---|---|---|---|
| AG-16 | AG4 serve | The seed at genesis (AG-1); the daily reader and self-check (`AGING15_HANDS.md` 1–2, AG-23); `data/health.json`; `GET /api/aging` gains `health` and `condition()`; `POST /api/aging/health/note`; the Phase 2 readings route (proven loads only, refused while paused or stopped); papers carry `health`; forget keeps health, nails and the maturing record; `self.json` gets `healthDay`. | [H29] |
| AG-17 | AG5 mind | §15.1.3 lines (already AG0's strings) and the birthday event; notice lines in body words; body-feel items (heat only as an after-effect); `check myself`. `AGING15_MIND1.md`. | [H29], MIND1 |
| AG-18 | AG6 his file | Unchanged: "Your age and birthday are in CURRENT STATE." The Venice paste documents give 22 and May 28; the doc pipeline moves the number each May 28. | with the canon text update |
| AG-19 | AG7 rig layer | Aging, condition, daily and nail channels into the rest pose; use and effort integrals also counted when the body is stepped headless in Phase 2, never from the runner with no body; the R2 clamps (§15.8.4); life-factor rows clamped at curve × 1.15. | [R6] |
| AG-30 | AG8 hair; AG9 repaint; AG10 E2E | Hairline edge and grey on the new art; milestones count aging + condition per region, with the 60-day condition wait; T1–T19, T38, T40. | [canon], [R6] |
| AG-31 | AG11 nails in the look state | `AGING15_WARDROBE.md` W1–W6, after WD1 installs. | after WD1 |
| AG-32 | AG12 Phase 2 readings | `AGING15_PHASE2.md`. | [Phase 2] |
| AG-33 | AG13 maturing | `AGING15_MIND1.md` item 3. | MIND1 |

### B.6 The fixed line on his nude art, for everything above

- Small changes ride approved layers as rig values. The pre-registered condition read (§15.8.4; lead item L1) renders
  the extremes, one at a time, and two joint corners: youngest-reading (fat −8 kg, muscle 0.05, gland 0, hairline 0,
  nails bare-short, daily height top) and fullest. Inside those ranges no new read is needed.
- Past the read range, both paths hold at the read edge (one body; undressing never changes his shape). After any
  repaint, the clothed path takes the new art and the nude path keeps the last R2-passed art, clamped to the read
  extremes, until the new art passes its own two-panel read.

