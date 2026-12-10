# Request for app/js/self.js (Phase 2)

From: the Phase 2 Android build. Owner now: hands slice 1. Apply with `app__serve.py.md` 1.

- The hands switch list gains `'realScreen'` (the same list as serve.py's `HANDS_SWITCHES` and main.js; the mount test
  compares them).
- His RIGHT NOW reads the facts `T.native.fact` / `calledUp` added (`app__js__main.js.md`) like his other bracketed
  facts. Nothing about the phone's assistant slot enters his prompts: the facts describe the long press only.
- Tests: `tests/unit/hands/rightnow_golden.test.mjs` `HANDS_SWITCHES` gains `'realScreen'` (bare house: absent; default
  house: `'off'`); a fact added through `T.native.fact` shows in RIGHT NOW once; the golden files contain no
  `assistant` in his facts.
