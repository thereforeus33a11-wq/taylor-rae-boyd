# Request for H7, H12, H14, H19 and H28: how to call KidGuard's page check (H11)

From: H11 fix round 1 (the verifier's should-fix items). Files: the callers' own; `js/kidguard.js` and
`hands/kidguard.py` are done and need no change for this.

- **The clock (H7, H14, H28; `kidPage(text, now, minor)`):** `now` is ms or a Date. Since fix round 1, `null`,
  `undefined` or a value that is not a real date reads the phone's clock now, so the year markers never go quiet.
  Pass the house clock you already use when you have one; leave it out otherwise. The server side does the same:
  `page(text, None)` or a bad `now` reads `ctx.now_ms()`.
- **The order (H12; typed text and record writes):** `kept_line(text, flagged)` reads only the sexual half, so a line
  with a marker alone is kept while a flag is held. Keep the order: `kept_line` first, then `page()` on the same
  text; `page()` is what catches a marker with a term, and a marker alone there is a new flag.
- **The ctx (H12, H19):** `KidGuard.page()` needs `now_ms` and `minor_here` in the hands ctx (request in
  `HB/requests/serve.py.md`, section "the hands ctx names hands/kidguard.py reads"). Call it only once the mount
  carries them.
- **Speed (H19; add-on fetch answers):** `page()` over 2 MB (`FETCH_TEXT_MAX`) takes about 2 s in Python on this
  machine and several times that on the phone. Run it off the request thread (the fetch answer waits for it; nothing
  is handed on before it answers), or lower `FETCH_TEXT_MAX`. Never check only a first slice: the rule is the whole
  text (PLAN_CHANGES M4).
