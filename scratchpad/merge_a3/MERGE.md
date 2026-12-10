# Merge: alive3 into the installed app (body2d)

Date: 2026-12-09. Merged copy: `merge_a3/live` (in the scratch folder). The installed app was not changed.

- OURS (installed, kept): `/home/user/kyoko-agent/taylor/live`. It has body2d: the layered 2D body, the dress action and the look state.
- BASE: `alive3/base/live`. It is byte-identical to the tarball taken before body2d (`body2d/backups/live_before_body2d.tgz`).
- THEIRS: `alive3/live`. It has alive3: one mind at a time (lease), the runner and the closed-app life, the `<mind>` wire tag, feel.js, said-memory, guards, the Permissions page, and the new identity.

How the copy was made:
- `cp -a` of OURS with an empty `data/`. No key file was copied. `vendor/` is a read-only symlink to OURS/vendor.
- The 50 files alive3 changed: `git merge-file` (labels ours/base/alive3) on loose files.
- The 66 files alive3 added: copied in. None of them was in OURS, so nothing collided.
- File modes: the 24 files that FILES.txt marks `+x` are executable.
- No file was removed. alive3 removed none.

## Result in one line

There were 27 conflict regions in 13 files, and every one was resolved by hand with both sides kept. Three more edits sit outside the conflict regions: one is needed by conflict 8, and two connect body2d to alive3. One test was added for one of those edits. The suite results are below. The only failure is the known `safety.e2e.mjs:284`. It comes from the dummy key, and it passes 4/4 when run with no key file.

## Conflict regions (27)

Line numbers are the merged file's. "body2d" means OURS and "alive3" means THEIRS. Full text of each side and each resolution: `merge_a3/conflicts.jsonl`. diff3 views: `merge_a3/diff3/`.

### js/self.js (7)

1. **l.327 `rtFixed` signature.**
   - body2d: `(free, dress = '')`.
   - alive3: `(free, moves = [], notify = false)`.
   - Resolution: `(free, moves = [], notify = false, dress = '')`.
2. **l.361 the hands list in HOW YOU COME OUT.**
   - body2d: put the dress line before `- rest:`.
   - alive3: put the phone-hand lines (`HAND_LINES[k]` for the moves the owner switched on) before `- rest:`.
   - Resolution: the dress line, then alive3's hand lines, then `- rest:`.
   - With no look and no hands on, this is the same text as before. The golden proves it.
3. **l.480 `runtimeBlock`.**
   - body2d: added `look = null`. From it come the dress line (`look && TEMP BODY (2D)`) and ON YOU (`look && (art || state is not his usual)`). Both are in the cache key. ON YOU goes at the end of the block.
   - alive3: added `host = 'page'`, `closedHost`, `moves`, `closed`, and the cache key with host/closed/senses/hands/voice. It also passes `closed` to `rtWhere` and `moves`/`notify` to `rtFixed`.
   - Resolution: alive3's body, with body2d's `dress` and `onYou` computed from `look` and added to the cache key. `rtFixed(free, moves, notify, dress)` is used, and `onYou` is appended after `currentStateText` as body2d had it.
   - The parameter list is `{ manifestText, house, current, host = 'page', look = null }`.
4. **l.743 `assemble`.**
   - body2d: added `look = null` and passed it to `runtimeBlock`. Its header comment was BASE's (old order).
   - alive3: the V6 order (banner + §0-§19 + RUNTIME + §20 + §21 + RECORDS + end banner), `END_RE`, `host`, and the `recordsEmpty` drop of an empty RECORDS block.
   - Resolution: alive3's V6 version with `look = null` added. It calls `runtimeBlock({ manifestText, house, current, host, look })`.
5. **l.1199 `claimAllowed` parameters.**
   - body2d: added `dressing = false` (the CLOTHES/"gonna get changed" check reads it).
   - alive3: added `bare, kit = KIT, fitAt, hands, now`.
   - Resolution: all of alive3's, then `dressing = false`. Both bodies merged clean below.
6. **l.1313 `checkSpeech` parameters.**
   - body2d: added `dressing = false`.
   - alive3: added `texting, keepEmoji, fitAt, kit, hands, now`.
   - Resolution: all of alive3's, then `dressing = false`.
7. **l.1357 `checkSpeech` body.**
   - body2d: passed `dressing` to `claimAllowed`.
   - alive3: put sentence-case inside `if (!texting)`, changed to `let claims` with `bare/kit/fitAt/hands/now`, and added the S2 cut of a sense sentence.
   - Resolution: alive3's block word for word, with `dressing` added to the `claimAllowed` call.

### js/mind.js (4)

8. **l.52 old `ACTIONS` location.**
   - body2d: added `'dress'` to the list where BASE had it.
   - alive3: moved the list up (l.40) and added `buzz, torch, show, share`.
   - Resolution: the old location was removed, and `'dress'` went into alive3's list after `'person'` (edit A below). The list now has 25 verbs: `... 'who', 'person', 'dress', 'buzz', 'torch', 'show', 'share'`.
