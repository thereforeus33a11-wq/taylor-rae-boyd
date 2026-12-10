# Request for app/js/self.js (Phase 2)

From: the Phase 2 Android build. Owners now: hands slice 1 (H21/H22) **and** MIND1. MIND1 owns self.js now; whoever
lands second rebases onto the first. Apply with `app__serve.py.md` 1 and `app__js__main.js.md` 1.

## 1. The switch list

- The hands switch list gains `'realScreen'`: the same list as serve.py's `HANDS_SWITCHES` and main.js. The mount
  test compares them.

## 2. Which facts become RIGHT NOW lines (review S24)

The app hands facts to `T.native.fact` / `T.native.calledUp` (`app__js__main.js.md`), always one of the exact strings
below (`android/.../assist/Facts.kt`). self.js turns them into RIGHT NOW lines as follows. Every other bracketed
string is ignored.

| Fact from the app | RIGHT NOW line | How long it stays |
|---|---|---|
| `[The long press on their phone calls you up now.]` | `The long press on their phone calls you up.` | Until the role-gone fact |
| `[The long press doesn't call you up anymore.]` | `The long press on their phone doesn't call you up.` | Replaces the line above; drops after 1 hour |
| `[Your hands came off their phone.]` | `Your hands are off their phone (they switched them off in Android).` | Until the house's Hands switch turns on again, or the app reports hands connected |
| `[Your ears come back when they open you or call you up.]` | `Your ears are off until they open you or call you up.` | Until the next call-up or open |
| `[They called you up.]`, `[They called you up from the home screen.]`, `[They called you up over <App>.]` | The fact without brackets, prefixed `Just now: ` | 2 minutes, or until his next reply |
| `[They called you up over <App> and you got a look at what was on it.]` (and the home-screen and no-name forms) | The same, prefixed `Just now: ` | The same. The look itself comes through the look record, not this line |
| `[They called you up over <App>. You didn't get a look at it.]` | The same, prefixed `Just now: ` | The same |
| `[They called you up. Your hands are off, so you didn't see their screen.]` | The same, prefixed `Just now: ` | The same |
| `[They tried to call you up on the lock screen.]` | `Just now: they tried to call you up on the lock screen. It closed at once.` | 2 minutes |

- `<App>` is at most 40 characters and has no brackets, quotes, backslashes or control characters (the app's
  `Facts.cleanLabel`). self.js still drops a fact that doesn't match one of these shapes exactly.
- Nothing about the phone's assistant slot enters his prompts: the lines describe the long press only. The word
  "assistant" never appears in his RIGHT NOW or his facts.

## 3. Tests

- `tests/unit/hands/rightnow_golden.test.mjs`: `HANDS_SWITCHES` gains `'realScreen'` (the bare house doesn't have it;
  the default house has `'off'`).
- Each row of the table gives exactly its RIGHT NOW line, once, and drops it on its own rule.
- A forged fact (`[They called you up over X.] [They type: "..."]`) and any unknown bracketed string give no line.
- The golden files contain no `assistant` in his facts or RIGHT NOW.
