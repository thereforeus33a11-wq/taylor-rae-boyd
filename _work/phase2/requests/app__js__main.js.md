# Request for app/js/main.js (Phase 2)

From: the Phase 2 Android build. Owner now: hands slice 1. Apply with `app__serve.py.md`.

## 1. The hook the Android app calls: `window.__taylor.native`

His page runs inside `app.taylor`'s web view (decision 14). The app calls into it with `evaluateJavascript` only through
this object; every call is a no-op if the object or the function is missing (`android/.../page/PageBridge.kt`).

```js
T.native = {
  // a bracketed fact for his facts / RIGHT NOW, exactly as given (Facts.kt); never shown as his speech
  fact(text) {},
  // the owner called him up; text is the call-up fact (with or without the look clause)
  calledUp(text) {},
  // the owner's words typed in the session window, as an owner message to his one mind
  ownerSays(text) {},
  // Stop came from outside the page (notification, tile, app, lock, pause): act exactly as the page's own Stop
  stopped(source) {},
  // the owner paused him (review FIX3 N2): quiet the mic and camera like a Stop, but show his paused face, not a
  // stopped drive; mediaEnded() must be true after it. If the page didn't answer and the app unloaded it, it stays
  // unloaded after the server unpauses, until the owner's own touch (Bring him back, Wake him, the long press)
  paused(source) {},
  // which of his windows holds the page now: 'app' | 'session' | 'none'
  window(which) {},
  // true only when every mic and camera MediaStreamTrack the page holds (or has held) has readyState 'ended';
  // the app asks this right after a Stop, and unloads the page unless the answer is true (review FIX2 5)
  mediaEnded() { return true; },
};
```

- `fact` and `calledUp` add the text to the same facts list the page uses for its other bracketed facts, deduplicated
  within 5 seconds. They never start a turn by themselves; `calledUp` counts as the owner turning to him, the same as
  the owner speaking (an owner-started turn for the hourly breaker).
- Accept only strings up to 300 characters that start with `[` and end with `]`; drop anything else.
- `ownerSays`: the same path as text the owner types in his page (KidGuard's `typed` check included).
- `stopped`: the same function as the page's Stop button, then no server call of its own (the app already told it),
  and **no call back to `window.TaylorAndroid.stop()`** (that would loop).
- The app checks every call's answer: each hook function must exist, so the wrapper returns `'ok'`.
- After any Stop (its own included) the app asks `mediaEnded()`, a question about real track state, not an echo. The
  page keeps a list of every track it got from `getUserMedia` and answers `true` only when all of them are `'ended'`.
  Without `true` within 200 ms, the app unloads the page (`about:blank`), so `stopped` must stop the tracks
  synchronously.
- `window`: layout only. In `'session'` the page uses its compact layout; nothing is added to his facts.
- **Reloads (FIX4 M1).** Inside his app, the page's own `location.reload()` (for example `takeBack()` when rehydrate
  throws) is refused and replaced by a fresh proven load the app starts itself. The page needs no change for this. It
  just must not depend on a reload keeping in-memory state, and it must never register a Service Worker (the app
  blocks them).
- **The page's own Stop reaches the app (review S19, FIX2 5).** The page's Stop button (and every other page-side Stop
  path) also calls `window.TaylorAndroid && window.TaylorAndroid.postMessage('stop')`, after its own stop.
  - `TaylorAndroid` is a web message listener the app offers only to its own origin. The app acts only on the exact
    `'stop'` from the top frame.
  - In Chrome it is absent, so the call is skipped.
- Tests (`tests/e2e`): the page's Stop posts `'stop'` once when a stub object is present, and nothing breaks when it is
  absent; `mediaEnded()` is false while Ears holds a live track and true after Stop; each function exists after boot; a non-bracketed or 301-character fact is dropped; `stopped`
  stops a running drive exactly like the Stop button; `ownerSays` reaches the mind as an owner message; no function
  makes a network call except through the existing paths.

## 2. The Real screen switch row and His apps list (4.1)

- Wherever slice 1 keeps the hands switch list in main.js, add `'realScreen'` (serve.py, main.js and self.js together).
- Row `#swRealScreen` in the "On your phone" sub-block, right after `#swHands`:
  `on: his hands can use the real screen, in the apps you tick` / `off: no real screen`. Disabled with Hands off.
- Under it, **His apps**: one row per app the owner added, a three-way choice Not his / Look only / His account,
  saved to `house.hands.apps` (`'not'` removes).
  - **Labels (review S23).** The row shows `house.hands.appLabels[pkg]`, or the package name when there's no label.
  - The page can't list installed apps. **Add an app** asks the owner to pick it in his app, which reads the phone's
    app list (`PackageManager`) and sends the package and label with `POST /api/native/apps`. When the house updates,
    the row appears with `'not'`.
  - Before pairing there's no channel: **Add an app** takes a typed package name, and the row shows the package
    until a label arrives.
  - Never-his packages (`app__serve.py.md` 2) can't be added; the server's 400 message is shown. Adding an app or stepping one up is
  a loosening (paired page only); stepping down always works at once.
- Tests: the row exists, follows the house, is disabled with Hands off; a step up from an unpaired page is refused
  with the existing loosening message; a step down applies at once.
