# Reconcile: hands slice 1 on top of alive3

Binding on every builder. Where this file and `PLAN_slice1.md` or `PLAN_CHANGES.md` differ, this file wins. Every
finding below was checked against `LIVE` (`/home/user/kyoko-agent/taylor/live`, read only) on 9 Dec. Places are named
by function, not by line. `S`, `HB`, `W` and `LIVE` mean what they mean in the plan.

---

## 1. Base

**Base = `LIVE` as it is now: alive3 + a3fix, `BUILD_ID 'alive3-a'`.** Why:
- The body build is in: `js/bodies/presence.js` exists and `js/look.js` holds `class Look` (the plan's §1 test).
- alive3 is in: the `alive/` package (`lease, spend, supervisor, notify, senses, phonehands, perms`), the runner and
  the Wrist. DECISIONS DL says so.
- `LIVE` still matches `HB/notes/LIVE_sha_before.txt`: `sha256sum -c --quiet` run in `LIVE` exits 0 over 281
  files. The list covers no `data/` or `vendor/` file.

So the plan's "otherwise `S/body2d/app`" branch is void. So is the alive3 paragraph of §1: alive3 is not a build
running beside this one, it is the base. §11's "Base differences" and "alive3" bullets are void too. §11 now reads:
"The base is LIVE (body build and alive3 both in); H29 merges only if LIVE changed after H0."

**H0's copy** (replaces "Copy the base" and "Cut the vendor link"):
```
mkdir -p $HB/work/app $HB/base/app
tar cf - --exclude=live/vendor --exclude=live/data --exclude='*/__pycache__' --exclude=live/venice_key.txt \
  --exclude=node_modules -C /home/user/kyoko-agent/taylor live | tar xf - -C $HB/work/app --strip-components=1
```
The same into `$HB/base/app`. The excludes go before `-C`. Then, in each copy:
- `mkdir data`, left empty.
- Make `vendor/` a real folder holding `fonts/`, `quickjs/` and four read-only symlinks: `asr`, `kokoro`,
  `mediapipe` and `voice`, each to `LIVE/vendor/<name>`. `LIVE/vendor` is a real folder, so nothing is cut;
  `LIVE/vendor` is never copied.
- Check that `find W -type l` lists exactly those four links.
- Run `sha256sum -c --quiet $HB/notes/LIVE_sha_before.txt` inside `W` and inside `HB/base/app`. Both exit 0 before
  any edit. Record the result in `HB/notes/H0.md`.

No `venice_key.txt` is in `W`. The baseline runs without one (see §4, known baseline failure).

**BUILD_ID** goes from `'alive3-a'` to `'hands1-a'` in `serve.py` and `js/config.js` (H1b, H2). This is unchanged
from the plan.

**H29.** At install time, run `sha256sum -c --quiet HB/notes/LIVE_sha_before.txt` in `LIVE`.
- Exit 0: `LIVE` equals `HB/base/app`, so the three-way merge is the identity. Install is a plain copy of the files
  `W` changed or added (code only; `data/` untouched; `vendor/fonts` and `vendor/quickjs` added as new folders).
- Otherwise: run the plan's §9 step 3 merge, exactly as written.

---

## 2. Shared names: one rule each

| Name / key | alive3 meaning (LIVE today) | Slice 1 meaning (plan) | The one rule |
|---|---|---|---|
| `switches.hands` | His moves on their phone (buzz, torch, show, share, voice when closed). Default `'off'`; read with each move's `phoneAllowed` tick | The master for everything his hands do in slice 1 | **One switch, the master for all his hands**: alive3's moves on their phone, the phone-setting ticks, his own phone, the Closet and the workshop. Off stops all of them at once. |
| `switches.phone` | none | "Phone settings" switch | **Dropped.** Phone settings are four ticks in `house.hands.phoneAllowed` (next row). Nothing reads or writes `switches.phone`; `sw_phone_*` lines are renamed (bracket row). |
| `switches.screen`, `.style`, `.addons` | none | His screen, His style, Add-ons | New, default `'off'`, missing = off, read with `=== 'on'`. Each also needs `switches.hands === 'on'`. `HANDS_SWITCHES = ('hands','screen','style','addons')`, the same in `serve.py`, `main.js` and `self.js`. |
| `house.hands` | `{phoneAllowed: {buzz, torch, show, share, speak, ttsFallback}}`, all False; `_patch_hands` refuses every other key | The block in plan §3.1 | **One block.** `default_hands()` returns `phoneAllowed` (ten ticks, all False) plus the plan's keys and defaults: `sight 'words'`, `caps` (six nulls), `spendPerHourCents 60`, `spendPerDayCents 300`, `balanceFloorCents 200`, `addonsGoLive 'now'`, `putBackOnEnd false`, `topTint 'on'`. H1a **extends** `_patch_hands` (ranges from §3.1), never replaces it. |
| `phoneAllowed` ticks | `HAND_MOVES = ('buzz','torch','show','share','speak','ttsFallback')` | `{wallpaper, lockScreen, brightness, volume}` | **Both sets, in one dict.** `HAND_MOVES` stays byte-equal. New `PHONESET_TICKS = ('wallpaper','lockScreen','brightness','volume')`. `PHONE_TICKS = HAND_MOVES + PHONESET_TICKS` drives validation and defaults. `alive/phonehands.py MOVES` is untouched. |
| `ROUTES` | `(method, path, 'method_name', opts)`; `House` binds `getattr(obj, fn)`; `fn(handler, arg)` → `(code, obj)`, where `arg` is the query dict (GET), the parsed object (POST) or bytes (`raw`) | `(method, path, fn, opts)`, `fn(req)` | **alive's shape for hands too.** `hands/<mod>.py ROUTES` hold the method name; `fn(h, arg)` returns `(code, obj)`. The owner flag is not passed in: the gate has already checked `pair`, and a module that needs it calls `ctx.owner_ok(h)`. |
| route opts | Only `fenced` and `raw` are implemented. The docstring names `token` and `max`, which do nothing. | `pair, switches, safetyOff, max`, plus write tokens | **One option set for every route:** `fenced, raw, pair, switches, awake, pageMind, safetyOff, max, writeToken`. `token` is never used, because alive3's docstring meant something else by it; fix the docstring. Alive routes keep their current opts and behave exactly as today. |
| dispatch | `ALIVE.route(method, path)`, then `Handler._alive(route, arg)` | `hands.dispatch(handler, method)` | **One lookup, one gate**, in `serve.py`: `route = ALIVE.route(...) or HANDS.route(...)`. `hands/__init__.py` mirrors `alive/__init__.py` (`MODULES`, `init(ctx)` → per-serve object, `route`, `start`, `stop`) and has **no** `dispatch`. Gate order for POST: `_local_only` → `max` (from Content-Length, before `_body()`) → stale fence → lease → `pair` (403 `{error:'pair'}`) → `switches` (423 `{error:'off', switch}`) → `awake` (423 `{error:'paused'}` while `switches.mind === 'paused'`, then 451 `{error:'stepped away', kid:true, until}` while `kid_state()` holds) → `pageMind` → `writeToken` → `safetyOff` → `raw` call, or JSON parse then call. GET runs `_local_only` → `pair` → call. |
| the hands `ctx` | `serve._alive_init()` builds one `SimpleNamespace`, which includes `venice_key`, `venice_post` and `transcribe`; `House.api` keeps it all | A narrow context | **A separate namespace, built after `ALIVE`.** It copies serve's members by name (same names and signatures as alive's api, e.g. `load_house()`, `safety_on(h, key)`, `breaker_cap(h)`, `quiet_now(house, now)`), **minus** `venice_key`, `venice_post`, `transcribe`, `alive` and the `ALIVE` object. It **adds** narrow callables: `lease_state`, `lease_check`, `spend_gate`, `spend_settle`, `torch_off_if_lit`, `media_stop`, `kid_tokens`, `kid_marks` (= `_k_marks`), `kid_check`, `kid_join`, `KID_JOIN`, `kid_block_url`, `kid_block_host`, `kid_host_blocked`, `fetch_text`, `wrist`, `owner_ok`, `will_on`, `paused`. It has no `set_house`: hands modules never write the owner's house. `broadcast` and `diary` are late-bound lambdas over serve's globals, so tests can patch them; `kit.py` also patches `HANDS.ctx.broadcast`. No module-level state in `hands/`. |
| stale and lease fences | `FENCED` is an exact tuple. Lease check runs when `path in FENCED or path == '/api/fetch' or route fenced`. `js/store.js FENCED_PATHS` and `isFenced` are exact. The harness has `FENCED` and `LEASE_FENCED`, both exact | `FENCED_PREFIXES`, `FENCE_EXEMPT = ('/api/screen/close',)` | **Prefixes added beside the exact lists.** `FENCED_PREFIXES = ('/api/screen','/api/style','/api/addons','/api/phoneset','/api/meter')`, matched by segment (`path == p or path.startswith(p + '/')`). `FENCE_EXEMPT = ('/api/screen/close','/api/style/owner','/api/addons/owner','/api/phoneset/owner')`: Stop and the owner's routes work from any tab, and they skip both fences. Prefixed paths are stale-fenced **and** lease-fenced. `/api/csp-report` is under no prefix. `serve.py`, `js/store.js` (H2) and `harness.mjs` (H1a) carry the same three lists, and `test_mount.py` fails if they differ. Every alive route keeps exactly today's fencing; `/api/phone/clip` is not caught by `/api/phoneset`. |
| the lease and `pageMind` | `data/mind.json` `{holder, kind, id, epoch, beatAt, visible, ...}`; `Lease.check(headers, path)`; `X-Taylor-Mind` epoch; expiry 15 s | "the page in front" | **`pageMind`** = the request's `X-Taylor-Mind` epoch equals the lease's, the lease kind is `'page'`, and `visible` is true. `/api/screen/open` without it answers 200 `{refused, fact:{key:'cant_start', fills:{why:'background'}}}`; the step routes answer `Lease.answer(path)`. The runner can never open a session: it has no cookie and its kind is `runner`. |
| owner pairing | `set_house(patch, by, confirm)` raises `ConfirmNeeded` (400 `confirm needed`) on any `safety_loosens` | 403 `pair` on any loosening; `confirm` ignored | **Both, in this order:** an unpaired loosening → `PairNeeded`, 403 `{error:'pair', loosens}`. A paired Safety loosening without `confirm:'safety'` → today's 400 `ConfirmNeeded`. Signature `set_house(patch, by='owner', confirm=None, owner=False)`. The diary line keeps `confirmed` and adds `owner`. |
| direction rule | `safety_loosens(old, new)` (master, items, `breakerLimit`). REVIEW S16 asked that alive3's keys join slice 1's rule | `hands_loosens(old, new)` | **One `house_loosens(old, new)`** = `safety_loosens`, plus: any of `hands`, `screen`, `style`, `addons` on; any of the ten `phoneAllowed` ticks on; `closed.capUsd` raised, `closed.closedTextsPerDay` raised, `closed.closedTextGapMin` lowered; `senses` `place`, `camClosed`, `micClosed`, `clipboard` or `fit` on; a `hands.caps` number or ceiling raised (effective), the floor lowered, `addonsGoLive` ask → now, `putBackOnEnd` on → off. Unholding his style is checked by `/api/style/owner` (pair). **Not covered**, so the unpaired first setup keeps working: `notifications`, `closed.life`, `closed.texts`, `awake`, `privacy`, `quietHours`, and the eyes, ears, voice, mind and will switches. |
| Settings group | `#handsGroup` (h2 "His hands on your phone"), `#swHands` (`sw('hands')` through `setHouse`), `#handRows` (`HAND_ROWS`) | `#his-hands` group with five switch rows | **Keep LIVE's group and ids.** Retitle the h2 to **"His hands"**. Sub-block "On your phone": `#swHands`, then `#handRows` (the six `HAND_ROWS`, then four `PHONESET_ROWS`), then `#his-phone` (wallpaper file, brightness level, Put it all back, Put back on end). Sub-block "On his own phone": `#swScreen`, `#swStyle`, `#swAddons` (LIVE's camelCase), then `#his-style`, `#his-addons`, `#his-caps`. `#his-pair` sits at the top of the group. There is no `#his-hands` element. `#his-*` ids stay for his own pages, cards and containers. |
| Safety item names | `SAFETY_ITEMS = (privacy, honesty, breaker, handsLimits)`; reserved `(approval, money, moneyCap, addons, apps)`. `battery` is a sense and a Permissions row; `captions` is a page setting (`DEFAULTS.captions`, `SERVER_SETTINGS`) | `refusalStop, battery, phoneLimits, captions, addons` | `SAFETY_ITEMS = ('privacy','honesty','breaker','handsLimits','refusalStop','batteryStop','phoneLimits','captionFloor','addons')`. `battery` becomes **`batteryStop`** ("Battery and heat stop"); `captions` becomes **`captionFloor`** ("Readable captions"). `handsLimits` (their phone, alive3) and `phoneLimits` (phone settings) both stay, with phrases in the same two templates (REVIEW S30). `addons` changes from reserved to `exists: true` **in place** and leaves `SAFETY_RESERVED`. |
| bracket keys | `HOUSE_LINES` / `HOUSE_WORDS` `'house.hands_on/off'` ("...your hands on their phone on/off"); `house.rules` when `phoneAllowed` changes | `sw_hands_*`, `sw_screen_*`, `sw_style_*`, `sw_addons_*`, `sw_phone_*` in `js/hands_words.js` | **One bracket per flip.** Keep the event names `house.hands_on/off` (`tests/unit/mind/safety.test.mjs` lists them). Reword the two lines to cover both phones: on: `[They switched your hands on.]`; off: `[They switched your hands off: nothing on their phone, and your own phone, closet and workshop are gone for now.]`. Drop `sw_hands_*` from `hands_words.js`. New events `house.screen_*`, `house.style_*`, `house.addons_*` take their lines from `hands_words.js` (`sw_screen_*`, `sw_style_*`, `sw_addons_*`). The four phone-setting ticks emit `house.phoneset` `{added, removed}` with lines `phoneset_on` / `phoneset_off` (renamed from `sw_phone_*`). alive3's six ticks keep `house.rules`. |
| `TAG_NAMES`, wiretag | `const TAG_NAMES` (not exported) in `mind.js`; `js/wiretag.js` renames `<think>` ↔ `<mind>` on the wire only (`BRAIN.wireTag`) | H3 exports it; `hands.js` gets it through its constructor | **Stays private.** H20 adds `type` to it. `hands.js` never parses tags: `mind.js` parses the reply and hands over the `<do>` body, the `<type>` text and the `<wait>` value. Screen-turn text goes out through `Mind._request`, so `wireOut` applies; `<type>` passes the wire untouched (an H20 test). |
| `ACTIONS` / moves | `ACTIONS` includes `dress, buzz, torch, show, share`; JS `HAND_MOVES = ['buzz','torch','show','share']` | `phone`, `done`, `close`; `SCREEN_MOVES` | `ACTIONS` gains only `phone` and `done`. `close` is an alias, accepted only by `hands.parseMove`. `SCREEN_MOVES` lives in `js/hands.js`. The move name stays **"look closer"** (design §3); its mode key is `'closer'`. |
| `<wait>` | Seconds until his next own moment, 30-3600 (`_setWait`) | How long he stays on a screen | **On a screen turn, `<wait>` is the dwell before his move, 0-180 s**, read by `hands.js`. On a screen turn `mind.js` never calls `_setWait` and never reschedules spont. `rtFixed`'s wait line stays word for word. |
| Governor stream | `'phone'` = the phone's senses (motion, light ...) | `setFocus(['phone'])` | New stream **`'screen'`**; a session calls `setFocus(['screen'])`. `life.js ACTIVITIES` gains `'phone'` (no clash there). |
| claim keys | `SCREEN` and `TAP/SWIPE/TYPE` = **their** phone, always dropped when unbacked (`HANDS_KEYS`) | `SCREEN` = his own phone | **New keys `OWNSCREEN`, `STYLE`, `PHONESET`**; `SCREEN` keeps alive3's meaning (H22 row). |
| meter / spend | `alive/spend.py`: prices from `js/brains.js`, `StreamMeter`, local-midnight day; runner-only closed cap; owner pass by `X-Taylor-Input` inbox id; `_proxy` already adds `stream_options.include_usage` | `hands/meter.py`, `prices.json`, `X-Taylor-Lane` | **One meter: `alive/spend.py`** (H5 row). No `hands/meter.py`, no `prices.json`, no `X-Taylor-Lane`. |
| `quiet_now` | Built: `serve.quiet_now(house=None, now=None)`, `tests/unit/alive/fixtures/quiet_vectors.json`, `test_quiet.py`, `quiet.test.mjs` | H1a writes it | **Reuse as built.** |
| `battery()` | Already returns `temperature`; `_batt_allowed()` gates the senses push | "add temperature" | **No change to `battery()`.** `ctx.battery()` returns `None` while `_batt_allowed()` is false (H12 row). |
| KidGuard | `KID_WHERE` lacks `screen` and `addon`; `kid_blocked.json` = page keys, trimmed to 2,000; `_K_TAGS` and `kidguard.js TAGS` already hold `type` | whole-page rule, site blocks | `KID_WHERE` gains `'screen'` and `'addon'` (H1b). Host blocks for add-on fetch go in a **new never-trimmed `data/kid_blocked_hosts.json`** (DECISIONS CO, D7). |
| the Wrist | `WRIST`, one notification id `'taylor-wrist'` with Eyes, Ears and Pause/Wake buttons | a second notification while he's on his phone | Second notification id **`'taylor-screen'`** (group `'taylor'`). Its one button posts `{switches:{screen:'off'}}`. `WRIST.remove()` removes both. |
| owner-input ids | inbox ids from the runner's notify inbox → `X-Taylor-Input` | `/api/meter/owner-input` | Both are valid owner-lane ids (H5 row). |

