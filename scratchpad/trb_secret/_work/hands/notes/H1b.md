# H1b: the hands mount in serve.py, one gate, the fences, headers, forget and papers, the wires (10 Dec, wave w1b)

Built in `HB/lanes/H1b/app` from `W` (after H3, H4, H1a). Scope is PLAN_slice1 H1b as amended by PLAN_CHANGES and
RECONCILE (which wins): one lookup `ALIVE.route(...) or HANDS.route(...)`, one gate in RECONCILE §2 order, the prefix
fences with `FENCE_EXEMPT`, the narrow hands ctx, CSP by path, Forget everything per DECISIONS CO.

## Files (all owned: `HB/lanes/H1b/own.txt`)

Changed: `serve.py`, `alive/__init__.py`, `alive/lease.py`, `alive/phonehands.py`.
Added: `tests/unit/hands/test_mount.py` (17), `tests/unit/hands/test_headers.py` (4), `tests/unit/hands/test_wires.py`
(11), `tests/unit/hands/test_forget_papers.py` (6). H0's `tests/unit/hands/run.sh` runs them by glob.

## serve.py, by name

- **Fences.** `FENCED_PREFIXES` (`/api/screen`, `/api/style`, `/api/addons`, `/api/phoneset`, `/api/meter`), matched by
  path segment; `FENCE_EXEMPT` (`/api/screen/close`, `/api/style/owner`, `/api/addons/owner`, `/api/phoneset/owner`)
  skips both the stale and the lease fence; `fence_prefixed(path)`. `do_POST`: the stale check runs for `FENCED` or
  prefixed paths, the lease check for those plus `/api/fetch` and any route with `fenced`, never for an exempt path.
- **One lookup, one gate.** `Handler._route(method, path)` = `ALIVE.route(...) or HANDS.route(...)`. `do_POST` looks
  the route up first and answers 413 from `Content-Length` against the route's `max` before reading the body, then
  stale, lease, then `Handler._call`. `_call` = `_gate` (pair 403 `{error:'pair'}`, switches 423
  `{error:'off', switch}` read `=== 'on'`, awake 423 `{error:'paused'}` then 451 `{error:'stepped away', kid:true,
  until}`, pageMind) → raw body or JSON (400 `bad json` / `expected an object`) → `_gate_after` (writeToken 403
  `{error:'token'}` unless `HANDS.screen.take_token(path, obj, headers)`; safetyOff 423 `{error:'safety', item}`) →
  `_alive`. `_page_mind(lease)`: `X-Taylor-Mind` equals the lease epoch, kind `page`, holder `page`, visible; on
  `/api/screen/open` a miss is 200 `{refused:true, fact:{key:'cant_start', fills:{why:'background'}}}`, on step routes
  the lease's own answer. `do_GET`: `_route`, then the pair check 403. The old hardcoded `/api/pair` branches and
  `_alive(route, obj)` in `do_POST` are gone; `/api/pair` is a HANDS route now.
