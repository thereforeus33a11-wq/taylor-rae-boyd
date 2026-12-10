# MAP_today: what Taylor has on the phone today, and where new hands plug in

App: `/home/user/kyoko-agent/taylor/live` (read only for this map; nothing under it was edited).
Line numbers are from the files as they stand on 8 Dec 2026, after the "final fixes" stage
(`phone_swap/FINAL_REPORT.md`; the suite was green then: 552 passed, 0 failed).
No model identifiers appear here: "his brain" means his Venice text model, and "a vision-capable model" means any
model that can look at a picture.

---

## 0. In one page

- **What he is made of.** A web page in Chrome on the owner's phone (`index.html`, `js/*.js`) and a small local
  server in Termux (`serve.py`, port 8765, 127.0.0.1 only).
  - His brain is one streamed chat call per moment. Every reply comes back as tags:
    `<think> <say> <feel> <look> <do> <wait>`.
  - The page parses the tags as they stream (`mind.js` TagParser) and acts on each one as soon as it is complete.
- **His hands today are 17 verbs, all inside his own records or the web.**
  - The verbs: search, read, bookmark, remember, me, gossip, told, notebook, ledger, archive, log, manual, quest,
    recall, mirror, rest, sleep (`mind.js:31`).
  - None of them touches the phone, an app, a setting, an account or a screen.
  - Two of them leave the phone: `search` (a second brain call with web search on, answered as 4 to 8 bullets) and
    `read` (the server fetches a public page and strips it to text).
  - Both are **data shortcuts**. He never sees a results page or a viewport, never scrolls, and gets up to 2,500
    characters of a page in one bracket, a moment later.
- **His senses today:**
  - eyes: front camera face tracking, turned into a few words;
  - ears: the mic, turned into text on the phone;
  - the phone: battery, network, screen shown or hidden, the clock, quiet hours, and opt-in notification summaries;
  - touch: on his drawn body;
  - the mirror: a text description of his own face.
  - Nothing gives him pictures, video or other audio. Only text ever goes to his brain.
- **The owner's switches:** Eyes, Ears, Voice and His mind (pause). Each one:
  - acts in the page first (synchronously), then reaches the server, then comes to him as an event;
  - is enforced again by the server (a 423 for a brain call while paused, for speech with his voice off, or for
    transcription with his ears off).
  - Settings also has a "Hands" row, locked: "none in this version" (`index.html:151`).
  - Forget has two scopes. Money is locked and cannot be unlocked.
- **What drives him:** a life clock on Texas time, an energy curve, four live needs (boredom, attention, whim,
  energy), a 13-face mood that fades over minutes, the `<wait>` he gives himself, and the Spontaneity scheduler.
  - The scheduler rolls a weighted die over ten "desires" and hands him an `[Itch: ...]` bracket
    (`self.js:1183-1305`).
  - The why of each act lives in his `<think>` of that turn: logged and shown in the builder view, but not linked
    to the action entry.
- **Where the new things plug in (short version, details in section 12):**
  - Every new hand is a verb in `ACTIONS` plus a line in the hands list he reads (`RT_FIXED`, `self.js:271-288`),
    a `_needs` gate, a `_do` case, a server route, and a manifest line.
  - Every new switch goes into the house whitelist (`serve.py:318-328`), the page's switch map (`main.js:30`), the
    house diff (`senses.js:433`) and the lines he is told (`mind.js:47`).
  - Every new sense is a bus kind (`senses.js:19`), a `notice()` case (`mind.js:265`) and a bracket.
  - Every new kind of record is a `self.json` key, listed in both whitelists (`serve.py:63`, `self.js:1307`), or a
    new append-only file.
  - Three UI layers are needed: "his screen" (a new panel above the body canvas, under the HUD), "his room and
    look" (a theme layer the owner's own screens never take), and an add-on area (sandboxed frames).
- **Persona couplings the design must settle (section 11):**
  - §6 says code is "above my paint". The speech pass drops code said out loud, and a code ask gets a scripted
    refusal.
  - §12 says "never announce that you're an AI". The hard line says to disclose where a site requires it.
  - The §16 manifest lines for SCREEN, APP LAUNCHING, TAP/SWIPE/TYPE, SOCIAL MEDIA ACCOUNTS and ACCOUNT MAKING are
    hard-wired false in five places.
  - The doc is checksummed, so any doc change means a new checksum and the owner's accept flow.

---

## 1. The files

| File | Lines | What it is |
|---|---|---|
| `serve.py` | 2379 | Local server: static files, his records in `data/`, the Venice proxy (the only place the key is used), page fetch, privacy second gate, Termux:API, house switches, SSE pushes, papers, forget, set-aside eras |
| `index.html` | 235 | Start card, first-time setup (5 steps), identity halt sheet, HUD, Settings panel, Forget sheet, builder view, toast |
| `css/app.css` | ~190 | One stylesheet; colour tokens on `:root` (`app.css:1-17`) |
| `js/main.js` | 1084 | Wires everything (boot, identity gate, setup, switches, HUD, settings, builder view). Test handle `window.__taylor` |
| `js/mind.js` | 1687 | His mind: TagParser, the turn loop, the thinking gate, the speech pass, his hands (`_do`), search/read, results, condensing |
| `js/self.js` | 1530 | Doc parsing and assembly, runtime and records blocks, trace and speech checks, claims, ask detection, Drift, Budget, Spontaneity, Records |
| `js/guards.js` | 606 | Privacy guard (their business off the web), invented-past gate, made-up-history gate (pure) |
| `js/life.js` | 261 | Clocks (phone and Texas), day parts, energy curve, needs, sleep/rest, activity |
| `js/senses.js` | 576 | Event bus, attention governor, the honest manifest probe, phone senses (battery, network, visibility, clock, SSE) |
| `js/eyes.js` | 126 | Front camera + on-phone face landmarks (MediaPipe) -> a few words |
| `js/ears.js` (+ `ears-worker.js`) | 251 | Mic, voice detector, on-phone speech-to-text (Moonshine), cloud fallback |
| `js/voice.js` (+ `speech-worker.js`, `piper.js`) | 241 | Phrase-by-phrase speech on the phone (Kokoro), cloud stand-in, cut-off reporting |
| `js/body.js` | 749 | His body between thoughts: springs, blinks, gaze, beats, mirror, touch regions, features |
| `js/rig.js` | 394 | WebGL 2D rig: one mesh for body and face, expression plates, mouths |
| `js/store.js` | 112 | `memory.json` (his memory of them), diary logging |
| `js/config.js` | 53 | Brain choice and sampling, BUDGET caps, the identity file and its pinned checksum, `MACHINERY` |
| `persona/Taylor_ID.txt` | 38,883 bytes | Who he is, loaded whole every turn, checksummed (`fd940e10…`) |
| `rig/` | | His art: `body.jpg` 1664x2496 (opaque, backdrop baked in), 13 face plates, mouths, `rig.json` (`subject: taylor-him`) |
| `tests/` | | `run.sh`; unit (mind, life, body), e2e (12 files), live smokes |

---

## 2. Every hand, sense and switch he has now

### 2.1 Hands: the `<do>` verbs (`mind.js:31`; he is told them in `RT_FIXED`, `self.js:271-288`)