---

## 3. Per package: only the packages that change

**H0**
- The copy is §1 above. Delete the plan's `rm W/vendor` step: there is no link to cut.
- Skeleton:
  - `hands/__init__.py` in alive's shape (§2 dispatch row);
  - modules `hands/{safety, pair, caps, screen, record, motor, style, addons, addonfetch, phoneset, patterns,
    kidguard}.py`, each with `ROUTES = ()` and `init(ctx)`;
  - no `meter.py`.
- `rightnow_golden.test.mjs` builds `runtimeBlock` in the plan's three houses × host `'page'` and `'runner'` × look
  `null` and set: 12 hashes, all taken from the base.
- `runners.test.mjs`:
  - it parses `tests/run.sh`'s `for t in ...` loop form;
  - it strips comments before matching;
  - its baseline exceptions are exactly `tests/live/smoke_live.mjs` (no runner) and `tests/live/a9_head.mjs` (named
    only in a comment, run by hand).
- `owner_routes.test.mjs`:
  - also scans `runner/*.mjs`;
  - the route list gains `/api/runner/restart`, `/api/permissions/confirm`, `/api/permissions/recheck` and
    `/api/meter/owner-input`.
- `tests/run.sh` layout is §4. The baseline runs with no `venice_key.txt` in `W`.

