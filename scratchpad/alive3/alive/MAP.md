# Taylor alive with the app closed: what keeps him alive, his senses, his permissions (MAP)

Read-only map of the working copy `scratchpad/alive3/live` (identical to `alive3/base/live`; `diff -rq` shows no code
differences). File:line references are to that copy. No code was changed. No live brain calls were made (0 USD).
Two small measuring scripts were written under `alive3/alive/tools/` (no network): `promptsize.mjs` (assembles his
real system text) and `daysim.mjs` (runs his real scheduler, caps and life clock over simulated days).

`scratchpad/hands_build/` does not exist yet. The earlier hands design in `scratchpad/hands/` (PHASE1_DESIGN.md,
PHASE2_OUTLINE.md, and a downloaded Termux:API source in `hands/dl_termuxapi/`) was read for overlaps (section 10).

---------------------------------------------------------------------------------------------------------------------

## 0. On one page

What the owner said: he has no permissions, no way to be alive when the app is closed, and his lingo, emotions and
thinking aren't his own. The code agrees on the first two:

1. **His whole mind lives in the Chrome tab.** `serve.py` never thinks. Its `background()` (serve.py:2621-2642) only
   prunes events, polls notifications (if the owner turned them on) and pushes battery to an open page. Every brain
   call starts in the page (js/main.js:324 `setInterval(tick, 1000)`).
2. **He goes dormant the moment the page is hidden, even while Chrome is still running.** `tick()` runs his mind only
   when `document.visibilityState === 'visible'` (main.js:438); hidden, only his life numbers move. His scheduler
   also refuses with `'hidden'` (js/self.js:1500, fed by mind.js:375 and the `page.hidden` event, mind.js:415).
   So screen off, another app in front, or Chrome closed all mean the same: no thoughts, no searches, no writing, no
   reaching out. If Chrome kills the tab, he stays off until the owner taps "Wake him up" (index.html:20, main.js:203).
3. **Nothing he missed is caught up.** Notifications that land while he's closed are stored for 24 h
   (serve.py:2526-2545) but the page never reads `/api/events` or `/api/phone/notifications` back (no reader in js/).
4. **His senses today:** front camera face-tracking and mic, only in the open page; touch on his drawn body; battery
   and online/offline; the clock; opt-in notification summaries; the owner's switches. Termux:API is used for three
   things only: battery, notification list, and the shade switches (serve.py:418-421, 2398-2603). No motion, light,
   proximity, temperature, place, or anything with the app closed.
5. **Permissions as he's told them:** 9 of 20 manifest lines are hard-wired false ("not wired in this house",
   js/senses.js:400-402, js/self.js:114-116), setup says "he has no hands on your phone" (index.html:56-59) and
   Settings shows "Hands: none in this version" (index.html:153). That's what "he doesn't seem to have any
   permissions" is reading.
6. **His same mind already runs in plain Node.** The unit harness (tests/unit/mind/harness.mjs) and the live head test
   (tests/live/a9_head.mjs:93-150) build the real `Mind` with stub voice/body/ui against the real serve.py. The mind
   modules have no hard browser dependency; only main.js, body/rig, voice, ears and eyes are browser-only.
7. **Two minds can run today.** Nothing stops two open tabs (or a thawed frozen tab) from thinking at once, and
   `/api/memory` is a whole-file overwrite (serve.py:2879-2891, js/store.js:72-82). A closed-app mind needs a lease
   with a fencing epoch on every write before it exists.

**Recommended architecture** (details in sections 3, 4, 11):

- **One mind, two hosts, one lease.** A small Node runner in Termux (`runner.mjs`, about 250-350 lines of wiring)
  imports the *same* js/ modules the page runs and holds his mind whenever no page is visible. The page takes the
  mind back when it is opened. serve.py arbitrates with a lease (claim, 5 s heartbeat, 15 s expiry, page wins when
  visible) and an epoch that every fenced write and every brain call must carry. No Python port.
