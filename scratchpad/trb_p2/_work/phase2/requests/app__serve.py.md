# Request for app/serve.py (Phase 2, the Android app `app.taylor`)

From: the Phase 2 Android build (branch `work/phase2-android`, folder `android/`).
Owner now: hands slice 1. Apply after slice 1 finishes, together with the matching js requests
(`app__js__safety.js.md`, `app__js__main.js.md`, `app__js__self.js.md`, `app__index.html.md`).
Plan: `_work/phase2/PHASE2_ASSISTANT.md` 4.1, 4.2, 8.

The Android side is built against these contracts with fakes (`android/app/src/test`); nothing here is applied yet.

## 1. The Real screen switch (4.1, house shape)

- `HANDS_SWITCHES = ('hands', 'screen', 'style', 'addons', 'realScreen')`.
- `default_house()` gets `switches.realScreen = 'off'` through the existing `**{k: 'off' for k in HANDS_SWITCHES}`.
- Missing reads off; only the exact `'on'` is on (the existing `('on', 'off')` validation at the switches check covers it
  once the tuple has it).
- Like `screen`, `style` and `addons`, it needs Hands on: wherever slice 1 refuses one of those three with Hands off,
  `realScreen` joins.
- `house_loosens`: already loops `HANDS_SWITCHES`, so `switches.realScreen` off → on is a loosening (needs the paired
  page) with no extra code.
- Tests (in `tests/unit/hands/test_house_hands.py`): `SW` gains `'realScreen'`; a POST turning it on from an unpaired
  page is refused like `switches.screen`; `house_loosens({...off}, {...on})` lists `'switches.realScreen'`; a missing
  key reads off. `test_mount.py` (or wherever the three copies are compared) still passes with the js copies updated.

## 2. His apps ticks: `house.hands.apps` (4.1)

- `HANDS_KEYS` gains `'apps'`; `default_hands()` gets `'apps': {}`.
- Validation in the `house.hands` patch: an object of package name → `'not' | 'look' | 'his'`. A package name matches
  `^[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z0-9_]+)+$`, at most 200 entries. `'not'` removes the entry. Anything else is a 400
  (`hands.apps.<pkg> must be not, look or his`).
- Never-his packages are refused as targets (FIXED 2): `app.taylor`, `app.taylor.screen` (a 400:
  `hands.apps.<pkg>: the Taylor app is never his`).
- `house_loosens`: any step up for a package (`not` → `look` → `his`, missing counts as `not`) appends
  `'hands.apps.<pkg>'`.
- Tests: the three values round-trip; a bad value and a bad package name are 400; the Taylor packages are 400; a step
  up from an unpaired page is refused; a step down (his → look, look → not) is not a loosening.

## 3. The Safety items (4.2)

- `SAFETY_RESERVED` drops `'apps'`; `SAFETY_ITEMS` gains `'apps'` (App allowlist) and `'settingsLook'` (Settings and
  home screen look-only), after `'addons'`. Both read ON when missing, as every item does.
- Turning either off is a loosening through the existing `safety_loosens`.
- Tests: both are accepted as `'off'`/`'on'`; missing reads on; the master off suspends both; `apps` is no longer
  refused as reserved.

## 4. `GET /api/native/gate` (what the Android app reads)

Served only over the paired host channel (hands slice 2, N1: `serve.py --pair-app` and the server's proof on every
connection). Not on the page's routes, never to an unpaired caller (403 `pair this app first`).

Body, version 1 (the app treats any other `v`, or anything it can't read, as everything off):

```json
{
  "v": 1,
  "switches": {"hands": "on|off", "realScreen": "on|off", "mind": "awake|paused", "ears": "on|off", "eyes": "on|off"},
  "hands": {"apps": {"<pkg>": "look|his"}, "sight": "words|...", "phoneAllowed": {"show": true}},
  "safety": {"apps": true, "settingsLook": true},
  "quiet": false,
  "kid": {"until": 1765400000000},
  "updatedAt": 1765390000000
}
```

- `switches.*` copied from the house as stored (the app reads `'on'` exactly, `mind` `'paused'` exactly).
- `hands.apps` only the `look`/`his` entries; `sight` as stored; `phoneAllowed.show` as stored (`true` exactly).
- `safety.apps` / `safety.settingsLook`: the effective value, `safety_on(house, key)` (master applied).
- `quiet`: `quiet_now(house)`.
- `kid`: `kid_state()` (null when not stepped away).
- The host channel pushes the same body again whenever the house or the kid state changes (the app applies it at
  once; Stop and Pause are applied in the app first, see 5).
- Tests: the shape for a default house (everything off, `apps` `{}`, `safety` both true, `quiet` per the clock, `kid`
  null); after turning things on; the master off gives both safety items false; an unpaired caller gets 403.

## 5. What the app sends (over the host channel)

- `POST /api/native/stop {"source": "notification|tile|app|lock|pause"}`: the app already stopped locally; the server
  ends any drive and logs it like the page's Stop. Never refused (FIXED 2), even unpaired-by-cookie, as long as the
  host channel's proof holds.
- `POST /api/native/pause {"source": ...}`: sets `switches.mind = 'paused'` (tightening, always allowed).
- `POST /api/native/wake`: the session window's **Wake him** button, `switches.mind = 'awake'`; an owner action from
  the paired app, so allowed.
- Tests: each answers 200 from the paired channel, 403 otherwise; stop and pause also work with every Safety item off.

## 6. `POST /api/assist/look` (after slice 1's look builder, 6.2)

Body: `{"package": "<pkg or null>", "text": "<flattened words or null>", "png": "<base64 or null>"}` (at most 8000
characters of text; the picture at most 4 MB).

- Paired host channel only.
- FIXED 1: the text goes through KidGuard's word check before it enters a look; the picture through the ages pass as a
  shot before any model sees it. A flag ends it with `kid_stop('screen')` (`KID_WHERE` gains `'screen'`, slice 1 H1b)
  and the answer is `{"look": null, "kid": {...}}`.
- Neither text nor picture is written to his records or logs; the look holds them in memory as slice 1's looks do and
  `/api/chat` sees only the shot id.
- Answer `{"look": "<id>"}`. The app then tells his page the fact with the look clause; without an id it tells the plain
  fact (honesty gate: "I saw your screen" only with a look in the record).
- Re-checks the gate server-side (Hands, Real screen, not paused, not stepped away, App allowlist vs the package, sight
  for the picture) and refuses with `{"look": null}` if any fails, whatever the app decided.
- Tests: a clean text gives an id; a flagged word gives `kid_stop('screen')` and no id; a picture with sight `words` is
  dropped; an unticked package with the allowlist on is dropped; nothing of the text appears in `data/` after.

## 7. The facts he is told (2, 4.1)

The app sends these through his page (`app__js__main.js.md`), not the server. Listed here so the server's voice checks
leave them alone: they are bracketed facts, never his speech, and none uses the word "assistant".
`[The long press on their phone calls you up now.]`, `[The long press doesn't call you up anymore.]`,
`[Your hands came off their phone.]`, `[They tried to call you up on the lock screen.]`,
`[They called you up. Your hands are off, so you didn't see their screen.]`,
`[Your ears come back when they open you or call you up.]`, `[They called you up.]`,
`[They called you up from the home screen.]`, `[They called you up over <App>.]`,
`[They called you up over <App> and you got a look at what was on it.]`,
`[They called you up over <App>. You didn't get a look at it.]`.