**H1a** (`serve.py`, then the test files it owns)
- Switches: add `screen`, `style`, `addons` (not `phone`) to `default_house` and to `apply_house_patch`'s switches
  loop.
- `house.hands`:
  - `default_hands()` per §2;
  - `_patch_hands` extended with the §3.1 ranges and `PHONE_TICKS`;
  - `house_changes` emits `hands.<key>` for every non-`phoneAllowed` key it changes (`hands.phoneAllowed.*` as
    today).
- Safety: `SAFETY_ITEMS` and `SAFETY_RESERVED` per §2. `papers_restore` already loops `SAFETY_ITEMS`; add the three
  new switches to its forced `'off'`.
- Direction rule:
  - `house_loosens` and `PairNeeded` per §2; `/api/house` passes `owner=owner_ok(self)`;
  - `setup(body, owner=False)` refuses an unpaired `house_loosens(current, patched)` with 403 and keeps today's
    refusal of `safety`;
  - a test fails if `apply_house_patch` gains a caller beyond `set_house`, `setup`, `papers_restore` and
    `load_house`.
- `hands/caps.py` as planned.
- **Drop** `quiet_now` and its vectors (built). **Drop** "battery: add temperature" (built).
- The Wrist: `'taylor-screen'` per §2 (`WRIST.session(s)`).
- Pairing (replaces the plan's "printed to the Termux window" and "five wrong codes print a new one"):
  - **No code is ever printed unless `sys.stdout.isatty()`.** Boot and the watchdog run
    `python serve.py >> data/boot.log 2>&1`, so a printed code would land in a file.
  - `python serve.py --pair` and `--unpair` are handled in `main()` before `take_data_lock` (a running server holds
    the lock) and touch only `data/owner/` under their own `flock` on `data/owner/.lock`.
  - `--pair` writes `{sha256, expires (now + 30 min), tries: 0}` to `data/owner/pair_code.json` (0600, write a temp
    file then `os.replace`) and prints the six words on its own terminal.
  - At start, with no pairing and a tty, the server does the same.
  - `POST /api/pair` reads `pair_code.json` fresh on each call. A wrong code counts a try; the fifth voids the file
    and answers 403 `{error:'pair', how:'run python serve.py --pair in Termux'}`. With no live code the answer is
    the same.
  - `owner_ok(h)` = `_local_only` and a cookie whose sha256 is in `data/owner/pair.json`, cached by that file's mtime.
  - Test knob `TAYLOR_PAIR_CODE` (six words): at start, the server writes it as the live code. List it in `serve.py`'s
    docstring with the other knobs.
  - `test_pair.py` also asserts `data/boot.log` never holds the code words when stdout is not a tty.
- Test files H1a updates:
  - `tests/unit/alive/kit.py`: `house(patch, confirm='safety')` passes `owner=True`; it patches `HANDS.ctx.broadcast`
    too;
  - `tests/unit/alive/test_glance.py`: its senses `fit` on goes through a paired client;
  - `tests/unit/alive/test_hands.py`: the house shape with ten ticks;
  - `tests/unit/life/test_server.py`: `confirm_off` pairs, and the house-shape and Safety-tuple asserts change;
  - `tests/e2e/safety.e2e.mjs`: the two unpaired 400 `confirm needed` expectations become 403 `pair`; the paired
    paths keep 400;
  - `tests/e2e/people.e2e.mjs`;
  - `tests/live/smoke_safety.mjs`, `smoke_alive2.mjs` (checked with `node --check`, never run live).
- The harness:
  - `startServer` sets `TAYLOR_PAIR_CODE` and **always pairs** (`srv.pairApi()`) before its setup post, unless it is
    called with `pair: false`;
  - it never reads stdout, because the harness spawns with stdio `['ignore','ignore','pipe']`;
  - `FENCED` and `LEASE_FENCED` become prefix-aware with the three §2 lists.

**H1b** (`serve.py`, `alive/__init__.py`, `alive/lease.py`, `alive/phonehands.py`)
- The mount is §2: `HANDS = hands.init(ctx)` after `ALIVE`. `do_GET` and `do_POST` do one lookup and one gate.
  `do_POST`'s lease condition gains the prefix match.
  - `alive/__init__.py`: the docstring lists the real option set.
  - `House` gains nothing else.
- `_house_changed(old, new)` in `serve.py` runs at the end of `set_house`, `setup` and `papers_restore` (the Wrist
  posts through `set_house`). It calls `HANDS.house_changed(old, new)`, which is a stub until H12. When Hands goes off
  or His mind is paused, it also:
  - calls `ctx.torch_off_if_lit()`: `alive/phonehands.py` gains a `lit` flag, set by his `torch on` and cleared by
    `torch_off`, so the owner's own torch is never touched;
  - runs `termux-media-player stop` only if his `speak` played within the last 2 minutes.
- `alive/lease.py` gains `Lease.on_leave(fn)`. Callbacks run outside the lock when the holder stops being a given
  page: a grant to the runner or another page, `release`, or expiry in `state()`. H12 registers on it.
- `kid_stop(where)` gains a hook list; H12 registers "close every session, reason `kidguard`".
- `KID_WHERE` gains `'screen'` and `'addon'`.
- `kid_block_host(host)` and `kid_host_blocked(host)` work on the never-trimmed `data/kid_blocked_hosts.json`.
- `fetch_text(url, limit)` keeps `_fetch_page`'s checks (`kid_state`, `kid_blocked`, `public_host`,
  `PublicRedirects`, `private_block`), adds `kid_host_blocked`, returns the text whole up to `limit`, and **never
  calls `record_find`**.
