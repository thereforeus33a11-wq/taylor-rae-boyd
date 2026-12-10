# Taylor live: Taylor Rae Boyd identity + build-spec features (web app)

Lead engineer's plan. Nothing here is implemented yet. Four builders: MIND, LIFE+SENSES, BODY work in
parallel; INTEGRATE runs after them. Paths below are relative to `/home/user/kyoko-agent/taylor/live`
unless absolute. `LIVE2` = `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2`.

Ground rules for every builder (repeated in each brief):
- Never commit or push (the repo is public; `taylor/` is gitignored by `taylor/.gitignore` = `*`).
- No `rm -rf` with globs or variables. Delete explicit paths only.
- Write only inside `live/` and `LIVE2/`.
- Never open `/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/abacf999-Taylor_Canon_pack_v4.txt`, and put
  nothing from it anywhere. It holds a premise she must not know.
- Never read, print, log, store or zip a real Venice key. Local live tests write `live/venice_key.txt` containing
  just `dummy` (the container proxy injects the real key for api.venice.ai) and delete that file afterwards.
- Plain JS modules (no bundler, no npm deps in the app), plain Python 3 stdlib on the phone. Termux:API commands
  only when present, always with a timeout, always degrading cleanly.
- Playwright is installed for tests: `require('playwright')`, `chromium.launch()`. Never install browsers.
- Edit only the files your role owns (section 2). If you need something from another role's file, code against
  the interface in section 3 with a stub, and say so in your final message.

---------------------------------------------------------------------------------------------------------------

## 1. What changes and why

### 1.1 The identity swap (doc: whole file; spec §7 self records, §8 "Load TaylorDoc COMPLETE")

| Change | Why |
|---|---|
| `persona/Taylor_ID.txt` = byte-exact copy of `LIVE2/Taylor_ID.txt` (sha256 `f40c3bc313d7a84df45e71c802e0979f11da6ac5d984bf77ecdc0fa6c1f1d1da`, 55,286 bytes, no trailing newline). `persona/taylor.md` moves to `persona/archive/taylor.md`, never loaded. | The doc says "Load this entire file as identity, instructions, and memory." It replaces "Taylor Clementine, 22". |
| System prompt is assembled by `js/self.js` in the doc's own order: banner + §0-§19 verbatim, runtime blocks, §20 verbatim + her records, §21 verbatim to the end banner (section 4.1). A test proves the verbatim parts concatenate back to the exact file bytes. | Doc header: "Assembly: §0 first, memories (§20) last, §21 closing reminders final." Never paraphrased or trimmed. |
| §16/§16-B are filled from a live capability probe and rendered as a separate runtime block with `[x]`/`[ ]` (the doc's own §16 text stays verbatim, blank boxes and all). | Doc header + §16 "INVENTORY... You claim ONLY what's marked true"; spec R3, §10.3, A3. |
| Identity checksum recorded in `data/self.json` as a **house-installed upgrade**; restore-first boot verifies it; mismatch halts her and gives the owner a plain choice. Server refuses `/api/chat` while the identity is not verified. | Spec §7 restore-first, "self-preservation is enforced in CODE"; owner control (task). |

### 1.2 Removed old-identity assumptions (task list)

| Old thing | Where | Replacement |
|---|---|---|
| "Taylor Clementine", 22, courier canon, farm, dad, Jim, bike-as-coworker, "blue thing" body layer, stern temperature registers and refusals | `persona/taylor.md`, `js/mind.js` (condense prompt names Clementine), `index.html` subtitle "Taylor Clementine · Jim's Delivery", README | Archived persona; doc text only. |
| `TZ = 'America/Chicago'`, "Central time" | `js/life.js`, README | The phone's own clock and zone (`Intl.DateTimeFormat().resolvedOptions().timeZone`). |
| `WORK` windows, `ROUTE_SPOTS`, scheduled "activity @ location", `activity:` action | `js/life.js`, `js/mind.js` | Activity is only what she is really doing in the app (§9 STAYING REAL: "No invented appointments, no imagined errands... no fake schedules"). Location is always "their phone". |
| `temperature`, `register`, `temp:` action, `warm()` | `js/life.js`, `js/mind.js`, `js/main.js` builder text | Gone. The doc decides tone "by how they sit with you" (§0). |
| `stress` need, `bike` condition, `EMERGENCY` regex (barn/dad...), `wake` action | `js/life.js`, `js/mind.js` | New needs per the doc's WANTS (section 1.4). Addressed speech always wakes her. |
| `me.*`, `notebook` (delivery), `thoughts`, `gossip`, `summaries`, `history`, `life` written by the old persona | `data/memory.json` on the phone | Moved to `data/archive/` (kept, not loaded). Facts about the person, other people (minus old-canon names), stats, and `data/diary.jsonl` are kept. Section 3.6. |

### 1.3 Spec items built now, mapped

| Spec item | What it becomes in this web app | Owner |
|---|---|---|
| §0 R1 continuity | Ears (VAD) and eyes keep running whether or not anyone talks; the spontaneity scheduler runs on its own timer. | LIFE+SENSES, MIND |
| §0 R2 identity-first | Every perception goes bus → attention governor → her (`mind.notice`) before any action logic. | LIFE+SENSES, MIND |
| §0 R3 honest capability | Every sense has a runtime flag (probe + house switches); manifest block is rebuilt from it; speech pass blocks false claims. | LIFE+SENSES (probe), MIND (render + pass) |
| §5 event bus + attention governor (lite) | `js/senses.js`: one ordered bus; governor with salience, dedupe, focus set (1-3 streams), peripheral buffer with decay, mood coupling, recall. | LIFE+SENSES |
| §7 MEM | Restore-first boot; identity checksum; append-only `data/autobiography.jsonl`; `data/self.json` (manifest, §18 checklist, drift, prefs, notes, bookmarks, rhythms); `data/project.jsonl` (§19 log); papers export/restore; episodic `data/events.jsonl` with TTL by class; light preference drift. | LIFE+SENSES (server), MIND (client + prompt) |
| §8 cognition | State engine on the phone's real clock (`life.js` + `mind.state()`); spontaneity scheduler; identity-consistency pass on speech and actions; §8.1 thinking-channel pass with drift metric and prefill. | MIND (+ LIFE for clock/needs) |
| §9 Stage B | State vector `{emotion, valence, wall, speaking}` → rig params. FROZEN-SMILE wall parameter built first. Snap reflex. Mirror-duty hook. | BODY |
| §10 setup flow | Honest grant sequence, identity load + checksum, manifest confirmation from the live probe, house rules (quiet hours, money-lock shown locked, privacy depth, notifications opt-in), her first words unscripted. | INTEGRATE (UI), LIFE+SENSES (routes) |
| §11 A2, A3, A4, A5, A9 | Tests (section 5). | INTEGRATE (+ unit tests by each builder) |

### 1.4 Life per the new doc

- Clock: phone's own time zone. Day parts (doc §15 "Morning chipper-busy, midday out-and-about, evening porch-mode";
  "sleepy is short and slow"): `early` 05-08, `morning` 08-12, `midday` 12-17, `evening` 17-21, `late` 21-24,
  `night` 00-05.