9. **l.385 `Mind` constructor.**
   - body2d: `look = null`, a comment, and `look` in `Object.assign`.
   - alive3: `host = 'page'`, and `this.host`.
   - Resolution: `people = null, look = null, host = 'page'`, with both kept in `Object.assign` and `this.host = host`.
10. **l.519 `_speechCtx` return, and `_canDress`.**
    - body2d: returned `dressing: this._canDress(att)` and added the `_canDress` method.
    - alive3: added the `Phone:` readings to `told` and `hands: this._hands.slice()`.
    - Resolution: alive3's return plus `dressing: this._canDress(att)`. body2d's `_canDress` is kept whole, including its minor hold (`v.hold || this._kidMinor() || att.kid.minor`).
11. **l.1018 `_system` → `assemble`.**
    - body2d: passed `look`.
    - alive3: passed `host: this.host`.
    - Resolution: `look, now, host: this.host`.

### serve.py (2)

12. **l.99 `FENCED`.**
    - body2d: added `'/api/appearance'`.
    - alive3: added `'/api/glance'`.
    - Resolution: both. With alive3, `FENCED` also means fenced by the lease epoch (serve.py l.3722). So a page that does not hold him cannot write what he has on. This keeps one mind at a time.
13. **l.5308 `main()`.**
    - body2d: `CFG.rig = os.path.abspath(a.rig)` before the data-folder step.
    - alive3: reworded the comment to "1. data folders, then one serve.py per data folder (review, M3) ...".
    - Resolution: body2d's line, then alive3's comment and code.

### js/senses.js (2)

14. **l.565 `PhoneSenses` constructor options.**
    - body2d: `onAppearance`.
    - alive3: `phonePoll, ackOnHear, onHeard, onMind, holding`.
    - Resolution: all of them.
15. **l.572 constructor body.**
    - body2d: `this.onAppearance = onAppearance`.
    - alive3: `onMind`, `holding`, `onHeard`.
    - Resolution: all of them. The `appearance` stream event still calls `onAppearance` (this merged clean).

### js/main.js (1)

16. **l.466 starting the senses.**
    - body2d: `onAppearance: (d) => look.remote(d)`.
    - alive3: `fetchImpl: idFetch, onMind, holding: () => mindLive()` and `await phoneState()`.
    - Resolution: all of them, in that order.

### tests/run.sh (1)

17. **l.39 the e2e list.**
    - body2d: added `tests/e2e/look.e2e.mjs`.
    - alive3: added `settings_model.e2e.mjs` and the "e2e, part A" section (runner check, then handoff/closed/senses/perms with the Termux stubs on PATH).
    - Resolution: `... people.e2e.mjs tests/e2e/look.e2e.mjs tests/e2e/settings_model.e2e.mjs`, then alive3's part A section.

### tests/e2e/lib/harness.mjs (3)

18. **l.27 `FENCED`.**
    - body2d: `'/api/appearance'`.
    - alive3: `'/api/glance'`, plus `LEASE_FENCED`/`STUBS` below it.
    - Resolution: both paths, and alive3's additions.
19. **l.58 `startServer` options.**
    - body2d: `args = []` (more serve.py options, or `(sc) => options`).
    - alive3: `env: more = null`.
    - Resolution: `{ ..., args = [], env: more = null }`, with both comments.
20. **l.67 spawn.**
    - body2d: `const more = typeof args === 'function' ? args(sc) : args` and `...more` on the command line.
    - alive3: `env.TAYLOR_NO_RUNNER = '1'` and the env loop over `more`.
    - Resolution: alive3's env lines. body2d's variable is renamed `moreArgs`, because both sides used the name `more`. The spawn uses `...moreArgs`.

### tests/e2e/safety.e2e.mjs (1)

21. **l.307 the "an old house.json reads exactly as before" comparison.**
    - body2d: before comparing with `UPGRADE.runtime`, it removes ON YOU and the dress line. It also asserts each is there exactly when the rig is layered or unlocked.
    - alive3: compares RUNTIME as it is, and takes RECORDS with `recM` (V6 order: RECORDS after §21).
    - Resolution: body2d's runtime handling with alive3's `(recM ? recM[0] : '')` for the records.

### tests/unit/life/test_server.py (1)

22. **l.35 `FENCED`.**
    - body2d: `'/api/appearance'`.
    - alive3: `'/api/glance'`.
    - Resolution: both. This matches serve.py.

### tests/unit/mind/harness.mjs (2)

23. **l.72 `setup` options.**
    - body2d: `look = null`.
    - alive3: `settings = {}, host = 'page', history = null`.
    - Resolution: all of them.
24. **l.93 `new Mind`.**
    - body2d: `look: typeof look === 'function' ? look(B) : look`.
    - alive3: `settings, host`.
    - Resolution: all of them.

### tests/unit/mind/freewill.test.mjs (1)

25. **l.751 "no new hands".**
    - body2d: 21 verbs, with dress added.
    - alive3: 20 + the four phone hands.
    - Resolution: 21 verbs (with dress) plus the four phone hands: the same 25-verb list as `ACTIONS`. The "nothing reaches the owner routes" checks of both sides are kept.

### tests/unit/mind/human.test.mjs (1)