- **Drop** the "`_proxy` meter hook stub": the gate and settle points exist (H5).
- `forget('all')` (DECISIONS CO, D4: Forget everything clears memories only):
  - it clears `data/hands/record.jsonl` and `data/screen_history.jsonl`, and nothing else of the hands;
  - `data/style/` and `data/addons/` stay;
  - `forget` keeps `house.json` and appearance, as today.

  Papers and set-aside lines stay as planned.
- `test_mount.py` adds:
  - every alive route keeps today's fencing;
  - the three fence lists match;
  - the hands `ctx` holds none of `venice_key`, `venice_post`, `transcribe`, `alive`, `ALIVE`;
  - no file under `hands/` names `venice`, `__globals__`, `ALIVE` or `import serve`.

  This is a source-discipline test: real isolation is impossible in one Python process.

**H2** (`js/main.js`, `index.html`, `js/safety.js`, `js/senses.js`, `js/config.js`, `js/store.js`, `tests/e2e/views.e2e.mjs`)
- `js/store.js`: `FENCED_PREFIXES` and `FENCE_EXEMPT`; `isFenced` matches exact or prefix-by-segment.
- `js/safety.js`:
  - the new keys per §2;
  - `onItems` and the `safetyLine` default regex are built from `SAFETY_KEYS`, not hard-coded;
  - each item gets `needs(house)` (default true), replacing the `handsLimits`/`handsOn` special case in
    `safetyEvents`:

    | Item | needs |
    |---|---|
    | `handsLimits` | `handsOn(h).length > 0` |
    | `refusalStop`, `batteryStop` | Hands and His screen on |
    | `phoneLimits` | Hands on and any `PHONESET_TICKS` tick |
    | `captionFloor` | Hands and His style on |
    | `addons` | Hands and Add-ons on |

  - an item whose `needs` fails appears in no text, so the Hands-off golden holds.