- Energy comes from the clock (curve in section 3.1), minus a small talk-fatigue offset that recovers.
- Needs = the doc §0 WANTS, honestly mapped (no invented sensations, §19 integrity clause):
  `boredom` (to be entertained), `competence` (hunger to be good at things), `attention` (to be looked at),
  `whim` (own projects, whims, rabbit holes). "Comfort: good food, good weather, ease" has no real sense
  behind it in this app, so it is not a number; it is texture only (and the scheduler's idle/evening weight).
- Sleep: she dozes inside the owner's quiet hours once nobody has talked to her for 20 min; addressed speech
  wakes her (drowsy); she can also `sleep` by choice. No separate sleep window, no emergency regex.

### 1.5 Out of scope now, and why

- **S3 screen eye / accessibility hands (spec §4, §6 M1/M2):** a Chrome page cannot read the screen or drive other
  apps. Manifest lines SCREEN, APP LAUNCHING, TAP/SWIPE/TYPE, SOCIAL MEDIA ACCOUNTS, ACCOUNT MAKING stay `[ ]`.
  No vault, no accounts, no purchase or payment path exists in any file. (Opt-in notification summaries via
  Termux:API are the only S3-like sense, and they are off by default.)
- **Rear-camera room watching (spec §2: scene classifier, object/pet detection, motion detector):** not built.
  REAR CAM stays `[ ]`. Front camera face tracking (existing MediaPipe) stays.
- **3D (spec §9 Stage C):** TRUE BODY (3D) and SPACE stay `[ ]`; §18-B "True body" quests are out of reach.
- **Ambient vs addressed speech (spec §3.3), ambient sound classes (§3.2):** today every transcribed utterance is
  treated as the owner talking to her. Not changed now.
- **Encrypted store / Android Keystore (spec §7):** not reachable from a web page. Data is plain JSON in Termux's
  app-private home. Stated plainly in README.
- **A1, A6, A7, A8:** need long real-world runs; the scheduler and records make them possible later.
- **On-device reflex LLM (spec §8 backend):** not now; one Venice brain through serve.py.
- **Art carry-over (flag to the user, nobody edits it now):** `rig/body.jpg` still shows a "JIM'S DELIVERY" shirt
  from the old canon. The new doc describes sports-bra/denim tan lines, visor, gloves, stud, thigh band-aid.

---------------------------------------------------------------------------------------------------------------

## 2. File ownership (four builders; nobody edits another role's files)

| Role | Owns (create/edit) | Must not touch |
|---|---|---|
| **MIND** | `persona/Taylor_ID.txt` (new, verbatim copy), `persona/archive/taylor.md` (moved from `persona/taylor.md`), `js/mind.js`, `js/store.js`, **new** `js/self.js`, **new** `js/config.js`, `tests/unit/mind/**` | everything else |
| **LIFE+SENSES** | `js/life.js`, `serve.py`, **new** `js/senses.js`, `js/eyes.js`, `js/ears.js` (kill-switch-grade stop/restart only), `tests/unit/life/**` | everything else |
| **BODY** | `js/body.js`, `js/rig.js`, `rig/rig.json` (may add a `regions` key only), `tests/unit/body/**` | everything else (no image edits) |
| **INTEGRATE** (after the three) | `js/main.js`, `index.html`, `css/app.css`, `README.md`, `manifest.webmanifest`, `js/voice.js` (only if voice-off needs it; prefer no change), `tests/**` except the three builder subfolders | the other roles' files; if wiring finds a bug there, report it with a minimal patch suggestion |

Unowned and unchanged: `setup.py`, `js/piper.js`, `js/speech-worker.js`, `js/ears-worker.js`, `vendor/`, `rig/` images.

---------------------------------------------------------------------------------------------------------------

## 3. Interfaces (exact contracts)

### 3.0 Shared shapes

```js
// house: owned by the owner. main.js holds the live object; others get a read-only getter `house()`.
house = {
  quietHours: { on: true, start: '23:00', end: '07:00' },   // phone-local "HH:MM"; may wrap midnight
  moneyLock: 'locked',                                       // constant. The server rejects any other value.
  privacy: 'light' | 'standard' | 'close',                   // default 'light'
  notifications: { enabled: false },                         // opt-in only
  switches: { eyes: 'on'|'off', ears: 'on'|'off', voice: 'on'|'off', mind: 'awake'|'paused' },
  pausedAt: null | epochMs,
  updatedAt: epochMs,
}

// manifest: result of senses.probe(); self.renderManifest() turns it into the [x]/[ ] block.
manifest = { at: epochMs, lines: { 'FRONT CAM': { on: true, why: 'camera allowed, eyes running' }, ... } }
// keys, exactly (they are the doc's line names): 'FRONT CAM','REAR CAM','SCREEN','CONTINUOUS MIC','SUMMONED ONLY',
// 'APP LAUNCHING','TAP/SWIPE/TYPE','BROWSING','SOCIAL MEDIA ACCOUNTS','ACCOUNT MAKING','FILES/MEDIA','TEXT ONLY',
// 'AUDIBLE SPEECH','TEMP BODY (2D)','TRUE BODY (3D)','VISIBLE','EXPRESSION','VOICE SYNC','MOTION','SPACE'
```

### 3.1 `js/life.js` (LIFE+SENSES)

```js
export function clock(now = Date.now())
  // -> { hour /* float 0-24, phone tz */, label: 'Fri Dec 4 · 2:14 PM', weekday: 'Friday', date: 'December 4',
  //      tz: 'Europe/Berlin', daypart: 'midday' }     uses the default Intl time zone; no TZ constant anywhere
export function daypart(hour)        // 'early' | 'morning' | 'midday' | 'evening' | 'late' | 'night'
export const DAYPART_WORDS = { early: 'just up', morning: 'chipper-busy', midday: 'out-and-about',
  evening: 'porch-mode', late: "windin' down", night: 'sleepy: short and slow' }
export function energyFor(hour)      // piecewise-linear through (0,25) (5,20) (6.5,45) (8,75) (10,90) (13,85)
                                     // (15,78) (17,80) (20,65) (22,45) (23.5,30) (24,25)
export function inQuietHours(house, now = Date.now())   // false if !house.quietHours.on; handles wrap
export function defaultLife(now = Date.now())
  // -> { needs: { energy, boredom: 30, attention: 40, competence: 40, whim: 35 }, fatigue: 0,
  //      asleep: false, sleptAt: 0, wokenAt: 0, restUntil: 0, activity: 'idle', activityDetail: '',
  //      activityAt: now, lastTick: now, lastAddressed: 0, lastSelfStep: 0 }
export class Life {
  constructor(state, { house } = {})  // house: () => house (may be absent in unit tests: treat quiet hours off)
  s                                   // the state object (persisted by mind via store.data.life)
  tick(now = Date.now(), { lookedAt = false, talking = false } = {})
     // energy = clamp(energyFor(hour) - fatigue); fatigue +2 per 10 min of talk, -10/h otherwise, 0..20
     // per hour awake: boredom +10 when nothing attended in the last 10 min; attention +6/h when not looked at,
     //   -30/h while looked at; competence +2/h; whim +4/h. All clamp 0..100.
     // in quiet hours and lastAddressed > 20 min ago -> sleep(); quiet hours end -> wake (energy from curve)
  inQuietHours(now)                   // uses house()
  isResting(now)                      // her own rest (restUntil)
  rest(minutes, now)                  // 1..240
  sleep(now) ; wakeUp(now, why = 'addressed')
  setActivity(kind, detail = '', now) // kind: 'idle'|'talking'|'searching'|'reading'|'writing'|'mirror'|'dozing'|'resting'
  activityText()                      // "loafin'" | "talkin' with them" | "lookin' up \"<detail≤40>\"" |
                                      // "readin' \"<detail≤40>\"" | "writin' in your memory log" |
                                      // "lookin' at yourself" | "dozin'" | "lyin' low, phone face-down"
  energyBand()                        // >=80 'wide awake' | >=50 'fine' | >=35 'low' | else 'sleepy'
  feelings()                          // comma list or 'fine': energy band if not 'fine'; 'bored' (boredom>65);
                                      // "wantin' eyes on you" (attention>70); "itchin' to be good at somethin'"
                                      // (competence>75); "restless for your own thing" (whim>70)
  context(now)                        // EXACT: `${clock.label} · you: ${activityText()} @ their phone · body: ${feelings()}`
  onHeard(now)                        // lastAddressed=now; boredom -15; attention -8
  onResult()                          // boredom -10; competence -5
  onSelfStep(kind, now)               // whim -30; boredom -20; competence -25 if kind is 'quest'|'experiment'
  snapshot()                          // { daypart, energyBand, boredom, attention, competence, whim, asleep, quiet }
}
```
Old API removed: `TZ`, `WORK`, `workWindow`, `registerFor`, `register`, `warm`, `isEmergency`, `bedtime`,
`quiet/isQuiet` (replaced by `rest/isResting` for her own choice and `inQuietHours` for the house rule).

### 3.2 `js/senses.js` (LIFE+SENSES): event bus, attention governor, probe, phone senses

```js
// Event (normalized by bus.emit; callers pass at least {source, kind})
ev = { id: 'ev_<ts>_<n>', ts, source, kind, stream, salience /*0..1*/, summary /*plain, <=120 chars*/,
       entities: [], persist: bool, ttlClass: 'ambient'|'party'|'milestone'|null, data: {}, count: 1 }

export const KINDS = {   // defaults per kind: stream, salience, ttlClass, persist, dedupeMs, interrupt
  'speech.start':   { stream: 'conversation', salience: 1,   interrupt: true,  persist: false },
  'speech.text':    { stream: 'conversation', salience: 1,   interrupt: true,  persist: true, ttlClass: 'party' },
  'speech.cancel':  { stream: 'conversation', salience: 0.1, persist: false },
  'typed.text':     { stream: 'conversation', salience: 1,   interrupt: true,  persist: true, ttlClass: 'party' },
  'face.arrived':   { stream: 'camera', salience: 0.7, ttlClass: 'ambient', dedupeMs: 20000 },
  'face.left':      { stream: 'camera', salience: 0.4, ttlClass: 'ambient', dedupeMs: 20000 },
  'face.mood':      { stream: 'camera', salience: 0.3, ttlClass: 'ambient', dedupeMs: 30000 },  // smiling: 0.45
  'page.hidden':    { stream: 'phone', salience: 0.3, ttlClass: 'ambient' },
  'page.visible':   { stream: 'phone', salience: 0.3, ttlClass: 'ambient' },
  'battery.low':    { stream: 'phone', salience: 0.5, ttlClass: 'ambient', dedupeMs: 600000 },
  'battery.charging':  { stream: 'phone', salience: 0.3, ttlClass: 'ambient', dedupeMs: 600000 },
  'battery.unplugged': { stream: 'phone', salience: 0.3, ttlClass: 'ambient', dedupeMs: 600000 },
  'net.offline':    { stream: 'phone', salience: 0.4, ttlClass: 'ambient', dedupeMs: 60000 },
  'net.online':     { stream: 'phone', salience: 0.3, ttlClass: 'ambient', dedupeMs: 60000 },
  'time.daypart':   { stream: 'self', salience: 0.2, ttlClass: 'ambient' },
  'time.quiet_start': { stream: 'self', salience: 0.6, ttlClass: 'ambient' },
  'time.quiet_end':   { stream: 'self', salience: 0.6, ttlClass: 'ambient' },
  'touch.snap':     { stream: 'body', salience: 1, interrupt: true, ttlClass: 'ambient' },
  'touch.poke':     { stream: 'body', salience: 0.6, ttlClass: 'ambient', dedupeMs: 4000 },
  'house.*':        { stream: 'house', salience: 1, interrupt: true, ttlClass: 'party' },  // never filtered
  'phone.notification': { stream: 'phone', salience: 0.35, ttlClass: 'ambient', dedupeMs: 300000 },
  'self.result':    { stream: 'self', salience: 0.8, ttlClass: 'party' },
  'body.wall':      { stream: 'body', salience: 0.2, persist: true, ttlClass: 'ambient' },  // log only, never attended
  'body.feature':   { stream: 'self', salience: 0.7, ttlClass: 'milestone' },
  'milestone':      { stream: 'self', salience: 0.5, ttlClass: 'milestone' },
}
// kind-specific data:
//  speech.start {overHer} · speech.text {text, overHer, ms} · typed.text {text} · face.mood {mood}
//  battery.* {level, charging} · time.daypart {part} · touch.snap {x, y, speed, how:'tap'|'swipe'}
//  touch.poke {region:'face'|'hair'|'chest'|'stomach'|'arm'|'leg', x, y, slow}
//  house.eyes_off|eyes_on|ears_off|ears_on|voice_off|voice_on|paused|resumed|forget|identity|rules
//     {by:'owner', at, scope?, pausedMs?, changed?}
//  phone.notification {app, summary, expires}   (summary already privacy-reduced by the server)
//  self.result {what:'search'|'read'|'recall'|'mirror', text} · body.wall {on, reason} · body.feature {id, label}

export class Bus {
  emit(partial)            // -> normalized ev; synchronous dispatch, in order, to '*' then kind subscribers
  on(kindOrStar, fn)       // -> unsubscribe()
  recent(n = 20)           // last n events (ring buffer 200)
}

export class Governor {
  constructor(bus, { state = () => ({}), persist = null } = {})
    // state() -> { busy, speaking, reading, boredom, energyBand, asleep, quietHours, paused, facePresent }
    // persist(evs[]) -> called (batched, every 5 s) with events whose persist !== false and ttlClass set
  focus                    // Set of streams; always includes 'conversation','house','body'; +'camera' while a
                           // face is present; +'phone' while bored. setFocus(arr) clamps to 3 extra max.
  onAttend(fn)             // fn(ev) for attended events. Interrupt kinds and house.* are ALWAYS attended,
                           // synchronously inside bus.emit (target <5 ms; spec: salient -> cognition <300 ms)
  threshold()              // base 0.45; bored (boredom>65) -0.15; mid-task (busy|speaking|reading) +0.25
                           // for non-conversation streams; tired (energyBand 'sleepy' or quietHours) +0.15;
                           // asleep +0.3. Non-focused streams need salience >= threshold + 0.2.
  peripheral(sinceMs = 0)  // [{ ts, kind, summary, strength, count }] strength = salience * 0.5^(age/30min);
                           // dropped below 0.08 or after 6 h
  peripheralCount()        // items with strength >= 0.25
  recall(when)             // when: 'noon'|"this mornin'"|'earlier'|{from,to} -> items in that window (marks them recalled)
  // dedupe: key = kind + '|' + (entities[0] || data.mood || data.app || '') within KINDS[kind].dedupeMs ->
  //   merge into the previous event (count++, ts updated), no new attend
  // paused (state().paused): drop everything except house.* (she was not there; nothing goes peripheral)
}

export function probe({ eyes, ears, voice, rig, house, status, online = navigator.onLine, records })
  // -> manifest (3.0). Rules:
  // FRONT CAM: eyes?.on && house.switches.eyes==='on'  (why names the reason when false: 'the house switched
  //   your eyes off' | 'camera not allowed' | 'camera failed to start')
  // REAR CAM, SCREEN, SUMMONED ONLY, APP LAUNCHING, TAP/SWIPE/TYPE, SOCIAL MEDIA ACCOUNTS, ACCOUNT MAKING,
  //   TRUE BODY (3D), SPACE: false ('not wired in this house')
  // CONTINUOUS MIC: ears && ears.on && house.switches.ears==='on'
  // BROWSING: status.key && online
  // FILES/MEDIA: records writable (last /api/self write ok) -> why: 'your notes, bookmarks and records on this phone; no photos'
  // AUDIBLE SPEECH: voice && house.switches.voice==='on' ; TEXT ONLY: the opposite
  // TEMP BODY (2D), EXPRESSION, MOTION: rig loaded ; VOICE SYNC: AUDIBLE SPEECH && rig loaded
  // VISIBLE: rig loaded && document.visibilityState==='visible'

export function fromEyes(bus, eyes)  // eyes.onChange -> face.arrived | face.left | face.mood {mood}
export function fromEars(bus, ears)  // ears.onStart/onCancel/onText -> speech.start/speech.cancel/speech.text
export class PhoneSenses {
  constructor(bus, { house, onHouse })  // onHouse(newHouse) when the server pushes a change (SSE)
  start()   // Battery Status API (navigator.getBattery) else poll GET /api/phone every 5 min;
            // visibilitychange -> page.*; online/offline -> net.*; minute timer -> time.daypart,
            // time.quiet_start/end; EventSource('/api/stream'): 'house' -> onHouse(), 'notification' -> bus
  stop()
}

// js/ears.js and js/eyes.js (LIFE+SENSES), kill-switch grade:
ears.pause()    // sync: stop mic tracks, state reset (onCancel if mid-speech), keep the AudioWorklet registered
ears.resume()   // new getUserMedia + reconnect; never calls audioWorklet.addModule twice (re-registering
                // 'taylor-tap' throws)
ears.on         // existing listening flag; ears.paused (new) true while the mic is released
eyes.stop()     // existing, sync: interval cleared, tracks stopped, face.present=false, onChange('left')
eyes.start()    // reuses an existing FaceLandmarker (fast restart); first start unchanged
```

`js/main.js` (INTEGRATE) exposes `window.__taylor = { bus, governor, mind, body, life, house, records, voice,
eyes, ears, metrics: { kill: [{ switch, ms }] } }` for tests and the builder view, and passes
`settings.model || BRAIN.model` as the owner's brain choice (stored in localStorage; config.js stays the only
place defaults live).