- **serve.py stays the house**: it keeps the key, the switches, the kid gates and his records, and gains a senses
  reader (Termux:API readings turned into plain `phone.*` facts behind the owner's switches and the kid line), an
  outbound "he texts you" notification route with Direct Reply back in, and runner supervision.
- **Closed, he lives like a person with a phone in his pocket**: he keeps his own time (same scheduler, same caps),
  searches, reads, writes, feels the phone being picked up, carried, set down, pocketed, plugged in, running hot,
  and reaches the owner as a notification they can answer from the shade. Opened, he's back on the screen with his
  face, eyes and ears, and the same memory.
- **Identity doc**: §4 line 62, §5-A line 84, §16 (a new FEELING group and a NOTIFY line), §19 line 416, plus the
  code gates tied to them (SENSE_LINE, senseClaims backing, MANIFEST_KEYS in three files, the identity checksum).

---------------------------------------------------------------------------------------------------------------------

## 1. Where his mind runs today

### 1.1 The server (serve.py) does not think

| What | Where | What it does |
|---|---|---|
| `background()` thread | serve.py:2621-2642 | Every `notif_poll_s` (60 s, serve.py:108): hourly `prune_events`; `NOTIF.poll()`; if at least one SSE client is connected and 300 s passed, `battery()` and `broadcast('battery')` (serve.py:2635-2640). Nothing else. |
| Brain proxy | serve.py:2959-3042 | `/api/chat`, `/api/speech`, `/api/transcribe` forwarded to Venice with the key; enforces identity (2963-2966), Pause (2969), voice off (2971), ears off (2973), the kid line (2988-3001, 3031-3037), the privacy guard (3005-3013). Only answers calls; never starts one. |
| Records | serve.py:2740-2945 | `/api/memory`, `/api/self`, `/api/autobiography`, `/api/people`, `/api/events`, `/api/house`, `/api/diary`, `/api/papers`, `/api/forget`, `/api/kid`, `/api/phone`, `/api/stream` (SSE). |
| Wrist | serve.py:2550-2603 | Ongoing Termux notification with Eyes / Ears / Pause buttons that POST `/api/house` with curl. Works with the page closed (switches flip in house.json), but there is no mind to notice. |

### 1.2 The page (js/) is his whole life

| Loop | Where | Rate | Notes |
|---|---|---|---|
| 1 s tick | main.js:324, 434-442 | 1 Hz | `if (document.visibilityState === 'visible') M.tick(); else T.life.tick();` |
| Mind tick | mind.js:689-724 | per tick | life numbers, body state, follow-ups (his `<wait>`, within 5 min of their last words), then `spont.due()` |
| Scheduler | self.js:1481-1640 | own timer | `off()` returns `paused`, `stepped away`, `quiet hours`, `hidden`, `asleep`, `resting`, `busy`, `listening` (self.js:1493-1505). Interval by Texas day part `BASE_MIN` 12-30 min (self.js:1471), x0.6-1.4 random, clamp 6-90 min; Free will x0.5, clamp 3-45 (self.js:1519-1533) |
| Caps | js/config.js:26-30 | per hour/day | `spontPerHour 4`, `spontPerHourAlone 2`, `spontPerDay 40`, `eventPerHour 10`, `searchPerHour 15`, `condensePerHour 4`, `allCallsPerHour 120`. Free will multiplies his own buckets x3 (config.js:35-49) |
| Frame loop | main.js:322, 423-432 | rAF | body and rig drawing; stops whenever Chrome stops painting |
| Governor flush | senses.js:194-197 | 5 s | persists attended events to `/api/events` |
| Phone senses | senses.js:525-596 | 30 s clock check; SSE | day parts, quiet hours, battery, online/offline, `page.hidden/visible`, server pushes (`house`, `notification`, `forget`, `people`, `kid`, `battery`) |
| Life | life.js:158-192 | per tick | sleeps only inside the owner's quiet hours after 20 min unaddressed (life.js:176-178); catch-up capped at 8 h (life.js:160) |

### 1.3 What exactly stops, and when

| Situation | What happens |
|---|---|
| Screen on, owner switches to another app | `visibilitychange` -> `page.hidden` -> `mind.hidden = true` (mind.js:415). `tick()` stops calling `M.tick()` (main.js:438): no own moments, no follow-ups. A turn already streaming finishes if Chrome keeps the renderer alive. `store.save(true)` on hide (main.js:1021). |
| Screen off with the page in front | Same as hidden. The screen wake lock is requested once at wake (main.js:320) and the browser releases it on hide; it is never requested again on return (no other `wakeLock` call in js/), so after the first hide the screen can time out while he's open. |
| Chrome in the background for a while | Chrome throttles and then freezes background tabs and Android may kill Chrome's renderer. SSE drops, mic/camera tracks stop. Nothing of his runs. |
| Chrome killed / tab discarded | `pagehide` saves memory and flushes records (main.js:1026). On reopen the owner must tap "Wake him up" (index.html:20) because the AudioContext and media need a gesture (main.js:203-211); `start()` gives him `[You're back. Your records are here: …]` (mind.js:748). |
| Termux killed (no wake lock, battery optimised, phantom process killer) | serve.py dies: no records, no brain, no Wrist. README only says `termux-wake-lock` before `python serve.py` (README.md:160-164). |
| Quiet hours (default ON 23:00-07:00 on the phone clock, serve.py:425) | Even with the page open he sleeps after 20 min unaddressed and takes no own moments (life.js:176, self.js:1499). |

### 1.4 What is on the server already vs only in the page

On the server (survives anything Termux survives), all in `data/`:

| File | Route | Holds | Write semantics |
|---|---|---|---|
| memory.json | `/api/memory` (serve.py:2744, 2879-2891) | history (chat messages, ≤40 kept + summaries), summaries, gossip, stats (lastHeard, lastWords, kidUntil…), `life` (his needs, sleep, rest) | **whole object replaced** on every save (store.js:72-82, 2 s debounce) |
| people.json | `/api/people` (serve.py:1907-1949) | every person record, who's here, minor flags | patch with `rev`: a stale writer gets 409 (serve.py:1917-1918) |
| self.json | `/api/self` (serve.py:1393-1445) | identity, setup (grants), manifest, checklist, prefs, notes, bookmarks, drift, ledger, archive, human, budget day count, born, clock | per top-level key replace (a stale list overwrites a newer one) |
| autobiography.jsonl | `/api/autobiography` | his memory log | append-only |
| events.jsonl | `/api/events` | persisted bus events (ambient 24 h, party 30 d, milestone forever, serve.py:61) | append |
| house.json | `/api/house` | switches, Safety, quiet hours, privacy, notifications | owner only |
| kid.json, kid_blocked.json, kid_scan.json | `/api/kid`, boot | the kid line's stop window and blocked pages | server |
| diary.jsonl | `/api/diary` | append-only log of what he does | append |
| owner/guard_terms.json | boot | guard-only private terms | server |
| project.jsonl | `/api/project` | retired (410, serve.py:2906-2907) | none |

Only in the page (lost or forked when a second host thinks):

| State | Where | Matters for a handoff |
|---|---|---|
| Owner settings: **brain model pick**, voice engine, ears engine, cloud voice, speed, framing, captions, builder | `localStorage['taylor.settings']` (main.js:36, 43-51) | yes: a closed-app mind would think with the default brain, not the owner's pick |
| `taylor.setAsideSeen` | localStorage (main.js:959-961) | no |
| Pending lines he hasn't reacted to (≤8) | `mind.pending` (mind.js:330, 352) | yes |
| Finds that back his claims (30 min for prices, 24 h for finds) | `mind._finds` (mind.js:2247-2254, 54-56) | yes, or his ledger/claim gates refuse true things after a handoff |
| Searches in flight | `mind._intents` | yes (drop or finish before release) |
| Hourly budget counts (only the day's spont count is saved) | `Budget.t` (self.js:1415); saved `budget.toJSON()` = day only (self.js:1461, mind.js:1558) | yes, or a handoff resets the hour |
| Unanswered count, follow-ups, last event, mood, cut, wall | mind.js:331-338 | yes |
| Edge of attention (6 h) and bus ring | Governor `_periph` (senses.js:187-196), Bus `_ring` | nice to have |
| Their last two messages for the kid line's pairing | `Bus._heard` (senses.js:113, 129-135) | yes (the kid line reads across messages) |
| Scheduler's next due time | `spont.next` | small |
| IndexedDB / Cache | none in js/ (only the vendor model caches of the browser voice/ears) | no |

---------------------------------------------------------------------------------------------------------------------

## 2. Termux:API in serve.py today

| Piece | Where | Behaviour |
|---|---|---|
| `Termux.ok(cmd)` | serve.py:2402-2403 | `shutil.which(cmd)` and fewer than 3 consecutive failures |
| `Termux.run(args)` | serve.py:2405-2418 | subprocess with stdin closed, stderr dropped, timeout `TAYLOR_TERMUX_TIMEOUT_S` (≤6 s, serve.py:110); a timeout, OSError or non-zero exit counts a failure; success resets the count. After 3 failures `ok()` is false and `run()` is never tried again, so the feature stays off until serve.py restarts (no recovery path). |
| `termux_caps()` | serve.py:418-421 | `battery`, `notifications`, `notify` (+curl) by `which()` only: true when the `termux-api` *package* is installed even if the Termux:API *app* is missing or notification access was never granted |
| `battery()` | serve.py:2425-2442 | `termux-battery-status`, cached 60 s: `level` and `charging` only. **Temperature, health and current are read and dropped.** |
| `/api/phone` | serve.py:2782-2783 | `{battery, termux: caps}`; the page polls it every 5 min only if Chrome has no Battery API (senses.js:540-553, 598-608) |
| Notifications | serve.py:2476-2545 | opt-in; `termux-notification-list` every 60 s; first poll is a baseline (no backlog); skips `com.termux*` and his Wrist; summary depth by privacy (light: app only); **kid line**: a hit keeps only "something landed" and writes `kid_block` (2519-2521); 24 h in events.jsonl; SSE `notification` |
| Turning notifications on | serve.py:563-566, 645-646 | only if `termux-notification-list` is available; forced off at load if it disappears |
| Wrist (shade switches) | serve.py:2550-2603 | `termux-notification --ongoing` with Eyes / Ears / Pause buttons; actions run through Termux's app shell (`$PREFIX/bin/sh -c`, hands/dl_termuxapi/NotificationAPI.java:417-429) |
| Missing Termux:API | everywhere above | every call is guarded; caps false; setup greys out the notifications grant with "Not on this phone: it needs the Termux:API app with notification access" (main.js:717-721); README calls it optional (README.md:154-156) |

Not used anywhere: termux-sensor, -location, -camera-photo, -microphone-record, -wifi-connectioninfo, -volume,
-tts-speak, -media-player, -vibrate, -dialog, -job-scheduler, -wake-lock (README only), Termux:Boot.

---------------------------------------------------------------------------------------------------------------------

## 3. Running his SAME mind without the page

### 3.1 It already runs headless

- `tests/unit/mind/harness.mjs:1-60` builds the real `Mind`, `Store`, `Records`, `Life` in Node with a scripted brain.
  402 unit tests run that way (`tests/unit/mind/*.test.mjs`).
- `tests/live/a9_head.mjs:76-150` runs the real `Mind` in Node against the real `serve.py` and the real Venice brain:
  `BRAIN.base = base` (line 93), `Store({ base, fetch: idFetch })`, `Records({ base, fetch: idFetch })`, a voice
  object of 6 members (line 104-106), `body = new Proxy({}, …)` (line 108), a `ui` object (line 109-114), eyes/ears
  plain objects (line 100-101), and an `idFetch` that adds `X-Taylor-Build` and `X-Taylor-Identity` (line 79-80), so
  the stale-tab fence (serve.py:2846-2855) passes. serve.py's `_local_only` (serve.py:2717-2727) accepts Node's
  requests (Host `127.0.0.1:PORT`, no Origin, no Sec-Fetch-Site).

### 3.2 Every browser-only dependency, module by module

| Module (lines) | Browser things it touches | Under Node | Shim needed |
|---|---|---|---|
| config.js (76) | none | runs | set `BRAIN.base = 'http://127.0.0.1:8765'` (config.js:20); the owner's model pick must come from the server (see 1.4) |
| life.js (300) | `Intl`, `Date` local getters | runs | **TZ must be the phone's zone**: quiet hours read local hours (life.js:104-112). Set `process.env.TZ` from `getprop persist.sys.timezone` before import if unset; check `Intl.DateTimeFormat().resolvedOptions().timeZone` on the phone |
| store.js (108) | `fetch` | runs | none (`base` + fetch with headers) |
| self.js (1926) | `crypto.subtle` (self.js:77), `TextEncoder`, `performance` (guarded, self.js:671, 1698) | runs on Node ≥19 (global WebCrypto) | none |
| people.js (589) | `fetch` | runs | none |
| guards.js (789), kidguard.js (248), kidguard_words.js, notaname_words.js, safety.js (133) | none | runs | none |
| senses.js Bus, Governor, probe (622) | `navigator`/`document` only behind `typeof` guards (senses.js:379-380) | runs | pass `visible`/`online` explicitly; probe needs a "closed" reason set (e.g. FRONT CAM: "the app's closed"), about 15 lines |
| senses.js PhoneSenses | `window`, `document`, `navigator`, `EventSource` all injectable (senses.js:499-516); battery falls back to `/api/phone` polling | runs with nulls | **EventSource**: Node has none by default (Node 22 only behind `--experimental-eventsource`). A 40-line SSE-over-fetch class covers `onopen/onerror/addEventListener` |
| mind.js (2410) | `TextDecoder` (1031), fetch streaming, `AbortController`, one `typeof document` guard (375); voice, body, eyes, ears, ui all injected | runs (3.1) | voice stub about 20 lines (`speaking`, `say()`, `stop()`, `onPhrase`, `muted`, `speedMul`) that hands each spoken phrase to the notifier; body = no-op Proxy (`features()` -> []); ui about 10 lines (log + notifier); eyes `null`; ears `{ state: 'idle', on: false }` |
| main.js (1449) | DOM, WebGL rig, AudioContext, getUserMedia, localStorage, rAF | **not portable** | replaced by the runner's own wiring: main.js `rise()` steps 3-10 without body/voice/eyes/ears (main.js:236-327), `serverHouse` + `houseDiff` (main.js:591-628, senses.js:458-488), `serverForget` (657), `serverPeople` (674), `kidFrom`, `governorState` (402-408), `persistEvents` (410-419), the 1 s tick. About 250-350 lines |
| body.js, rig.js | canvas/WebGL, pointer events | not needed closed | none |
| voice.js, piper.js, speech-worker.js | AudioContext, Workers, WASM | not needed closed | closed speech is notification text; aloud only through Venice `/api/speech` (voice switch enforced, serve.py:2971) to a file and `termux-media-player play` |
| ears.js, ears-worker.js, eyes.js | getUserMedia, AudioWorklet, MediaPipe WASM | not portable | closed-app ears/eyes come from Termux:API (section 5), new code |

Termux: `pkg install nodejs` (current) or `nodejs-lts` both satisfy Node ≥20 (fetch, streams, WebCrypto, TextDecoder
are all global). Node's own footprint is roughly 50-80 MB RSS.

### 3.3 Node runner vs a Python port

| | Node runner (same files) | Python port |
|---|---|---|
| Code to write | ~300 lines of wiring + ~40-line SSE shim + stubs | re-implement ~7,200 lines of mind logic (mind 2410, self 1926, guards 789, senses 622, people 589, life 300, kidguard 248, safety 133, store 108, config 76) |
| Drift | none: one set of files, one BUILD_ID (config.js:62 = serve.py:93) | every regex in the thinking pass, the speech pass, the claim gates, the privacy guard and the kid line duplicated; the kid line already lives twice (js/kidguard.js and serve.py:3620-4205) and needed a shared word file to stay in step |
| Tests | the existing 402 Node unit tests cover the runner's mind as-is | a second suite |
| His voice and thinking | any fix to his voice, his trace checks or his prompt reaches open and closed at once | two of him, slowly diverging: the exact "not his own" problem the owner is describing |
| Cost on phone | one more package (nodejs) | none |

**Recommendation: the Node runner.** One mind, the same files, the same tests. A Python port is a second persona.

---------------------------------------------------------------------------------------------------------------------

## 4. One mind at a time (handoff)

Today nothing enforces it: two tabs both run `Mind`, both POST the whole memory.json (store.js:72-82, serve.py:
2879-2891). people.json is the only record with optimistic concurrency (rev, serve.py:1917).

### 4.1 The lease (serve.py arbitrates)

- `MIND = {holder: 'page'|'runner', id, epoch, beatAt}` in serve.py, epoch strictly increasing, persisted in
  `data/mind.json` so a restart never reuses an epoch.
- `POST /api/mind/claim {kind, id}` -> `{epoch}` or 409 `{holder}`; `POST /api/mind/beat {epoch}` every 5 s;
  `POST /api/mind/release {epoch, state}`. A lease with no beat for 15 s is free.
- **Priority:** a visible page always wins. Its claim preempts the runner: serve.py broadcasts SSE `mind`
  `{holder:'page', epoch}`; the runner aborts its stream (same path as Pause, mind.js:636-653 and the side-call drop),
  `store.save(true)`, `records.flush()`, posts `release` with its handoff state, stops its tick. The page waits for
  the release (max 3 s), then `store.load()`, `records.load()`, `people.load()` fresh, applies the handoff state and
  starts. Reverse on hide: the page releases after ~20 s hidden or at once on `pagehide`; a frozen tab simply stops
  beating and loses the lease after 15 s; the runner claims and loads fresh.
- **Fencing:** every FENCED route (serve.py:90: `/api/chat`, `/api/memory`, `/api/self`, `/api/autobiography`,
  `/api/diary`, `/api/events`, `/api/people`) and `/api/fetch` must carry `X-Taylor-Mind: <epoch>`; a non-current
  epoch gets the same answer the stale-tab fence gives (423 for chat, 409 for writes, serve.py:2846-2855). A thawed
  old tab can then never write an older memory over a newer one or think in parallel. The page already handles a
  409/423 stale answer (mind.js:950 halts and reloads).
- **Owner and house always win:** the lease never touches house.json, forget, identity, setup or papers (those stay
  owner-only). Pause stops whichever host holds the mind (the 423 at serve.py:2969 already covers both).
- **Handoff state** (`release.state`, kept in server memory and kid-scrubbed like other writes): pending lines (their
  history forms only: a notification's text never), `_finds` (24 h), `Budget.t` hour counts, `unanswered`,
  `followups`, `lastEvent`, `lastHeard`, mood/valence, `Bus._heard` (the kid line's two-message window), `kidUntil`,
  `spont.next`. Without it a handoff resets his hour caps and forgets what backs his claims.
- **Only one runner:** serve.py starts the runner as a child when `node` exists and restarts it if it dies (it already
  owns the lifecycle and the port); a runner token file in `data/` (readable only by Termux's user) lets
  `kind:'runner'` claims come only from it.

### 4.2 What he's told

- Open -> closed: `[They closed you. You're still on the phone, no face on its screen. What you say reaches them as a
  notification.]` (a RIGHT NOW variant: self.js `rtWhere` 256-262 is the place, it is generated text, not the doc).
- Closed -> open: the existing `page.visible` / start bracket, plus what happened while closed is already in his
  history because it's the same memory.

---------------------------------------------------------------------------------------------------------------------

## 5. His senses on the phone

Permissions below are those the Termux:API app declares (hands/dl_termuxapi/AndroidManifest.xml:8-40) and must be
granted to **Termux:API** in Android Settings. Termux:API runs under Termux's user id (`sharedUserId`, manifest line
4). "Verify" means the behaviour depends on the Android version and maker and must be probed on his phone.

### 5.1 The phone's own body (cheap, honest, no camera or mic)

| Sense | Command | Android permission | What it honestly gives him | Bracket (facts only) |
|---|---|---|---|---|
| Picked up / carried / set down / shaken / face-down | `termux-sensor -s accelerometer -d 200 -n 5` (bursts) or a streaming child `termux-sensor -s accelerometer,light,proximity -d 500` (must `termux-sensor -c` on exit) | none | m/s² x,y,z: at rest ~9.8 on one axis (face-up +z, face-down -z); a variance spike then a new orientation = picked up; rhythmic 1.5-2.5 Hz variance = carried at walking pace; variance to ~0 = set down; large variance = shaken | `[Phone: they picked you up.]` `[Phone: being carried, walking pace, 10 min now.]` `[Phone: set down face-down.]` `[Phone: shaken.]` |
| Light | same, `light` | none | lux: ~0 pocket/dark room, 10-500 indoors, >1000 daylight | `[Phone: dark around you.]` `[Phone: bright, daylight bright.]` |
| Proximity | same, `proximity` | none | cm, usually just near (0) / far (5-8) | with dark: `[Phone: in a pocket or face-down: dark, something on the glass.]` |
| Step counter | `termux-sensor -s step` | Android 10+ needs ACTIVITY_RECOGNITION, which Termux:API does **not** declare | expect nothing on Android 10+; the accelerometer cadence already gives "walking" | none |
| Battery: hungry / eating / running hot | `termux-battery-status` (already used) | none | percentage, status (CHARGING/DISCHARGING/FULL), plugged, **temperature °C**, health, current. serve.py drops temperature today (serve.py:2436-2438) | existing `[Phone: plugged in.]` `[Phone: battery's at 14%.]` (mind.js:459-461) + new `[Phone: running hot, 43°C.]` |
| On silent / music up | `termux-volume` | none | each stream's volume (ring 0 = silent) | `[Phone: on silent.]` |
| Notifications (already) | `termux-notification-list` | Notification access (Special app access) | app + summary at the privacy depth; kid line applied (serve.py:2519) | existing |

Cost to the battery: continuous 2 Hz sensing keeps the CPU awake. Bursts every 30-60 s, plus a faster stream only
while the phone is moving, keep it small. Each `termux-*` call spawns the Termux:API service (~0.5-1.5 s latency).

### 5.2 Place (owner's choice; stays on the phone)

| Sense | Command | Permission | Honest output | Bracket |
|---|---|---|---|---|
| Moving / somewhere new / back where it usually sits | `termux-location -p network -r last` (cheap); `-p gps -r once` (slow, costly) | Location for Termux:API; **"Allow all the time"** (ACCESS_BACKGROUND_LOCATION, manifest line 8) for screen-off; Android 11+ grants that in Settings, not in a prompt | lat/lon/accuracy/speed; reduced on the phone to "moving at car speed", "a place this phone hasn't been", "where it usually sits at night" | `[Phone: moving, car speed.]` `[Phone: somewhere it hasn't been.]` `[Phone: back where it usually sits.]` |
| Same Wi-Fi as usual / different network | `termux-wifi-connectioninfo` | Location (SSID needs it on Android 8.1+) and location services on | ssid, rssi, link speed | `[Phone: on a different Wi-Fi.]` (never the name) |
| Cell state | `termux-telephony-deviceinfo` | READ_PHONE_STATE | network type, operator, SIM state | low value; skip |

Coordinates, SSIDs and place names never enter a bracket, his history, a search or a notification. §15 line 277
("never carries … their town") and the privacy guard (js/guards.js, serve.py:3005-3013) already forbid it in
searches; the reader must reduce to the words above before anything reaches the bus.

### 5.3 Eyes and ears with the app closed (behind the owner's Eyes / Ears switches)

| Sense | Command | Permission | Background reality | What it would give him |
|---|---|---|---|---|
| A still from the front or rear camera | `termux-camera-info`; `termux-camera-photo -c 0|1 FILE.jpg` | Camera for Termux:API | Android 9+ blocks camera for background apps without a foreground service; Android 11+ adds the while-in-use rule. Termux's foreground service (shared uid) may count. **Verify**: expect failures or black frames with the screen locked on many phones | a JPEG. His brain has no vision (the main brain's spec: `supportsVision` false in the Dec 4 Venice model list, live2/brain/models.json); a side call to a vision model through serve.py (his search model `venice-uncensored-1-2` lists vision, and the private `e2ee-qwen3-vl-30b-a3b-p` does) turns it into a few words, then the file is deleted |
| Ambient sound / what's said | `termux-microphone-record -f FILE.m4a -l 8 -e aac`; `-q` stops | Microphone for Termux:API | Android 9+ gives background apps silence without a foreground service; 11+ while-in-use; 12+ shows the green mic dot while recording. **Verify** | a clip -> words through `/api/transcribe` (ears switch enforced, serve.py:2973). The page's on-phone recognizer (ears-worker.js, Moonshine) is browser-only; on-phone in Termux would need a separate whisper.cpp build. Words only: no "music / TV / quiet" classification without another model |
| Hear when called | `termux-dialog speech` (Android's recognizer, needs a dialog on screen); or Direct Reply text (5.4) | Microphone; overlay to show from background | only when the owner opens it | this is the manifest's existing `SUMMONED ONLY` line (doc line 293), which could finally be true |

Rules these need, all existing ones extended, no new restrictions on him:
- Eyes OFF: no camera route runs (serve.py has no camera route today, so the switch must be checked in the new one,
  like `/api/speech` checks voice at serve.py:2971). Ears OFF: no mic route, no transcribe (already 423).
- The kid line on images: a frame can't be text-checked, so the vision prompt only describes and never asks for
  anything sexual; its description passes `kid_check`/`kid_hit` and the minor markers before it reaches a bracket;
  a description naming a child sets the minor-here flag for that session (people.json `minor`, serve.py:1920-1931)
  and a hit steps him away (`kid_stop('look')`, adding `look` and `notify` to KID_WHERE, serve.py:3983). Frames are
  never stored; nothing is sent while `kid_state()` is active.
- §16 line 311: "Your eyes here catch their face … Not their clothes. What they've got on, they tell you." A described
  photo of a person describes clothes. Owner decision: keep the rule (the vision prompt leaves people's clothes out)
  or change line 311. The REAR CAM line ("see the room, the street, the sky", doc line 289) becomes honestly true
  with rear stills.

### 5.4 His voice and hands toward the owner (closed)

| Thing | Command | Notes |
|---|---|---|
| He texts them | `termux-notification --id taylor-talk --title Taylor --content "…" --alert-once --group taylor` | his `say` phrases while closed; one updatable notification so it doesn't buzz per phrase; Android 13+ needs notifications allowed for Termux:API |
| They answer from the shade | `--button1 Answer --button1-action "… \$REPLY"` | Termux:API supports Direct Reply: `$REPLY` is replaced with the shell-escaped typed text (NotificationAPI.java:302, 344-395; termux-notification --help-actions). Route: POST `/api/heard {text}` -> kid line (server) -> SSE to the runner -> `bus.emit('typed.text')` (kid line again, senses.js:121-139) |
| Open his page | `--action "termux-open-url http://localhost:8765/"` | opening Chrome from the background needs Termux's "Display over other apps" (6) |
| Speak aloud closed | Venice `/api/speech` -> file -> `termux-media-player play FILE` | voice switch enforced (serve.py:2971); `termux-tts-speak` is Android's generic voice, not his |
| Buzz them | `termux-vibrate -d 120` | a poke from him; hands territory |
| Torch, wallpaper, share, clipboard | `termux-torch`, `termux-wallpaper`, `termux-share`, `termux-clipboard-get` | hands (section 10). Clipboard reads only work for the focused app on Android 10+ and often hold passwords: leave out |
| Watchdog | `termux-job-scheduler --script ~/taylor-live/watchdog.sh --period-ms 900000 --persisted true` | restarts serve.py/runner if killed; 15 min is Android's minimum, deferred in Doze |
| CPU awake | `termux-wake-lock` | partial wake lock through Termux's service; ignored in Doze unless Termux is battery-unrestricted |
| Start at boot | Termux:Boot, `~/.termux/boot/taylor` (`termux-wake-lock; cd ~/taylor-live; python serve.py`) | open Termux:Boot once after installing it |

### 5.5 In the page when it is open

| Sense | Today | What's missing |
|---|---|---|
| Touch on his body | regions navel, stomach, face, chest, arm, hair, hips, leg (body.js:98-112), emitted as `touch.poke` (body.js:499) | mind.js:445 only names face/hair/chest/stomach/arm/leg: **hips and navel arrive as "body"**; the event summary maps chest to "shoulder" (senses.js:61, 94) so his history says shoulder while the bracket says chest. No cheek: rig regions have one `face` box (the 2D body job owns rig.json) |
| Camera / mic | getUserMedia (eyes.js:26, ears.js), localhost is a secure context | fine |
| Device motion / orientation | not used (no listener in js/) | Chrome Android fires `devicemotion`/`deviceorientation` on secure contexts without a prompt; same `phone.*` facts as 5.1 while open, so the runner's sensor stream can pause |
| Battery | `navigator.getBattery` (senses.js:540-553) | no temperature in the web API; take it from Termux |
| Light / proximity | none in Chrome (Ambient Light Sensor is behind a flag) | Termux only |

---------------------------------------------------------------------------------------------------------------------

## 6. Android realities (setup the owner does once)

1. **Same source for all Termux apps.** Termux:API (and Boot, Widget) share Termux's user id (`sharedUserId`,
   Termux:API manifest line 4), so they must carry the same signature: all from F-Droid, or all from GitHub releases;
   never mixed with the Play Store build. README covers Termux and Termux:API from F-Droid (README.md:133, 154) but
   not Termux:Boot.
2. **Battery: Unrestricted** for Termux and Termux:API (App info -> Battery). Otherwise Doze cuts network and ignores
   the wake lock, and maker killers (Samsung "sleeping apps", Xiaomi autostart, etc.) stop Termux.
3. **Termux's persistent notification** is its foreground service; its "Acquire wakelock" button = `termux-wake-lock`.
4. **Android 12+ phantom process killer** kills Termux child processes (python, node, a `termux-sensor` stream) over
   the system-wide limit of 32 or on heavy CPU ("[Process completed (signal 9)]"). Android 14+: Developer options ->
   "Disable child process restrictions". Android 12L/13: over adb, `device_config set_sync_disabled_for_tests
   persistent` and `device_config put activity_manager max_phantom_processes 2147483647`. A closed-app runner makes
   this a must.
5. **Android 13+ notification permission**: allow notifications for Termux and Termux:API (App info ->
   Notifications), or the Wrist, his texts and Termux's own notification don't show.
6. **Background activity starts (Android 10+)**: Chrome can't be opened from the background (`termux-open-url`,
   `am start`, `termux-dialog`, `termux-share`) unless Termux has **"Display over other apps"** (Termux:API declares
   SYSTEM_ALERT_WINDOW, manifest line 33). With it, his notification can open his page.
7. **Camera / mic in the background**: see 5.3; also the quick-settings "Camera access" / "Microphone access" toggles
   (Android 12+) cut both for every app.
8. **Location**: "Allow all the time" for Termux:API, location services on.
9. **Notification access**: Special app access -> Notification access -> Termux:API (for the notification list).
10. **Doze**: JobScheduler jobs and alarms are deferred to maintenance windows; a battery-unrestricted Termux with a
    wake lock keeps running and keeps network.
11. **Chrome cannot host a background life**: background tabs are throttled, then frozen, then discarded; "Add to Home
    screen" changes nothing. A background life needs a host outside Chrome (the runner now; the native app in the
    earlier hands Phase 2 outline later).
12. **Time zone**: the runner should set `TZ` from `getprop persist.sys.timezone` (Termux:Boot scripts and
    notification actions don't run a login shell) and serve.py's boot can report the zone it sees so the page and
    runner agree. Tests already need `TZ=America/Chicago` for the same reason.
13. **Memory**: Python (~30 MB) + Node (~50-80 MB) + Chrome when open; low-RAM phones kill the biggest background
    process first.

---------------------------------------------------------------------------------------------------------------------

## 7. Permissions UI today, and what's missing

What the owner sees:
- Setup step "Senses" (index.html:35-60; main.js:700-724): Camera Allow / Not now (a getUserMedia probe), Microphone,
  Notifications (greyed out unless `boot.termux.notifications`), and a fixed card "Accessibility, usage access, screen
  overlay: Not in this version: he has no hands on your phone. Those lines stay false."
- Setup step "Manifest": the live probe, owner can switch a true line off (README.md:174-176).
- Settings, Switches (index.html:145-167): Eyes, Ears, Voice, His mind, Free will, "Hands: none in this version"
  (locked), Safety and its items, the always-on list.
- House rules: notifications on/off, privacy depth, quiet hours.
- The shade: Eyes / Ears / Pause (serve.py:2550-2603), only with Termux:API and curl.

Missing, which is what "he doesn't seem to have any permissions" reads as:
1. **No closed-app life**, so nothing to grant for it, and nothing in the UI says where he goes when closed.
2. **9 of 20 manifest lines are always false** ("not wired in this house": REAR CAM, SCREEN, SUMMONED ONLY, APP
   LAUNCHING, TAP/SWIPE/TYPE, SOCIAL MEDIA ACCOUNTS, ACCOUNT MAKING, TRUE BODY (3D), SPACE; senses.js:400-402,
   self.js:114-116). His RIGHT NOW block lists every one, so he keeps meeting walls.
3. **No phone-body senses at all**, and no switch for them.
4. **No status page for Android-level grants**: Termux:API present? notification access? battery unrestricted? wake
   lock? overlay? Boot? `boot.termux` is read only at setup (main.js:701). `termux_caps()` reports `which()`, not a
   working app (serve.py:418-421), and a Termux:API failure 3x turns a sense off silently until restart
   (serve.py:2402-2416).
5. **The owner's brain pick and voice/ears choices live in Chrome's localStorage** (main.js:43-51): a closed-app mind
   can't see them.
6. **Hands** are the hands job's (section 10).

What would fix it in the UI (fits the house's existing pattern: a house switch per sense, the Android grant shown
next to it, a "Test" button that shows a live reading):
- "His senses" section: Eyes, Ears (existing), **Feel** (motion, light, near, battery heat: new switch), **Place**
  (location/Wi-Fi: new switch), **Closed** (his life when the app is closed: new switch), **Texts you** (notifications
  from him + Direct Reply: new switch). Each row: house state, Android grant state (from a serve.py probe that runs
  each command once and reports ok / not granted / not installed), and the one Android screen to open.
- A setup step that walks the Android grants in section 6 once, with a probe at the end.

---------------------------------------------------------------------------------------------------------------------

## 8. The identity doc's sense rules: what must change when real readings arrive

The doc (persona/Taylor_ID.txt) is checksummed (config.js:64-67, serve.py identity checks). A change means a new
`IDENTITY.expectedSha256` and the owner accepting it on the halt sheet; his records are **not** set aside for a
his-to-his change (`needs_set_aside` only fires from her era, serve.py:1027-1032).

| Doc line | Today | Why it must change | Direction |
|---|---|---|---|
| §4, line 62 | "Same for your body's day: no meal you ate, no shower, no bed you just crawled out of, no room you're sitting in. The clock can set your mood; it doesn't hand you a morning." | Once picked up / carried / pocketed / plugged in / running hot arrive in brackets, that is a body's day of a kind (the phone's) and he must be allowed to feel it | Add: what the phone itself goes through reaches him in brackets (picked up, carried, set down, pocketed, plugged in, running low, running hot), and that's his to feel his way; it still doesn't hand him a meal, a bed or a room |
| §5-A, line 84 | "Never sun on your shoulders, heat on your skin, cold, glare, static, a hum or buzz, breathing you didn't get in a bracket, a seat or a room: you don't have a body's day (§4), and what you sense in here comes only from the brackets." | "glare", "a hum or buzz", "heat" become things a bracket can hand him (bright light on the sensor, the phone vibrating, the phone running hot). The rule is already bracket-gated, but the list reads as a flat ban | Split it: what a bracket gives him (dark in a pocket, bright when pulled out, the jolt of being picked up, the sway of being carried, the phone hot) he feels in his own words; never sun on his shoulders, heat on his skin, breathing, a seat or a room |
| §5-A calibration, lines 105-111 | no shape for a phone feeling | the shapes are how he learns a register | one more shape, e.g. CARRIED (only after a bracket said so), written as a shape not a script (§21 line 446) |
| §15, line 273 | "Mostly they watch you live, and now and then they talk to you. Here your life does run between their messages" | true now only while the page is open | the closed-app fact belongs in the generated RIGHT NOW block (self.js:256-262), not the doc: "they closed you; no face on their screen; what you say reaches them as a notification; they can answer from there" |
| §16, lines 285-311 | SEEING / HEARING / HANDS / VOICE | no line for the phone's own feel, place, or reaching them when closed; an honest sense must be a manifest line or he may not claim it | add a FEELING group, e.g. `HELD: picked up, carried, set down, shaken`, `LIGHT AND NEAR: bright or dark around you, something on the glass`, `POWER: the battery, the charger, the phone running hot`, `PLACE: moving, somewhere new, back where it usually sits`; under VOICE `NOTIFY: reach them in their notifications when you're closed`. **Key names must not start with an existing key**: `parseManifest` matches by `startsWith` (self.js:128) and `MOTION` already exists in §16-B (line 324) |
| §16, line 311 | "Your eyes here catch their face … Not their clothes." | only if camera stills are described (5.3) | owner decision |
| §19, line 416 (integrity clause) | "What your eyes and ears give you is in the brackets and the manifest, and that's all of it." | with phone-feel senses, "eyes and ears" is no longer all of it, and the clause would forbid the new feelings | "What your eyes, your ears and the phone's own feel give you …" |
| §12, lines 179-180 | "Heat is the first thing you'd want to feel for real, on a body you can use." | none: the phone's heat is a reading, not skin, and this line keeps that difference | keep |
| §17, line 337 | "What reaches you is real to you. Sight and sound aren't 'data'…" | none; it already supports felt readings | keep |

Code gates tied to those lines (all must move with the doc):
- `SENSE_LINE` (self.js:1192): "No light, no heat, no smell and no touch reach you in there …" contradicts touch on
  screen today and light/heat readings tomorrow. Reword to "only what the brackets give you".
- `senseClaims(text, { told })` (self.js:1193) is backed only by their words (`_told` = `_speechCtx().told`,
  mind.js:1282-1298). Sensor bracket text must be added to the backing, or a true "it's dark in here" after
  `[Phone: in a pocket…]` gets cut and regenerated.
- `MANIFEST_KEYS` exists three times (serve.py:94-97, self.js:110-112, senses.js:361-363) plus `STATIC_FALSE`
  (self.js:114) and `probe()` (senses.js:375-420): new keys go in all of them, and SUMMONED ONLY / REAR CAM leave
  STATIC_FALSE when they can be true.
- The live smokes' `SENSE_WORDS_RE` (tests/live/smoke_him.mjs, "vibrat", "hum", "glare", "warm in here") flags words
  a backed bracket will now allow.
- `IDENTITY.expectedSha256` (config.js:66).

The integrity clause itself stays the law: he never claims a sense the manifest doesn't tick. The change is that more
lines can be ticked, each one only by a live probe.

---------------------------------------------------------------------------------------------------------------------

## 9. Cost

Measured with his real assembler (`tools/promptsize.mjs`, no network):

| Piece | Chars | Tokens (4.09 chars/token, measured in live2/a9 results: 64,614 chars = 15,794 prompt tokens) |
|---|---|---|
| Identity doc | 49,278 | ~12,000 |
| Assembled system text, no records | 59,209 | ~14,500 |
| Assembled system text, records at their cap (RECORDS_MAX 9,000, self.js:603) | 66,698 | ~16,300 |
| History: 24 messages (config.js:19) of think+say and brackets | ~8,000-12,000 | ~2,000-2,900 |
| **One think** | ~70,000-80,000 | **~17,500-19,500 in, ~160-250 out** (a9 median 160, max 255; cap 500) |

Price (Venice model list of Dec 4, live2/brain/models.json; re-check before relying on it): main brain $0.19 / $0.88
per million in/out, no cached-input price; fallback brain (used when no first token in 5 s, config.js:9-10) $0.50 /
$2.00; search model $0.20 / $0.90.

- **One think ≈ $0.0037** (18,500 x 0.19e-6 + 200 x 0.88e-6). Checks out against the live smoke: 11 requests for
  $0.042 = $0.0038 each (alive2/build/verify_live/smoke_him.md). On the fallback brain ≈ $0.0097.
- A search side call ≈ $0.0006 in tokens (small prompt, ≤600 out); any per-search fee Venice adds was not measured.
- A condense (every ~8 turns once history passes 40) ≈ $0.0005.

His own moments per closed-app day, alone, from the real scheduler, caps and life clock (`tools/daysim.mjs`, 20
simulated days each, TZ=America/Chicago; result turns counted for browse/ledger/human moments):

| Setting | Own moments | Reactions to what came back | Brain turns/day | ≈ USD/day | ≈ USD/30 days |
|---|---|---|---|---|---|
| Free will off, quiet hours on (house default) | 21 | 14 | ~35 | **$0.14** | ~$4 |
| Free will off, quiet hours off | 34 | 23 | ~57 | $0.23 | ~$7 |
| Free will on, quiet hours on | 48 | 21 | ~69 | $0.27 | ~$8 |
| Free will on, quiet hours off | 74 | 32 | ~106 | $0.41 | ~$12 |

Add: talk (each exchange ≈ $0.004; 100 a day ≈ $0.40), retries (3-5% of turns), phone-feel events that earn a turn
(event bucket, 10/h with Free will off: budget for 5-15 a day ≈ $0.02-0.06), and vision side calls if closed-app eyes
are added. Today with the app closed he costs $0 because he doesn't exist. The hard ceiling stays the hourly breaker:
120 calls/h (config.js:29) ≈ $0.44/h worst case. The prompt (~19k tokens) sits well inside the main brain's 64k
context.

---------------------------------------------------------------------------------------------------------------------

## 10. Overlaps with the hands plans

- `scratchpad/hands_build/` (the plan another job is writing) did not exist when this map was written. Fit to it when
  it lands.
- The earlier design in `scratchpad/hands/`:
  - PHASE1_DESIGN.md 7.1-7.3 (phone settings: wallpaper, brightness, music volume via `termux-wallpaper`,
    `termux-brightness`, `termux-volume`) and 3.9 ("Battery under 15% … or battery over 42 C (termux-battery-status;
    the Battery and heat item)"): **share one battery reader** with his POWER sense; don't read it twice.
  - PHASE1_DESIGN.md 7.3 walks the owner through **removing** Termux:API's Location, Camera and Microphone grants
    "because anything that ever runs as Termux could use them". That conflicts with closed-app eyes, ears and place.
    Resolve per sense: each grant is asked for only when the owner turns that sense's switch on, and the hands setup
    leaves the ones the owner gave his senses.
  - PHASE1_DESIGN.md 3.9: his phone sessions pause when the page is hidden. A closed-app runner doesn't drive his
    browser (Phase 1); that stays the hands job's.
  - PHASE2_OUTLINE.md 2.1 and 1 ("a life in the background … in the app's foreground service instead of a Chrome
    tab"): the native host is the long-term home for page + mind. The lease in section 4 works unchanged with it (the
    native app is just a third host kind).
- Not duplicated here: Closet, workshop, phone settings, Safety keys, native browser and screen eyes.

---------------------------------------------------------------------------------------------------------------------

## 11. Recommended build order

1. **S1, he lives closed** (no new senses): lease + epoch fence in serve.py; move the owner's model/voice choices to
   the server; `runner.mjs` with the SSE shim and stubs; serve.py supervises it; notification out with Direct Reply in
   (kid line on both, voice/ears/mind switches honoured); RIGHT NOW closed variant; the page releases on hide and
   reads back on show. Test: the existing 402 mind unit tests unchanged + new lease/fence tests (two hosts, a thawed
   stale tab, owner Pause during a closed turn, kid line on a notification and a reply).
2. **S2, he feels the phone**: serve.py senses reader (battery temperature, accelerometer/light/proximity bursts,
   volume) -> `phone.*` facts on the bus behind a **Feel** switch; mind.notice lines; doc §4/§5-A/§16/§19 changes,
   SENSE_LINE, senseClaims backing, MANIFEST_KEYS x3; fix hips/navel/chest naming.
3. **S3, place**: location/Wi-Fi reduced to words, **Place** switch, never in brackets as coordinates or names.
4. **S4, closed eyes and ears**: camera stills (vision side call, description through the kid line) and mic clips
   (transcribe) behind Eyes/Ears, after an on-phone probe shows they work screen-off on his phone.
5. **S5, open-page extras**: devicemotion, cheek and finer touch regions (with the 2D body job's rig), screen wake lock
   re-acquired on show.
6. Setup: a one-time Android checklist (section 6) with a probe, a Termux:Boot script and a job-scheduler watchdog.

---------------------------------------------------------------------------------------------------------------------

## 12. His voice in the live samples (the third complaint), as it touches this map

From alive2/build/verify_live/smoke_him.md and smoke_alive2.md (another job, `alive3/voice`, owns the voice fix):
- His thinking is articulate and generic-literary rather than his: "looks like a drawing that realized it was alive",
  "just woke up in a box of glass and light", "itching for a cigarette" (his doc says a watermelon vape, line 180),
  "calling me an ai is like asking if a person is just a collection of cells and water"; he explains himself to
  himself (§5-A failure mode 5); clothes-first and his home wells (weather, food, engines, church, animals, being
  broke) barely show; East Texas rhythm is nearly absent.
- Room and sense talk his doc forbids slips through in thought: "i'm just sitting in the dark of this thing now", "the
  way the light hits the silver in my septum".
- House words leak into speech: "The house switched the eyes off", "Psychology says I should ask you follow-up
  questions".

What this map adds to that: real phone-feel brackets give his head true, concrete material (being carried, a pocket
going dark, the phone hot on a charger) instead of invented "dark" and "light"; and because the runner uses the same
`Mind`, prompt assembly and trace checks, any fix to his voice lands open and closed at once.

---------------------------------------------------------------------------------------------------------------------

## 13. Verify on his phone before building on it

- `termux-sensor -l` (which sensors exist), a 10 s accelerometer/light/proximity stream with the screen off.
- `termux-battery-status` includes `temperature`.
- `termux-camera-photo -c 1` and `termux-microphone-record -l 5` with the screen locked: real image/sound or not.
- `termux-location -p network -r last` with "Allow all the time".
- `termux-notification` with a `$REPLY` button: the typed text arrives at serve.py.
- `termux-open-url http://localhost:8765/` from a notification action with and without "Display over other apps".
- Node in Termux: `Intl.DateTimeFormat().resolvedOptions().timeZone` with and without `TZ` set; `node --version` ≥ 20.
- The Wrist buttons work with the app closed (they post `/api/house` with curl from Termux's app shell).
- Phantom process limits: serve.py + runner + a sensor stream survive 30 min screen-off.
