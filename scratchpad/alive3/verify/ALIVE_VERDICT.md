# Part A verify: his life with the app closed

**Verdict: FAIL.** There are 4 must-fix items.

Most of the work holds:
- one mind at a time, the handoffs and the memory fence;
- the headless life, Pause, the Safety hands and the sense switches for the sensors;
- the kid guard on every direct path, and key hygiene.

It fails on four things:
1. The notification re-shows earlier lines without re-checking them, which is a kid-guard hole.
2. With battery and heat off, the app still reads the battery while it is closed.
3. The runner starts again every 5 s while setup isn't finished.
4. The Permissions page text can't be read on its light card.

All paths below are relative to `alive3/live`. Evidence is in `alive3/verify/`.

---

## Must-fix

### 1. Kid guard: a notification re-shows earlier lines without checking them (`alive/notify.py`, `post()`, lines 95-119)

**What's wrong.** `post()` checks only the new `text` (line 95), then posts the last 3 shown lines joined together (lines 115-116):
```python
shown = (list(s['shown']) + [text])[-SHOWN_KEEP:]
out = api.TERMUX.run(self.argv('\n'.join(shown)))
```

**Proof** (`verify/e2e/v4e.log`).
1. An adult sexual line was shown (200).
2. The clipboard then read a minor's age (451; `minor_here()` is now true).
3. The next clean line was posted (200).
4. The termux-notification content carried the earlier sexual line beside the minor flag.

**Change.**
- After the kind check and before `TERMUX.run`, start from fresh lines when a minor is here, then gate the joined content:
  ```python
  prev = [] if api.minor_here() else list(s['shown'])
  shown = (prev + [text])[-SHOWN_KEEP:]
  body = '\n'.join(shown)
  if api.kid_hit(body) or (api.minor_here() and api.kid_sexual(body)):
      s['shown'] = []; self._save(s)
      return 451, {'error': 'not sent', 'kid': True, 'where': 'notify', 'until': api.kid_stop('notify')}
  ```
- Also clear `s['shown']` (with `page_open()` or the same code) whenever `kid_stop` runs or a minor is flagged, for example on 451 in `/api/reply`, at line 155.
- **Test.** Add to `tests/unit/alive/test_notify.py`: show an adult sexual line, flag a minor without a stop, then post a clean line. The stub content must not hold the first line.

### 2. Battery and heat off still read the battery while closed (`runner/runner.mjs` line 235; `serve.py` lines 3069 and 3231-3232)

**What's wrong.** With `house.senses.battery` and `heat` both off, closed, on a still phone, `termux-battery-status` still ran 3 times in 330 s, at 0.1, 59 and 300 s (`verify/e2e/v5.log`, S2). There are two causes:
- **(a)** The runner builds `PhoneSenses` with `nav: null`. `js/senses.js start()` then falls back to `_pollPhone()`, a GET of `/api/phone` every 5 min. That route calls `battery()` whatever the switches say.
- **(b)** `serve.py background()` reads the battery every 300 s whenever `SSE['clients']` is non-empty, and the runner's own SSE stream counts as a client.

