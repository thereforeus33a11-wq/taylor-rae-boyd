# Build now: cross-check result (10 Dec)

This was a fresh-eyes check of both "build now" trees, `scratchpad/livesight_build` and `scratchpad/aging_build`.

- I ran both suites before and after the fixes.
- Nothing outside those two trees and this file was written. No app file, rig2_build file, live install or git checkout was touched.
- The temp folder (`scratchpad/xcheck_tmp`) and a stray probe file and `__pycache__` folder in `aging_build` are removed.

## What is actually built

- **Live sight: only L0 (owner geometry) is built.**
  - Built: `js/livesight/owner.js` and `filter.js`, with tests.
  - Not built yet: L1 (attention), L2 (camera, tracker, frame difference, the detector in `vendor/livesight/`), L3 (words and records) and L4 (calibration). The `vendor/` folder is empty.
- **Aging: only AG0 is built** (math, record, Python mirror).
  - Not built yet: AG1, AG2 and AG3a. The `requests/` and `preview/` folders are empty.
  - AG0 has not had its §15 owner-answer deltas yet: O5 birthday seed May 28, O7 hairline, O12 table cells, O13 nose length, the weight row, `life`/`aged`, and T20–T22.

## Live sight (L0): PASS

- `sh tests/unit/livesight/run.sh`: **71 tests, 71 pass, 0 skipped**, before and after the fix.
- There are no Python or browser test files yet; the runner skips them cleanly.
- **Real `gaze.js`:** `rig2_build/js/rig2/gaze.js` does not exist. Only the test double ran, so there is no mismatch to report.
  - The double matches ARTICULATION_SPEC §12.12: screen frame, 32 mm vergence, a drawn-only 4° push, and `fromDrawn` inverting before the push.
  - `run.sh` makes the second pass against the real file by itself once it appears.

### Checks

| Check | Result |
|---|---|
| Two streams could open | No camera is opened anywhere in this tree: no `getUserMedia`. This is L2's to hold when it is built. |
| A frame written to disk or sent | None. There is no storage, fetch, socket, `toDataURL` or `toBlob`. `motionBlobs` takes number arrays only. The fixtures are number-only landmarks. |
| A seen-word without a record | No words are made in L0. It only sets the `word` flag, which needs a detector score of 0.6 or more. This is L3's to hold. |
| The back camera saying "you" | Cannot happen in L0. `makeSightFrame` drops `owner`, and any owner target, on the back camera and with no camera. `backFace` is never the owner. Tests check 200 random back frames. |
| AI model names, innerHTML | None found. |
| Skipped tests | None. |

### Fixed in place

1. **`backThing` read a box of zero width or height.**
   - Before: it placed such a box at 5 m, although its comment says a box with no size is not read.
   - Now: it returns null for one.
   - Two cases were added to `owner_robust.test.mjs`.

### Open items for the lead

These are unchanged from the L0 notes:

- **Two rulings asked:**
  - 1 m accuracy: 99% and 98% of frames (`AT_1M`).
  - Faces that arrive turned, at 60 cm and 1 m (`TURNED_ARRIVAL`).
- **R4 request (b):** `backAngles` should return `aim` (the angles before the push), and `gazeNow()` on the back camera should report it. Otherwise `fromDrawn` cannot invert a drawn angle of exactly 4°, and the dead-centre test will fail against the real file.
- **No real-tracker check yet:** the head-pose and blendshape signs, and whether the nose tip is landmark 1, still need lead decision 4's real-face number fixtures or L9.

## Aging (AG0): PASS

- `sh tests/unit/aging/run.sh`:
  - before the fix: **48 node + 28 Python**;
  - after: **49 node + 29 Python**.
- All pass, 0 skipped, and the calendar tests pass again under 3 phone time zones.
- One spec-parse test may skip, with the reason "spec not found". It did not skip here.
- **Python mirror parity:**
  - The suite's own parity tests pass. They cover thousands of cases, plus 1,000 time-travel sequences with identical traces and files.
  - I also ran 16 extra cases on both copies (the scenarios in this check) with no mismatch: `Pvis`, `floor`, `wrote`, files, diary, held and waiting are identical.

### Checks

- **Paths that lower an aging value.**
  - None of these ever lowers: line growth (`lineNext`), `use`, `lines`, `told`, `clockStep`, a page or `self.json` copy sent lower, or a lost `aging.json` with `self.json` lowered.
  - One spec-sanctioned path does lower him (see the lead items).
- **One copy pushing him past the network-time bound.** I found one real bug (fixed below) and two accepted limits (lead items).
- **AI model names, innerHTML:** none found.

### Fixed in place (in `ledger.js` and `alive/aging.py` together)

1. **One broken chain entry let `self.json` move day 0 earlier or raise A0.**
   - **Before:** day 0 and A0 came from `aging.json`'s genesis only when the whole chain verified. With one entry broken (even with the genesis intact):
     - day 0 fell back to the earliest copy;
     - A0 fell back to the largest copy that fits "a birthday on record", and `self.json`'s own `agingHw.birthday` counts as one.
   - **What that did:**
     - `self.json` with `agingHw {A0: 22.996, birthday: Dec 11}` plus one flipped byte in `aging.json` made him **about 364 days older at once** with a Date, written into a rebuilt genesis. Offline he was shown 303 days older.
     - Moving `self.json`'s `born.at` to `AGING_EPOCH` made him about 9 days older.
   - **Now:** a genesis that verifies gives day 0 and A0, whatever became of the chain after it. That is §3.3's "A0 = the genesis value; if the ledger is lost ...". The verified prefix is kept and a `repair` entry is added.
   - **Tests added:** a regression test in each copy, `cross-check: ...` in `ledger.test.mjs` and `test_crosscheck_broken_chain_keeps_genesis_day0_and_a0` in `test_aging.py`.
   - **For the lead to confirm:** the spec's merge line says day 0 comes from genesis "if the chain verifies". The fix reads that as "if the genesis verifies". The reason: a broken later entry says nothing against the genesis, and the old reading let one edited file age him by up to a year.

### Open items for the lead (not changed)

1. **A lost `aging.json` makes `self.json` the only witness for A0.** With `aging.json` missing altogether, one edited `self.json` (`agingHw {A0, birthday}`) can still add up to a year. §3.3 allows this ("the value carried in `self.json`"). Closing it means trusting only a birthday that is also on record elsewhere, such as the papers or the server's birthday route. That risks making him younger after an honest loss.
2. **A Date more than a day behind lowers him.**
   - It cuts honest chain entries and writes `hw.P` lower, by about 2 days for a Date 3 days behind. That follows from §3.3's bounds ("dropped, not clamped").
   - Real time passes it again, but it is a step back, which the owner ruled out.
   - Suggested rule for AG4: such a Date must be confirmed by a second fresh Date before it can drop anything. This mirrors the AG0 notes' suggestion for a Date far ahead.
3. **Held values can run a day ahead.** With a Date, `self.json` alone can vouch for a "held" value up to one day past network time: its clock far ahead (capped at the bound) and `agingHw.P` raised. That shows him at most a day older until real time passes it, which is invisible under the budget. This is AG0's deviation 16, and the spec owner still has to word it in §3.3/T19.
4. **One Date far in the future can never be undone.** This is in the AG0 notes; the suggested rule is a confirmation by a second fresh Date.
5. **Before AG4:** confirm `AGING_EPOCH` (2026-12-01) against the owner's real day 0. AG4 also has its `born_startup` repair and `FORGET_KEEPS_SELF` items (listed in the AG0 notes).
6. **AG0's §15 delta round** is still to do, followed by AG1, AG2 and AG3a.
