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
  // which of his windows holds the page now: 'app' | 'session' | 'none'
  window(which) {},
};
```

- `fact` and `calledUp` add the text to the same facts list the page uses for its other bracketed facts, deduplicated
  within 5 seconds. They never start a turn by themselves; `calledUp` counts as the owner turning to him, the same as
  the owner speaking (an owner-started turn for the hourly breaker).
- Accept only strings up to 300 characters that start with `[` and end with `]`; drop anything else.
- `ownerSays`: the same path as text the owner types in his page (KidGuard's `typed` check included).
- `stopped`: the same function as the page's Stop button, then no server call of its own (the app already told it).
- `window`: layout only. In `'session'` the page uses its compact layout; nothing is added to his facts.
- Tests (`tests/e2e`): each function exists after boot; a non-bracketed or 301-character fact is dropped; `stopped`
  stops a running drive exactly like the Stop button; `ownerSays` reaches the mind as an owner message; no function
  makes a network call except through the existing paths.

## 2. The Real screen switch row and His apps list (4.1)

- Wherever slice 1 keeps the hands switch list in main.js, add `'realScreen'` (serve.py, main.js and self.js together).
- Row `#swRealScreen` in the "On your phone" sub-block, right after `#swHands`:
  `on: his hands can use the real screen, in the apps you tick` / `off: no real screen`. Disabled with Hands off.
- Under it, **His apps**: one row per installed app the owner added (package and label), a three-way choice
  Not his / Look only / His account, saved to `house.hands.apps` (`'not'` removes). Adding an app or stepping one up is
  a loosening (paired page only); stepping down always works at once.
- Tests: the row exists, follows the house, is disabled with Hands off; a step up from an unpaired page is refused
  with the existing loosening message; a step down applies at once.
