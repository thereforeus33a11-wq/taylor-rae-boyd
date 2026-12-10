# Lead, before wave 1: the base's test problems fixed in W (9 Dec)

H0 found the base suite isn't green at every hour, zone and key state (`HB/notes/H0.md`, `baseline_nostop_utc.log`,
`baseline_tokyo.log`). These are the lead's test fixes in `W`; they ship with the build. `LIVE` was only read.

## Files changed in W (against `HB/base/app`)

- `tests/unit/mind/fixtures/freewill_golden.json`: the six `runtime` sha256s (and lengths) refreshed (1 below)
- `tests/unit/mind/run.sh`: `freewill.test.mjs` moved into the `TZ=UTC` line (1)
- `serve.py`: `venice_key()` reads `TAYLOR_TEST_KEY_FILE` in place of the app folder's `venice_key.txt` when that
  env var is set; one docstring line names the knob (2)
- `tests/e2e/lib/harness.mjs`: `NO_KEY`, `dummyKey()`, `afternoonZone()`; `startServer` sets
  `TAYLOR_TEST_KEY_FILE = NO_KEY` (2, 3)
- `tests/e2e/lib/venice.mjs`: `aliveEnv` sets `TAYLOR_TEST_KEY_FILE: dummyKey()` (2)
- `tests/e2e/upgrade.e2e.mjs`: both pages open in `afternoonZone()`; test 3 waits for the load event before it clicks
  `#wake` after the reload (3)
- `tests/unit/alive/test_hands.py`: `test_off_by_default_and_per_move` pins the clock at 15:00 (3)
- `tests/unit/alive/test_spend.py`: `test_the_owners_lane_past_the_cap` pins the clock at 15:00 (3)
- `js/hands_words.js`: `paused_closed` and `refusals` spell their numbers (4)
- `tests/unit/hands/brackets.test.mjs`: `noDigits()`, the Safety build's digit rule on every hands line (4)
- `tests/run.sh`: unchanged by this step (H0's `HB/live2` default stays, 5)

## 1. The Free will runtime golden: alive3's intended changes, refreshed

`freewill.test.mjs` "runtime block: off is byte for byte the block from before" checks six sha256s of the runtime
block (Free will off, the two later fixes undone) only when the zone is UTC. The golden file is unchanged since the
first commit (`b341864`, alive2-b) in `/home/user/taylor-rae-boyd`. I ran the test at UTC on `app/` taken out of each
commit (`git archive`, into `HB/live2/fwgold/`): it passes at `b341864` and `766066c` (body2d, the last commit before
alive3) and fails from `37cc28c` (the alive3 merge) on, the same as on W.

I dumped the six "before" texts from `766066c` and from W with the test's own inputs. The `766066c` texts hash to the
old golden exactly, so they are the golden's text. The difference is the same 14 lines in all six (identical diff),
all from the alive3 merge commit (`git show 37cc28c -- app/js/self.js` adds each one):

```
20,21c20,21  (HOW YOU COME OUT: alive3 Part V, <feel> in his own word, js/feel.js)
< - <say>...</say> ... Speech only: no actions, no asterisks, no emoji.
< - <feel>FACE STRENGTH</feel> your face. FACE is one of: neutral smile grin laugh angry annoyed sad shy smug surprised think worried pout. Your sneer is smug; when you're angry it's annoyed. STRENGTH 0.3 to 1. Change it when your mood moves, even between two says.
> - <say>...</say> ... Speech only: no actions, no asterisks, no emoji out loud.
> - <feel>...</feel> how you feel, in your word, and how strong (0 to 1): <feel>sore 0.6</feel>, <feel>pleased with myself</feel>. Your face follows it. Change it when your mood moves, even between two says.
28,29c28  (the example: Part V's "stock doc lines came out verbatim" and the smug-menu fix)
< <think>still on that collar. fine, them first.</think>
< <feel>smug 0.5</feel>
> <think>them again. good.</think>
60a60  (the manifest: alive3's fit-check glance)
> [ ] FIT CHECK: your eyes catch what they've got on  (not wired in this house)
63a64,68  (the manifest: alive3 Part A senses)
> FEELING:
> [ ] HELD: picked up, carried, set down, shaken  (not wired in this house)
> [ ] LIGHT AND NEAR: bright or dark around you, something against the glass  (not wired in this house)
> [ ] POWER: the battery, the charger, the phone running hot  (not wired in this house)
> [ ] PLACE: moving, somewhere new, back where it sits at night  (not wired in this house)
73a79  (the manifest: alive3 Part A closed-app texts)
> [ ] NOTIFY: reach them in their notifications when they've closed you, and get their answer back  (not wired in this house)
```

Nothing about Free will moved: no line of the will rules, the house rules, the hands list, HOW THINGS REACH YOU or the
on/off swaps differs, and the test's other checks (on swaps two lines and adds the six-line no; off = will 'off' =
odd value) passed throughout. These are alive3's merged and verified changes (DECISIONS CZ/DK: feel.js keeps his own
word, closed-app senses, notify with Reply, the glance), not a regression, so I refreshed the six `runtime` hashes:

