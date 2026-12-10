#!/usr/bin/env python3
"""The hands mount (H1b): one route lookup (alive/ first, then hands/) and one gate in serve.py, in RECONCILE's order
(local -> max -> stale fence -> lease -> pair -> switches -> awake -> pageMind -> writeToken -> safetyOff -> call);
the fences by prefix with Stop and the owner's routes exempt; every alive route fenced exactly as before; the three
fence lists the same in serve.py, the harness and (once H2 writes them) js/store.js; the build id the same in serve.py
and js/config.js; and the hands' ctx with nothing that reaches the key.

The plan's routes (section 3.2, RECONCILE section 2) belong to later packages. Each one a package has not registered
yet is mounted here as a probe with the opts in SPEC, so the gate is tested today; a route that is registered must
carry at least SPEC's pair, switches, awake and pageMind (and Stop none of them).

    python3 -B tests/unit/hands/test_mount.py
"""
import ast
import http.client
import json
import os
import re
import socket
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/lanes/H9/app'
sys.path.insert(0, os.path.join(ROOT, 'tests', 'unit', 'alive'))
sys.path.insert(0, ROOT)
import kit  # noqa: E402
TS = kit.TS

setUpModule, tearDownModule = kit.setUpModule, kit.tearDownModule

STEP = {'pair': True, 'switches': ['hands', 'screen'], 'awake': True, 'pageMind': True}
SPEC = [
    ('GET', '/api/screen/state', {'pair': True}),
    ('POST', '/api/screen/open', STEP),
    ('POST', '/api/screen/host/look', STEP),
    ('POST', '/api/screen/act', STEP),
    ('POST', '/api/screen/host/result', STEP),
    ('POST', '/api/screen/close', {}),
    ('GET', '/api/style', {'pair': True}),
    ('POST', '/api/style/apply', {'pair': True, 'switches': ['hands', 'style'], 'awake': True, 'writeToken': True}),
    ('POST', '/api/style/owner', {'pair': True}),
    ('GET', '/api/addons', {'pair': True}),
    ('GET', '/api/addons/source', {'pair': True}),
    ('POST', '/api/addons/save', {'pair': True, 'switches': ['hands', 'addons'], 'awake': True, 'writeToken': True}),
    ('POST', '/api/addons/putup', {'pair': True, 'switches': ['hands', 'addons'], 'awake': True, 'writeToken': True}),
    ('POST', '/api/addons/owner', {'pair': True}),
    ('POST', '/api/addons/fetch', {'pair': True, 'switches': ['hands', 'addons'], 'awake': True, 'safetyOff': 'addons'}),
    ('GET', '/api/phoneset', {'pair': True}),
    ('POST', '/api/phoneset/set', {'pair': True, 'switches': ['hands'], 'awake': True, 'writeToken': True}),
    ('POST', '/api/phoneset/owner', {'pair': True, 'max': 28 * 1024 * 1024}),
]
SLICE2 = ('/api/screen/frames', '/api/screen/audio', '/api/screen/wheel')
SW = ('hands', 'screen', 'style', 'addons')
GATE = ('pair', 'switches', 'awake', 'pageMind', 'writeToken', 'safetyOff', 'max')


