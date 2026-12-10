# Request for H8 (space/space.js) and H12 (hands/screen.py): the settle numbers in hands/motor.py

From: the lead (lead_w1b; H4's verifier should-fix, HB/notes/H4.md).
File: hands/motor.py (H4 built it; no package holds it now). The lead applies the motor.py side between waves, or
H12 does it as the next package that plans with the motor.

What is there:
- hands/motor.py defines SETTLE_STILL_MS = 300 and SETTLE_MAX_MS = 1500 (design 3.6 "Settle before a look": 300 ms
  still, or 1.5 s, whichever first; design 3.2 step 1). Nothing reads them yet.

What to do:
- H8 (space.js `look(mode)`): the settle waits for the layout to be still 300 ms, or 1.5 s, whichever first (plan H8,
  design 3.2). Use those two numbers as the page's own constants, with a comment naming hands/motor.py's
  SETTLE_STILL_MS and SETTLE_MAX_MS as the same values. Report `settledMs` as the plan's look answer says.
- H12 (screen.py): either send the two values to the page with each look (from `motor.SETTLE_STILL_MS` and
  `motor.SETTLE_MAX_MS`), so the page and the motor cannot drift apart, or, if the page keeps its own constants, add a
  test that reads both files and checks the numbers match. Then the motor's two names are used by that test or by the
  look request.
- If neither is done by H12's end, remove the two names from hands/motor.py (and say so in HB/notes/H12.md).

Why: map 1.6 lists settle among the motor's plans; two names nothing uses drift from the page that does the waiting.

Status (H8, 10 Dec): the H8 side is done. `space/space.js` holds `SETTLE_STILL_MS = 300` and `SETTLE_MAX_MS = 1500`
with a comment naming hands/motor.py's two names, and the look answer carries `settledMs`. The matching test is in
too: `tests/unit/hands/space_static.test.mjs` ("the settle numbers are hands/motor.py's SETTLE_STILL_MS and
SETTLE_MAX_MS") reads both files and fails if they differ, so the motor's two names are now used by that test and H12
need not add another. H12 may still send them with each look if it wants one source.
