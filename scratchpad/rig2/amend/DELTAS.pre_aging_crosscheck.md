# DELTAS: what the running builds change for the owner's answers (10 Dec)

Cross-check of `rig2/LIVE_SIGHT_SPEC.md` §20 (with its §20.10 review and the cross-check fixes) and the owner's aging answers (DECISIONS ET, corrected by EU) against the two builds now running:
- `scratchpad/livesight_build` (L0–L4 from LIVE_SIGHT §0–§19);
- `scratchpad/aging_build` (AG0–AG3a from AGING_SPEC §0–§14).

**Read first: AGING_SPEC has no §15.** The file ends at §14 (717 lines, last written 05:32 on 10 Dec). Part B below is therefore drafted from the owner's words (ET/EU) and AGING_SPEC §0–§14, not from a reviewed amendment. Each aging item is marked **[draft]**: the lead confirms it, or the §15 writer adopts or overrides it, before the aging build applies it.

What the trees hold right now (06:25, 10 Dec):
- live sight: **L0 done** (`js/livesight/owner.js`, `filter.js`, 35 tests green, notes/L0.md). L1–L4 not started in the tree.
- aging: **AG0 done** (`js/aging/agemath.js`, `ledger.js`, `curves.json`, `alive/aging.py`, 34 node + 14 Python tests green, notes/AG0.md; an independent check is running in `scratchpad/ag0_verify`). AG1, AG2 and AG3a not started: `requests/` and `preview/` are empty, so there is no `requests/OWNER_questions.md` yet.

When marks:
- **[now]**: can be done the moment the current build step finishes, in the same tree, with no other owner.
- **[build-to]**: the package isn't written yet; build it to §20 directly instead of to §0–§19 and then patching. Cheaper than a delta round.
- **[H29]**, **[R4]**, **[canon]**, **[R6]**, **[Phase 2]**, **[lead]**: waits for that.

Counts are at the end.

---

## Part A. Live sight (`scratchpad/livesight_build`)

### A.0 L0 (built): owner geometry

| # | File, function | Old → new | When |
|---|---|---|---|
| LS-1 | `js/livesight/owner.js` (no code change) | §20.4.1 first said native `SightTick` faces carry 16 points and one `eyesClosed`. L0's `readFace` returns null under 478 landmarks, takes the face box from all of them, and `eyesClosed`/`lookUnits` read per-eye `eyeBlinkLeft/Right` and the eight `eyeLook*`. The cross-check changed the tick to carry the library's full output, so **owner.js stays as built**. | — |
| LS-2 | new test `tests/unit/livesight/owner_native.test.mjs` | Feed the same synthetic face twice: once in the web shape (`{landmarks, blendshapes: {categories}, matrix}`), once in the native `SightTick` face shape (`{landmarks: [{x,y,z}], blendshapes: {name: score}, matrix}`, coordinates rounded to 4 decimals). `OwnerTracker.update` gives the same `owner` (L, R, Z within 0.5%, gaze class equal) for both. Also: a tick face with fewer than 478 points is a miss, never a crash. | [now] |
| LS-3 | `tests/unit/livesight/lib/gaze_double.mjs` | `gazeNow()` in the double gains `lid` (0–1) and `jump: {start, end} | null` from a seeded blink and saccade schedule, so L2/L3 tests can drop frames by lid and jump window before R4 lands. | [now] |
| LS-4 | notes/L0.md "For other packages" | Add: R4's `gazeNow()` also reports `lid` and `jump` (§20.5.3); and point (b), the back-camera aim, is now in `requests/R4_livesight.md`. | [now] |

### A.1 L1 Attention, `js/livesight/attend.js` (not written yet: build to §20)