| key | old sha256 | new sha256 | new length |
|---|---|---|---|
| full_q1_light_n0 | d8f2ca004e36… | 190b2faa60ba… | 8897 |
| full_q0_close_n1 | 55668c6c6740… | 39ae57f587b7… | 8842 |
| full_empty | 26bd4b604308… | 7278fcffaead… | 8751 |
| bare_q1_light_n0 | 16d63337a699… | a5700e6577c3… | 9038 |
| bare_q0_close_n1 | 32bb6f40e20f… | 6bde9a479715… | 8983 |
| bare_empty | 75d700fbde09… | d51bfcc973f8… | 8892 |

`houseRules` and `inputs` are untouched (`safety.test.mjs` reads `inputs`). The old `length` fields did not match the
text their own hashes matched (7921 against 8428 characters); no test reads them; the new ones are the character
count of the hashed text.

The check also never ran outside UTC (it skipped itself), and `mind/run.sh` ran the file in the phone's zone, so it
only bit at UTC. `freewill.test.mjs` now runs in the `TZ=UTC` line with `safety.test.mjs` and `people.test.mjs`
(the test's own comment already says run.sh runs it at UTC), so the hash check runs in every zone. Its 78 tests with
safety pass at UTC; under Asia/Tokyo and America/Chicago the file also passes (the check skips there).

## 2. The key: each e2e server's key state is its own

Before: `closed.e2e` and `handoff.e2e` need the runner, which the supervisor won't start without a key (`why_not`
'no key'); the harness drops `VENICE_API_KEY`, so they passed only with a key file in the app folder, where
`safety.e2e` "an old house.json reads exactly as before" fails (with a key the page's manifest and runtime text differ
from the no-key golden). No key state made the base green.

Now:
- `serve.py venice_key()`: `VENICE_API_KEY` first as before; then the file named by `TAYLOR_TEST_KEY_FILE` if that
  env var is set, else `ROOT/venice_key.txt` as before. With the env var absent nothing changes. It sits with the
  other test-only knobs; the supervisor builds the runner's env from its own list, so it never reaches node.
- `harness.mjs startServer` sets `TAYLOR_TEST_KEY_FILE = NO_KEY` (`LIVE2/testdata/e2e/no_key/absent.txt`, never
  written; the harness throws if it exists), so every e2e server has no key whatever sits in the app folder.
- `venice.mjs aliveEnv` (closed, handoff, senses) sets `TAYLOR_TEST_KEY_FILE: dummyKey()`, a scratch file
  `LIVE2/testdata/e2e/dummy_key/key.txt` holding `dummy-not-a-real-key-0000` (the brain is the 127.0.0.1 mock there).
- No `venice_key.txt` is created, read, overwritten or deleted by any of this. The live smokes (`tests/live/`) are
  unchanged.

The unit suites that start serve.py already set their own `VENICE_API_KEY` (kit.py, test_server.py) or pass with a key
file present (DECISIONS DK); the key-present run below covers them.

## 3. Time of day

- `test_hands.py test_off_by_default_and_per_move`: started without setting the server clock, so inside the default
  quiet hours (23:00-07:00 local) the buzz was held (423). It now calls `self.at(kit.local_ms(15, 0))` first, as
  `ready()` does for the other tests.
- `upgrade.e2e`: her era's house keeps the default quiet hours, and the two pages opened with no zone or clock, so at
  night his wake after the reload (test 3) and the wake with a rig not his (test 4) never came. A fake page clock would
  break test 2 (his first words and day 0 are stamped on the real clock and checked against it), so the pages run on
  the real clock in `afternoonZone()`: the `Etc/GMT±N` zone where it is 14:00-14:59 now. Test 2 already passed at
  night and still runs in that zone.