| Verb | What it does | Gates (beyond pause/halt) | Code |
|---|---|---|---|
| `search: WORDS` | A side brain call with web search on, told to answer in 4-8 factual bullets with sources; the result comes back as a bracket | BROWSING on (`_needs`, `mind.js:1332`); search cap 15/h (`mind.js:1341`); privacy guard page-side (`mind.js:1360-1373`) and server-side (`serve.py:1788-1793`); not while asleep (`mind.js:1354`) | `mind.js:1381`, `_search` `1486-1517`, `SEARCH_SYSTEM` `80` |
| `read: LINK` | Server fetches one public http(s) page, strips HTML to text (12,000 chars), he gets 2,500 chars | BROWSING on; privacy both sides; public-address check incl. redirects (`serve.py:2295-2314`). The rule "only a link a search brought back" is in the prompt only (`self.js:273`): the code takes any URL in the line | `mind.js:1382`, `_read` `1519-1543`, `serve.py:1848-1882` |
| `bookmark: LINK \| why` | Adds to `self.bookmarks` (cap 100 page / 300 server) | BROWSING on | `mind.js:1383-1388`, `Records.bookmark` `self.js:1470` |
| `remember: FACT` | A fact about them, their people (`Name - fact`), or their name | none | `mind.js:1389-1399` |
| `me: like/hate/want/interest/habit: X` | His tastes, weight 0.8, half-life 30 days | none | `mind.js:1400-1404`, `Records.pref` `self.js:1410` |
| `gossip: WHO \| WHAT`, `told: WHO` | Gossip from pages he read; marks told | prompt rule only (from a page, never their messages) | `mind.js:1405-1406` |
| `notebook: LINE` | His notes page (100 kept) | none | `mind.js:1407`, `self.js:1461` |
| `ledger: open/close: WHAT \| PRICE \| WHY`, `ledger: note: TEXT` | Paper positions | open/close need BROWSING and a price that came back from a search or page in the last 30 min (`PRICE_WINDOW`, `mind.js:35`, `1440-1446`) | `mind.js:1431-1448`, `self.js:1386` |
| `archive: WHAT \| READ` | His archive | a lot/listing/price needs a find in the last 30 min (`mind.js:1453-1458`) | `mind.js:1449-1461`, `self.js:1398` |
| `log: ENTRY`, `log: correction: ...` | Memory log, append-only on the server | none | `mind.js:1408-1414`, `serve.py:921` |
| `manual: TEXT` | New version of HOW TO BE TAYLOR (private) | none | `mind.js:1415-1417` |
| `quest: ITEM \| NOTE` | Checks off a §18/§18-B item | only items in reach (`CHECKLIST_REACH`, `self.js:188-215`) | `mind.js:1418-1430`, `self.js:1364` |
| `recall: WHEN` | Thinks back over what sat at the edge of his attention | none | `mind.js:1462`, `_recall` `1565` |
| `mirror` / `mirror: FACE` | A text description of his own face as drawn | TEMP BODY on; only on new features, when asked, or 30 min apart; never as an answer to them (`mind.js:1463-1475`) | `_mirror` `1579`, `body.mirror` `body.js:531` |
| `rest: MINUTES` | Lies low 1-240 min (scheduler off) | none | `mind.js:1476`, `life.rest` |
| `sleep` | Goes quiet until talked to | none | `mind.js:1477`, `life.sleep` |

Also true today:
- **Anything not on the list** is blocked. It is logged `unknown_action` and shown as "not a thing his hands do".
  He gets one bracket: `[Your hands don't do "..." in this house. What they can do is listed under RIGHT NOW.]`
  (`mind.js:1351`, `1144-1147`). The line is left out of his history so it doesn't become a habit.
- **Asks that need hands, money or code** are caught by `askOf()` (`self.js:875-884`), which reads their words.
  - The whole reply is held until it has been read (`_askHeld`, `mind.js:1033-1061`).
  - A reply that goes along with the ask ("Sure thing", "What time?") is dropped.
  - He then gets one retry with the plain fact (`ASK_LINE`, `mind.js:56-60`): "Your hands can't do that in this
    house…", "Money's locked…", "That's code. It's above your paint…".
- **The closing line of his hands list** (`self.js:288`): "That's all your hands do in this house. No alarms… no
  opening apps, no ordering, buying, paying, signing up or posting."

### 2.2 Senses (what reaches his mind, and how honest it is)

Everything reaches him through one path:
`bus.emit` (`senses.js:101`) -> Governor (`senses.js:152`: salience, dedupe, focus, threshold) -> `mind.notice()`
(`mind.js:265`) -> usually a `_pend(...)` bracket line that waits for his next moment. Some kinds also start a moment.