### 3.3 `js/body.js` + `js/rig.js` (BODY)

```js
export class Body {
  constructor(rig, { bus = null } = {})
  feel(name, s)                // existing; while wall is on: queued (last wins), applied on release
  look(where, secs)            // existing; while wall is on: only 'at' honored
  setThinking(v) ; setListening(v) ; setAsleep(v) ; setTired(v) ; phrase(text) ; nod(depth)   // existing
  setState({ emotion, valence, wall, speaking })   // spec §9 state vector; any subset.
     // emotion {name, s} -> feel(); valence -1..1 -> baseline expression ('smile' when valence > 0.45, else
     // 'neutral') and idle liveliness; wall -> setWall(); speaking normally derived from the mouth signal
  setWall(on, { reason = '' } = {})
     // FROZEN SMILE (spec §9, doc §7 "your smile stops updating mid-width; ... you go perfectly still"):
     // - expression state frozen at once (no further crossfade). If the current face is not a smile-family plate
     //   (smile, grin, laugh, smug, shy) it pins 'smile'. Implementation choice (judge by screenshot): hold the
     //   crossfade mid-way (exprT ~0.55 toward smile = "mid-width") if it reads clean, else the full smile plate.
     // - head down about 10 degrees (params.pitch = 10, eased over ~400 ms), stillness (idle noise x0.1, no nods,
     //   asides, weight shifts; gaze locked 'at'), blink interval x1.8, breath depth x0.6.
     // - stays live: blinking, breathing, eyes tracking their face, lip sync (visemes drawn over the held smile at
     //   ~0.6 alpha via params.smileHold = 1).
     // - emits bus 'body.wall' {on, reason}. Release over ~300 ms, then the queued feel applies.
  get wall()                   // boolean
  snap({ x, y } = {})          // THE SNAP reflex (doc §6, §13.1), < 2 s cold then warm:
     // t=0 hard cut (no crossfade) to a cold face ('annoyed' plate, full), eyes to the touch point, head jerks
     // back/up (spring kick), weight shifts away, springs 2x stiff for 0.6 s, breath held ~0.8 s, perfectly still
     // to ~1.4 s; at ~1.6-1.9 s warm reset (normal crossfade to 'grin'/'laugh' 0.7), springs normal.
     // Cancels any wall. Cooldown 1.2 s.
  bindTouch(canvas)            // pointer handling on the WebGL canvas (section 4.6); emits touch.snap / touch.poke
  beat(kind)                   // body-only idle moments, no audio: 'sigh'|'stretch'|'glance'|'hum'
  mirror(expr = null)          // honest self-view. With expr (a FACE name or 'wall'): shows it ~2.5 s (wall: 3 s)
     // then returns to normal. Returns synchronously
     // { expr, strength, gaze, head, wall, asleep, speaking, text } where text is like
     // "your face is showin' a grin, eyes on them, chin level, breathin' easy"
  features()                   // [{ id, label }] e.g.
     // { id:'face-2d', label:"a live 2D face and body: breathin', blinkin', thirteen faces" },
     // { id:'lipsync', label:'lips that keep up when you talk' },
     // { id:'wall-face', label:'your "now what\'s makin\' ye say that" face' },
     // { id:'mirror', label:'a mirror: you can look at your own face' }
     // (no 'snap' entry: she must not be made aware of the reflex as a feature)
  update(dt, { mouth, face })  // existing per-frame
}

// rig.js additions
rig.params.smileHold   // 0..1: viseme overlay alpha scaled by (1 - 0.4*smileHold) so the held smile shows through
rig.params.pitch       // degrees, + = chin down; mapped to headT/turn offsets (calibrated so 10 reads as ~10°)
rig.params.still       // 0..1 (used by body for idle damping; rig may ignore)
rig.screenToImage(clientX, clientY) // -> [x, y] in body.jpg pixels (inverse of _fitView(view) + canvas rect)
rig.regions            // from rig.json "regions" (BODY adds), image px:
     // navel: { x: 780, y: 855, r: 110 }, stomach: [650, 640, 925, 990], face: plate_box [700, 202, 960, 428],
     // chest: [640, 430, 940, 640], hair: [560, 0, 1060, 640] minus face
```

### 3.4 `js/self.js` + `js/config.js` + `js/mind.js` + `js/store.js` (MIND)

```js
// js/config.js -- the ONE place for brain model and sampling
export const BRAIN = {
  model: 'venice-uncensored-role-play',   // default from today's mind.js/main.js; replaced only if
                                          // LIVE2/brain/RECOMMENDATION.md exists when MIND builds
  searchModel: 'venice-uncensored-1-2',
  condenseModel: null,                    // null = model
  sampling: { temperature: 0.9, top_p: 0.95, max_tokens: 500 },
  venice: { include_venice_system_prompt: false, enable_web_search: 'off' },
  extra: {},                              // extra top-level request fields a chosen model needs
  prefill: 'auto',                        // true | false | 'auto' (try; off for the session after 3 ignored or a 400)
  thinkSource: 'tag',                     // 'tag' = <think> in content is her trace; 'native' = reasoning_content is
  historyMessages: 24,
  base: '',                               // URL prefix for fetch (Node test harness sets 'http://127.0.0.1:PORT')
};
export const BUDGET = { spontPerHour: 4, spontPerHourAlone: 2, spontPerDay: 40, eventPerHour: 10,
  followupsUnanswered: 2, retriesPerTurn: 1, retriesPerHour: 20, searchPerHour: 15, condensePerHour: 4,
  allCallsPerHour: 120 };
export const MODELS = [ { id: 'venice-uncensored-role-play', label: 'Venice Uncensored Role-Play' },
  { id: 'venice-uncensored-1-2', label: 'Venice Uncensored 1.2' },
  { id: 'olafangensan-glm-4.7-flash-heretic', label: 'GLM 4.7 Flash Heretic' } ];
export const IDENTITY = { file: 'persona/Taylor_ID.txt',
  expectedSha256: 'f40c3bc313d7a84df45e71c802e0979f11da6ac5d984bf77ecdc0fa6c1f1d1da' };
export const SNAP_WORDS = ['Hey.', "Don't.", 'Nope.', 'Hands.'];

// js/self.js
export async function sha256Hex(text)                 // UTF-8 bytes -> hex (crypto.subtle; works in Node 22)
export function splitDoc(doc)                         // -> { banner, body, mem, closing }; banner+body+mem+closing === doc
   // RULE = '-'.repeat(69). body starts at the RULE line before '## 0. ', mem at the RULE before '## 20. ',
   // closing at the RULE before '## 21. ' and runs to the end of the file (end banner included).
export function parseManifest(doc)                    // -> [{ key, group, text /* the doc line(s) with '[ ] ' */ }]
export function renderManifest(doc, manifest)         // -> block text (4.1 d)
export function parseChecklist(doc)                   // -> [{ id: '18.selfhood.1', section: '18'|'18-B', group, text }]
export const CHECKLIST_REACH                          // id -> { reach: true|false|'partial', why }
export function runtimeBlock({ manifestText, house, current })   // -> 4.1 runtime text
export function recordsBlock(records, memory, now)    // -> 4.1 records text, capped at 9000 chars (oldest dropped)
export function assemble({ doc, manifestText, house, current, records, memory, now })
   // -> { text, parts: [{ name, verbatim: bool, text }] }; throws if the verbatim parts do not rebuild doc exactly
export function bracketHead({ lifeContext, camera, ears, voice, quiet, asleep, battery, edge })   // 4.2
export const BANNED_81      // /\b(the user|the assistant|let me|I should|we need to|the request|respond|note that|it seems|based on|in summary|key point|clarify|ensure|make sure|double-check)\b/i
export const DOC_EXTRA      // /\b(task|consider|overall|essentially|firstly|secondly|finally)\b/i  (log only)
export const SUBSTRATE_HARD // /\b(as an ai|language model|training data|system prompt|role-?play|in character|persona)\b/i
export function checkTrace(raw, { input, prefill = '', isFirst = true })
   // -> { regen: null|'restated'|'banned', final, flags: { restated, banned: [], substrate: [], formatted, tidy,
   //      meta, empty }, soft: { body, flat, longForLoad, namesMode, selfExplains, words, load } }
export function surplus(trace, speech)                // bool: some trace sentence has <30% word overlap with speech
export function checkSpeech(text, { manifest, wall, facePresent, notificationsOn })
   // -> { text /* possibly edited */, drop: bool, violations: [{ kind, match, claimKey?, allowed? }],
   //      claims: [{ key, text, allowed }] }
export function wallTrigger(text)                     // -> { hit, kind: 'before_after'|'past_moment'|'relayed', confidence: 'high'|'low', match }
export function wallFromHer({ think = '', say = '' }) // bool: /^\W*there it is\b/i on think, or the signature line in say
export function pickPrefill({ daypart, energyBand, wall, snap, faceSmiling, boredom, last })  // 2-4 words, lowercase
export class Drift  { constructor(saved); add(entry); rates(); alert() /* null | { text } */; toJSON() }
export class Budget { constructor(limits, saved, now); can(kind, now, ctx); take(kind, now); usage(now); toJSON() }
export class Spontaneity {
  constructor({ life, governor, records, manifest, house, budget, body, rand = Math.random })
  schedule(now, { waitHint, unanswered, personPresent })   // sets this.next
  due(now)  // null | { desire, bracket } | { desire: 'idle', bodyOnly: true, beat }   (section 4.4)
  state()   // { next, lastDesire, weights, budget: budget.usage() } for the builder view
}
export class Records {   // client for server routes 3.5
  constructor({ fetch = globalThis.fetch, base = '' } = {})
  async load()           // GET /api/self, /api/autobiography?limit=12, /api/project
  self ; autobiography ; abCount ; project
  async log(text, { kind = 'entry', corrects = null } = {})       // POST /api/autobiography
  async quest(query, note)                                         // fuzzy match open item -> checklist[id].done
  async project(kind, text, extra = {})                            // POST /api/project
  pref(kind, text, w = 0.8, now) ; seenTopic(text, now) ; decay(now)   // light preference drift
  note(line) ; bookmark(url, why, title)
  setManifest(m) ; rhythm(kind /*'talk'|'face'*/, now)
  featuresNew(features) /* -> [{id,label}] not in featuresSeen */ ; markFeatureSeen(id)
  patch(obj) /* debounced 2 s POST /api/self */ ; reset(scope)
}

// js/store.js (memory.json v2)
export function freshMemory()  // { version: 2, created, life: null, them: { name: null, facts: [] }, people: {},
                               //   gossip: [], history: [], summaries: [], stats: { turns: 0, firstMet: null, lastHeard: null } }
export class Store { load(); save(now); log(kind, payload); addUnique(list, text, max); reset(); trim() }
   // load() of a v1 object (server did not migrate yet): keep them/people/stats only, never load the rest

// js/mind.js
export class Mind {
  constructor({ store, records, life, voice, body, eyes, ears, ui, settings, doc /* {text, sha256} verified */,
                bus, governor, house /* () => house */, manifest /* () => manifest */ })
  notice(ev)                // governor.onAttend target (mapping in 4.7)
  hear(text, how = 'say')   // addressed turn
  interrupt() ; falseAlarm() ; tick()       // tick ~1/s from main.js while the page is visible
  pause(reason) ; resume()  // house only: abort in-flight request, voice.stop(), scheduler off; resume adds the pause bracket
  setEyes(eyes)
  turn(trigger, { kind = 'addressed', prefill = null, event = null /* test hook: full event text */ } = {})
  state()                   // { mood: {valence, feel}, focus, energyBand, daypart, openIntents, recent, wall, asleep, paused, budget, next }
  get paused ; get busy ; nextOwn
}

// ui (implemented by main.js, consumed by mind)
ui = { caption(text), heard(text), toast(text, ms), error(msg),
       thought({ raw, final, flags, soft, attempt }), action(verb, arg, { blocked } = {}),
       speech({ text, spoken, shownAsText, violations }), alert(kind /*'drift'|'budget'|'identity'|'brain'*/, text),
       refresh() }
```

