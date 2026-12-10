# Gate w1a, hands slice 1 (10 Dec, 01:50-02:11 UTC)

Packages this run: H1a blocked, H3 merged, H4 merged. Nothing in W was changed by this gate.

## 1. Full suite in W

`sh tests/run.sh` in `W`, with `TAYLOR_LIVE2=HB/live2` and `PYTHONPYCACHEPREFIX=HB/live2/pycache`, no lane. It exited 0 with
"== all green ==". Log: `HB/live2/gate_w1a.log`. Run at 01:50 UTC, which is night in the phone's zone.

| section | node tests (pass / fail / skip) | python tests (ran / fail) |
|---|---|---|
| unit: mind | 747 (744 / 0 / 3) | none |
| unit: life + senses | 72 (72 / 0 / 0) | 111 / 0 |
| unit: alive (settings, glance) | none | 14 / 0 |
| unit: alive, part A | none | 78 / 0 |
| unit: hands (glob; includes H4's test_motor.py) | 12 (12 / 0 / 0) | 29 / 0 |
| unit: body | 63 (63 / 0 / 0) | 2 / 0 |
| unit: look | 29 (29 / 0 / 0) | none |
| e2e (mocked brain) | 69 (69 / 0 / 0) | none |
| e2e, part A (closed life) | 8 (8 / 0 / 0) | none |
| e2e, hands (glob) | 0: no `tests/e2e/hands_*.e2e.mjs` exists yet | none |
| **total** | **1000 (997 / 0 / 3)** | **234 / 0** |

1234 tests ran with 0 failures and 0 cancelled. The 3 skips are skips the tests make for themselves, not failures:
- "assembly verbatim: Venice L1-L109 ..." is skipped twice with "no 04_prompt.txt in scratch".
- "runtime block and the whole system text, Safety all on ..." is skipped with "the golden copies are UTC". That copy ran outside the TZ=UTC line.

No failure came from two merged packages meeting. H3 (js/mind.js, js/guards.js, mind tests, freewill.e2e) and H4
(hands/motor.py, test_motor.py) share no file. The known review.e2e eyes-off race (lead_w1a.md, "Left open") did not
show up in this run. It is still open.

## 2. LIVE untouched

`sha256sum -c --quiet notes/LIVE_sha_before.txt` in LIVE returned rc=0, with no output, before and after the run. All 281 entries match.

## 3. Lanes and merges

`HB/lanes/` is empty, so no unmerged work is left. merges.log entries from this run:
- 00:56:09 H3: changed js/guards.js, js/mind.js, tests/e2e/freewill.e2e.mjs, tests/unit/mind/freewill.test.mjs,
  tests/unit/mind/guards.test.mjs. Problems: none.
- 01:50:00 H4: changed hands/motor.py and added tests/unit/hands/test_motor.py. Problems: none.
- H1a has no entry and no lane because it is blocked. The reason is not written in HB/notes.

## 4. Requests

`HB/requests/` is empty, so there are no open change requests. The H3 and H4 notes each say no request was addressed to their files.

## 5. Disk

- `df -h /`: 252G size, 66G used, 3.2G available, 96% used. It was 3.3G before the run.
- `du -sh HB`: 236M. It was 224M before the run; the run's scratch and its log are in live2.
