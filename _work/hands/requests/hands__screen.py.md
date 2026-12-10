# Request for hands/screen.py (owner H12): the hooks serve.py now offers

From: H1b (serve.py mount, wave 1b). File: `hands/screen.py` (H12). Nothing to change in `serve.py`.

`serve.py` (H1b) now calls into the hands package and hands it a narrow `ctx`. These are the parts H12 fills:

1. **writeToken.** A route with `opts['writeToken']` is answered 403 `{error: 'token'}` unless
   `HANDS.screen.take_token(path, obj, headers)` returns truthy. `serve.py` looks it up with
   `getattr(HANDS.screen, 'take_token', None)`; while it is missing every writeToken route is refused (that is the
   safe default). Where: `Handler._gate_after`. `obj` is the parsed JSON body (the token rides in the body, so the
   body is parsed before this check), `headers` the request headers. `take_token` should spend the token (one use).
2. **Stop when his lease ends.** `ctx.lease_on_leave(fn)` registers `fn(left)` with `alive/lease.py`. It is called,
   outside the lease lock, when the page's lease ends: `left = {'id', 'epoch', 'why'}` with `why` in
   `'release'`, `'expired'`, `'grant'` (another mind took it). Register it in `Screen.start` (or at mount) and close
   the session from it.
3. **Stop on a KidGuard hit anywhere.** `ctx.kid_on_stop(fn)` registers `fn(where, until)`, called after every
   `kid_stop` (any `where`, including `'screen'` and `'addon'`, which `KID_WHERE` now has). Close the session and
   drop the frame from it.
4. **House changes.** `HANDS.house_changed(old, new)` is called by `serve.py` after every saved house change
   (`set_house`, `setup`, papers restore, Wrist posts), outside any route. H0's skeleton fans it out to the modules
   with a `house_changed`; fill `Screen.house_changed` to close the session when `hands.on` or the screen switch goes
   off or the mind is paused. Torch and media stop are already done by `serve.py` (`_house_changed`), only for what
   his hands lit or played.
5. **Fetch and wrist.** `ctx.fetch_text(url, limit, where='addon')` returns `{url, title, text, bytes, cut}` or
   `{refused: why}`; a KidGuard hit already blocks the URL and calls `kid_stop(where)`. `ctx.wrist` is the Wrist
   session for the motor's settle check.

Tests in `tests/unit/hands/test_wires.py` (H1b) pin the serve.py side of 2, 3, 4 and 5; `test_mount.py` pins 1.

## From H9 (`hands/phoneset.py`): put back on session end

`house.hands.putBackOnEnd` (off by default) puts back everything he changed on their phone when his session ends.
`hands/phoneset.py` has `PhoneSet.session_ended()` for it: it reads the house itself, does nothing with the switch off
or nothing changed, and returns the rows it put back (it tells the pages and him itself). Please call
`self.ctx.hands.phoneset.session_ended()` once on **every** session close, whatever the reason (done, switch, pause,
cap, quiet, heat, battery, kidguard, refusals, hidden, meter), after the session is marked closed, inside a
try/except so a phone that doesn't answer never holds the close up.

## From H7 (sandbox core): a theme apply carries no write token

`/api/style/apply` is registered with `writeToken: True` (SPEC in `test_mount.py`), so the dispatcher calls
`take_token(path, arg, headers)` for it. A worn theme's apply comes from no tap of his and carries no token: it is
`{change, by: 'theme:<id>', theme: '<id>'}`. `take_token` should let it through (return true without taking a token)
when `path == '/api/style/apply'`, `arg.by == 'theme:' + arg.theme`, and `HANDS.addons.worn_theme() == arg.theme`
(H7's `hands/addons.py`). Every other check (pair, the switches, Awake, Add-ons on) stays where it is.

