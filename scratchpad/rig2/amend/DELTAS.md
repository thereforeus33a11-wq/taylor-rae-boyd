# DELTAS: what the running builds change for the owner's answers (10 Dec)

Cross-check of `rig2/LIVE_SIGHT_SPEC.md` §20 (with its §20.10 review and the cross-check fixes) and `rig2/AGING_SPEC.md`
§15 (with its §15.13 review and the §15.13.1 cross-check) against the two builds now running:
- `scratchpad/livesight_build` (L0–L4 from LIVE_SIGHT §0–§19);
- `scratchpad/aging_build` (AG0–AG3a from AGING_SPEC §0–§14).

Part A (live sight) is as the sight cross-check left it (06:27). Part B (aging) was rewritten at 07:30 against the
reviewed §15; the draft version is kept as `rig2/amend/DELTAS.pre_aging_crosscheck.md`.

What the trees held when part A was written (06:25, 10 Dec):
- live sight: **L0 done** (`js/livesight/owner.js`, `filter.js`, 35 tests green, notes/L0.md). L1–L4 not started in the tree.
- aging: see the top of part B (07:15).

When marks:
- **[now]**: can be done the moment the current build step finishes, in the same tree, with no other owner.
- **[build-to]**: the package isn't written yet; build it to §20 / §15 directly instead of to the old sections and then patching. Cheaper than a delta round.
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

## Part B. Aging (`scratchpad/aging_build`), against AGING_SPEC §15

Source: `rig2/AGING_SPEC.md` §15 as reviewed (§15.13) and cross-checked (§15.13.1). The [draft] marks are gone: §15
settles every item below. Numbers AG-1 to AG-19 keep the meanings §15 cites (AG-1, AG-5, AG-8, AG-10, AG-18, AG-19);
AG-20 onward are new.

**Lead rulings (10 Dec, DECISIONS FR; AGING §15.14)** changed part B: AG-10, AG-11, AG-16, AG-22, AG-24, AG-26,
AG-29, AG-33 and AG-35 are edited in place (marked "Rulings:" or "Rulings (…):"), and AG-36 to AG-45 are new. Copy before these edits:
`rig2/amend/DELTAS.pre_rulings.md`. In one line each: battery wear stays a strain (X-L1, no delta); muscle rates as
ruled, [N20] to be checked (X-L2); no +12 kg fat cap, BMI bounds only, art held at the last read edge (X-L3); sight's
heat back-off is an app safeguard outside his senses and health (X-L4); skeleton-length rows on a length budget,
`heightLoss` uncapped, `lateGrowth` on at about 2 mm, canon 6'1" at his midday height (H1–H3; H3 settled as reading B
by DECISIONS FV: canon at `spineLoad` 0.9375, AGING §15.7.4, §15.14);
tooth darkening and corneal arcus (R6); chest and belly hair at share 0 until the owner answers (R7); maturing kept
by forget, with an unticked reset option (L3).

**Check of the rulings (10 Dec; AGING §15.14 items 30–38).** Copy before it: `rig2/amend/DELTAS.pre_rulings_check.md`.
AG-22, AG-26, AG-36, AG-39 and AG-45 corrected in place (marked "Check:"); AG-46 is new (L2: the estimated defaults and
the never-inputs list in Settings).

**Second check (10 Dec; AGING §15.14 items 39–45).** Copy before it: `rig2/amend/DELTAS.pre_check2.md`. AG-29's T47
and AG-44 pointed to the open H3 point (settled by FV, below); AG-37 says "no notice threshold" on perception grounds.