26. **l.113.**
    - body2d: 21 verbs, with `slice(18)` = who, person, dress.
    - alive3: 24 verbs, with `slice(18)` = who, person, buzz, torch, show, share.
    - Resolution: 25 verbs, with `slice(18)` = `['who','person','dress','buzz','torch','show','share']`.

### tests/unit/mind/him.test.mjs (1)

27. **l.161 the action list in his system text.**
    - body2d: every verb but `told` and `dress` is listed (dress only while something can come off).
    - alive3: every verb but `told` and the four phone hands is listed (the owner has them off here), and those four are asserted absent.
    - Resolution: both exclusions and alive3's absent-assert.

## Edits outside conflict regions (3), and one added test

These come from comparing a fresh `git merge-file` run against the merged files. Every other line in the 13 conflicted files is the raw merge output.

- **A. js/mind.js l.40: `'dress'` in alive3's `ACTIONS`.** This is the other half of conflict 8. Without it, body2d's dress action would be gone.
- **B. js/self.js l.632-633, in `recordsEmpty`.** If `self.appearanceLog` has an entry, the records are not empty.
  - Why: alive3's V6 drops the whole RECORDS block when `recordsEmpty` says there is nothing. body2d's "YOUR LOOK, LATELY (what you changed)" lives in that block.
  - Without this check, the change would be lost when what he changed is the only thing on record. A check against alive3's own self.js returns `true` (empty) for such records. The merged one returns `false`.
  - Added test: two asserts in `tests/unit/look/look.test.mjs`, test 18 "records: YOUR LOOK, LATELY ...". They check that `recordsEmpty` is false with a look entry and true with nothing. The test also imports `recordsEmpty`.
- **C. js/store.js l.35: `'/api/appearance'` in `FENCED_PATHS`.** This is the page's copy of the house's fenced list (alive3 A1).
  - What it does: while this page is suspended (another mind holds him), a write of what he has on is answered locally with the lease answer and is not sent.
  - Why it is safe: `js/look.js` keeps the entry and marks itself dirty on any answer without `appearance` (the lease answer has none). It retries every `LOOK.persistMs`, and the retry gets through once the page holds him again. What he has on is never rolled back by a lease answer.

## Things checked across the two sides (no edit needed)

- **The page's look ticks only while the page holds him.** main.js ticks the mind only when `visibilityState === 'visible' && mindLive()`. Otherwise it ticks `T.life`. So a dress act counts down only on the page that holds the lease, which is what look.test 5 expects. Look writes go through `idFetch`, which carries `X-Taylor-Build`, `X-Taylor-Identity` and `X-Taylor-Mind`.
- **The runner (closed app) has no look and no rig.** `runtimeBlock` gets `look = null` and `TEMP BODY (2D)` is unticked. So while the app is closed there is no dress line and no ON YOU, `_canDress` is false (no "gonna get changed"), and dress is not listed.
  - YOUR LOOK, LATELY still comes from his records on the server. This is by design: his body is not drawn when the app is closed.
- **Kid guard.** These are unchanged and still tested:
  - Server: `minor_here()`, and the 409 `hold` answer of `/api/appearance`.
  - Page: `people.hereMinor()`, the `hold` in `_canDress`/`dressPlan`, and "his usual stays on".
  - The look tests that cover it: 6, 14 and 16.
  - alive3's guards and the kid hold merged clean.
- **Owner switches, quiet hours, the held gate, the lease.** None of the resolutions touches them, and their tests pass:
  - test_quiet, test_lease, test_hands, test_perms
  - safety e2e
  - freewill e2e (quiet hours R1)
  - A3 e2e (a hands ask that goes along with it is held, never said or done)
- **Identity file.** `persona/Taylor_ID.txt` is byte-identical to alive3's. body2d did not change it.

## BUILD_ID

`'alive3-a'` everywhere:
- `js/config.js` l.70 `export const BUILD_ID = 'alive3-a';`
- `serve.py` l.102 `BUILD_ID = 'alive3-a'`
- The tests read it from config.js: `tests/e2e/lib/harness.mjs` l.33, `tests/unit/life/test_server.py` l.38, `tests/live/a9_head.mjs` l.80.
- `tests/unit/alive/test_settings.py` asserts `^alive3-`.

OURS and BASE were `'alive2-b'`. body2d did not change it, so config.js and the BUILD_ID line in serve.py merged clean to alive3's value.

## Identity sha

- `sha256(merge_a3/live/persona/Taylor_ID.txt)` = `cf7c7675ebd5d0a9b0dc91b9379d4e39e5958a0b79822dbd4d2d66c11da3d87f`. This is the expected value.
- `cmp` against `alive3/live/persona/Taylor_ID.txt` shows they are identical.
- OURS and BASE are both `8d12d74cf2a51b051f09f221cc7bdfb40d91d7349dce59f060f8f468229114a7`, the same as each other.
- `js/config.js` l.74 has `expectedSha256: 'cf7c7675ebd5d0a9b0dc91b9379d4e39e5958a0b79822dbd4d2d66c11da3d87f'`.
- The same value is in README.md l.111 and in the golden's `docSha`. No copy of the old sha is left in the tree.

## Safety golden (TZ=UTC)

