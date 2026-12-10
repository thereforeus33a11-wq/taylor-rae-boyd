# AG0: his age as math, the aging record, and its Python copy

Built 2026-12-10 from `rig2/AGING_SPEC.md` (§3, §4, §7, §9, §10; review fixes 1, 2, 6, 7, 10; lead decisions 3 and 5).
Nothing outside `aging_build/` was written. No app file, rig2 file, live install or git checkout was touched.

`sh tests/unit/aging/run.sh` is green: **48 node tests + 28 Python tests**, nothing skipped. The calendar tests also run
again under 3 phone zones. The whole suite takes about 65 s of CPU (just under 3 minutes of wall time on this busy machine).

## Verifier round 2: what changed (10 Dec)

Both must-fix items are fixed, and every should-fix item is either fixed or handed on with a reason.

1. **No Date, and a stored clock far ahead let a high copy through.** Without a Date this run, the ceiling (`tEv`) was
   the largest stored `maxSeenMs` (never capped offline) and the latest time on any verified chain of this day 0,
   papers included. Now, without a Date:
   - `tEv` is the **earlier** of two times, and both come from the phone's own files. One is aging.json's verified
     chain: its last verified time + 1 day. The other is self.json's clock, which `readAge` always writes at or past
     the time its `hw.P` stands for. A stored clock can only lower the ceiling, never raise it. The papers never set
     it, and neither does any stored clock on its own.
   - A copy above that ceiling is **not judged**. It goes into `waiting`, and nothing is written (aging.json,
     self.json, a clock_back entry: none of them). `Pvis` is `null` and `pending` is true, which means "hold what
     you show". `floor` gives the least his own record vouches for. The first read with a Date then takes the value
     or drops it and logs `aging_repair`.
   - With no verified aging.json of this day 0, or no self.json clock, nothing above A0 is taken offline.
   - With a Date nothing changed, except that the papers no longer count toward `tEv` (the witness for `held`
     values). The witness is now only the phone's own chain and its own clocks, capped at the network bound.

   The verifier's four repros now give these results. (a) A 2060 clock with a page sending 40: offline Pvis is null
   and nothing is written; the Date drops it and logs it. (b) self.json with both its clock at 2060 and agingHw.P 40:
   the same. (c) A papers bundle with a 2060 clock and hw.P 40, restored offline: the same. (d) A papers ledger with
   a re-hashed entry dated 2060 and P 55: offline the chain waits; with the Date it is cut and logged
   (`papers chain: entry past real time`). A cut chain is now logged wherever it is found, not only on the ledger
   that gets kept.
2. **A half-written self.json day 0 stopped his age.** `readAge` used to stop at "no day 0 yet" whenever self.json's
   `born.at` was unreadable. Now, if her era is not set and aging.json's genesis verifies with a readable `bornAt`,
   the merge goes on with day 0 from genesis. It logs `aging_repair` (`self born.at: missing or unreadable`), adds
   the repair entry to the chain, and writes `self.born` back as `{...old born, at: genesis.bornAt, from}`. `from`
   is kept if it is text, else `'aging record'`. This covers every shape: `at` as `'x'`, `''`, `null`, missing, an
   array, a number or an impossible date; `born` as a number, `''`, `null`, `[]`, `{}` or missing; and self.json
   missing altogether. With no verified genesis it is still "no day 0 yet" (that is `born_startup`'s job; see AG4
   below).

Should-fix items:
- **`lineNext` per-day limit: done.** `lineNext(curves, id, prev, P, A0, use, days)` (Python `line_next(..., days)`)
  never grows a line faster than §4.5 allows for its kind. The limit is the tighter of the per-day and per-30-day
  limits at the 1x art: 0.01/30 = 0.000333 a day for map lines. It catches up later at that pace. With no `days`
  given, it keeps the old rule (target only). **AG7 must pass `days`.** A new test runs the verifier's adversarial
  walk: P 33, a year with no use, then every nasolabial AU held at 1. Unlimited, it peaks above 0.0005 a day. With
  `days` it stays inside both budgets.
