# Request for app/js/safety.js (Phase 2)

From: the Phase 2 Android build. Owner now: hands slice 1. Apply with `app__serve.py.md` 3.

- `apps` (App allowlist) moves from reserved to `exists: true` in place, as `addons` did, with
  `hint: 'his hands use only the apps you tick; the long press keeps only their screens'`.
- New item after it: `{ key: 'settingsLook', label: 'Settings and home screen look-only', exists: true,
  hint: 'he can look at Settings and your home screen, never change them' }`.
- `SAFETY_KEYS` gains `'apps'` and `'settingsLook'`, in the same order as serve.py's `SAFETY_ITEMS`.
- Tests: the unit test that compares the js and py lists passes with both; a house with `safety.apps: 'off'` reads
  off; missing reads on; the master off suspends both.
