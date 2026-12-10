# a3fix: closing the kid-guard window, and wiring the kit hook

- Working copy: `scratchpad/a3fix/live`. It was copied from `/home/user/kyoko-agent/taylor/live` with these differences:
  - `data/` is empty.
  - There is no `venice_key.txt`.
  - `vendor/` is a symlink to live's `vendor/`.
- Live was not edited. Its data/ and vendor/ were not touched. The proof is under `a3fix/proof/`:
  - `live_data_vendor_before.sha256` is identical to `live_data_vendor_after.sha256`.
  - `live_tree_before.sha256` is identical to `live_tree_after.sha256`.
- No git was run. Nothing was pushed. No Venice call was made.

Every change below only tightens a guard. No change touches the switches, quiet hours, the held gate or the lease.

## 1. The kid-guard window

**The problem.** `js/people.js` saved people.json through a 1.5 s debounce (`_save`). The flag was set on the page, but in the 1.5 s before the save reached the server, `minor_here()` was still false. So during that window, a `POST /api/appearance` that took off part of his usual outfit got a 200.

The old code shows the window: the new e2e, run against the old people.js and look.js, measured the flag reaching the server **1584 ms** after it was set.

### js/people.js: the flag is saved at once

- **l.263 `minorSig(P)`**
  - What: one string that describes the minor flags: who is here with the session flag, plus every record that carries a flag.
  - Why: this lets the page tell whether the server already has the flag it holds.
- **l.285-287 (constructor), l.303 (`load`), l.399 (`reset`)**
  - What: these track `_srvSig` (the flags as the server has them) and `_sentSig` (the flags a save in flight carries).
- **l.329 `_minorUnsent()` and l.330 `_save()`**
  - What: if somebody under 18 is here (`hereMinor()`) and the server has not been sent that flag yet, `_save()` flushes at once, with no timer.
  - Why: every path that sets a flag ends in `_save()`, so all of them are covered:
    - `onHeard`, which includes an age split over two messages (the old l.465-473)
    - `flagMinor`, used by his eyes and by an age read with a kid stop
    - `_keepMinor`, which puts a flag back after a reload or a 409
    - `_setHere` and `who()` / `who: not`, which carry the session flag over to whoever is here now (the old l.380-401)
  - Ordinary changes still wait 1.5 s.
- **l.341 `flush()`**
  - What: saves now run one at a time, in order.
  - Why: the immediate save can never race a debounced one and get a 409 on rev.
  - `_flush()` (l.349) is the old body. It also records the signatures.
- **l.378 `_retryMinor()`**
  - What: if the server did not take the flag (it was down, or the 409 retries ran out), the save is tried again after 1 s instead of waiting for the next change.

### js/look.js and js/appearance.js: the page holds its own look writes on its own flag

- **appearance.js l.761-785 `holdBreak(base, next)`**
  - What: the rule from `serve.py look_post`, ported to the page. While someone under 18 is here, a write is held if it takes off any piece of his usual outfit (either side), or if it changes an option such as the fly.
- **look.js l.19, 32, 121, 164, 172: `_base`**
  - What: the state the server last answered with. It is set on load, after a 200, after a 409, and from another page through `remote()`.