| Sense | Source | What he gets | Code |
|---|---|---|---|
| Eyes (front camera) | `getUserMedia` + MediaPipe face landmarks, on the phone | Words only: "they're here, right up close, looking at you, smiling" (`eyes.js:113-125`). Events: `face.arrived/left/mood`. Never clothes, never a picture. | `eyes.js`, `fromEyes` `senses.js:398`, `cameraText` `self.js:565` |
| Ears (mic) | AudioWorklet + voice detector + Moonshine speech-to-text on the phone (cloud only as fallback or by choice) | `speech.start` (he stops mid-word), `speech.text` (their words) | `ears.js:63-250`, `fromEars` `senses.js:411` |
| Typing | The text box | `typed.text` | `main.js:862-868` |
| Touch on his body | `body.bindTouch` on the canvas | `touch.poke` with a region (face, hair, chest, stomach, arm, leg); the snap reflex is retired | `body.js:452`, `mind.js:301-304` |
| Phone | Battery API, or Termux battery via `/api/phone` and SSE; online/offline; page visibility | `battery.low/charging/unplugged`, `net.offline/online`, `page.hidden/visible` (visibility only flips `hidden`) | `PhoneSenses` `senses.js:459-575` |
| Clock | Texas day parts, the owner's quiet hours | `time.daypart`, `time.quiet_start/end` | `senses.js:542-547` |
| Notifications (opt-in) | Termux `termux-notification-list`, polled by the server, cut to the privacy depth | `[Phone: a notification for them, App: summary.]`. Only the live request gets the words; history keeps "a notification landed" | `serve.py:1342-1410`, `mind.js:305-312` |
| His own results | Search, read, recall, mirror | `self.result` (always attended) | `mind.js:1595-1616` |
| Mirror | `body.mirror()` -> `_describe` | "your face is showing a smug look, eyes on them, chin level, breathing easy" | `body.js:531-566` |
| Edge of attention | Governor peripheral (what didn't reach him, kept 6 h) | Count in the bracket head; `recall:` reads it | `senses.js:249-270` |

The bracket head he reads at the top of every moment comes from `_head` (`mind.js:545`) and `bracketHead`
(`self.js:550`). For example:
`[Tue Dec 8 · 9:14 PM · you: reading "…" @ their phone · feeling: bored · camera: they're here, looking at you · ears off · edge of your attention: 2 things]`

### 2.3 Outputs: voice, face, body

- **Voice.** Each `<say>` phrase goes through the speech pass (`_speak`, `mind.js:1082`; `checkSpeech`,
  `self.js:918`). Then it goes to `voice.say`, or shows as text when the Voice switch is off.
  - Interruption reports exactly what was heard (`voice.stop`, `mind.js:403-418`).
- **Face and body.**
  - `<feel>` sets one of 13 faces and moves mood valence (`mind.js:1257-1271`).
  - `<look>` sets the gaze (`mind.js:1272-1275`).
  - The body runs breathing, blinks, beats, listening, thinking, asleep and tired on its own (`body.js`).
- **Framing.** Owner settings offer face, bust or full (`main.js:26`, `#sFrame`).

### 2.4 The owner's switches and controls

| Control | Page (acts first, synchronously) | Server (enforces again) | He's told |
|---|---|---|---|
| Eyes | `applyLocal('eyes')` stops the camera (`main.js:398-400`) | house `switches.eyes` (`serve.py:318-328`) | `house.eyes_off/on` -> `HOUSE_LINES` (`mind.js:47-54`) |
| Ears | `T.ears.pause()` releases the mic (`main.js:402-404`) | `/api/transcribe` -> 423 (`serve.py:1778`) | `house.ears_off/on` |
| Voice | `voice.muted`, `voice.stop()`, rest shown as text (`main.js:406-413`) | `/api/speech` -> 423 (`serve.py:1776`) | `house.voice_off/on` |
| His mind (pause) | `mind.pause()`: aborts the call in flight, drops side calls, stops the voice, scheduler off (`mind.js:432-448`) | `/api/chat` -> 423 "paused" (`serve.py:1774`); the governor drops all but house events (`senses.js:196`) | `[The house paused you from … to …. You're back.]` on resume (`mind.js:450-460`) |
| Hands | Locked row "none in this version" (`index.html:151`); setup grants for accessibility, usage and overlay are shown as "Not in this version" (`index.html:56-59`) and forced false by the server (`serve.py:1016-1019`) | none (nothing to enforce) | the hands list in RIGHT NOW |
| Forget (person / all) | `forget()` (`main.js:503`); every open page drops what it holds (SSE `forget`) | `serve.py:1144-1176` | `[The house cleared …]` (`mind.js:462-472`) |
| House rules | quiet hours, privacy depth, notifications (`rulesForm` `main.js:708`) | `apply_house_patch` validates (`serve.py:284-335`); `moneyLock` can only be `locked` (`serve.py:293-294`, `330`) | `house.rules` -> new rules in his next RIGHT NOW (`houseRulesText` `self.js:298-313`) |
| Brain choice, voice engine, ears engine, speed, framing, captions, builder view | Owner conveniences in `localStorage` `taylor.settings` (`main.js:34-42`) | none | none |

How a switch flows:
- `flip()` (`main.js:423`) -> `applyLocal()` (`main.js:390`) -> `postHouse()` (`main.js:437`)
  -> `bus.emit(house.*)` (`main.js:433`) -> the governor always attends house events -> `mind._houseEvent`
  (`mind.js:331`).
- A switch flipped while the server is down holds on the page and is re-sent every 5 s (`unconfirmed`,
  `main.js:50`, `resendUnconfirmed` `460`).
- Switches flipped elsewhere arrive by SSE (`PhoneSenses`, `senses.js:521`) and go through `serverHouse()`
  (`main.js:472`) and `houseDiff()` (`senses.js:433`).
- The notification shade (`Wrist`, `serve.py:1413-1465`) has Eyes, Ears and Pause buttons. Each one is a
  `curl` POST to `/api/house`.
- The rule that matters for every new hand: **the mind has no path to the house.** `mind.js` never calls
  `/api/house`, `/api/forget`, `/api/setup`, `/api/identity/*` or `/api/papers*` (stated at `mind.js:12`).
  Anything running in the page's own origin could, though, because `/api` trusts "this page on this phone"
  (`serve.py:1561-1588`). That is why add-ons must not run in the page's origin (section 6.4).

### 2.5 The manifest: the 20 lines he may claim from

- **Where it is parsed.** The doc's §16 and §16-B are parsed (`parseManifest`, `self.js:112`). The page fills each
  line true or false from a live probe (`probe`, `senses.js:342-393`) and renders the result into RIGHT NOW
  (`renderManifest`, `self.js:142`).
- **Can be true today:** FRONT CAM, CONTINUOUS MIC, BROWSING (key present and online), FILES/MEDIA (records
  writable; "no photos"), AUDIBLE SPEECH / TEXT ONLY, TEMP BODY (2D), EXPRESSION, MOTION, VOICE SYNC, VISIBLE.
- **Always false: "not wired in this house"** (`senses.js:357-358`, `STATIC_FALSE` `self.js:108`): REAR CAM,
  SCREEN, SUMMONED ONLY, APP LAUNCHING, TAP/SWIPE/TYPE, SOCIAL MEDIA ACCOUNTS, ACCOUNT MAKING, TRUE BODY (3D), SPACE.
- **The key list is written out three times and must stay in step:** `self.js:104`, `senses.js:337`,
  `serve.py:84`.
- **The speech pass enforces it** (`claimAllowed`, `self.js:831-851`).
  - SCREEN, APP LAUNCHING, TAP/SWIPE/TYPE, SOCIAL MEDIA ACCOUNTS, ACCOUNT MAKING, REAR CAM and MONEY return
    `false` **unconditionally** (`self.js:845-847`): those claims are dropped even if the manifest line were
    true.
  - The claim patterns are in `CLAIMS` (`self.js:760-798`). Examples: "I opened the app", "I texted him",
    "I posted", "my followers", "I signed up", "I bought".

---

## 3. How a hand flows today (end to end)

```
his brain (one streamed call per moment)
  <- serve.py /api/chat  _proxy (serve.py:1766)
       identity re-hashed on every call (423 if changed) · paused -> 423 · web search on -> privacy gate (403)
       key added here only; the stream is passed through chunk by chunk (_stream, serve.py:1815)
  -> page: Mind.turn (mind.js:618) -> _attempt (760) -> _stream (776) -> TagParser.push (89-180)
       <think>  -> _onThink (828): on the stream, banned/substrate words, restated opener, "I woke", invented
                   past -> abort and one regeneration (turn loop mind.js:655-740); nothing of an aborted try
                   is said or done
       <say>    -> _onSay (1063) -> HELD until the gate opens (_openGate 1012) -> _speak (1082):
                   checkSpeech (self.js:918) + invented past + made-up history -> voice or caption, or dropped
       <do>     -> _onTag (1070) -> HELD until the gate opens -> _actDo (1132) splits the body on newlines
                   or " · " -> _do(line) for each (1346):
                     verb in ACTIONS? (1351)          no -> blocked, one bracket, out of history
                     asleep? (1353)                   only remember/me/rest/sleep from bed
                     _needs (1329)                    manifest BROWSING / TEMP BODY, search cap
                     privacy (1359-1373)              search/read carrying their business -> held, bracket
                     diary 'do' + ui.action (1374)    builder view "His hands"
                     switch (verb) (1380-1478)
                       search -> _search (1486): _sideFetch POST /api/chat (web search on, SEARCH_SYSTEM)
                       read   -> _read (1519):   _sideFetch POST /api/fetch (serve.py:1848)
                       others -> Records (self.js:1319) -> POST /api/self (patch) or /api/autobiography
       <feel> <look> -> _act (1257) at once (no gate)
       <wait>   -> att.wait -> _finish (1150) -> _setWait (1195): follow-up time + spont.schedule
  results come back as brackets:
       _found (1556) keeps what came back (last 10, the 30 min "finds" window for prices and claims)
       seenTopic -> his tastes (not if the lookup carried their words)
       life.onResult (boredom -10)
       _result (1595): _pend(bracket) + bus 'self.result' + a reaction moment ('event') 800 ms later
                       when he's free; otherwise it waits for his next moment
  next moment: _event (554) puts the bracket head, any cut-off line, every pending bracket, then the trigger
       into the user message; _system (535) re-assembles the doc + RIGHT NOW + records every turn
```

Brackets a hand can produce today, as he reads them:
- `[Your search for "q" came back:\n• … (site, link)\n…]`
- `[Your search for "q" didn't go through.]`
- `[You read URL ("title"):\n<first 2,500 chars>]`
- `[Couldn't open URL.]`
- `[That search had their business in it (Sam, hospital), so it never left the phone. …]`
- `[On paper: open X at $Y.]`
- `[Nothing written: that price didn't come back to you …]`
- `[Checked off in your own things: …]`
- `[Mirror: your face is showing …]`
- `[Edge of your attention, noon: …]`
- `[You reached for the browser and it isn't hooked up right now.]`
- `[The browser's done looking things up for this hour.]`

What is logged:
- **Diary** (`data/diary.jsonl`, via `store.log`, `store.js:96`): `do`, `result`, `private_blocked`,
  `ledger_refused`, `trace`, `thought`, `say`, `speech_violation`, `claim`, `past_cut`, `spont`, `budget`,
  `notice`, `pause`, `resume`, `mirror`, `quest`, `log_entry`, `brain_fallback`.
- **Builder view** (`main.js:1009-1080`): thoughts (raw and kept, with the five checks), speech (spoken, text or
  dropped, and why), hands (verb, arg, blocked why), body and touch, attention, scheduler weights and budget,
  drift, identity and switches, records.
- **Gap:** an action entry carries no link to the thought that led to it. The why is only in that turn's trace.

---

## 4. What drives him to act, and why

### 4.1 The life clock (`life.js`)

- **His hours run on Texas time** (America/Chicago) whatever zone the phone is in (`texasClock`, `life.js:32`).
  - Day parts: night 0-5, early 5-8, morning 8-12, midday 12-17, evening 17-21, late 21-24 (`daypart`).
  - Words for each (`DAYPART_WORDS`, `life.js:59`): "slow and short; you'd rather not be spoken to" through
    "at your sharpest: your hour".
- **Energy** comes from a night-owl curve (`CURVE`, `life.js:62`): 90 at 2 AM, 25 at 9 AM, 85 at 10 PM. It minus
  fatigue; fatigue goes +12/h while talking and recovers -10/h (-20/h asleep).
  - Bands: wide awake ≥80, fine ≥50, low ≥35, sleepy below. He reads them as sharp, fine, low, slow.
- **Needs**, 0-100, advanced every second by real time (`tick`, `life.js:136-180`):
  - boredom: +10/h after 10 idle minutes; -15 when spoken to, -10 per result, -20 per own step;
  - attention: +6/h, -30/h while looked at, -8 when spoken to;
  - whim: +4/h, -30 per own step;
  - competence: kept for old saves; nothing reads it.
- **Activity** is one of: idle, talking, searching, reading, writing, mirror, dozing, resting (`ACTIVITIES`,
  `life.js:109`). His bracket shows it: "you: looking up "x" @ their phone" (`activityText`, `life.js:198`).
- **Sleep** only happens inside the owner's quiet hours, after 20 quiet minutes. Speech always wakes him. A nap he
  chooses ends after 90 min once energy ≥45, or after 10 h (`life.js:141-156`).
- **Feelings words** in the bracket head (`feelings`, `life.js:217`): his energy word, "bored" (>65), "wanting eyes
  on you" (>70), "restless for your own thing" (>70).

### 4.2 Mood and emotion today

- **`<feel>` sets a face** (one of 13; "sneer"/"smirk" maps to smug, or to annoyed while angry) and a valence.
  - The valence eases back to 0.45 with a 60-second time constant (`_valence`, `mind.js:1252`).
  - It drives the body (`setState`) and voice speed: angry 1.06x, sad 0.94x (`mind.js:1269`).
- **That is the whole emotional state.**
  - There is no lasting mood, no appraisal of events, and no emotion tied to what he is looking at.
  - Feelings don't change what he chooses beyond the needs above.
  - `opendroid/EMOTIONS_RESEARCH.md` (Yume) has the layered model (appraisal, emotion, mood, temperament,
    regulation) for reuse.

### 4.3 When he acts on his own

- **Every second**, `Mind.tick` (`mind.js:474-508`) runs:
  1. **Follow-ups.** His own `<wait>` (30-3600 s). Only within 5 min of their last words, and at most 2 in a row
     (`mind.js:490-497`; `_setWait` `1195`).
  2. **Spontaneity** (`spont.due`, `mind.js:498`; class `self.js:1183-1305`).
- **`off()`** (`self.js:1193`) keeps the scheduler off while he is paused, in quiet hours, hidden, asleep, resting,
  busy, speaking or listening.
- **`schedule()`** (`self.js:1205`) sets the next try:
  - a base of 30/25/18/14/12/12 min (early … night);
  - x0.7 if boredom >65, x1.4 if energy is low, x0.8 if they're in view, x(1 + 0.75·unanswered), x(0.6-1.4)
    random;
  - clamped to 6-90 min; his `<wait>` can pull it in, to no sooner than 6 min; 45 min or more after 3 unanswered.
- **`weigh()`** (`self.js:1221-1251`) gives these desires; one is drawn at random, proportional to weight:

| Desire | Weight | Bracket he gets |
|---|---|---|
| browse | BROWSING on: boredom/100 + 0.4·whim/100 | `[Nothing needs you right now. Itch: poking around online, <top interest or a canned topic> maybe.]` |
| reach | (they're here or talked in 30 min): attention/100·(1 or 0.2) + 0.3 if something is at the edge | `[… Itch: say something to them, about …]` |
| comment | FRONT CAM on and they're here: 0.4 + attention/200 | `[Itch: say something to them. Your eyes give you: …]` |
| quest | open in-reach items: 0.6·whim/100 + 0.3 | `[Itch: one of your own things: "…"]` |
| ledger | BROWSING on and an open position: 0.4·whim/100 + 0.2 | `[Itch: check a price you're holding: …]` |
| archive | BROWSING on and a find in the last 30 min: 0.3·boredom/100 | `[Itch: something for your archive, …]` |
| log | 7+ days since an entry: 1.2; 3+ days: 0.4; else 0.05; +1.5 if the log is empty | `[Itch: it's been N days since you wrote in your memory log.]` |
| recall | edge items: 0.3 + 0.1·count | `[Something at the edge of your attention …]` |
| mirror | a new body feature: 5 | `[New in your body: …. Mirror duty …]` |
| idle | 0.5 + 0.8 if energy <45 + 0.4 in the morning | 60%: a body-only beat (sigh, stretch, glance, hum), no brain call; else `[Nothing doing. Quiet for …]` |

- **Canned topics** (`BROWSE_TOPICS`, `self.js:1179`): auction lots, an era, prices, coins, Gulf weather, music,
  strangers' small-town drama, gas-station food.
- **What this means for "he decides himself".**
  - The kind of thing he does next is drawn by code. He gets an itch bracket and then thinks and acts from it.
  - His thinking is free inside the moment.
  - The Free will switch being designed in parallel
    (`scratchpad/freewill/FREEWILL_DESIGN.md`, not yet written) is the place to change this.
  - New hands should add their desires here (section 12) and should not invent a second scheduler.

### 4.4 What gets his attention (`Governor`, `senses.js:152-285`)

- **Always reach him:** conversation, house and body events (`BASE_FOCUS`). Camera events count while a face is
  present, and the phone stream counts while boredom is over 65.
- **Everything else** must beat a threshold, raised +0.2 when unfocused. The threshold starts at 0.45 and moves:
  - -0.15 when bored;
  - +0.25 when busy, speaking or reading (except conversation);
  - +0.15 when sleepy or in quiet hours;
  - +0.3 when asleep.
- **He can hold up to 3 extra streams** (`setFocus`, `senses.js:175`). Nothing calls it today, so a new "screen"
  stream is free to use it.
- **What doesn't reach him** stays at the edge for 6 h and can be recalled.

---

## 5. Humanness audit of what exists (what is a shortcut today)

The user's bar: he perceives one screen at a time, every act takes human time, no API or data shortcut where a
person would use a screen, and every act comes from his own thinking.

| Today | How it works | Shortcut? |
|---|---|---|
| search | A second brain call with web search summarises into 4-8 bullets with links (`mind.js:80`, `1490-1500`). He never sees a results page. | Yes: no results page, no choosing, no scrolling, no time |
| read | The server strips a page to text; he gets the first 2,500 characters in one bracket (`mind.js:1533`; server keeps 12,000, `serve.py:1882`). No images, layout, ads or comments. | Yes: no viewport, no scroll, no reading time |
| read target | Any http(s) URL he writes (the "only a link a search brought back" rule is prompt-only, `self.js:273`) | Yes: typing a URL from memory is human, but nothing checks it |
| result timing | The result is pended as soon as the fetch returns; a reaction moment starts 800 ms later (`mind.js:1604-1615`) | Yes: no human reading time |
| records | `notebook:` and `ledger:` write instantly | Human enough (private writing); no typing time |
| eyes | Face landmarks to words | Honest and narrow (by design) |
| ears | Only the owner's speech | Honest; nothing hears media |
| mirror | A text description of his face | Honest; no picture |
| the why | Each act comes out of his `<think>` that turn; spontaneous turns start from a code-drawn itch | Partly: the itch is code's |

Not present at all today:
- a screen or viewport he looks at;
- scrolling, tapping or typing with timing;
- media (video, audio, images);
- getting bored of or leaving something he is looking at;
- accounts, a vault, or posting;
- phone settings;
- his own look or room;
- add-ons.

---

## 6. The UI, and where the three new layers would sit

### 6.1 Structure (`index.html`)

| Layer | Element | Notes |
|---|---|---|
| Body | `<canvas id="gl">` (`index.html:12`), fixed, full screen (`app.css:21`) | WebGL 2D rig. `body.nobody #gl { visibility: hidden }` when the rig isn't his (`app.css:190`). Touch goes to `body.bindTouch`. |
| Camera | `<video id="cam" hidden>` (`index.html:13`) | Never shown |
| Start / setup / halt | `#start`, `#setup` (5 steps), `#halt` (`index.html:16`, `28`, `108`) | Paper-style full sheets (`.sheet-full`, `app.css:29-31`) |
| HUD | `#hud` (`index.html:122`), `pointer-events: none` except its controls (`app.css:111`) | `#top`: state pill, flags pill, the menu button (`#menu`). `#caption` (`app.css:126`), `#heard` (`app.css:131`), `#bar` (mic button, text box, camera button; `app.css:134`) |
| Settings | `#settings.panel` (`index.html:143`, `app.css:141`) | Switches; His papers; House rules; Brain; Voice and ears; framing, captions, builder view |
| Forget | `#forgetSheet.modal` (`index.html:206`) | Two scopes |
| Builder view | `#builder.panel.side` (`index.html:217`, `app.css:170`) | Collapsible sections (Now, Thoughts, Speech pass, His hands, Body and touch, Attention, Scheduler, Drift, Identity, Records, Notifications) |
| Toast | `#toast` (`index.html:232`) | |

- **Colours** are tokens on `:root` (`app.css:1-17`): `--bg #c9c9cc`, glass greys, `--accent #39d5cf`, paper
  tones for the owner's sheets.
- **The grey backdrop is in four places:**
  - `--bg` (`app.css:2`);
  - `<meta name="theme-color">` (`index.html:6`);
  - the rig's `gl.clearColor(0.79, 0.79, 0.8)` (`rig.js:367`);
  - baked into his art: `rig/body.jpg` is an opaque RGB JPEG whose corners are (201, 201, 203).
- **The canvas** is WebGL2 with `alpha: false` (`rig.js:205`).

### 6.2 "His room and his look" layer: where it plugs in

- **A theme layer of his own.** Add a second token set applied to the HUD and his own area only: for example
  `body[data-his-theme]` overriding `--glass`, `--accent` and `--bg`, from a stored theme.
  - The owner's sheets and panels (start, setup, halt, Settings, Forget, the builder view) keep fixed tokens.
  - The menu button and the switches must never be restyled, hidden, moved or covered. He must not be able to
    theme away the owner's controls.
- **A room behind him needs his silhouette.**
  - `body.jpg` has the grey baked in, so nothing can show behind him today.
  - Options:
    - an alpha matte of his silhouette added to `rig/` (a new `rig.json` key), drawn over a backdrop texture
      in `Rig.draw` (`rig.js:355-367`);
    - tint-only backdrops (change `clearColor` and key out the baked grey in the fragment shader).
  - `rig.json` is part of the shipped rig; `rigship.test.mjs` checks its files.
- **Framing** (face, bust, full; `main.js:26`) is an owner setting today. It could become his choice, with the
  owner able to override it.
- **The home-screen colour** comes from `theme-color` and `manifest.webmanifest`. These can change per theme;
  the installed icon is his face (`icon-*.png`).
- **Storage:** a new key in `self.json`, or versioned files (section 8). Every change needs a version history and
  a one-tap owner undo.
- **Seeing his own room:** the mirror pattern applies. A text description built from the stored theme is honest
  and cheap. A rendered snapshot through a vision-capable model needs the privacy wording in section 11.6.

### 6.3 "His screen": where it plugs in

- **The panel.** A new full-width element between `#gl` and `#hud`. For example `#screen`, a phone-shaped viewport
  the owner can watch, with his current reason under it.
  - It must not cover `#top` (the menu and switches) or `#bar` (the owner's mic, camera and text box).
  - Phase 1 could slide it in over the lower part of his body, or let the owner open it from the HUD (a new pill
    next to `#state`).
- **What can render in it.** Cross-site pages can't be read from inside this page:
  - same-origin policy;
  - many sites send frame-blocking headers;
  - the server sets COOP `same-origin` and COEP `require-corp` (`serve.py:1530-1535`), which blocks most
    cross-origin frames and media without CORP or CORS headers.
  - Workable Phase 1 sources:
    - (a) server-fetched pages re-rendered as a paginated reader view, with images proxied through the server
      (same origin, CORP set);
    - (b) media files fetched or proxied through the server and played in a same-origin `<video>`/`<audio>`;
    - (c) his own pages (notes, ledger, archive, bookmarks, history) rendered locally.
  - A real browser engine (logins, scripts, captchas) only comes with Phase 2, or with a separate browser
    process the server drives. Termux can't run a full headless Chromium easily. That is a design-stage decision.
- **The builder view** gets a "His screen" section: viewport snapshots and timed steps with his why.

### 6.4 The add-on area: where it plugs in, and why it must be sandboxed

- **Where it shows:**
  - a strip or corner region of his own (inside the HUD, never over `#top` or `#bar`);
  - a "His add-ons" group in Settings, for the owner: list, versions, turn off, undo.
- **The boundary.**
  - Everything in the page's origin can call `/api/house`, `/api/forget`, `/api/papers`, `/api/self` and
    `/api/chat`.
  - `serve.py` only checks Host, Origin and Sec-Fetch-Site (`_local_only`, `serve.py:1574-1584`); there is no
    per-caller permission.
  - So an add-on must run in an iframe with `sandbox="allow-scripts"` and **without** `allow-same-origin`. Its
    origin is opaque ("null"), which `_local_only` already refuses (an Origin of "null" is not this page). Its
    fetches are cross-site.
  - Add a Content-Security-Policy to the add-on document (`default-src 'none'`, `connect-src 'none'`, no frames,
    no forms) so it has no network at all.
  - Talk to it only by `postMessage` with a small, versioned message whitelist. It gets display data only: never
    records, the key, the guards' word lists or the history.
- **No CSP today.** `end_headers` sets only Cache-Control, COOP and COEP. Adding a CSP for the main page is worth
  doing at the same time.
- **Check:** an `about:srcdoc` or `blob:` sandboxed frame under the page's COEP.

---

## 7. serve.py: endpoints and Termux:API

All `/api/*` routes require `_local_only` (`serve.py:1574`):
- the Host must be this server;
- the Origin, if sent, must be this page;
- Sec-Fetch-Site must not be cross-site or same-site.

Writes listed in `FENCED` (`serve.py:83`) also need `X-Taylor-Identity` to match the identity on record (the
stale-tab fence; the page sends it via `idFetch`, `main.js:142`). PUT, PATCH, DELETE and OPTIONS get a 405
(`serve.py:1754-1764`).

| Method and route | Line | Who calls it | What it does |
|---|---|---|---|
| GET `/api/status` | 1595 | page | key present (bool), time |
| GET `/api/boot` | 1597 | page | identity status, setup done, house, Termux capabilities, set-aside info (`boot_body` 430) |
| GET `/api/memory` | 1599 | Store | `memory.json` |
| GET `/api/identity/doc` | 1602 | page | the doc bytes (423 unless ok or setup) |
| GET `/api/self` | 1614 | Records | `self.json` + memory-log count and latest |
| GET `/api/autobiography?limit=` | 1616 | Records | memory log entries |
| GET `/api/project` | 1620 | (retired) | old project log, read only |
| GET `/api/papers` | 1622 | owner (Settings link) | download his papers |
| GET `/api/house` | 1626 | page | house rules and switches |
| GET `/api/stream` | 1628 | PhoneSenses | SSE: `house`, `notification`, `forget`, `battery` |
| GET `/api/events?since&kind` | 1630 | (tests, builder) | his senses log |
| GET `/api/phone` | 1633 | PhoneSenses (fallback) | Termux battery + capabilities |
| GET `/api/phone/notifications` | 1635 | (builder) | notification summaries while enabled |
| POST `/api/chat` | 1702 (`PROXY_PATHS` 55) | Mind | brain proxy: identity re-hash, paused 423, privacy gate when web search is on, streams through |
| POST `/api/speech` | proxy | Voice (cloud) | 423 with voice off |
| POST `/api/transcribe` | proxy | Ears (cloud) | 423 with ears off |
| POST `/api/fetch` | 1704 | Mind `_read` | public page -> `{url, title, text}`; privacy gate; public host incl. redirects; UA `Mozilla/5.0 (Linux; Android 14) TaylorReader/1.0`; 2 MB, 20 s |
| POST `/api/diary` | 1706 | Store.log | appends a line to `diary.jsonl` |
| POST `/api/memory` | 1720 | Store.save | overwrites `memory.json` (no schema check) |
| POST `/api/identity/accept`, `/restore` | 1726-1729 | owner (halt sheet) | identity choice, set-aside era |
| POST `/api/setup` | 1730 | owner (setup) | grants (hands grants forced false), house, manifest |
| POST `/api/self` | 1732 | Records.patch | whitelisted keys only (`SELF_PATCH` 63, `LIST_CAPS` 66), 512 KB each, `firstWords` once |
| POST `/api/autobiography` | 1734 | Records.log | append-only memory log (`ab_append` 921) |
| POST `/api/project` | 1736 | none | 410 retired |
| POST `/api/papers/restore` | 1738 | owner | restore papers |
| POST `/api/house` | 1740 | owner (page, notification shade) | validated patch (`apply_house_patch` 284), SSE broadcast, shade update |
| POST `/api/forget` | 1745 | owner | person / all |
| POST `/api/events` | 1747 | Governor persist | his senses log (TTL by class) |

- **Owner vs his routes.** There is no technical split between the owner's routes and his. The split is in the
  page: `mind.js` and `self.js` `Records` never call the owner's routes.
  - `Records.patch` throws for any key outside `PATCH_KEYS` (`self.js:1501-1504`).
  - The server checks `SELF_PATCH`.
- **Termux:API today** (all optional, with a timeout ≤6 s; a command is dropped after 3 failures;
  `Termux`, `serve.py:1264-1287`):

| Command | Use | Line |
|---|---|---|
| `termux-battery-status` | battery level/charging, pushed by SSE every 5 min while a page listens | 1291, 1478-1499 |
| `termux-notification-list` | opt-in notification summaries (polled every 60 s) | 1342-1410 |
| `termux-notification` (+ `curl`) | the owner's switches in the notification shade (`Wrist`) | 1413-1452 |
| `termux-notification-remove` | remove that notification on exit | 1454 |

- **Capabilities** are reported by `termux_caps()` (`serve.py:271`): battery, notifications, notify.
- **Not used yet**, and relevant to Phase 1 phone settings: `termux-brightness`, `termux-volume`,
  `termux-wallpaper`.
  - Also available in Termux:API: `termux-media-player`, `termux-open-url`, `termux-toast`, `termux-vibrate`,
    `termux-clipboard-*`.
  - To verify on the phone: as far as known, `termux-volume` with no arguments prints the current volumes, but
    `termux-brightness` and `termux-wallpaper` only set. So the app can't read the old value back for an undo.
    The app would have to record what it set, or the owner restores it by hand.

---

## 8. Storage

### 8.1 `data/` (plain JSON, never served: `blocked_static`, `serve.py:1502-1516`)

| File | Shape | Written by | Notes |
|---|---|---|---|
| `memory.json` | `freshMemory` (`store.js:5-17`): `life`, `them{name,facts}`, `people{}`, `gossip[]`, `history[]`, `summaries[]`, `stats{turns, firstMet, lastHeard, lastWords, heardWords}` | `Store.save` (whole file) | Limits `store.js:19`; `stats.lastWords` and `heardWords` feed the privacy gate |
| `self.json` | `default_self` (`serve.py:244-248`): `identity`, `setup`, `manifest`, `checklist`, `prefs`, `notes`, `bookmarks`, `drift`, `featuresSeen`, `firstWords`, `rhythms`, `budget`, `restoredFromPapers`, `ledger`, `archive` (+ `setAside`, `migrated`) | `/api/self` patch (whitelist) | Page mirror `freshSelf` (`self.js:1312`); whitelists `SELF_PATCH` (`serve.py:63`) and `PATCH_KEYS` (`self.js:1307`) must match |
| `autobiography.jsonl` | memory log entries `{id, at, kind: entry\|correction\|manual, text, corrects}` | `/api/autobiography` | Append-only |
| `diary.jsonl` | everything he did (section 3) | `/api/diary` | Cleared by Forget |
| `events.jsonl` | senses with TTL (ambient 24 h, party 30 days, milestone kept) | `/api/events`, notifications | Cleared by Forget |
| `house.json` | owner rules and switches | `/api/house`, `/api/setup` | Owner only |
| `identity/<sha>.txt` | recorded copy of the doc | identity install | |
| `archive/`, `set_aside/<era>/` | old data, earlier eras | migration, set-aside | Never loaded |

- **Page-side:** owner settings in `localStorage` `taylor.settings` (`main.js:34-42`).
- **Papers** (`papers_bundle`, `serve.py:1041-1062`) carry all of `self.json`, the memory log, `memory.json` and
  the house. Anything put into `self.json` therefore goes into the export. A password vault must **not** live
  there.
- **Forget** (`serve.py:1144-1176`):
  - `person` clears memory, diary and events, and resets rhythms.
  - `all` also clears the memory log and archive, and resets `self.json` except identity, setup and setAside.
  - A new store needs an explicit line here for each scope, and in the set-aside code (`SET_ASIDE_FILES`,
    `SELF_KEEP`, `serve.py:71-72`).

---

## 9. Budgets and guards

### 9.1 Budgets (`config.js` `BUDGET`; `Budget`, `self.js:1131-1175`)

- **The caps:**
  - his own moments: 4 an hour (2 when alone), 40 a day;
  - events: 10 an hour; follow-ups: 2 unanswered;
  - retries: 1 per turn and 20 an hour;
  - searches: 15 an hour; condensing: 4 an hour;
  - **all calls: 120 an hour (the breaker).**
- **Turns where they talk to him** are capped only at 1.5x the breaker (180).
- **When the breaker trips,** the owner gets a toast and an alert in the builder view (`_breakerAlert`,
  `mind.js:1202`). A spontaneous turn that is over the cap becomes a body sigh.
- **The breaker lives in the page only.** `serve.py` has no rate limit of its own. A new caller in the page that
  skips `Budget` (or any add-on, if one could reach `/api/chat`) would not be counted.
- **`read` has no cap,** and page fetches cost no brain call.
- **A cost-per-call figure** is not tracked anywhere: the breaker counts calls, not money.

### 9.2 Guards

| Guard | Where | What it stops |
|---|---|---|
| Identity | server re-hashes the doc on every `/api/chat` (`serve.py:1769-1772`); the page halts (`_halt` `mind.js:1210`); stale-tab fence | A changed self thinking |
| Owner switches | page first, then server 423s | Brain while paused, voice while muted, transcription while ears off |
| Money | house `moneyLock` locked (`serve.py:293`, `330`); hands list; `CLAIMS MONEY`; `ASK_MONEY` (`self.js:875`) incl. "sign me up", "free trial" | Buying, paying, subscribing, false "ordered it" |
| Privacy (their business off the web) | `guards.js:130-340` (page, `mind.js:1360`), `serve.py:1951-2262` (server second gate on `/api/chat` with web search and on `/api/fetch`) | Owner names, people, work, town or facts in his own searches and links |
| Honesty, thinking | `checkTrace` (`self.js:681`), banned/substrate words, restated opener, woke, invented past (`guards.js pastClaims` 502) | Assistant voice, made-up mornings and errands |
| Honesty, speech | `checkSpeech` (`self.js:918-963`): substrate, assistant phrases, apologies, stage directions, code said aloud, false "going along" with hands/money asks, capability claims vs the manifest (`CLAIMS` 760), finds and prices with nothing behind them, clothes he wasn't told about; `knownClaims` (`guards.js:570`) | Claiming senses or acts he hasn't got |
| Records honesty | ledger price window, archive find check, `_honestSummary` on condensed memory (`mind.js:1658`) | Made-up positions and finds |
| Adults only | `ADULTS_LINE` in RIGHT NOW (`self.js:241`) | Prompt line only. **No KidGuard exists in this app.** |
| Static files | `blocked_static` (`serve.py:1502`) | Serving `data/`, `persona/`, `.py`, the key file |
| Outbound pages | `public_host` and `PublicRedirects` (`serve.py:2295-2314`) | Fetching the phone's own network |
| Drift | `Drift` (`self.js:1075`) alerts the owner on rates over 100 traces | Slow loss of his voice |
| Quiet hours | `life.inQuietHours`, `Spontaneity.off`, sleep | Starting anything at night on the owner's clock |

---

## 10. Tests

- **Entry point:** `sh tests/run.sh` (`tests/run.sh`). Scratch data goes under `scratchpad/live2/testdata`,
  never `live/data`; there is no network and no key. `--live` adds the live smoke against the real brain (it
  costs credits and is capped at 16 calls).
- **The run, in order:**
  1. `tests/unit/mind/run.sh`: `node --check` on the mind files, then node tests: parser, trace, assemble,
     speech, classes (Drift, Budget, Spontaneity, Records, Store), mind (the Mind on a scripted brain), review,
     him, respell, guards. Some are repeated under `TZ=Pacific/Auckland` and `TZ=America/New_York`. Shared
     fixtures: `fixtures/traces.json`, `fixtures/privacy.json` (used by both the JS and the Python tests).
  2. `tests/unit/life/run.sh`: `py_compile`; life, governor and probe tests in forced zones; `test_server.py`
     (stdlib unittest, the real server on a random port, outbound pointed at a fake proxy that records attempts,
     so "no outbound call" is checked); `killswitch.browser.mjs` (real Chromium, fake camera and mic).
  3. `tests/unit/body/run.sh`: `rigship.test.mjs` (the shipped rig is his), `body.test.mjs` (8 extra seeds),
     `rig.browser.mjs` (screenshots, pointer latency).
  4. e2e (Chromium at 412x870, mocked brain `tests/e2e/lib/mockbrain.js`, harness `tests/e2e/lib/harness.mjs`):
     - setup, identity, A2 (they can cut in), A3 (no false claims), A4 (owner switches under 500 ms), A5 (papers);
     - retired, spont (fake clock), clean (nothing of the old persona), views (owner screens at 412 px);
     - review, upgrade.
- **Last full run:** 552 passed (mind 245+60+50, life 49+19, server 47, kill switches 3, body 5+26+6, e2e 42).
- **Where new tests go:**
  - pure guard and motion logic: `tests/unit/mind/` (or a new `tests/unit/hands/` added to `run.sh`);
  - server routes: `test_server.py`, which also proves no outbound call;
  - UI and switch timing: new e2e files added to the list in `run.sh`;
  - live behaviour: a new capped smoke in `tests/live/`.
  - `views.e2e.mjs` must cover any new owner screen at 412 px with no sideways scroll.
  - `clean.e2e.mjs` and `respell.test.mjs` scan the shipped text, so new UI and prompt text must pass them.

---

## 11. Persona and doc couplings the new hands touch

The doc is loaded whole and checksummed (`config.js IDENTITY`, `serve.py identity_state`). Any change to it means a
new file, a new pinned checksum (`config.js`, README) and the owner's halt sheet: "Accept the new file as a
house-installed upgrade". The tests read the checksum from `config.js`. RIGHT NOW (`self.js:243-296`) is
generated text, so it can change without a new doc.

1. **Code.**
   - §6 (doc line 112): "Code and building things are as mediocre as the rest of you; past where you can poke,
     you bluff or go quiet, and 'above my paint' is a brush-off".
   - Code enforcement: `ASK_CODE` -> `ASK_LINE.code` "That's code. It's above your paint, and you say so flat. No
     code out loud." (`mind.js:59`); `CODE_SAY` drops any `<say>` that looks like code (`self.js:906-917`).
   - Add-ons he writes need:
     - (a) a channel that is not `<say>`;
     - (b) a multi-line payload: `_actDo` splits a `<do>` on newlines and on " · " (`mind.js:1137`), so code
       inside a `<do>` would be read line by line as verbs and blocked. A new tag (in `TAG_NAMES`,
       `mind.js:26`) or a fenced block is needed;
     - (c) room: `max_tokens` is 500 per reply (`config.js BRAIN.sampling`).
   - Persona decision for the lead: his writing add-ons is in tension with §6 as written. Either the doc gains a
     line (he pokes at small things for his own space, badly and honestly), or add-ons stay "themes and widgets"
     he assembles from parts rather than code he writes.
2. **Being an AI.**
   - §12 (line 163): "You never announce that you're an AI…", but "Asked straight, you answer straight: you live
     in a machine."
   - The hard line says to disclose where a site requires it, and never to pretend to be human to real people
     where it matters.
   - So disclosure on a public profile should be a fixed label the app adds and he cannot edit. When a real
     person asks, §12's "answer straight" already covers it.
3. **Manifest lines that are false in five places.** The lines are SCREEN, APP LAUNCHING, TAP/SWIPE/TYPE, SOCIAL
   MEDIA ACCOUNTS and ACCOUNT MAKING (doc §16, lines 243-263). The five places:
   - the probe (`senses.js:357-358`);
   - `STATIC_FALSE` (`self.js:108`);
   - `claimAllowed` (`self.js:845-847`);
   - the hands list's closing line (`self.js:288`);
   - `CHECKLIST_REACH` 18.orientation.1, selfhood.3, social.1-4 (`self.js:189-200`).
   - Plus the UI text: setup's "Not in this version" (`index.html:56-59`), the Hands row (`index.html:151`) and
     the README "Hands" row.
   - Plus the server forcing accessibility, usage and overlay grants false (`serve.py:1016-1019`).
   - Each must become "true only while the new owner switch is on and the thing really works".
   - The doc's SCREEN line says "see what's on the phone's face". Phase 1's own screen in his app is not the
     phone's face. Either a new manifest key is needed (a doc edit) or Phase 1 claims stay under BROWSING and
     FILES/MEDIA, with SCREEN reserved for Phase 2.
4. **§18 already wants these things.**
   - "Map the whole phone: every app, every setting";
   - "feed fingerprint";
   - "a playlist that is a mood" (today "on your notes page");
   - "Open your first account… handle, bio, works";
   - "Post your first thing";
   - "three favorite corners of the internet";
   - "One full binge of something trivial".
   - When a hand exists, its `CHECKLIST_REACH` entry flips, and his records block lists the item as in reach.
5. **Minors.** §13's opinion plus feeds and media make a KidGuard necessary before any feed, video, picture or
   account. `ADULTS_LINE` is only a prompt line. Yume's KidGuard tables and skip rules (`opendroid/OWN_LIFE_PLAN.md`
   §1.4; code in `opendroid/patch/yume-persona.patch` at `KidGuard.kt`, patch line 13426) are the model.
6. **Privacy promise.** The README says "Only text goes to his brain … never a picture or a sound recording", and
   the start card says "Only text goes to his brain" (`index.html:22`).
   - Media frames sent to a vision-capable model would change that promise.
   - Camera frames must stay on the phone regardless; only public media frames could go.
   - The README, the start card and setup must say so, and it needs its own owner switch.
7. **"No hands" asks.** `ASK_HANDS` (`self.js:876`) treats "play some music", "open …" and "post …" as asks he
   can't do. With media and screen hands, `askOf`, `falseAgree` and `ASK_LINE.hands` must learn what is now
   possible, but only while the switch is on.

---

## 12. Where each new hand plugs in

### 12.0 The common checklist (every new hand, every new switch)

**A new verb:**
- [ ] `ACTIONS` (`mind.js:31`), plus a line in the hands list he reads (`RT_FIXED`, `self.js:271-288`). Fix the
      closing line (`self.js:288`) so it stays true.
- [ ] `_needs` (`mind.js:1329`): manifest line on, switch on, budget left. Its bracket should say what his hand
      met, in his world ("[You reached for … and it isn't hooked up right now.]").
- [ ] `_do` case (`mind.js:1380`). Asleep rule (`mind.js:1354`). Privacy check for anything that leaves the phone
      (`privateCheck`, `mind.js:1361`; server second gate).
- [ ] Diary entry and `U.action` (`mind.js:1374`). Link the action to the turn's trace (`att.id`, the kept
      thought) so the owner sees the why next to the act.
- [ ] A result bracket through `_result` (`mind.js:1595`). For a stepped outing, one bracket per step.
- [ ] `life` activity: add to `ACTIVITIES` (`life.js:109`) and `activityText` (`life.js:198`). Decide its effect
      on boredom and attention (`onResult`, `onSelfStep`; `life.js:239-252`).
- [ ] A Spontaneity desire (`weigh` and `bracket`, `self.js:1221-1276`), unless the Free will design replaces the
      die.
- [ ] Budget: a bucket in `BUCKET` (`self.js:1129`) and `BUDGET` (`config.js`), counted in `all`.
- [ ] Honesty: `CLAIMS` patterns and `claimAllowed` (`self.js:760-851`) let the claim through only while it is
      true; `pastClaims` kinds and backing (`guards.js:373`) so "I watched…" is backed by his real history.
- [ ] `askOf` and `falseAgree` (`self.js:875-904`) if the owner can now ask for it.
- [ ] Tests (section 10).

**A new switch** (Hands, Screen, Phone settings, Media eyes, and Free will from the parallel job):
- [ ] Server whitelist (`serve.py:318-328`) and `default_house` (`serve.py:277`).
- [ ] Server enforcement on its routes (the 423 pattern of `serve.py:1774-1779`).
- [ ] `SW_EVENT` (`main.js:30`), `RESTRICT` (`main.js:51`), `applyLocal` (`main.js:390`: act synchronously, abort
      what is in flight), `renderSwitches` (`main.js:948`), a Settings row (`index.html:146-151`).
- [ ] `houseDiff` (`senses.js:433`), `HOUSE_LINES` (`mind.js:47`), `_houseEvent` (`mind.js:331`),
      `houseRulesText` "The switches are theirs: …" (`self.js:307`).
- [ ] The probe line (`senses.js:342`); the shade buttons, if wanted (`Wrist.args`, `serve.py:1428`); the README
      switches table; the A4 e2e timing test (under 500 ms).

**A new kind of record:**
- [ ] Either a `self.json` key (`SELF_PATCH` `serve.py:63`, `LIST_CAPS` `66`, `default_self` `244`, `PATCH_KEYS`
      `self.js:1307`, `freshSelf` `1312`) or a new append-only file with its own route in `FENCED`
      (`serve.py:83`).
- [ ] Decide how it appears in papers, Forget (both scopes) and set-aside.
- [ ] Show it in his records block (`buildRecords`, `self.js:427`) within `RECORDS_MAX` (9,000 chars).

**A new sense:**
- [ ] A bus kind in `KINDS` (`senses.js:19`) with stream, salience, TTL and dedupe.
- [ ] A `notice()` case (`mind.js:265`).
- [ ] The bracket head (`_head`, `mind.js:545`; `bracketHead`, `self.js:550`), like `camera:`.
- [ ] Governor focus (`setFocus`, `senses.js:175`) while he is looking at it.

### 12.1 Phase 1: his look and his room

| Piece | Plugs in at |
|---|---|
| Verb (e.g. a look or room hand: colours, backdrop, framing, HUD skin) | `ACTIONS`, `RT_FIXED`, `_do` (12.0) |
| Theme tokens of his | New `data-his-theme` layer over `:root` (`app.css:1-17`); owner sheets, Settings, builder, `#top`, `#bar` excluded |
| Backdrop / room | `Rig.draw` clear (`rig.js:367`) + a backdrop texture; needs a silhouette matte for `body.jpg` (backdrop baked in, 201/201/203); `rig.json` key + `rigship.test.mjs` |
| Framing | `VIEWS` (`main.js:26`), `rig.setView`; owner can override |
| Store and versions | New versioned store with owner undo (owner-only route, like `/api/house`); not just a `self.json` overwrite |
| He sees it | A text describe like `body._describe` (`body.js:549`); or a snapshot to a vision-capable model (11.6) |
| Desire | `weigh` (`self.js:1221`): boredom or whim driven, e.g. "nesting" |
| Checklist | 18.orientation.2 "your corners" is already in reach; "Map the whole phone" stays out until Phase 2 |
| Owner | "His look" switch + "Undo last change" + "Reset to plain" in Settings |

### 12.2 Phase 1: his add-ons (themes, widgets, small tools)

| Piece | Plugs in at |
|---|---|
| Authoring channel | A new tag or fenced payload (`TAG_NAMES` `mind.js:26`; `_actDo` split `mind.js:1137`); `max_tokens` 500 (`config.js`); persona decision (11.1) |
| Runtime | Sandboxed iframe (`allow-scripts`, no `allow-same-origin`), CSP `connect-src 'none'`; `postMessage` whitelist; `_local_only` already refuses an Origin of "null" (`serve.py:1580-1582`). Check against COEP (`serve.py:1534`) |
| Store | New `data/addons/<id>/<version>` (append-only) with a server route in `FENCED`; never served raw from `data/` (`blocked_static`); an owner-only "undo / off" route |
| Area in the UI | His strip in the HUD (never over `#top` or `#bar`); Settings group "His add-ons"; builder view section |
| Limits | Size cap, count cap, per-add-on CPU/timeouts; no access to records, history, the key, guards or the core files |
| Tests | Sandbox escape attempts (fetch, `top.location`, `parent.document`, `/api/house` from the frame) must all fail |

### 12.3 Phase 1: his screen (browse, watch, listen at a human pace, owner can watch)

| Piece | Plugs in at |
|---|---|
| Panel | `#screen` between `#gl` and `#hud` (section 6.3); owner watch view + builder "His screen" |
| What he perceives | One viewport at a time as a new sense (`KINDS` `senses.js:19`, e.g. `screen.view`); `notice()`; a `screen:` part in the bracket head; Governor focus |
| Steps | A stepped outing loop (look -> decide one human move -> do it with human timing -> look again), each step one brain call; or several moves per call with timing done by code. Yume's `PhoneOuting.kt`, `PhoneVerb.kt`, `ScreenSeen.kt` and `HumanMotion.kt` (patch lines 29186, 30711, 30887, 27960) are the model |
| Human timing | A pure timing module (reading speed from the words in view, scroll lengths, tap latency, typing speed with a correction now and then, hesitation, boredom, leaving), driven by his energy band and mood (`life.energyBand`, `mind.mood`) |
| Sources (Phase 1) | Server-fetched pages as a paginated reader view (`/api/fetch` grows images through a same-origin proxy and keeps links); a search box that shows a results page instead of `SEARCH_SYSTEM` bullets (`mind.js:80`); his bookmarks and history as pages; media proxied through the server for same-origin playback |
| Watching | Frames to a vision-capable model through a new proxy path in `PROXY_PATHS` (`serve.py:55`), only public media, never camera frames, with its own owner switch (11.6); he claims only frames he got |
| Listening | Media audio tapped from a same-origin `<audio>`/`<video>` into the on-phone speech-to-text (the `ears-worker.js` path), never the cloud by default; he claims only words he got |
| What ends or pauses an outing | Owner talks (pause), a switch, quiet hours, battery, budget, a kid flag, a login/payment/captcha screen: Yume's `OutingRules` table (`OWN_LIFE_PLAN.md` §1.1) |
| Budget | A `screen` bucket and a per-outing step cap in `BUDGET`; the breaker still counts every call; consider a server-side counter too (9.1) |
| Records | A history of what he opened (`self.json` list or file), backing for `pastClaims` "browse" kind (`guards.js:373`) |
| Retire | `search` and `read` as instant shortcuts stay only if the design keeps them as the "search box" and "open a link" inside his screen |

### 12.4 Phase 1: phone settings (wallpaper, brightness, volume)

| Piece | Plugs in at |
|---|---|
| Server | `termux_caps` (`serve.py:271`) + new his-route (e.g. POST `/api/phone/set`) with a value whitelist, the switch's 423, quiet-hours rule, rate limit, diary line; `Termux.run` (`serve.py:1271`) |
| Undo | Record what he set and what it was (where readable: `termux-volume` lists; brightness and wallpaper can't be read back, as far as known: verify) |
| Human path | He changes it through a settings screen in his own space (slider, picker) at human pace, not a silent call |
| Wallpaper | It changes the owner's phone; pictures only from his own space or a public image he saw; the owner's switch decides |
| Manifest | A new line, or under FILES/MEDIA; RIGHT NOW text; Settings switch "Phone settings" |

### 12.5 Phase 1/2: accounts ("He signs up, he uses")

| Piece | Plugs in at |
|---|---|
| Where sign-ups can happen | Real sign-up forms need a real browser engine (scripts, cookies, captchas). The Phase 1 text fetch can't. So sign-ups realistically start in Phase 2 (or with a separate browser process). Doing it through a site's API is a shortcut a person wouldn't use, unless the design argues otherwise |
| Vault | Server-side `data/vault/` encrypted at rest if possible; the page and the model never see a password (the app fills it); excluded from papers (`papers_bundle` `serve.py:1041`), its own Forget line, `blocked_static` already covers `data/` |
| Human checks | Captcha, email or phone code: hand-off to the owner (a notification like `Wrist`, an in-app card); never solved by him or by code |
| Disclosure | An app-placed label on profiles where the site requires it (11.2) |
| Posts and messages to real people | An approval queue: owner OK or no in the app; he's told by bracket; nothing is sent before the OK |
| Privacy | Every field he fills passes `privateCheck` (no owner details) |
| Money | Any payment, trial or subscription screen ends the step (`ASK_MONEY` words; money lock) |
| Manifest and doc | SOCIAL MEDIA ACCOUNTS and ACCOUNT MAKING lines (11.3); §18 social items in reach |
| Sites that ban automated accounts | Listed per site in the design; those sites stay closed to him |

### 12.6 Phase 2: the native Android build (real screen, taps, swipes, typing in apps the owner allows)

- **Prior art** (Yume, `opendroid/patch/yume-persona.patch`):
  - `LentScreenHands.kt` (patch line 846), the accessibility service (1198);
  - `HumanMotion.kt` (27960): curved swipes with ease, tap offsets, reading pauses, rare overshoots, pace from
    energy;
  - `LookOnly.kt` (28730), `ScreenSeen.kt` (30887), `PhoneVerb.kt` (30711), `PhoneOuting.kt` (29186);
  - `OutingRules.kt` (15978), `KidGuard.kt` (13426), `OutgoingGuard.kt` (13713).
  - The Android SDK is at `/home/user/android-sdk` (build-tools, ndk, platforms present).
- **How today's app maps onto it:**
  - Everything in `js/` is plain ES modules. Only `serve.py` depends on Termux.
  - A native shell could host the same page in a WebView and keep the mind, guards, body and records as they are.
  - It would add a bridge for:
    - real-screen perception (screenshot or accessibility tree -> a vision-capable model or text);
    - gestures (HumanMotion);
    - an app allow-list (the owner picks apps);
    - the owner's instant stop (touch, lock, a call).
  - `serve.py`'s roles (key, records, proxy, guards) would move into the app or stay as a local service. That is a
    design decision.
- **Manifest:** SCREEN, APP LAUNCHING and TAP/SWIPE/TYPE become true only in that build, only for allowed apps,
  only while the switch is on.

### 12.7 Things the design stage must answer (found while mapping)

1. **How "he decides" works.** The Spontaneity die vs his own choice: this is shared with the Free will job;
   don't build two schedulers.
2. **Linking each action to its why.** `U.action` and the diary `do` entry carry no reference to the thought that
   led to them.
3. **The cost breaker.** It is page-side only, and `read` is uncapped. A stepped screen will multiply brain calls.
4. **The `<do>` line split and the 500-token reply cap** block code payloads.
5. **The backdrop baked into `body.jpg`** blocks a room behind him without new art (a matte).
6. **No CSP, and `/api` trusts any same-origin code.** Add-ons must be opaque-origin frames.
7. **The README and start-card privacy promise** ("only text") must change before any frame goes to a
   vision-capable model.
8. **No KidGuard** in this app yet: needed before feeds, pictures or video.
9. **Doc edits** (§6 code, §12 disclosure, §16 lines, §18 reach) mean a new checksum and the owner's accept flow.
   RIGHT NOW (generated) can carry most of the wiring without a doc change.
10. **The three copies of `MANIFEST_KEYS`** (`self.js:104`, `senses.js:337`, `serve.py:84`) must change together.