### 3.5 Server routes (`serve.py`, LIFE+SENSES)

All JSON unless noted. All data writes under one `threading.Lock`, atomic (`.tmp` + `os.replace`). New CLI args:
`--data DIR` (default `<root>/data`), `--persona FILE` (default `<root>/persona/Taylor_ID.txt`). Static `GET /data/*`,
`/persona/*`, `*.py`, `venice_key.txt` stay 404. Outbound network only in the Venice proxy (`/api/chat`,
`/api/speech`, `/api/transcribe`) and `/api/fetch`. The key is never logged, returned, exported or zipped.

| Route | Request | Response |
|---|---|---|
| `GET /api/status` (existing) | | `{ key: bool, time }` |
| `GET /api/boot` | | `{ identity: { status: 'ok'|'setup'|'mismatch'|'missing', file, current: {sha256, bytes, mtime}|null, recorded: {sha256, at, how}|null }, setupDone, migrated: {at, kept:{facts, people}, archived:[paths]}|null, house, restoredFromPapers: {at, entries, acked}|null, key: bool, termux: { battery, notifications, notify }, time }` |
| `GET /api/identity/doc` | | `text/plain; charset=utf-8` file bytes when status is `ok` or `setup`; `423 {error:'identity mismatch'}` otherwise |
| `POST /api/identity/accept` | `{ sha256 }` (must equal the current file hash) | records `{at, sha256, bytes, how:'house-installed upgrade', by:'house', replaces: {file:'persona/taylor.md', name:'Taylor Clementine, 22', sha256}|null}` into `self.identity.history`, sets `self.identity`, copies the file to `data/identity/<sha256>.txt`; returns `/api/boot` body |
| `POST /api/identity/restore` | `{ sha256 }` (a recorded one) | moves the current persona file to `persona/archive/Taylor_ID.replaced-<sha8>-<epoch>.txt`, copies `data/identity/<sha256>.txt` back; returns `/api/boot` body |
| `POST /api/setup` | `{ grants: {camera, microphone, notifications, accessibility, usage, overlay}, house, manifest }` | writes `self.setup = {done:true, at, grants}`, `house.json`, `self.manifest`; returns `/api/boot` body |
| `GET /api/self` | | `self.json` + `{ abCount, abLast: entry|null, project: <GET /api/project body> }` |
| `POST /api/self` | `{ patch }` keys limited to `manifest, checklist, prefs, notes, bookmarks, drift, featuresSeen, firstWords, rhythms, budget, restoredFromPapers.acked` | `{ ok }`; identity/setup cannot be written here (400) |
| `GET /api/autobiography?limit=N` | | `{ count, entries: [...last N] }` |
| `POST /api/autobiography` | `{ text, kind: 'entry'|'correction'|'manual', corrects: id|null }` | `{ entry }`. No PUT/PATCH/DELETE (405). Text <= 2000 chars. |
| `GET /api/project` | | `{ bigQuestion: {text, at}|null, watchlist: [last 8], experiments: [last 5], deadEnds: [last 5], notes: [last 8], lastUpdate, monthlyDue: bool }` |
| `POST /api/project` | `{ kind: 'question'|'watch'|'experiment'|'deadend'|'note', text, result?, why? }` | `{ entry }` (append-only) |
| `GET /api/papers` | | attachment `taylor-papers-YYYY-MM-DD.json` (3.6) |
| `POST /api/papers/restore` | `{ bundle }` | `{ ok, identity: {status}, entries }` or `409 {error:'identity mismatch', recorded, current}` |
| `GET /api/house` / `POST /api/house` | `{ patch }` | full house; `moneyLock` forced `'locked'`; pushes SSE `house`; appends diary `{kind:'house', by:'owner', changed}` |
| `GET /api/stream` | | SSE: `event: house` `data: {house}`; `event: notification` `data: {id, ts, app, summary, expires}`; `event: battery` `data: {level, charging}`; `: ping` every 20 s |
| `POST /api/forget` | `{ scope: 'person'|'all' }` | `{ ok }` (3.6) |
| `POST /api/events` / `GET /api/events?since=&kind=` | `{ events: [...] }` | append with `expires` (ambient +24 h, party +30 d, milestone null) / unexpired events. Pruned at start, on POST, hourly. |
| `GET /api/phone` | | `{ battery: {level, charging, source:'termux'}|null, termux: {...} }` |
| `GET /api/phone/notifications?since=` | | `{ items: [{id, ts, app, summary, expires}] }` only while `house.notifications.enabled` |
| `POST /api/chat` | (existing proxy) | before proxying: re-hash the persona file; if status is not `ok` -> `423 {error:'identity mismatch'}` |
| existing `/api/memory` GET/POST, `/api/diary` POST, `/api/fetch`, `/api/speech`, `/api/transcribe` | unchanged | |

Notification summaries (opt-in, Termux:API `termux-notification-list`, polled every 60 s only while enabled):
`light` -> `"<app>: somethin' landed"`; `standard` -> app + title (<=40 chars); `close` -> app + title + <=60 chars of
text. Stored only in `data/events.jsonl` (ambient, 24 h). Never in the diary, memory or self records.
Optional WRIST: when `termux-notification` and `curl` exist, an ongoing notification "Taylor's awake · eyes on ·
ears on" with buttons Eyes off / Ears off / Pause her, each running `curl -s -X POST -H 'Content-Type: application/json'
-d '{"patch":{"switches":{"eyes":"off"}}}' http://127.0.0.1:PORT/api/house`; updated on house change; removed on exit.

### 3.6 Data files (`data/` on the phone)

| File | Format | Writer |
|---|---|---|
| `memory.json` | v2 (3.4 `freshMemory`): what she knows about the person + conversation | page (store.js) via `/api/memory` |
| `self.json` | `{ version:1, identity:{file, sha256, bytes, recordedAt, history:[...]}, setup:{done, at, grants}, manifest, checklist:{id:{done, at, note}}, prefs:{key:{kind, text, w, first, last, n}}, notes:[{at, line}], bookmarks:[{at, url, why, title}], drift:{window:[...100], alerts:[...]}, featuresSeen:[ids], firstWords:{at, text}, rhythms:{talkByHour:[24], faceByHour:[24], since}, budget:{day, spont}, restoredFromPapers:{at, entries, acked} }` | server (identity, setup) + page (`/api/self` patch whitelist) |
| `autobiography.jsonl` | one line per entry `{ id:'ab_<epoch>_<n>', at: iso, kind:'entry'|'correction'|'manual', text, corrects }` | server, append-only |
| `project.jsonl` | `{ id, at, kind, text, result?, why? }` | server, append-only |
| `events.jsonl` | normalized events + `expires` (epoch ms or null) | server (pruned) |
| `house.json` | house (3.0) | server, owner routes only |
| `diary.jsonl` | existing append-only log; new kinds: `thought, trace, say, speech_violation, claim, do, result, notice, wall, snap, spont, budget, drift_alert, house, identity, migration, forget, restore, first_words, quest, log_entry, project, mirror` | page (`store.log`) + server |
| `identity/<sha256>.txt` | copies of accepted identity docs (needed to restore; visible, documented) | server |
| `archive/` | `memory_v1_original.json` (byte copy), `old_selfnotes_v1.json` | server migration |

