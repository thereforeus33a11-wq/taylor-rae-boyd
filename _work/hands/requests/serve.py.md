# Request for serve.py (owners H1a → H1b → H24): wire the meter's call kind and the owner check

From: H5 (the meter in `alive/spend.py`, wave 1b). File: `serve.py`. Needed by H5's meter; whichever of H1a, H1b or
H24 holds `serve.py` next can apply it (H24 at the latest: its row keeps the lane and ceiling tests).

## 1. `Handler._proxy`: tell the meter what kind of call it is

Where: `Handler._proxy`, the line `gate = ALIVE.spend.gate(host, self.headers, house)`.

What: pass the call's kind:
```
gate = ALIVE.spend.gate(host, self.headers, house,
                        kind={'/api/chat': 'chat', '/api/speech': 'speech', '/api/transcribe': 'transcribe'}[path])
```

Why: `Spend.gate(host, headers, house=None, kind=None)` now runs for page and runner calls alike and stops his own
lane past its ceilings (429 `{error: 'meter', lane, why, until}`). The meter stops brain calls only; `kind='speech'` and
`kind='transcribe'` are counted in their lane but never stopped. Without the kind, `gate` reads `None` as a brain call,
so while his lane is over a ceiling the voice of a turn the owner's lane let through (`/api/speech` carries no
`X-Taylor-Input`) and the owner's own words through the ears (`/api/transcribe`) would get the 429 too. Brain calls
are already told apart at settle time (`settle` counts a call, `settle_speech` and `settle_transcribe` don't), so the
calls-an-hour count is right without this; only the refusal needs the kind.

Test (for whoever applies it, in `tests/unit/alive/test_spend.py`, which H5 → H24 own): with
`house.hands.spendPerHourCents` at 0 (his lane stopped), `POST /api/speech` and `POST /api/transcribe` through the
proxy reach the fake brain, and `POST /api/chat` with no id gets the 429.

## 2. `_alive_init`: give the alive modules `owner_ok`

Where: `_alive_init`, the `SimpleNamespace(...)` it builds.

What: add `owner_ok=owner_ok` once H1a writes `owner_ok(h)`.

Why: `GET /api/meter` (`alive/spend.py ROUTES`, opts `{'pair': True}`) answers only the paired owner. `Spend.r_meter`
calls `api.owner_ok(h)` itself and answers 403 `{error: 'pair'}` while `api` has no `owner_ok`, so until this lands the
meter view is closed to everyone (fail closed). The `pair` opt in the one gate (H1b, RECONCILE §2 "route opts") checks
it again before the call; both together are fine.

## 3. Nothing else

- `_settle`, `_stream` and the glance's `ALIVE.spend.settle('page', ...)` need no change: `settle` reads the lane `gate`
  gave the same request (a thread-local in `Spend`), and a settle with no gate before it (the glance) is his lane.
- The `/api/meter` prefix in `FENCED_PREFIXES` is already in H1a's and H1b's rows.

## 4. Added by H5's fix round 1 (for H24, which holds `serve.py` and `test_spend.py` last)

- **Item 1 is still open until H1a, H1b or H24 applies it, and H24 should add its test.** Until then, `/api/speech` and
  `/api/transcribe` through `_proxy` call `gate` with no kind, which counts as a brain call: while his lane is over a
  ceiling, the voice of an owner-lane turn and the owner's own words through the ears get the meter's 429. (Until H20
  and H23 land, every owner turn on the page is his lane anyway; nothing installs before H29.) H20 and H24 must apply
  the requests; H24 adds the speech/transcribe case described under item 1 to `tests/unit/alive/test_spend.py`.
- **An owner id's use is spent in `gate`, before the upstream call.** A 502 or other upstream error still uses up one of
  its 3 calls. Minor. If H24 wants it exact: after a failed upstream call in `_proxy` (no settle), give the use back
  with a small `Spend` method (`unuse(input_id)`, owned by H24 with `spend.py`), and test that a 502 leaves the id 3 calls.

## Status from H1b (wave 1b)

- Item 2 (`owner_ok` in `_alive_init`) was already in by H1a; H1b keeps it and gives the hands ctx the same `owner_ok`.
- Item 1 (`kind=` on `ALIVE.spend.gate` in `Handler._proxy`) is NOT applied by H1b: H1b's lane has the pre-H5
  `alive/spend.py`, whose `gate` takes no `kind`, so the call would raise `TypeError` on every brain call. It is left for
  H24 (or the lead right after the H5 merge), with H5's test from item 1.

## From H9 (`hands/phoneset.py`, `hands/patterns.py`): what the hands ctx must carry

`hands/phoneset.py` reads these from the hands ctx (H1b's `_hands_init`), and nothing else:
`load_house()` (or `house()`), `safety_on(house, key)`, `quiet_now()`, `now_ms()`, `dp(*parts)` (or `data(*parts)`),
`diary(obj)`, `broadcast(event, data)`, `add_events(evs)`, `termux_env()` (the built-from-scratch phone environment;
without it the module uses `PATH` alone), and `hands.style` (for `shelf_get`, optional). Its routes:
`GET /api/phoneset` (pair), `POST /api/phoneset/set` (pair, switches `['hands']`, awake, writeToken, max 64 KB),
`POST /api/phoneset/owner` (pair, max 28 MB; the 20 MB check on the decoded file answers 400 with a plain line, so
only a body over 28 MB meets the 413). `/api/phoneset/owner` is in `FENCE_EXEMPT` already.

When the mount is in, `tests/unit/hands/test_phoneset.py` runs on `HANDS.phoneset` instead of its own ctx: nothing to
change there. Forget and papers: `data/phone/` (originals, the rendered files, his log) stays out of both, like
`data/owner/` (the owner's own pictures are not his history).

---

## From H6 (style core): serve his fonts with their type

Where: `Handler.extensions_map` (class body). What: add `'.woff2': 'font/woff2'`. Why: his fonts in `vendor/fonts/`
are fetched by `FontFace` on the app page and by `@font-face` in his frames (`space/fonts.css`, CORS through
`CROSS_READ`). Today the type comes from Python's `mimetypes`, which knows `.woff2` here but reads the phone's own
tables on Termux; naming it keeps it the same everywhere. Who: H24 (or whoever holds `serve.py`). Test: a GET of
`/vendor/fonts/lora.woff2` answers 200 `font/woff2` with CORP `cross-origin` (a line in `test_headers.py` or H24's
tests).
