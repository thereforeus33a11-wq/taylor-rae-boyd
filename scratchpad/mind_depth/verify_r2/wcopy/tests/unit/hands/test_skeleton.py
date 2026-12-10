"""python3 -B tests/unit/hands/test_skeleton.py -- the hands package's shape (H0, kept through every package): alive's
shape (MODULES, init(ctx) giving one object per serve.py, ROUTES of (method, path, method name, opts) with one option
set, route, fenced, start, stop) and no dispatch of its own; a route under no other name; no meter module (the meter is
alive/spend.py). Nothing here starts serve.py."""
import importlib
import os
import sys
import types
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
sys.path.insert(0, ROOT)

import hands  # noqa: E402

FILES = sorted(n[:-3] for n in os.listdir(os.path.join(ROOT, 'hands')) if n.endswith('.py') and n != '__init__.py')


class Skeleton(unittest.TestCase):
    def test_modules_are_the_files(self):
        self.assertEqual(sorted(hands.MODULES), FILES)
        self.assertEqual(len(set(hands.MODULES)), len(hands.MODULES))
        for name in ('safety', 'pair', 'caps', 'screen', 'record', 'motor', 'style', 'addons', 'addonfetch', 'phoneset',
                     'patterns', 'kidguard'):
            self.assertIn(name, hands.MODULES)
        self.assertNotIn('meter', hands.MODULES)
        self.assertFalse(os.path.exists(os.path.join(ROOT, 'hands', 'meter.py')))
        self.assertFalse(os.path.exists(os.path.join(ROOT, 'hands', 'prices.json')))

    def test_alive_shape_and_no_dispatch(self):
        self.assertFalse(hasattr(hands, 'dispatch'))
        self.assertEqual(hands.OPTS, ('fenced', 'raw', 'pair', 'switches', 'awake', 'pageMind', 'safetyOff', 'max',
                                      'writeToken'))
        for name in hands.MODULES:
            mod = importlib.import_module('hands.' + name)
            self.assertTrue(callable(getattr(mod, 'init', None)), name)
            self.assertIsInstance(mod.ROUTES, tuple, name)
            for r in mod.ROUTES:
                self.assertEqual(len(r), 4, (name, r))
                method, path, fn, opts = r
                self.assertIn(method, ('GET', 'POST'), (name, r))
                self.assertTrue(path.startswith('/api/'), (name, r))
                self.assertIsInstance(fn, str, (name, r))
                self.assertLessEqual(set(opts or {}), set(hands.OPTS), (name, r))

    def test_one_object_per_serve(self):
        a, b = types.SimpleNamespace(), types.SimpleNamespace()
        ha, hb = hands.init(a), hands.init(b)
        self.assertIs(a.hands, ha)
        self.assertIs(b.hands, hb)
        for name in hands.MODULES:
            self.assertIsNot(getattr(ha, name), getattr(hb, name), name)
        for (method, path), (fn, opts) in ha.routes.items():
            self.assertTrue(callable(fn), path)
            self.assertIn(fn.__self__, [getattr(ha, n) for n in hands.MODULES], path)
            self.assertIs(ha.route(method, path)[0], fn)
        self.assertIsNone(ha.route('GET', '/api/nothing-here'))
        self.assertIsInstance(ha.fenced(), tuple)
        ha.house_changed({}, {})
        ha.start()
        ha.stop()

    def test_a_bad_route_is_refused(self):
        mod = types.ModuleType('hands.zz_test')
        mod.ROUTES = (('POST', '/api/zz', 'go', {'token': True}),)
        mod.init = lambda ctx: types.SimpleNamespace(go=lambda h, arg: (200, {}))
        sys.modules['hands.zz_test'] = mod
        keep = hands.MODULES
        try:
            hands.MODULES = keep + ('zz_test',)
            with self.assertRaises(ValueError):
                hands.init(types.SimpleNamespace())
        finally:
            hands.MODULES = keep
            del sys.modules['hands.zz_test']

    def test_no_route_shared_with_alive(self):
        alive_routes = set()
        import alive
        for name in alive.MODULES:
            mod = importlib.import_module('alive.' + name)
            alive_routes |= {(m, p) for m, p, _, _ in getattr(mod, 'ROUTES', ())}
        self.assertTrue(alive_routes)
        h = hands.init(types.SimpleNamespace())
        self.assertEqual(set(h.routes) & alive_routes, set())


if __name__ == '__main__':
    unittest.main()