- `test_spend.py test_the_owners_lane_past_the_cap` (found by my 23:40 UTC run, not in H0's list): it started on the
  real clock and moved it 31 minutes, so from 23:29 local the move crossed the phone's midnight, the day's spend went
  back to 0 and the closed cap no longer answered (`TypeError: 'NoneType' object is not subscriptable`). It now pins
  15:00 first. The base fails it at 23:44 UTC (`HB/live2/w1a/test_spend_base_2344utc.log`); W passes it at UTC 23:43,
  Asia/Karachi 04:43, America/Los_Angeles 15:43 and Etc/GMT-1 00:44. No other alive test moves the clock across a day
  from an unpinned start (test_notify, test_senses, test_perms pin theirs; the rest move seconds).
- `upgrade.e2e` test 3, a second, rarer failure (1 in the key-present night run, `run_key_night.log`; 0 of 6 reruns,
  `upgrade_reruns.log`): after the 423 the page reloads; the test waited for `framenavigated` and `#wake` visible and
  clicked. `#wake` is in the page's HTML before `main.js` sets its `onclick`, so a click before the load event is lost
  and the HUD never shows ("page.waitForFunction: Timeout 60000ms exceeded" at the wait after the click). The test now
  waits for `waitForLoadState('load')` first.

Proof (`HB/live2/w1a/tod_after.log`, UTC 21:59):

| | TZ=Asia/Karachi (02:59-03:00, night) | TZ=America/Los_Angeles (13:59, day) |
|---|---|---|
| test_hands.py | 8/8 OK | 8/8 OK |
| upgrade.e2e | 4/4 | 4/4 |

Before the fix at the same night hour: `HB/base/app` test_hands.py FAILED (`423 != 200` in
`test_off_by_default_and_per_move`, `HB/live2/w1a/test_hands_base_night.log`); W's upgrade.e2e before the change 2/4
(tests 3 and 4 "timed out waiting for his wake after the reload", `HB/live2/w1a/upgrade_night_before.log`).

## 4. Bracket digits

`js/hands_words.js`: `paused_closed` "[Your phone closed: it sat paused fifteen minutes.]", `refusals` "[Three refused
moves this session. The house closed your phone for ten minutes.]". `brackets.test.mjs` `noDigits(label, line)`
applies the Safety build's rule (safety.test.mjs: `\d{1,2}:\d{2} [AP]M` taken out, then no digit) to every
`HANDS_WORDS` line (the Closet lines included) with its `{fills}` taken out, and to every `CANT_START_WHY` phrase.
Shown failing on a scratch copy (`HB/live2/w1a/mut`): putting back "15 minutes" fails with "paused_closed: no numbers
but the hours in [Your phone closed: it sat paused 15 minutes.]"; "10 minutes" fails the same way for `refusals`;
restored, 4/4.

## 5. tests/run.sh's scratch default

Left as H0 set it (`LIVE2` defaults to `HB/live2`); H29 restores the shipped default (DECISIONS N4).

## Runs

## Left open: a race that can lose the owner's eyes-off (a product bug, not fixed here)

`tests/e2e/review.e2e.mjs` "eyes off at wake, then on and off again before the camera has even started: no live
track" fails now and then at gap 0 ms, whatever the zone or hour and with or without a key: `{sw: 'on', on: true,
cam: true}` where the owner's last click was off. It is in the base: `HB/base/app` 2 of 8 at UTC
(`HB/live2/w1a/review_eyes_base_utc.log`); W 1 of 6 at UTC and 1 of 4 at night (`review_eyes_rerun_utc.log`,
`review_eyes_rerun_night.log`); it took down my first night run (`run_night.log`, the only failure in 1188).

Likely cause (read from the code, not instrumented): `js/main.js flip()` posts each click's `/api/house` patch at
once, and serve.py's threaded server may apply the two POSTs in either order. When "off" lands first, its answer
confirms "off" and `confirmHouse` drops the hold; "on" lands second, and its echo (`serverHouse`) finds no hold and
takes "on", so the camera comes back on after the owner turned it off. That breaks the fixed rule that the owner's
switches always work at once, so I did not loosen the test. A fix belongs to `js/main.js` (send house posts in click
order, e.g. one promise chain for `postHouse`, or keep the hold until the server's `updatedAt` is past the last
post); the local switch already acts at once (`applyLocal`), so ordering the posts costs no kill-switch time. This
needs an owner and a verifier: it is not a test fix, and main.js is a hands package's file.