def read(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        return f.read()


def js_list(src, name):
    """The string items of `export const NAME = [...]` (a `...OTHER` spread is expanded from the same file)."""
    m = re.search(r'(?:export\s+)?const\s+%s\s*=\s*\[(.*?)\];' % re.escape(name), src, re.S)
    if not m:
        return None
    out = []
    for part in re.findall(r"\.\.\.([A-Za-z_]+)|'([^']*)'", m.group(1)):
        if part[0]:
            out += js_list(src, part[0])
        else:
            out.append(part[1])
    return out


class Gate(kit.AliveCase):
    """serve.py in this process, the plan's routes mounted as probes where no package has registered them yet."""

    def setUp(self):
        super().setUp()
        self.H = self.mod.HANDS
        self.calls = []
        for method, path, opts in SPEC:
            have = self.H.routes.get((method, path))
            if have is None:
                self.H.routes[(method, path)] = (self._probe(path), dict(opts))
                continue
            # registered by its package: it carries at least SPEC's gate (Stop none of it), and the probe takes the
            # package's place with the registered opts, so the gate is what answers here, never the route itself
            got = have[1]
            for k in GATE:
                if opts.get(k):
                    self.assertEqual(got.get(k), opts[k], (path, k))
            if not opts:
                self.assertEqual([k for k in GATE if got.get(k)], [], path)
            self.H.routes[(method, path)] = (self._probe(path), dict(got))
        self.s = self.start()
        self.s.pair()

    def _probe(self, path):
        def fn(h, arg):
            self.calls.append(path)
            return 200, {'probe': path}
        return fn

    def fresh(self, epoch=None, **more):
        """A tab running this build and the identity on record (main.js sends both on every fenced POST)."""
        h = {'X-Taylor-Identity': self.s.recorded_sha(), 'X-Taylor-Build': self.mod.BUILD_ID}
        if epoch is not None:
            h['X-Taylor-Mind'] = str(epoch)
        h.update(more)
        return h

    def on(self, *names):
        self.house({'switches': {k: 'on' for k in names}})

    def post(self, path, body=None, headers=None, owner=True):
        return self.s.req('POST', path, {} if body is None else body, headers=headers, owner=owner)

    def page(self, visible=True):
        st, b = self.A.lease.claim('page', 'page-1', visible)
        self.assertEqual(st, 200, b)
        return b['epoch']


class TestGate(Gate):
    def test_each_switch_off_answers_423_with_its_name(self):
        for method, path, opts in SPEC:
            sws = opts.get('switches')
            if not sws or method != 'POST':
                continue
            st, _, b, _ = self.post(path, headers=self.fresh())
            self.assertEqual((st, b), (423, {'error': 'off', 'switch': 'hands'}), path)
        self.on('hands')
        for method, path, opts in SPEC:
            sws = [k for k in opts.get('switches') or [] if k != 'hands']
            if sws and method == 'POST':
                st, _, b, _ = self.post(path, headers=self.fresh())
                self.assertEqual((st, b), (423, {'error': 'off', 'switch': sws[0]}), path)
        self.assertEqual(self.calls, [])
        # Hands back off: everything under it is off again at once, whatever else is on
        self.on(*SW)
        self.house({'switches': {'hands': 'off'}})
        for path in ('/api/style/apply', '/api/addons/save', '/api/phoneset/set', '/api/screen/open'):
            self.assertEqual(self.post(path, headers=self.fresh())[2], {'error': 'off', 'switch': 'hands'}, path)

    def test_without_the_pairing_every_owner_route_is_403(self):
        self.on(*SW)
        for method, path, opts in SPEC:
            if not opts.get('pair'):
                continue
            if method == 'GET':
                st, _, b, _ = self.s.req('GET', path, owner=False)
            else:
                st, _, b, _ = self.post(path, headers=self.fresh(), owner=False)
            self.assertEqual((st, b), (403, {'error': 'pair'}), path)
        # a forged cookie is no better than none
        bad = {'Cookie': 'taylor_owner=' + '0' * 64}
        self.assertEqual(self.s.req('GET', '/api/style', headers=bad, owner=False)[0], 403)
        self.assertEqual(self.post('/api/style/owner', headers=self.fresh(**bad), owner=False)[0], 403)
        self.assertEqual(self.calls, [])
        # and Stop his screen needs nothing: toward safe is open to every page
        self.assertEqual(self.post('/api/screen/close', headers=self.fresh(), owner=False)[0:3:2], (200, {'probe': '/api/screen/close'}))
        # with the pairing, the GETs go through
        for method, path, opts in SPEC:
            if method == 'GET':
                self.assertEqual(self.s.req('GET', path)[0:3:2], (200, {'probe': path}), path)

    def test_slice2_routes_are_not_here(self):
        self.on(*SW)
        for path in SLICE2:
            self.assertEqual(self.s.req('GET', path)[0], 404, path)
            self.assertEqual(self.post(path, headers=self.fresh())[0], 404, path)

    def test_his_mind_paused_stops_every_awake_route_in_the_same_request(self):
        self.on(*SW)
        self.house({'safety': {'addons': 'off'}})
        self.A.lease.boot()
        e = self.page()
        self.mod.HANDS.screen.take_token = lambda path, obj, headers: True
        awake = [(p, o) for m, p, o in SPEC if o.get('awake')]
        self.assertEqual(len(awake), 9)
        for path, _ in awake:
            st, _, b, _ = self.post(path, headers=self.fresh(e))
            self.assertEqual((st, b), (200, {'probe': path}), path)
        self.calls.clear()
        self.house({'switches': {'mind': 'paused'}})
        for path, _ in awake:
            st, _, b, _ = self.post(path, headers=self.fresh(e))
            self.assertEqual((st, b), (423, {'error': 'paused'}), path)
        # the owner's routes and Stop go on while he's paused
        for path in ('/api/screen/close', '/api/style/owner', '/api/addons/owner', '/api/phoneset/owner'):
            self.assertEqual(self.post(path, headers=self.fresh(e))[0], 200, path)
        self.assertEqual(self.calls, ['/api/screen/close', '/api/style/owner', '/api/addons/owner', '/api/phoneset/owner'])
        # awake again, but stepped away (the fixed line): 451, before anything else of his runs
        self.house({'switches': {'mind': 'awake'}})
        until = self.mod.kid_stop('screen')
        st, _, b, _ = self.post('/api/screen/act', headers=self.fresh(e))
        self.assertEqual((st, b), (451, {'error': 'stepped away', 'kid': True, 'until': until}))

    def test_his_phone_opens_only_from_the_page_in_front(self):
        self.on('hands', 'screen')
        refused = {'refused': True, 'fact': {'key': 'cant_start', 'fills': {'why': 'background'}}}
        # nobody holds him: no page mind
        self.assertEqual(self.post('/api/screen/open', headers=self.fresh())[0:3:2], (200, refused))
        # a page that holds him but is hidden
        e = self.page(visible=False)
        self.assertEqual(self.post('/api/screen/open', headers=self.fresh(e))[0:3:2], (200, refused))
        for path in ('/api/screen/act', '/api/screen/host/look', '/api/screen/host/result'):
            st, _, b, _ = self.post(path, headers=self.fresh(e))
            self.assertEqual((st, b.get('error')), (409, 'lease'), path)
        # in front
        e = self.page(visible=True)
        for path in ('/api/screen/open', '/api/screen/act', '/api/screen/host/look', '/api/screen/host/result'):
            self.assertEqual(self.post(path, headers=self.fresh(e))[0:3:2], (200, {'probe': path}), path)
        # the runner holds him: it can never open his phone (no cookie, and its kind is runner)
        self.assertEqual(self.A.lease.release(e)[0], 200)
        r = self.claim('runner')
        self.assertEqual(self.post('/api/screen/open', headers=self.fresh(r))[0:3:2], (200, refused))
        self.assertEqual(self.post('/api/screen/open', headers=self.fresh(r), owner=False)[0:3:2], (403, {'error': 'pair'}))

    def test_a_write_needs_the_token_his_tap_carries(self):
        self.on(*SW)
        writes = [p for m, p, o in SPEC if o.get('writeToken')]
        self.assertEqual(writes, ['/api/style/apply', '/api/addons/save', '/api/addons/putup', '/api/phoneset/set'])
        # no token taker yet (H12 writes it): refused, never let through
        if not hasattr(self.H.screen, 'take_token'):
            for path in writes:
                self.assertEqual(self.post(path, {'token': 'x'}, headers=self.fresh())[0:3:2], (403, {'error': 'token'}), path)
        seen = []

        def take(path, obj, headers):
            seen.append((path, obj.get('token')))
            return obj.get('token') == 't-good'
        self.H.screen.take_token = take
        for path in writes:
            self.assertEqual(self.post(path, {'token': 't-bad'}, headers=self.fresh())[0:3:2], (403, {'error': 'token'}), path)
            self.assertEqual(self.post(path, {'token': 't-good'}, headers=self.fresh())[0:3:2], (200, {'probe': path}), path)
        self.assertEqual(len(seen), 8)
        # a body that isn't an object never reaches the taker
        self.assertEqual(self.post('/api/style/apply', [1], headers=self.fresh())[0], 400)
        self.assertEqual(len(seen), 8)

    def test_an_add_on_fetch_only_with_the_safety_item_off(self):
        self.on(*SW)
        st, _, b, _ = self.post('/api/addons/fetch', {'url': 'https://example.com/'}, headers=self.fresh())
        self.assertEqual((st, b), (423, {'error': 'safety', 'item': 'addons'}))
        self.house({'safety': {'addons': 'off'}})
        self.assertEqual(self.post('/api/addons/fetch', {}, headers=self.fresh())[0], 200)
        # the master off counts as the item off
        self.house({'safety': {'addons': 'on'}})
        self.house({'switches': {'safety': 'off'}})
        self.assertEqual(self.post('/api/addons/fetch', {}, headers=self.fresh())[0], 200)

    def test_a_route_size_is_checked_before_the_body_is_read(self):
        sock = socket.create_connection(('127.0.0.1', self.s.port), timeout=10)
        head = ('POST /api/phoneset/owner HTTP/1.1\r\nHost: 127.0.0.1:%d\r\nContent-Type: application/json\r\n'
                'Content-Length: %d\r\nCookie: %s\r\n\r\n' % (self.s.port, 28 * 1024 * 1024 + 1, self.s.cookie))
        sock.sendall(head.encode())
        data = b''
        while b'\r\n\r\n' not in data:
            chunk = sock.recv(4096)
            if not chunk:
                break
            data += chunk
        sock.close()
        self.assertTrue(data.startswith(b'HTTP/1.0 413') or data.startswith(b'HTTP/1.1 413'), data[:40])
        self.assertEqual(self.calls, [])
        # under the size it goes on (the other checks pass for the owner's own route)
        self.assertEqual(self.post('/api/phoneset/owner', {'op': 'originals'}, headers=self.fresh())[0], 200)


class TestFences(Gate):
    def test_a_stale_tab_is_fenced_under_every_prefix_but_stop_always_works(self):
        self.on(*SW)
        self.mod.HANDS.screen.take_token = lambda path, obj, headers: True
        stale = self.fresh(**{'X-Taylor-Build': 'alive2-z'})
        for path in ('/api/screen/host/look', '/api/screen/act', '/api/addons/save', '/api/style/apply',
                     '/api/phoneset/set', '/api/addons/fetch', '/api/screen/open', '/api/screen/host/result'):
            st, _, b, _ = self.post(path, headers=stale)
            self.assertEqual((st, b.get('stale')), (409, True), path)
        old_id = self.fresh(**{'X-Taylor-Identity': '0' * 64})
        self.assertEqual(self.post('/api/style/apply', headers=old_id)[0:3:2][0], 409)
        self.assertEqual(self.calls, [])
        # Stop his screen and the owner's own routes from the same stale tab still go through
        for path in ('/api/screen/close', '/api/style/owner', '/api/addons/owner', '/api/phoneset/owner'):
            self.assertEqual(self.post(path, headers=stale)[0:3:2], (200, {'probe': path}), path)
        # a path that only looks like a prefix is not fenced: no stale answer, just an unknown route
        for path in ('/api/stylex', '/api/screenshot', '/api/addonsx/save', '/api/phone/clipx'):
            self.assertEqual(self.post(path, headers=stale)[0:3:2], (404, {'error': 'unknown route'}), path)

    def test_the_lease_fences_every_prefix_but_not_stop(self):
        self.on(*SW)
        e = self.page()
        self.mod.HANDS.screen.take_token = lambda path, obj, headers: True
        for path in ('/api/style/apply', '/api/addons/save', '/api/phoneset/set', '/api/screen/act'):
            st, _, b, _ = self.post(path, headers=self.fresh(e - 1))
            self.assertEqual((st, b.get('error')), (409, 'lease'), path)
            st, _, b, _ = self.post(path, headers=self.fresh())         # no epoch while a page holds him
            self.assertEqual((st, b.get('error')), (409, 'lease'), path)
        for path in ('/api/screen/close', '/api/style/owner'):
            self.assertEqual(self.post(path, headers=self.fresh(e - 1))[0], 200, path)
        self.assertEqual(self.calls, ['/api/screen/close', '/api/style/owner'])

    def test_every_alive_route_keeps_its_fencing(self):
        m = self.mod
        alive = sorted(m.ALIVE.routes)
        self.assertTrue(alive)
        for method, path in alive:
            if path.startswith('/api/meter'):        # new with the meter (H5): under its prefix on purpose
                continue
            self.assertFalse(m.fence_prefixed(path), path)
            self.assertNotIn(path, m.FENCE_EXEMPT)
        self.assertFalse(m.fence_prefixed('/api/phone/clip'))
        # fenced alive routes: the lease answer, never the stale one, exactly as before
        e = self.page()
        stale = {'X-Taylor-Build': 'alive2-z', 'X-Taylor-Mind': str(e - 1)}
        for method, path in alive:
            o = m.ALIVE.routes[(method, path)][1]
            if method != 'POST' or path.startswith('/api/meter'):
                continue
            st, _, b, _ = self.post(path, headers=stale)
            if o.get('fenced'):
                self.assertEqual((st, b.get('error')), (409, 'lease'), path)
            else:       # (its own answer, whatever it is, but never the stale tab's)
                self.assertNotEqual(b.get('stale') if isinstance(b, dict) else None, True, path)


class TestLists(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = TS.load_serve('taylor_serve_mount_lists')

    def test_the_fence_lists_match_the_harness(self):
        m = self.m
        h = read('tests/e2e/lib/harness.mjs')
        self.assertEqual(js_list(h, 'FENCED'), list(m.FENCED))
        self.assertEqual(js_list(h, 'FENCED_PREFIXES'), list(m.FENCED_PREFIXES))
        self.assertEqual(js_list(h, 'FENCE_EXEMPT'), list(m.FENCE_EXEMPT))
        self.assertEqual(m.FENCE_EXEMPT, ('/api/screen/close', '/api/style/owner', '/api/addons/owner', '/api/phoneset/owner'))
        self.assertEqual(m.FENCED_PREFIXES, ('/api/screen', '/api/style', '/api/addons', '/api/phoneset', '/api/meter'))
        lease = js_list(h, 'LEASE_FENCED')
        under = lambda p: p not in m.FENCE_EXEMPT and any(p == x or p.startswith(x + '/') for x in m.FENCED_PREFIXES)
        paths = set(lease) | set(m.FENCED) | {'/api/fetch'} | {p for (_, p) in m.ALIVE.routes} | \
            {p for (_, p, _) in SPEC} | {'/api/stylex', '/api/phone/clip', '/api/csp-report', '/api/pair'}
        for p in sorted(paths):
            serve_side = p not in m.FENCE_EXEMPT and (p in m.FENCED or p == '/api/fetch' or m.fence_prefixed(p)
                                                     or p in m.ALIVE.fenced())
            self.assertEqual(p in lease or under(p), serve_side, p)
            self.assertEqual(m.fence_prefixed(p), under(p), p)

    def test_the_fence_lists_match_the_page(self):
        src = read('js/store.js')
        if 'FENCED_PREFIXES' not in src:
            self.skipTest('js/store.js has no FENCED_PREFIXES yet (H2 writes them)')
        self.assertEqual(js_list(src, 'FENCED_PREFIXES'), list(self.m.FENCED_PREFIXES))
        self.assertEqual(js_list(src, 'FENCE_EXEMPT'), list(self.m.FENCE_EXEMPT))

    def test_the_build_id_is_one_string(self):
        page = re.search(r"export const BUILD_ID = '([^']+)';", read('js/config.js')).group(1)
        self.assertEqual(self.m.BUILD_ID, page, 'serve.py and js/config.js turn to hands1-a in one step')
        self.assertIn(self.m.BUILD_ID, ('alive3-a', 'hands1-a'))

    def test_one_lookup_alive_first_and_no_shared_route(self):
        m = self.m
        self.assertEqual(set(m.ALIVE.routes) & set(m.HANDS.routes), set())
        self.assertIn(('POST', '/api/pair'), m.HANDS.routes)
        self.assertIs(m.PAIR, m.HANDS.pair)
        src = read('serve.py')
        # no route of either package is answered anywhere but through the one lookup
        self.assertNotIn("path == '/api/pair'", src)
        self.assertEqual(len(re.findall(r'ALIVE\.route\(', src)), 1)
        self.assertEqual(len(re.findall(r'HANDS\.route\(', src)), 1)

    def test_the_hands_ctx_cannot_reach_the_key(self):
        m = self.m
        ctx = vars(m.HANDS.ctx)
        for k in ('venice_key', 'venice_post', 'transcribe', 'alive', 'ALIVE', 'set_house', 'apply_house_patch'):
            self.assertNotIn(k, ctx)
        self.assertIn('venice_key', vars(m.ALIVE.api))         # (the alive api does carry it: the two are separate)
        self.assertIsNot(m.HANDS.ctx, m.ALIVE.api)
        for k in ('lease_state', 'lease_check', 'lease_on_leave', 'spend_gate', 'spend_settle', 'torch_off_if_lit',
                  'media_stop', 'kid_tokens', 'kid_marks', 'kid_check', 'kid_join', 'KID_JOIN', 'kid_block_url',
                  'kid_block_host', 'kid_host_blocked', 'kid_on_stop', 'fetch_text', 'wrist', 'owner_ok', 'will_on',
                  'paused', 'load_house', 'safety_on', 'safety_master', 'breaker_cap', 'quiet_now', 'kid_hit',
                  'kid_sexual', 'kid_stop', 'kid_state', 'kid_blocked', 'minor_here', 'private_block', 'battery',
                  'broadcast', 'diary', 'add_events', 'dp', 'now_ms', 'TERMUX'):
            self.assertIn(k, ctx, k)
        self.assertIs(ctx['kid_marks'], m._k_marks)
        # nothing in the ctx is one of the key's own functions, under any name
        for k, v in ctx.items():
            self.assertNotIn(v, (m.venice_key, m.venice_post, m.transcribe), k)
        # no module-level state: the ctx is per serve.py (two loads, two ctxs)
        m2 = TS.load_serve('taylor_serve_mount_lists_2')
        self.assertIsNot(m2.HANDS.ctx, m.HANDS.ctx)

    def test_no_file_under_hands_names_the_key_or_serve(self):
        bad = []
        for name in sorted(os.listdir(os.path.join(ROOT, 'hands'))):
            if not name.endswith('.py'):
                continue
            src = read(os.path.join('hands', name))
            tree = ast.parse(src)
            docs = set()
            for node in [tree] + [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef))]:
                if node.body and isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant) \
                        and isinstance(node.body[0].value.value, str):
                    docs.add(id(node.body[0].value))
            for n in ast.walk(tree):
                words = []
                if isinstance(n, ast.Name):
                    words.append(n.id)
                elif isinstance(n, ast.Attribute):
                    words.append(n.attr)
                elif isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docs:
                    words.append(n.value)
                elif isinstance(n, (ast.Import, ast.ImportFrom)):
                    words += [a.name for a in n.names] + ([n.module] if getattr(n, 'module', None) else [])
                    if any(a.name.split('.')[0] == 'serve' for a in n.names) or (getattr(n, 'module', '') or '').split('.')[0] == 'serve':
                        bad.append((name, 'import serve'))
                for w in words:
                    if 'venice' in w.lower() or '__globals__' in w or re.search(r'\bALIVE\b', w):
                        bad.append((name, w[:60]))
        self.assertEqual(bad, [])


if __name__ == '__main__':
    unittest.main(verbosity=1)
