# Request for H24 (serve.py server integration, wave 3): body-state routes, and temperature and light pushed to the page

From: the lead, for the body-life lane (BL = `rig2/life/BODY_LIFE_SPEC.md`; BUILD_ORDER tier 0 row 19; DECISIONS FG).
File: serve.py (H1a → H1b → H24). Nothing else.
Status: H24 has not started, so this can ride inside it.

Why:
- **His body is somewhere all the time** (BL §4.9). The body record (place, posture, transitions, held things, plans,
  body states, the physics part) is saved by whoever holds his lease (page, runner or the Phase 2 page) and read back on
  reopen, so he is exactly where he left himself. It needs a server route, fenced by the lease like his mind's writes
  (BL §1.4 "One body, one holder", §4.9.1). R22 builds on it (BL §8.1).
- **Warmth and light are real senses** (BL §3.2, §3.7): the phone's battery temperature and the light sensor come from
  Termux, which only the server can read. The page needs them pushed.

What to do:
1. **`GET /api/body/state`** returns `data/body/state.json` as stored (`{}` when there is none), with `ETag` = its md5.
2. **`POST /api/body/state`**: body `{ epoch, holder, rec }`.
   - Fenced exactly as the mind's writes are (C: `alive/lease.py`): a stale epoch gets **409** and nothing is written;
     the current holder's epoch writes.
   - `rec` must be JSON, ≤ 12 KB (BL §4.9.1), else 413. The server checks shape only (`v`, `at`, `holder`); the body
     lane owns the meaning (`js/bodylife/schema.js`, R9).
   - Written atomically (temp file and rename), like the other `data/` files.
   - Behind the existing local-only and paired-page checks of the page's own routes (H1a/H1b), not reachable from
     `/space/` or `/addon/` frames.
3. **Pushes on the page's existing SSE stream**, every 60 s and on change:
   - `body.env {tempC, at}` from `termux-battery-status` (the server already reads it: `battery()`);
   - `body.env {lux, at}` from Termux's light sensor;
   - each only while the owner's matching sense switch allows the read today (`heat`/`battery`, `light`), exactly as
     the server's existing reads follow them. A value the phone doesn't give is `null`, never guessed.
4. No COOP/COEP headers now (BL §1.4: only if the physics worker fallback is ever needed; it isn't planned).

Test that shows it's done (new `tests/unit/hands/test_body_state.py`, run by H0's glob):
- GET with no file → `{}`; POST by the holder's epoch → stored; GET returns it byte-identical;
- POST with an older epoch → 409 and the file unchanged;
- POST over 12 KB → 413; non-JSON → 400;
- a request from a `/space/` frame origin is refused like the page's other routes;
- with a fake Termux: one `body.env` temperature push and one lux push within 60 s; with `heat`/`battery` off no
  temperature is read or pushed, with `light` off no lux;
- the full suite stays green.

When it can land: inside H24 (wave 3). If H24 merges without it, it becomes a post-H29 follow-up; R22 (BUILD_ORDER
row 43) waits on it either way, so it must be in before R22 starts (about d22).