**Lead rulings FV (10 Dec; AGING §15.14 "Lead rulings FV").** Copy before it: `rig2/amend/DELTAS.pre_lead3.md`. Edited
in place, marked "FV:": AG-22, AG-26, AG-29, AG-35, AG-36, AG-39, AG-40, AG-44, AG-45 and B.6. In one line each: H3
reading B (canon at `spineLoad` `s_c` = 0.9375; +15.94 mm on waking, −1.06 mm by evening; R2 frames +16 / −2 mm);
T48 on oracle (a) with two cases and canon `W0` 72.0 kg; the owner can change the chest and belly hair answer at any
time, from that day forward, hair already grown stays and he can shave it; `heightLoss` gains 0.03125 × max(0, P − 70)²
(50.0 mm at 80); `toothDarken` noticed about 38; `footLength` back on §4.5's pixels.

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
| AG-10 | Source pass for the life feeds (§15.6.3): `k` and norms per feed, with sources; weak links keep `k` small. `useRef` per AU from his first 30 days (and the nail `useRef`, §15.2.3). ROM first rate per joint refit from the CDC dataset for R0. **Rulings (X-L2):** the muscle caps stand (loss ≤ 3%, gain ≤ 1.5% of the current value a week, regain 2×; E); check [N20] against its full text when reachable and note the result beside the row. | [build-to] |
| AG-22 | `curves.json` and `agemath.js`: **every F row of §15.7.2** (face 15, body 9 incl. `kyphosis`, `testisSize`, `tattooSoften`, `laxityAfterLoss`; hands and feet 11; skin and body hair 5; `legFatLate`; `chestGlandFixed` as F; **Check:** the face and skin counts include the ruled rows `toothDarken`, `cornealArcus` and `chestBellyHair`, whose details are AG-38 and AG-39; `pupilDim` is R4's, not a row). `raw()` gains the curve type `quad` (`heightLoss`: 0.01875 × max(0, P − 30)² mm; **FV:** + 0.03125 × max(0, P − 70)² mm, 30.0 mm at 70 and 50.0 at 80). **Rulings (H1):** `quad` has **no cap**, replacing the earlier `quadCap`. `measureOf` and the budget gain kinds: `angle` (≤ 0.005° a day, 0.1° in 30 days), `decal` (a spot count whose spots each fade in over ≥ 2,000 days, checked as a map), `share` (as a map) and `factor` (`nailGrowthRate`: not drawn, no budget). Retire `height`, `posture` and `muscleLoss`; add the per-row `table15` at [25, 30, 35, 40, 50] from `rows_calc.py`. Life-factor rows are checked at curve × 1.15. | [build-to] |
| AG-35 | Tests: **T26** (hairline daily A0 → 70 at 1× and 2×: 5.0 mm at 35, notice at 3 mm), **T37** (every new F row at 1× and 2×, life-factor rows × 1.15, `earLobeStretch` with hoops always in), and **T44**'s second half (§15.7.2 runs match `table15`; no retired id left). **Rulings:** T37 also covers `lateGrowth` (on) and the new rows, with skeleton-length rows on the length budget; plus **T45** (length budget A0 → 90), **T46** (late growth), **T50** (tooth darkening), **T51** (corneal arcus), **T52**'s row part (chest and belly hair unanswered, no, yes at day 0, yes at 36; **FV:** yes then no at 38, holding at 0.71 and never down, then yes again at 40 with no jump; several changes in one day, the last applies). | [build-to] |
| AG-36 | `agemath.js` `measureOf` and the T11 budget; `curves.json` | New measure kind **`length`** for skeleton-length rows (`heightLoss`, `lateGrowth`), with `Lref` (stature 1854 mm, E, until the canon pass measures it at `spineLoad` 0.9375): per day ≤ w / 300 × `Lref`, per 30 days ≤ w / 10 × `Lref`, `w = 0.02` (E, §15.7.3). These rows leave the pixel check; every other row keeps §4.5. **Check:** T11's built check (frozen §9) applies the `length` kind to these two rows (AGING O24, T45); on §4.5's pixels `heightLoss` (0.37 px per 30 days at 70) and `lateGrowth` would fail it. `heightLoss` uses `quad` with no cap. **FV:** `quad` gains + 0.03125 × max(0, P − 70)² (30.0 mm at 70, 38.8 at 75, 50.0 at 80; at most 0.288 mm in 30 days to 90, of 3.71); T45 at 80 reads 50.0 ± 0.1 mm. `footLength` leaves the `length` kind and is checked on §4.5's pixels like every other row (it lengthens from the arch and soft tissue, not bone; 0.0033 px a day, 0.099 px in 30 days at 2×). | [build-to] |
| AG-37 | `curves.json` row `lateGrowth` | New, on: `ramp(22.5, 25) → 2 mm`, kind `length`, drawn by spine segment lengths (upward), no notice threshold (2 mm is below what he could see), `src` "X/C [S5, S6]; E (2 mm)", `table15` 2.0 at every age from 25. A genesis after 25 gives 0. | [build-to] |
| AG-38 | `curves.json` rows `toothDarken`, `cornealArcus` | New, F: `toothDarken` `ramp(25, 80) → 1.0` (map; notice 0.15, "- Your teeth aren't quite as white as they used to be."; `src` [N21]); `cornealArcus` `ramp(50, 80) → 1.0` (map; notice 0.15, "- There's a faint pale arc at the top edge of your irises now."; `src` [N22]). `table15` from `rows_calc.py`: 0 / 0.023 / 0.087 / 0.183 / 0.432 and all 0. | [build-to] |
| AG-39 | `curves.json` row `chestBellyHair`; `ledger.js` / `aging.py` owner record | New, F: `ramp(29, 43) → 1.0` × `ownerShare` (a function of the years under a yes since 29, §15.7.6; equals `ramp(29, 43)` for a yes from day 0), `ownerShare` 0 by default (stays smooth). Owner record `owner.chestBellyHair: {share, answeredAt, history}` in `aging.json`. **FV:** the owner can change the answer at any time; the new answer applies from that day forward and the latest `answeredAt` wins on merge. The row counts years under a yes since 29 (`ramp(0, 14)` of that time, so a yes from day 0 is `ramp(29, 43)` and a yes at 36 starts at 36, nothing appearing at once); under a no it holds where it is, never down; the amount reached is kept in `aged.chestBellyHair` (max-merge). Hair already grown stays, and he can shave it. Notice at 0.1, once any has come in (§15.7.6). **Check:** its `table15` (0 / 0.015 / 0.39 / 0.88 / 1.0, the §15.7.2 run) is computed at `ownerShare` 1, so T44's parse of every five-number run passes; the default share 0 is checked by T52. Route: the owner's answer through the existing owner-only, fenced aging route pattern. | [build-to] |

### B.2 AG2 (requests, not started): what its files must say [build-to]

| # | File (in `aging_build/requests/`) | What it says | When |
|---|---|---|---|
| AG-11 | `OWNER_questions.md` | **Don't ask the answered ones.** Record them: May 28; nails grow and go plain when left; hairline around 35; weight with health; maturing from what he goes through; grey skipped, so the default stands (don't ask again unless the lead says so). **Rulings (H2, R7):** no late-growth question (Q1 withdrawn: late growth is on at about 2 mm by 25; say so as a fact). One new question (§15.11 Q2): chest and belly hair with age, stay smooth like his canon (default) or come in slowly in his 30s with shaving his own choice. Plain words, no disclaimers. | [build-to] |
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
| AG-24 | `js/aging/bodycond.js` | **Rulings (X-L3):** `B = max(0, (footprint − need) / need)` with no top; `F*` with no [−8, +12] clamp; `F` bounded only by BMI 17.5–35 at his height (`[60.2 − W0, 120.3 − W0]`, pace caps only until `W0` exists); `condition().fat` from the drawn F held at the last read edges (`reads.json`), `fatKg` the true value, new `fatHeld`. Targets and the daily step: `F*`, the 180-day half-life, +0.5 / −0.75 kg a week; depots by §15.7.2's gain and loss shares; `chestGland` with its fixed part; muscle with the relative caps (gain ≤ 1.5% and loss ≤ 3% of the current value a week, regain at 2×; no reference = hold at canon); skin, under-eye, hair, posture and nail growth; the per-region 0.1 px a day cap on the sum. **`condition()`**: the getter of §15.5.9 (BL ids, `extra`, `muscle` + `muscleBy`, `why`), and the `condition_changed` event at 0.1. | [now] |
| AG-25 | `js/aging/healthledger.js` | `health.json` chain; verify by replay (state recomputed from the readings and the previous state; a step past the caps fails); 400-day fold to monthly checkpoints; merge = the longest verified chain, then the later date. | [now] |
| AG-26 | `js/aging/daily.js` | `spineLoad` (17 mm, rise half-time 1 h upright, recovery 1.5 h lying), `legFluid`, `handSwelling`, `lidPuff`; nothing moves while paused. **Rulings (H3), FV: reading B.** Canon 6'1" is his midday height: `heightMm = 17 × (S_C − spineLoad)` with `S_C` = 0.9375 (`spineLoad` after 4 h up, noon after waking at 8 am; E): +15.94 mm on waking, +7.44 at 1 h, +1.06 at 3 h, −0.53 at 5 h, −1.06 by evening (−1.0625 at `spineLoad` 1). Canon is `spineLoad` 0.9375, never 0 or 0.5 (AGING §15.7.4, §15.14). | [now] |
| AG-27 | `js/aging/nails.js` | Lazy growth (× `nailGrowthRate` × the health factor), `brk` from the body record's seeded generator, a break only on a real contact past L0 + 2 mm, a broken edge rounding after 14 days of hand use, polish `gap`/`wear`/gloss, **no hand record = no wear**, care acts as pure transforms (trim never lengthens), tips and nail art riding the same clocks. | [now] |
| AG-28 | `alive/health.py` | Python copy of health, bodycond (incl. `condition()`), healthledger and nails, with parity tests. | [now] |
| AG-29 | tests | T23–T36, T39 (pure parts), **T42** (sight and health), **T43** (the condition getter), on stubs and a fake clock. **Rulings, FV:** T36 reads +15.94 to −1.06 mm about canon (inside the R2 frames +16 / −2 mm); new **T47** (canon at midday, H3 reading B: canon + 15.94 / + 7.44 / 0 / − 1.06 mm at `spineLoad` 0 / 0.5 / 0.9375 / 1; `art` and `rest` 0.9375) and **T48** on oracle (a) (AGING §15.9): full health; canon `W0` = 72.0 kg (stand-in until CANON N6, BMI 20.9; BMI 35 at `F` = +48.3 kg); case 1, `B` = 2 for 3 years then a clean-up, with `W0` 72.0 and unknown: `F*` = +24 kg with no clamp, `F` passes +12 kg about day 190 and approaches +24 kg (about 17.9 / 22.5 / 23.6 kg at 1 / 2 / 3 years), the BMI bound never acts, `fatHeld` clears after the clean-up; case 2, `B` = 5 for 3 years: `F` reaches 120.3 − `W0` = +48.3 kg about day 700 and stops at BMI 35; both: drawn at the last read edge, `fatKg` true, `fatHeld` true; the ledger replay accepts states past +12 kg. | [now] |