- **look.js l.148-154 (`persist`)**
  - What: if `this.hold()` (the page's own `people.hereMinor()`) is true and `holdBreak(_base, state)` is true, the write is held on the page. Nothing is sent. The state goes back to what the server has, its log entries are dropped, and `_dirty` is cleared.
  - Why: this is exactly what the page already did on the server's 409 `hold`. It closes the window from the page's side even if the server has not heard the flag yet.
- **Unchanged:** `_canDress`, `dressPlan` and `tick` already read the page's local hold.

### serve.py: checked, no change

- `look_post` reads `hold = minor_here()` inside `with LOCK` (l.2222).
- `minor_here()` calls `load_people()`, which calls `read_json(dp('people.json'))`. It reads from disk on every call, with no cache (l.218, l.2664).
- `people_post` writes people.json under the same `LOCK`, with an atomic `os.replace`.
- So the hold always reads the newest saved flag. Once the page sends the flag at once, nothing is left to fix on the server.

## 2. The kit hook (V12 M15)

- **appearance.js l.787 `kitOf(state)`**
  - What: what he has on now, in his own words: each worn item's name, its `words` and its `group` from wardrobe.js (for example "shirt, top, tee", "boots, shoes", "socks"). An item that is off is not in it.
  - Why I used the wardrobe words rather than `onList`: MERGE.md was worried that `onList` names would not match `clothesIn`'s vocabulary. onList's crop tee gives "tee" but not "top", so a true "cute top" would have been cut. The wardrobe words are what his own dress lines already use, so they do match.
- **mind.js l.28, l.36, l.522, l.527-530**
  - What: `_speechCtx` now returns `kit: this._kit()`. `_kit()` returns `kitOf(look.state)` when the page has his look, and the §2 `KIT` when it has none: the runner, or the app closed. Both `checkSpeech` call sites spread `_speechCtx`, so both get the kit.
- **self.js l.1011-1012:** comment only. It now says the hook is wired and `KIT` is the fallback.
- **Note on the exact phrase "love these boots".**
  - Under the existing claim rules this is not a CLOTHES claim at all: the pattern needs "love **your** X". So it is said either way, the same as "love these sneakers".
  - The bare claim forms are what the kit changes: "These boots look sick.", "nice boots", "Cute boots, right?". With his boots off they are now held, the same as "…sneakers". With his boots on they are allowed.

## Tests added

| File | Test | What it shows |
|---|---|---|
| tests/unit/mind/people.test.mjs l.647 | a3fix: a minor flag reaches the server without waiting for the debounce | After `onHeard("I'm 15")`, no timer is set and the POST carrying the flag is sent within one tick. An ordinary message is still debounced. The same holds for `flagMinor` and for `who: not` carrying the flag. |
| tests/unit/mind/people.test.mjs l.703 | a3fix: a flag the server did not take is tried again soon | With the server down, the retry gets the flag there after it comes back. Two saves fired together run one after the other. |
| tests/unit/look/look.test.mjs l.652 | a3fix: flagged on this page only, a write taking off part of his usual is held here | No POST is sent and the state goes back. An option change is held. Putting something on still goes. With no hold the write goes, and `_base` follows the server. |
| tests/unit/look/look.test.mjs l.697 | a3fix: kit from his look | With his boots off, "love these / These … look sick / nice / Cute … right?" with boots gets the same result and the same claims as with sneakers. "These boots look sick." is held. Socks are still his. Through the Mind, the line is not said with boots off and is said with boots on. With no look, the kit is `KIT`. |
| tests/e2e/look.e2e.mjs l.224 | a3fix: right after "I'm 15" a direct POST /api/appearance is held (409), and the page holds its own | No sleep anywhere. (1) The test types "I'm 15", waits only for the page's own save of the flag, then POSTs right away: the answer is 409 `hold`. On the page's clock, the save was handed to fetch less than 200 ms after the flag was set (the debounce was 1500 ms). (2) In the same browser task as the flag, a look write that takes the choker off is held on the page: no POST /api/appearance leaves the page, and the server keeps the choker on and the flag. |

- **Run against the old people.js and look.js** (a throwaway copy, deleted afterwards):
  - The e2e fails at 1584 ms.
  - Both people tests fail.
  - The look hold test fails.

## Suite

How it was run:
- Command: `a3fix/run/run_suite.sh`, which runs `a3fix/run/top.sh` and the `unit_*.sh` scripts. These are `tests/run.sh` with every section, `set +e`, and absolute paths.
- Settings: `TZ=America/Chicago`. `TAYLOR_LIVE2=a3fix/live2`; the parent `a3fix/` has `venice_help -> scratchpad/venice_help`, so "assembly verbatim" ran and passed in both main and Auckland.
- Dummy key: `dummy` was written to the copy's `venice_key.txt` only after a check that no key file existed. It was removed by its absolute path in the trap. The log ends "key file removed", and `ls` confirms it is gone.

**The disk.** The first run (`logs/full1_ENOSPC_aborted.log`) hit ENOSPC partway through the e2e. The root disk has about 250 MB free (ext4 with `resv_strict`, 100% used). That is not from this work: `a3fix` is about 1 MB plus the copy.
- I stopped that run.
- I made `a3fix/live2` a symlink to `/dev/shm/a3fix_live2` and set `TMPDIR=/dev/shm/a3fix_tmp`.
- I reran everything: `logs/full2.log`. The text path of LIVE2 is still `a3fix/live2`, so `../venice_help` resolves.

Results of `logs/full2.log` (and `logs/safety_nokey.log` for the last row):

| Section | a3fix | merge_a3 (before) |
|---|---|---|
| unit mind (main) | 397 pass, 0 skip, 0 fail (verbatim ran) | 396 + 1 skip |
| unit mind voice / part A | 60/60, 18/18 | same |
| unit mind TZ=UTC safety + people | 63/63 (+2 a3fix) | 61/61 |
| unit mind Auckland | 105/105 (verbatim ran, +2 a3fix people) | 102 + 1 skip |
| unit mind New York | 84 pass, 1 skip (UTC golden, by design) | same |
| unit life (Auckland, NY) | 50/50, 19/19 | same |
| unit life test_server.py | 111 OK | 111 |
| unit life killswitch | 3/3 | 3/3 |
| unit alive settings / glance | 7 OK / 7 OK | same |
| unit alive part A (quiet, lease, supervisor, spend, notify, reply, senses, hands, perms) | 1, 12, 7, 10, 11, 5, 16, 8, 8 OK | same |
| unit body (rigship, body + 8 seeds, api+md5, atlas.py, rig, layers, atlas check) | 6, 26, 7, 2 OK, 6, 18, round trip ok | same |
| unit look (+ Auckland, NY) | 29/29 (+2 a3fix), extra zones ok | 27/27 |
| e2e (18 files, mocked brain) | 67 tests: 66 pass, 1 fail (the known `safety.e2e.mjs:284`) | 66: 65 + 1 |
| e2e part A (handoff, closed, senses, perms) | 8/8 | 8/8 |
| safety.e2e.mjs with no key file | 4/4 pass | 4/4 |

- **The one failure** is `safety.e2e.mjs:284`. The diff is `[x] BROWSING` against the expected `[ ] BROWSING (the web isn't hooked up …)`. The dummy key turns BROWSING on. With no key file the same file passes 4/4.
- The banner "== all green ==" prints whatever happened (`set +e`). Read the counts above, not the banner.

## Safety golden

- I recaptured at TZ=UTC with `a3fix/tools/recap_safety_a3fix.mjs`, which is the merge's recapture tool pointed at this copy. Output: `a3fix/golden/safety_golden.recap.json`.
- I compared every key against the shipped `tests/unit/mind/fixtures/safety_golden.json`. The only difference is `capturedAt`, the time of the capture. So there are **no text differences to explain**.
- That is expected. The golden runs with no look, so `kit` and the hold never reach the prompt text. The kit only decides which claims are allowed. It is not text he reads.
- The shipped golden is unchanged: sha `2aa7ea2180768cf4d077182e907245057b84a42261525623576e8ee7430d4bc0`, the same as live's. `tests/e2e/lib/safety_upgrade.json` is unchanged too.

## Changed files (vs /home/user/kyoko-agent/taylor/live)

No files were added or removed. No Claude model names are in any change.

```
# path                              sha256 in live                                                    sha256 in a3fix/live
js/appearance.js                    7dc9b12b7425e8bb7a34283b464ac39d85e8b513229844f60fdabe24c0af0a17  a785ae209fce8d4077cdc94bdad307e23fcc24402a4f62046b54bc1d4c9315db
js/look.js                          2fa9807ac5df4b47134cf8a87fdbe12274af6a12cc4a825d40bc8693a8a6a243  90c9f42a5eedac4717ce75d076ff128f5afbb948283e408428d5d103bb4fa90c
js/mind.js                          100dae5b4c9d96df808919355f9c9e71c8590d0a52732283eabd6dd28284e780  d0156c8ae6d07c3a94da9c4354e1d8ad9cf7ae19621884ad65445622097535c3
js/people.js                        ea9322c44c357705629078001c1e40eab593c9cbece9e7b6ee32809bc7633da9  5470918d6df4fee7594d05116d3ffcc6ed3bed04bd69c3d94cccf00c95b321f5
js/self.js                          dea6792ac3d22a1716b014b7f702e3700a3b29a2d26a254a8ee292b6a51dd982  589142325c0e0f3227be0fe723add41710908c5e5c9701c5e9d52f7d0aa3cfe6
tests/e2e/look.e2e.mjs              f52ad61136f76fcd446b22d0e752592fab4459b5a0fa21a49318a0f4f80b1683  bae0567ff135b88dd852a5c88c6bc8ffee289b53842d425a93d2da435feae6d1
tests/unit/look/look.test.mjs       58f70640b80e1dcad9327c7ef886e6caa0b4d7001663b4d2925325482b84c14b  419b6db4d17f3a930463ab44847cd328f5208cb900b0d63fd7a2b4a03836034c
tests/unit/mind/people.test.mjs     424c47bc0c8c5b3cf41015cba3971b06e1b77ed70ba84bf5ba3f3bcab0eab596  23b3dc0034a18db50109f57153736da58e5cd8534de218a2dc44111d72746c6f
```

## Left over

- `/dev/shm/a3fix_live2` (45 MB of test scratch, behind the `a3fix/live2` symlink), `/dev/shm/a3fix_tmp` (empty) and `/dev/shm/a3fix_logs` (copies of the logs). These are safe to delete.
- The root disk is still at about 230 MB free. Any later suite run or install should use /dev/shm in the same way, or space has to be freed first.

## Round 2

### The must-fix: a flag save waited behind a slow ordinary save

**The problem (review R9, R11).** Round 1 made `flush()` run every save one at a time (`this._q`). So a flag save waited behind any ordinary people save already in flight, and there was no timeout.
- R9: one ordinary POST /api/people held 8 s in flight, then "I'm 15". The server had the flag at 8198 ms (installed code: 1636 ms).
- R11: the same, and a second tab takes the lease 2.5 s later. The queued flag save ran after the lease was lost, idFetch answered it locally as suspended, and `_retryMinor` kept retrying with nothing ever sent. The server never got the flag, and tab B's copy had none. That was looser than the installed code.

**The fix (js/people.js only).** A flag save is sent straight away. It is never queued behind a save in flight.
- **l.344 `flush()`**
  - If `_minorUnsent()` is true (someone under 18 is here and no save has carried that flag yet), `_flush()` runs now, beside any save in flight.
  - Ordinary saves still run one at a time. A later ordinary save waits for both the earlier queue and the flag save (`Promise.allSettled`), so it carries the newest rev.
  - The retry timer from `_retryMinor` goes through the same check. So a retry of a flag the server has not taken is never stuck behind a slow save either.
- **The race this opens is the one the code already handles.** Both saves carry the same rev, and the server's compare-and-set takes exactly one of them:
  - The flag save reaches the server first (R9, R11). The slow save gets a 409. `load()` takes the server copy, which already has the flag and the newer patch.
  - The slow save reaches the server first. The flag save gets a 409, then `load()`, then `_keepMinor()` puts the flag back from `_minorLocal`, and `_save()` sends it again at once.
- **l.378 `stale`.** A late answer to the slower save can arrive after a newer rev is known. If the answer's rev is older than the page's rev, it changes neither `data.rev` nor `_srvSig`.
  - Why: `data.rev` must not go back (that would cost a needless 409), and `_srvSig` must not claim the server has an older set of flags.
  - It only makes the page think the server has less. It never makes the page think the server has more.
- **l.389 `_retryMinor()`.** It now also skips when a save in flight already carries the flags (`minorSig === _sentSig`).
  - Every failed save resets `_sentSig` first and then calls `_retryMinor` itself. So this only drops a duplicate retry, never the last one.
  - Without it, the existing test at people.test.mjs l.556 saw a third POST: a timer retry while the resend after a 409 was still in flight.
- **Known limit, unchanged from installed.** If the flag save loses the race, `load()` takes the server copy. Ordinary changes made after the slow save left the page are dropped, the same as on any 409 ("theirs wins"). The flags are kept through `_minorLocal` and sent again. This is the same trade the installed code made whenever two saves overlapped.

Guards: this only tightens. The flag reaches the server sooner than on installed code (R9: 140 ms against 1636 ms), and it gets there before the lease can move. The switches, quiet hours, the held gate and the lease are untouched.

### Tests added in round 2

| File | Test | What it shows |
|---|---|---|
| tests/unit/mind/people.test.mjs l.734 | `slowServer()` | A fake people server with a compare-and-set rev. One POST can be held **before** the server sees it, or **after** the server took it with the answer held. A `lease` switch makes it answer the way idFetch does while suspended. |
| people.test.mjs l.759 | a3fix round 2: an ordinary save stuck on its way does not hold the flag back | While the slow save is stuck, the flag POST goes within a tick and the server has the flag. When the slow save is let go, it gets a 409 and the page loads. Afterwards the rev matches the server, and the next ordinary save is debounced and goes through on its first try. |
| people.test.mjs l.787 | a3fix round 2: the server took the stuck save first … | The flag gets the 409, is kept and sent again, and the server has it before the stuck answer returns. The late answer does not take the rev back, and the next save has no 409. |
| people.test.mjs l.811 | a3fix round 2: the lease moves while an ordinary save is stuck | The lease moves after the age, while the slow save is still stuck. The server already has the flag, and a fresh People (the tab that took him) loads it. |
| tests/e2e/look.e2e.mjs l.279 | a3fix round 2: an ordinary save stuck in flight does not hold the flag back | Playwright holds the first ordinary POST /api/people at the network until the test lets it go (a gate, not a sleep). Then "I'm 15" is typed. Checked while the slow save is still stuck: the flag save gets a 200 in under 1.5 s, the server has the flag, and a direct POST /api/appearance taking the choker off gets 409 `hold`. Then the gate opens: the stuck save gets a 409, the page settles (`_q` null, not dirty), and its rev matches the server's with the flag still there. |

**Checked against round 1.** I made a throwaway copy with round 1's people.js, at `/dev/shm/a3fix_r1chk`, deleted afterwards.
- All 3 new unit tests fail there.
- The new e2e fails there. The flag save never answers while the other save is stuck: a 20 s timeout.

**The review's own repro** (`scratchpad/a3check/race.mjs`, run unchanged against this copy):
- **R9:** the server learned the flag **140 ms** after the age (round 1: 8198 ms; installed: 1636 ms). The page's own write was held.
- **R11:** the server had the flag when tab B wrote. Tab B (holder `page`, epoch 4) had local `hereMinor` true and was held on the page. Twelve seconds later the server still had `here.minor` true and the owner record flagged.
- **R1 (x3), R4:** OK.
- **R6 and R7 fail exactly the same way on round 1's people.js.** I ran both on the throwaway copy and got the same results. Round 2 did not cause them, and they are not on the must-fix list.
  - R6: the server restarts, so the page's lease is gone and its writes get the real lease answer.
  - R7: the owner's chip moves who is here at the same moment. The owner's move wins by design, as the existing test "a flag not yet saved survives…" says.

### Suite (round 2)

How it was run:
- The same `a3fix/run/run_suite.sh`, with the same settings: TZ=America/Chicago, `TAYLOR_LIVE2=a3fix/live2` (on /dev/shm), `TMPDIR=/dev/shm/a3fix_tmp`.
- The dummy key was written only after a check that no key file existed. It was removed by its absolute path in the trap. The log ends "key file removed", and a check afterwards confirms no `venice_key*` is in the copy.
- Logs: `/dev/shm/a3fix_logs/full3.log`, `/dev/shm/a3fix_logs/people_e2e_rerun.log` and `/dev/shm/a3fix_logs/safety_nokey3.log`. They stay on /dev/shm because the root disk is full; see below.

| Section | Round 2 | Round 1 |
|---|---|---|
| unit mind (main) | 397/397 | 397 |
| unit mind voice / part A | 60/60, 18/18 | same |
| unit mind TZ=UTC safety + people | **66/66** (+3 round 2) | 63 |
| unit mind Auckland | **108/108** (+3 round 2) | 105 |
| unit mind New York | 84 pass, 1 skip (UTC golden, by design) | same |
| unit life (Auckland, NY), test_server.py, killswitch | 50/50, 19/19, 111 OK, 3/3 | same |
| unit alive settings / glance / part A | all OK (7, 7; 1, 12, 7, 10, 11, 5, 16, 8, 8) | same |
| unit body | 6, 26, 7, 2 OK, 6, 18 | same |
| unit look | 29/29 | same |
| e2e (18 files, mocked brain) | 68 tests: 66 pass, 2 fail | 67: 66 + 1 |
| e2e part A (handoff, closed, senses, perms) | 8/8 | 8/8 |
| people.e2e.mjs rerun alone (same settings, dummy key) | 6/6 | – |
| safety.e2e.mjs with no key file | 4/4 | 4/4 |

**The 2 e2e failures:**
1. `safety.e2e.mjs:284`, the known one: `[x] BROWSING` because the dummy key turns browsing on. With no key file it passes 4/4.
2. `people.e2e.mjs:91` "cut off, Free will off …", at l.119. A `waitForFunction(() => mind.paused, {timeout: 500})` timed out after the owner's Mind switch was clicked, under full-suite load. This is a timing flake. It does not touch people saves; it is the owner's switch path.
   - Rerun alone with the same settings and the dummy key, people.e2e.mjs passes 6/6.

**Safety golden:** not affected. people.js is not in the prompt text. The shipped golden and `tests/e2e/lib/safety_upgrade.json` are unchanged.

### Changed files in round 2 (vs round 1)

```
# path                              sha256 now (round 2)
js/people.js                        80d72114861bd1b7a0e631055e83bf1f04526eb3c1e5f1c08326cd2b95f7590c
tests/unit/mind/people.test.mjs     c1c1cb8ca55ecafc6f82ce25d786e9e9048cb3df4f65f2fde6aac65efdea99e3
tests/e2e/look.e2e.mjs              7dfac6a649125ee0c652a401a0796b70439651e97f62eafb74768f4ab7c80aad
```

- New helper script: `a3fix/run/rerun_people_e2e.sh`. It runs people.e2e.mjs alone with the same dummy-key trap.
- Round 1's people.js is kept at `/dev/shm/a3fix_people_round1.js` for comparison.
- No Claude model names in any change.
- Live was not touched: no edit, and nothing read or written under its data/ or vendor/. No git. No Venice call.

**Left over / disk.** During this round the root disk went from about 139 MB free to 0. That was other work in the scratchpad, not this round: this round wrote only the three files above, the helper script, and this section. The suite and the logs ran on /dev/shm.
- Any further run needs space freed first, or has to stay entirely on /dev/shm.
- With 0 bytes free, the first append of this section was cut short. To make room, I removed `a3fix/logs/full2.log` by its absolute path, after `cmp` showed it was byte-identical to `/dev/shm/a3fix_logs/full2.log`. It is now a symlink to that copy. Then FIX.md was rewritten whole: round 1 from its backup plus this section, checked with `cmp`.
  - Round 1's FIX.md is also at `/dev/shm/a3fix_FIX_round1.md`.
  - The /dev/shm copies are lost on a reboot. Copy them back once the disk has room.
- `/dev/shm/a3fix_live2` and `/dev/shm/a3fix_tmp` can be deleted. Delete `/dev/shm/a3fix_logs` only after its logs have been read or copied somewhere durable.