- **Recapture.** `TZ=UTC node merge_a3/tools/recap_safety_merge.mjs` follows `alive3/build/scripts/recap_safety_fix.mjs` against the merged js and the merged identity file. Output: `merge_a3/golden/safety_golden.recap.json`. The file before the merge (alive3's, sha `2aa7ea21...`) is saved as `merge_a3/golden/safety_golden.before_merge.json`.
- **Diff.** I compared every key and value: `note`, `tz`, `docSha`, `houseRules`, `runtime`, `assemble`, `lines`, `budget`. The only difference is `capturedAt` (`2026-12-09T14:44:13.433Z` → `2026-12-09T16:19:48.416Z`), which is the time of capture, not content.
- **Why the merge changes no golden text.** The golden's inputs pass no `look` and their records have no `appearanceLog`. Every body2d addition depends on one of those:
  - the dress line needs `look` and TEMP BODY
  - ON YOU needs `look`
  - YOUR LOOK, LATELY and edit B need `appearanceLog`
  - `rtFixed` with `dress = ''` and no hands is alive3's text

  look.test 19 also asserts "the runtime block without a look is the same text as before it existed".
- **Shipped file.** `tests/unit/mind/fixtures/safety_golden.json` stays byte-identical to alive3's (sha `2aa7ea2180768cf4d077182e907245057b84a42261525623576e8ee7430d4bc0`), because the recapture adds nothing but a new timestamp. At UTC, safety.test passes against it: the 61/61 group below.
- **`tests/e2e/lib/safety_upgrade.json`.** alive3's file (sha `8cab991c...`) is kept. body2d did not change it, so no update was needed. `safety.e2e.mjs` checks it, including body2d's ON YOU and dress-line stripping and alive3's RECORDS extraction. Run with no key file present, all 4 tests pass (`merge_a3/logs/safety_nokey.log`).

## Leftover conflict markers

I ran `grep -rIn -E '^(<{7}|={7}|>{7})'` over every text file except data/ and vendor/:
- No `<<<<<<<` or `>>>>>>>` lines.
- No labelled markers (`<<<<<<< ours`, `>>>>>>> alive3`).
- The only `=======...` lines are the 69-character banner rules in `persona/Taylor_ID.txt` (l.1, 3, 473, 475) and `persona/archive/Taylor_ID_her.txt` (l.1, 8, 1120, 1122). Both files are byte-identical to alive3's, and OURS has the same 4 lines in each.

## Suite (merged copy, TZ=America/Chicago, every section, set +e)

How it was run:
- Run by `merge_a3/run/run_suite.sh`, which runs `merge_a3/run/top.sh` (tests/run.sh with every section on).
- `TAYLOR_LIVE2=merge_a3/live2`.
- The literal text `dummy` was written to `merge_a3/live/venice_key.txt` in a shell trap and removed by its absolute path. The log ends "key file removed", and `ls` confirms it is gone.
- No network calls to the brain: every e2e uses the mocked brain.
- Log: `merge_a3/logs/full1.log`.

| Section | Merged | alive3 alone (its FINAL_TESTS) |
|---|---|---|
| unit mind (main) | 396 pass, 1 skip, 0 fail | 397 |
| unit mind voice | 60/60 | 60/60 |
| unit mind part A | 18/18 | 18/18 |
| unit mind TZ=UTC safety + people (the UTC golden) | 61/61 | 61/61 |
| unit mind Auckland | 102 pass, 1 skip | 103 |
| unit mind New York | 84 pass, 1 skip (the UTC golden, by design) | 84 + 1 skip |
| him.test "assembly verbatim", `TAYLOR_LIVE2=alive3/build/live2` | 1/1 pass (`merge_a3/logs/him_verbatim.log`) | pass |
| unit life (Auckland life/governor/probe; NY life) | 50/50, 19/19 | 50/50, 19/19 |
| unit life test_server.py | 111 OK | 93 OK (the 18 more are body2d's /api/appearance tests) |
| unit life killswitch (Chromium) | 3/3 | 3/3 |
| unit alive settings / glance | 7 OK / 7 OK | same |
| unit alive part A: quiet, lease, supervisor, spend, notify, reply, senses, hands, perms | 1, 12, 7, 10, 11, 5, 16, 8, 8: all OK | same |
| unit body: rigship, body (+8 seeds), api+md5, atlas.py, rig in Chromium, layers in Chromium, atlas check of the stand-in set | 6, 26, 7, 2 OK, 6, 18, round trip ok | (body2d's: alive3 had 5/26/6) |
| unit look (+ Auckland and New York) | 27/27 (all zones ok) | (body2d's) |
| e2e (17 files, Chromium 412x870, mocked brain) | 66 tests: 65 pass, 1 fail | 62: 61 pass, 1 fail |
| e2e part A (handoff, closed, senses, perms) | 8/8 | 8/8 |
| **Total, full run** | **1165 tests: 1161 pass, 3 skip, 1 fail** (plus the separate verbatim run: 1/1) | 1088: 1086 pass, 1 skip, 1 fail |

Notes on the skips and the failure:
- **The two "assembly verbatim" skips** (main and Auckland) are not merge failures. The test reads `../venice_help/...` relative to `TAYLOR_LIVE2`, which resolves to the parent folder, and `merge_a3/` has no `venice_help/`. Run with alive3's LIVE2 (whose parent has it), it passes. That is the same file alive3 used.
- **The one failure** is the known `tests/e2e/safety.e2e.mjs:284`, "an old house.json reads exactly as before". The golden expects `[ ] BROWSING (the web isn't hooked up ...)`, and the run shows `[x] BROWSING`. BROWSING is `status.key && online`, so the dummy key in the trap turns it on. With no key file present the same file passes 4/4 (`merge_a3/logs/safety_nokey.log`).
- **The flaky** `upgrade.e2e.mjs` "a tab still running her identity is fenced off ... and reloads into him" **passed** (ok 63).
- **After the full run:** I added the two asserts to look.test.mjs and reran look.test at Chicago, Auckland, New York and UTC: 27/27 each.
- **The banner:** `tests/run.sh` prints "== all green ==" at the end whatever happened, because it runs with set +e. Read the counts above, not the banner.

## Open items, and things I'm not sure of

1. **The `kit` hook is not wired.**
   - alive3 V12 M15 left a hook: `checkSpeech`/`claimAllowed` take `kit`, and the comment says body2d's onYouText "can be passed in as `kit`". It still defaults to `KIT`, the fixed doc §2 list.
   - Effect: a bare "cute top" about his own clothes is checked against his usual, not against what he has on now. With his boots off, "love these boots" still counts as his own.
   - I did not wire it here, because the item names `onList` gives have not been checked against `clothesIn`'s vocabulary. Wiring it untested could cut true sentences.
   - Suggested follow-up: pass `kit: onList(look.state).join(', ')` from `_speechCtx`, with a test.
2. **While the app is closed** (the runner), he has no dress line and no ON YOU, and the dress hand is off. A dress act underway pauses while no page holds him, as look.test 5 expects. I believe this is right, but nobody has decided it as a product question.
3. **A look write from a page that has lost the lease** waits in the page and is retried once it holds him again. If that page is closed first, the change (and its log entry) is lost. This is the same as body2d's behaviour with a server that is down.

## Files in merge_a3/live that differ from OURS (excluding data/, vendor/)

There are 117 files:
- 51 changed (M): the 50 alive3 changed, plus `tests/unit/look/look.test.mjs` from the added test.
- 66 added (A): all byte-identical to alive3's.

Of the 50, 33 are byte-identical to alive3's, because body2d never touched them. These 17 carry both sides:
- README.md and index.html (clean merges: body2d's "What he's wearing" and `#lookGroup` sit next to alive3's changes)
- js/main.js, js/mind.js, js/self.js, js/senses.js, js/store.js
- serve.py
- tests/e2e/lib/harness.mjs, tests/e2e/safety.e2e.mjs, tests/e2e/upgrade.e2e.mjs (clean)
- tests/run.sh
- tests/unit/life/test_server.py
- tests/unit/mind/freewill.test.mjs, tests/unit/mind/harness.mjs, tests/unit/mind/him.test.mjs, tests/unit/mind/human.test.mjs

No file of OURS is missing from the merged copy. `data/` is empty, and no `__pycache__` or key file is in the tree.

```
# status  sha256  path   (M changed vs OURS, A added; sha256 of the file in merge_a3/live)
M 26e16d95f38af1012506c2fce9a5fabaa083c1cba60e8331794344554eb612ec  README.md
A 7ce97f658f4f4a5c2313f17cf813c6fd3ef8272c071aa893e99e2903b46d9fef  alive/__init__.py
A 2f6b161b6230bce5e3278c072bcc57dd8e3eb43d2463d48dd6ca4e8e51e0b27d  alive/lease.py
A f60167ce1065505ac2a4b576f71d15655eeb4108797dc0d871114c6ceee9f418  alive/notify.py
A d80ae71d8fb49febf4be686cc9b53de35bb544f4498fae5252730b9ea9f23cce  alive/perms.py
A 9d9676dd9ced6b00febea1ae6b3d7e3359955b8c7194b331ca0fe481d1623057  alive/phonehands.py
A 560c0abc8738eedc2127f3c693f800fc06a1fbc11b59cac77af8cdd66eca241c  alive/senses.py
A b4cc9f44f8dd10e89abf8e8d7f04950d63e210da997a8ab2c867d65c74bb8e01  alive/spend.py
A df27b0ed77d5e6a9098e116b48e0d971eedf3997d94e3950da9e60c3f3ed45c6  alive/supervisor.py
A 0a981e7faef2ba8a22f2e69ebd746b6727b908472f68d1c851faf8bd19429839  boot/taylor-boot.sh
A 7a70075433c3a8fe5f22444f9bbb185c6b06d9edffa645bbeed6e3faa1f88fb4  boot/taylor-watchdog.sh
A 560a1cad90819b82fcd001c37707c3322be26aaf8b25208e8be191e62ffb4515  css/perms.css
M 63c3e95d10237dbdd1404bc9e34472ac723df83577ae2cca02098eabaef9b712  index.html
A ad58b1c77c801242743b67c03e2bc0be7817ff4fc30f92ee140054d9b9bfbd59  js/brains.js
M 9e9d9ff01aae116f4a54b7f443e9896c2dd5d8eac46e21a21b49d3187f32d0ac  js/config.js
M 3450b54027e87fbe35c56ba7cf8b383d6ee307947767bc6b2377d446750c494c  js/eyes.js
A 100c3ce6a33b01555095d3bf4d8abcd0f72550a2e7bf67546bd385cedf3a36da  js/feel.js
M b019963a35ead5752c2d13945d058c8998fce6593267880a8bf855d37f64ea88  js/guards.js
M 0f5e1782b58ac4b47fe2b7bd66915003cbb529e10b8551666903a5daa1f5db73  js/kidguard.js
M b4a8429981ab759070959764bbc62d2b3cfd886cf1537719fe9fdfa90301748b  js/life.js
M 8cef2d3deedc15b2d5fa346f7d9f65438a093e13eccede6836a8b311f7ba9fe6  js/main.js
M 100dae5b4c9d96df808919355f9c9e71c8590d0a52732283eabd6dd28284e780  js/mind.js
A 82ca77a2d9818a007794d3f43434e0716853b7ad7e4c78a4227a815cb2b8ef97  js/perms.js
M 9524bf44cfc963dd7284fbeb5938507db1d08e4f697abb91fcbc23aefe587abd  js/safety.js
M dea6792ac3d22a1716b014b7f702e3700a3b29a2d26a254a8ee292b6a51dd982  js/self.js
M 3a68b5728daff74532bd2e15f42876c963dc7ffb9f78ebc37f47a5005cd97a6c  js/senses.js
M 14dd7c7a1ed61e18b8dddb13d1c4cc6054a50f183a4127dc2f381f742ac27f4a  js/store.js
A 9e0ebb21ad395204153dc5af0f9b3c99b7a3645408ffb85136d38a89bd70ecc3  js/wiretag.js
M cf7c7675ebd5d0a9b0dc91b9379d4e39e5958a0b79822dbd4d2d66c11da3d87f  persona/Taylor_ID.txt
A 027c92961be841ffe5c63dbdbacc736a8153fe4f6f495c62bc0a3930e01d235b  runner/runner.mjs
A b624b3b53766aa6638d22a31cbc0e5cbe255cde6092c0aa0a4cc1365d990a025  runner/shims.mjs
M 331bff2f530e8bc9e912b8c5d1ea8c897feeb9b83fa0e729df4501fff6df0fe1  serve.py
M 45a4db462186c4064f0a6c959b512de6dd3ec0de86110d635864082161613213  setup.py
M 9747c4b5aae0d19778b34da08262af4924dce2be11532abb7e968eb0d78e92c1  tests/e2e/A2.e2e.mjs
M ad456fdfad86edc1c78d535c42147f77e10a69052e484faf24ac7cd12915fa77  tests/e2e/A3.e2e.mjs
A a6d8c8283de34a6d244e7436a8482d7f521576fe8bb4b52aedf3e83ac0d1bbb2  tests/e2e/closed.e2e.mjs
M 20fc7eff893bd113ba245493acb3834ad5dad2db70945f4ac4f5e74195b31bea  tests/e2e/freewill.e2e.mjs
A 653328f7435c1040c97fd2c93e75f27d1c4ad9a04f9310f7fc1b3d114e52e22b  tests/e2e/handoff.e2e.mjs
M c7cba70cc4f63e2a58abdac25c30e27c6a90a472548b6003468489100a2abeab  tests/e2e/lib/harness.mjs
M 840cb3454f12c64a586b7c32036c0c4f6cf6b54d63c817802d017bb8997775df  tests/e2e/lib/mockbrain.js
M 8cab991cc7ab33d138752f1dae1b0bb55607537a00673f6195ac00624adadeae  tests/e2e/lib/safety_upgrade.json
A a9cfea9f4befa3e868ce41df259174141512d981fca8fa119cd38dab67fd2ce8  tests/e2e/lib/venice.mjs
A 987dadadb19c5873c9bff3b7f564f36311de89d58145fe7b14be6d921a4d8499  tests/e2e/perms.e2e.mjs
M e421341bf3f303f7990310145f66466e4aa69399de377942816c25d9c0b92d7b  tests/e2e/safety.e2e.mjs
A 87479d233eb119abcde1ce7f3072ba35fd2e20843ed5682b78ddb174b182c902  tests/e2e/senses.e2e.mjs
A c5958bd784605a0cfe26bda8de94d31f894ca16b0459066fd51b0208e2d76b31  tests/e2e/settings_model.e2e.mjs
M b81245b9a530f51fd880ca83543529b694dbdb4ba5e9a296dc48569ffa13c183  tests/e2e/setup.e2e.mjs
M 0fe9df359e5b0794749de10817c01389681554d6e48e06a61ac9c55386c6baf9  tests/e2e/spont.e2e.mjs
M fc5dfc8883d82f0c86cf1d0aaeaa48588b95c4b76ee760ac84133f1b3ff5d7a0  tests/e2e/upgrade.e2e.mjs
M 389e818a0527d6079a2253a055bff7c18da6516a388dc176b7354fdff0b1336f  tests/e2e/views.e2e.mjs
M ee41e37982f7413c5b43e01c769e37f78a5e4ad8649d7289f5c500d239835e8f  tests/live/a9_head.mjs
M 8ea53c39f7db480eeece84c439841d1850241d216b1711049a2476a011502928  tests/live/smoke_him.mjs
M abd6036a0c48a79c6daccc10822825b52ebda238c44c713a5d3ce1e643d28d80  tests/run.sh
A 37b5fe1420c2723b7039a373566bd97c67219da971823f3c9bd47aa492a7d0bd  tests/stubs/bin/getprop
A 37b5fe1420c2723b7039a373566bd97c67219da971823f3c9bd47aa492a7d0bd  tests/stubs/bin/termux-battery-status
A 37b5fe1420c2723b7039a373566bd97c67219da971823f3c9bd47aa492a7d0bd  tests/stubs/bin/termux-camera-info
A 37b5fe1420c2723b7039a373566bd97c67219da971823f3c9bd47aa492a7d0bd  tests/stubs/bin/termux-camera-photo
A 37b5fe1420c2723b7039a373566bd97c67219da971823f3c9bd47aa492a7d0bd  tests/stubs/bin/termux-clipboard-get
A 37b5fe1420c2723b7039a373566bd97c67219da971823f3c9bd47aa492a7d0bd  tests/stubs/bin/termux-location
A 37b5fe1420c2723b7039a373566bd97c67219da971823f3c9bd47aa492a7d0bd  tests/stubs/bin/termux-media-player
A 37b5fe1420c2723b7039a373566bd97c67219da971823f3c9bd47aa492a7d0bd  tests/stubs/bin/termux-microphone-record
A 37b5fe1420c2723b7039a373566bd97c67219da971823f3c9bd47aa492a7d0bd  tests/stubs/bin/termux-notification
A 37b5fe1420c2723b7039a373566bd97c67219da971823f3c9bd47aa492a7d0bd  tests/stubs/bin/termux-notification-list
A 37b5fe1420c2723b7039a373566bd97c67219da971823f3c9bd47aa492a7d0bd  tests/stubs/bin/termux-notification-remove
A 37b5fe1420c2723b7039a373566bd97c67219da971823f3c9bd47aa492a7d0bd  tests/stubs/bin/termux-open-url
A 37b5fe1420c2723b7039a373566bd97c67219da971823f3c9bd47aa492a7d0bd  tests/stubs/bin/termux-sensor
A 37b5fe1420c2723b7039a373566bd97c67219da971823f3c9bd47aa492a7d0bd  tests/stubs/bin/termux-share
A 37b5fe1420c2723b7039a373566bd97c67219da971823f3c9bd47aa492a7d0bd  tests/stubs/bin/termux-torch
A 37b5fe1420c2723b7039a373566bd97c67219da971823f3c9bd47aa492a7d0bd  tests/stubs/bin/termux-tts-speak
A 37b5fe1420c2723b7039a373566bd97c67219da971823f3c9bd47aa492a7d0bd  tests/stubs/bin/termux-vibrate
A 37b5fe1420c2723b7039a373566bd97c67219da971823f3c9bd47aa492a7d0bd  tests/stubs/bin/termux-volume
A 37b5fe1420c2723b7039a373566bd97c67219da971823f3c9bd47aa492a7d0bd  tests/stubs/bin/termux-wake-lock
A 37b5fe1420c2723b7039a373566bd97c67219da971823f3c9bd47aa492a7d0bd  tests/stubs/bin/termux-wake-unlock
A 13521feb80c09c1ee3078c28a749693c5dc0785124eef584e607079ab05328d6  tests/stubs/stub.py
A eb15d92434d73e102198b944c2a02783be5a997936077d90bc6592d54f78d4f8  tests/unit/alive/fixtures/quiet_vectors.json
A ea09d0fd2b8aaf126ca6630cf574d45a50523775750fed9ed4258efa318fd081  tests/unit/alive/kit.py
A b2c398222890f5716c4e4e8d37026d1d01220c398e396b7ce25aa72a9060a3e3  tests/unit/alive/test_glance.py
A abaaefbea2674698e0d66504109804548ef13877d9898d304cdeff47ec6a6e9d  tests/unit/alive/test_hands.py
A e882e6a02451d928bc36532941d84007c8e54d89afa77e575d686f1a0ab13eb4  tests/unit/alive/test_lease.py
A d9801b5ba9c1a6805428ffecedc7ea19f22f9b0aa9486899eff9581286ffbad4  tests/unit/alive/test_notify.py
A 720a75bb886e3894f717628903dad5b8b1e288182b40ba46a5a698e23daa07d8  tests/unit/alive/test_perms.py
A 2db4a1a08dae0493adb33cdf78d772dfabb373d0b9f3887006a9dcc85edde553  tests/unit/alive/test_quiet.py
A 70437bf1b741bad1c7d55c83f44f1396cebd19075b0c1ed3d1abb35420d6acd9  tests/unit/alive/test_reply.py
A 210beb4215ad150f19683d109d862177595facf937ee9e2dab535e084fa71dd1  tests/unit/alive/test_senses.py
A 72427f9c26843ffd6b463e5178eee6149ebc8ae782194be6d533924aa5256eac  tests/unit/alive/test_settings.py
A 51bba83c83a44a703afe35b11c27f8236c1289c97d238ca299c634af96847c57  tests/unit/alive/test_spend.py
A a283a4f17de8228b755253740fffc428d47fb3962d1bd34212fb6e71a27bdbcc  tests/unit/alive/test_supervisor.py
M 4d83c917b8d6737de6b3c2c9a2f085e2875ad66316717f2d82c993beec74fe56  tests/unit/life/governor.test.mjs
M 8da01ccc52a85b2b637d198ac51476355fe606d4e9743c9b266c029721091c8b  tests/unit/life/life.test.mjs
M ae35de710e891f9077dd4aea52699c3867a92fec72ba71a7eaa563766df1d851  tests/unit/life/probe.test.mjs
M 00f09a72c41500d0b97e6b5ce28dd998649f71b14293712611c8f5183b554f5d  tests/unit/life/test_server.py
M 58f70640b80e1dcad9327c7ef886e6caa0b4d7001663b4d2925325482b84c14b  tests/unit/look/look.test.mjs
A 913e535ee81d15593421c3686ebee21148cc2620b65819fb9b7cee9f31c96ef2  tests/unit/mind/appetite.test.mjs
M c74b0ef72508f6eb837c5b24ea4695e4138d3d1e1604c1e99be085abe5ae3dac  tests/unit/mind/assemble.test.mjs
M 6d2705dcd1fb5c0173e57f1123f6185733d0f07274482bb96e42be3adeceeb92  tests/unit/mind/classes.test.mjs
A c37a1d113bc028fd32c9f8ed56d46e80365ba5b9c438248408a294be35f1e361  tests/unit/mind/feel.test.mjs
M 2aa7ea2180768cf4d077182e907245057b84a42261525623576e8ee7430d4bc0  tests/unit/mind/fixtures/safety_golden.json
M 4f52f211a4893c19a3acb001e2bc0aca80699b65c9022ee718f19777250acb5d  tests/unit/mind/fixtures/traces.json
M 85b021f6206abad163a77875cc0c06c023edecef859eb0b7c258b46381c9d98e  tests/unit/mind/freewill.test.mjs
M ab91c62cb70a4f774fee7a2e97db5f1749db873867726227b0b2b6cd5bf8b776  tests/unit/mind/guards.test.mjs
M 283861df77e8c69123a05ea05af1ec4bde48461aa58594ec8e1af3ed289ad537  tests/unit/mind/harness.mjs
M 0b649293d37d06f9ba6bd15feaf0fc20a21c9c125535a41d39b3742273b7690b  tests/unit/mind/him.test.mjs
M ebd19184d3749a2ef8740c014a9cea6e0bd3df3a64a2be55965953d6487bab04  tests/unit/mind/human.test.mjs
M 6ecfe070da21210d387d72f4c10ea259952c67c5f155d4d6d53f3008c6fa06d7  tests/unit/mind/kidguard.test.mjs
M 055ccee87fe885a8b839aa00c979ed4810c6aaed15fc879f3cabcb3b373632ab  tests/unit/mind/mind.test.mjs
M 66de57a9d8830adf12d0f6a5eb9591d6b17495cc0066fd6f778f1005438170bd  tests/unit/mind/parser.test.mjs
A af3f4dbb4c2f52d74f0728b9bffe6421afec4361ee0b1979f0696f3beba26be3  tests/unit/mind/phone_notice.test.mjs
A 7788e817adaa6709d2cb1924d0ec09e3a58f7568b13cc83306c63b26a1ac8f55  tests/unit/mind/quiet.test.mjs
M 4b51e4fe8f4d24218f4beb3153656080ecb82d069be7e263bd44344fa314fdbc  tests/unit/mind/review.test.mjs
M 38051bc584ce790f506a633d91b3a10a120ff16391b6f63831025560336979e5  tests/unit/mind/run.sh
A c34d17f26d6062c3a3a65e7112fcc9bc271c08a97b3cbf3f08d0a6d960378a2e  tests/unit/mind/runner.test.mjs
M 33624d2e38ee5a1ba044e8194b2fad3f042fc9c6c3d575d50f93c9b09988e7c8  tests/unit/mind/safety.test.mjs
M 1ede5a704c08bd2de77f7b6cbd5d4668c0e3cc3e2b5f55c203bd1d55083b3825  tests/unit/mind/trace.test.mjs
A 48c12fb18d9610404ea4fa45e01be766faf67e50c9c37b21c994ebca58ad61d3  tests/unit/mind/voice.test.mjs
A b50f1389ab8b5b10636096b9a144cf8ad7b986a77be37e57fb0982f0cdf6b8f4  tests/unit/mind/voice_fixtures.test.mjs
A 733a9af9a153db278a7b115e3cf412460c06cbe933019e8e4d1643989e6d008f  tests/unit/mind/wiretag.test.mjs
A ac952294394a20d2dc9a2e2e6b64b4d907e67b694e2bdc212a4e72f3a4f5ba97  tools/taylor-reply.sh
```
