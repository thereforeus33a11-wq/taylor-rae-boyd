# Request for tests/unit/hands/test_mount.py (owner H1b, done; lead applies it with the H9 merge)

From: H9 (`hands/phoneset.py`), fix round 1. File: `tests/unit/hands/test_mount.py`, `SPEC` and `Gate.setUp`.

## Why

`Gate.setUp` mounts its probe only on the SPEC routes no package has registered. H9 registers
`POST /api/phoneset/set` and `POST /api/phoneset/owner`, so with H9 merged those two answer with H9's own replies
instead of `{'probe': path}`, and three tests fail:

- `test_a_write_needs_the_token_his_tap_carries` and `test_his_mind_paused_stops_every_awake_route_in_the_same_request`:
  `/api/phoneset/set` answers `{refused, fact: phone_refused}` (his set with no body is out of range);
- `test_a_stale_tab_is_fenced_under_every_prefix_but_stop_always_works`: `/api/phoneset/owner` answers 400
  `op is originals, putback or putbackAll`.

`tests/run.sh` runs with `set -e`, so this also stops `tests/unit/hands/run.sh` before `test_pair`, `test_patterns`,
`test_phoneset`, `test_skeleton` and `test_wires`. Every later package that registers a SPEC route (H12 screen, H6
style, H7/H19 add-ons) hits the same thing, so the fix belongs in the test, not in each package.

## What

1. `Gate.setUp`: put the probe on **every** SPEC route. Where a package registered the route, keep the registered
   opts (so the gate under test is the real one) and check they carry at least SPEC's gate, as the module docstring
   already says ("a route that is registered must carry at least SPEC's pair, switches, awake and pageMind (and Stop
   none of them)"; nothing checked it until now).
2. `SPEC`: add `('GET', '/api/phoneset', {'pair': True})`. H9 registers it (the phone page and the owner's Settings read
   the rows, what he set last, which originals are kept, the limits and `putBackOnEnd`); it is not in the plan's §3.2
   route table. Paired only, no switches, so the Settings card reads while Hands is off.

The diff (checked: the patched file passes in the H9 lane, 17 tests OK, 1 skipped, and on a copy of W without H9,
17 OK, 1 skipped):

```diff
@@ SPEC
     ('POST', '/api/addons/fetch', {'pair': True, 'switches': ['hands', 'addons'], 'awake': True, 'safetyOff': 'addons'}),
+    ('GET', '/api/phoneset', {'pair': True}),
     ('POST', '/api/phoneset/set', {'pair': True, 'switches': ['hands'], 'awake': True, 'writeToken': True}),
@@ after SW
 SW = ('hands', 'screen', 'style', 'addons')
+GATE = ('pair', 'switches', 'awake', 'pageMind', 'writeToken', 'safetyOff', 'max')
@@ Gate.setUp
         for method, path, opts in SPEC:
-            if (method, path) not in self.H.routes:
-                self.H.routes[(method, path)] = (self._probe(path), dict(opts))
+            have = self.H.routes.get((method, path))
+            if have is None:
+                self.H.routes[(method, path)] = (self._probe(path), dict(opts))
+                continue
+            # registered by its package: it carries at least SPEC's gate (Stop none of it), and the probe takes the
+            # package's place with the registered opts, so the gate is what answers here, never the route itself
+            got = have[1]
+            for k in GATE:
+                if opts.get(k):
+                    self.assertEqual(got.get(k), opts[k], (path, k))
+            if not opts:
+                self.assertEqual([k for k in GATE if got.get(k)], [], path)
+            self.H.routes[(method, path)] = (self._probe(path), dict(got))
```

A patched copy of the whole file is at `HB/lanes/H9/live2/mountcheck/test_mount_patched.py` (its `ROOT` line points
at the lane; keep the original `ROOT` line).

Each test loads its own `serve.py` module (`kit.AliveCase.setUp`), so swapping the route's function in `setUp` does
not leak into another test.

## H7 (sandbox core) needs the same patch

H7 registers `GET /api/addons`, `GET /api/addons/source` and `POST /api/addons/owner` in `hands/addons.py`, all with
`{'pair': True}`. With the file as it stands, three tests fail in the H7 lane for the same reason as above (the probe
is skipped for a route a package has already registered): the stale-tab fence, the paused awake routes and the
unpaired 403/GET probe. With the patch above (copied with `ROOT` set to the H7 lane), `test_mount` runs 17 tests, OK
(skipped=1), in the H7 lane. Nothing more is needed for H7.
