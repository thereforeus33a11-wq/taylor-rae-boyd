# Request for tests/unit/life/test_server.py (owner H1a, done; lead): send the page headers on prefixed fenced paths

From: H1b (serve.py, wave 1b). File: `tests/unit/life/test_server.py`, function `Srv.req`.

## What

`Srv.req` adds `X-Taylor-Identity` and `X-Taylor-Build` only when the path is in the exact `FENCED` tuple
(`path.split('?', 1)[0] in FENCED`). Make it also add them for paths under the hands prefixes, by the same rule
`serve.py` uses, e.g.:

```
FENCED_PREFIXES = ('/api/screen', '/api/style', '/api/addons', '/api/phoneset', '/api/meter')
FENCE_EXEMPT = ('/api/screen/close', '/api/style/owner', '/api/addons/owner', '/api/phoneset/owner')
def fenced(p):
    return p in FENCED or (p not in FENCE_EXEMPT and any(p == x or p.startswith(x + '/') for x in FENCED_PREFIXES))
```

(or import `fence_prefixed` from the loaded `serve` module).

## Why

`serve.py` (H1b, RECONCILE §2) now stale-fences every POST under `FENCED_PREFIXES`. H5's
`POST /api/meter/owner-input` tests (`tests/unit/alive/test_spend.py TestMeterRoutes`) post through `kit.post` →
`Srv.req` with no identity or build header, so once H1b and H5 are both in `W` those posts get 409 `stale`. In H1b's
lane there are no prefixed routes yet besides H1b's own test probes (which send the headers themselves), so nothing
fails today. Needed before or with the H5 merge, whichever lands second.
