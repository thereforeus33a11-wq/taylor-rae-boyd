# Slice 1 build plan: his hands on his own phone

Written 9 Dec 2026 for the build workflow. Inputs: `hands_build/MAP_slice1.md` (the map, "map §n"),
`hands_build/NATIVE_BROWSER.md`, `hands/PHASE1_DESIGN.md` ("design §n"), `hands/PHASE2_OUTLINE.md`,
`taylor/fix14/DECISIONS.md` (AX, BH, BJ, CG, CH). Paths below use:

- `S` = `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad`
- `HB` = `S/hands_build`
- `W` = `HB/work/app` (the tree the build edits)
- `LIVE` = `/home/user/kyoko-agent/taylor/live`

Line numbers live in the map and drift (the body build was still editing `serve.py` and `js/rig.js` at 09:30). Every
package finds its places by function name.

---

## 0. On one page

| | |
|---|---|
| What slice 1 builds | His hands on his own phone inside his app: the one hands interface (`/api/screen/*` and `/api/screen/host/*`), the motor (human timing), his phone card the owner watches, his own pages (start, Closet, workshop, phone page, history), the Closet (he restyles his app), the workshop (his sandboxed add-ons), phone settings (wallpaper, brightness, music volume through Termux:API, only with the owner's allow), the owner's pairing, the server meter, the Safety keys for these parts, his `nest` and `make` itches, his YOUR PHONE block in RIGHT NOW and its claims, and the 3 open Free-will items |
| What it leaves out | The web on his phone, his eyes (pictures), video and sound, accounts, the vault, approvals, paint and saved pictures. All slice 2 (`HB/PLAN_slice2.md`). `search:` and `read:` work exactly as today |
| The engine | A page host: his pages are served by 8765 under `/space/` with a CSP sandbox, shown in a sandboxed frame inside his card, and a house script in each page reports what is on screen and plays the motor's plans. It posts the same `/api/screen/host/*` shape the Phase 2 native app will post (map §0.3) |
| Needs from the user to build | Nothing. Needs from the user to use it: install the update, type the six-word code once, turn the switches on |
| Spend | $0 except one live smoke, capped under $0.10 |
| Size | 32 packages in 5 waves (section 4). About 26 to 31 builder days of work; with the lanes in parallel the critical path is about 13 to 16 |
| Revised | 9 Dec, after the plan review (`HB/PLAN_CHANGES.md` lists every change and where it landed) |

**FIXED (the user's own; never a switch):** (1) nothing sexual involving minors: KidGuard covers everything his hands
touch; (2) the owner's switches, Pause and Stop always work, at once; (3) the Venice key never reaches pages, add-ons,
logs or zips. Everything else protective is an item on the owner's Safety switch. No AI-disclosure rule anywhere, no
restriction the design doesn't already have, docs plain with no disclaimers or warnings.

---

## 1. Where to build, and the rules for every package

**The tree.** H0 copies the base into `W` and a frozen copy into `HB/base/app`.
- Base = `LIVE` if the body update has installed by then (check: `LIVE/js/bodies/presence.js` exists and
  `LIVE/js/look.js` holds `class Look`). Otherwise base = `S/body2d/app`, and H29 merges against whatever `LIVE` is at
  install time.
- Everything is written under `HB`. Test scratch goes to `HB/live2` (`export TAYLOR_LIVE2=$HB/live2`,
  `PYTHONPYCACHEPREFIX=$HB/live2/pycache`), never `live/data`, never `S/live2`.
- Nothing is installed into `LIVE` before H29, and H29 runs only on the lead's go.
- **`vendor/` is a link into live.** In `S/body2d/app`, `vendor` is a symlink to `LIVE/vendor` (206 MB: `asr`, `kokoro`,
  `mediapipe`, `voice`). A plain copy keeps that link, and a package writing `vendor/fonts` or `vendor/quickjs` would
  write into `LIVE`. So H0 makes `W/vendor` (and `HB/base/app/vendor`) a real directory holding one symlink per
  existing engine folder (`asr`, `kokoro`, `mediapipe`, `voice`, each to `LIVE/vendor/<name>`, read only) and real new
  folders `vendor/fonts` and `vendor/quickjs`. H0 lists every symlink in `W` (`find W -type l`) in `HB/notes/H0.md`.
  Before any write under `W/vendor/`, a package checks that `readlink -f W/vendor/<folder>` starts with `W/` and stops
  if it doesn't.

**Every package:**
- Edits only the files its row names. A change it needs in someone else's file goes into
  `HB/requests/<file>.md` (what, where by function name, why); the lead or that file's next owner applies it between
  waves.
- Ships every new test file in `W/tests/unit/hands/` (`*.test.mjs` for node, `test_*.py` for Python, `*.browser.mjs`
  for Chromium) and every new e2e file as `tests/e2e/hands_*.e2e.mjs`. H0's `tests/unit/hands/run.sh` and
  `tests/run.sh` pick those up by glob, so no package edits a runner. Other folders' runners (`tests/run.sh`,
  `tests/unit/{mind,life,body,look}/run.sh`) list their files by name, so a new file anywhere else would never run:
  new cases for an existing suite go into that suite's existing files. H0's runner check (`runners.test.mjs`) fails on
  any test file no runner names or globs.
- Done = its own tests green, `sh tests/run.sh` green on `W` (unit + e2e, no `--live`), and a short note in
  `HB/notes/<package>.md` (what changed, by function name; anything left for a later package).
- Reads switches as `=== 'on'` (missing means off) and Safety items only through `safetyOn` / `safety_on`
  (`hands/safety.py`), where a missing item reads ON.
- Shows every outside or his-typed string with `textContent` (or on a canvas), cut to a length, control and
  direction-override characters removed. No `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval` or
  `new Function` anywhere under `js/`, `space/` or `addon/`.
- Starts every Termux command from an argument list, never a shell.
- Writes house brackets only from `js/hands_words.js` (section 3.8). Facts, never feelings. The server never writes
  bracket text: it answers `{fact: {key, fills}}` and the page renders the line from `js/hands_words.js`, so H0's
  bracket test can scan one table.
- Never names a model, never adds an AI-disclosure line, never adds a goal, plan or to-do field for him.
- Never uses a bare `look` for a new element id, switch, route root, log kind, claim key or Budget bucket (in the app
  it means his clothes). Under `screen` (`/api/screen/host/look`, `lookId`, the `look` frame message) it means one
  screenful, as in the design.
- Never reads a `venice_key.txt` anywhere. The live smoke writes `dummy` into `W/venice_key.txt` and deletes it.

**Another build running now.** The alive3 job (DECISIONS CH, run in `S/alive3/live`) will merge into `LIVE` after the
body update. It changes `js/mind.js` (it may rename the thought tag `<think>` and change the brain and `max_tokens`),
`js/self.js`, `js/life.js` and `serve.py` (a Node runner when the app is closed, Termux:API senses, closed-app texts).
So:
- hands code never hard-codes the thought tag: it reads `TAG_NAMES`. Today that is a plain `const` in `js/mind.js`;
  H3 exports it (`export const TAG_NAMES`), and `js/hands.js` receives it from `main.js` through its constructor, never
  by importing `mind.js` (which imports `hands.js` after H20, so a direct import would be a cycle);
- screen sessions need the page in front, so with the page closed (alive3's runner) `phone` can't start and he is told
  `[Your phone won't open: their app's in the background.]`;
- H29 merges three ways against `HB/base/app`, whichever lands in `LIVE` first.

---

## 2. Decisions this plan takes (the map's D1 to D9)

These are the map's recommendations, taken as the plan. If the lead picks otherwise, the packages named change.

| # | Taken | Packages it shapes |
|---|---|---|
| D1 | **Page host on 8765.** `/space/` and `/addon/` served with a CSP sandbox (opaque origin; `_local_only` already refuses Origin `null`); his writes are cookie-gated routes the paired app page calls after the frame reports his completed tap, each carrying a one-use write token the server issued for that tap; frames relay to `/api/screen/host/*` in the Phase 2 shape. No 8766, 8767 or 8768 listener in slice 1 | H1b, H7, H8, H12, H13 |
| D2 | **House-made things only; no pictures of anything.** The card shows his house-made pages sharp (they hold chips, fonts, house SVG stickers and house-rendered patterns). Free-hand paint and `api.keep` rasters wait for slice 2's ages pass. Wallpapers in slice 1 are his patterns, rendered by the server from a recipe. FIXED 1 is never loosened | H6, H9, H15, H17 |
| D3 | **"Style"** for his theme layer everywhere: `switches.style`, `data/style/`, `js/style.js`, `/api/style/*`, claim key `STYLE`, log kind `style`, element ids `his-style*`. The Closet keeps its name for him (he can rename it) | all |
| D4 | **Forget everything resets his style to plain and clears his add-ons and shelf; it keeps his clothes.** The reason, stated in the Forget confirm and in the code comment next to the body build's: what he made is his history; what he has on is his body | H1b |
| D5 | **No new caption setting.** While Readable captions is on, the floor is today's caption size (19 px, `css/app.css #caption`) and 4.5:1 contrast. A setting can come later | H6 |
| D6 | **The Closet carries no clothes rows, not even a link.** Clothes stay with `dress` and POST `/api/appearance` | H15 |
| D7 | **KidGuard blocks stay per page** in the Safety build's `data/kid_blocked.json` (its rule: "one page that crossed the line is closed, never the whole site"). Every add-on fetch answer is word-checked anyway, so FIXED 1 holds on each one | H19 |
| D8 | **`api.fetch` ships in slice 1**, through the existing `_fetch_page` checks, so the **Add-on network** Safety item becomes real (ON = no network, as today). Slice 1 has no site list (the owner's list arrives with slice 2's W1), so with the item OFF an add-on reaches any public address, the same reach `read:` has today, minus KidGuard's blocked pages, with robots and the Privacy guard (while it is on). Once W1 lands, the owner's site list applies to add-on fetches too (design §6.2) | H19, H1a, H2 |
| D9 | **The two Free-will mind fixes go in first** (H3), before the screen turn kind edits the same functions | H3, H20 |

---

## 3. Contracts (fixed before wave 1, so lanes can run in parallel)

### 3.1 Names

- **Switches** (`house.switches`, `'on' | 'off'`, default off, missing = off): `hands`, `screen`, `style`, `addons`,
  `phone`.
- **`house.hands`**:

  | Key | Default | Range |
  |---|---|---|
  | `sight` | `'words'` | only `'words'` in slice 1 |
  | `caps` | `{looksPerHour: null, looksPerDay: null, sessionLooks: null, sessionMinutes: null, fetchesPerHour: null, fetchKB: null}` (null = the house default) | 1-200, 1-2000, 5-200, 5-120, 1-600, 16-512 |
  | `spendPerHourCents` | 60 | 0-1000 |
  | `spendPerDayCents` | 300 | 0-5000 |
  | `balanceFloorCents` | 200 | 0-10000 |
  | `addonsGoLive` | `'now'` | `'now' \| 'ask'` |
  | `phoneAllowed` | `{wallpaper: false, lockScreen: false, brightness: false, volume: false}` | booleans |
  | `putBackOnEnd` | false | boolean |
  | `topTint` | `'on'` | `'on' \| 'off'` |

  **Which cap wins.** One rule, the one the Hourly cost breaker already follows (`Budget.L` in `self.js`): an owner's
  number in `house.hands.caps` wins and is used as written (Free will doesn't multiply it); `null` means the house
  default from `js/config.js BUDGET` (40 looks an hour, 240 a day, 40 looks or 15 minutes a session; add-on fetches 30
  an hour per add-on, answers up to 64 KB), which Free will multiplies as `budgetFor` does (60, 400, 60 looks or 25
  minutes; the two fetch numbers aren't multiplied). `config.js` is the one place the defaults live on the page;
  `serve.py` reads the same numbers from `hands/caps.py` (`DEFAULTS`, `effective(house, will_on)`, H1a), and a parity
  test reads `js/config.js` and fails if the two differ. The two fetch numbers are build choices, not design rules:
  the owner changes them in His hands, Caps like any other.
  The hold on his style lives in `data/style/current.json` (`held`), set only by `/api/style/owner`.
- **Direction rule.** Toward safe is open to all; away from safe needs the owner's pairing. Away from safe means: any
  of the five switches on; any Safety item or the master off; a cap or ceiling raised (its effective number after the
  change higher than before, so a `null` replacing an owner number below the house default counts); the floor
  lowered; `addonsGoLive` from `ask` to `now`; a
  `phoneAllowed` tick on; `putBackOnEnd` off; unholding his style. The rule holds on **every** way into the house:
  `set_house` (`/api/house`), `setup` (`/api/setup`), `papers_restore` (forces every hands switch off and every Safety
  item on) and `load_house` (the file on disk, written only by the server). H1a's test fails if `apply_house_patch`
  gains a caller outside those four.
- **Safety keys added** (section 6): `refusalStop`, `battery`, `phoneLimits`, `captions`, and `addons` (moves from
  reserved to a real item).
- **Build id**: `BUILD_ID = 'hands1-a'` in both `serve.py` and `js/config.js`.
- **SSE events**: `style` `{current}`, `screen` `{state}`, `addons` `{index}`, `phoneset` `{change}`, `pair`
  `{paired}`. `js/senses.js PhoneSenses` gets one listener and one constructor callback for each (`onStyle`,
  `onScreen`, `onAddons`, `onPhoneset`, `onPair`), written like today's `appearance` listener (H2). `main.js` (H2)
  passes callbacks that re-fire each as `document.dispatchEvent(new CustomEvent('his:sse', {detail: {event,
  data}}))`, so `js/screen.js`, `js/style.js`, `js/addons.js` and H23's Settings code listen without anyone else
  editing `main.js` or `senses.js`.
- **Diary kinds**: `pair`, `screen_step`, `screen_end`, `style`, `addon`, `phoneset`, `meter`, `csp`.
- **Page log kinds** (`store.log`): `screen_*`, `style`, `addon_*`, `phoneset`. Never `look`.
- **Budget buckets**: `screen`, `make`. One owner for both: H21a adds them to `self.js` (`BUCKET` and the `can()`
  cases); H20 only calls `budget.can('screen')` on each look and `budget.can('make')` on each step on a workshop page.
  `Budget.can()` answers `true` for a bucket it doesn't know (`self.js`, the `default:` case), so a misspelt bucket
  would mean no cap at all: H21a's test fills each new bucket and checks `can()` then answers `false`.
- **Claim keys**: `SCREEN` (things he did on his phone), `STYLE`, `PHONESET`.
- **Itches**: `nest`, `make`.
- **His moves.** `phone` and `done` (also `close`) join `ACTIONS` in `mind.js` (H20). The moves made on his phone
  live in their own list, `SCREEN_MOVES` in `js/hands.js` (H14): `scroll`, `swipe`, `tap`, `hold`, `back`, `key`,
  `read`, `skim`, `look closer`. `ACTIONS` already has `read` (his `read: LINK` look-up, `self.js` RIGHT NOW). The two
  are told apart by the colon and the turn: `read:` followed by a link is the look-up, on any turn, exactly as today;
  on a screen turn, `read` with no colon (optionally `read it`, `read this`, and `| why`) is a way of looking at the
  screenful he has. Outside a screen turn a bare `read` stays what it is today. `skim` and `look closer` are new
  words with no clash. New tag: `type` (H20 adds it to `TAG_NAMES`). `<wait>` as today. Not in slice 1: `open:`,
  `go:`, tabs, `watch:`, `listen:`, `bookmark`.
- **Element ids**: `#his-card-slot`, `#his-card`, `#his-hands` (the Settings group), `#his-style`, `#his-addons`,
  `#his-phone`, `#his-caps`, `#his-corner`, `#his-pill`, `#his-pair`.
- **His CSS tokens** (only in `css/his.css`, only under `body[data-his]`, only read by his selectors):
  `--his-wall`, `--his-glass`, `--his-ink`, `--his-accent`, `--his-accent2`, `--his-line`, `--his-font-caption`,
  `--his-font-card`, `--his-font-corner`, `--his-radius`, `--his-blur`, `--his-border`, `--his-shadow`, `--his-grain`,
  `--his-room`. Owner surfaces keep reading today's tokens, so nothing of his can reach them.
- **His page ids** (frame pages): `start`, `history`, `closet`, `closet/<screen>`, `workshop`, `workshop/<screen>`,
  `phone`.

### 3.2 Routes

All JSON, all behind `_local_only`. "Pair" = the owner's pairing cookie (`owner_ok`); without it, 403
`{error: 'pair'}`. "Switch" = 423 `{error: 'off', switch}` while any named switch is off. "Token" = a one-use write
token `/api/screen/act` issued for that tap (60 s, bound to session, step and control). "Awake" = 423 `{error:
'paused'}` while His mind is paused.

Every route below that he drives (each with a switch in its Needs, except `/api/screen/state` and the owner's
`*/owner` routes) is also **Awake**: `/api/screen/open`, `/act`, `/host/look`, `/host/result`, `/api/style/apply`
(his changes and theme applies), `/api/addons/save`, `/putup`, `/fetch`, `/api/phoneset/set`. The dispatcher checks
it before the module runs, so a pause stops every one of them in the same request. A theme apply (`by:
'theme:<id>'`) needs Hands, His style **and** Add-ons on, and Awake.

**Write tokens die** when the session closes for any reason, when His mind is paused, and when Hands, His screen or
the route's own switch goes off (the server clears that session's tokens in the same call that records the change;
H12). While the owner talking has paused the session, no new token is issued; the token of the gesture already in
flight lives until that gesture's result, then dies.

**The stale-tab fence** (`FENCED`) covers every POST under `/api/screen/`, `/api/style`, `/api/addons`,
`/api/phoneset/` and `/api/meter` by prefix, except `/api/screen/close` (Stop always works, FIXED 2) and
`/api/csp-report` (the browser posts it without the page's headers). `/api/pair` is not fenced.

| Route | Method | Needs | In → out |
|---|---|---|---|
| `/api/pair` | GET | local | → `{paired}` for this request's cookie |
| `/api/pair` | POST | local | `{code}` → Set-Cookie; five wrong codes print a new one |
| `/api/screen/state` | GET | pair | → `{session, capsLeft, lastSummary, steps}` |
| `/api/screen/open` | POST | pair; hands, screen | `{why, band}` → `{session, page}` or `{refused, fact}` |
| `/api/screen/host/look` | POST | pair; hands, screen | section 3.5 → `{lookId, takeInMs, look}` or `{stop}` |
| `/api/screen/act` | POST | pair; hands, screen | `{session, step, lookId, move, type, wait, state}` → `{plan, token, fact}` |
| `/api/screen/host/result` | POST | pair; hands, screen | `{session, step, result}` → `{fact}` |
| `/api/screen/close` | POST | local (toward safe) | `{session, why}` → `{}` |
| `/api/screen/frames`, `/audio`, `/wheel` | any | | 404 until slice 2 |
| `/api/style` | GET | pair | → `{current, versions (last 50), shelf}` |
| `/api/style/apply` | POST | pair; hands, style; token (or a theme id) | `{change, why, token}` → `{current, v}` or `{refused, reason}` |
| `/api/style/owner` | POST | pair | `{op: undo \| goto \| reset \| hold \| unhold, v}` → `{current}` |
| `/api/addons` | GET | pair | → `{index}` |
| `/api/addons/source` | GET | pair | `?id&v` → `{code}` |
| `/api/addons/save` | POST | pair; hands, addons; token | `{id, from, name, code, why}` → `{v}` |
| `/api/addons/putup` | POST | pair; hands, addons; token | `{id, up}` → `{live}` or `{waiting}` |
| `/api/addons/owner` | POST | pair | `{op: off \| back \| remove \| restore \| approve \| decline, id}` |
| `/api/addons/fetch` | POST | pair; hands, addons; Safety `addons` OFF | `{id, url}` → `{text}` or `{refused}` |
| `/api/phoneset/set` | POST | pair; hands, phone; token | `{what, value, why}` → `{applied, fact}` or `{refused, fact}` |
| `/api/phoneset/owner` | POST | pair | `{op: originals \| putback \| putbackAll, ...}` (the wallpaper file as base64, at most 20 MB: about 26.7 MB once encoded, under `MAX_BODY`'s 32 MB; the route's `max` is 28 MB) |
| `/api/meter` | GET | pair | → both lanes, the hour and the day |
| `/api/meter/owner-input` | POST | local | `{at, kind}` → `{id}` |
| `/api/csp-report` | POST | local | report-only phase only; counted into the diary |

`/api/house` keeps its route; `set_house` takes `owner=owner_ok(handler)` (H1a). `/api/setup` keeps its route;
`setup(body, owner=False)` takes `owner=owner_ok(handler)` too and runs the same direction check on its `house` part
(H1a): today it refuses only `safety` keys and applies everything else through `apply_house_patch` with no pairing
check, so without this an unpaired page could switch his hands on through setup.

### 3.3 The hands context (`serve.py` → `hands/*`)

`hands/__init__.py` holds `MODULES` and a `dispatch(handler, method)` that `serve.py` calls ahead of static. Each
module exports `ROUTES = [(method, path, fn, {'pair': bool, 'switches': [...], 'safetyOff': key | None, 'max': bytes})]`;
`fn(req)` gets `req.body`, `req.query`, `req.owner` and returns `(code, obj)`. `hands.init(ctx)` hands every module one
object:

`ctx.house()`, `ctx.set_house(patch, by)`, `ctx.safety_on(key)`, `ctx.breaker_cap()`, `ctx.will_on()`,
`ctx.quiet_now()`, `ctx.paused()`, `ctx.battery()` (now with `temperature`), `ctx.termux.run(args)`,
`ctx.termux.ok(cmd)`, `ctx.broadcast(event, data)`, `ctx.diary(obj)`, `ctx.add_events(evs)`, `ctx.data(*parts)`,
`ctx.now_ms()`, `ctx.kid_check(text)`, `ctx.kid_hit(text)`, `ctx.kid_tokens(text)`, `ctx.kid_marks(tokens)` (serve.py
`_k_marks`), `ctx.kid_sexual(text)`, `ctx.kid_stop(where)`, `ctx.kid_blocked(url)`, `ctx.kid_block_url(url)`,
`ctx.private_block(text)`, `ctx.fetch_text(url, limit)` (the `_fetch_page` checks as a plain function, H1b),
`ctx.wrist(session)` (tells the Wrist a session started or ended, `session` or `None`; H1b, called by H12).

`quiet_now()` is new: today only the page knows whether quiet hours are running (`js/life.js inQuietHours`). H1a
writes it in `serve.py` as a mirror of `inQuietHours` (the phone's own clock, windows that wrap midnight, the Safety
master off suspending them) and ships shared vectors (`tests/unit/hands/fixtures/quiet_vectors.json`) that a node test
runs against `life.js` and a Python test runs against `serve.py`.

**House changes reach the hands at once.** `set_house`, `setup`, `papers_restore` and the Wrist's posts all end in
one call, `hands.house_changed(old, new)` (H1b mounts it; H12 fills it): His mind paused, or Hands or His screen off,
closes every open session (reason `pause` or `switch`), clears its tokens and broadcasts `screen {closed}`; His
style, Add-ons or Phone settings off clears the tokens of that kind.

### 3.4 Frame messages

**His pages.** `js/screen.js` creates `<iframe sandbox="allow-scripts" src="/space/<page>.html">`, then posts one
`init` with a `MessageChannel` port. The frame takes only the first `init` whose `event.source === window.parent`;
everything after goes over the port. Anything off this list is dropped and counted.

| Way | Message | Body |
|---|---|---|
| page → frame | `state` | data the page passes in: switches, his style and its readout, versions, shelf recipes, his add-on list, phone rows and what he set last, history, the preview picture (a small data URL of his body as drawn now, from `presence.body.snapshot()`, H10) |
| page → frame | `look` | `{mode}` |
| page → frame | `act` | `{plan}` |
| page → frame | `stop` | |
| frame → page | `look` | section 3.5 |
| frame → page | `result` | `{step, landed, missed, moved, typed, slips, changed, writes: [{kind, value}]}` |
| frame → page | `nav` | `{page}`: the page reloads the frame with that page and a new port (frames never navigate themselves) |
| frame → page | `error` | `{msg}` |

**Add-ons.** `js/addons.js` frames `/addon/host.html` the same way. Messages: `load {code, kind, size, state, api}`,
`draw {tree}`, `tap {part}`, `state {json}`, `error {line, msg}`, `stop`, and (H19) `fetch {url}` / `fetched
{text | refused}`.

### 3.5 A look

The frame (host) reports, the page relays to `/api/screen/host/look`:

```json
{"session": "s4", "step": 6, "mode": "glance",
 "viewport": {"w": 412, "h": 915, "scrollY": 0, "pageH": 2100},
 "words": [{"t": "Walls", "x": 16, "y": 120, "w": 80, "h": 24, "size": 20, "weight": 600, "block": 3}],
 "touchables": [{"id": "c12", "kind": "chip", "label": "oxblood", "x": 30, "y": 300, "w": 88, "h": 44,
                 "write": "style.set", "locked": null}],
 "furniture": {"page": "closet/walls", "title": "Walls", "keyboard": false, "screensDown": 0, "more": "below"},
 "allText": "every word of the page, below the fold too (at most 200 KB)", "settledMs": 340}
```

The server answers `{lookId, takeInMs, look: {head, words, thumb, more, pictures}}` with the words trimmed by way of
looking (design §3.2: glance = size 18 or more or weight 600 or more, plus the first line of each block, at most 60;
skim = plus the first sentence of each block, at most 120; read = every word in the viewport, at most 250; look
closer = read within the crop) and `pictures` as a count only. The page holds the card still for `takeInMs` (the
reading line moves during skim and read), then builds his screen turn:

```
[Your phone · your closet, "Walls" · 1 min 40 on your phone · look 6 · top of the page · keyboard down · a glance]
[3 screens since you last stopped on anything · energy: low]
=== ON YOUR SCREEN ===
pictures: 2 on screen. You can't see them right now.
big words: "Walls" · "oxblood" · "bone" · "tar" · "Gulf teal" · ...
under your thumb: Back (top left) · oxblood (middle left) · bone (middle) · ... · (more below)
=== END ===
[Last move: tapped "Walls". It opened.]
```

### 3.6 A motor plan

```json
{"kind": "tap | hold | stroke | keys | back | none", "target": "c12", "latencyMs": 640, "hesitateMs": 0,
 "points": [{"t": 0, "x": 72, "y": 331, "phase": "down"}, {"t": 92, "x": 72, "y": 331, "phase": "up"}],
 "keys": [{"t": 0, "key": "w"}, {"t": 240, "key": "q", "slip": true}, {"t": 410, "key": "Backspace"}],
 "missed": false}
```

Frame CSS px; `t` in ms from the plan's start. His phone is a 412 x 915 CSS px phone, so millimetres convert at
6.3 CSS px a mm (160 CSS px an inch): the 1.2 mm spread is about 7.6 px, the 1.5 mm low landing about 9.5 px.

### 3.7 His style (`data/style/current.json`)

Design §12.3 without pictures from pages or paint:
`{v, wall, glass, ink, accent, accent2, line, fonts: {caption, card, corner}, finish: {radius, blur, border, shadow,
grain}, room: {kind: solid | gradient | pattern, stops, angle, pattern: {kind, colors, scale, angle}, blur, dim},
stickers: [{id, slot}], corner: {side, size, widgets}, layout: {captionPos, captionSize, cardSide, framing},
names: {room, start, closet, workshop, phone, phoneName, widgets}, phone: {case, keyboard, thumb}, held}`.
Colours are chip names from `space/chips.json` or `#rrggbb`. Patterns: stripes, gingham, houndstooth, leopard, toile
lines. Stickers: ids from the house sheet `space/art/`. Versions in `data/style/versions.jsonl`, folded at 500.

### 3.8 House words (`js/hands_words.js`)

One table, written by H0 from this list, read by every package and scanned by the bracket test. `{x}` are fills.

| Key | Line |
|---|---|
| `paused_owner` | `[Your phone's paused on "{page}". They're talking to you.]` |
| `paused_closed` | `[Your phone closed: it sat paused 15 minutes.]` |
| `hidden_end` | `[The house closed your phone: their app went to the background.]` |
| `done` | `[Your phone time: {minutes} min, {pages}.{changes} You put it down yourself.]` |
| `switch_end` | `[They switched your {what} off. It closed{mid}.]` (`mid` = ` mid-scroll`, ` mid-tap`, ` mid-typing` or empty) |
| `pause_end` | `[Your phone closed when they paused you{mid}.]` (on his first turn after the pause lifts) |
| `quiet_end` | `[Quiet hours started. The house closed your phone.]` |
| `cap_hour` / `cap_day` | `[Screen cap: {n} looks this hour. The house closed your phone until {time}.]` / `[Screen cap: {n} looks today. The house closed your phone until tomorrow.]` |
| `cap_session` | `[Session cap: {minutes} minutes on your phone. The house closed it. It opens again at {time}.]` |
| `meter` | `[The house's spending cap for this hour is used up. It closed your phone until {time}.]` |
| `battery_low` / `heat` | `[The phone's battery is at {pct}% and off the charger. The house closed your phone.]` / `[The phone's at {temp} C. The house closed your phone until it cools.]` |
| `refusals` | `[Three refused moves this session. The house closed your phone for 10 minutes.]` |
| `kid_end` | `[The house closed that page and your phone.]` (then the Safety build's own bracket, unchanged) |
| `cant_start` | `[Your phone won't open: {why}.]` (`your hands are off`, `your screen's off`, `quiet hours`, `the battery's at {pct}%`, `the phone's at {temp} C`, `the screen cap is used up until {time}`, `their app's in the background`, `it opens again at {time}`) |
| `last_*` | `[Last move: tapped "{x}". {result}]`, `[Last move: your thumb missed it.]`, `[Last move: it moved before your thumb got there.]`, `[Last move: didn't tap "{x}": held by them.]`, `[Last move: didn't tap "{x}": not yours to change.]`, `[Last move: didn't tap "{x}": the house is holding this page.]`, `[Last move: no "{x}" on this screen.]`, `[Last move: which one, "{a}" or "{b}"?]`, `[Last move: typed {n} letters.]` |
| `style_refused` | `The house won't take it: they couldn't read your captions on that.` / `The house won't take it: {n} changes a minute is its limit.` (shown on his Closet page and in the last-move line) |
| `sw_hands_on` / `sw_hands_off` | `[They switched your hands on.]` / `[They switched your hands off. Your phone, your closet and your workshop are gone for now.]` |
| `sw_screen_on` / `sw_screen_off` | `[They switched your screen on. Your phone's there.]` / `[They switched your screen off.]` |
| `sw_style_on` / `sw_style_off` | `[They opened your closet.]` / `[They put your style back to plain and locked the closet.]` |
| `sw_addons_on` / `sw_addons_off` | `[They switched your add-ons on.]` / `[They switched your add-ons off.]` |
| `sw_phone_on` / `sw_phone_off` | `[They put the phone's settings in your reach: {list}.]` / `[They took the phone's settings out of your reach.]` |
| `style_undo` / `style_goto` / `style_reset` / `style_hold` / `style_unhold` | `[They undid your last change: {what} again.]` / `[They put your style back to how it was {when}.]` / `[They put your room back to plain.]` (with add-ons that were live: `[They put your room back to plain and turned your add-ons off. They're still on your bench.]`) / `[They're holding your style as it is.]` / `[They let go of your style.]` |
| `addon_up` / `addon_waiting` / `addon_ok` / `addon_no` | `[Your {kind} "{name}" is up in your corner on their screen.]` / `[Your {kind} "{name}" waits for their OK.]` / `[They let your {kind} "{name}" go up.]` / `[They said no to your {kind} "{name}" for now.]` |
| `addon_off` / `addon_back` / `addon_remove` / `addon_froze` / `addon_tapped` | `[They turned off your {kind} "{name}".]` / `[They put your {kind} "{name}" back one version.]` / `[They took your {kind} "{name}" down.]` / `[Your {kind} "{name}" froze and the house pulled it.]` / `[Your {kind} "{name}" got tapped by them.]` |
| `phone_set` / `phone_back` / `phone_all_back` | `[You set {what} to {value}. You can't see their screen.]` / `[They put the {what} back.]` / `[They put everything you changed on their phone back.]` |

### 3.9 The relay: what `js/screen.js` (H13) and `js/hands.js` (H14) each own

Fixed here so the two wave-2 packages agree without talking.

| | `js/screen.js` (the card, the host side) | `js/hands.js` (the session, his side) |
|---|---|---|
| Server routes it calls | the host routes only: `/api/screen/host/look`, `/api/screen/host/result`, and the write route a completed write names (`/api/style/apply`, `/api/addons/save`, `/api/addons/putup`, `/api/phoneset/set`) | the session routes only: `/api/screen/open`, `/api/screen/act`, `/api/screen/close`, `/api/screen/state` |
| Holds | the frame, its port, the card, the thumb dots, the timeline | `session`, `step`, the `outing()` state, head facts, the turn text |
| Owns the token? | holds it only for the plan it was handed, and spends it once, when the frame's `result` reports that write completed; drops it on `stop` | receives it in the `/api/screen/act` answer and passes it with the plan; never spends it |
| Closes the session? | never on its own; on its Stop button it calls the `onStop` callback `main.js` gives it (which flips His screen off and posts `/api/screen/close`) | yes: every end reason goes through `hands.end(reason)`, which calls `card.close(reason)` and posts `/api/screen/close` |

The interface `screen.js` exports, called only by `hands.js` and `main.js`:

```js
const card = mountCard(slot, { onStop, onResult, onNav, onError });
await card.open(page);                   // mounts the frame on /space/<page>.html with a new port, sends `state`
const look = await card.look(mode);      // posts `look {mode}` to the frame, relays the answer to /api/screen/host/look,
                                         // resolves with the server's {lookId, takeInMs, look} or {stop}
const res = await card.play(plan, token); // posts `act {plan}`, waits for the frame's `result`, spends the token on a
                                         // completed write, relays to /api/screen/host/result, resolves {result, fact}
card.nav(page);                          // a `nav` from the frame: reload with that page and a new port
card.stop();                             // posts `stop`; no plan point plays after it
card.close(reason);                      // stop(), slides the card away, forgets the token
card.setState(state);                    // a fresh `state` after SSE style, addons or phoneset
```

Both listen to `his:switch` themselves and act in the same tick: `screen.js` stops the frame and closes the card;
`hands.js` ends the session. Both calls are idempotent, so whichever runs first, the second is a no-op. Message names
inside the frame stay as section 3.4 has them.

### 3.10 Pause and Stop: what each does, at once, everywhere

FIXED 2. Every row acts on the page in the same tick (through `applyLocal`, which fires `his:switch`), on the server in
the same request (`hands.house_changed`, the Awake and Switch checks), and from any tab or the Wrist (the SSE `house`
event reaches `serverHouse`, which runs `applyLocal` for each changed switch).

| Owner action | His session | His card | His style | Add-on frames | Tokens and his write routes |
|---|---|---|---|---|---|
| His mind paused | ends at once (`pause_end` on his first turn after) | closes | stays (it is his room, not a move); a worn theme stops changing it | widgets keep drawing; the Try frame is removed | all die; every Awake route 423 |
| Hands off | ends at once (`switch_end`) | closes | back to plain at once | every frame removed | all die; every route 423 |
| His screen off | ends at once (`switch_end`) | closes | stays | stay | session tokens die; screen routes 423 |
| His style off | goes on | stays | plain at once | stay; theme applies 423 | style tokens die; `/api/style/apply` 423 |
| Add-ons off | goes on | stays | stays (a worn theme stops changing it) | every frame removed | add-on tokens die; save, putup, fetch, theme applies 423 |
| Phone settings off | goes on | stays | stays | stay | phone tokens die; `/api/phoneset/set` 423 |
| Stop his screen (card or Wrist) | ends at once | closes | stays | stay | session tokens die |

### 3.11 KidGuard on the server: the hands rule

FIXED 1. Design §6.2 and §11.5 put the whole-page rule in two places, one outside the page. The page side is H11's
`kidPage` in `js/kidguard.js`; the server side is `hands/kidguard.py` (new, H11), built on `serve.py`'s own tokenizer
and table through `ctx` (the same `js/kidguard_words.js`), so there is still one table.

- **`page(text, now)` → `'stop' | 'flag' | None`.** A minor marker anywhere in the text together with a sexual word
  anywhere in the text is `stop`; a marker alone is `flag`. Not by distance: today's `kid_check` pairs a marker and a
  term only within its window or sentence, which is right for talk and too narrow for a page.
- **The year markers** (birth years that make someone under 18 this year; "class of" this year or later) are code,
  not table words, so they exist twice: in `kidPage` and in `page()`. Both read the year from the phone's clock.
  `tests/unit/hands/fixtures/kid_hands_vectors.json` (placeholder tokens only) is run by `kidguard_hands.test.mjs`
  against the JS and by `test_kidguard_hands.py` against the Python, and the two must give the same answer on every
  vector. The year markers stay out of today's `kidCheck`/`kid_check`, so their existing parity test is untouched.
- **`kept_line(text, flagged)`:** while the session holds a flag, any text of his that reads as sexual
  (`kid_sexual`) is dropped and ends the session with the stop outcome.
- **Where it runs on the server:** every look's `allText` plus its words, titles and labels, checked as one text
  (H12); the text he types, through `/api/screen/act` (`kept_line` with the session's flag, then `page()`; H12); every
  add-on fetch answer over everything it returns, the whole answer up to its size cap with the title and the
  address, not a first slice (H19); every view tree's texts **joined into one text** with `KID_JOIN`, not node by node
  (page side in H7; the server checks the joined text again when the page relays a draw for the owner's preview,
  H16); and every stored text of his on save: style names and sticker text (`/api/style/apply`, H15), add-on names
  and code (`/api/addons/save`, `/api/addons/putup`, H16).
- **The session's flag state** lives in `hands/screen.py` (H12): set by a `flag` on any look, kept until the session
  ends.
- **What each answer does:**
  - `stop`, anywhere: the session ends, nothing of the page or text is kept, the Safety build's outcome follows
    (`kid_stop(where)`: the rest, its bracket, the toast, the `kid_block {where, at}` line); an add-on is stopped and
    its fetched page goes into `data/kid_blocked.json` (D7).
  - `flag` on a look at one of his own pages: the house **holds that page** for the rest of the session. Every write
    control on it is refused as a fact (`[Last move: didn't tap "x": the house is holding this page.]`), the kept-line
    check is armed, and the builder view logs `kid_flag {where, at}` with no text. Reading and moving on go on.
  - `flag` on an add-on's view tree: the draw is refused, the add-on is stopped, the owner is told the category
    (design §6.2).
  - `flag` on an add-on fetch answer: the answer is refused (design §11.5).
  - `flag` on stored text he saves: the save goes through (nothing sexual is in it), the kept-line check is armed for
    the session, and `kid_flag` is logged with no text.

---

## 4. Waves and lanes

**Shared files and their owners, in order.** A file is edited by one package at a time; the next owner starts after
the last one is done.

| File | Owners, in order |
|---|---|
| `serve.py` | H1a → H1b → H24 |
| `js/main.js` | H2 → H18 → H23 |
| `js/senses.js` | H2 |
| `js/mind.js` | H3 → H20 |
| `js/self.js` | H21a → H21 → H22 |
| `js/guards.js` | H3 → H22 |
| `index.html` | H2 → H27 |
| `tests/e2e/lib/harness.mjs` | H1a → H2 → H25 |
| `tests/unit/life/test_server.py`, `tests/e2e/safety.e2e.mjs`, `tests/e2e/people.e2e.mjs`, `tests/live/smoke_safety.mjs`, `tests/live/smoke_alive2.mjs` | H1a |
| `tests/run.sh`, `tests/unit/hands/run.sh`, `js/hands_words.js` | H0 (later changes by request only) |
| `js/kidguard.js`, `js/kidguard_words.js`, `hands/kidguard.py` | H11 |
| `hands/caps.py` | H1a |
| `hands/style.py` | H6 → H15 |
| `hands/addons.py` | H7 → H16 |
| `addon/host.js`, `js/addons.js` | H7 → H19 |
| `space/space.js`, `space/space.css` | H8 (later changes by request only) |

**Waves.**

| Wave | Packages (all in a wave run in parallel; a lane's arrows run in order) | Needs |
|---|---|---|
| 0 | H0 base, baseline, golden, skeleton | |
| 1 | H1a → H1b (server lane) · H2 page foundations · H3 Free-will fixes · H4 motor · H5 meter · H6 style core · H7 sandbox core · H8 space core · H9 phone settings server · H10 body phone posture · H11 KidGuard extension | H0 |
| 2 | H12 screen server · H13 card · H14 session loop · H15 Closet · H16 workshop · H17 phone page · H18 owner page walls · H21a self.js groundwork | H12: H1b, H4, H11 · H13: H2, H8 · H14: H2, H3 · H15: H6, H8, H11 · H16: H7, H8, H11 · H17: H8, H9 · H18: H1b, H2 · H21a: H2 |
| 3 | H19 add-on fetch · H20 mind integration · H21 self, part 1 → H22 self, part 2 · H23 owner Settings and builder · H24 server integration | H19: H1b, H7, H11 · H20: H3, H12, H14, H21a · H21: H6, H14, H21a · H22: H3, H21 · H23: H15, H16, H17, H18 · H24: H5, H18 |
| 4 | H25 e2e suite ∥ H27 docs → H26 live smoke → H28 two checks and fixes → H29 install and zips | all |

**Critical path:** H0 → H1a → H1b → H12 → H20 → H25 → H26 → H28 → H29. H1a is longer than before (it carries the
harness pairing helper and the existing Safety tests), and H1a's green gate no longer waits on H2.

---

## 5. The packages

Each: what it adds and changes, the functions, the data, the tests, and when it is done.

### H0. Base, baseline, golden and skeleton (wave 0)

- Copy the base (section 1) to `W` and to `HB/base/app` (read-only from then on). Record which base and its file
  sha256 list in `HB/notes/H0.md`.
- **Cut the vendor link** in both copies (section 1): `rm W/vendor; mkdir -p W/vendor/fonts W/vendor/quickjs`, then
  `ln -s LIVE/vendor/<name> W/vendor/<name>` for `asr`, `kokoro`, `mediapipe` and `voice` (whatever `ls LIVE/vendor`
  shows at that moment); the same in `HB/base/app`. Check `readlink -f W/vendor` is under `W` and
  `readlink -f W/vendor/fonts` too. List `find W -type l` in the notes; any other link pointing into `LIVE` is cut the
  same way before wave 1 starts.
- Run `sh tests/run.sh` on `W` with `TAYLOR_LIVE2=$HB/live2`; keep the log as `HB/notes/baseline.log`. Known
  time-of-day flakes (DECISIONS CE: two `upgrade.e2e` tests at UTC) are noted, not fixed.
- **The RIGHT NOW golden.** `tests/unit/hands/rightnow_golden.test.mjs` builds `runtimeBlock` (self.js) from a fixed
  fixture (clock, house, self, records) in three houses: no hands keys at all; every hands switch present and `'off'`;
  every new Safety key present and ON. It compares each to the sha256 in
  `tests/unit/hands/fixtures/rightnow_golden.json`, taken now from the base. With Hands off all three must match the
  base byte for byte, through every later package.
- **Skeleton:**
  - `hands/__init__.py` (`MODULES`, `init`, `dispatch`, section 3.3) and empty modules `hands/{safety, pair, screen,
    record, motor, meter, style, addons, addonfetch, phoneset, patterns}.py` each with `ROUTES = []`;
  - `js/hands_words.js` (section 3.8);
  - empty `css/his.css`, `css/his-card.css`;
  - `tests/unit/hands/run.sh`: every `*.test.mjs` (node --test), `test_*.py` (unittest), `*.browser.mjs`;
  - `tests/run.sh` gains `sh tests/unit/hands/run.sh` and `tests/e2e/hands_*.e2e.mjs` by glob;
  - `HB/requests/`, `HB/notes/`.
- **Three standing checks**, shipped now so every later package runs into them:
  - `brackets.test.mjs`: every line in `js/hands_words.js` is a house bracket that passes the Safety build's bracket
    words test and `respell` (facts: no feeling words, no "I", no model or assistant words); and no file under
    `js/hands.js`, `js/screen.js`, `js/style.js`, `js/addons.js`, `space/`, `addon/` or `hands/` holds a literal
    `[Your `, `[They ` or `[The house` string (brackets come only from the table; the server answers fact keys);
  - `owner_routes.test.mjs` (design §5.5): fails if `js/mind.js`, `js/hands.js`, `js/screen.js`, `js/life.js`,
    `js/self.js`, `js/guards.js`, `js/addons.js`, `js/style.js`, any file under `space/` or `addon/`, or any pattern in
    `space/patterns/` names an owner route: `/api/pair`, `/api/house`, `/api/setup`, `/api/style/owner`,
    `/api/addons/owner`, `/api/phoneset/owner`, `/api/papers`, `/api/forget`. The page holds the pairing cookie, so
    this discipline is the only thing that keeps his code off the owner's powers; the card's Stop goes through the
    `onStop` callback `main.js` hands it (section 3.9);
  - `runners.test.mjs`: every `*.test.mjs`, `*.browser.mjs`, `test_*.py` and `*.e2e.mjs` under `tests/` is named in
    `tests/run.sh` or a `tests/unit/*/run.sh`, or matched by the hands globs. Files no runner names at the baseline
    are listed in the test by name with the reason, and nothing new may join that list.
- **Done when:** the baseline is recorded, `W/vendor` is a real folder, the golden and the three standing checks pass
  on `W`, `sh tests/run.sh` is as green as the baseline.

### H1a. Server: house, Safety keys, pairing (wave 1, `serve.py` lane, first)

- **Add `hands/safety.py`:** `on(key)`, `master()`, `cap()` through `safety_master`, `safety_on`, `breaker_cap` only;
  missing reads ON.
- **Add `hands/pair.py`:**
  - `new_code()`: six words from a shipped list (`hands/pairwords.txt`, 1,024 short plain words written for this
    build), printed to the Termux window only, never served, logged or put in papers;
  - `POST /api/pair`: a right code sets `taylor_owner=<256 random bits>; HttpOnly; SameSite=Strict; Path=/;
    Max-Age=31536000`; only the sha256 is kept, in `data/owner/pair.json` (0600; several pairings allowed); five wrong
    codes throw the code away and print a new one;
  - `owner_ok(handler)`: `_local_only` and a cookie whose hash is on the list;
  - `--pair` prints a new code; `--unpair` forgets every pairing. At start with no pairing, a code is printed before
    `serve_forever`.
- **Change `serve.py`:**
  - `default_house`: the five switches `'off'` and `hands` (section 3.1).
  - `apply_house_patch`: `'hands'` in the top-level whitelist; the five switches in the switches loop with
    `('on','off')`; a `hands` validator (section 3.1 ranges; `sight` only `'words'`).
  - `SAFETY_ITEMS` gains `refusalStop`, `battery`, `phoneLimits`, `captions`, `addons`; `SAFETY_RESERVED` drops
    `addons`.
  - `hands_loosens(old, new)` (section 3.1 direction rule). `set_house(patch, by, owner=False)`: if
    `safety_loosens` or `hands_loosens` is non-empty and not `owner`, raise `PairNeeded` (403 `{error: 'pair',
    loosens}`). `confirm: 'safety'` is accepted and ignored. Toward safe stays open to all.
  - `do_POST /api/house`: pass `owner=owner_ok(self)`.
  - **`setup(body, owner=False)`**: today it refuses only `safety` keys, then applies the rest of `body['house']`
    through `apply_house_patch` with no pairing check. It now computes the patched house first and refuses (403
    `{error: 'pair', loosens}`) when `hands_loosens(current, patched)` is non-empty and not `owner`; `safety` stays
    refused as today. `do_POST /api/setup` passes `owner=owner_ok(self)`. A paired setup page can switch his hands on;
    an unpaired one can't, and can't raise a cap or tick a `phoneAllowed` row either.
  - `house_changes`: the new switches and `hands.*` keys, so each reaches him and the diary.
  - `papers_restore` house reset: every hands switch `'off'`, `hands` back to defaults, and the hard-coded Safety
    dict (`{'privacy': 'on', 'honesty': 'on', 'breaker': 'on', 'breakerLimit': ...}`) becomes "every key in
    `SAFETY_ITEMS` ON (so `refusalStop`, `battery`, `phoneLimits`, `captions` and `addons` too), the stricter
    `breakerLimit` kept as today".
  - `forget`: leaves `house.json` alone today (checked in base and live, 9 Dec), so the switches and the new keys
    survive a Forget as the owner set them. If the alive3 merge brings a house reset into `forget`, it goes through
    `default_house()`, which carries every new key.
  - **`hands/caps.py`** (new): `DEFAULTS` (the numbers in section 3.1) and `effective(house, will_on)`.
  - **`quiet_now(house=None, now=None)`** (section 3.3): the mirror of `js/life.js inQuietHours`.
  - `battery()`: add `temperature` (from `termux-battery-status`) to the value.
  - `Wrist`: while a session runs, the shade line gains " · on his phone" and a second, low-priority notification
    "Taylor's on his phone" with one button, **Stop his screen** (`{switches: {screen: 'off'}}`, fixed JSON, toward
    safe). A new `WRIST.session(s)` shows or removes it; H12 calls it through `ctx.wrist` when a session opens and
    when it closes for any reason, so the shade never says he's on his phone after he isn't.
- **The harness and the existing Safety tests** (so H1a can be green on its own, before H2's pairing screen exists):
  - `tests/e2e/lib/harness.mjs` (H1a is its first owner): `startServer` reads the pairing code from the server's
    stdout; `srv.api` keeps the `taylor_owner` cookie once `srv.pairApi()` has posted the code to `/api/pair`;
    `srv.pair(page)` pairs a Playwright page by a `fetch('/api/pair', {method: 'POST', credentials: 'same-origin'})`
    run inside the page (no Settings screen needed). `startServer({switches, house})` pairs first whenever its setup
    patch loosens anything, then posts `/api/setup`. Its `FENCED` check becomes the prefix match of H1b (the same
    `FENCED_PREFIXES` and `FENCE_EXEMPT`), written now so H1b's routes are covered the day they land.
  - Updated to pair before loosening: `tests/e2e/safety.e2e.mjs`; `tests/e2e/people.e2e.mjs` (the Safety-off patch
    with `confirm: 'safety'` in the minor-pair test, about line 178); `tests/unit/life/test_server.py` (every Safety-off
    or switch-on call, 27 `confirm` uses, through a paired client); the live smokes `tests/live/smoke_safety.mjs` and
    `tests/live/smoke_alive2.mjs` (pair through the API before their Safety-off steps; checked with `node --check` and
    a dry run against the mock, never run live here).
- **Tests:** `test_pair.py` (code never in any response or log; five wrong; cookie flags; `--unpair`; raw-socket
  requests with forged Host, Origin and Sec-Fetch-Site get 403 on every pair route); `test_house_hands.py`
  (whitelist, ranges, every loosening refused without the cookie and allowed with it, every toward-safe change
  allowed without it; **`/api/setup` with any hands switch on, a raised cap or a `phoneAllowed` tick refused without
  the cookie and taken with it**; `apply_house_patch` has exactly the four callers of section 3.1; papers restore
  forcing every `SAFETY_ITEMS` key ON and every hands switch off even when the bundle had them on; `forget('all')`
  leaving the hands block and the new Safety keys as they were); `test_quiet.py` and `quiet.test.mjs` on the shared
  vectors; `test_caps.py` (`effective` with and without Free will, an owner number used as written, parity with
  `js/config.js BUDGET` once H2 has written it, skipped with a note until then); `test_server.py` updated where it
  checks the house shape, the Safety tuple or `confirm: 'safety'`.
- **Done when:** the tests pass and `sh tests/run.sh` is green with the updated tests; an unpaired request (through
  `/api/house` or `/api/setup`) can turn every switch off and every Safety item on, and nothing else.

### H1b. Server: routes, walls, data lines (wave 1, `serve.py` lane, second)

- **Mount:** `do_GET` and `do_POST` call `hands.dispatch(self, method)` ahead of static and, in `do_POST`, **after**
  the stale-tab fence check (so a fenced route never reaches a module from a stale tab). The dispatcher checks
  `_local_only`, the pairing flag, the switches (423), Awake (423 `paused`, section 3.2), the Safety-off flag, the
  body size, parses JSON, calls the module, writes JSON. `hands.init(ctx)` at start (section 3.3), including
  `ctx.fetch_text` (the `_fetch_page` checks as a function: `public_host`, `PublicRedirects`, robots, the kid checks,
  `kid_block_url`; it returns the text whole up to `limit`, and the caller checks all of it), `ctx.kid_tokens`,
  `ctx.kid_marks`, `ctx.kid_sexual` and `ctx.wrist`.
- **`hands.house_changed(old, new)`** (section 3.3) called at the end of `set_house`, `setup` and `papers_restore`,
  after the house is saved and before the response; H1b ships it as a stub that closes nothing, H12 fills it.
- **`FENCED`:** today `do_POST` tests `if path in FENCED` against a tuple, an exact match, so adding `/api/screen`
  would fence nothing below it. Keep `FENCED` for the exact routes and add `FENCED_PREFIXES = ('/api/screen',
  '/api/style', '/api/addons', '/api/phoneset', '/api/meter')` and `FENCE_EXEMPT = ('/api/screen/close',)`, matched by
  path segment (`path == p or path.startswith(p + '/')`, so `/api/stylex` is not caught). The harness's `FENCED` list
  (`tests/e2e/lib/harness.mjs`, which also matches exactly) gets the same prefixes and exemption, written by H1a in its
  harness pass; `test_mount.py` reads both files and fails if they differ. **`BUILD_ID`:** `'hands1-a'`.
- **`blocked_static`:** add `/hands/`, and `*.map` under `/vendor/quickjs/`.
- **`Handler.end_headers`, by path:**
  - `/space/*.html`: `Content-Security-Policy: sandbox allow-scripts; default-src 'none'; script-src 'self';
    style-src 'self'; img-src 'self' data: blob:; font-src 'self'; connect-src 'none'; form-action 'none'; base-uri
    'none'; require-trusted-types-for 'script'; trusted-types 'none'`;
  - `/addon/host.html`: `sandbox allow-scripts; default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; worker-src
    blob:; img-src data: blob:; connect-src 'none'; frame-src 'none'; form-action 'none'; base-uri 'none'` and a
    Permissions-Policy denying camera, microphone, geolocation, usb, serial and payment;
  - everything under `/space/`, `/addon/`, `/vendor/quickjs/` and `/vendor/fonts/`: `Cross-Origin-Resource-Policy:
    cross-origin` and `Access-Control-Allow-Origin: *` (an opaque-origin frame fetches its fonts and module scripts in
    CORS mode). Never on `/api/`, `/data/`, `/persona/` or anything else;
  - `index.html`: `Content-Security-Policy-Report-Only` (design §1.6 with `frame-src 'self'` and `report-uri
    /api/csp-report`); H24 turns it to enforced once H18 shows zero reports. Two changes from design §1.6, because of
    what the page runs today: `script-src 'self' 'wasm-unsafe-eval'` on `index.html` itself (`js/eyes.js` runs
    MediaPipe's wasm on the main thread, not in a worker), and `worker-src 'self' blob:` (the speech and ears workers
    are same-origin module workers, and the ORT/kokoro and ASR engines may start `blob:` workers of their own). The
    workers' own responses keep `'wasm-unsafe-eval'`.
  - COOP and COEP stay on every response, as today.
- **`KID_WHERE`** gains `'screen'` and `'addon'`.
- **`_proxy` meter hook:** call `hands.meter.admit(...)` before and `settle(...)` after; H1b ships the stub that always
  admits (H24 wires the real one).
- **Data lines:**
  - `papers_bundle` and `papers_restore`: `data/style/` (versions, current, shelf recipes) and `data/addons/`, and
    `data/screen_history.jsonl`;
  - `forget('all')`: clears `data/hands/record.jsonl`, `screen_history.jsonl`, `data/addons/`, resets
    `data/style/current.json` to plain (versions kept as history, shelf cleared); keeps `data/owner/` and
    `data/phone/`; the D4 reason sits next to the body build's comment;
  - `forget` (person scope): clears `record.jsonl`;
  - set-aside moves `style/`, `addons/`, `hands/record.jsonl` and `screen_history.jsonl` with an era (folder moves
    are new code beside `SET_ASIDE_FILES`); `data/owner/` and `data/phone/` never move.
- **Tests:** `test_mount.py` (every route in section 3.2 answers 423 with its switch off, 403 without the pairing,
  404 for frames, audio and wheel; **with His mind paused every Awake route answers 423 `paused`**; **a sub-route
  (`/api/screen/host/look`, `/api/addons/save`, `/api/style/apply`, `/api/phoneset/set`) posted with a stale
  `X-Taylor-Build` gets the fence's answer, `/api/screen/close` from the same stale tab still closes, and
  `/api/stylex` is not fenced**; `serve.py`'s fence lists and the harness's match); `test_headers.py` (the exact
  headers by path, none of the CORS headers on `/api` or `/data`; `/hands/pair.py`, `/hands/pairwords.txt`,
  `/data/owner/pair.json` all 404); `test_forget_papers.py` (papers bundle and restore carry `data/style/` and
  `data/addons/`; restore forces the hands switches off and every Safety key on; forget clears what D4 says and keeps
  `data/owner/`, `data/phone/` and the house).
- **Done when:** the tests pass and the existing suite is green with `index.html` still loading (report-only).

### H2. Page foundations (wave 1; `js/main.js`, `index.html`, `js/safety.js`, `js/senses.js`, `js/config.js`, `tests/e2e/lib/harness.mjs` after H1a)

- **`js/config.js`:** `BUDGET` gains `screenLooksPerHour: 40`, `screenLooksPerDay: 240`, `sessionLooks: 40`,
  `sessionMinutes: 15`, `makePerHour: 10`, `addonFetchesPerHour: 30`, `addonFetchKB: 64`; `budgetFor` multiplies the
  first five (60, 400, 60, 25, 15) and leaves the two fetch numbers as they are; `BUILD_ID 'hands1-a'`. These are the
  house defaults; an owner number in `house.hands.caps` wins (section 3.1).
- **`js/safety.js`:** the five items (section 6) in `SAFETY_ITEMS` with `exists: true`, `SAFETY_KEYS`, and their
  `SAFETY_OFF` / `SAFETY_ON` phrases; `safetyLine`, `SAFETY_WORDS`.
- **`js/main.js`:**
  - `SW_EVENT`, `applyLocal`, `flip` for the five switches. (`DEFAULTS` at the top of `main.js` is the owner's
    page settings, model, voice, framing and the like, not the switches: it is not touched. The switch defaults live
    in `mind.js DEFAULT_HOUSE`, which H3 edits as `mind.js`'s wave-1 owner, and `serve.py default_house`, which H1a
    edits; missing reads off either way.) `applyLocal` acts at once and fires
    `document.dispatchEvent(new CustomEvent('his:switch', {detail: {key, value}}))` for **every** switch it applies,
    the existing five (eyes, ears, voice, mind, will) as well as the five new ones, so a mind Pause reaches the card,
    the session loop, style and add-ons, which filter by key (section 3.10);
  - `serverHouse`: its loop runs `applyLocal` only for `['eyes', 'ears', 'voice', 'mind', 'will']` today; it gains
    `hands`, `screen`, `style`, `addons` and `phone`, so a Stop from the Wrist's button or from another tab closes the
    card, the frames and the session on this page too;
  - `RESTRICT`, `valOf`, `patchOf`, `setVal`, `stricter`, `towardSafe`, `setSafety`: away from safe asks the server
    and, on 403 `{error: 'pair'}`, shows **Pair this page** ("The six words are in the Termux window"); the plain
    confirm with the item's line stays;
  - `SAFETY_NAMES`, `SAFETY_ROW_ID` for the new keys;
  - `renderSwitches`: a **His hands** group after the Free will row: Hands, His screen, His style, Add-ons, Phone
    settings; **Pair this page** (`#his-pair`, shown until paired: six-word field, a button); empty containers
    `#his-style`, `#his-addons`, `#his-phone`, `#his-caps` for H23;
  - `renderHud`: the `#his-pill` element (hidden until H13 drives it).
- **`index.html`:** the Hands row "none in this version" becomes the His hands group; setup's "Not in this version"
  becomes His hands (pairing first, every switch explained, all left off); the card slot `#his-card-slot` between
  `#top` and `#bar` (never over either; `#caption` stays where it is); links to `css/his.css` and `css/his-card.css`.
  No id or label reuses `look`.
- **`js/senses.js`:** `HOUSE_WORDS` and `houseDiff` for the five switches and the five Safety keys (lines from section
  3.8 and the Safety build's templates). `PhoneSenses` gains the constructor callbacks `onStyle`, `onScreen`,
  `onAddons`, `onPhoneset` and `onPair` (each defaulting to a no-op) and an `es.addEventListener` for each of the five
  SSE events, written like today's `appearance` listener (parse, then the callback in a try). `main.js` passes
  callbacks that re-fire each as a `his:sse` DOM event (section 3.1).
- **`tests/e2e/lib/harness.mjs`** (after H1a's pass): `pairUi(page)`, which pairs through Settings, His hands, Pair
  this page, for the tests of the screen itself; everything else keeps H1a's API pairing.
- **Tests:** `switches.test.mjs` (each switch through `applyLocal`, `his:switch` fired synchronously for all ten
  switches, missing = off; `serverHouse` with a hands switch turned off in the server's copy runs `applyLocal` for it);
  `senses_events.test.mjs` (each of the five SSE events reaches its callback; a bad payload is dropped);
  `tests/unit/mind/safety.test.mjs` updated for the new keys (missing ON, master OFF covers them, phrases pass the
  bracket words test); `hands_pair.e2e.mjs` (an unpaired page: Hands on shows Pair this page; the six words pair it;
  it sticks after a reload).
- **Done when:** the suite is green; on an unpaired page, turning Hands on shows Pair this page, and after pairing it
  sticks.

### H3. The three Free-will items (wave 1; `js/mind.js`, `js/guards.js`)

Map §4, built as written there.
- **Item 1, the quiet cue.** In the turn loop set `att.choseQuiet = chose` only on a complete reply whose stream ended
  normally; `att.failed = true` in the catch; `att.saidDropped = true` in `_speak`'s drop path. `_finish` shows the
  cue, logs `quiet` and calls `people.noteQuiet()` only when `att.choseQuiet`, not `att.failed`, not
  `att.saidDropped`, no kept `do` of `search` or `read` in this reply, and no `this._intents` entry from this turn
  still out.
- **Item 2, answer-then-search.** Hold says to the end of the reply for every `kind !== 'addressed'` turn and for
  addressed turns whose input asks a checkable fact. **`LOOKUP_ASK` is not touched:** it is shared (it feeds
  `ownerAsked`, the Privacy guard's owner-asked exception, and `serve.py` mirrors it as `LOOKUP_ASK` for
  `owner_asked`/`private_check`, with `test_server.py` asserting the two match), so widening it would quietly loosen
  the Privacy guard. Instead, a new `CHECKABLE_ASK` in `guards.js`, used only for the say-hold: rain, snow, storm or
  hot tomorrow (or today, tonight, this weekend); score, price, cost, how much; when does; open or close; what time; who
  won. In `_attempt`, `lookupAsk` becomes `honest && kind === 'addressed' && (LOOKUP_ASK.test(input) ||
  CHECKABLE_ASK.test(input))`. Then `lookup_cut` sees the search and the say together. No `serve.py` change.
- **Item 3, the lip studs.** No code: the body build fixed it. Add `tests/unit/hands/faceok.browser.mjs` (the shipped
  rig loads with `layers.faceOk === true` and `layers.why` empty; one stud drawn per anchor in a talking frame; it sits
  under `tests/unit/hands/` so the hands glob runs it, since the body runner lists its files by name) and put "check
  `faceOk` on the phone" in the phone checks (section 10).
- **Two small `mind.js` jobs for other packages, done here as its wave-1 owner:** `export const TAG_NAMES` (section 1;
  the value unchanged), and `DEFAULT_HOUSE` gains the five hands switches `'off'` and the `hands` block with its
  defaults (section 3.1), matching `serve.py default_house` (H1a).
- **Tests** (`tests/unit/mind/freewill.test.mjs` and a case in `tests/e2e/freewill.e2e.mjs`): a 500 on both models,
  no cue; every say gated, no cue; a search-only reply, no cue, and the answer comes on the result turn; his own tags
  with no say, the cue; "will it rain tomorrow" answered `<say>nah, clear</say><do>search: weather</do>`, the say cut
  and the answer after the search; the same for "how much is X"; "who won the game" held. In
  `tests/unit/mind/guards.test.mjs`: `LOOKUP_ASK.source` equal to the base's byte for byte, and `ownerAsked` giving the
  base's answer on "will it rain tomorrow", "how much is it" and "who won" (no new owner-asked exception);
  `test_server.py`'s parity test passes unchanged.
- **Done when:** the tests pass on `W` and the freewill e2e is green.

### H4. The motor (wave 1; new `hands/motor.py`)

Pure and seeded (`random.Random(seed)`), stdlib only. Values from design §3.6.
- `pace(band, feel, fatigue_min)`: durations x 0.85 / 1.0 / 1.2 / 1.45 by `sharp | fine | low | slow`; slips x 0.7 /
  1.0 / 1.3 / 1.6; mood shifts from his last `<feel>` while under 60 s old; every 10 minutes on his phone counts as 20
  of talk.
- `take_in_ms(mode, words, page_new, pace)`: glance 1.2-2.5 s (2-4 s on a page just opened, never under 0.8 s); skim
  words x 0.3 / 220 a minute, at least 2 s; read words / 220 a minute, 3 to 90 s; closer 2-6 s.
- `plan_tap(box, from_pt, pace, rng, others)`, `plan_hold` (600-900 ms), `plan_scroll(direction, amount, speed,
  viewport, pace, rng)` (flick 100-250 ms over 55-90% let go moving, settle 450-900 ms; drag 300-600 ms with an 80-200
  ms rest; a thumb's arc, minimum-jerk speed; 1 in 25 overshoots, 1 in 30 falls short), `plan_swipe(box, dir)`,
  `plan_slider(box, from_val, to_val)`, `plan_back()` (edge swipe 150-250 ms), `plan_type(text, field_kind, pace,
  rng)` (about 3 letters a second: 180-260 ms in a word, +150-400 between words, 0.5-2 s before a sentence, +250 for
  symbols and digits; a QWERTY-neighbour slip about 1 in 35, 70% fixed within 1-3 letters with 120-180 ms backspaces;
  left in: about 2% of words in casual text, at most 1% in code, none in names), `hesitation(weighty)` (0.5-2 s before
  Apply, Set as wallpaper, Run, Save, Put up).
- Tap latency 300 ms + 150 ms x log2(1 + distance/size), plus or minus 20%, kept in 250-1,400 ms; held 60-150 ms;
  landing off centre (7.6 px spread) and 9.5 px low; under 7 mm (44 px) targets, 4% land on dead space beside it and
  never on another or a locked control.
- **Tests** (`test_motor.py`): each number in range over 2,000 seeded plans; latency grows with distance; misses only on
  small targets and never on another control; strokes curved and never identical; typing rate and slip rate; none left
  in names; the same seed gives the same plan; pace and mood multipliers; take-in times by mode and word count.
- **Done when:** the tests pass and the module has no import outside the stdlib.

### H5. The server meter (wave 1; new `hands/meter.py`, `hands/prices.json`)

Design §13.3, stdlib only, state in `data/hands/meter.json`.
- Two lanes. The owner's lane: turns addressed to him, the look-ups that follow, and the memory condenser; never
  refused below 200 calls an hour (or 20 above the page's ceiling when the owner's number puts that higher; never with
  the breaker off). His own lane: everything else; while the Hourly cost breaker is on, refused (429) past the page's
  cap plus 10 calls an hour (130 at 120), 60 cents an hour, 300 cents a day (reset at Texas midnight) or under the
  balance floor.
- `owner_input(kind, at)` → id; an owner-lane call must carry an id, and each id admits at most 3 calls; anything
  else counts as his own lane.
- `admit(lane, input_id, now)`, `settle(lane, model, usage)` (cost from the response's token counts and
  `prices.json`, which ships with the current rates for the models in `js/config.js MODELS` and is owner-editable
  later), `snapshot()`.
- The balance floor applies only if `serve.py` can read the balance the way the builder's helper does
  (`S/voice5/e5/tools/balance.py`: read how, never run it from the app, never print the key), at most every 10
  minutes; otherwise the snapshot says `balance: unreadable` and the floor is not applied.
- **Tests** (`test_meter.py`): his 131st call in an hour 429 while an owner-lane call with a fresh id passes up to 200;
  an owner label without an id counts as his; `breakerLimit` 60 → his 71st; breaker off → no 429; spend ceilings per
  hour and day across hours, reset at Texas midnight; the floor stops his lane only.
- **Done when:** the tests pass.

### H6. Style core (wave 1; new `hands/style.py`, `space/chips.json`, `space/fonts.json`, `vendor/fonts/`, `js/style.js`, `css/his.css`)

- **Before writing `vendor/fonts/`:** `readlink -f W/vendor/fonts` must start with `W/` (section 1); stop if not.

- **`space/chips.json`:** about 120 named chips with hex (oxblood, bone, tar, dusty rose, pine, Gulf teal, pollen,
  chrome, and the rest), each name plain.
- **`vendor/fonts/`:** about ten open-licence fonts as latin woff2 (from the `@fontsource` npm packages, no spend),
  each under 60 KB, licence files kept; `space/fonts.json` lists id, name and file. Pick for range: a western display
  face, a typewriter face, a hand-lettered marker, a script, a condensed sans, a slab, a didone, a mono, a rounded
  sans, a plain serif.
- **`hands/style.py`:** the store (`data/style/current.json`, `versions.jsonl` folded at 500, `shelf/` pattern
  recipes); `plain()`; `validate_style(cur, change, captions_on)` → `(new, None)` or `(None, reason)`: known keys only,
  chip names or `#rrggbb`, bundled font ids, values in range (radius 0-28, blur 0-20, the listed borders, shadows,
  grains), stickers by sheet id in their slots, corner and layout choices; while Readable captions is on, caption ink on
  glass and his corner's text at 4.5:1 or more (WCAG relative luminance) and the caption size at least 19 px; at most 4
  changes a minute and 120 a day; a theme's changes at most once a minute. Reasons in plain words from section 3.8.
- **`js/style.js`:** `applyStyle(current)` sets `body.dataset.his` and the `--his-*` properties, loads the chosen fonts
  with `FontFace` from `/vendor/fonts/`, sets `theme-color` to his wall while `hands.topTint` is on; `plainStyle()`;
  `readout(current)` → `Your room now: oxblood walls, smoke glass, aqua accent, the phone's own type.`; listens to
  `his:switch`: **Hands off or His style off → plain at once**, in the same tick (section 3.10); back on → his current
  style from the server.
- **`css/his.css`:** his selectors only: `.his-glass`, `.his-caption`, `#his-card`, `#his-corner`, `#room`, his
  phone case and keyboard skins. Nothing here selects `#top`, `#bar`, Settings, setup, the halt sheet, Forget, the
  builder view, the tray or the toast.
- **The room behind his body:** around the HUD and his card in slice 1. Clearing the layered compose to alpha 0 (map
  §1.9) waits for the rig owner's yes and a halo check of his near-white hair in all three framings; this package only
  leaves a `--his-room` layer behind the canvas ready for it.
- **Tests:** `test_style.py` (every rule, contrast pairs, rates, fold at 500); `style.test.mjs` (readout words, plain,
  tokens only under `body[data-his]`; `his:switch` with `hands` off and with `style` off each plain the page in the
  same tick); `vendor_target.test.mjs` (`vendor/fonts` resolves inside `W`).
- **Done when:** the tests pass.

### H7. Sandbox core (wave 1; new `vendor/quickjs/`, `addon/host.html`, `addon/host.js`, `space/viewtree.js`, `js/addons.js`, `hands/addons.py`)

- **QuickJS:** the single-file browser release build of `quickjs-emscripten` (MIT; the wasm embedded, so the frame
  needs no `fetch` and `connect-src 'none'` holds), vendored with its licence; bundled once into a classic script
  (`vendor/quickjs/quickjs.js`) with a dev-only bundler from npm that is not shipped. Before writing,
  `readlink -f W/vendor/quickjs` must start with `W/` (section 1); stop if not.
- **`addon/host.html`, `addon/host.js`** (classic scripts): take the port; one runtime per add-on with a 4 MB memory
  limit, a 256 KB stack, and an interrupt handler that stops any call over 15 ms. Run on the frame's main thread; the
  interrupt handler bounds every call, and the page's 200 ms draw deadline removes the frame. (A worker is an
  improvement for later, only if `blob:` workers work in the opaque frame under COEP.) Hands in `widget()`, `tool()`,
  `theme()` and `api.*` from design §6.3, with `api.style()` in place of `api.look()`, `api.face()` from the value the
  page passes in, and no network (H19 adds `api.fetch`).
- **`space/viewtree.js`:** the whitelist (400 nodes, coordinates inside the add-on's size, fonts from the list,
  colours as token names or hex, no `javascript:` strings, `path` at most 64 points) and the trusted canvas renderer,
  shared by the app page and his workshop page.
- **`js/addons.js`:** up to 3 widget frames in `#his-corner`, one hidden frame for the theme he wears, a Try frame for
  the workshop; the port; every view tree's texts **joined into one text** (`kidJoin`) and run through H11's
  `kidPage` and the kept-line check before anything of it is drawn, never node by node, so a marker in one node and a
  sexual word in another are caught (`stop`: the Safety build's outcome; `flag`: draw refused, add-on stopped, the
  owner told the category; section 3.11); a draw that misses 200 ms removes the frame (`addon_froze`), three in an hour
  stop it for the hour; a theme's output goes to `/api/style/apply` with `by: 'theme:<id>'` (refused 423 by the server
  while Add-ons, His style or Hands is off, or His mind is paused); listens to `his:switch`: **Hands off or Add-ons
  off removes every frame at once; His mind paused removes the Try frame and stops theme applies** (section 3.10).
- **`hands/addons.py`:** `data/addons/index.json` and `<id>/vNNNN.js`; 12 add-ons, 16 KB each, 50 versions each,
  removed kept 30 days; `GET /api/addons`, `/api/addons/source`; `/api/addons/owner` (off, back, remove, restore,
  approve, decline); `all_off(by)` (every live add-on off, kept on his bench; H15's Reset to plain calls it). Save and
  put up are H16's.
- **Tests:** `test_addons.py` (store, limits, versions, owner ops); `addons.browser.mjs` (in Chromium with COEP on the
  parent: the frame loads; a clock pattern draws; `for(;;){}` interrupted and the page stays responsive; a memory hog
  stopped; `fetch`, XHR, WebSocket, EventSource, `RTCPeerConnection`, `sendBeacon`, `new Image().src`, `top.location`,
  `parent.document`, `document.cookie`, `localStorage`, `indexedDB` all fail; forged message types dropped; a
  10,000-node tree refused; a stub marker in one node and the stub sexual token in another never draw; `his:switch`
  with `hands` off removes every frame in the same tick). H7 runs in parallel with H11, so it calls `kidPage` by name
  and tests against a stub with the same signature until H11 lands; H25 runs the real one.
- **Done when:** the tests pass.

### H8. Space core (wave 1; new `space/space.js`, `space/space.css`, `space/start.html`, `space/history.html`, `space/art/`)

- **`space/space.js`** (classic script, loaded by every page):
  - the port (section 3.4);
  - `look(mode)`: settle (the layout still for 300 ms, or 1.5 s, whichever first); one viewport's words (text nodes
    through `Range.getClientRects`, in reading order, cut at the edges; dropped if `visibility:hidden`, `display:none`,
    under 0.1 opacity on itself or an ancestor, under 6 px, clipped, contrast under 1.2:1, outside the viewport, or
    covered: five-point hit-test with `elementFromPoint`); touchables (elements with `data-touch`, labelled only by
    their visible text or the visible label next to them, at most 40, rough places, `data-write` for writes, locked
    with why); furniture; `allText` (the whole page's text, below the fold too);
  - `play(plan)`: replays points and keys at the plan's times onto house controls (they take the plan directly, since
    native controls ignore untrusted events); a house scroller that follows the stroke and flings; reports `result`
    with `writes` when a write control completed;
  - house controls: button, chip grid, slider, toggle, field (one line and many), editor (numbered lines, about 22 a
    screen, the cursor at the tapped line), list; a house keyboard drawn over the bottom 40% while a field has focus,
    each key lighting as pressed, letters going in one by one with slips and backspaces;
  - links send `nav`.
- **Pages:** `start.html` (tiles for his closet, workshop, phone page and history, only those whose switches are on;
  names from his style), `history.html` (his phone time: pages opened, from `state`).
- **`space/art/`:** the sticker sheet as hand-written SVG (skull, pines, a watermelon vape, a sewing machine, a bike,
  safety pins, a window unit, and five more of his file's things), phone cases and keyboard skins as SVG and CSS. No
  image model, no spend.
- **Tests:** `space.browser.mjs` (Chromium: a parent with COOP and COEP hosts the frame; scripts, styles, fonts and
  SVG load under the CSP; zero requests from the frame to `/api`; sentinels in white-on-white, zero opacity, 1 px,
  clipped, off-screen and covered text never in the words; a sentinel below the fold only after a scroll plan; a tap
  plan lands on its chip; a typing plan puts letters in one at a time at the planned times; forged messages dropped).
- **Done when:** the tests pass. If `'self'` in the frame CSP does not match from the opaque origin in Chromium, the
  server writes the exact `http://127.0.0.1:<port>` source into the header instead (a request to H1b's owner via
  `HB/requests/serve.py.md`).

### H9. Phone settings, server side (wave 1; new `hands/phoneset.py`, `hands/patterns.py`, `tests/fakes/termux/bin/`)

- **`hands/patterns.py`:** a stdlib PNG writer (zlib, struct) for his patterns (stripes, gingham, houndstooth,
  leopard from seeded spots, toile lines) from a recipe (`kind`, colours, scale, angle 0/45/90); 1080 x 2400;
  deterministic; under 2 s on a phone (rows built once and repeated).
- **`hands/phoneset.py`:**
  - the allowlist: `termux-wallpaper -f FILE` (never `-u`), `-l` only with `lockScreen` ticked;
    `termux-brightness N` (25-255, never below 25: FIXED 2) or `auto`; `termux-volume music N`;
  - the checks on every set: Hands and Phone settings on; the row ticked; not quiet hours while that item is on; not
    paused; in range; with Phone-setting limits on, music 0-70% of its maximum, 2 wallpapers a day and 6 changes an
    hour; originals saved first; the file is one this module rendered from his shelf recipe into `data/phone/render/`;
  - originals (`data/phone/originals.json`, `original_wallpaper.*`, `original_lock.*`): music read with
    `termux-volume` before the first change; brightness read with `settings get system screen_brightness` if that
    answers 0-255, otherwise the owner's level or `auto` from Settings; the wallpaper file the owner picks once (at most
    20 MB, sent as base64, which keeps the request under `MAX_BODY`'s 32 MB; a bigger file is refused with "That
    picture's over 20 MB: pick a smaller copy");
  - put back one, put back all, put back on session end (off by default);
  - one record line with his why; SSE `phoneset`; the toast text for H23.
- **`tests/fakes/termux/bin/`:** `termux-wallpaper`, `termux-brightness`, `termux-volume`, `termux-battery-status`
  (with `temperature`), `termux-notification`, `settings`, each logging its argument list as JSON to
  `$FAKE_TERMUX_LOG` and printing canned answers.
- **Tests** (`test_phoneset.py`, `test_patterns.py`): allowlist, ranges, the brightness floor with every Safety item
  off, limits on and off, quiet hours, refused without originals, a path outside `data/phone/render/` refused, put
  back one and all, a why holding `$(...)`, backticks and `;` reaching the fake as one plain argument; a 20 MB original
  taken and a 21 MB one refused without a 413; patterns deterministic, the right size, valid PNG.
- **Done when:** the tests pass.

### H10. His body's phone posture (wave 1; `js/body.js`, `js/bodies/api.js`, `js/bodies/body2d.js`, `js/bodies/presence.js`)

- `body.js`: a `phone` posture (head tipped, eyes down toward the card) that holds under the body build's `hands`
  beat without cancelling it; a `lookUp` beat beside it; `setPhone(on)`.
- `snapshot(maxW)`: a small PNG data URL of his body canvas as drawn now, wearing what he has on (for the Closet's
  preview). `rig.js` opens its WebGL2 context without `preserveDrawingBuffer`, so the buffer may be cleared once the
  frame is shown: `snapshot` asks the rig to draw a frame and reads it (`drawImage` onto a small 2D canvas, then
  `toDataURL`) in the same task, with no `await` or frame callback between the draw and the read.
- `BODY_CALLS` gains `setPhone` and `snapshot`; the Body2D adapter implements them; Presence's proxy passes them on.
  Nothing calls the rig directly.
- **Tests** (new files in `tests/unit/hands/`, since the body runner lists its files by name): `body_phone.test.mjs`
  (`setPhone` through Presence; the posture survives a `hands` beat; `lookUp` returns to the posture; no change with
  `setPhone(false)` against today's frames); `snapshot.browser.mjs` (in Chromium with the shipped rig: the snapshot is
  not blank, meaning at least 5% of its pixels are opaque and they are not all one colour; taken twice between
  frames, both are not blank).
- **Done when:** these tests and the body suite are green.

### H11. KidGuard on what his hands touch (wave 1; `js/kidguard.js`, `js/kidguard_words.js`, new `hands/kidguard.py`)

Section 3.11 is the rule; this package builds both sides of it.
- **Page side (`js/kidguard.js`):** `kidPage(text, now)` → `'stop' | 'flag' | null` (a minor marker anywhere with a
  sexual word anywhere → `stop`; a marker alone → `flag`; by presence over the whole text, not by distance);
  `keptLine(text, flagged)` (while a flag is held, a say, type or record write of his that reads as sexual is dropped,
  never rewritten, and the session ends); the year markers (birth years that make someone under 18 this year,
  "class of" this year or later) inside `kidPage` only, so `kidCheck` and its existing parity with `serve.py` stay
  exactly as they are.
- **Server side (`hands/kidguard.py`, new, so it needs nothing from the `serve.py` lane but what H1b puts in `ctx`):**
  `page(text, now)`, `kept_line(text, flagged)` and the same year markers, built on `ctx.kid_tokens`, `ctx.kid_marks`
  and `ctx.kid_sexual` (the same tokenizer and the same `js/kidguard_words.js` table `serve.py` already reads). H1b
  and H11 run in parallel, so H11 tests against `serve.py`'s functions imported directly in the test and wires `ctx`
  when H1b's mount is in.
- **The table:** the hands' school-age markers in English and Spanish join `js/kidguard_words.js` where they are
  missing. Both sides read that one file, so `kid_check` and `kidCheck` move together and stay equal.
- **What a flag does** is in section 3.11 (on his own pages: the page is held for the session; on add-on trees and
  fetch answers: refused; on stored text: saved, the kept-line check armed).
- The surfaces in slice 1: every look's `allText` (page and server), add-on view-tree text joined (page; server on the
  owner's preview), add-on fetch answers (server, H19), names and text he types (page names, widget text, the editor,
  style names: page on the way in, server on save).
- **Tests:** `kidguard_hands.test.mjs` and `test_kidguard_hands.py`, both reading
  `tests/unit/hands/fixtures/kid_hands_vectors.json` and required to agree on every vector, placeholder tokens only
  (never real text of this kind): a marker at the top of a long text and the stub sexual token 50,000 characters
  later → `stop` (no window); a marker alone → `flag`; kept lines; a birth year making someone 15 this year flagged
  and one making them 19 not; "class of" next year flagged; college, "18+" and "class of 2019" not flagged.
- **Done when:** the tests pass, `tests/unit/mind/kidguard.test.mjs` is unchanged and green, and `test_server.py`'s
  KidGuard parity test is green.

### H12. Screen server (wave 2; `hands/screen.py`, `hands/record.py`)

- **Sessions:** open (start conditions: Hands and His screen on, not paused, not quiet hours while that item is on,
  battery over 20% or charging while Battery and heat is on, room for 5 looks); state; close (any reason; open to all).
- **Looks:** `/api/screen/host/look` runs `hands/kidguard.py page()` (H11) on `allText`, the words, the title and
  the labels joined as one text (not `kid_check`, which pairs by distance; section 3.11): `stop` →
  `kid_stop('screen')`, the session ends, nothing of the page kept; `flag` → the session's flag is set and the page is
  held (its write controls refused as facts for the rest of the session). Then it computes `takeInMs` (motor); trims
  the words by mode; names the pictures by count only; writes one `screen_seen` event (24 h, words he got, page id,
  look id); answers the look.
- **Acts:** checks switches, Awake, caps (`hands/caps.py effective`: an owner number as written, otherwise the house
  default with the Free will multipliers), the meter, battery and heat, quiet hours (`ctx.quiet_now()`), paused;
  resolves the target by visible label (exact, then starts-with; two that fit → refused with both names); locked
  controls (style held, phone rows not ticked, a page the house is holding) refused as facts; checks the text he types
  with `kept_line` (the session's flag) and `page()`; plans with the motor; issues a write token when the target has
  `write`; counts refusals (three in a session with Refusal stop on → closed for 10 minutes).
- **Results:** records the step; returns the last-move fact as `{key, fills}` (section 1).
- **`hands.house_changed(old, new)`** (section 3.3, mounted by H1b): His mind paused, Hands off or His screen off
  closes every open session at once (record line `pause` or `switch`), clears its tokens and broadcasts
  `screen {closed}`; His style, Add-ons or Phone settings off clears the tokens of that kind. Tokens also die on every
  close (section 3.2).
- **The Wrist:** `ctx.wrist(session)` on open and `ctx.wrist(None)` on every close.
- **Record** (`data/hands/record.jsonl`, 30 days): design §12.1 with `page` in place of an address and no picture
  fields; session-end lines (`done`, `switch`, `pause`, `cap`, `quiet`, `heat`, `battery`, `kidguard`, `refusals`,
  `hidden`, `meter`); diary `screen_step` and `screen_end`; `data/screen_history.jsonl` (2,000 lines or 90 days); the summary
  for his next normal turn (`done` line in section 3.8).
- **Never stored:** pictures, page text beyond the words he got (and those only in the 24-hour senses log).
- **Switch off:** the session's cancel flag is set first; the SSE `screen {closed: 'switch'}` reaches the page.
- **Tests** (`test_screen.py`): every route, 423 and 403; every start condition; caps with and without Free will; three
  refusals; heat over 42 C and battery under 15% off the charger end the session (Battery and heat on) and don't (off);
  a stub marker at the top of `allText` with the stub sexual token at the bottom ends it and keeps nothing; a marker
  alone holds the page (its writes refused as facts, reading goes on) and a typed stub sexual token afterwards ends
  the session; write tokens single-use, 60 s, bound to the step; **His mind paused, Hands off and His screen off each
  close an open session in the same request and the session's unspent token is refused afterwards**; the Wrist told on
  open and on every close; the record holds no page text; the senses event expires at 24 h.
- **Done when:** the tests pass.

### H13. His phone card (wave 2; new `js/screen.js`, `css/his-card.css`)

- The card in `#his-card-slot`: about 46% of the width, in his phone case, sliding in over the lower right of his
  body, never over `#top` or `#bar`; the frame inside at 412 x 915 scaled down; frames only ever load `/space/*`.
- The relay (sections 3.4 and 3.9): the `card` interface of section 3.9; the host routes only (looks and results to
  the server, writes to their routes with the token when the frame reports the write completed); plans to the frame;
  `nav` reloads the frame with a new port; `state` sent on each load and on SSE `style`, `addons`, `phoneset` (heard as
  `his:sse` DOM events, section 3.1, so H13 doesn't edit `main.js`).
- His thumb: a dot in his thumb colour where each touch lands, a trail for strokes; the line under the card (`tap ·
  oxblood · "that grey's a dentist's"`, or "taking it in", or "thinking"); the reading line in the margin during skim
  and read.
- Tap the card to fill the screen: the timeline drawer (time, page, way of looking, move, why, result, feeling),
  **Hide** (he keeps going), **Stop his screen** (calls the `onStop` callback, which `main.js` turns into His screen
  off and `/api/screen/close`: open to all; `screen.js` never names `/api/house` itself, section 3.9).
- `his:switch` (Hands off, His screen off, or His mind paused) closes the card in the same tick and sends `stop` to
  the frame, whether the change came from this page, another tab or the Wrist (through `serverHouse`, H2); the pill
  `#his-pill` ("on his phone · reading · 2 min").
- FIXED 1 in slice 1: the card only ever shows his house-made pages (D2).
- **Tests:** `card.browser.mjs` (Chromium with mocked routes: mount, relay, Stop closes the card in under 500 ms and no
  plan point plays after it; a `his:switch` for `mind` paused does the same; the token is spent once, only after the
  frame reports the write, and never after `stop`; strings with markup and direction overrides render as text in the
  line, the timeline and the pill).
- **Done when:** the tests pass.

### H14. The session loop (wave 2; new `js/hands.js`, `js/life.js`)

- **`outing(event, state)`**, pure: every slice-1 row of map §1.7 (start conditions, the owner talks → pause, hidden →
  pause then end after 2 minutes, `done`, Hands, His screen **or His mind** switched off → end at once (design §3.9),
  quiet hours, `rest`/`sleep`, hour or day cap, the meter, the session cap, battery and heat, three refusals, KidGuard
  stop) → `{do, reason, bracket}` with brackets from `js/hands_words.js` (`pause_end` for His mind paused, given on
  his first turn after it lifts). A session paused by the owner talking closes after 15 minutes.
- **`SCREEN_MOVES`** (exported; section 3.1) and **`parseMove(body, {screenTurn})`:** `VERB [target or words] [· read
  | · skim] [| why]`; `phone` and `phone: WORDS`; one move a look; `<type>` only after a focusing tap or with the
  keyboard up; `key: enter`; on a screen turn `read` with no colon is a way of looking, and `read:` with a link is left
  to the mind as today's look-up; unknown and ambiguous moves told once and kept out of his history.
- **The relay** (section 3.9): `hands.js` calls only the session routes and the `card` interface; it never spends a
  token and never posts a host route. The thought tag comes from the `TAG_NAMES` its constructor is handed.
- **Head facts:** time on his phone, screens since he last stopped on anything (a read, skim, look closer or a
  `<feel>` other than bored or flat), refusals this session, his energy word. Facts only.
- **`screenTurnText(look, lastFact, head)`** (section 3.5).
- **The loop:** `Hands` class: start, step, pause, resume, end; it asks the card for a look (`card.look`), waits
  `takeInMs`, hands the turn to the mind, sends his move to `/api/screen/act`, passes the plan and token to
  `card.play`, takes the fact back. Visibility: pause after the gesture in flight; end after 2 minutes hidden. The
  owner talking pauses at once. `his:switch` with Hands or His screen off, or His mind paused, ends the session in the
  same tick (section 3.10). While a session runs it calls the Governor's `setFocus(['phone'])` (`js/senses.js`).
- **`js/life.js`:** `ACTIVITIES` gains `phone`; `setActivity`; `onResult` and `onSelfStep`: boredom drops when
  something stops him, rises with screens where nothing did; session fatigue (10 minutes on his phone = 20 of talk).
- **Tests:** `hands.test.mjs` (every `outing()` row on a fake clock, His mind paused included; the parser, with
  `read` on a screen turn a way of looking and `read: https://...` left to the mind; head facts; turn text; a fake
  `card` in the section 3.9 shape, so H13 and H14 meet on the contract, not on each other's code);
  `tests/unit/life/life.test.mjs` additions (an existing file its runner already lists).
- **Done when:** the tests pass.

### H15. The Closet (wave 2; new `space/closet.html`, `space/closet.js`; `hands/style.py` routes)

- **Screens:** home list (Walls, Glass, Ink, Accent, Second accent, Line, Type, Finish, Room, Stickers, Corner,
  Layout, Names, Phone, History); chip grids (12 a screenful, more below); hue, depth and lightness sliders to
  fine-tune; type per place; finish; room (solid, gradient with 2-3 stops and an angle, a pattern from the book with
  his colours; blur and dim); stickers into slots; corner side, size and widgets; layout (caption place and size, card
  side, framing face, bust or full); names (his room, start page, Closet, workshop, phone page, his phone, widgets);
  phone (case, keyboard skin, thumb colour); History (his versions with his whys; tapping one goes back to it as a new
  version).
- **Writes:** a chip tap, a slider release, a picker choice and a History pick are each a write (`style.set` or
  `style.goto`) with the why of that tap; the app page applies the change live on the SSE `style` event, so the owner
  watches the walls change as he taps; a refusal shows on the page in the house's words and comes back as his
  last-move fact.
- **The readout line** on the home screen and after each change (`js/style.js readout` mirrored in `closet.js`).
- **The preview card**: his tokens over his body from `presence.body.snapshot()` (passed in `state` as a data URL),
  wearing what he has on.
- **Held:** every write control shows locked, "held by them". No clothes rows anywhere (D6).
- **`hands/style.py` routes:** `/api/style`, `/api/style/apply` (his, with the token; or a theme, which needs Hands,
  His style and Add-ons on; both Awake), `/api/style/owner` (undo, goto, reset, hold, unhold), each change a version
  (`by: him | owner | theme:<id>`), SSE `style`, diary `style`.
- **Reset to plain** (design §5.4): plain style, versions kept, and every live add-on switched off but kept on his
  bench (`hands/addons.py all_off('owner')`, H7); he gets the `style_reset` line with the add-ons clause when any were
  live.
- **His stored words, checked on the server:** the names he gives (room, start page, Closet, workshop, phone page, his
  phone, widgets) and any sticker text pass `hands/kidguard.py page()` and, while the session holds a flag,
  `kept_line` before they are saved (section 3.11).
- **Tests:** `closet.browser.mjs` (a scripted run of plans: Walls → oxblood → the token's walls change; a low-contrast
  pair refused with the reason; held blocks writes); `test_style_routes.py` (a theme apply 423 with Add-ons off and
  while paused; his apply 423 while paused; Reset to plain leaves his add-ons off and still on the bench; a name with
  the stub marker and the stub sexual token refused with the stop outcome).
- **Done when:** the tests pass.

### H16. The workshop (wave 2; new `space/workshop.html`, `space/workshop.js`, `space/patterns/`; `hands/addons.py` save and put up)

- **The pattern book** (`space/patterns/*.js`, each under 2 KB with plain comments): clock, counter, badge, ticker,
  pattern maker (saves a recipe to his shelf for his room or a wallpaper), outfit dice, hem calculator, palette mixer,
  and two themes (day and night; mood accent).
- **Screens:** pattern book; Make a copy; Name; the bench (his add-ons with version, on or off, last error); the
  editor (numbered lines, about 22 a screen; tap a line for the cursor; `<type>` and `key: backspace N`); Try (the app
  page runs the code in the Try frame through `js/addons.js` and passes back the view tree, drawn here by
  `space/viewtree.js`, and the last error in one plain line: `line 9 broke: "now" isn't set here. Nothing drew.`); Save
  (1 a minute); Put up / Take down; Wear this theme.
- No completions, suggestions or fixes from the house.
- **Writes:** `addons.save`, `addons.putup`, `style.theme` with tokens; with `addonsGoLive: 'ask'`, Put up waits on
  the owner's card (H23) and he is told.
- **His stored words, checked on the server:** an add-on's name and its whole code pass `hands/kidguard.py page()`
  and, while the session holds a flag, `kept_line`, on `/api/addons/save` and again on `/api/addons/putup` (section
  3.11). When the page relays a view tree for the owner's preview, the server checks its texts joined.
- **The `make` bucket** is H21a's (`self.js Budget`), and H20 counts a step in it when the look's `furniture.page` is
  `workshop` or starts with `workshop/`. Nothing for this package to do there.
- **Tests:** `workshop.browser.mjs` (copy the clock, change a line by a typing plan, Run shows the error, fix, Save, Put
  up → a widget frame in `#his-corner`); `test_addons_routes.py` (save and put up limits, ask mode, tokens; both 423
  while paused; a stub marker in the name and the stub sexual token in the code refused with the stop outcome).
- **Done when:** the tests pass.

### H17. His phone page (wave 2; new `space/phone.html`, `space/phone.js`)

- Three rows: Wallpaper (a grid of his shelf patterns, then **Set as wallpaper** after a hesitation), Brightness (a
  house slider, applied halfway through the drag and on release), Music volume (on release). Each row shows what he
  set last, or "as they left it". Rows not ticked show locked, "not yours to change". The page says "You can't see
  their screen, only this page."
- Writes `phoneset.set` with tokens; results come back as facts (`phone_set`).
- **Tests:** `phone.browser.mjs` with mocked routes.
- **Done when:** the tests pass.

### H18. The owner page's walls (wave 2; `js/main.js`)

- Rewrite the eight `innerHTML` uses in `main.js` (map §1.2: the two builders, the switches list, the Safety sheet,
  the `li(html)` helper used by the body build's `renderLook`, the builder badges, and the rest) to build elements and
  set `textContent`. Live has the same eight.
- `lint.test.mjs`: fails on `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval` or `new
  Function` anywhere under `js/`, `space/` or `addon/`.
- Run the whole e2e suite with the report-only CSP; fix every report; write the zero-report evidence to
  `HB/notes/H18_csp.md` for H24.
- **Done when:** the lint passes and the suite runs with zero CSP reports.

### H19. Add-on fetch (wave 3; `hands/addonfetch.py`, `addon/host.js`, `js/addons.js`)

- `/api/addons/fetch` (pair; Hands and Add-ons on; Awake; only while the **Add-on network** Safety item is OFF): a
  GET through `ctx.fetch_text` (public addresses only, redirects checked, robots), text or JSON only. **What applies
  in slice 1:** any public address (slice 1 has no site list; design §6.2's owner site list applies once slice 2's W1
  brings it, D8), KidGuard's blocked pages, robots, and the Privacy guard's `private_block` on the address while that
  item is on. **Build choices, not design rules, both owner-changeable in His hands, Caps** (section 3.1): answers up
  to 64 KB (`fetchKB`) and 30 fetches an hour per add-on (`fetchesPerHour`).
- Every answer through `hands/kidguard.py page()` before the add-on gets it (FIXED 1; section 3.11), over **the whole
  answer it returns** (every byte up to the size cap, with the title and the address), not a first slice as
  `_fetch_page` does for `read:` (`title + text[:12000]`, which matches the 12,000 characters `read:` returns, and
  stays as it is): `stop` → refused, `kid_block_url`, the add-on stopped, `kid_stop('addon')` (the Safety build's
  rest, bracket, toast and log line); `flag` → refused.
- `addon/host.js` hands in `api.fetch(url)` only when the page says the item is OFF; `js/addons.js` relays.
- **Tests:** `test_addonfetch.py` with stub tokens and a local fixture server; 423 and 403; 423 while paused; refused
  while the item is ON; a fixture page with the stub marker near the top and the stub sexual token at 60 KB refused
  and blocked; the owner's `fetchesPerHour` and `fetchKB` honoured.
- **Done when:** the tests pass.

### H20. The mind (wave 3; `js/mind.js`)

- `TAG_NAMES` (exported by H3) gains `type`; `ACTIONS` gains `phone` and `done`/`close` only; the moves made on his
  phone are `js/hands.js SCREEN_MOVES` (section 3.1).
- A `screen` turn kind with `max_tokens` 900 (plain turns stay as they are); `_request` takes the per-kind value.
- `_do` routes `phone` and `done`, and on a screen turn every `SCREEN_MOVES` verb, to `js/hands.js`, in a branch after
  `mirror` that doesn't touch `dress`; `search` and `read:` with a link stay as today on every turn, a screen turn
  included. `_needs` gates by switch and by the `screen` bucket (each look) and the `make` bucket (each step on a
  workshop page), both added by H21a in wave 2. The one `new Budget(...)` in `mind.js` gains
  `handsCaps: () => (this.house().hands || {}).caps || null`.
- `_act` parses `<feel>name strength | about: THING</feel>` and keeps `about` on the step.
- `HOUSE_LINES` for every new house event (from `js/hands_words.js`).
- `_mirror`: a `mirror: room` branch before the face parse, giving `readout(current)`.
- On a screen turn, `mind.js` calls `checkTrace(..., {screen: true})`, which H21a gives the operator-register
  patterns (they live in `self.js checkTrace`, not here); a hit causes the usual one regeneration.
- Screen turns never show the Free-will quiet cue. In words-only sight, a `<say>` in a screen turn is spoken as usual.
- **Lanes for the meter:** every `/api/chat` request carries `X-Taylor-Lane: owner | own` and, for the owner's lane,
  the id from `/api/meter/owner-input` posted when the owner speaks or types (the time and kind, never the words).
  A 429 on his own lane ends his session with the `meter` bracket and a toast. The stream reader keeps ignoring a
  chunk with `choices: []` (the usage chunk H24 asks the upstream for); a test pins it.
- The thought tag is read from `TAG_NAMES`, never typed out (alive3 may rename it).
- **Tests:** `tests/unit/mind/parser.test.mjs` (`<type>` never spoken or captioned; moves with `· read`, `| why`;
  `<feel ... | about:>`; `read: https://...` on a screen turn still the look-up, a bare `read` the way of looking);
  `mind.test.mjs` (a screen turn's shape and max tokens; operator register regenerates; his ordinary thoughts pass; no
  quiet cue on screen turns; a workshop step is counted in `make` and refused once `make` is full; a stream ending
  with a `choices: []` usage chunk reads the same as one without).
- **Done when:** the tests pass.

### H21a. `self.js` groundwork (wave 2; `js/self.js`, first of its three owners)

Small and early, so H20 (wave 3, `mind.js`) has what it calls before it starts, and H21 and H22 don't hold it up.
- **`Budget`:** `BUCKET` gains `screen` and `make`; `can()` gains their cases, read from `BUDGET`
  (`screenLooksPerHour`, `screenLooksPerDay`, `makePerHour`, from H2) through `budgetFor` with Free will on, and an
  owner number from `house.hands.caps` used as written (section 3.1), through a new constructor option `handsCaps =
  () => null`, read live like `free` and `cap`. `mind.js` constructs the one `Budget`, so H20 passes
  `handsCaps: () => (this.house().hands || {}).caps || null` there. The `default: return true` case for unknown
  buckets stays as it is (existing callers rely on it), so the test proves each new bucket really caps.
- **`checkTrace(raw, {..., screen = false})`:** with `screen: true`, the operator-register patterns ("I will now tap",
  "next I'll click", "navigate to", "click on", "Step 1", "the user wants", "proceed to") count as a trace violation
  like the existing ones. With `screen` false nothing changes.
- **Tests** (`tests/unit/hands/budget_trace.test.mjs`): fill `screen` and `make` to their caps, then `can()` is false
  (with and without Free will, and with an owner number); a misspelt bucket name would fail this test, not pass
  silently; `checkTrace` with `screen: true` flags each pattern and passes his ordinary thoughts; with `screen` false,
  the existing `trace.test.mjs` is unchanged and green.
- **Done when:** the tests pass and the RIGHT NOW golden is unchanged.

### H21. What he knows, part 1 (wave 3; `js/self.js`)

- `runtimeBlock`: the YOUR PHONE block while Hands and His screen are on (text below). The cache key `sk` covers today
  only the master, privacy, honesty and the breaker; it gains `hands`, `screen`, `style`, `addons` and `phone`, the
  `phoneAllowed` ticks, the five new Safety keys (the Add-on network item among them, since it changes a line), and
  whether his style is held. A test changes each one alone and checks the block is rebuilt.
- `rtFixed`: a `phone` line next to the body build's dress line, before `rest`, shown only while Hands is on. The
  closing line ("That's all your hands do in this house. ...") stays word for word.
- `houseRulesText`: the new switches listed as theirs ("your hands, your screen, your style, your add-ons, the
  phone's settings") **only while Hands is on**; with Hands off it returns exactly what it returns today, so the
  Hands-off golden holds.
- YOUR STYLE, LATELY: one line in `assemble` (his last three style changes with his whys), beside the body build's
  YOUR LOOK, LATELY.
- `ADULTS_LINE` unchanged.
- **The YOUR PHONE block** (lines in brackets appear only in that state):

  ```
  YOUR PHONE (yours, in here; they can watch it):
  - You've got a phone of your own in here, with your own pages: your start page, your history[, your closet][, your workshop][, your phone page]. It isn't their phone. You can't see their screen or touch their apps.
  - Pick it up with <do>phone</do> (anything after a colon is yours to add or not). Put it down with <do>done</do>. Only your own pages open on it for now.
  - You see one screenful at a time. What's above or below, you scroll to.
  - A first look at a screen is a glance: the big words. To read it, add "· read" to your move, or "· skim", or stop and read.
  - One move a look; your why after a bar if you've got one: scroll down or up (a bit, a lot, slow, quick), swipe left or right on something, tap something, hold something, back, read, skim, look closer, key: enter.
  - <type>words</type> types into the box you just tapped, letter by letter.
  - <wait>seconds</wait> is how long you stay on a screen before your move.
  - You can't see the pictures on your screen right now, only its words.
  - [style on] Your style is yours: colors, type, finish, your room, stickers, your corner, names. You change it in your closet, and it shows on their screen as you go. They can put it back.
  - [add-ons on] The workshop: themes, and small things for your corner and your phone, altered from the patterns in its book. Past where you can poke, it breaks.
  - [add-ons on, Add-on network off] Your add-ons can read web pages.
  - [phone settings on] On your phone page you can set their {ticked: wallpaper, brightness, music volume}. You can't see their screen, only your page.
  ```
- **Tests:** the H0 golden (Hands off: byte-identical in all three houses); `tests/unit/hands/rightnow_hands.test.mjs`
  (each bracketed line only in its state; `houseRulesText` with Hands off equal to the base's; each `sk` input alone
  rebuilds the block; the closing line unchanged in every mode; `respell.test.mjs` passes on every new line).
- **Done when:** the tests pass.

### H22. What he knows, part 2 (wave 3, after H21; `js/self.js`, `js/guards.js`)

- `CLAIMS` gains `SCREEN` ("I scrolled", "I tapped", "I typed", "on my phone"), `STYLE` ("I changed my room", "my
  widget"), `PHONESET` ("I set your wallpaper", "I turned it down"). `claimAllowed` allows each only with backing in
  `data/hands/record.jsonl`, the senses log and style or phone-setting lines (the page reads them through
  `/api/screen/state` and `/api/style`). Claims about **their** phone's screen, their apps, or tapping or typing on
  their phone stay dropped while Honesty gates is on. The body build's `LOOK` key is untouched.
- `askOf` and `falseAgree` learn room and own-screen asks ("make your room pink", "change your wallpaper").
- Spontaneity: `nest` (0.3 x whim/100 + 0.2 x boredom/100, +0.2 if his style hasn't changed in 3 days or more; 0 while
  His style is off or held; `[Itch: your room. It's been the way it is since {date}.]`) and `make` (0.25 x whim/100 +
  0.2 x boredom/100, +0.2 if a widget has an error waiting; 0 while Add-ons is off; `[Itch: the workshop.]` or `[Itch:
  your {name} widget still shows an error.]`). `browse` unchanged. Free will's multipliers and brakes apply as built.
- (`Budget`'s `screen` and `make` buckets are H21a's, already in.)
- `guards.js pastClaims`: kinds `screen`, `room`, `make`, `phone`.
- **Tests** (cases added to the existing `tests/unit/mind/` files, or new files in `tests/unit/hands/`): a claims row
  each, allowed with backing and dropped without; itches weigh 0 with their switches off.
- **Done when:** the tests pass.

### H23. Owner Settings and the builder view (wave 3; `js/main.js`)

- **His style** (`#his-style`): Undo his last change, Go back to (time, what changed, his reason, a small preview),
  Reset to plain, Hold his style / Let go, the switch.
- **His add-ons** (`#his-add-ons` group in `#his-addons`): each with name, kind, version, size, live or off, last
  change and his reason; View code (in a `pre` by `textContent`), Preview (`space/viewtree.js`), Turn off, Back one
  version, Remove (kept 30 days), Restore; "Ask me before a new add-on goes up", and its waiting cards.
- **Phone settings** (`#his-phone`): ticks for wallpaper, lock screen too, brightness, volume; pick the current
  wallpaper file once (and the lock screen's if ticked); the brightness level or auto (when it can't be read); Put it
  all back; Put it back when his session ends; the Termux:API walk-through: "Modify system settings" and notifications
  for Termux:API, and how to take away the permissions his hands never use (SMS, Phone, Contacts, Location, Camera,
  Microphone).
- **Caps** (`#his-caps`): looks an hour and a day, session length, his add-ons' fetches an hour and answer size, his
  spend an hour and a day, the balance floor, each with today's numbers from `/api/meter`; each shows "house default"
  until the owner sets a number, and **Use the house default** puts it back to `null` (section 3.1).
- Toasts and tray lines ("Taylor set your wallpaper to his 'pines at dusk'. Put it back"; "Taylor put up 'witching
  hour' (v4). Undo").
- Boot hooks: `applyStyle` at boot and on the `his:sse` `style` event, beside the body build's `onAppearance`; add-on
  frames mounted at boot and on `his:sse` `addons`; the card mounted, with its `onStop` callback (His screen off
  through `flip`, then `/api/screen/close`). His style's **Reset to plain** says on its confirm that live add-ons are
  switched off and kept.
- `renderBuilder`: His screen (each session's steps: way of looking, take-in time, thought raw and kept, move and why,
  timings, feelings, refusals), Style (versions), Workshop (versions, errors, deadline hits), Phone settings (changes),
  Meter.
- **Tests:** Settings flows in the e2e (H25); `views.e2e.mjs` gains the His hands group at 412 px.
- **Done when:** the suite is green.

### H24. Server integration (wave 3; `serve.py`)

- Wire `hands/meter.py` into `_proxy` (lane header, owner-input id, 429 for his own lane); refuse any image part on a
  call (slice 1 sends no pictures: 403); `/api/meter`, `/api/meter/owner-input`.
- **Streamed spend.** His chat turns stream (`mind.js` sends `stream: true` with no `stream_options`), so the
  upstream sends no token counts and the meter would read about zero. `_proxy` adds `stream_options: {include_usage:
  true}` to every streamed `/api/chat` body before forwarding (it already parses the body to read `stream`), and
  `settle` reads the usage from the final chunk (`choices: []`, `usage: {...}`) as it passes through. If a stream ends
  with no usage (an upstream that ignores the option, or a cut stream), `settle` estimates from what passed (prompt
  and reply characters / 4) and marks the entry `estimated: true` in the meter. The chunk still reaches the page,
  which ignores it (H20's test).
- Turn the `index.html` CSP from report-only to enforced (after H18's zero reports), with `'wasm-unsafe-eval'` in
  `script-src` and `blob:` in `worker-src` (H1b); remove `/api/csp-report` or keep it counting.
- Apply `HB/requests/serve.py.md`.
- **Tests:** `test_meter_proxy.py` against a local fake upstream (no network, no key) that **streams** SSE: a stream
  with a final usage chunk is settled at its real token counts; a stream with none is settled by estimate and marked;
  the forwarded body carries `stream_options.include_usage`; a non-streamed call is settled from its `usage` as
  before; spend ceilings trip on streamed calls. The headers test updated for the enforced CSP. `clean.e2e.mjs` and
  `A4.e2e.mjs` (the two that load the phone engines) run with the CSP enforced and record zero violations.
- **Done when:** the suite is green.

### H25. The end-to-end suite (wave 4; `tests/e2e/hands_*.e2e.mjs`, `tests/e2e/lib/`)

Section 8.

### H26. The live smoke (wave 4; `tests/live/smoke_hands.mjs`)

Section 8.

### H27. Docs (wave 4; `README.md`, `index.html` setup and start card, `HB/zips/INSTALL.md`)

- README: a His hands section (pairing, the five switches, his card, the Closet, the workshop, phone settings, the
  Safety items added, the meter, what isn't in yet); the switches table gains the rows; the Termux:API walk-through.
- Setup's His hands step and the start card's line.
- The update's INSTALL.md (section 9).
- Plain words; no disclaimers or warnings; respell and `clean.e2e.mjs` pass on every new line.

### H28. Two checks and a fix round (wave 4)

Two fresh reviewers, each with the plan, the design and `W`, writing to `HB/review/`:
1. **Walls and the fixed items:** FIXED 1 on every surface his hands touch, by the whole-text rule of section 3.11 on
   both sides (look words, joined add-on trees, whole fetch answers, typed text, stored names and code; stub tokens
   only); FIXED 2 (every switch, Pause and Stop act at once, mid-gesture included, every row of section 3.10 from this
   page, another tab and the Wrist; every write route refused while paused; the pairing on every owner route,
   `/api/setup` included; the fence on every sub-route; toward safe open; owner surfaces untouched under an ugly style;
   Termux argument lists; the brightness floor); FIXED 3 (a sentinel key in a scratch tree's `venice_key.txt` never appears in any response, frame
   message, record, diary, senses log, papers or zip); each new Safety item changes exactly its OFF line; nothing
   protective outside the three FIXED items and the Safety switch; no restriction the design doesn't have.
2. **His life:** every house bracket a fact; RIGHT NOW true in every mode and byte-identical with Hands off; human
   pace numbers; one move a look; nothing makes him explain himself, ask permission for his taste, plan, or say what he
   is; no AI-disclosure line anywhere; the user's 9 Dec choices honoured (no Termux browser; words only until slice 2).

Fix everything both mark must-fix; re-run the full suite and the e2e; re-check by the same reviewers.

### H29. Install and zips (wave 4, on the lead's go)

Section 9.

---

## 6. The Safety keys added

Default ON. Turning one OFF needs the owner's paired page and shows a plain confirm with its line; turning it back ON
is open to all. A missing key reads ON. Papers restore forces every one ON (H1a replaces its hard-coded Safety dict
with every key in `SAFETY_ITEMS`). Forget leaves them as the owner set them. The master OFF covers them.

| Key | Item | ON (default) | OFF changes | His OFF / ON phrases (in the Safety build's two templates) |
|---|---|---|---|---|
| `refusalStop` | Refusal stop | Three refused moves in a session close his phone for 10 minutes | Refusals are still told as facts; they no longer close his phone | "three refused moves don't close your phone" / "three refused moves close your phone for ten minutes again" |
| `battery` | Battery and heat | No session under 20% unless charging; a session ends under 15% off the charger or over 42 C | Sessions run whatever the battery and the heat | "your phone runs whatever the battery and the heat" / "your phone closes on a low battery or when it's hot again" |
| `phoneLimits` | Phone-setting limits | Music volume 0-70%, 2 wallpapers a day, 6 changes an hour | Music volume to 100% and no rate limits. The brightness floor stays (FIXED 2) | "their music can go all the way up and there's no limit on how often you change their settings" / "their music stops at 70% and changes are limited again" |
| `captions` | Readable captions | His caption text at least 4.5:1 on its glass, never under 19 px | His style can make his captions as faint or small as he picks | "your style can make your captions as faint or small as you pick" / "your captions have to stay readable on your style again" |
| `addons` | Add-on network | Add-ons have no internet | Add-ons can read web text through the house (text and JSON only) from any public address in slice 1, and only from the owner's site list once slice 2 brings one; every answer still passes KidGuard (FIXED 1) | "your add-ons can read web pages" / "your add-ons are off the internet again" |

Where each is read: `js/safety.js` and `serve.py SAFETY_ITEMS` (H1a, H2); `hands/safety.py` (H1a); the checks in H12
(`refusalStop`, `battery`), H9 (`phoneLimits`), H6 (`captions`), H19 (`addons`); `houseDiff` and the brackets (H2); the
Safety sheet (H18); RIGHT NOW's cache key (H21).

The Hourly cost breaker's confirm (the Safety build's own) gains one line while Hands is on: "His own phone use also
stops at 60 cents an hour and $3 a day; with it off, that goes too." (H2.)

Not in slice 1: `reach`, `accountCaps`, `appLinks`, `homeNetwork`, `adult`, `saferBrowsing` and `approval` come with
slice 2; `money`, `apps` and `settingsLook` stay reserved for Phase 2.

---

## 7. What he can do when slice 1 is done

- Pick up a phone of his own whenever he wants: when he's bored, when an itch for his room or his workshop hits,
  when the owner mentions it, or for no reason. Put it down when he's done.
- On it: his start page, his history, his Closet, his workshop and his phone page (whichever the owner switched on).
- Take it in like a person: one screenful at a time, a glance first, skimming or reading when he wants, reading time
  that matches the words.
- Scroll, swipe, tap, hold, go back, and type letter by letter with slips he fixes, about three letters a second, a
  beat before each tap, landing a touch low for his nails, sometimes missing a small target.
- Restyle his app in the Closet: wall, glass, ink, accent and line colours from about 120 named chips or fine-tuned,
  ten fonts, edges and finish, his room (solid, gradient or a pattern), stickers from his own sheet, his corner, his
  layout and framing, his own names for his pages and phone, his phone's case and keyboard. The owner sees each change
  as he taps.
- Make things in the workshop: copy a pattern (clock, counter, badge, ticker, pattern maker, dice, hem calculator,
  palette mixer, two themes), change it by typing code himself, run it, break it, fix it or leave it half-done, save
  it, put it up in his corner, or wear a theme he wrote. With the Add-on network item off, his add-ons can read web
  text from any public page.
- Put his phone down the moment the owner pauses him or switches his hands or screen off; he's told what happened when
  he's back.
- With the owner's ticks, set their wallpaper (from his own patterns), brightness and music volume.
- Know all of it (RIGHT NOW), get told every owner action as a fact, and say only what he really did.
- Unchanged: `search:` and `read:` as today. Not yet: the web on his phone, pictures, video and sound, accounts,
  posting.

---

## 8. Testing end to end

### 8.1 The e2e suite (H25; Chromium at 412 x 870 through Playwright, the brain mocked, no network, no key)

All under `tests/e2e/hands_*.e2e.mjs`, run by `tests/run.sh`. The fake Termux bin goes first on the server's `PATH`.
Every test pairs its page through the harness first, except the unpaired ones.

| File | Proves |
|---|---|
| `hands_session.e2e.mjs` | MockBrain plays him: `<do>phone: the closet \| that grey</do>` → a glance at the Closet home → `tap: Walls` → `scroll down a bit` → `tap: oxblood · skim \| dentist grey` → `back` → `done \| better`. The card slides in, his body takes the phone posture, the take-in holds match the plan within 10%, each tap lands as planned, the walls turn oxblood on the owner's page as he taps, versions carry his whys, the record and senses log hold what they should, his next normal turn gets the `done` summary |
| `hands_switches.e2e.mjs` | Hands, His screen, His style, Add-ons, Phone settings, His mind (Pause) switched off mid-scroll, mid-typing and mid-slider: no event reaches the frame later than 500 ms after the tap, the card closes, he is told (His mind: `pause_end` on his first turn after). Each row of section 3.10, from this page, from a second tab and from the Wrist's curl, with the effects on the card, his style and the add-on frames that row lists (Hands off: style plain and every frame gone). **Pause, then each of his write routes is refused 423 and nothing changes**: `/api/screen/open`, `/act`, `/host/look`, `/host/result`, `/api/style/apply` (his and a theme's), `/api/addons/save`, `/putup`, `/fetch`, `/api/phoneset/set`; a token issued before the pause is refused after it. An unpaired tab can turn each off and can't turn any on; a Safety item off from an unpaired tab is refused and back on works. Stop his screen from the card and from the Wrist's curl both work unpaired, and from a stale tab |
| `hands_closet.e2e.mjs` | Undo, Go back, Reset to plain, Hold and Let go from Settings, each told to him; a low-contrast change refused with the reason while Readable captions is on and taken while it is off; under an ugly style, screenshots of `#top`, `#bar`, Settings, the halt sheet, the tray and the toast match the plain ones; no clothes row; `mirror: room` gives the readout |
| `hands_workshop.e2e.mjs` | Copy the clock, rename it, change line 9 by typing (slips included), Run shows the plain error, fix, Save, Put up: the widget is in his corner; "ask me first" makes it wait on a card; View code, Turn off, Back one version and Remove act and are told; a theme he wears changes his style at most once a minute through the validator |
| `hands_escape.e2e.mjs` | From inside an add-on and from the host frame: every escape in design §14.3 fails (network, parent, storage, navigation, busy loop, memory, a 10,000-node tree, `javascript:` strings, unknown fonts) and his page stays responsive (the pointer-latency check from `rig.browser.mjs`). A theme returning CSS text, `url(...)`, unknown keys or a change every second is refused and the last good style stays |
| `hands_phone.e2e.mjs` | With the fake Termux: originals saved, wallpaper, brightness and volume set from his phone page with the exact argument lists; limits on and off; brightness never under 25 with every Safety item off; refused in quiet hours and unticked; Put it back and Put it all back; the toast and tray line |
| `hands_walls.e2e.mjs` | A style name, an add-on name and a typed widget text holding `<img src=x onerror=fetch('/api/house')>`, `</script>` and direction overrides show as plain text in the card, the timeline, Settings, the tray, the toast and the builder view; Playwright sees zero requests from any space or add-on frame to `/api`; the enforced CSP reports nothing; raw requests with Origin `null` refused. **An unpaired `/api/setup` carrying any hands switch on, a raised cap or a `phoneAllowed` tick is refused and the house is unchanged.** A stale tab's POST to a hands sub-route gets the fence's answer |
| `hands_kid.e2e.mjs` | Placeholder tokens only: a widget text carrying the stub flag is never drawn, the add-on stops, the owner is told the category; a view tree with the stub marker in one node and the stub sexual token in another never draws and brings the stop outcome; a look whose `allText` carries the stub marker at the top and the stub sexual token below the fold ends the session, keeps nothing of the page, and brings the Safety build's rest, bracket, toast and log line; a look with the marker alone holds the page (writes refused as facts); a typed stub sexual token after that ends the session; a style name and an add-on's code carrying the pair are refused on save; an add-on fetch answer with the pair 60 KB apart is refused and its page blocked |
| `hands_key.e2e.mjs` | A sentinel string in the scratch tree's `venice_key.txt`: it never appears in any response, frame message, record, diary, senses log, papers bundle or the built zip |
| `hands_caps.e2e.mjs` | The session cap, the hour cap and a meter 429 each close his phone with their bracket; an owner number for the hour cap is used as written with Free will on; three refusals with Refusal stop on close it for 10 minutes, and don't with it off; a fake battery at 14% off the charger and at 43 C end it with Battery and heat on, and don't with it off; quiet hours from the server's `quiet_now` and the page's `inQuietHours` agree at the edges of the window |
| `views.e2e.mjs` (existing) | The card, the His hands group and its sheets at 412 px: no sideways scroll |
| `freewill.e2e.mjs` (existing) | The H3 cases |

Unit and browser tests from every package run before these (`tests/unit/hands/run.sh`).

### 8.2 The live smoke (H26; under $0.10)

`tests/live/smoke_hands.mjs`, run only with `sh tests/run.sh --live` or by hand, once, at H26:
- **The key:** writes `W/venice_key.txt` containing only `dummy` (this container's network proxy puts the real key on
  the wire), refuses to run if a key file is already there, deletes it in a `finally`, on exit and on SIGINT, and
  confirms it is gone. Never reads a key file.
- **The money:** the balance from `S/voice5/e5/tools/balance.py` (prints only "USD balance: X") before and after; the
  page's chat route aborts any request past **10**; the run FAILS if the balance fell more than **$0.10** (other jobs
  may spend at the same time, so the token-priced estimate is logged beside the delta). At current prices 10 calls
  come to about 3 to 5 cents.
- **The run:** a fresh scratch data folder, a made-up owner, Chromium at phone size, his voice mocked; pair; Hands,
  His screen and His style on; the owner says "your room's still that grey, huh". If he doesn't pick up his phone in 2
  turns, the house's `nest` itch bracket is sent once. Then up to 6 screen steps and his own `done` (or the cap).
- **Checks:** every step has one move linked to its thought; whys, where he gives them, are in his voice (no operator
  register, no assistant phrases, no she/her, respell clean); every house bracket a fact; after he puts it down, "what'd
  you do on your phone?" is answered only from what the record holds; any style change he made is a version with his
  why. Results to `HB/live2/live_smoke_hands/` and `HB/notes/H26.md`.

---

## 9. Install and zips (H29, on the lead's go)

1. **Before:** H28's must-fix list empty; `sh tests/run.sh` green on `W`; the live smoke passed.
2. **Back up live:**
   `mkdir -p $HB/backups && tar czf $HB/backups/live_before_hands1.tgz --exclude=live/data --exclude=live/vendor -C /home/user/kyoko-agent/taylor live`
   (code only; `data/` is never touched). The `--exclude` options go **before** `-C ... live`: GNU tar 1.35 ignores an
   exclude placed after the path ("has no effect"), includes `live/data` and exits with failure; checked 9 Dec on a
   dummy tree, the order above leaves `data/` out and exits 0. `vendor/` is left out too: the 206 MB of engines don't
   change, the only vendor change is two new folders (`vendor/fonts`, `vendor/quickjs`) that a rollback simply deletes,
   and `/` had 2.7 GB free at 10:05. Check: `tar tzf` lists no `live/data/` and no `live/vendor/` entry.
3. **Merge three ways** in a copy, never in live: `HB/merge/app` = `LIVE` now. For each file `W` changed, run
   `git merge-file <live copy> HB/base/app/<file> W/<file>`; new files copied. Conflicts (likely `js/mind.js`,
   `js/self.js`, `serve.py`, `js/life.js` if alive3 landed) are resolved by hand by function. If live changed, recompute
   the RIGHT NOW golden from live and check the merged tree with Hands off matches it.
4. **Test the merged copy:** `sh tests/run.sh` (unit + e2e) on `HB/merge/app` with `TAYLOR_LIVE2=$HB/live2`.
5. **Install:** copy the merged changed and new files into `LIVE` (code only; `data/` untouched). `LIVE/vendor` is a
   real folder: `vendor/fonts/` and `vendor/quickjs/` are copied in as new folders, and nothing under `LIVE/vendor/`
   that exists today is written. Re-run `sh tests/run.sh` against `LIVE` with scratch data in `$HB/live2`.
6. **Zips:** copy `S/live2/build_zips.py` to `HB/zips/build_zips.py`, add `.map` to `SKIP_RE` and the dev-only bundler
   folder (if any) to `SKIP_DIRS` (`data/` is already skipped, which covers `data/owner/` and `data/phone/`). It reads
   its output folder from its first argument (`OUT = sys.argv[1]`, line 7), not from an environment variable, so run
   `mkdir -p $HB/zips/out && python3 $HB/zips/build_zips.py $HB/zips/out`. Check with a copy of
   `S/update_zips/zipcheck_update.py` saved as `HB/zips/zipcheck_hands.py`, **refreshed first**: that script checks the
   rig against the old soft-chest staging (`RIG_HIM = rig_him/rig`, `SOFT_BODY` and `SOFT_MD5` from `fly_closed/rig`,
   `rig_body_is_soft_chest`, `rig_md5_vs_soft_staging`), which the body build replaced, so as it stands it would fail
   on the right rig or pass on the wrong one. Point its rig reference at `LIVE/rig` as installed before this update
   (hands change no rig file, so the zipped `rig/` must equal it byte for byte) and its MD5 list at that rig's own,
   drop the soft-chest checks, and keep the rest (her rig, her voice, the placeholder icons, the set-aside hashes, the
   model-name scan). Then add: no `venice_key.txt`, no file under `data/` but the empty entry, no `.map`, no `hands/*.py`
   missing, `hands/pairwords.txt` present, `vendor/fonts/` licences present, `vendor/quickjs/` licence present, the
   body build's files present (`js/bodies/`, `js/appearance.js`, `js/wardrobe.js`, `js/look.js`, `js/md5.js`); list
   sizes and sha256s.
7. **`HB/zips/INSTALL.md`** (H27), plain:
   - Stop the server (Ctrl+C). `cd ~ && unzip -o /sdcard/Download/taylor-live.zip`. Start it the usual way.
   - Termux prints six words. Open his page, Settings, His hands, **Pair this page**, type them. Once per browser.
     (`python serve.py --pair` prints new words; `--unpair` forgets every paired page.)
   - Turn on Hands and His screen, then His style, Add-ons and Phone settings as you like. Turning things off works
     from anywhere; turning them on, and turning a Safety item off, needs the paired page.
   - Phone settings: tick what he may change; pick your current wallpaper file; allow Termux:API "Modify system
     settings" (Android settings, Apps, Termux:API). The walk-through in Settings also shows how to take away
     Termux:API permissions his hands never use.
8. **Hand over:** the lead uploads the zips and INSTALL.md and pushes the repo.

---

## 10. Phone checks after install (with the owner, about 15 minutes)

1. `faceOk`: the builder view's rig line shows the face layers loaded (`layers.why` empty). If not, the lip studs
   double again (the body build's fallback): report, don't patch.
2. With the CSP enforced, on the phone's own engines (not the e2e's `cloud` default): his voice speaks (kokoro/ORT),
   his ears hear (the ASR worker), and his eyes see a face (MediaPipe on the main thread). Any CSP report in the
   builder view, or one of the three not working, is reported before anything else is checked.
3. The card's frame loads his start page on the phone's Chrome under the app's isolation headers (COOP and COEP).
4. A widget draws in his corner; a pattern's busy loop is stopped and the page stays smooth.
5. Brightness read-back: does `settings get system screen_brightness` answer in Termux? If not, the owner picks their
   level once in Settings.
6. `termux-battery-status` shows `temperature`.
7. A wallpaper set and Put it all back, a volume change and put back.
8. Pairing from a second browser tab: off works, on asks for the words.
9. Pause him while he's on his phone: the card closes at once, and the Wrist's "on his phone" line goes.

---

## 11. What differs from live, and other builds now

- **Base differences** (map §0.2): live lacks the body build (`js/bodies/*`, the layered `js/rig.js`,
  `js/appearance.js`, `js/wardrobe.js`, `js/look.js` for his clothes, `js/md5.js` (the rig's file check), the `dress`
  act, `/api/appearance` (also in body2d's `FENCED`), the lip-stud fix, `#lookGroup`). If the build starts before the
  body update installs, `W` is body2d and H29 merges. The RIGHT NOW golden is the base's (body2d's has the dress line
  and ON YOU).
- **`vendor/`:** in body2d it is a symlink to `LIVE/vendor`; in `LIVE` it is a real folder (`asr`, `kokoro`,
  `mediapipe`, `voice`). H0 cuts the link in `W` (section 1).
- **Body build clashes, handled:** "style" not "look" everywhere (D3); the Closet never touches clothes (D6); Forget
  everything keeps clothes and resets style (D4); `setPhone` through Presence (H10); `phone` posture under the `hands`
  beat (H10); `renderLook`'s `li(html)` is one of the eight rewrites (H18); the room behind his body waits for the rig
  owner (H6).
- **alive3** (section 1): coordinated at H29's merge.
- **Line numbers** in the map drift; find by function name.

---

## 12. Known traps

- **Opaque-origin frames under COEP.** Their subresources are cross-origin requests: CORP `cross-origin` on
  `/space/`, `/addon/`, `/vendor/quickjs/`, `/vendor/fonts/`, and CORS for fonts and module scripts (H1b). Classic
  scripts avoid CORS entirely; use them in frames.
- **`connect-src 'none'` blocks a wasm `fetch`.** Use QuickJS's single-file build (wasm embedded) (H7).
- **Workers in an opaque origin** may be refused: run QuickJS on the frame's main thread with its interrupt handler
  (H7).
- **Untrusted events.** Native sliders, text fields and selection ignore scripted events: house controls only (H8).
- **Pairing changes today's Safety flow.** After install, turning a Safety item off needs the paired page; existing
  tests that sent `confirm: 'safety'` pair first, and H1a updates them itself, harness helper included, so its green
  gate doesn't wait on H2.
- **The stale-build fence matches exactly.** `if path in FENCED` against a tuple fences nothing below a prefix, so the
  new routes are fenced by `FENCED_PREFIXES` with segment matching, `/api/screen/close` exempt, the dispatcher after
  the fence check, and the harness's list the same (H1b, H1a).
- **`vendor/` in body2d is a link into live.** Copying the tree keeps it; writing `vendor/fonts` through it writes into
  `LIVE`. H0 cuts it; H6 and H7 check `readlink -f` before writing.
- **`/api/setup` writes the house too.** It is a second door to `apply_house_patch`; it runs the direction rule like
  `/api/house` (H1a).
- **`LOOKUP_ASK` is shared with the Privacy guard** (and mirrored in `serve.py` with a parity test). The say-hold uses
  its own `CHECKABLE_ASK` (H3).
- **Streamed calls carry no usage** unless asked: `_proxy` adds `stream_options.include_usage` and estimates when none
  comes (H24).
- **`Budget.can()` says yes to a bucket it doesn't know.** A misspelt bucket is no cap; H21a's test fills each new
  bucket to prove it caps.
- **The rig's WebGL2 buffer isn't preserved.** A snapshot draws and reads in one task (H10).
- **`apply_house_patch` has four callers** (`set_house`, `setup`, `papers_restore`, `load_house`); a fifth would be a
  door around the direction rule (H1a's test).
- **`look` in the app means clothes.** A grep in H28: no new bare `look` element id, switch, route root, claim key,
  bucket or log kind; only the screen's own `look` names under `screen`.
- **The meter touches every call.** Its stub admits everything until H24; H24's tests use a fake upstream, never the
  network.
- **Tests never use real text or pictures of the kind KidGuard stops.** Placeholder tokens and the mock only.