- `js/main.js`:
  - `SW_EVENT`, `serverHouse`'s loop and `setHouse`'s copy-back gain `screen`, `style` and `addons`;
  - `RESTRICT` gains `hands`, `screen`, `style`, `addons: 'off'` and the five new `safety.*` keys `'on'`;
  - `applyLocal` **and** `setHouse` fire `his:switch` for every switch they apply;
  - `setHouse` gets a 403 `pair` branch: show **Pair this page** and revert the row;
  - `SAFETY_NAMES`, `SAFETY_ROW_ID` (`swSafetyRefusalStop`, `swSafetyBatteryStop`, `swSafetyPhoneLimits`,
    `swSafetyCaptionFloor`, `swSafetyAddons`) and `SAFETY_WHY_ON` gain the new keys;
  - `PHONESET_ROWS` go into `#handRows` after `HAND_ROWS`, written like them.
- `index.html`: edit the existing `#handsGroup` per §2. Delete the plan's "the Hands row 'none in this version'"
  step: LIVE has no such row.
- `views.e2e.mjs`: the group's title is `/His hands/`, and `#swHands` is still `aria-checked="false"`.
- `js/senses.js`:
  - `HOUSE_WORDS` and `houseDiff` gain `house.screen_*`, `style_*`, `addons_*` and `house.phoneset`;
  - the `house.hands_*` words are reworded as in §2;
  - the Governor gets a `'screen'` stream;
  - the new `PhoneSenses` callbacks are optional (default no-op).
- `js/config.js`: `BUDGET` as planned.

**H3** (`js/mind.js`, `js/guards.js`)
- **Do not export `TAG_NAMES`.**
- **Do not touch `DEFAULT_HOUSE`.** Missing reads off. Adding `switches.hands` there would print alive3's hands rule
  and break the golden.
- Item 1 and item 2: §6.
- Item 3: no code and no `faceok.browser.mjs`. `tests/unit/body/layers.browser.mjs` already asserts `faceOk`.

**H5** (rewritten: `alive/spend.py`, owners H5 → H24)
- Extend `alive/spend.py` with his-lane ceilings: calls per hour (page cap + 10), `spendPerHourCents`,
  `spendPerDayCents` and `balanceFloorCents`, using:
  - the existing settle points and `StreamMeter`;
  - prices from `js/brains.js` (`read_prices`);
  - the existing local-midnight day.
- The ceilings apply while the Hourly cost breaker is on. `gate` now runs for page and runner calls alike. alive3's
  closed cap stays runner-only and unchanged.
- Owner lane:
  - a call carrying `X-Taylor-Input` with a valid id is the owner's lane. Valid = an inbox id (as today) or an id
    minted by `POST /api/meter/owner-input`;
  - minted ids live in spend's own state with their time;
  - each id allows 3 calls within 30 minutes (`OWNER_PASS`);
  - the owner lane is never refused below 200 calls an hour.