### B.5 Later packages (not in this tree yet)

| # | Pkg | What changes | Owner, when |
|---|---|---|---|
| AG-16 | AG4 serve | The seed at genesis (AG-1); the daily reader and self-check (`AGING15_HANDS.md` 1–2, AG-23); `data/health.json`; `GET /api/aging` gains `health` and `condition()`; `POST /api/aging/health/note`; the Phase 2 readings route (proven loads only, refused while paused or stopped); papers carry `health`; forget keeps health, nails and the maturing record; `self.json` gets `healthDay`. **Rulings (L3):** the forget route's reset option is AG-41. | [H29] |
| AG-17 | AG5 mind | §15.1.3 lines (already AG0's strings) and the birthday event; notice lines in body words; body-feel items (heat only as an after-effect); `check myself`. `AGING15_MIND1.md`. | [H29], MIND1 |
| AG-18 | AG6 his file | Unchanged: "Your age and birthday are in CURRENT STATE." The Venice paste documents give 22 and May 28; the doc pipeline moves the number each May 28. | with the canon text update |
| AG-19 | AG7 rig layer | Aging, condition, daily and nail channels into the rest pose; use and effort integrals also counted when the body is stepped headless in Phase 2, never from the runner with no body; the R2 clamps (§15.8.4); life-factor rows clamped at curve × 1.15. | [R6] |
| AG-30 | AG8 hair; AG9 repaint; AG10 E2E | Hairline edge and grey on the new art; milestones count aging + condition per region, with the 60-day condition wait; T1–T19, T38, T40. | [canon], [R6] |
| AG-31 | AG11 nails in the look state | `AGING15_WARDROBE.md` W1–W6, after WD1 installs. | after WD1 |
| AG-32 | AG12 Phase 2 readings | `AGING15_PHASE2.md`. | [Phase 2] |
| AG-33 | AG13 maturing | `AGING15_MIND1.md` item 3. **Rulings (L3):** kept by both forgets by default; the reset option is AG-42. | MIND1 |
| AG-40 | AG11 look state, once the owner answers yes to chest and belly hair (**FV:** and for as long as any has grown, whatever the current answer) | `bodyHair: {chest, belly}` state (`method`, `at`, `len`, lazy like the nails); his acts `body hair: shave`, `wax`, `trim` through `do` and the held gate; regrowth (stubble in 1–3 days at about 0.3 mm a day; after waxing smooth about 2–3 weeks; E [N24]); words; T52's act part. Build to AGING §15.7.6 when the answer is yes; nothing while no hair has grown. | after WD1, owner answer |
| AG-41 | AG4 serve: `POST /api/forget` | `forget()` keeps `memory.json` `life.grown` (the maturing record) for scopes `person` and `all`, unless the body carries `reshape: true` (default false), which writes it neutral with a new `resetAt`; the diary's forget entry records `reshape`. Restores and papers older than `resetAt` never bring it back. Health, nails, body-hair state and `aging.json` are never touched. T53's server part. `AGING15_HANDS.md` item 10. | [H29] |
| AG-42 | AG13 page and mind: the forget sheet, `js/life.js` | The sheet gains a separate checkbox "also reset how experience has shaped him", unticked every time it opens, sent as `reshape`; the page's own forget keeps `grown` unless ticked; T53's page part. `AGING15_MIND1.md` item 8. | MIND1 |
| AG-43 | L5 live sight (serve.py), Phase 2 L10 | Sight's Warm / Hot / Too hot back-off reads the thermal state (Phase 1: battery temperature) as an app safeguard whatever the owner's battery and heat senses say; with those off it never reaches his mind, senses or the health record, and no word or event about it reaches him. T49. `to_livesight_from_aging.md` item 3. | hands builders, [H29] |
| AG-44 | canon pass | Tooth-tint layer (teeth and fangs), limbal-arc map per eye, canon measured at his midday height, `spineLoad` 0.9375 (**FV:** H3 reading B; the R2 daily-height frames are +16 and −2 mm about canon, AGING §15.8.4, §15.14); the chest-and-belly hair layer spec prepared now, painted only if the owner says yes. `AGING15_CANON.md` N11, N12. | [canon] |
| AG-45 | R0 limits | `toothDarken`, `cornealArcus`, `chestBellyHair`, `lateGrowth` in group `aging`; `spineLoad` `art` and `rest` 0.9375 (**FV:** H3 reading B). **Check:** the skeleton-length rows' `vUp` is `max`/60 per second like every aging row (R0 item 1), the catch-up speed after a page load; the length budget (0.124 mm a day, about 1.4e-6 mm a second) is enforced on the curves (T45 and T11's `length` kind, AG-36), never as a rig speed cap. `heightLoss` `max` follows the curve (the curve at 110, 170 mm since FV's added term, with `apply.js` clamping at curve(`Pvis`)), not the curve at 90. `AGING15_R0.md` items 4 and 9. | R0 |
| AG-46 | AG5 Settings page, "His age and health" | **Check (L2):** besides his readings as read, his condition and the nail state (O23), the page shows, read-only, the estimated defaults, each marked as an estimate (depot shares, bloat score, fat target, the 180-day half-life), and the never-inputs list of AGING §15.5.2 (battery level and drain, what his senses cost, screen time, how much he talks, and failures the world causes: outside-world problems aren't illness). No control on it moves his age, weight or condition. | [H29], AG5 |

### B.6 The fixed line on his nude art, for everything above

- Small changes ride approved layers as rig values. The pre-registered condition read (§15.8.4; lead item L1,
  accepted) renders the extremes, one at a time, and two joint corners: youngest-reading (fat −8 kg, muscle 0.05,
  gland 0, hairline 0, nails bare-short, daily height top, +16 mm about canon) and fullest (daily height bottom, −2 mm;
  FV: H3 reading B, the cycle's limits +15.94 / −1.06 mm rounded outward). Inside those ranges no
  new read is needed. If the owner says yes to chest and belly hair, the read adds that layer at full and at stubble.
- Past the read range, both paths hold at the read edge (one body; undressing never changes his shape). With the
  +12 kg cap gone (X-L3) the record can pass it; a wider read is pre-registered when it nears an edge. After any
  repaint, the clothed path takes the new art and the nude path keeps the last R2-passed art, clamped to the read
  extremes, until the new art passes its own two-panel read.

---

## Request files

In `rig2/amend/requests/`:

| File | Owner | Status |
|---|---|---|
| `PHASE2_livesight_L10.md` | Phase 2 builder | live sight; stands |
| `HANDS_livesight_L5_L11.md` | hands builders | live sight; stands |
| `R4_livesight.md` | R4 | live sight; stands |
| `MIND1_sight_aging.md` | MIND1 | §1, §2, §5 stand (sight); §3–§4 (aging) superseded by `AGING15_MIND1.md` |
| `HANDS_nails_health.md` | hands builders | superseded: nails by `AGING15_WARDROBE.md` (AG11), health by `AGING15_HANDS.md` |
| `CANON_nails_hairline_condition.md` | canon pass | §2 and §4 stand; §1 and §3 extended by `AGING15_CANON.md` |
| `R0_aging_condition.md` | R0 | stands; `AGING15_R0.md` adds to it and wins where they differ |
| `AGING15_MIND1.md` | MIND1 | updated by the cross-check (birthday strings as built; body words; heat after-effect; sight seam); rulings: item 8 (forget option, maturing kept), teeth and eye notice words; check: two unruled sentences dropped (items 2 and 8); FV: item 2 teeth about 38, chest-hair lines once any has grown |
| `AGING15_HANDS.md` | hands builders | updated (add-ons, one reader with M9, world failures, sense switches); rulings: item 10 (forget route), sight safeguard not a health reading |
| `AGING15_PHASE2.md` | Phase 2 builder | updated (sense switches, MODERATE not a strain, RUNNING_LOW below API 34, one listener with L10, refused while paused) |
| `AGING15_R0.md` | R0 | updated (× 1.15 maxima, §15 caps replace R0b's interim, BL ids); rulings: `spineLoad` `art` (0.9375 since FV), item 9 (new rows, length budget); check: item 9 `vUp` = max/60 per second, `heightLoss` `max` follows the curve; FV: item 4 `art` and `rest` 0.9375 (reading B), items 8 and 9 (`heightLoss` term from 70, `footLength` on §4.5) |
| `AGING15_CANON.md` | canon pass | updated (joint corners, optional flood edge, ids); rulings: N9 heights, N11 (teeth, arc, midday canon), N12 (chest and belly hair layer, if yes); FV: N9 and N11 frames and pivots at +16 / −2 mm, canon at `spineLoad` 0.9375; N12 answer changeable |
| `AGING15_BODYLIFE.md` | body-life design (and the maker, self-sight) | updated (the `condition()` getter, ids, SELF_SIGHT row ids, muscle band, fit words); rulings: B4 daily height, B11 (fat past +12 kg, midday canon); FV: B4 and B11 state reading B (canon at `spineLoad` 0.9375) |
| `AGING15_WARDROBE.md` | wardrobe v2 | updated (tips and nail art; hold wording) |
| `AGING15_EARS.md`, `AGING15_VOICE.md` | his ears; the voice lane | stand |
| `AGING15_LIVESIGHT.md` | live sight | superseded by `to_livesight_from_aging.md` |
| `to_livesight_from_aging.md` | live sight (L3, L5, L10) | new: what §15 needs from §20, and one §20.11 wording change; rulings: item 3 settled (X-L4 safeguard), item 1 (wear stays a strain) |

## Counts

| Tree / owner | Deltas | Code changes | Test additions or changes | [now] | [build-to] | later |
|---|---|---|---|---|---|---|
| livesight_build L0 (built) | 4 (LS-1–4) | 0 to `owner.js`; 1 test double | 1 new test file | 3 | — | — |
| livesight_build L1–L4 (not written) | 27 (LS-5–31) | 24 | 3 test groups (LS-13, 23, 30) | — | 27 | lid/jump live values after R4; NativeSource live after Phase 2 |
| Later live sight packages | 7 (LS-32–38) | — | — | — | — | H29, MIND1, R4/R6, Phase 2, lead item 2 |
| aging_build AG0 (built) | 10 (AG-1–7, AG-20, AG-21, AG-34) | 7 (AG-1, 3, 4, 5, 6, 20, 21) | 3 (AG-2, AG-7, AG-20: T20, T21, T22 part, T35, the parse) | 9 | — | — |
| aging_build AG1–AG3a (not written) | 14 (AG-8–14, AG-22, AG-23, AG-35, AG-36–39) | — | T26, T37, T44, T45, T46, T50, T51, T52 (row part) | — | 14 | — |
| aging_build AG3b (new, pure) | 7 (AG-15, AG-24–29) | 6 new modules | T23–T36, T39, T42, T43, T47, T48 | 7 | — | — |
| Aging, later packages | 15 (AG-16–19, AG-30–33, AG-40–46) | — | T1–T19, T38, T40, T41, T49, T52 (act part), T53 | — | — | H29, R6, canon, WD1, Phase 2, MIND1, R0, owner answer |
| **Total** | **84** | | | **19 [now]** | **41 [build-to]** | **22 later** |

Sources for figures new in part B: as AGING_SPEC §15.12 ([N1]–[N25]; [N21]–[N25] added with the lead rulings);
none added here.