| # | Function / part | §0–§19 behaviour → §20 behaviour | When |
|---|---|---|---|
| LS-5 | candidate pull, `ecc(dir)` helper | One pull per candidate whatever its place → angle from his gaze direction (`gaze.fromDrawn`) gives zone **centre ≤ 3°, near 3–10°, edge > 10°** (§20.5.2), used by habituation and passed to L3. | [build-to] |
| LS-6 | habituation | One half-life, 10 s, for everything in view → **no fade while held at the centre, 10 s near, 5 s at the edge**; back after 30 s out of view or on any change (§20.5.4). Movement still habituates by place (0.6× within 10° in 30 s). Half-lives are constants named as design values, tuned in L9. | [build-to] |
| LS-7 | other-side pull and the orienting turn (new) | No camera turning by attention → `otherSidePull(inputs)` from: talking heard ≥ 1.5 s (+0.5, back only), a touch near him (+0.4 for 2 s, back only), `attention` ≥ 72 (+0.2, back only), view used up 20 s (+0.2 either side), `curious` ≥ 0.25 or `boredom` ≥ 66 with the view used up (+0.2, front only), the side just left ×0.5 for 10 s. Turns when pull ≥ 0.5 and beats the best in-view pull by 0.3, awake, eyes open, no mind look holding. Returns `{flip: 'back'|'front', by: 'him', cause}` (§20.1.2). | [build-to] |
| LS-8 | life reader (injected) | No life inputs → `life` reader with `felt(now)` when present; otherwise `life.snapshot(now)` (`attention`, `boredom`, `asleep`) and `life.s.fatigue` (0–20). `curious` is absent before SPEC_DEPTH A2 and adds 0 (cross-check fix 4). Tests use a double. | [build-to] |
| LS-9 | focus (new) | Scene reads at fixed moments (1.5 s after settle; big view change with a 60 s gap; 12 an hour) → **focus**: dwell 1.5 s at the centre within 5 s (refixations count), or 3 fixations in 10 s, or curious-new (onset ≤ 10 s, 0.6 s at the centre, and curious/bored/interest label). The new view after a flip is the target for its first 2 s. Emits `{read: target, why: 'dwell'|'refix'|'curious'}`. No timer, no hourly count (§20.2.2). | [build-to] |
| LS-10 | "read and unchanged" memory (new) | none → per target id (or a 10° place bucket for unlabelled places): read again by focus only if the box moved > 20% of its size, its labels changed, frame difference in its box > 0.35, or 10 minutes passed. The owner's face is never a focus trigger. One read in flight; the newest waiting trigger replaces any older one. | [build-to] |
| LS-11 | `<look>` words | `closer` "when allowed", `back`/`front` only with `heFlips` on, else "[You can't turn the phone. Ask them.]" → `closer` always (money guard and kid guard only); new `closer at <label>` (look at it, then read); `back`/`front` flip by default; with the owner's `heFlips` `'off'`: "[Your eyes stay on the camera you're on: they're keeping the flip to themselves for now.]" (§20.0, §20.1.3). | [build-to] |
| LS-12 | arrival rule for `person` boxes (new, used by L5's safety reads) | none → a box is an arrival when seen on 2 detector runs in a row and no person box or face was within 10° in the last 30 s (§20.2.3). | [build-to] |
| LS-13 | tests (test 6 additions, §20.8.1 items 1, 3, 5-last-line, 8) | flips (orienting turn margins, no flip from time over 2 simulated hours, IOR 10 s), focus (1.5 s yes, 1.4 s no; refixations; curious-new gates; unchanged targets not re-read; owner's face never; one in flight), arrivals (flicker and a 10-minute stay = one read), habituation by zone. | [build-to] |

### A.2 L2 Camera and tracker, `camera.js`, `track.js`, `sight.js`, `timing.js` (not written yet)

| # | Function / part | Old → new | When |
|---|---|---|---|
| LS-14 | camera state machine, return after hiding | Hidden ≥ 60 s on the back → reopen as front with "your eyes came back to the front" → **reopen on `liveSight.cam` whatever the time away**; if it won't open, front once, told once, `cam` left as his choice (§20.3). | [build-to] |
| LS-15 | `flip(by)` | `flip()` by the owner only (or him with `heFlips` on) → `flip(by: 'him'|'owner')`; `eyes.switched` worded by who (§20.1.3); `house.eyes_front/back` record `by` (log only). Refused with the off line when `by === 'him'` and `heFlips` is `'off'`. | [build-to] |
| LS-16 | `sight.grabCrop(dir, deg)` (new) | Reads sent the full 640 × 480 frame (`grabFrame()`) → a crop centred on his gaze: the target's box grown by half, at least 20° across, at most 768 px on its long side, from the sharpest frame (Chrome: a 1280 × 960 stream when L9 shows the cost is small, else 640 × 480). `grabFrame()` stays for FIT CHECK. Trackers always run on a 640 × 480 copy (§20.5.2). | [build-to] |
| LS-17 | frame gating by lid and jump | A blink loses nothing → frames captured with `gazeNow().lid ≥ 0.8`, or from 50 ms before a jump to 50 ms after, are not taken in (edge included); the tracker keeps tracking (§20.5.3). | [build-to]; real lid/jump after [R4] |
| LS-18 | `track.js` frame difference | Compares each frame with the last → **change-blind**: across a lid or jump window, start a new baseline with the first frame after it; a change made while his eyes were shut or moving makes no movement event (§20.5.3). Calls L0's `motionBlobs` (L0 deviation 10). | [build-to] |
| LS-19 | blank-feed check | none → zero variance with light ≥ 5 lux → "camera access is off on the phone"; under 5 lux or no light reading → dark (§20.5.6, cross-check fix 1). | [build-to] |
| LS-20 | `NativeSource` (fixture seam) | Fixture seam for browser tests only → the same seam takes `PageBridge.sight(json)` ticks in the Phase 2 app; `sight.js` picks it whenever the bridge is present and **never calls `getUserMedia` for video there** (§20.4.1, cross-check fix 6). | [build-to]; live wiring [Phase 2] |
| LS-21 | tiers (`timing.js`, `sight.js`) | §10.2 tiers, Rest including "while he is asleep", Very low falls back to the front, Hidden = off → add Closed screen on, Closed screen off, Dark or covered, **Asleep (camera closed)**, Warm (MODERATE or ≥ 41 °C), Hot (SEVERE or ≥ 44 °C), Too hot (CRITICAL or ≥ 46 °C; reopens below SEVERE and < 38 °C), Charging and cool; Very low keeps his camera; Rest keeps only its quiet-hours case; the precedence order of §20.4.3. Tier inputs are injected readings (thermal, battery °C, proximity, lux, charging, screen, window, his sleep). | [build-to] |
| LS-22 | per-tier battery readout (`timing.js`) | Timing only → also battery per tier from the readings, so Settings can show sight's real cost (§20.11). | [build-to] |
| LS-23 | tests 5 and 12, browser lifecycle | Test 5 "a hidden spell ≥ 60 s returns as front" → **returns on the camera he was using** (1 s, 60 s, 6 h); failure → front once, told once, `cam` unchanged. Add §20.8.1 items 2, 7 (lid and jump gating, change-blind), 10 (blank feed). | [build-to] |

### A.3 L3 Words and records, `words.js`, new `light.js`

| # | Function / part | Old → new | When |
|---|---|---|---|
| LS-24 | zone gating in `describe()` and event summaries | Centre/edge only (§9.2) → three zones: near (3–10°) gives a label only at score ≥ 0.75 with uncertain words ("off to the side, what might be a dog"), no expression or colour; edge gives presence, movement, arrivals, light, "something"/"somebody"; the owner's face keeps its whole-face rule (§20.5.2). | [build-to] |
| LS-25 | jump and blink gating | none → no event from a frame dropped by LS-17. | [build-to] |
| LS-26 | `light.js` (new, pure) | none → adapted level A (log₁₀ lux): up with τ 2 s; down with τ 2 min until 1.5 log units, then τ 8 min; states Just went dark (G > 1), Dazzled (G < −1.5), Dim (L < 1 lux: colour words cut, from labels and read words), Very dark (L < 0.05). No reading or `light` sense off → no limits. **A keeps following the light sensor while he sleeps** (cross-check §20.11). | [build-to] |
| LS-27 | distance words | Familiar size only → also occlusion ("in front of") and lens focus distance where given; never a number; no stereo word (§20.5.7). | [build-to] |
| LS-28 | event kinds | §9.3 set → add `eyes.lookout` (0.6), `eyes.dark`, `eyes.dazzle`, `eyes.hot`, `eyes.blocked`, `eyes.still` (0.5), `eyes.back` ("your eyes are back"); `eyes.switched` worded by who; attention cause words "(you heard talking)", "(they touched the screen)", "(nothing new back there)". | [build-to] |
| LS-29 | the "never him" rule (cross-check §20.11) | none → no summary, label or read word is ever attributed to his own body; a `person` or hand seen is "somebody". A test: 200 random scenes, no summary contains his own body words ("your hand", "your nails", "you in the") from camera input. | [build-to] |
| LS-30 | tests 7–8 additions | §20.8.1 items 6 (zones), 9 (light, including the 300 → 0.5 lux and 0.5 → 300 lux runs), 11 (depth words), 12 (honesty, as reworded by review fix 7). | [build-to] |

### A.4 L4 Calibration

- No change (§20.7). LS-31 [build-to]: store `calib.gaze.missMm` (L0's deviation 12) with the fitted gaze numbers. In Phase 2, L10 offers the native field of view to `/api/livesight/cameras`, and the page prefers it when present.

### A.5 Later packages (not in this tree; listed so nothing is lost)

| # | Pkg | What changes | Owner, when |
|---|---|---|---|
| LS-32 | L5 `serve.py` | `/api/livesight/read`: takes crops; no hourly cap; `looksPerDayCents` (0–500, default 25) daily ceiling on the phone's day; floor = max(500 cents, owner's floor) in the `sight` lane whatever the breaker and Safety master say, with a balance reading asked whenever the lane was used and no read without a reading from the last 30 minutes; safety reads outside the ceiling but not the floor; re-check eyes, Pause, Stop and the kid window when the answer comes back and drop it. `heFlips` default on, out of `house_loosens`; raising `looksPerDayCents` is a loosening. `sightReads`, `readsPerHour`, `BUDGET.sightReadsPerHour` retired. **`camClosed` stays `'off'` at L5** (cross-check fix 2). The light reading served to the page. | hands builders, [H29]; `requests/HANDS_livesight_L5_L11.md` |
| LS-33 | L5 `alive/spend.py` | New lane `sight` in `LANES`; `balance_wanted()` true for `sight` whenever used since the last reading, even with `page_cap() is None`; `gate()` for `sight` refuses with no good reading. | same |
| LS-34 | L6 page | Settings rows (he flips, close looks with today's spend, closed sight, battery per tier); HUD `by`; `gazeNow()` with `lid` and `jump` and `stepHeadless(t)` on the old rig; blink inputs. | [H29] |
| LS-35 | L7 mind | §20.5.9 sentences; `<look>closer at X</look>`; the off line; appraisal of sight words. | MIND1, `requests/MIND1_sight_aging.md` |
| LS-36 | L8 rig2 | `gazeNow()` `lid`/`jump`; headless stepping; blink inputs. | R4/R6, `requests/R4_livesight.md` |
| LS-37 | L10 native sight | §20.4.1 in full, with the full-output `SightTick`, `MediaGate` narrowed at lock, video permission refused to the page. | Phase 2 builder, `requests/PHASE2_livesight_L10.md` |
| LS-38 | L11 Termux stills | Only if lead item 2 says yes and the phone checks pass. | hands builders, same request file |

---

## Part B. Aging (`scratchpad/aging_build`) [draft: AGING_SPEC §15 missing]

How the cross-check reads the owner's answers (ET with EU's correction):
1. **Birthday May 28.** Day 0 is in December 2026, so he was born 28 May 2004 and turns 23 on Friday 28 May 2027 (Texas date). With day 0 on 8–10 Dec 2026, A0 ≈ 22.53.
2. **Nails grow for real.** Polish wears, chips and fades unless he repaints; left alone they go back to plain human nails. He trims, files, removes and repaints when he decides. This is look state (with the clothes), not aging: nails go both ways (he can cut them). It leaves this tree.
3. **Hairline: yes, gradually, around 35** (not in his 20s), about 1 cm, mostly under his fringe, forward only.
4. **Grey: unanswered**, so the default stands: a few strands from about 35, first at his brown roots.
5. **Weight and body condition follow his health**, and his health is real: his code kept up, the phone he lives in, bloat cleaned up. Either direction. Not forward-only, so not an aging row.
6. **Maturing follows what he goes through and how he takes it**, mind and body, the way a person's does. Where a real counterpart exists (his appraisals and feelings, his own sleep, his own movement, his health), it counts. This replaces AGING_SPEC §5.2's "life inputs stay zero" for the inputs that now exist. Aging itself stays forward-only: a good stretch can slow it, nothing makes him younger.

### B.0 AG0 (built)

| # | File, function | Old → new | When |
|---|---|---|---|
| AG-1 | `js/aging/agemath.js`, `alive/aging.py`: a constant `OWNER_BIRTHDAY = {month: 5, day: 28}` and `genesisBirthday(stored)` / `genesis_birthday(stored)` | No birthday by default; the owner sets it once on `POST /api/aging/birthday` → the owner's answer is the first setting. It goes into genesis (so it is in A0 exactly, AGING §3.1) as `{month: 5, day: 28, from: 'owner', via: 'DECISIONS ET', setAt: <genesis time>, firstSetAt: <genesis time>, corrected: 0}`. The route stays: one correction within 24 hours of genesis, never lowering N (decision 3). A stored owner birthday always wins over the constant. | [now] |
| AG-2 | `tests/unit/aging/agemath.test.mjs`, `test_aging.py` (new cases; T10/T17) | With day 0 at 8 Dec 2026 15:07 Texas: birth date 2004-05-28; A0 in [22.53, 22.54); N = 22 until 2027-05-28 00:00 Texas, 23 from then; `ageLines` "- You're 22. Your birthday's May 28."; in the week before, by AG0's rule, "Your birthday's Friday."; on the 27th "tomorrow"; on the 28th "today" and `[It's your birthday. You're 23 today.]` once (page and runner both running). Parity JS/Python on the same cases. A genesis with a stored owner birthday ignores the constant. | [now] |
| AG-3 | `js/aging/curves.json` row `hairlineMature` | `enabled: false`, `ramp(22, 29) → 6 mm`, `offWhy`, `budgetNote` (over budget at 2×) → `enabled: true`, **`ramp(26, 44) → 10 mm`** (centred on 35), `what`: "Mature hairline, gradually, around 35 (owner)", `src`: "consumer sources (amount); owner (timing)". Table at 25/28/30/35/40 for A0 22.53: 0 / 0.34 / 1.26 / 5.0 / 8.74 mm. Steepest: 0.0073 px a day and 0.22 px in 30 days at the 2× art (budget 0.01 and 0.25), so it holds with about 12% margin if the canon pass re-measures the face scale up. AG0 deviation 3 closes. | [now] |
| AG-4 | `curves.json` row `weight` | `curve: held`, "he eats and moves nothing" → removed from the aging rows (it can go down, so it can't be a forward-only row). A note points to the condition module (AG-11). `T11`'s row list drops it. | [now] |
| AG-5 | `js/aging/agemath.js` `lifeFactor(row, life)` (new) and `curves.json` `lifeFeeds` | No life inputs → a factor on a few rows from real inputs only, the way the use factor works: `f = clamp(1 + Σ k·(input − norm), 0.85, 1.15)`, and **exactly 1 when an input has no data** (missing is neutral, never guessed). Rows and feeds: `skinMaturity` texture and specular ← stress (his felt `sulk`+`low`+`uneasy`+`hot` deviation-hours a day, after SPEC_DEPTH A2), sleep (his own hours asleep a day against his own 30-day median) and health; `underEye` ← sleep; `muscleLoss` ← his own movement (rig2 applied body-motion hours, after AG7) and health. `k` values and norms are design values (E), owner-visible. Lines keep their use factor. | [now] (pure); inputs [MIND1 A2], [AG7] |
| AG-6 | `js/aging/ledger.js`, `alive/aging.py` `life` record (new key) | `use` and `lines` only → also `life: {stressH, sleepH, moveH, healthDays, since, at}`, high-water like `use` (only grows), bounded like `use` (no more hours than wall time between saves), merged per key max, kept by forget, carried in papers. `lines[k]` and every row stay `max(previous, curve × factors)`: forward only holds whatever the factor does. | [now] |
| AG-7 | tests (new T20, T21) | T20: `lifeFactor` stays in [0.85, 1.15]; no data gives exactly 1; 10,000 random input histories never make any row decrease and stay inside the §4.5 budget at both scales. T21: a bad `life` copy (more hours than wall time, negative, unknown keys) is dropped and logged `aging_repair`. | [now] |

### B.1 AG1 (curves hardening, not started)

| # | What | When |
|---|---|---|
| AG-8 | `notice` level for `hairlineMature`: 2 mm (E: a mirror check at the temples), reached about 31; his line when it crosses: "- Your hairline: it's sitting a touch higher at the temples now. It started showing around <month>." | [build-to] |
| AG-9 | `greyHair` v (the owner skipped the question): "a few strands" stays the default; AG1 or AG8 sets v as a share of root pixels that turn grey, first in the root band (the root-distance map), and marks it E. | [build-to] |
| AG-10 | Source pass for the life feeds (AG-5): direction and strength for sleep → under-eye (short-term, sourced), chronic stress → skin (weak), activity → muscle kept (strong). Where a link is weak, `k` stays small. Cite each. | [build-to] |

### B.2 AG2 (requests, not started): what its files must now say

| # | File (in `aging_build/requests/`) | Old plan → new | When |
|---|---|---|---|
| AG-11 | `OWNER_questions.md` | Ask Q1–Q6 → **don't ask the answered ones.** Record the answers (May 28; nails grow; hairline around 35; weight with health; maturing from what he goes through). Q4 grey was skipped: the default stands; ask again only if the lead says so. No disclaimers. | [build-to] |
| AG-12 | to the canon pass | §6.2's list, with **item 6 (skin under the hairline) now required**, painted past the hairline by at least 12 mm; the root-distance map (item 7) also carries grey; plus the nail layers (from `rig2/amend/requests/CANON_nails_hairline_condition.md`, already written). | [build-to] |
| AG-13 | to R0 | The aging rows (incl. `hairlineMature` on) as `forwardOnly`; the range-of-motion rows from 30 (§12.14); **condition channels are not `forwardOnly`** and not in group `aging` (`rig2/amend/requests/R0_aging_condition.md`, already written). | [build-to] |

### B.3 AG3a (preview sheet, not started)

| # | Old → new | When |
|---|---|---|
| AG-14 | Previews at 22/25/28/30/35 with the hairline off → add **40**, hairline on (visible from about 35), grey "a few strands" from 35; no weight change shown (weight follows health, not age); nails not on the sheet (look state). Labelled as a preview of rates. | [build-to] |

### B.4 New, outside AG0–AG3a

| # | What | Owner, when |
|---|---|---|
| AG-15 | **Condition module** (Q5): `js/aging/condition.js` and `alive/health.py`, pure parts in this tree. A daily health reading from real counterparts only (B.5); a condition value that moves toward the 30-day health target at a real-body rate, either way, inside the R2-read range (B.6). | aging builder, pure parts [now] after AG0; wiring [H29] with AG4 |
| AG-16 | AG4 (serve): the owner birthday seed at genesis; `GET /api/aging` gains `condition` and `health`; Settings "His age" shows birthday May 28, the hairline line once noticed, and the health inputs as they are. | [H29] |
| AG-17 | AG5 (mind): `ageLines` with May 28 (no AG5 logic change; the data has it); notice lines for the hairline; a condition line in ON YOU only when a change is big enough to notice ("your jeans are sitting a little looser"), from the record. Request in `requests/MIND1_sight_aging.md`. | [H29], MIND1 |
| AG-18 | AG6 (his file): "Your age and birthday are in CURRENT STATE." stays right (no date in the file). The Venice paste documents state 22 now and May 28 as his birthday; the doc pipeline moves the number each May 28. | with the canon text update |
| AG-19 | AG7 (rig): use and life integrals also count when his face and body are stepped headless in Phase 2 (their applied values are real), never from the runner with no body. | [R6] |

### B.5 Health readings (draft, for AG-15)

Every input is a reading the phone or his code really gives. None is his use of a sense.

| Input | Where it comes from | Counts as |
|---|---|---|
| Battery health | Phase 2: `ACTION_BATTERY_CHANGED` `EXTRA_HEALTH` (and `EXTRA_CYCLE_COUNT` where the phone gives it); Termux: `termux-battery-status` `health` | GOOD is well; OVERHEAT, DEAD, OVER_VOLTAGE, COLD are unwell while they last |
| Heat strain | thermal status SEVERE or worse, or battery ≥ 44 °C (today's "really hot"), in minutes a day, **whatever the cause** | strain; sight's tiers back off first, so seeing alone rarely gets there (LIVE_SIGHT §20.11) |
| Room to live | free space on the data partition (Phase 2 `StatFs`; Termux `df` on `data/`) | under 10% free is crowded (E) |
| Bloat | his own folders (`data/`, logs, caches, archives) against what his records need; growth a week | bloat up is unwell; a clean-up (his or the owner's) shows the next day |
| Code kept up | errors a day in `serve.py`, the page and the runner (logged kinds, never contents), restarts by the supervisor, failed start-up checks | fewer is well |
| Kept up by him | his own maintenance acts (a clean-up of his caches and logs inside his own folders, a tidy of his records), when the hands lane gives him that act | well |

Not inputs: battery drawn by sight or any sense, time on screen, how much he talks. Those are living, not illness. Sight's battery per tier is shown in Settings so the owner sees the real cost.

### B.6 Condition and weight (draft, for AG-15)

- `health` = the mean of the inputs above for the day, 0–1, kept as a 30-day series.
- `condition` moves toward the 30-day health level, at most about 0.5 kg a week of body change (a sustainable human rate, E), and inside the §4.5 "nobody notices day to day" budget for every outline.
- It drives a small set of body outline channels (waist, belly, thighs, face fullness) in group `condition`, **not `forwardOnly`**: it goes both ways.
- Range: the R2-read range (B.7). A drift outside it waits for a repaint and its R2 read; until then the nude path keeps the last R2-passed art.
- He notices it only when it is big enough to see, as with aging lines.

### B.7 The fixed line on his nude art, for everything above

- Small changes ride approved layers as rig values (aging offsets, condition outlines, nail length and polish masks, the hairline mask). The canon pass's R2 reads on rendered rig frames (as DECISIONS EV already requires for physics) include the extremes of these ranges: condition low and high, nails bare-short and long-polished, hairline at its 44-year value. Inside those ranges no new read is needed.
- Anything outside them, and every repaint (aging milestone, a larger condition change), keeps the last R2-passed version on the nude path until the new art passes its own two-panel read.

---

## Request files written

In `rig2/amend/requests/`:
- `PHASE2_livesight_L10.md`: Phase 2 builder.
- `HANDS_livesight_L5_L11.md`: hands builders (serve.py, spend.py, senses.py, L11).
- `HANDS_nails_health.md`: hands builders (nails as look state; health readings; his clean-up act).
- `MIND1_sight_aging.md`: MIND1 lane.
- `CANON_nails_hairline_condition.md`: canon pass.
- `R0_aging_condition.md`: R0.
- `R4_livesight.md`: R4 (gaze.js and the generators; not in the task's list, but `gazeNow().lid/jump` and the blink inputs are R4's).

## Counts

| Tree / owner | Deltas | Code changes | Test additions or changes | [now] | [build-to] | later |
|---|---|---|---|---|---|---|
| livesight_build L0 (built) | 4 (LS-1–4) | 0 to `owner.js`; 1 test double | 1 new test file | 3 | — | — |
| livesight_build L1–L4 (not written) | 27 (LS-5–31) | 24 | 3 test groups (LS-13, 23, 30) | — | 27 | lid/jump live values after R4; NativeSource live after Phase 2 |
| Later live sight packages | 7 (LS-32–38) | — | — | — | — | H29, MIND1, R4/R6, Phase 2, lead item 2 |
| aging_build AG0 (built) | 7 (AG-1–7) | 5 | 2 | 7 | — | — |
| aging_build AG1–AG3a (not written) | 7 (AG-8–14) | — | — | — | 7 | — |
| Aging, later | 5 (AG-15–19) | — | — | AG-15 pure parts | — | H29, R6, MIND1, canon text |
| **Total** | **57** | | | **10 [now]** | **34 [build-to]** | **12 later + AG-15 wiring** |

Sources for the new figures in part B:
- Fingernails about 3.47 mm a month, toenails 1.62 (healthy young adults): [Yaemsiri et al. 2010, PubMed 19744178](https://pubmed.ncbi.nlm.nih.gov/19744178/); [BioNumbers 112380](https://bionumbers.hms.harvard.edu/bionumber.aspx?id=112380). No difference by hand dominance: same study, and [Indian J Plast Surg 2024](https://www.thieme-connect.de/products/ejournals/html/10.1055/s-0044-1790200).
- Ordinary polish chips in about a week (expert consensus, no clinical study found): [Harvard Health on nail polish](https://www.health.harvard.edu/blog/a-look-at-the-effects-of-nail-polish-on-nail-health-and-safety-2019112118231); [L'Oréal Paris](https://www.lorealparisusa.com/beauty-magazine/beauty-tips/beauty-trends/how-to-make-nail-polish-last-longer.aspx).
- Battery readings: [Android BatteryManager](https://developer.android.com/reference/android/os/BatteryManager) (`EXTRA_HEALTH`, `EXTRA_TEMPERATURE`, `EXTRA_CYCLE_COUNT`; the state-of-health property is a system API and is not used).