- **The hands ctx.** `_pair_init` replaced by `_hands_init()`: a `SimpleNamespace` with the house and Safety readers,
  KidGuard (`kid_hit`, `kid_tokens`, `kid_marks`, `kid_check`, `kid_join`, `kid_stop`, `kid_block_url`,
  `kid_block_host`, `kid_host_blocked`, `kid_on_stop`), the data helpers, Termux path and env, `battery` (None unless
  battery reading is allowed), the lease (`lease_state`, `lease_check`, `lease_on_leave`), `spend_gate`,
  `spend_settle`, `torch_off_if_lit`, `media_stop`, `fetch_text`, `wrist`, `owner_ok`, `will_on`, `paused`, and
  late-bound `diary` / `broadcast`. No `venice_key`, `venice_post`, `transcribe`, `ALIVE`, `set_house`.
  `HANDS = _hands_init()`; `PAIR = HANDS.pair` kept (H1a's tests patch `m.PAIR`). `main()`: `HANDS.start()`,
  `atexit.register(HANDS.stop)`, `HANDS.stop()` in the `finally`.
- **House changes.** `_house_changed(old, new)`: on hands on → off or mind → paused, `ALIVE.phonehands.torch_off_if_lit()`
  and `media_stop_if_spoke()`; then `HANDS.house_changed(old, new)`; failures print the type name only. Called from
  `set_house` (after save, before broadcast), `setup`, and `papers_restore`.
- **Forget** (DECISIONS CO, memories only): both scopes remove `data/hands/record.jsonl`; scope `all` also
  `data/screen_history.jsonl`. `data/style`, `data/addons`, `data/owner`, `data/phone` and the house stay.
- **Set aside / resume.** `SET_ASIDE_HANDS_FILES` (`hands/record.jsonl`, `screen_history.jsonl`), `SET_ASIDE_DIRS`
  (`style`, `addons`); `set_aside_era` moves them with the rest (`_aside_dir_files(folder)` walks the folders, makes
  parent dirs) and clears the source folders with `_hands_clear`; resume and put-back bring them back.
- **Papers.** `papers_bundle` gains `hands: hands_papers()` = `{roots, files:{rel:text}, skipped}` (UTF-8 text only,
  names by `_PAPERS_HANDS_NAME`, `PAPERS_HANDS_MAX` 16 MB). `papers_restore` → `hands_restore(part)`: names checked,
  `.jsonl` lines with a KidGuard hit dropped, `.json` scrubbed with `kid_scrub`, other files dropped whole on a hit;
  only the listed roots are replaced; old papers without `hands` leave them alone. The restore diary line carries
  `hands: {files, dropped}`.
- **Headers.** `static_path(path)`; `blocked_static` also blocks `.map` under `/vendor/quickjs/`. `SPACE_CSP`,
  `ADDON_CSP`, `ADDON_PERMISSIONS`, `APP_CSP` (report-only, `report-uri /api/csp-report`), `CROSS_READ`,
  `path_headers(path)`; `Handler.end_headers` adds them after COOP/COEP. `csp_report(body)` (`CSP_SEEN`,
  `CSP_NOTE_MS` 10 min): 204, one diary line `{kind:'csp', directive, blocked, more}` per directive and blocked origin
  per 10 minutes, 400 on junk; route `POST /api/csp-report`, unfenced.
- **KidGuard.** `KID_WHERE` gains `screen`, `addon`. `KID_HOOKS` / `kid_on_stop(fn)`: `kid_stop` calls each
  `fn(where, until)` after its broadcast. `kid_host_blocked(host)` (host and parent domains) and `kid_block_host(host)`
  in `data/kid_blocked_hosts.json`, never trimmed.
- **Fetch.** `page_text(raw, ctype, charset)` split out of `_fetch_page` (which uses it). `fetch_text(url, limit,
  where='addon')` (`FETCH_TEXT_MAX` 2 MB): refused `limit`, `link`, `away`, `blocked`, `kid`, `private`,
  `private address`, `failed`, else `{url, title, text, bytes, cut}`. A KidGuard hit on the final URL, title or whole
  text blocks both URLs and calls `kid_stop(where)`. No find record.
- `BUILD_ID` stays `'alive3-a'`; see Left open.

## alive/

- `alive/__init__.py`: docstring lists the real route options (fenced, max, pair, switches, awake, pageMind,
  writeToken, safetyOff, raw) and says the gate lives in `serve.py`.
- `alive/lease.py`: `Lease.on_leave(fn)`; `fn({'id', 'epoch', 'why'})` with `why` `release`, `expired` or `grant`
  whenever a page stops holding him. `_held()` (thread-local depth) makes the callbacks run after the outermost hold
  of the lock ends; `_page_left`, `_fire_left`. `state`, `claim`, `beat`, `release` use `_held`.
- `alive/phonehands.py`: `lit` and `spoke_at` marks; `torch_off_if_lit()` (cancels the timer, turns off only a torch
  his hands lit) and `media_stop_if_spoke()` (stops the player only if he spoke within `SPOKE_STOP_MS`, 2 min).

## Tests

- `test_mount.py` (17, 1 skipped until H2 writes `js/store.js`): every plan route mounted as a probe; switch off,
  pair, slice-2 404, paused and stepped-away, pageMind, writeToken, safetyOff, 413 from `max` over a raw socket,
  stale and lease fences under the prefixes with the exempt paths, alive fencing unchanged, the lists equal the
  harness's, BUILD_ID parity with `js/config.js`, one lookup, the ctx can't reach the key, an AST scan of `hands/`
  for venice / `__globals__` / ALIVE / `import serve`.
- `test_headers.py` (4): `path_headers` and `blocked_static`, the headers on the wire, csp-report counting and refusal.
- `test_wires.py` (11): `fetch_text`, site blocks never trimmed, kid hooks, lease leaves and listener outside the
  lock, house-change hooks from `set_house`, `setup` and Wrist posts (a failing hook tolerated), torch and media only
  his.
- `test_forget_papers.py` (6): papers carry and restore (KidGuard drop), old papers, Forget person and all,
  set aside, resume and put back.
- Existing suites rerun in the lane: alive (settings, glance, quiet, lease, supervisor, spend, notify, reply, senses,
  hands, perms) and hands (caps, house_hands, motor, pair, skeleton) all OK. Full `sh tests/run.sh`: see the end.
- Mutations on a scratch copy of the lane (deleted after), each caught by its file: `fence_prefixed` without the
  exempt check (test_mount, 2 fail), `_gate` without the pair check (test_mount, 2), `kid_stop` without the hooks
  (test_wires, 1), Forget everything keeping `screen_history.jsonl` (test_forget_papers, 1), `path_headers`
  returning nothing (test_headers, 2).

## Requests applied

- `HB/requests/serve.py.md` item 2 (`owner_ok`): already in by H1a; the hands ctx gets the same `owner_ok`.

## Requests filed

- `HB/requests/js__config.js.md` (H2 and lead): flip `BUILD_ID` to `'hands1-a'` in `js/config.js`, `serve.py` and the
  `^alive3-` check in `tests/unit/alive/test_settings.py` in one step.
- `HB/requests/hands__screen.py.md` (H12): `take_token(path, obj, headers)`, `ctx.lease_on_leave`, `ctx.kid_on_stop`,
  `Screen.house_changed`, `ctx.fetch_text`, `ctx.wrist`.
- `HB/requests/tests__unit__life__test_server.py.md` (lead, before or with the H5 merge): `Srv.req` sends identity and
  build headers on prefixed paths too, else H5's `/api/meter/owner-input` tests get 409 `stale`.
- Status added to `HB/requests/serve.py.md` and `HB/requests/alive__phonehands.py.md`: `kind=` on `spend.gate`
  (`Handler._proxy`) and `kind='speech'` (phonehands `speak`) NOT applied; the lane's pre-H5 `spend.gate` takes no
  `kind`. Left for H24 or the lead after the H5 merge.

## Left open

- `BUILD_ID` flip (request above).
- `kind=` items (above).
- The writeToken check runs after the JSON parse (the token is in the body); RECONCILE lists writeToken before
  "raw or JSON". Same refusals, same order of answers for a well-formed body.
- `fetch_text` has no robots check (RECONCILE's list doesn't name one; `_fetch_page` has none).
- Papers and set-aside carry only names matching `_PAPERS_HANDS_NAME` (H6/H7 file names must fit it: up to six
  segments of `[A-Za-z0-9._-]`).
- `test_mount.py`'s `js/store.js` list check is skipped until H2 adds the file.
- The app CSP is report-only; reports land in the diary as `csp` lines. Making it enforcing is a later step.

## Suite (in the lane, `TAYLOR_LIVE2=HB/lanes/H1b/live2`, load 7-9 on 4 cores)

`sh tests/run.sh` (log `HB/lanes/H1b/live2/full1.log`): every unit block green (mind with the RIGHT NOW golden and
brackets, life incl. `test_server.py`, alive, alive part A, hands incl. owner routes and runners and the four new
files, body, look). First e2e block 68/69: `A4.e2e` "forget (about them) ... < 500 ms" took 555 ms, the same
load-timing miss H1a recorded (547-698 ms at load 9-12). `set -e` then stopped the script, so the rest ran by hand
(log `HB/lanes/H1b/live2/rest.log`): `A4.e2e.mjs` alone three times, 7/7 each; e2e part A (handoff, closed, senses,
perms) 8/8; no `tests/e2e/hands_*.e2e.mjs` exist yet. H1b's only change on the person-forget path is one
`remove_file` of `data/hands/record.jsonl`. Rerun A4 on a quiet machine at the gate (H1a's should-fix for H28 stands).
`python3 HB/tools/lane.py merge H1b` (dry run): no problems. LIVE checksums unchanged (`sha256sum -c` exit 0).

## Verifier notes (round 1, 10 Dec 05:05-05:45 UTC: pass, merged 05:45:31, lane dropped)

Checked: the diff of the four owned files against `W`, the four new test files, the plan's H1b row, PLAN_CHANGES M4,
M5, M8, S9, S16 and RECONCILE §2-§4. Mutations on a throwaway copy (deleted after), 21 in all, each caught except two:
the awake check, `=== 'on'` read as truthy, pageMind without `visible`, the 451 kid check, safetyOff, the route `max`,
`_page_left` on grant, `fetch_text` checking only `text[:12000]`, the KidGuard filter in `hands_restore`, CORS on
`/data/`, the `set_house` hook, the torch `lit` flag, the 2-minute media rule, host blocks trimmed, Forget (person)
keeping the record, set-aside without the folders, papers without `hands`, the csp throttle, the kid hooks. Not caught:
`_house_changed` removed from `papers_restore` (no test covers it; first item below), and the `FENCE_EXEMPT` guard on
the lease check (an equivalent mutant today: `fence_prefixed` already leaves the exempt paths out). Full
`sh tests/run.sh` in the lane at load 5-11: every unit block green (RIGHT NOW golden 12 hashes, owner routes, runners
check); first e2e block 68/69, the fail being `people.e2e` "cut off, Free will off ..." (the 500 ms `waitForFunction`).
That test failed and passed in both the lane and `W` when run alone, back to back, at load 14-16, so it is the known
load flake. e2e part A 8/8 by hand. No `hands_*.e2e.mjs` yet. Dry-run merge: no problems. LIVE `sha256sum -c` exit 0.

Should-fix (for H28, or the next owner of the file named):
- `papers_restore` → `_house_changed(before, house)` has no test. Add one to `test_wires.py TestHouseChanged`: with
  hands and screen on, restore papers and check `HANDS.house_changed` saw `on → off` (and a torch he lit goes off).
- Gate order: `writeToken` and `safetyOff` run after the JSON parse (`_gate_after`). RECONCILE puts them before.
  The only visible difference: a malformed body gets 400 before the 403 `token` or 423 `safety`. Either keep it and
  record it in RECONCILE, or move `safetyOff` into `_gate`.
- H19: `fetch_text` already calls `kid_block_url` and `kid_stop(where)` on a hit. H19 should add only
  `kid_block_host`. A second `kid_stop` would write two `kid_block` lines and broadcasts, and call the hooks twice.
- `Lease.release` after an expiry (same epoch, not released) queues a `release` leave after the `expired` one already
  fired, so a listener can hear the same page leave twice. H12's close from `on_leave` must be idempotent, or
  `release` should skip the append when `holder` is already None.
- `setup()`: `before = house` is the same object as `house` when the body has no `house` part. Harmless today (the
  switches don't change), but a copy would be safer.
- `test_mount` could pin the lease's `FENCE_EXEMPT` guard on its own: register `/api/screen/close` with
  `fenced: True` and check a stale epoch still closes.
- Open items carried from the builder: the `BUILD_ID` flip (request `js__config.js.md`, with H2), the
  `test_server.py Srv.req` headers request (before or with H5), no robots check in `fetch_text`, and hands file names
  outside `_PAPERS_HANDS_NAME` are neither papered nor moved with an era (H6/H7 names must fit it).
- `people.e2e` "cut off, Free will off": its 500 ms waits fail under load in `W` too (lead or H28; H1a and H5 noted
  it as well).
