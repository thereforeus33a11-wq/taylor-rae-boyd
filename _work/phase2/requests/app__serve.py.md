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
- Never-his packages are refused as targets (FIXED 2), the same list the app holds natively in
  `android/.../hands/FixedLists.kt` `NeverHis` (review S21):
  - `app.taylor` and `app.taylor.screen` (a 400: `hands.apps.<pkg>: the Taylor app is never his`);
  - `com.termux`, `com.termux.api`, `com.termux.boot`, `com.termux.widget`, `com.termux.styling`,
    `com.termux.tasker`, `com.termux.window`, `com.termux.x11` (a 400: `hands.apps.<pkg>: Termux runs him, never
    his`);
  - `com.android.permissioncontroller`, `com.google.android.permissioncontroller` (a 400: `hands.apps.<pkg>: Android's
    role and permission screens are never his`);
  - the browser package that holds his paired page, which slice 2's pairing records (a 400:
    `hands.apps.<pkg>: his page's browser is never his`). The server sends it to the app over the host channel at
    pairing, and the app adds it to `NeverHis.pairedBrowser`.
- Labels (review S23): `house.hands.appLabels`, an object of package → the name the phone shows (a string of 1 to 40
  characters, with no `[`, `]`, `"`, `\` or control characters; anything else is dropped, not a 400). It is filled
  only by the app's `POST /api/native/apps` (5), never by the page. A package removed from `apps` keeps its label, so
  ticking it again shows the name. Labels aren't a loosening.
- `house_loosens`: any step up for a package (`not` → `look` → `his`, missing counts as `not`) appends
  `'hands.apps.<pkg>'`.
- Tests:
  - The three values round-trip.
  - A bad value and a bad package name are 400.
  - Each never-his package is 400, the paired browser's included once pairing records it.
  - A step up from an unpaired page is refused.
  - A step down (his → look, look → not) is not a loosening.
  - A label with `]` is dropped.
  - The page can't write `appLabels`.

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
- `POST /api/native/apps {"labels": {"<pkg>": "<name>"}}`: the app sends the names the phone shows for the packages
  the owner picks in His apps (review S23). It is stored in `house.hands.appLabels` as in 2. It is never a
  loosening and never ticks anything.
- `POST /api/native/grants {"role": bool, "hands": bool, "keyboard": bool, "screenText": bool, "screenshot": bool}`:
  - The app reports Android's own grants, so his page can show them read-only (`app__js__safety.js.md`).
  - `screenText` and `screenshot` are what arrived on the last call-up, since Android doesn't expose the owner's
    toggles.
  - It is stored as `native.grants` (not in the house) and is never a loosening.
- **The server's Stop reaches the app (review S19).**
  - Any Stop the server learns of goes to the app over the host channel as `{"type": "stop", "source": "<source>"}`:
    the page's Stop, the Wrist's, a `kid_stop`, or the end of a drive it orders.
  - The app calls `Taylor.stop("server")` on it: it acts locally at once and doesn't send it back.
  - The page also calls the app directly (`window.TaylorAndroid.stop()`, `app__js__main.js.md`), so a page Stop stops
    a real-screen gesture even before the server hears.
- Tests:
  - Each route answers 200 from the paired channel, 403 otherwise.
  - Stop and pause also work with every Safety item off.
  - A page Stop, a Wrist Stop and a `kid_stop` each push one `stop` message to the paired channel.

## 6. `POST /api/assist/look` (after slice 1's look builder, 6.2)

Body: `{"package": "<pkg or null>", "text": "<flattened words or null>", "png": null}` (at most 8000 characters of
text).

**Text only for now (review S22).** The picture branch (`png` as base64, at most 4 MB, through the ages pass as a
shot) waits for **slice 2 E1**, which builds the ages pass and the shot ids. Until then the app always sends
`"png": null`, and the server refuses any non-null `png` with `{"look": null, "why": "pictures wait for E1"}`. The
picture bullets below apply from E1 on.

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
- Tests:
  - A clean text gives an id.
  - A flagged word gives `kid_stop('screen')` and no id.
  - Before E1, any non-null `png` is refused.
  - From E1 on, a picture with sight `words` is dropped.
  - An unticked package with the allowlist on is dropped.
  - Nothing of the text appears in `data/` after.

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

## 8. Proving serve.py to the app (review FIX3 N1)

**Why:** while serve.py is down, any app on the phone can listen on 127.0.0.1:8765. His app must not hand that
squatter his page's mic and camera, his facts or the Stop bridge. So the app loads his page, grants media and sends
facts only after serve.py proves it holds a key shared with the app at pairing. The app half is built (`android/…/page/LinkProof.kt`, `ServeLink.kt`); this is serve.py's half.

Slice 1's pairing (H1a, `hands/pair.py`) gives the owner's *browser* a cookie; the Android app can't reach it. So the
app pairs on its own, with the same six-word codes and the same `norm()`.

### The CLI

- `python serve.py --pair-app` makes a fresh six-word code (`pair.new_code()`) and prints it with "type these into
  the Taylor app". The words are shown only there.
- **Where `P` lives (FIX6 R1).** `start` has to answer with `HMAC(P, …)`, so serve.py needs `P` itself; a sha256 of
  the words can't give it.
  - `--pair-app` computes `P = PBKDF2-HMAC-SHA256(norm(code), b"taylor-app-link-v1", 200000, 32)` once.
  - It writes `{"p": hex(P), "until": now + 30 min}` to `data/owner/app_pair_code.json`, created with mode 0600
    (`os.open(..., O_CREAT|O_EXCL|O_WRONLY, 0o600)`, then an atomic rename). There is no `sha` and no `tries`.
  - **The words are never stored and never logged.** `P` is never logged and never goes into zips, papers, backups,
    Drive or any GET route.
  - **`P` is erased** (the file unlinked) when the code is used up by a successful `finish`, and when `until` has
    passed. `start` and `finish` check `until` first and unlink a stale file.
  - **It never sits on disk past `until` (FIX7 1):**
    - at serve.py boot, a stale `app_pair_code.json` is unlinked, next to the "prune expired events" step;
    - while serve.py runs, a `threading.Timer` (or the housekeeping tick) unlinks it at `until`, whether or not
      anyone calls `start` or `finish`.
  - `app_pair_code.json` is named on the never-in list (papers, zips, backups, Drive, GET routes) next to
    `app_link.json`.
  - Running `--pair-app` again replaces any older code.
- A code is used up by one successful pairing, or after 30 minutes. Wrong tries cost only their own `(a, s)`.

### The routes (localhost only, no cookie needed; refused while no app code is live, except `prove`)

| Route | Body | Answer |
|---|---|---|
| `POST /api/native/pair/start` | `{"a": "<64 hex>"}` | With no live code: `{"ok": false, "why": "no code"}`. Otherwise **stateless (FIX6 R2)**: `s` = 32 random bytes (hex), `exp` = now + 60 s (whole seconds), `t = HMAC(serverSecret, "start\|a\|s\|exp")`. Answers `{"s", "exp", "t", "serverTag": HMAC(P, "server\|a\|s")}`. Nothing is stored |
| `POST /api/native/pair/finish` | `{"a", "s", "exp", "t", "appTag"}` | A malformed body (a missing or non-hex `a`, `s`, `t` or `appTag`, a non-integer `exp`): `{"ok": false, "why": "unknown"}`, no exception. Otherwise checks, **in this order**: (1) `exp` not past, else `{"ok": false, "why": "expired"}`; (2) `t` equals `HMAC(serverSecret, "start\|a\|s\|exp")` (constant time), else `{"ok": false, "why": "unknown"}`; (3) `(a, s)` not in the used set, else `{"ok": false, "why": "used"}`; (4) **adds `(a, s)` to the used set until `exp`, before looking at the tag**; (5) `appTag == HMAC(P, "app\|s\|a")` (constant time). If it matches: stores `K = HMAC(P, "key\|a\|s")` in `data/owner/app_link.json` (0600, hex), erases `P` (the code is used up), answers `{"ok": true}`. Otherwise `{"ok": false, "why": "wrong"}` |
| `GET /api/native/prove?c=<timed c>&m=HMAC(K, "app\|prove\|c")` | | `{"proof": HMAC(K, "serve.py\|prove\|c")}` for a valid `m` on a timely, unseen `c` (FIX9 S1, S3). A bare or wrong prove gets `{}` and is unproven traffic, so prove is no free oracle and takes no reserved slot |
| `GET /api/native/alive?c=<timed c>&m=<64 hex>` | | The keep-alive link (FIX4 M1, authenticated in FIX7 2). `m` must equal `HMAC(K, "app\|alive\|c")` (constant time) for a `c` not seen in the last 60 s. Anything else (no pairing, missing, malformed or wrong `m`, a replayed `c`) gets **403 and the connection is closed at once**, so it never holds a thread. A valid link stays open and gets one byte (`.`) at least every 500 ms, as `text/plain` with no `Content-Length`, until the client closes. **At most 4 authenticated links; a 5th evicts (closes) the oldest.** Only the owner's app holds `K`, so the eviction can't be used against it. The app opens one while a proven page is up; a closed link, or 1.5 s without a byte, unloads the page at once |

`P = PBKDF2-HMAC-SHA256(norm(code), b"taylor-app-link-v1", 200000, 32)`. All HMACs are SHA-256, hex, lower case.

- **No limits that another app can use against the owner (FIX6 R2).** Every caller is 127.0.0.1, so a global rate
  limit or a shared pending table lets any local app hold the owner's `start` at 429, or evict the owner's `(a, s)`
  before its `finish`. So:
  - `start` is stateless and costs one HMAC. There is no pending table, no eviction and no `start` rate limit.
  - `serverSecret` is 32 random bytes made when serve.py starts, kept in memory only. A restart makes earlier
    starts `unknown`, and the app simply starts again.
  - **Each `(a, s)` takes exactly one `finish`.** It is used up, right or wrong, so a wrong `appTag` costs only that
    `(a, s)`. **The code itself has no try count** and keeps working on a fresh `start`.
  - The used set: entries drop at their `exp`; it is capped at 10 000 entries, dropping the oldest. Dropping only
    lets a client re-use its own soon-to-expire start, and online guessing against 60 bits of code through PBKDF2
    within 30 minutes is hopeless at any rate.
  - No connection rule: the app may use a new connection for each request.
  - The code keeps only its 30-minute expiry.
  - On `unknown`, `expired` or `used`, the app starts again once by itself before showing an error. Any answer that
    isn't a pairing answer (429, 5xx, no `serverTag`) shows "serve.py is busy or not answering", never "not his
    serve.py".
  - Constant-time compares; no answer reveals anything about `P` or `appTag`.
- **"No code" (FIX7 4).** While no code is live (never made, or past `until`), `start` answers
  `{"ok": false, "why": "no code"}`. The app shows "refused: the words timed out or were used up, run --pair-app
  again", not "busy".
- **Malformed `finish` bodies (FIX7 5e).** A missing or non-hex `a`, `s` or `t`, or a non-integer `exp`, gets
  `{"ok": false, "why": "unknown"}`, with no exception and no 500.
- **Timed challenges (FIX9 S3, FIX10 S-2 and N-1).** Every `c` for `prove`, `alive` and `X-Taylor-Link` is
  `"<unix seconds>.<32 hex>"`, with the MAC over the whole string:
  - **prove is refused when c is more than 15 s old; X-Taylor-Link when more than 5 s old; alive when more than 60 s
    old. Every c dated more than 5 s in the future is refused** (P2-SECRET amendment). The app and serve.py share
    the phone's clock. The app sends `X-Taylor-Link` within milliseconds of minting it. prove gets 15 s because under
    a connection flood its connect can cost SYN retransmits (1 s, then 3 s) before the request leaves, and replaying
    a prove gains nothing: it proves only the app's own `c`, which stays remembered until its time + 60 s.
  - Each `c` is remembered until its own time + 60 s, not 60 s from first sight (capped at 10 000, oldest out first).
    A future-dated `c` can't be replayed after it falls out of memory.
  - The cookie is issued only in the response on the connection that carried the header. A captured header
    replayed more than 5 s later gets nothing, and the app's cookie stays valid.
- **Never in the logs (FIX9 S3):** `log_message` strips the query string from every `/api/native/` route, and
  neither the `X-Taylor-Link` header nor the `taylor_app` cookie is ever logged.
- **Slow and flooding clients (FIX7 3, amended).** A plain global cap would let any local app hold the owner at 503,
  so the limits apply only to traffic with no proof, and the owner has slots of his own:
  - **A 10 s deadline for the request to arrive (FIX9 M1):** the request line, headers and body must all be in
    within 10 s of accept, however slowly the client trickles them. After that the deadline no longer applies: not
    to the handler's own work (a long brain call), not to streaming answers (SSE `/api/stream`), not to the
    authenticated `alive` link. `alive` keeps its 500 ms heartbeat; SSE is held to the idle rule on its writes.
  - **A front reader (FIX9 S2, eviction rule B).** One selector (or asyncio) thread reads every new connection
    without holding a handler slot:
    - It **classifies on the first read**: a connection whose first segment holds its whole request line and
      headers (the owner's normally do) is classified at once, before any cap check.
    - Others wait, with a 2 s header deadline and a cap of about 256 sockets.
    - **A waiting connection that has sent more than 8 KB without finishing its header block is closed at once**
      (FIX10 S-1).
    - **At the cap, evict one waiting connection chosen at random among those older than 200 ms; never one younger
      than 200 ms, never the arriving one. If none is old enough, the arriving unclassified connection gets 503**
      (FIX10 S-1). The RNG is seeded from `SecureRandom` and injectable for tests. Fewest-bytes-per-second was
      dropped: it rewards a fast streamer, and loopback streams megabytes a second.
    - Only once classified does a connection go to the unproven pool or the reserved slots.
  - **An unauthenticated pool of about 48 handler slots.** Past it, answer 503 and close at once. The app maps a 503
    during pairing to busy.
  - **Reserved slots, apart from that pool, that unproven traffic can never use: max(16, fan-out + 4) per owner
    (FIX9 nit), so 20.** The owner's fan-out is 16: his app's web view opens at most 6 connections to
    127.0.0.1:8765 (Chromium's HTTP/1.1 per-host limit, parallel fetches and SSE included), plus the `alive` link
    and a `prove` (8); his paired Chrome page, 6 more; the runner, 2.
    - An authenticated `prove` (FIX9 S1). It is cheap and may also be answered on the accept thread. A bare one is
      unproven traffic.
    - The authenticated `alive` links (item 2; at most 4).
    - Page and API requests carrying the **page token**. On the app's proven load, the app sends
      `X-Taylor-Link: c=<64 hex>&m=HMAC(K, "app|page|c")` (a fresh `c`, remembered 60 s against replay). serve.py
      answers that load with a random 32-byte session cookie, `taylor_app`: HttpOnly, SameSite=Strict, Path=/, held
      in memory only, until serve.py restarts or the app sends a new proven load. Requests carrying a live
      `taylor_app` use the reserved slots. Without the header, or with a wrong `m`, the page still loads
      (pairing-cookie rules unchanged), but its requests stay in the unauthenticated pool.
    - **The `taylor_app` cookie (FIX8 3, FIX9 A):** only the latest one is valid. A new proven load replaces it
      (`cookie = it`), and the old one stops working. The paired Chrome page uses `owner_ok` and needs none. 32
      random bytes, compared in constant time, in memory only. It is gone
      after a serve.py restart. A stale or unknown cookie just falls to the unproven pool, with no error shown; the
      app's next proven load sends the header again and gets a fresh one.
    - **The owner's other traffic (FIX8 1):** requests from the owner's paired Chrome page with a valid pairing
      cookie (`owner_ok`), and the runner's calls with its 0600 token (closed-app life), also use the reserved
      slots. Both are compared in constant time.
  - **Bounded replay memory (FIX8 2):** the seen-`c` sets for `alive` and for `X-Taylor-Link` each keep a `c` for
    60 s, capped at about 10 000 entries with the oldest dropped first, like the used set.
  - **The real scope of the guarantee (P2-SECRET S1):** "The owner is protected when the owner's request line and
    headers arrive in the first read, which serve.py's tests must show for the app's web view, its HttpURLConnection
    probe and alive, the paired Chrome page and the runner. A split owner request is protected only if it completes
    within 200 ms, and a sustained young-connection flood can refuse it (503) indefinitely; accepted, like CPU."
  - **Open points, accepted:** a hostile app on the phone can always use CPU; serve.py can't solve that. A squatter
    answering `start` with "no code" costs the owner a re-pair and nothing more.
- The server answers `start` with its tag **before** it sees anything from the app. A squatter posing as serve.py
  gets only the app's nonce, can't make the tag, and the app stops there.
- `K` never crosses the wire. The words are stretched, so a captured `serverTag` doesn't make guessing cheap.
- `prove` holds no state: `c` is the app's fresh challenge each time.
- `--unpair-app` deletes `app_link.json`. The app then shows "not proven" and the owner pairs again.
- `app_link.json` and `app_pair_code.json` join the never-in list (papers, zips, backups, Drive, logs, GET routes)
  with the key file. FIXED 3 covers his key; these are his app's.

### The reference (the app's tests use the same numbers)

```python
import hashlib, hmac, re
SALT, ITER = b'taylor-app-link-v1', 200_000
def norm(text): return ' '.join(re.findall(r'[a-z]+', str(text or '').lower()))   # = hands/pair.py norm
def pair_key(code): return hashlib.pbkdf2_hmac('sha256', norm(code).encode(), SALT, ITER, 32)
def mac(k, msg): return hmac.new(k, msg.encode(), hashlib.sha256).hexdigest()
def server_tag(p, a, s): return mac(p, 'server|%s|%s' % (a, s))
def app_tag(p, a, s): return mac(p, 'app|%s|%s' % (s, a))
def link_key(p, a, s): return bytes.fromhex(mac(p, 'key|%s|%s' % (a, s)))
def proof(k, c): return mac(k, 'serve.py|prove|%s' % c)
def start_mac(server_secret, a, s, exp): return mac(server_secret, 'start|%s|%s|%d' % (a, s, exp))
```

Test vectors:
- `code = 'Apple, river; stone  CLOUD-lamp tiger'`
- `a` = `00112233445566778899aabbccddeeff` written twice (64 hex)
- `s` = `ffeeddccbbaa99887766554433221100` written twice
- `c` = `0123456789abcdef` written four times

| | |
|---|---|
| `norm(code)` | `apple river stone cloud lamp tiger` |
| `P` | `7326fbfabab97fa50849e2fcd00136a367d35754f76cf7612101c1c91bdd3183` |
| `serverTag` | `c0c327d1d441b9c36cd3348db2ba33d92ed67b8c97ce6cb463c9c1eacdc5a40e` |
| `appTag` | `d8b124fe6adfdc584bc38e0afeb22f17b1ebed8036ee6c16cd35b2b45aff5c06` |
| `K` | `ab7ad0c3b68d6521ebc96586cc5046d85bde2fce9468cb26d8ee5cda584c1e8b` |
| `proof(K, c)` | `d05d1e42c119bff4d124b015d1c4bb812c90882d1cb6fd2ecfadd2b032f90aae` |

### Tests

- The vectors above.
- A full start/finish then prove round trip.
- `P` in `app_pair_code.json` equals the app's `P` for the vector words (`7326fbfa…`).
- No plain word of the code appears anywhere under `data/` after `--pair-app`; the file is mode 0600.
- `P` is erased after a successful `finish`, and after `until` passes (checked at `start` and at `finish`).
- A `finish` with a forged `t` gets `unknown`; with a past `exp` gets `expired`; a second `finish` on the same
  `(a, s)` gets `used`, right tag or wrong.
- `(a, s)` is marked used before the tag is checked: a wrong `appTag` followed by the right one on the same `(a, s)`
  is `used`.
- 1 000 `start`s from another caller, then the owner's `start` → `finish`: paired.
- A wrong `appTag` costs only that `(a, s)`: the code still pairs on a fresh `start`.
- The used set drops entries at `exp` and never holds more than 10 000.
- `alive` with a valid `c` and `m` writes a byte within 500 ms, keeps writing, and stops when the client closes.
- An unauthenticated flood (no `m`, a wrong `m`, no pairing) gets an immediate 403 each time, and no thread is held.
- A replayed `c` within 60 s is refused.
- A 5th authenticated link evicts the oldest.
- The owner's link survives a flood of unauthenticated requests.
- An expired code refuses `start`.
- `finish` with an `(a, s)` that `start` didn't issue (a `t` that doesn't check out) is refused as `unknown`.
- `prove` before pairing answers `{}`.
- `--unpair-app` empties it.
- Neither `app_link.json` nor any code appears in papers, logs or `/api/*` answers other than these.

### Rules only serve.py's own tests can cover (FIX7 5)

The app's tests run against `Request8Serve`, a model of this section. They cover the protocol, the used set's cap and
expiry, malformed bodies, erasing `P` at boot and at `until`, and the `alive` authentication. These rules live in
serve.py's own code and need serve.py's own tests:

- (a) The used set's 10 000 cap, dropping the oldest first, and entries dropped at `exp` (in the real data
  structure).
- (b) `serverSecret` is made fresh at every start, so starts from before a restart are `unknown`.
- (c) `app_pair_code.json` and `app_link.json` are mode 0600, created with `O_EXCL`, and written by an atomic rename.
- (d) Running `--pair-app` again replaces any older code; the older words no longer pair.
- (e) Malformed `finish` bodies get `unknown`, with no exception and no 500.
- (f) Every `alive` rule: authentication, replay, the immediate 403 and close, the cap of 4 with eviction, and the
  owner's link surviving a flood.
- (g) Constant-time compares everywhere a tag, `t`, `m` or proof is checked.
- (h) The 10 s total deadline per request (accept to response, a trickling client cut at 10 s), the idle timeout,
  the unauthenticated pool of about 48 with an immediate 503, and the reserved slots: with 100 slow-trickle
  unauthenticated connections held open, the owner's `prove`, `alive` and a token-carrying page request still answer
  within 1 s; unproven traffic never takes a reserved slot. The `taylor_app` cookie is set only on a load with a
  valid `X-Taylor-Link`, and a replayed `c` is refused. The paired-page request (`owner_ok`) and the runner's
  token-carrying call also answer within 1 s through 100 tricklers. The two seen-`c` sets drop entries at 60 s and
  never hold more than 10 000. A `taylor_app` cookie from before a restart falls to the unproven pool quietly.
- (h') The front reader:
  - 48 connections stuck in the header phase hold no pool slot, and the owner's `alive` still opens within 1 s.
  - A request in one segment is classified on the first read, before the cap.
  - At the 256 cap the slowest sender (fewest header bytes per second, random ties) is evicted.
  - With 1 000 connect-and-stall tricklers churning, the owner's `prove`, `alive` and page each answer within 1 s
    in at least 99 of 100 runs.
  - The 2 s header deadline.
  - After the second proven load, the first `taylor_app` cookie falls to the pool. After its request is in: an `alive` link open at 60 s, an SSE stream open at 60 s, a handler
  working 30 s not cut, while headers trickled in are cut at 10 s.
- (i) The boot-time unlink and the `until` timer for `app_pair_code.json`, against the real files.
- (j) Timed challenges:
  - a prove whose `c` is 10 s old is answered and one 16 s old is refused; `X-Taylor-Link` is refused at 6 s; `alive`
    is refused past 60 s;
  - `+5 s` is accepted and `+6 s` refused;
  - a `c` dated `+5 s` and used at once is still a replay at real time `+64 s`;
  - the seen sets never grow past the window;
  - a 6 s old header gets no cookie, and the app's cookie stays valid;
  - the log holds no `c`, `m`, header value or cookie.
- (k) The front reader under fast streamers:
  - more than 8 KB of unfinished headers is closed at once, and 8 KB − 1 is not;
  - at the cap with every waiter under 200 ms, the arriving one gets 503 and nobody is evicted;
  - 255 fast streamers and the owner's split request: the owner stays in at least 99 of 100 seeds.
  - **Documented limits (pinned, so no change makes them silently worse):**
    - Case C: the owner's second segment arrives 300 ms late under one stalled arrival per millisecond. The owner
      survives in about 16 of 100 (the verifier's harness 16/100; the app's model 15/100, pinned as its floor).
    - Case E: a young-connection flood (every waiter under 200 ms) answers the owner's split request 503. A whole
      request is still classified on the first read.
  - serve.py's tests must show the first-read classification for each owner client: the app's web view, its
    HttpURLConnection probe and `alive`, the paired Chrome page, and the runner.

### What the app does with it (built)

- Pairing step in his app's Setup: type the six words. The app sends its tag only after the server's tag checks out.
- Before every load, the app sends a fresh challenge. Only a correct proof counts as up. Anything else that answers
  (a 200 included) is "not proven".
- Not proven: nothing loads at all (FIX4 M2: there is no unproven view). His app shows its own screen: "pair this
  app" or "waiting for his serve.py to prove itself".
- After the load, the page is held to the proof (FIX4 M1):
  - Any main-frame request the app didn't start itself is refused with an empty 403 before a byte loads, and the app
    proves serve.py again and loads afresh. This covers his page's own `location.reload()` (main.js `takeBack()`
    and the others), a link and `location.href`.
  - Each media grant and each fact is re-proven first.
  - While the page is up, the app holds `alive` open and asks `prove` every 10 s. Anything else unloads the page.
- Service Workers are blocked in the app. His page registers none and must not start to.
- **No WebSocket in the page (FIX6 nit).** The page never opens a WebSocket: the app's `shouldInterceptRequest`
  can't see one, so FIX5 F3's dead-link refusal wouldn't cover it. Live updates stay on EventSource (`/api/stream`).
  The app's own tests check `app/js` and `index.html` for `WebSocket` (`RulesTest.pageOpensNoWebSocket`), and
  serve.py's tests should too.
- **`/` must never redirect (FIX5 N2).** The app treats a redirect of its proven load as a failure and never follows
  it: the page is unloaded for safety and retried with backoff. Test: `GET /` answers 200 with the page, never 3xx.
- **Recovery (FIX5 F1).** When serve.py restarts, the app reconnects by itself: 1 s, doubling, at most 30 s, as long as
  the page exists. Only the owner's Stop, Pause or a lock wait for the owner.