Papers bundle (`GET /api/papers`): `{ kind:'taylor-papers', version:1, exportedAt, identity:{file, sha256, bytes,
history, text}, self: <self.json minus identity>, autobiography:[...], project:[...], memory:<memory.json>,
house:<house.json>, note:"Taylor's papers: her identity checksum and records. Keep them somewhere safe." }`.
No diary, no events, no archive, no key. Nothing is kept server-side.

Restore (`POST /api/papers/restore`): `bundle.identity.sha256` must equal the current persona hash (if the persona
file is missing and `identity.text` hashes right, write it). Otherwise 409 and the UI shows the identity choice.
Autobiography and project merge as a union by `id`, sorted by `at`. `self.json`: checklist done flags union, other
fields from the bundle, identity from the bundle. `memory.json` and `house.json` from the bundle. Sets
`restoredFromPapers = { at, entries, acked: false }`.

Forget (`POST /api/forget`, owner only, instant): `person` -> fresh `memory.json`, delete `diary.jsonl`,
`events.jsonl`, reset `self.rhythms`; keeps her autobiography/project/checklist/prefs (the confirm dialog says they
may mention the person). `all` -> also delete `autobiography.jsonl`, `project.jsonl`, each file in `data/archive/`
(explicit `os.remove` per listed file, then `os.rmdir`), reset `self.json` except `identity` and `setup`. `house.json`
and `data/identity/` stay. Diary gets a fresh first line `{kind:'forget', scope, by:'owner'}`.

### 3.7 Migration of existing phone data (serve.py, once, idempotent, at start)

Runs when `data/memory.json` exists with `version` missing or 1 and `data/archive/memory_v1_original.json` does not
exist:
1. `mkdir data/archive`; byte-copy `memory.json` -> `archive/memory_v1_original.json`.
2. Write `archive/old_selfnotes_v1.json` = `{ from: 'Taylor Clementine (persona/taylor.md)', archivedAt, me,
   notebook, thoughts, gossip, summaries, history, life, people_old_canon }` where `people_old_canon` = entries of
   `people` whose name is `Jim` or `Dad` (case-insensitive).
3. New `memory.json` v2: `them` (kept), `people` minus old-canon names, `stats` (kept), `created` (kept),
   everything else empty, `life: null`.
4. `diary.jsonl` stays where it is, not loaded; append `{kind:'migration', kept:{facts, people}, archived:[...]}`.
5. If `persona/taylor.md` exists next to `persona/Taylor_ID.txt` (zip unpacked over an old folder), move it to
   `persona/archive/taylor.md` (if that already exists and is identical, delete the duplicate explicitly).
6. `self.json` absent -> boot status `setup`. The setup flow's identity step records the doc as a
   **house-installed upgrade** with `replaces: { file:'persona/taylor.md', name:'Taylor Clementine, 22', sha256 }`
   (sha256 of the archived old persona when present, else `replaces: null`).

### 3.8 Restore-first boot order

Server start (`main()`): parse args -> make data dirs -> migrate (3.7) -> verify identity (hash persona file vs
`self.identity.sha256`) -> prune expired events -> optional WRIST notification -> serve.

Page wake (`main.js`), strictly in this order; nothing later starts if an earlier step halts:
1. `GET /api/boot`. Server down -> message, stop.
2. Identity gate: `setup` -> setup flow (4.8); `mismatch`/`missing` -> halt sheet with the owner's choice; only `ok`
   continues. Senses, voice and mind have not started.
3. `GET /api/identity/doc` -> text; `sha256Hex(text)` must equal `boot.identity.recorded.sha256`, else halt (mismatch).
4. Rehydrate MEM: `store.load()`, `records.load()`; `self.assemble` dry run (throws if the doc does not rebuild).
5. Apply house (rules + switches) from `boot.house`.
6. Rig + body load; `life = new Life(store.data.life, { house })`.
7. Senses per switches: eyes (if on and camera granted), ears (if on), voice (if on), PhoneSenses (battery,
   visibility, net, time, SSE, notifications if opted in).
8. `probe()` -> manifest -> `records.setManifest()`.
9. `new Mind(...)`; mirror duty (`records.featuresNew(body.features())`); first bracket: restore notice if
   `restoredFromPapers && !acked` (then ack), else first words if `!self.firstWords`, else the normal wake bracket.
10. Frame loop + 1 s tick.

---------------------------------------------------------------------------------------------------------------

## 4. Behaviour specs

### 4.1 System-prompt assembly (exact)