- Anything without a valid id is his lane, the condenser included. A refused condense stores nothing, and the next
  threshold tries again (today's path).
- Routes in `alive/spend.py ROUTES`:
  - `GET /api/meter` `{pair}`;
  - `POST /api/meter/owner-input` `{fenced}` → `{id}` (`'p-'` + 16 hex).
- The 429 body is `{error:'meter', lane:'his', until}`.
- Balance floor as planned (read at most every 10 minutes; otherwise `balance: 'unreadable'` and no floor), using
  alive's own api in `spend.py`. The key is never printed or logged.
- Tests go in `tests/unit/alive/test_spend.py` (already run by the alive loop).

**H6**: the Safety key is `captionFloor`: `validate_style(cur, change, caption_floor_on)`.

**H7**: Safety `addons` is an existing item made real (§2). Nothing else changes.

**H8**: `start.html` shows the phone-page tile while Hands is on and any `PHONESET_TICKS` tick is on (there is no
`switches.phone`).

**H9** (`hands/phoneset.py`, `hands/patterns.py`, `alive/perms.py`, `tests/stubs/`)
- Gate: Hands on and the row's tick in `phoneAllowed`. There is no `switches.phone`.
- **No `tests/fakes/termux/`.** Add `termux-wallpaper`, `termux-brightness` and `settings` to `tests/stubs/bin`, and
  a `termux-volume` default to `tests/stubs/stub.py DEFAULTS`. Tests read calls with `kit.AliveCase.calls()`
  (`$TAYLOR_STUB_DIR/calls.jsonl`).
- `alive/perms.py`:
  - new `ITEMS` rows in group Hands: `brightness` ("Modify system settings for Termux:API", a confirm item, probed by
    `settings get system screen_brightness`), `wallpaper` and `volume`;
  - `HAND_CMDS` gains `wallpaper` and `lockScreen` (`termux-wallpaper`), `brightness` (`termux-brightness`) and
    `volume` (`termux-volume`);
  - the `hands` row's fix text names `"His hands", On your phone`;
  - H9 updates `tests/unit/alive/test_perms.py` and `tests/e2e/perms.e2e.mjs` where they count rows.

**H11**
- `hands/kidguard.py page()` counts `ctx.minor_here()` as a marker.
- `kid_block_host` is used for `stop` on add-on fetch only.
- `read:` and `show` keep the per-page rule.

**H12**
- `/api/screen/open` and the step routes use `pageMind` (§2).
- Sessions close with reason `'hidden'` through `Lease.on_leave`, and with `'kidguard'` through the `kid_stop` hook.
- Battery and heat: `ctx.battery()` is `None` while both the battery and heat senses are off. Then `batteryStop` can
  neither block a start nor end a session. A test asserts `termux-battery-status` is never called with both senses
  off.
- `ctx.wrist` drives `'taylor-screen'`.
- Caps: the owner's numbers follow the breaker's rule (owner number as written, `null` = house default × Free will).

**H13**: `his:switch` now also comes from `setHouse`. No other change.

**H14** (`js/hands.js`, `js/life.js`)
- `hands.js` takes no `TAG_NAMES`. `mind.js` hands it the `<do>` body, `<type>` text and `<wait>` value (§2).
- `parseMove` accepts `close` as `done`.
- `<wait>` 0-180 s is the dwell. With no move, the next look comes after his `<wait>`, or after 15 s.
- Visibility: pause at once when hidden (after the gesture in flight); end on the lease leaving or after 2 minutes
  hidden, whichever comes first.
- `setFocus(['screen'])`. `life.js ACTIVITIES` gains `'phone'`.

**H15**: "Reset to plain" stays the owner op `reset`. Forget no longer resets his style (H1b).

**H17**: rows show unlocked when their tick is on; there is no Phone settings switch.

**H18**
- Rewrite the **5** `innerHTML` sites `main.js` really has: the setup manifest `li` template, `rulesForm`'s
  `el.innerHTML`, the people list, the `li(html)` helper, and `#bBadges`.
- `lint.test.mjs` strips comments before matching (`js/perms.js` names `innerHTML` only in a comment).

**H19**
- `ctx.fetch_text`; a stop calls `kid_block_host` (site-wide, never trimmed) and `kid_stop('addon')`.
- The route is lease-fenced by prefix.
- A test proves `data/finds.json` (alive3's finds) is unchanged after an add-on fetch.

**H20** (`js/mind.js`, `runner/runner.mjs`, `runner/shims.mjs`, `tests/unit/mind/runner.test.mjs`)
- `TAG_NAMES` (private) gains `type`. `ACTIONS` gains `phone` and `done` only.
- On a screen turn, the whole raw `<do>` body goes to `hands.parseMove` **before** `_actDo`'s `' · '` split. Record
  verbs (`remember`, `me`, `notebook`, `archive`, `ledger`) still ride through `_actDo`. No screen move reaches the
  "[Your hands don't do ...]" bracket (test).
- Screen turns pass `opts.max_tokens: 900` to `_request`; plain turns stay at `BRAIN.sampling.max_tokens` (800).
- On a screen turn `_finish` never calls `_setWait` or reschedules spont.
- **Delete** the new `<feel ... | about:>` parser: use `feel.js feelOf` and `mood.about` as they are.
- **Delete** `X-Taylor-Lane`.
- Owner input: `Mind`'s constructor takes `ownerInput` (async, returns an id or null; default null). `hear` awaits it,
  with a 1 s timeout, for owner text or speech that carries no `inputId`, and the id rides on `X-Taylor-Input` as
  today. `main.js` (H23) supplies it; the runner passes null.
- The 429 check becomes `/closed cap|meter/` (no fallback, no retry). On a screen turn the session ends with the
  `meter` bracket.
- The `hands` controller is injected through `Mind`'s constructor (`rise()` passes it; the runner passes `null`).
  `mind.js` never imports `hands.js`.
- No DOM at the top of any module the runner loads.
- In the runner, `phone` answers `cant_start` / `their app's in the background` with no server call.
- Every new `U` method is added to `runner/shims.mjs makeUi`.
- Runner test: a `phone` move gives `cant_start`, and nothing throws.
- `_houseEvent`: explicit cases for each new event, plus a generic safety branch over `SAFETY_KEYS`.

**H21a**
- `Budget`: `screen` and `make` go into `BUCKET`, `t`, usage, `toJSON` and the handoff.
- **`can()`'s `default:` returns `false`.** Every current caller uses a known bucket (checked).

**H21**
- `sk` already holds `[closed, senses, switches.hands, hands, voice]`; append `switches.screen/style/addons`, the five
  new Safety keys and the style hold.
- **YOUR PHONE** goes after the moves lines and before rest and sleep, and only on host `'page'`. Its wait line:
  "On your phone, <wait>seconds</wait> is how long you stay on that screen before your move, 0 to 180."
- Its first line ends "You can't see their screen or open their apps."
- The closing line is built by `handsClose`, unchanged.
- `houseRulesText`: alive3's "Your hands on their phone" line stays as it is. A second line, "Your own phone in here:
  ...", is added only while Hands is on.

**H22**
- Claim keys:
  - new keys `OWNSCREEN`, `STYLE` and `PHONESET`;
  - an own-phone marker ("my phone / screen / room / closet / workshop / page / corner / widget / add-on") makes a
    sentence `OWNSCREEN` or `STYLE`, never `SCREEN` or `TAP/SWIPE/TYPE`;
  - an unmarked "I tapped / typed / scrolled / swiped" is `OWNSCREEN` only when the hands record has a matching step
    in the last 10 minutes; otherwise it stays `TAP/SWIPE/TYPE`;
  - `PHONESET` joins `HANDS_KEYS`, backed by a phone-setting record line in the last 10 minutes;
  - `OWNSCREEN` and `STYLE` stay out of `HANDS_KEYS` and `STATIC_FALSE`;
  - claims about **their** phone stay dropped whatever Honesty is set to.
  - No new manifest keys (the golden would break).
- `askOf(input, house)` exempts own-room and own-screen asks while style or screen is on.
- `guards.js pastClaims`: the `screen`, `room`, `make` and `phone` kinds go before `browse`.
- Itches, in LIVE's register:
  - nest: `[Quiet. You want your room different. It's looked the same since {date}.]`;
  - make: `[Quiet. You want the workshop.]` or `[Quiet. Your {name} widget still shows an error, and you want at
    it.]`;
  - weight 0 when the app is closed or hidden, the switch is off or his style is held, and for a minor's zeros.

**H23** (`js/main.js`)
- Settings layout per §2. A **Reset his room** button posts `/api/style/owner {op:'reset'}`, separate from Forget.
- Phone settings link to the Permissions page instead of a second walk-through.
- Each owner number's hint says which rule applies:
  - `closedTextsPerDay`: "doubled while Free will is on";
  - the hands caps: "your number as written; house default grows with Free will".
- `Mind`'s `ownerInput` callback calls `/api/meter/owner-input` through `idFetch`.
- `renderBuilder` gains a "face pieces: ok / why" line from `layers.faceOk` / `layers.why`, for phone check 1.

**H24**
- **Drop** the `stream_options` step (built).
- `_proxy` refuses image parts only in `/api/chat` bodies.
- A test proves `/api/glance` and the senses vision path still reach the fake upstream with their pictures.
- Keep the lane and ceiling tests, against `alive/spend.py`.

**H25**
- The harness pairs by default.
- The hands e2e runs with the stub PATH and `TAYLOR_STUB_DIR`.
- `hands_caps.e2e` reads `tests/unit/alive/fixtures/quiet_vectors.json`.
- One case: one flip from Settings plus its SSE echo gives exactly one bracket.

**H27**: INSTALL.md says: "Open Termux, stop the server, run `python serve.py --pair`, then type the six words in His
hands, Pair this page." The Phone settings bullet reads "tick what he may change under His hands, On your phone".

**H28**: wording "no picture of his screen goes anywhere" (not "no picture goes anywhere": glance and senses vision
send pictures by design).

**H29**
- Install is §1 above.
- Backup as planned.
- Zips: copy `S/phone_swap/zips_alive3/build_zips_alive3.py` and `zipcheck_alive3.py` into `HB/zips/`, not the stale
  `S/live2/build_zips.py` (DECISIONS DF). Run `python3 $HB/zips/build_zips_alive3.py $HB/zips/out`.
- Add `.map` to `SKIP_RE`.
- Add the hands checks: `hands/*.py` present, `hands/pairwords.txt`, the `vendor/fonts` and `vendor/quickjs`
  licences, no `data/owner`, no `venice_key.txt`. Keep every alive3 check.

---

## 4. Ownership changes and the test runner layout

| File | Owners, in order |
|---|---|
| `alive/__init__.py` | H1b |
| `alive/lease.py` | H1b (with H12's `on_leave` use, by request) |
| `alive/phonehands.py` | H1b (the `lit` flag only) |
| `alive/spend.py`, `tests/unit/alive/test_spend.py` | H5 → H24 |
| `alive/perms.py`, `tests/stubs/`, `tests/unit/alive/test_perms.py`, `tests/e2e/perms.e2e.mjs` | H9 |
| `js/store.js`, `tests/e2e/views.e2e.mjs`, `tests/unit/mind/safety.test.mjs` | H2 |
| `tests/unit/alive/kit.py`, `test_glance.py`, `test_hands.py` | H1a |
| `runner/runner.mjs`, `runner/shims.mjs`, `tests/unit/mind/runner.test.mjs` | H20 |
| `js/life.js` | H14 |
| `js/feel.js` | nobody (untouched) |
| `hands/meter.py`, `hands/prices.json`, `tests/fakes/termux/` | removed from the plan |

**`tests/run.sh`** (H0; later by request):
- `export TAYLOR_LIVE2=$HB/live2` always, and `PYTHONPYCACHEPREFIX=$HB/live2/pycache`.
- After the alive part A loop:
  `PATH="$STUBPATH" TAYLOR_STUB_DIR="$LIVE2/testdata/stubs" sh tests/unit/hands/run.sh`.
- After e2e part A, the hands e2e, guarded for no files:
  ```
  set -- tests/e2e/hands_*.e2e.mjs
  if [ -e "$1" ]; then PATH="$STUBPATH" TAYLOR_STUB_DIR="$LIVE2/testdata/stubs" node --test --test-concurrency=1 "$@"; fi
  ```
- `tests/unit/hands/run.sh` globs `*.test.mjs` (node --test), `test_*.py` (`python3 -B`) and `*.browser.mjs`, each
  guarded the same way.

**Known baseline failure:** `safety.e2e`'s test "an old house.json reads exactly as before ..." fails only while a `venice_key.txt` exists. `W` has
none, so the baseline is green there.

---

## 5. What alive3 already built that slice 1 reuses

- **The lease:** one mind, epochs, `X-Taylor-Mind`, visible beats, release when hidden. It answers "is the page in
  front" (`pageMind`).
- **The route registry and dispatcher** (`alive.House`, `ROUTES`, `Handler._alive`).
- **The meter:** `alive/spend.py` with prices from `js/brains.js`, `StreamMeter`, `stream_options.include_usage` in
  `_proxy`, the local-midnight day, the owner pass by `X-Taylor-Input`, and `/api/spend`.
- **Quiet hours:** `quiet_now` with its shared vectors and both tests.
- **Battery:** `battery()` with `temperature`; the `_batt_allowed` gate.
- **The Wrist** (`WRIST`, its buttons posting to `/api/house`).
- **The Permissions page** (`alive/perms.py ITEMS`, `HAND_CMDS`, probes, confirm items) and `tests/stubs/`
  (`stub.py`, `calls.jsonl`, `termux-battery-status` with temperature, `termux-volume`, `termux-notification`).
- **His moves on their phone** (`alive/phonehands.py`, `HAND_LINES`, `handsOn`, `handsClose`, `HANDS_KEYS`); slice 1
  sits beside them under the same master.
- **KidGuard pieces:** `kid_tokens`, `_k_marks`, `kid_join`, `KID_JOIN`, `kid_check`, `kid_sexual`, `minor_here`,
  `kid_state`, `kid_stop`, `kid_block_url`, and `_K_TAGS` / `kidguard.js TAGS` already holding `type`.
- **Papers:** `papers_restore` already forcing every `SAFETY_ITEMS` key on and resetting `switches.hands` and
  `hands`.
- **Supporting code:** `feel.js feelOf`, `mood.about`; `runner/shims.mjs makeUi`; `kit.AliveCase` and `MockBrain`;
  the zip tools in `S/phone_swap/zips_alive3/`.
- **The data lock** (`take_data_lock`): it is why `--pair` runs before it.

---

## 6. Free-will items: real state and what H3 still does

1. **The quiet cue: open.**
   - Today `_finish` shows the cue on any addressed turn under Free will where nothing was said. That includes a
     failed call, a dropped say and a search-only reply.
   - H3 builds the plan's fix as written: `att.choseQuiet`, `att.failed`, `att.saidDropped`, the held search/read
     check and the `this._intents` check, in `turn`, `_attempt`, `_speak` and `_finish`.
   - In addition: the lease, closed-cap, meter and pause breaks never set `choseQuiet`.
2. **Answer-then-search: open.**
   - H3 adds `CHECKABLE_ASK` to `guards.js` and uses it only for the say-hold in `_attempt`, as planned (`_openGate`
     and `lookup_cut` unchanged otherwise).
   - `LOOKUP_ASK`, `ownerAsked` and `serve.py`'s parity copy are untouched; the plan's byte-equal test stays.
3. **The lip studs: fixed in code.**
   - `tests/unit/body/layers.browser.mjs` already asserts `faceOk`.
   - H3 ships nothing for it.
   - H23's builder line backs phone check 1.

---

## 7. Settled here, with the default chosen

| Question | Chosen | Why |
|---|---|---|
| Phone settings: a switch or ticks? | Four ticks in `phoneAllowed`, no `switches.phone` | alive3 already models "the owner allows each thing his hands do on their phone" as ticks under `switches.hands`. A second switch would make two masters over the same phone. |
| `phoneLimits` beside `handsLimits`? | Keep both | REVIEW S30. They limit different things (his moves vs settings), and each has its own OFF line. |
| Safety key names | `batteryStop`, `captionFloor` | `battery` and `captions` are already a sense, a Permissions row and a page setting. Event names, `RESTRICT` keys and Settings ids would collide. |
| `<wait>` on a screen turn | Design §3.4: dwell 0-180 s | The plan's "as today" would let one screen hold him 30-3600 s and reschedule his own moments mid-session. |
| `hands/` package or under `alive/` | Keep `hands/` with alive's shape | A separate `ctx` without the key is easier to keep narrow when it is a separate package. |
| How owner-lane ids reach page calls | `Mind` asks `main.js` through an injected `ownerInput` | The ears emit `speech.text` synchronously in `senses.js`; asking in `hear` covers typed and spoken input without editing `senses.js` again, and keeps `mind.js` off the route name. |
| Which keys need pairing | §2 direction rule; not notifications, `closed.life`/`texts`, `awake`, privacy, quiet hours or the five old switches | First setup posts quiet hours, privacy, notifications and the five old switches with no pairing possible yet (boot logs to a file, so no code is shown). |
| Where add-on fetch host blocks live | `data/kid_blocked_hosts.json`, never trimmed | DECISIONS CO, D7. The page-key list trims at 2,000. |
| `Budget.can()` on an unknown bucket | `false` | Every current caller uses a known bucket; `true` would mean a misspelt bucket has no cap. |
| `DEFAULT_HOUSE` in `mind.js` | Unchanged | Missing reads off; adding `switches.hands` would print alive3's hands rule in the Hands-off golden. |
| Pairing code delivery | Printed only to a tty; `--pair` writes a hashed code file the server reads | Boot and the watchdog send stdout to `data/boot.log`. |
| Condense lane | His lane | It carries no owner input. A refused condense stores nothing and retries at the next threshold. |
| Forget everything | Clears the hands record and screen history only | DECISIONS CO, D4. "Reset his room" is its own button. |