**Change.**
- `runner/runner.mjs:235`: pass `phonePollMs: Infinity` (and make sure `_pollPhone` doesn't run its first `go()`), or pass a `nav` whose `getBattery` never resolves. `alive/senses.py` already pushes power facts to the runner.
- `serve.py`:
  - Add `def _batt_allowed(h): s = h.get('senses') or {}; return s.get('battery') != 'off' or s.get('heat') != 'off'`.
  - In `background()`, add `and _batt_allowed(load_house())` to the condition at line 3069. Also skip that push while only the runner listens, for example when `alive.lease` holder is `'runner'`.
  - In the `/api/phone` route (line 3232), return `'battery': battery() if _batt_allowed(load_house()) else None`.
- **Test.** Add a stub call-log test (unit or `senses.e2e`): with battery and heat off and the runner holding for at least 6 min (scaled), there are 0 `termux-battery-status` calls.

### 3. The runner churns while setup isn't done (`alive/supervisor.py`, `why_not()` line 88 and `_reap()` lines 145-149)

**What's wrong.** Closed life defaults to on (`serve.py:474`). With the identity accepted and a key present but setup not finished:
- `why_not()` returns None;
- `runner.mjs:128` quits `'identity'` with exit 0;
- `_reap()` sets `next_at = now` with no backoff.

So the runner starts again on every supervise tick: 48 starts in 15 s with the tick at 0.3 s (`verify/e2e/v2b.log`). On the phone, at the default 5 s tick, that is about 720 node launches an hour, and each one writes a diary line. Any other exit-0 quit at start does the same, for example `main().catch -> quit('error')` at `runner.mjs:261`, or 'not granted'.

**Change.**
- `why_not()`, after the identity check: `if not api.setup_done(): return 'setup'`. Expose `setup_done` on the alive api in `serve.py` (`_alive_init`) as `bool(((load_self() or {}).get('setup') or {}).get('done'))`, the same value `/api/boot` gives as `setupDone` at `serve.py:1142`.
- `_reap()`: keep a `self.spawned_at` time set in `spawn()`. Count an rc==0 exit less than 30 s after its spawn like a crash for backoff (raise `streak`, use `BACKOFF_S`). Don't count it toward `CRASH_STOP`. Reset `streak` only after a runner has lived 30 s or more.
- **Test.** Add to `tests/unit/alive/test_supervisor.py`: with setup not done, `why_not() == 'setup'` and no spawn. A fake runner that exits 0 at once starts at most twice in 10 s of ticks.

### 4. The Permissions steps can't be read on the light card (`css/perms.css`, lines 4-15)

**What's wrong.** `.perms-card` sits on `var(--paper)` #f4f2ee, a light background, but the sheet uses tokens meant for dark surfaces:
- The "gives" and fix text is rgb(195,199,207) on rgb(244,242,238), about **1.5:1** (`verify/e2e/v6.log`).
- The granted chip (`#9be3c4`), the missing chip and detail (`--warn` #ffb4a8), and the white-tinted row and chip backgrounds all nearly vanish.

See `verify/perm_present_top.png` and `verify/perm_missing_top.png`. The states themselves are right; only the look fails.

**Change.** Use the light-card tokens from `css/app.css`:
```css
.perm-group { color: var(--paper-ink-2); }
.perm-row { background: rgba(0, 0, 0, .04); }
.perm-name { color: var(--paper-ink); }
.perm-chip { background: rgba(0, 0, 0, .06); color: var(--paper-ink-2); }
.perm-chip.granted { background: rgba(29, 122, 85, .14); color: #155c40; }
.perm-chip.missing { background: rgba(224, 87, 74, .12); color: #b3261e; }
.perm-chip.off { color: var(--paper-ink-2); }
.perm-gives, .perm-detail, .perm-fix.plain { color: var(--paper-ink-2); }
.perm-row.missing .perm-detail { color: #b3261e; }
.perm-fix code { background: rgba(0, 0, 0, .06); color: var(--paper-ink); }
```
- `.perm-detail` drops its global `var(--warn)`. Today, plain details like "v22.23.5" and "running now" show in warning colour.
- On #f4f2ee these give about 7.3:1 (paper-ink-2), 7.1:1 (#155c40) and 5.8:1 (#b3261e).
- Re-screenshot with deviceScaleFactor 1 at 412 px.

---

## Should-fix (not blocking)

1. **The owner's message is lost if the runner is killed mid-reply** (`js/senses.js`, `PhoneSenses.heard()`).
   - The inbox is acked as soon as the message arrives, before his turn.
   - After a kill -9 mid-think, the message was in memory, the inbox was empty, and the new runner never answered (`verify/e2e/v2.log`).
   - Fix: ack after the answering turn is saved, or have the runner answer at start when the last memory line is an unanswered message from a notification.
2. **Watchdog** (`boot/taylor-watchdog.sh`). It restarts serve.py every 15 min even after the owner stopped it on purpose. Honour a `data/stopped` marker, written by a stop route or the README's stop command.
3. **setup.py `install_boot()`.**
   - Give `termux-job-scheduler` a fixed `--job-id`, so a re-run replaces the job instead of depending on the scheduler's default.
   - Guard `input()` against EOF.
   - Don't run `pkg upgrade -y nodejs` without asking.
4. **`serve.py` POST `/api/memory`.** It accepts a non-object body: `null` replaced memory.json with null. This is older than Part A, but now the runner writes there too. Refuse anything that isn't a dict, with 400.
5. **Permissions "His closed life" row** (`alive/perms.py`). Past the spend cap it still says "running now". Say "today's spend cap reached" and give the cap.
6. **Spend cap note.** The house note fires only on the next refused own call, so with Free will off it can wait a long time. `closed.e2e` shows that it works. Optionally also post it from the spend gate's settle step when a runner-host call crosses the cap.
7. **ROUTES options.** `alive/__init__.py` uses `fenced`, `raw` and `token`, which differ from slice 1's `{pair, switches, safetyOff, max}`. Map them when the slices merge.

---

## What was run

**Full suite** (`verify/full_run.log`; TZ=America/Chicago, dummy key written and removed and checked gone):

| Section | Result |
|---|---|
| unit mind | 393 (392 pass, 1 skip: no `04_prompt.txt` in the scratch data); 57; 16; 61; 103 (102 pass, 1 skip); 85 (84 pass, 1 skip: the UTC golden) |
| unit life | 50; 19; test_server.py 93 OK; killswitch 3 |
| unit alive | settings 7, glance 7 |
| unit alive part A | quiet 1, lease 12, supervisor 5, spend 9, notify 9, reply 5, senses 15, hands 8, perms 7: all OK |
| unit body | 5, 26, 6 |
| e2e | 62 tests: 61 pass, 1 fail. The fail is `safety.e2e.mjs:284`, the BROWSING line (it was at line 282 before Part A moved it). It fails the same way in `build/baseline_run.log` from before Part A, so it comes from this environment. |
| e2e part A | 8/8 pass (handoff, closed, senses, perms) |

### End to end on the stub Termux set

These used the pretend Venice and my scripts in `verify/e2e/`.

**v1: headless, then handoff (21 PASS).**
- **Runner start.** With no page, the runner held in 685 ms, one process.
- **Runner env.** Its env held only PATH, HOME, TMPDIR, TZ, TAYLOR_RUNNER_TOKEN and TAYLOR_DATA: no key, no "dummy".
- **Reply.** A reply through `tools/taylor-reply.sh` came back as a notification with his exact words. Memory held both lines.
- **Free will.** It gave 1-2 own moments per 4 min, rewrote memory and self.json, and kept plain says out of notifications.
- **Page takes over.**
  - The page claim was granted in 16-20 ms with the handoff, and the runner left (why: page).
  - The page read the same memory, and its epoch writes were accepted.
  - No runner calls and no respawn happened while the page beat.
- **Page closes.** The runner was back in about 16 s and its first brain call carried the page's marker.
- No epochs overlapped, and runner.log held no words.

**v2 and v2b: run twice and fork.**
- kill -9 mid-stream never gave 2 runners. A new runner held after 14.4 s, epoch 2 to 3 (but see should-fix 1).
- **Two pages.** B preempts after 3 s. A's write gets 409 lease, A's chat 423 and A's beat 409. A write with no epoch while held gets 409, a stale baseRev 409, and a wrong runner token 403.
- A second serve.py exits 1 at the lock, with its tokens and port untouched.
- SIGKILL of serve.py made the runner leave in 202 ms.
- **Stale lock.** A stale serve.lock restarts cleanly and the epoch rises. Old-epoch memory writes get 409 and chat 423. One runner remains, and it answers.
- An extra runner with the right token is refused ('not granted') while a runner or a page holds.
- FAIL: churn while setup isn't done (must-fix 3).

**v7: two visible Chromium pages.** 2 grants in 30 s, no ping-pong, no runner, no overlap.

### Owner switches (v3, 23 PASS; sense scale 0.02)

- **Defaults.** termux-sensor and the battery are read. Location, camera, mic and clipboard never are.
- **Senses.** Motion, light and near off gives no termux-sensor at all. Light and near off reads the accelerometer only. Location on and off works, and no coordinates are in the data files.
- **Eyes and ears off at pickup.** No camera, no mic.
- **Paused.** The runner leaves, nobody holds him, and there are no calls, notifications or sensor reads. Awake again answers the waiting reply.
- **Safety.**
  - Hands are capped at 6 buzzes, then 429.
  - In quiet hours the torch gets 423 and his own text 423, while his reply gets 200.
  - The Safety master off lifts both; back on, they are refused again. Hands off gives 423.
- **Spend cap.** At a 0.0001 cap no runner call reaches the brain. In my 38 s window no own call happened, so the house note didn't fire; that is a timing gap in my test, not a bug. `closed.e2e` passes for the note, and for the owner's reply still being answered past the cap.

### Kid guard (v4, 16 PASS; v4e, FAIL)

- With the fixtures, speak-closed, notify reply, text and say all return 451, with nothing in calls.jsonl and the kid window set.
- A reply stream that crosses the line is cut, with no notification and nothing in memory.
- A reply from the owner with the fixture returns 451, with no call and nothing in the inbox.
- Leak: must-fix 1.

### Key

- In the new files, the key appears only as `api.venice_key()` used as a bool (`alive/supervisor.py:100`) and the setup.py instruction text.
- Every stub `calls.jsonl`, the test data, runner.log and the e2e logs show no `dummy`, `VENICE_API_KEY`, `venice_key`, `Bearer` or `sk-` key text. The only hits are my own check labels.
- `alive3/live/venice_key.txt` is absent.
- No live Venice calls were made (0.00 USD, logged in SPEND.txt).

### Permissions page (v6, 15 PASS)

Rendered with playwright and chromium at deviceScaleFactor 1, 412 px wide.

**Termux:API present.** Commands, app, node and curl show granted. Sensors and notify show missing, with a reason. The runner row shows missing ("no Venice key").

**Termux:API missing.**
- Commands, app, notify, wakelock and battery show missing.
- The fix `pkg install termux-api` has a Copy button.

**Both renders.**
- Off-by-default rows are off.
- Owner-confirm rows show missing until "I did this" is tapped.
- Nothing overflows sideways.

The states are right, but the text can't be read (must-fix 4). Screenshots:
- `verify/perm_present_top.png`
- `verify/perm_present_full.png`
- `verify/perm_missing_top.png`
- `verify/perm_missing_full.png`

### Battery (v5, real time, defaults, closed, phone still)

**termux-sensor** bursts came at 0, 45, 90, 135, then 315 s, settling to one every 180 s when still:

| State | Bursts an hour |
|---|---|
| Still | about 20 |
| Quiet hours | 12 |
| Page visible | 40 |
| Carried | about 360 |

**termux-battery-status** is read from three sources:

| Source | Reads an hour |
|---|---|
| Senses thread (every 120 s) | 30 |
| `background()` push | 12 |
| Runner `/api/phone` poll | up to 12, partly cached |
| Total | about 42-54 |

Location, camera and mic make 0 calls at defaults. **Total:** about 62-74 Termux:API calls an hour when still. Senses off removes the sensor bursts, but battery and heat off do not stop the battery reads (must-fix 2).

### Boot and setup.py

- `setup.py --check` works on a fake Termux PREFIX.
- `setup.py --boot` run twice in a fake HOME is idempotent:
  - it writes `~/.termux/boot/taylor` and `~/.termux/taylor-watchdog.sh` at 0700, with `@APPDIR@` filled in;
  - the second run rewrites the same bytes;
  - there are no pkg calls;
  - `termux-job-scheduler` gets the same arguments each time (`--period-ms 900000 --persisted true`, no `--job-id`, see should-fix 3).
- The boot script has the Termux shebang, takes the wake lock first and rotates the log at 1 MB.
- The watchdog curls `/api/boot` and starts serve.py with nohup when it doesn't answer.

Evidence: `verify/fakehome2`, `verify/fakebin`.