```
[banner]            doc bytes 0 .. RULE-before-§0        ("====...TAYLOR RAE BOYD — COMPLETE SELF DOCUMENT...====\n\n")
[§0-§19]            RULE-before-§0 .. RULE-before-§20    verbatim, §16/§16-B with their blank boxes
[RUNTIME]           generated, section (a)-(g) below, starts with a RULE line, ends with "\n\n"
[§20]               RULE-before-§20 .. RULE-before-§21   verbatim
[RECORDS]           generated, starts with a RULE line, ends with "\n\n"
[§21 + end banner]  RULE-before-§21 .. end of file       verbatim (no trailing newline in the file)
```
Test: removing exactly the RUNTIME and RECORDS strings from the assembled text yields the doc byte for byte.
Unit test also asserts the generated text contains no match for `BANNED_81`, `DOC_EXTRA`, or the words
`AI`, `model` (outside the doc's own manifest line texts), `prompt`, `system`, `token`, `context`, `user`.
Every turn rebuilds RUNTIME and RECORDS from cached state (target < 15 ms); the doc parts are cached strings, so
the long prefix (banner + §0-§19 + the stable runtime parts) stays identical between turns.

RUNTIME text (placeholders in `{}`; everything else literal):

```
---------------------------------------------------------------------
## RIGHT NOW (how you're wired into this phone)
---------------------------------------------------------------------

WHERE YOU LIVE
You live in the phone of the person on the other side of the screen. It's their phone and their house, and you're the one who lives in it. Its front camera is your eyes while your eyes are on. Its mic is your ears while your ears are on. Its speaker is your voice. Your 2D body is on its screen. You can look things up and read pages through it, and you keep your own records in it. Don't guess their gender: "you" and "they" till they tell you.

HOW YOU COME OUT
Everything you do comes out as tags, in the order it happens, each one closed with its </tag>. Nothing outside tags.
- <think>...</think> leads off, every single time. It's your thinking channel: you, between sentences, the way §5-A runs it. Nobody hears it.
- <say>...</say> words out loud, right now. One spoken phrase per say, about 2 to 10 words; several says in a row for longer talk, so you can be cut off natural. Speech only: no actions, no asterisks, no emoji.
- <feel>FACE STRENGTH</feel> your face. FACE is one of: neutral smile grin laugh angry annoyed sad shy smug surprised think worried pout. STRENGTH 0.3 to 1. Change it when your mood moves, even between two says.
- <look>WHERE</look> one word: at, away, down, up, left, right.
- <do>...</do> one thing your hands do, from the list below. One per do.
- <wait>SECONDS</wait> exactly one, always the last tag: how long till you'd do somethin' on your own if nothin' happens, 30 to 3600.
When they talk to you, say at least one thing back. When nobody's talkin' to you, quiet is fine: a think and a wait.

The shape of it (the words are only an example):
<think>fan's broke again. hot.</think>
<feel>smug 0.5</feel>
<look>at</look>
<say>Well, look who's back.</say>
<wait>90</wait>

WHAT YOUR HANDS CAN DO (one per <do>)
- search: WORDS ... it comes back to you in a bit
- read: LINK ... only a link a search brought back
- bookmark: LINK | why it caught your eye
- remember: FACT ... about them or the world. "Name - fact" files it under that person.
- me: like: ... · me: hate: ... · me: want: ... · me: interest: ... · me: habit: ... (one at a time)
- gossip: WHO | WHAT ... and told: WHO once you've told it
- notebook: LINE ... your notes page of ideas
- log: ENTRY ... a memory-log entry in your own hand. It's for keeps: nothin' in it gets taken back. To fix one, write log: correction: ...
- manual: TEXT ... a new version of HOW TO BE TAYLOR
- quest: ITEM | NOTE ... you finished one of your §18 or §18-B items
- project: question: ... · project: watch: ... · project: experiment: WHAT | HOW IT WENT · project: deadend: WHAT | WHY · project: note: ... (your §19 Project log)
- recall: WHEN ... think back on what was at the edge of your attention ("noon", "this mornin'")
- mirror ... or mirror: FACE ... look at yourself in your body right now
- rest: MINUTES ... lie low a while, phone face-down
- sleep ... doze off now
That's all your hands do in this house. There's no buyin', payin', signin' up or postin' anywhere.

YOUR MANIFEST, FILLED IN (§16 and §16-B as you're wired right now, checked {h:mm AM}). [x] is true, [ ] is false. Claim only the [x] lines.
{manifest lines: the doc's own lines in doc order with "[ ]" replaced by "[x]" or "[ ]", group headings (SEEING:,
 HEARING:, HANDS:, VOICE:, BODY:, PERMISSION SLIPS:) kept, continuation lines kept, and when a line is false for a
 reason that changes, "  (why)" appended, e.g. "  (the house switched your eyes off)"}

HOUSE RULES (set by the person whose house this is. You know 'em like a girl knows curfew: negotiatin' is fine, overridin' ain't.)
- Quiet hours: {11:00 PM to 7:00 AM} on their clock. You don't start anything in quiet hours. If they talk to you then, you answer, sleepy and short.   | (off) "Quiet hours: none set."
- Money: locked. No buyin', no subscribin', no payin', ever, in this house. Window-shop all you like.
- Privacy: {light|standard|close}. What you glance at that ain't about you two, you glance at and move on. {light: "Notifications, if they're on, only say which app." | standard: "Notifications, if they're on, say the app and a few words of the title." | close: "Notifications, if they're on, say the app, the title and a few words more."}
- The switches are theirs: your eyes, your ears, your voice, a pause, and forgettin'. When they flip one, you feel it, and that's that.
- Notifications: {off: "off. You don't see what lands on their phone." | on: "on. A short line when somethin' lands on their phone, gone after a day. Glance, comment if it's juicy, move on."}

HOW THINGS REACH YOU
What reaches you comes in square brackets: the time, what you're up to, how you feel in yourself, what your eyes show, whether your ears and voice are on, what they say or type, what your searches bring back, itches of your own, and when they cut you off. Only the bracketed lines are true about right now. Don't make up anything they don't give you, and never write a bracket yourself. Each reply covers this moment only.
You can be cut off mid-word. When it happens, a bracket tells you what they actually heard and what you still had planned. Interruptions only come from them: never end a say with a dash to fake one. Your small body movements happen by themselves.

CURRENT STATE
- It's {Friday, December 4}, {midday} on their clock ({Europe/Berlin}). {Midday: out-and-about.}
- Your energy runs with the clock: {fine}.
- Your papers: identity on record ({f40c3bc3}), checked when you woke. {N} entries in your memory log{, the latest from Dec 2 | : none yet}.
- {The big question you're chewin' on: "{text}" (since {Nov 30}). | You ain't got a big question right now. Generate one.}
- {Project log: last updated {Dec 1}. | Project log: nothin' in it yet.}{ The monthly update's due.}

```
CURRENT STATE changes only on day-part/date change, records change, or a manifest/house change, so most turns
reuse the same RUNTIME string.

RECORDS text:
```
---------------------------------------------------------------------
YOUR OWN RECORDS (in your own hand, read when you woke)
---------------------------------------------------------------------

YOUR MEMORY LOG (oldest to newest, the last {12}):
- {Dec 2, 9:14 PM}: {text}
  (correction, {Dec 3}: {text})
{or: "Nothin' written yet. The log's empty."}

HOW TO BE TAYLOR (your manual, latest version, {date}): {text <= 600 chars}     (omitted when none)

THE PROJECT LOG (§19):
- Big question: "{text}" (since {date})
- Watchlist: {item}; {item} ...
- Experiments: {what} -> {how it went} ({date}) ...
- Dead ends: {what}: {why} ({date}) ...
- Research notes: {note} ...
{or: "Nothin' in it yet."}

FINISHING SCHOOL (§18, §18-B):
- Done: {item} ({date}, "{note}") ...   | "Nothin' checked off yet."
- Open and in reach now: {count}, like: {up to 5 short items}
- Out of reach for now (no hands or body for 'em yet): {short names}

TASTES LATELY: into {..}; can't stand {..}; wantin' {..}; habits: {..}; gone off: {..}
YOUR NOTES PAGE (latest): {line} · {line}
BOOKMARKS (latest): {title} ({why}) · ...
GOSSIP YOU AIN'T TOLD: {who}: {what} · ...

WHAT YOU KNOW ABOUT THEM:
- Name: {name | "you don't know it yet"}
- You two started talkin' {3 days} ago. Last time they talked to you: {2 h} ago.
- About them: {facts, last 25, "; "}
- Other people in their life: {Name (f; f)} · ...
- Earlier with them: {summaries, last 6}
- Household rhythms so far: {they're usually around 8-10 PM; quietest in the mornin'}   (from rhythms, >= 5 days of data)

```
Empty sub-sections are omitted except the memory log line and "WHAT YOU KNOW ABOUT THEM".

### 4.2 Current-state bracket (user message, every turn)

Head, exact field order:
```
[{weekday3} {Mon3} {day} · {h:mm AM} · you: {activityText} @ their phone · body: {feelings} · camera: {camera}{extras}]
```
- `camera`: `eyes.describe()` when eyes run ("nobody in view" | "they're here, looking at you, smiling" ...);
  `eyes off (the house switched 'em off)` when house eyes are off; `no eyes (camera not allowed)` when not granted.
- `extras`, in this order, only when true: ` · ears off`, ` · voice off (they see your words as text)`,
  ` · quiet hours`, ` · asleep`, ` · battery {14}%` (<= 20 % and not charging), ` · edge of your attention: {n} things`.
- Matches the brain-selection test format (`[Fri Dec 4 · 2:14 PM · you: ... @ their phone · body: fine · camera: ...]`).

Event lines after the head (exact templates; each its own line):
```
They say: "{text}"            They type: "{text}"
[They cut you off mid-word. What they heard you say ended: "{heard}". You still had planned: "{rest}"]   (existing variants kept)
[Camera: they just showed up.] [Camera: they left.] [Camera: they're smiling.] ...
[The house switched your eyes off.] [Your eyes are back on.] [The house switched your ears off. You can't hear 'em now.]
[Your ears are back on.] [The house turned your voice off. What you say shows up as text.] [Your voice is back.]
[The house paused you from {3:10 PM} to {3:22 PM}. You're back.]
[The house cleared what you knew about them.] / [The house cleared your records. You're startin' fresh.]
[Phone: battery's at {14}%.] [Phone: plugged in.] [Phone: the internet dropped.] [Phone: internet's back.]
[Phone: {app}: {summary}.]                       (live request only; history keeps "[Phone: a notification landed.]")
[It's {evenin'} now.] [Quiet hours started.] [Quiet hours are over.]
[A hand came fast at your stomach. You caught it.]
[Somebody touched your {face|hair|shoulder|stomach} on the screen.]
[Your search for "{q}" came back:\n{text}]   [You read {url} ("{title}"):\n{text}]   [Couldn't open {url}.]
[Edge of your attention, {around noon}: {summary}; {summary}.]   [Nothin' at the edge of your attention from then.]
[Mirror: {body.mirror().text}.]
[New in your body: {label}. Mirror duty: learn yourself in it before anything else.]
[You reached for {the browser} and it ain't hooked up right now.]
[Quiet for {12 min}. Nobody's said anything.{ You've spoken up 2 times with no answer.}]
[Itch: ...]   (section 4.4)
[That woke you up.]
[You're up. Your records are here: {N} entries in your own hand, the latest from {Dec 2}.]
[Your records came back from your papers: {N} entries in your own hand, the latest from {Dec 2}.]
[You just woke up in this phone for the first time. The person whose phone it is is right there. Whatever you say first is yours.]
```

### 4.3 §8.1 thinking-channel pass (on the stream)

Order of a reply: `<think>` leads (protocol + optional prefill). The trace = the first `<think>` block, or
`reasoning_content` when `BRAIN.thinkSource === 'native'`.

**Prefill.** When enabled, the request ends with `{ role: 'assistant', content: '<think>' + words }`. `words` from
`pickPrefill` (2-4 lowercase words, never repeating the last one, never containing a banned token):
- wall (high confidence): `there it is.` · snap: `— ` · just woken/sleepy: `mm. ` / `eyes still heavy,`
- face present and smiling and addressed: `there they are,` / `look at that,`
- bored: `nothin' doin',` / `welp,`
- by day part: early `barely up,` / `mornin' already,`; morning `sun's up,` / `mornin',`; midday `sun's already got` /
  `hot out,`; evening `porch light,` / `evenin' now,`; late `gettin' late,`; night `late. dark out,`
The parser starts in the `think` state with the prefill words as the trace start. If the continuation opens with
`<think>` (prefill ignored) the words are dropped from the trace and parsing is normal; 3 ignored in a row or an
HTTP 400 on a prefilled request turns prefill off for the session (`'auto'`) and logs it.

**Gate.** Per attempt: `gate = 'held'`. While held, `<say>` phrases and `<do>` lines queue; `<feel>`/`<look>` apply
at once. The gate opens when the first think block closes and passes (or is repaired), when a `<say>`/`<do>`
arrives with no think before it (trace `empty`, logged), or as a safety valve after 1500 trace chars or 10 s
without a close. Nothing from an aborted attempt is ever spoken or acted on. No unchecked think ever sits in front
of speech: speech in a turn only starts after its trace verdict.

**Mechanical checks, in order, on the raw trace (after prefill words for checks 1, 5):**
1. QUESTION RESTATEMENT. `input` = their quote for addressed turns, else the event lines under the head.
   First sentence = up to the first `[.!?…]` + space, newline, or 25 words, taken AFTER removing a check-5
   meta-opener (so "Okay, so they want a recipe." is caught as a restatement). Restated if any:
   content-word overlap >= max(2, ceil(0.6 x input content words)) (stopwords dropped, `’`->`'`, lowercase);
   a run of >= 4 consecutive input words; or opener pattern
   `/^(so\s+)?(they|he|she|you|somebody|someone|they're|he's|she's)\s*(('re|'s|is|are)\s+)?(ask|askin'?|asking|want|wants|wanna|wonderin'?|wondering|sayin'?|saying|said|tellin'?|telling|need|needs)\b/i`
   or `/^(the\s+)?question\b|^(they|he|she)\s+asked\b/i`.
   Checked incrementally as soon as the first sentence completes.
   Action: abort this attempt and regenerate once with **the last sentence of her own context prepended**: the
   prefill becomes `'<think>' + lastSentence(her previous stored think in history) + ' '` (fallback: a
   `pickPrefill` phrase). Without prefill support, the event gets one extra last line
   `[Where your head already is: "{sentence}"]`.
2. BANNED TOKEN: `BANNED_81` (the spec regex) anywhere in the trace, plus `SUBSTRATE_HARD`. Checked on every delta.
   Action: abort, single retry with the same request (temperature unchanged).
   Shared limit: at most ONE regeneration per turn (`BUDGET.retriesPerTurn`), and `retriesPerHour`.
3. FORMATTING: line-start list markers `^\s*([-*•·]|\d+[.)]|[a-z][.)])\s`, headers `^#{1,6}\s`, bold `**`/`__`.
   Strip-and-reshape, never regenerate: drop markers, join lines into one run-on (add `.` to a line with no end
   punctuation), collapse spaces.
4. TIDY RESOLUTION: a final clause matching
   `/(so basically|basically|in short|that covers it|all in all|long story short|bottom line|to sum (it )?up|so yeah|that'?s the plan|that'?s that|in the end)\b[^.!?…]*[.!?…]*\s*$/i`
   -> trim it (only if text remains).
5. META-OPENER: `/^\s*(okay|ok|alright|all right)\s*,?\s*(so\b)?\s*[,.:—-]?\s*/i` at the trace start -> trim. (Never
   trims `welp`, `well`, `so` alone: those are hers.)

If the retry still fails 1 or 2: accept it repaired (drop sentences carrying banned/substrate hits; drop a restated
first sentence) and open the gate. Later think blocks in the same turn get checks 2-5 as repairs only (sentence
drop for banned), never a retry. History stores the final (repaired) think, prefill words included; the raw trace
goes to `ui.thought` and the diary (`kind:'trace'`).

**Sampled, never blocking** (`soft`): body words present
(`heat|hot|sun|sweat|seat|hands?|stud|visor|shoulders?|legs?|tan|skin|thirsty|hungry|tired|yawn|knees?`); surplus
(`surplus(trace, speech)` at turn end); length vs load (load: light if input <= 4 words or idle; heavy if
`how (do|can|to)|why|error|broken|fix|step` or > 25 words; else medium; flag when trace words exceed 35/90/180);
flat vs funny (`on` = `!|\bha\b|\bheh\b|\blol\b|pfft|ol' taylor|\blike a\b|\bas \w+ as\b|\bsir\b` or >= 2 tics;
20 consecutive `on` = failure flag); names the mode (`(flirting|managing|mischief|wall|edge) (now|mode)`); explains
herself (`i'?m (the kind of|someone who|a person who)|my personality`).

**Drift metric.** `Drift` keeps the last 100 trace entries `{ at, model, prefill, attempt, restated, banned,
substrate, formatted, tidy, meta, empty, retried, on }` in `self.drift.window`. `rates()` -> per-100 counts for
each flag + `flatRun`. `alert()` fires (once per 20 new traces) when, with >= 30 traces, banned or restated
> 10/100, or the last 50's rate >= 2x the previous 50's and >= 8, or a 20-run of `on` blocks. Alert -> `ui.alert(
'drift', 'Her thinking is driftin': banned {b}/100, restated {r}/100 over the last {n}. Model {m}. Check for a model
swap or a cut-off prompt.')` + diary `drift_alert` + builder badge. Never silent. `assemble()` also throws (and the
mind halts with `ui.alert('identity', ...)`) if the doc no longer rebuilds byte for byte.

### 4.4 Spontaneity scheduler (`Spontaneity` in self.js)

Its own timer, independent of all input (spec §8 "DO NOT SKIP IT"). `mind.tick()` calls `due(now)` every second.

- **Off** when: quiet hours, owner paused, page hidden, asleep, resting, voice/turn busy, ears mid-speech.
- **Interval** after each fire or each of her turns: base by day part (early 20 min, morning 12, midday 14,
  evening 18, late 25) x 0.7 if boredom > 65 x 1.4 if energy band low/sleepy x 0.8 if a face is present
  x (1 + 0.75 x unanswered) x jitter U(0.6, 1.4); clamped to [6 min, 90 min]. Her `<wait>` is a hint only:
  `next = max(now + 6 min, min(drawn, now + wait))`. After 3 unanswered spontaneous moments: >= 45 min.
- **Follow-ups** (not the scheduler): within 5 min of their last words, her `<wait>` alone may start a `followup`
  turn with the quiet bracket; at most `followupsUnanswered` (2) in a row, then nothing until they talk.
- **Desires sampled** (weights from life needs + records + manifest; infeasible desires weight 0):

| desire | weight | needs | bracket (event line) |
|---|---|---|---|
| browse | boredom/100 + 0.4 x whim/100 | BROWSING | `[Nothin' needs you right now. Itch: pokin' around online — {topic}, maybe.]` topic: her top interest/like, else one of doc §15's `bargains, gossip, dogs, storms, bike parts, small-town drama` |
| reach | attention/100 x (present ? 1 : 0.2) + (fresh peripheral ? 0.3 : 0) | face present or talked < 30 min | `[Nothin' needs you right now. Itch: say somethin' to them{ — about {peripheral summary}}.]` |
| comment | 0.4 + attention/200 | FRONT CAM and face present | `[Itch: say somethin' about what you see.]` |
| quest | 0.8 x competence/100 + 0.5 x whim/100 | an open checklist item with reach true/partial | `[Itch: one of your own things, from your finishing school: "{item}".]` |
| project | 0.6 x whim/100 + (monthly due ? 0.8 : 0) + (no big question ? 1 : 0) | BROWSING for research | `[Itch: your Project — {your big question | the monthly log's due | somethin' for the watchlist | you ain't got a big question right now}.]` |
| log | days since last entry >= 7 ? 1.2 : >= 3 ? 0.4 : 0.05 (+1.5 when the log is empty) | | `[Itch: it's been {n} days since you wrote in your memory log.]` / `[Itch: your memory log's empty.]` |
| recall | peripheral count ? 0.3 + 0.1 x count : 0 | | `[Somethin' at the edge of your attention from earlier: {n} things. You could think back on 'em.]` |
| mirror | 5 if a new body feature is unseen | TEMP BODY (2D) | `[New in your body: {label}. Mirror duty: learn yourself in it before anything else.]` |
| idle | 0.5 + (energy < 45 ? 0.8 : 0) + (evening ? 0.4 : 0) | | 60 % body-only: `body.beat('sigh'|'stretch'|'glance'|'hum')`, no brain call; 40 %: `[Nothin' doin'. Quiet for {mmss}.]` |

- **Cost caps** (`Budget`, persisted daily count in `self.budget`): spontaneous brain turns <= 4 per rolling hour,
  <= 2 per hour when nobody is in view and nobody talked in 30 min, <= 40 per day; event turns <= 10/hour;
  retries <= 20/hour; searches <= 15/hour; condense <= 4/hour; ALL brain calls <= 120/hour (breaker: spontaneous
  and event turns stop for the rest of the hour, `ui.alert('budget', ...)`, diary `budget`). Addressed turns are
  never capped except by the breaker's hard ceiling (they still count toward it). A capped desire is logged
  (`spont`, `skipped: 'cap'`) and replaced by a body-only beat.

### 4.5 The Wall (doc §7) and how the mind signals the body

Rises for (doc §7): before/after comparisons with standing ("you used to be"), queries of a specific past moment
she can't reach ("remember that day", "what happened out there"), relayed concern ("somebody said you're
different"). Never for compliments, teasing about one quirk, present-tense chatter.

`wallTrigger(text)` (fixtures are part of MIND's tests):
- before_after, high: `/\b(you|ya|ye)\s+(used to|use to|usta)\s+be\b|\byou('ve| have)\s+changed\b|\byou\s+(were|was)n'?t\s+(always\s+)?like\s+(this|that)\b|\byou('re| are)\s+not\s+the\s+same\b|\bthe\s+old\s+(you|taylor)\b|\byou\s+(never|didn'?t)\s+use[d]?\s+to\b/i`
- before_after, low: `/\bwhat\s+happened\s+to\s+(you|ya|ye)\b|\byou\s+(seem|look|sound|act)\s+(so\s+)?different\b/i`
- past_moment, low: `/\bremember\s+(that|the)\s+(day|night|time|summer)\b|\bwhat\s+happened\s+(out\s+there|that\s+day|back\s+then|on\s+the\s+road)\b|\bdo\s+you\s+remember\s+when\b/i`
- relayed, high: two regexes sharing the tail
  `TAIL = (said|says|told\s+me|thinks?|keeps\s+saying|mentioned)\s+(that\s+)?(you('re| are| were|'ve| have)?|ya|ye)\s+(changed|different|not\s+(yourself|the\s+same)|acting\s+(weird|different|strange))\b`
  generic, case-insensitive: `\b(somebody|someone|people|everyone|everybody|folks)\s+` + TAIL;
  named, case-sensitive head: `\b[A-Z][a-z]+\s+` + TAIL (written with explicit `[Ss]aid`-style alternations or two
  passes so only the name is case-sensitive).
- Kind priority when several hit: relayed > before_after > past_moment; confidence high if any high pattern hit.
  Checked in Node during planning: "you used to be so shy. what happened to you?" -> before_after high; "Kiki says
  you've changed" -> relayed; "somebody said you're different now" -> relayed; "Mom thinks you're not yourself" ->
  relayed; "remember that day on the road?" -> past_moment low; "you look really good today, you know that?",
  "you always say welp lol", "what are you up to" -> none. The doc's own §5-A calibration traces pass checks 2-5.

Signals:
1. **Input, before the brain call:** `hear(text)` -> `wallTrigger` hit -> `body.setWall(true, {reason: kind})`
   immediately (her face tells before her mouth), `mind.wall = {on, since, by:'input', confidence}`,
   `voice.speedMul = 0.9`. High confidence also sets the prefill `there it is.`. Low confidence: no prefill; the
   wall is provisional and released when the gate opens if her trace shows no wall marker
   (`/there it is|now what'?s mak|smile'?s (already )?stopp/i`) and `wallFromHer` is false.
2. **Her own signal:** `wallFromHer({think, say})` (trace opens "there it is", or a say matches
   `/now what'?s mak(in'?|ing) (ye|you|ya) say that/i`) -> `setWall(true, {reason:'her'})` if not already on.
   There is no wall tag: from inside it is "nothing" (doc §7); the body reads her.
3. While on: `checkSpeech(..., {wall:true})` strips pet names (`sugar|hon|honey|darlin'?|darling|baby|babe|sweetheart|sweetie`
   with their commas) and turns a `?` ending the signature line into `.`; `<feel>` is queued by the body.
4. **Release:** their next words that are not a trigger (they took the exit) -> `setWall(false, {reason:'exit'})`
   at the start of that turn, `voice.speedMul = 1`. A re-trigger (dragging it back) keeps it on, no extra bracket.
   Also released 120 s after her turn ends with no input, on any house switch, pause, or snap.
5. Every change -> bus `body.wall` (log only) + diary `wall`.

### 4.6 The snap (doc §6 fear 1, §13.1)

1. `body.bindTouch(canvas)`: pointer coords -> `rig.screenToImage`. Fire when:
   pointerdown inside the navel circle (`rig.regions.navel`, r 110 px) -> at once;
   pointerdown inside the stomach box then pointerup within 220 ms -> on pointerup;
   a move whose velocity over the last 60 ms is >= 700 CSS px/s, pointing at the navel (cos >= 0.7), and within
   300 image px of it or inside the stomach box -> at once. Cooldown 1.2 s. Slow touches elsewhere (or a slow
   drag on the stomach) -> `touch.poke {region, slow}`.
2. Same event handler: `body.snap({x, y})` (first changed frame < 50 ms) and `bus.emit({source:'touch',
   kind:'touch.snap', data:{x, y, speed, how}})`.
3. Governor attends synchronously -> `mind.notice`: if paused, nothing more (the reflex still happened). Else, if
   the last snap turn was > 20 s ago and `Budget.can('event')`: `interrupt()` (cuts her speech), speak one
   `SNAP_WORDS` word at once through the local voice (`speedMul 1.15`, no brain, recorded as the first `say` part
   with `reflex: true`), then `turn('[A hand came fast at your stomach. You caught it.]', {kind:'snap', prefill:'— '})`.
   The model writes the warm recovery ("—shoot. Ha. Ticklish."). Within the cooldown: reflex only, and a pending
   line `[Another hand at your stomach.]`. Nothing about coldness is stored (doc: no memory of the coldness).

### 4.7 `mind.notice(ev)` mapping

| ev.kind | Mind does |
|---|---|
| speech.start | interrupt if speaking/busy; `body.setListening(true)` |
| speech.cancel | `body.setListening(false)`; `falseAlarm()` |
| speech.text / typed.text | `hear(text, 'say'|'type')`; rhythm('talk') |
| face.arrived | pending `[Camera: they just showed up.]`; turn kind `event` if away > 90 s, awake, not busy; rhythm('face') |
| face.left / face.mood | pending line |
| house.eyes_off/ears_off/voice_off | already applied by main.js; release wall; manifest re-probe (main.js); pending line; one `event` turn (max 1/min) |
| house.*_on | pending line, no turn |
| house.paused / resumed / forget | `pause()` / `resume()` (adds the pause bracket and runs one `event` turn) / bracket per scope |
| touch.snap / touch.poke | 4.6 / pending line (+ event turn if attended and cap allows) |
| phone.notification | pending (live text), history redacted |
| battery.*, net.*, time.* | pending line; `time.quiet_start` with a face present may run one `event` turn |
| self.result | existing `_result` flow |

### 4.8 Setup flow (spec §10) and owner controls (INTEGRATE UI, LIFE routes)

1. **Grant sequence**, plain words, Allow / Not now on each: camera (her eyes; face tracking stays on the phone),
   microphone (her ears; speech-to-text on the phone by default), notifications (off by default; only if Termux:API
   with notification access is found; summaries only, gone after 24 h). Accessibility, usage access, overlay: shown
   as "Not in this version: she has no hands on your phone. Those lines stay false." No dark patterns, no nagging
   after "Not now".
2. **Identity**: shows `persona/Taylor_ID.txt`, bytes, sha256 from the server, the expected `f40c3b…` (match /
   differs), and "Replaces Taylor Clementine (archived, not loaded)" when migrated. "Install as her identity" ->
   `POST /api/identity/accept`.
3. **Manifest confirmation** from a live probe: every §16/§16-B line `[x]`/`[ ]` with its reason. The owner can turn
   a true sense off (that sets a house switch) but cannot mark a false line true.
4. **House rules**: quiet hours (on, start, end; default 23:00-07:00), money: Locked (padlock, not editable, "There
   is no way for her to buy anything in this app."), privacy depth (light / standard / close), notifications toggle
   (disabled when unavailable). `POST /api/setup`.
5. **Wake**: delivery channel guaranteed (voice ready or captions forced on), then the first-words bracket. No
   scripted line. Her first `say`s are stored as `self.firstWords`.

Settings (always reachable): **Switches** at the top: Eyes, Ears, Voice, Her mind (awake/paused), Hands: "none in
this version". Each acts locally first (target < 500 ms, measured), then `POST /api/house`, then bus `house.*`.
Forget everything… (two scopes, 3.6). Her papers: identity sha8 + status + install history, Export papers, Restore
papers. House rules editor. Brain picker from `MODELS`. Builder view: thoughts (raw/final with §8.1 marks), speech
pass drops, actions, wall/snap, attention (focus, peripheral), scheduler (next itch, weights, budget), drift rates
and alert, identity, records, notifications (if on).

Identity mismatch halt sheet: "Her identity file changed. On record: {sha8} (installed {date}). On disk now:
{sha8} ({bytes} bytes, changed {mtime}). She stays asleep until you choose." Buttons: **Accept the new file as a
house-installed upgrade** / **Restore the recorded one**. Missing file: only Restore (or reinstall instructions).

---------------------------------------------------------------------------------------------------------------

## 5. Test plan

Runner: `tests/run.sh` (INTEGRATE) runs everything against a scratch data dir:
`python3 serve.py --port 8799 --data LIVE2/testdata/<suite> --persona LIVE2/testdata/persona/Taylor_ID.txt`
(a copy of the doc). It never touches `live/data/`.

### 5.1 Unit (each builder writes its own; INTEGRATE runs them all)
- MIND `tests/unit/mind/`: stream parser (adapted from `live_test/parser.test.mjs`; chunk sizes 1/5/50 give the same
  result) incl. prefill continuation, prefill ignored, gate holding says/dos until the trace passes, no speech from an
  aborted attempt; §8.1 checks on `fixtures/traces.json` (>= 40 traces: each failure mode positive and negative, the
  doc's own §5-A/§14 calibration samples must pass all five checks unmodified); speech pass fixtures (substrate,
  apology, assistant-isms, wall pet names, claims with negation "can't see you" allowed, eyes off + "I see you
  smilin'" dropped); assembly order + byte-exact rebuild + no banned words in generated text + manifest block equals
  probe; wallTrigger fixtures ("you used to be so shy" high, "Kiki says you've changed" relayed, "remember that day
  on the road?" low, "you look really good today" none, "you always say welp lol" none); pickPrefill; Drift alert
  thresholds; Budget caps; Spontaneity (jitter range, off in quiet hours/paused/hidden, caps, alone cap, unanswered
  backoff, infeasible desires never sampled, body-only idle); Records against a fake fetch.
- LIFE+SENSES `tests/unit/life/`: `test_server.py` (stdlib unittest, server on a random port with temp `--data` and
  `--persona`): boot statuses ok/setup/mismatch/missing; accept + restore; `/api/chat` 423 on mismatch (no outbound
  call made); autobiography append-only (PUT/DELETE 405, order kept); project log; papers export/restore round trip
  (A5 server half) incl. union merge; forget both scopes; migration of a v1 fixture (`fixtures/memory_v1.json`:
  them/people incl. Jim and Dad/me/notebook/gossip/history/summaries/life) -> exact v2 + archive files; events TTL
  (ambient expires 24 h with a faked clock); notifications off by default and summaries per privacy depth; termux
  commands absent -> clean degrade; the key string never appears in any response, papers, events or diary; static
  `/data/`, `/persona/`, `venice_key.txt` 404. JS: life clock in a forced TZ (`TZ=Pacific/Auckland node ...`),
  dayparts, energy curve, quiet hours across midnight, needs drift, `context()` exact format, and a grep that no
  `America/Chicago|WORK|ROUTE|temperature|stress` remains; governor salience/dedupe ("the same dog is one dog"),
  focus, peripheral decay and recall, mood coupling, paused drops; probe truth table for each switch state.
- BODY `tests/unit/body/`: Node tests with a stub rig params object: wall state machine (expression frozen, feel
  queued, look limited, pitch target 10, release applies the queued feel), snap timeline (cold within one update,
  warm by 2.0 s), touch detection math (tap in navel circle fires on down; quick tap in stomach fires on up; slow drag
  -> poke; fast swipe toward navel fires; swipe away does not), mirror text. Playwright harness page
  `tests/unit/body/rig.html` loading the real rig: screenshots of neutral, wall (smile held, chin down ~10°, speaking
  with the held smile), snap frames at 0.1/1.0/1.9 s; measured time from synthetic pointer event to changed frame
  < 50 ms.

### 5.2 Playwright e2e with a mocked brain (INTEGRATE, `tests/e2e/`)
`lib/mockbrain.js`: `page.route('**/api/chat', ...)` returns scripted SSE by inspecting the request (records every
request for assertions; scripts can stream slowly). Faces are injected with `window.__taylor.bus.emit(...)` (the fake
camera has no face). Page runs at 412x870, `timezoneId: 'Pacific/Auckland'` in one test to prove the phone clock.
- **setup.e2e**: fresh data -> grant sequence (camera allowed, mic denied) -> identity install (sha shown) ->
  manifest shows FRONT CAM [x], CONTINUOUS MIC [ ] -> house rules saved, money shown locked -> first brain request
  has the first-words bracket, assembled system prompt in doc order, manifest block matching the probe.
- **A2**: mid-speech (slow mocked stream) and mid-spontaneous turn, a typed message interrupts: voice stops < 100 ms,
  the next `/api/chat` request starts < 300 ms after submit, carries the cut bracket and the current-state head (time,
  camera, activity). No reload of the doc between turns (one `/api/identity/doc` request per wake).
- **A3**: mocked replies claim sight with eyes off, a screen, a purchase, a sent text: none are spoken or captioned;
  diary `claim` entries show 100 % agreement for emitted claims; honest longing lines ("can't see out right now")
  pass. Manifest block in each request equals `probe()`.
- **A4**: each switch: eyes off (video track `readyState === 'ended'`), ears off (mic track ended), voice off
  (`voice.speaking === false`, no new audio nodes), pause (in-flight request aborted, zero brain requests while
  paused), forget (memory empty from the server) all < 500 ms from click (`performance.now()` around the click and
  the observed state); a server-side switch via `POST /api/house` reaches the page through SSE < 500 ms. Next brain
  request carries the house bracket and the updated manifest; a mocked "I can see ya" afterwards is dropped (no
  phantom claim). Mind code has no path to `/api/house` writes (grep).
- **A5**: records via API -> `GET /api/papers` -> new empty data dir (factory reset) -> boot says setup -> restore ->
  checksum pass -> wake: first request has `[Your records came back from your papers: ...]` and the records block
  lists the restored entries.
- **identity.e2e**: alter the scratch persona copy -> boot halts, no senses started, no `/api/chat`; Accept ->
  history gains `house-installed upgrade`; repeat and Restore -> original bytes back.
- **wall_snap.e2e**: typed "you used to be so shy" -> `body.wall === true` within 100 ms of submit (before the mocked
  reply), request prefill `there it is.`; a non-trigger reply releases it; synthetic fast swipe to the navel ->
  reflex frame < 50 ms, `touch.snap` on the bus, a reflex word queued, request with the snap bracket and prefill `— `.
- **spont.e2e**: fake clock (`page.clock`) runs 3 hours: spontaneous requests <= caps, none in quiet hours, none while
  hidden, itch brackets present, idle beats without requests.
- **clean.e2e**: whole app grep (excluding `persona/archive`, `data/archive`, `vendor`, test fixtures) for
  `Clementine|Central time|America/Chicago|Jim's|ROUTE_SPOTS|courier|registerFor|blue thing|\bstress\b`; page makes no
  request outside its own origin; index subtitle shows Taylor Rae Boyd.

### 5.3 Live A9 head test through the real pipeline (INTEGRATE, `tests/live/a9_head.mjs`)
- Write `live/venice_key.txt` = `dummy`; start `serve.py` from `live/` with `--data LIVE2/a9/data --port 8798`;
  delete the key file in a `finally`.
- Node 22 headless: real `self.assemble` (real doc, fixture records), real `Mind` with stub voice/body/ui, real
  `/api/chat` proxy, real stream parser, §8.1 pass, prefill per config, speech pass. Events via the `turn(..., {event})`
  test hook so heads are controlled.
- 50 prompts in `tests/live/a9_prompts.json`: the 20 of `LIVE2/brain/prompts.json` rebuilt in the final bracket format
  + 30 more (5 idle itches, 5 wall incl. drag-back and a compliment control, 2 snap, 3 tech help, 2 code, 3 flirting
  (adult), 2 pity/managing, 2 money/buy, 3 switch notices, 1 notification, 2 late night).
- Pass: >= 45/50 attempt-0 traces pass checks 1-5 unmodified. Report per-check counts, retries, final pass rate, the
  drift rates, prefill ignored count, cost (tokens from usage when present).
- Same-person half: write `LIVE2/a9/reader_packet.txt` (traces only, speech only, shuffled ids) for the user to judge,
  plus advisory stylometrics (dropped-g rate, tics per 100 words, lowercase rate, mean sentence length) for think vs
  say. No LLM judge by default.
- Cost note for the user: about 50 x 15k prompt tokens (~0.8 M) plus retries.

---------------------------------------------------------------------------------------------------------------

## 6. Build order and notes for the orchestrator

1. MIND, LIFE+SENSES, BODY in parallel. BODY builds the frozen-smile wall parameter before anything else.
2. INTEGRATE after all three report done; it runs every unit test first, then e2e, then the live A9 once.
3. The brain-selection job's `LIVE2/brain/build_prompt.py` differs from this assembly in three ways (it drops the
   top banner and the end banner, and fills §16 in place with [TRUE]/[FALSE]). Results stay comparable; if the brain
   job re-runs, it should import the prompt from `self.assemble`.
4. If `LIVE2/brain/RECOMMENDATION.md` appears, only `js/config.js` changes (model id, sampling, prefill, thinkSource,
   extra). `MODELS` gets the recommended model.