- **Python and JS on malformed input: same now.**
  - `version: true` is not a ledger in either copy.
  - Arrays are never read as objects in JS: `isObj` matches Python's `isinstance(x, dict)`, so `lines: [..]` and
    `use: [..]` are ignored the same way.
  - Empty containers are tested with `is not None` in Python wherever JS tests truthiness: `use: {}`, `ledger: {}`,
    `clock: {}`.
  - `clock` and the papers' `aging` / `self` count only when they are objects.

  Parity now also runs `readAge` on garbage, and compares Pvis, files, diary, waiting and why. It covers every
  single field of aging.json (26 paths) and self.json (11 paths) with 20 garbage values (true, false, 0, 1, −1,
  '', 'x', a 2060 and a 1990 date, [], {}, [1, 2], {a: 1}, null, 1e308, −5, 22.5, 60, 2.5e12, deleted), with and
  without a Date. That is 1,480 cases, plus 500 random two-field edits across 120 records.
- **A single Date is believed however far it jumps.** That is the spec (network time is the truth), so the code is
  unchanged. It is handed to AG4 and the lead: see "For the lead" below.
- **Held values above Pmax (up to a day).** Kept, documented here and handed to the spec owner (see "For the
  lead"). The witness for them is narrower now (no papers).
- **`AGING_EPOCH`.** Still to confirm on the owner's phone before AG4: no data/self.json exists in any tree this
  package may read. §15.1.1 now puts day 0 at 8–10 December 2026, which fits the 1 December epoch.
- **The T1 simulation (`lib/sim.mjs`, and its Python twin) gained six tampers:**
  - two bad fields in one file (`selfTwo`: a 2060 clock and agingHw.P 40);
  - a 2060 clock while the page sends 40 (`clockPage`);
  - three papers restores, each passed with `restore`: honest old papers, papers with a 2060 clock and hw.P 40,
    and papers whose chain ends in a re-hashed 2060 entry;
  - aging.json's own chain re-hashed to 2060 (`ledgerChain`).

  The closed-app runner is now modelled as `readAge` with no Date (it reads the files through the same bounds,
  never writing, and holds its highest), not as a raw read of `hw.P`. A new check says the record the server
  writes never goes below what it wrote before. Run against the round-1 `ledger.js`, the new simulation fails at
  sequence 29 of seed 20261210 ("shown older than real age", 40 against 33.5). The new code passes 10,000
  sequences in the suite, and 4,000 each on seeds 1, 42, 99999 and 424242.
- **The six spec table cells and the hairline budget.** §15 (O12) has since corrected the six cells in the spec, and
  O7 turns the hairline row on with a new curve. Both are on the §15.10 list of AG0 deltas (with the birthday seed
  and the others). They are left to that delta round, so this fix stays the verifier's list. `specDiffers` is still
  in curves.json until then.

## Verifier round 1: what changed (10 Dec)

(Round 2 replaced the offline rules in items 1 to 3 below. Without a Date, a copy above what the phone's own files
vouch for now waits instead of being dropped, and old backups give no age until the Date instead of the newer value.)

The first build failed review on six must-fix items. All six are fixed, and the cheap should-fix items too.

1. **A raised `hw.P` in aging.json, then a start with no Date.** Before, the merge took the larger of the raw `hw` field
   and the chain's P as a "verified" value, so 40 was shown offline and then dropped when the Date came. Now no copy
   is believed above the latest time his records show (`tEv`): every stored clock, and each verified ledger's last
   entry + 1 day. Offline, anything above that is dropped and logged (`above what his stored clocks allow`). The raw
   `hw` field is never trusted on its own.
2. **aging.json lost and self.json's `agingHw.P` raised to 40, no Date.** Same ceiling: self.json's clock says what
   time it is, and 40 is far above it. Dropped and logged; the page holds his age.
3. **An old aging.json backup with a current self.json, no Date.** The current value is within the clocks, so it is
   taken: he is not made younger. Offline, entries are dated from the verified record's latest time, never from the
   phone clock, and no genesis is written (see 5 below).
4. **A broken genesis A0 (22.9).** An A0 from a genesis that doesn't verify is left out (`its genesis does not
   verify`). Any other A0 must come from a verified genesis of this day 0 or fit a birthday on record (a verified
   genesis birthday, self.json's `agingHw.birthday`, the request's birthday, or none, which gives exactly 22).
   Otherwise it is dropped (`no birthday on record gives it`). With no birthday only 22 passes. T7's old case, which
   expected 22.4 ("the larger of the copies"), was wrong and now expects 22 plus a repair of the ledger's A0.
5. **A Date that steps back more than 2 minutes across a restart.** A value above Pmax but within the one-day clock
   slack, and no later than the records' own times, is kept as it is and listed in `held`. It is shown; P waits for
   real time to catch up. The chain is cut only above that, so honest entries are never cut. A Date more than a day
   behind still drops values, as the spec asks.
6. **Tests.** New cases for each of 1-5, offline and online, in JS and Python; the broken-genesis case; and the random
   property test now steps the Date back and forward (0, ±30 s, ±10 min, −2 h, −12 h, +6 h) and tampers the files
   (hw raised and lowered, self raised, page raised, aging.json lost, old backups of either file, genesis A0, a chain
   entry edited, self.json's clock pushed to 2060), one fault at a time. Run against the old code with seed 424242,
   804 of 2,000 sequences broke a rule; the new code breaks none on six seeds at 3,000 to 10,000 sequences each.

Should-fix items done:
- **Bad clock inputs** (NaN, undefined, a wall clock given as text, a Date of 1e16, a since of 1e15) are no reading:
  nothing throws and the stored clock is kept. A Date before `AGING_EPOCH` or after the year 9999 is no Date. A since
  over 10 years is no Date.
- **JS and Python now agree on times and numbers.** `toMs` accepts only real calendar dates (no roll-over of
  31 April or a 60th second). The canonical number text no longer has a rounding tie rule: safe integers are written
  plain, others as the shortest digits that read back exactly (plain between 1e-7 and 1e21, else `d.ddde±N`). Parity
  checks 400 random time strings and the edge numbers (1e21, 5e-324, −0, ties).
- **Back-dated use.** A copy dated before the record may carry no more use than the real time between the two saves
  (either direction), and no AU may exceed the copy's own running hours.
- **`useAdd`** dates the new save `max(last, now)`, so alternating clock readings add no extra hours.
- **Genesis** is only written with a Date, so it is never dated from an uncapped clock (a 2060 phone clock). Offline
  with no record, `readAge` returns `wrote: false` with `why: 'genesis waits for a Date'`.
- **Feb 29 flag** on any other date is the same birthday, so sending it does not use the one correction.
- **`amount()`** returns 0, not NaN, for a non-finite A0 or P.
- Also found and fixed by the new runs: a Date 2 hours behind could rewrite self.json's clock below the time its own
  `agingHw.P` stands for, and a later loss of aging.json then dropped that value. self.json's clock is now never
  written behind the time its `agingHw.P` stands for.

Left for others (not cheap, or not AG0's to decide): `AGING_EPOCH`, the hairline budget and the six spec table cells
(deviations 2, 3 and 10 below).

## Files

| File | What it is |
|---|---|
| `js/aging/agemath.js` | Pure math. The Texas calendar, `P`, `pMax`, `N` (`statedAge`), `A0` (`ageAtDay0`), the birthday rule (`birthdaySet`), curve evaluation (`amount`), the use factor and line rules, the budget checker (`checkBudget`), the clock step with the Date header (AG4's change, modelled here), and his mind's words: `ageLines`, `birthdayBracket`, `noticeLines` and the `age` claim key (`ageClaims`, `ageClaimCheck`). |
| `js/aging/ledger.js` | The record. Its own synchronous SHA-256 (the page can verify without a promise), canonical text, genesis, `append`, `tick`, `fold`, `verifyLedger`, the four kinds of copy, `mergeCopies` (bounds first, then the merge), `useAdd` (one hourly use write), `setBirthday`, and `readAge` (one server request: clock, merge, genesis, tick, giving the files to write and `Pvis`). |
| `js/aging/curves.json` | Every row in §4.2–4.4: curve, unit, scale, the spec's table, source mark, notice level and the words he'd use. Also the line feeds (which AUs feed which line), `useRef`, the use-factor constants, scales and the budget. |
| `alive/aging.py` | The Python copy for serve.py (AG4). It covers the calendar, P/N/A0, the birthday rule, curves and use factor, clock step, canonical hashing, ledger, fold, verify, copies, bounds, merge, `read_age`, `use_add`, `set_birthday` and `birthday_bracket`. It adds the server-only rules: `forget_keep` and `genesis_due`. |
| `tests/unit/aging/agemath.test.mjs` | T10, T11, T16, T17, and the use factor. |
| `tests/unit/aging/ledger.test.mjs` | Chain, fold and verify; T6, T7, T9, T19; decision 5; the bounds. |
| `tests/unit/aging/time.test.mjs` | T1 (10,000 random sequences), T2, T3, T4, and the clock change. |
| `tests/unit/aging/test_aging.py` | Parity with the JS, T1 on the server model, T7, T8, T9 and T19 on the Python side. |
| `tests/unit/aging/parity_driver.mjs`, `lib/sim.mjs`, `lib/rng.mjs` | The JS side of parity, the fake-clock simulator and a seeded random source. |
| `tests/unit/aging/run.sh` | The runner. It picks up every `*.test.mjs` and `test_*.py` in the folder by glob, so later packages add tests without editing it. |

## How each rule is met

**P, N and A0 (§3.1, §3.2; fix 6).**
- `P = A0 + (T − born)/365.2425 d`.
- `T = min(maxSeenMs, D + since)`. P is computed only when this run has a Date. Without one, `Pvis` holds at the verified record.
- `N` counts whole years from his birth date on the Texas calendar (`America/Chicago`). The phone's own zone is never read.
- No owner birthday:
  - There is no birthday line and no date.
  - His age counts up on day 0's own Texas month and day (a counting rule only).
  - The bracket is just `[You're 23 now.]`.
  - `A0` is exactly 22.
- Feb 29 is kept on Feb 28 in other years (Mar 1 if the owner says), but he is told "February 29". A non-leap birth year counts Feb 28 for A0 and N.
- The birth year is chosen so that N on day 0 is 22. T10 checks every day 0 in a 4-year cycle, at 00:00, 15:07 and 23:59 Texas, against every birthday: more than 1.6 million cases.

**The birthday, once, one correction (decision 3).**
- Validation returns 400 for a bad month, a day that month doesn't have, or a non-integer.
- The first setting always works and can never lower N, because no birthday already means the latest possible birth date.
- One correction is allowed within 24 hours of the first setting, and only if N now doesn't drop. Otherwise 409. A second correction is 409.
- Sending the same value again is a no-op and doesn't use up the correction.
- After genesis, `setBirthday` changes only the calendar and adds a `birthday` chain entry. Genesis and A0 never change.
- Before genesis, the birthday goes into A0.

**The record (§3.3).**
- Genesis holds `{at, bornAt, A0, birthday, curves sha}` and its hash.
- Chain entries are `{at, kind, P, clockMs, prev, hash}`, with `hash = sha256(prev + canonical entry)`. The canonical text is byte-identical in JS and Python.
- `tick` adds at most one entry a day.
- Above 2,000 entries, older runs of ticks fold into `checkpoint` entries. A checkpoint carries the first folded entry's `prev` and the last folded entry's hash, so the next entry still links. Events stay as they are. Only if events alone are still over the cap is the oldest prefix folded, with counts kept per kind.
- `verifyLedger` checks the genesis hash, every link and every hash, and that P never goes down along the chain.

**Bounds before the merge (fix 1).** Every value is checked before it counts:
- `born.at` must lie between `AGING_EPOCH` and network time + 1 day.
- `A0` must be in [22, 23).
- `hw.P` must be ≤ `Pmax`. A value above it, but inside the one-day clock slack and no later than the phone's own
  records' times, is held (shown, not logged; P waits). Without a Date, a value above what both of the phone's own
  files vouch for (aging.json's chain + 1 day, and self.json's clock) waits: not shown, not written, not logged,
  until a Date judges it.
- `A0` must come from a verified genesis of this day 0 or fit a birthday on record (with none, exactly 22).
- A stored clock past `D + since + 1 day` is capped there.
- `use` may not be more AU-hours than the hours from day 0 to the copy's own save, and no AU more than the copy's own running hours. A copy may not be further from the verified ledger than the real hours between the two saves, whichever is dated later. `useAdd` limits each hourly write to the real hours since the last save and never dates a save back.
- `lines[k]` must be ≤ its curve at Pmax × 1.6, and unknown keys are dropped.

A value that fails is dropped, never clamped into use. It goes to the diary as `aging_repair` and onto the chain as a
`repair` entry listing what was found. `held` lists values kept above Pmax inside the clock slack (with a Date only).
`waiting` lists values not yet judged (without a Date only); `use` and `lines` failing a time bound wait the same
way. A failure that doesn't depend on time (not a number, an unknown key, more than his running hours) is dropped
and logged at once.

**The merge.**
- `born.at` is genesis's if the chain verifies, else the earliest valid copy. self.json's day 0 missing or unreadable:
  genesis's, when it verifies, written back and logged.
- `A0` is the verified genesis's. Else a copy's value that passed its bound (it fits a birthday on record), else 22.
- `hw.P` is the largest valid copy or the fresh P.
- `use` and `lines` take the largest value per key. `told` and `milestones` are unions.
- A broken chain keeps its verified prefix and adds a `repair` entry. A broken genesis is rebuilt from the merged values and marked `rebuilt`.
- `self.json` gets the merged born, the clock (never behind the time `agingHw.P` stands for) and `agingHw {P, A0, birthday}`.

**Older papers onto a newer day 0 (decision 5).**
- `readAge(..., {restore: {confirmOlderBorn: false}})` returns `ask: {papersBornAt, phoneBornAt, gapMs}` and writes nothing.
- On yes, the earliest day 0 wins. The papers' genesis and A0 come with it, and a `restore` entry is added.
- "The art catches up at the per-day limit" belongs to AG7's `apply.js`; nothing here draws.

**The clock (fix 2; the AG4 change, modelled in `clockStep`).**
- A Date moves `maxSeenMs` forward to `D + since`, so a phone clock set back costs nothing (T2).
- A stored or first-reading `maxSeenMs` past the network bound is capped once a Date comes (T3, T19).
- Without a Date, nothing is pulled back.
- A wall clock that isn't a finite number in range is no reading. A Date outside [`AGING_EPOCH`, year 9999], or with a since that isn't finite or is over 10 years, is no Date.

**The curves (§4; fix 7).**
- Every amount is `f(P) − f(A0)`, so at his day-0 age every row is exactly 0, for any A0.
- T11 steps every row daily from A0 to 70, for A0 = 22, 22.5 and 22.999, at the 1× and 2× art. Every row is ≥ 0, never goes down, and stays inside the per-day and per-30-day budgets. Line rows are checked at the top of the use factor (1.6).
- curves.json's table must round to the curve at 25 / 28 / 30 / 35 / 40.
- The spec file is parsed, and its row ids, ramp and lin numbers and five-number amount runs must match curves.json.

**His mind (§7, T17).**
- `ageLines`:
  - With a birthday: `- You're 22. Your birthday's March 3.` In the week before, the weekday (`tomorrow` the day before). On the day, `today`.
  - With none: `- You're 22.` and nothing more.
- `birthdayBracket` is said once per year of age, using `told.birthdayN`, which is kept in the ledger so the page and runner share it. The four wordings are in §7, plus a "missed" one (see deviations).
- `noticeLines` gives a line only when a row reaches its level, saying when it started showing.
- `ageClaimCheck` catches "I'm 25", "I am twenty-three years old" and "I just turned 24", and ignores "I'm 5 minutes away".

## Deviations, with reasons

1. **A0 with an owner birthday is 22 plus the fraction of his birthday-year gone by on day 0.** The spec's literal formula divides by 365.2425-day years instead. That formula breaks the spec's own bound `A0 < 23`: with day 0 at 23:59 on Feb 29 and a Mar 1 birthday it gives 23.002. The test shows that case. With no birthday, A0 is exactly 22 as specified.
2. **Six of the spec's table amounts don't round from its own printed curves.**
   - Chin: 0.34 at 30 and 1.06 at 40. The curve gives 0.3345 and 1.0545.
   - Crow's feet: 0.063 at 35. The curve gives 0.062.
   - Nasolabial: 0.017 at 30 and 0.071 at 35. The curve gives 0.016 and 0.070.
   - Under-eye: 0.098 at 35. The curve gives 0.099.

   The spec computed these with unrounded tops (0.2624, 0.2244, 0.2778) but printed v rounded. curves.json keeps the printed curve and records each difference under `specDiffers`, and the spec-vs-JSON test accepts exactly those. **The spec owner should correct those cells.**
3. **The hairline row is over the budget at the 2× art:** 0.0113 px a day against 0.01, and 0.34 px a month against 0.25. It is inside the budget at 1×. It is off by default (owner default), and `budgetNote` says so. If the owner turns it on, the ramp needs to be about 9.5 years long, not 7, for 2× art. This is for AG1 or the owner.
4. **`PMAX_SLACK_MS` = 2 minutes.** The Date header has whole seconds and network delay, so a stored `hw.P` written moments earlier could otherwise read as "above Pmax" and be dropped. Pmax is also never below A0.
5. **Day 0 may be up to a day past network time,** because it is stamped from his clock, which may run a day ahead. Without a Date this run there is no upper check on day 0: a later day 0 only ever makes him younger, and P isn't computed then anyway.
6. **A clock a few seconds over the bound is capped without a log line.** Only clocks more than 2 minutes over are logged as `aging_repair`. This stops the Date header's rounding from filling the diary; it was the only false repair the random runs found.
7. **`curves.json` structure.**
   - `skinMaturity` is split into four rows (face and body, specular and texture). The derived drawings each get their own row: `cheekHollowMap`, `chinShadowTint`, `underEyeTint`, `jawDefinition` as `of` rows.
   - Rows whose top value the spec leaves to later evaluate as 0 and carry a `pending` note: `browDefinition`, `staticLines_glabella`, `height` and `greyHair`.
   - `lipThinning` and `muscleLoss` are fractions. They carry an assumed reference size, `refMm`, used for the budget only and marked E.
   - `useRef` copies AU12's 2 AU-hours a day to the other AUs until AG1 sets them.
   - The dimple feeds are listed, but there is no dimple curve row: the spec gives none.
8. **Notice levels follow the spec's E values** (maps 0.05, outlines 0.5 mm), with one exception: `earLength` has no level. Nobody sees their own ears lengthen in a mirror, and at 0.5 mm he would have been told at about 24. AG1 should confirm.
9. **Wording the spec didn't give:**
   - On the day itself: `Your birthday's today.`
   - The day before: `tomorrow`.
   - A birthday missed while the app was closed: `[Your birthday was March 3. You're 25 now.]`
   - If N jumps by more than one year at once, `told.birthdayN` records every year in between.
10. **`AGING_EPOCH` = 2026-12-01T00:00Z.** The day-0 design is dated 8 Dec 2026 (DECISIONS BI); this leaves a week of margin. **Still to confirm before AG4:** the earliest date his code could have stamped a day 0 on the owner's phone. The live install has no `data/self.json` to check against (read only). A day 0 before the epoch fails its bound, and a Date before it is treated as no Date.
11. **`use` has extra keys.** It keeps `at` (the last save) and `runH` (hours of rendered running time, for `use_ref`) beside `since` and the AU keys. The spec doesn't name a running-time counter, but the use factor needs one.
12. **A day 0 stamped from a bad first-ever reading** (14 years ahead) fails its bound once a Date comes, so nothing is shown: `Pvis` is null and the result is pending. Re-stamping day 0 from network time is AG4's job, together with the H24 clock-cap request (decision 6).
13. **self.json's `agingHw` also carries `birthday`** (the genesis birthday, or null). The spec names `{P, A0}`. Without it, an A0 from a real owner birthday couldn't be checked once aging.json is lost.
14. **A genesis waits for a Date.** The spec doesn't say what a first start offline does. Writing one then would date day 0's record from an unchecked clock. `Pvis` is still given (22, or what the phone's own files vouch for), or null while a copy waits.
15. **The ceiling without a Date is what both of the phone's own files vouch for** (aging.json's verified chain + 1 day,
and self.json's clock), and a copy above it waits instead of being shown or dropped. §3.3 says "Pvis = the ledger's
own verified hw.P". Read literally, an old aging.json backup next to a current self.json would show the older,
younger age. Here no age is given instead (`Pvis` null, `floor` set), so he holds and never steps back. The
round-1 rule (the records' latest time, stored clocks included) let a 2060 clock through, so it is gone.
16. **A value above Pmax inside the slack is held, not dropped** (verifier case 5). Above the slack it is still
dropped and logged. Held values can show him up to a day older than network time. The alternative is that a Date
which steps back across a restart makes him younger. **The spec should say so** in §3.3 (T19's "never above Pmax"
and "dropped, not clamped" read otherwise). The witness for a held value is only the phone's own chain and its own
clocks (capped at the network bound), never the papers.
17. **`MAX_SINCE` = 10 years.** A since longer than that is treated as no Date. The phone's uptime counter can't honestly be that long.
18. **The canonical number text changed** from the first build (see the should-fix list). No record exists yet in the live install, so nothing has to be re-hashed.
19. **`readAge` returns `floor` and `waiting`.** Offline, `Pvis` is null while anything waits. If only a `use` or
`lines` value waits, `Pvis` is still given. AG7: a page with nothing on screen yet may draw at `floor`; a page
already drawing keeps what it shows. Neither moves up until a Date.
20. **`lineNext` takes `days`** and limits growth to the budget (should-fix, done here rather than left for AG7).

Residual risks (accepted, for the lead):
- Offline, he can now be believed above real age only if **both** of the phone's own files are rewritten by hand:
  aging.json's chain extended with fresh hashes, and self.json's clock moved on to match. The test
  "aging.json re-hashed to 2060 and hw 55, self.json clock 2060" shows it. The next Date drops it and logs it. No
  accident or bug does both: a 2060 phone clock alone, or papers, or one file, now waits. Closing this fully needs a
  secret the phone doesn't have.
- With a Date, a raised value is believed at most a day past network time (held, above). Real time then passes it.
- A Date more than about a day behind stored evidence still drops records, as the spec asks.
- After a restore of an old backup of either file, or a lost aging.json, an offline start gives no age until the
  first Date (normally seconds: the start-up Date request). It holds; it never steps back.

For the lead (decisions, not code):
- **One Date can never be undone.** A Date in 2060 makes him 55 for good. One in year 9999 is refused, because the
  upper bound is year 9999 itself; anything below that is believed. That is §3.2 (network time is the truth).
  Suggested rule for AG4: a Date more than a few days past both the stored clocks and the record must be confirmed
  by a second Date from a fresh request (or the owner's word) before it moves `maxSeenMs`. A real gap (months
  closed) passes on the second request seconds later. readAge needs no change: AG4 just doesn't pass an
  unconfirmed Date.
- **§3.3 / T19 wording on held values** (deviation 16): the spec owner should say that a value inside the one-day
  slack that the phone's own record vouches for is held, not dropped.
- **§15 deltas for AG0** (O5 birthday seed, O7 hairline, O12 table cells, O13 nose length, the `weight` row out,
  `life` and `aged` in the record, T20–T22): not in this fix round, which was the verifier's list. They need their
  own round.

## For AG4 (serve.py)

- Call `aging.read_age` on requests. Write `data/aging.json` and `self.json` from its `files` only when `wrote` is true, and send its `diary` to the diary.
- Save `hw.P` whenever the clock is saved. T1's strict "never down across a restart" assumes the record is written on every served read. With once-a-minute saves, an offline restart can show up to a minute's worth lower; the page holds its own highest value anyway.
- `papers_restore` should pass `restore: {confirmOlderBorn}` and show `ask.gapMs` to the owner. With no Date, a
  restore whose values wait gives `wrote: false` (`why: 'waits for a Date'`). Keep the bundle's aging and self
  parts on disk, and pass them again as `papers` on the first read with a Date. Otherwise an honest restore onto a
  new phone is lost.
- When `readAge` gives `Pvis: null` with `pending`, send no age to the page or the mind. Keep the last one (or
  `floor` for a page with nothing yet). Write nothing.
- `born_startup` only stamps a day 0 when `born` is not a dict. A dict with an unreadable `at` is repaired by
  `readAge` from genesis when aging.json verifies; without aging.json it stays stuck. Suggest `born_startup` treat a
  dict without a readable `at` as missing.
- `readAge` can now write `self.born` (the repair) and can rebuild a minimal self.json around genesis when
  self.json is gone. Merge it into `self_or_default()`, never over other keys.
- Add `agingHw` to forget's keep list (`FORGET_KEEPS_SELF`). Use `genesis_due` before writing a genesis.
- The fenced `POST /api/aging/birthday` route is `set_birthday` (before genesis: keep the birthday for `ledger_new`).
- Write `self.json`'s `agingHw` and `clock` together, in one write. `agingHw` now includes `birthday`.
- Pass the Date header only as `{dateMs, sinceMs}` from this run; never invent one. Offline, `read_age` may return `wrote: false` (no genesis yet): show `Pvis` and write nothing.
- `birthday_bracket` with the ledger's `told` keeps "once" server-side.

## Test counts

- Node: **48 tests**, all pass, nothing skipped.
  - agemath: 17. Includes the 1.6 million-case T10 grid, 50-year walks for 100 combinations, T11 at both scales, the
    spec parse, and (round 2) the line day limit under adversarial use.
  - ledger: 26. Round 2 rewrote the offline cases for the waiting rule. It added two tests. One covers T1/T19 with
    eight cases: a 2060 clock with the page at 40; two fields in self.json (twice); papers with a 2060 clock and
    hw 40; a papers chain re-hashed to 2060, alone and with hw 55; aging.json's own chain re-hashed; and both phone
    files rewritten (the residual). The other covers T7: 13 shapes of a missing or unreadable day 0, with and
    without a Date; self.json gone; no verified genesis; her era.
  - time: 5. T1 runs 10,000 random sequences (more than 100,000 reads). The server, page and runner are each
    checked, and so is the written record. More than a quarter of the sequences have a skewed Date, there are more
    tampers than sequences, and 16 kinds of tamper now, papers restores included.
- Python: **28 tests**, all pass. Round 2 added: `read_age` on garbage, the same result as the JS (1,980 cases);
  `line_next` with days (300 cases); the round-2 offline cases; and the day-0 repair. The 1,000 replayed time-travel
  sequences include the new tampers and the runner model.
  - Parity with the JS: 3,000 calendar, N, A0, P and bracket cases; 500 canonical-text and hash cases plus edge numbers; 400 random time strings plus fixed bad ones; 400 curve and use-factor cases; 300 six-step clock runs, some with bad inputs; 100 six-step `useAdd` runs; 400 birthday requests; tampered merges in 12 kinds (4 new: genesis A0, hw raised, aging.json lost with self raised, self A0 with a chain edit); folds of a 2,600-entry chain and of a 2,100-entry chain of events only.
  - The verifier cases 1-5, bad inputs, genesis waits, Feb 29 and `useAdd` on the Python side.
  - The same 1,000 time-travel sequences as the JS, with identical traces and identical files. T1 also holds on the Python server.
  - T7, T8, T9, T19, `use_add` and `set_birthday` on the Python side.
- Spec tests covered: T1, T2, T3, T4, T6, T7, T8, T9, T10, T11, T16, T17 and T19, all on a fake clock and a fake Date header.

## Cross-check (10 Dec, fresh eyes)

- **Fixed: one broken chain entry let self.json move day 0 or A0.** `mergeCopies` (and `merge_copies`) took day 0 and A0
  from aging.json's genesis only when the whole chain verified. With one entry broken, day 0 fell back to the earliest
  copy and A0 to the largest copy that fits "a birthday on record", and self.json's own `agingHw.birthday` counts as
  one. So self.json with `agingHw {A0: 22.996, birthday: Dec 11}` and one flipped byte in aging.json made him about
  364 days older at once, with a Date (303 days shown offline); self.json's `born.at` moved to `AGING_EPOCH` made him
  about 9 days older. Now a genesis that verifies gives day 0 and A0 whatever became of the chain after it (`mainG`),
  which is what §3.3's "A0 = the genesis value; if the ledger is lost ..." says. The verified prefix of the chain is
  kept and a `repair` entry added, as before. New tests in both copies (`cross-check: ...` in ledger.test.mjs,
  `test_crosscheck_broken_chain_keeps_genesis_day0_and_a0` in test_aging.py). Python and JS agree on 16 extra probe
  cases (these, a broken genesis, a lost aging.json, a Date three days behind, a page or self.json a day high).
- **For the lead (not changed):** with aging.json lost altogether, self.json's `agingHw {A0, birthday}` is the only
  witness for A0, so one edited file can still add up to a year (§3.3 allows it: "the value carried in self.json").
  A Date more than a day behind the record still cuts the record's honest entries and writes `hw.P` lower (2 days
  lower for a Date 3 days behind), as §3.3's bounds say. With a Date, self.json alone (its clock far ahead, capped
  at the bound) can vouch for a held value up to one day past network time (deviation 16).
