#!/usr/bin/env python3
"""The walls by path (H1b): his own pages (/space/*.html) and the add-on host (/addon/host.html) under a CSP sandbox,
the app page's policy report-only with its reports counted, the cross-origin read only on the four folders his frames
load from (never /api or /data), COOP and COEP on every response as before, and the files that are never served
(the pairing's words and code, the pairing file, the sandbox engine's source maps). Plus /api/csp-report.

    python3 -B tests/unit/hands/test_headers.py
"""
import http.client
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tests', 'unit', 'life'))
sys.path.insert(0, ROOT)
import test_server as TS  # noqa: E402

setUpModule, tearDownModule = TS.setUpModule, TS.tearDownModule

SPACE = ("sandbox allow-scripts; default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data: blob:; "
         "font-src 'self'; connect-src 'none'; form-action 'none'; base-uri 'none'; "
         "require-trusted-types-for 'script'; trusted-types 'none'")
ADDON = ("sandbox allow-scripts; default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; worker-src blob:; "
         "img-src data: blob:; connect-src 'none'; frame-src 'none'; form-action 'none'; base-uri 'none'")
APP = ("default-src 'self'; script-src 'self' 'wasm-unsafe-eval'; worker-src 'self' blob:; connect-src 'self'; "
       "img-src 'self' data: blob:; media-src 'self' blob:; style-src 'self'; frame-src 'self'; object-src 'none'; "
       "base-uri 'none'; form-action 'none'; frame-ancestors 'none'; require-trusted-types-for 'script'; "
       "trusted-types 'none'; report-uri /api/csp-report")
WALLS = ('Content-Security-Policy', 'Content-Security-Policy-Report-Only', 'Permissions-Policy',
         'Cross-Origin-Resource-Policy', 'Access-Control-Allow-Origin')


def get(port, path, method='GET', headers=None, body=None):
    c = http.client.HTTPConnection('127.0.0.1', port, timeout=15)
    c.request(method, path, body=body, headers=headers or {})
    r = c.getresponse()
    data = r.read()
    out = (r.status, {k: v for k, v in r.getheaders()}, data)
    c.close()
    return out


class Pure(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = TS.load_serve('taylor_serve_headers_pure')

    def h(self, path):
        return dict(self.m.path_headers(path))

    def test_by_path(self):
        self.assertEqual(self.m.SPACE_CSP, SPACE)
        self.assertEqual(self.m.ADDON_CSP, ADDON)
        self.assertEqual(self.m.APP_CSP, APP)
        cross = {'Cross-Origin-Resource-Policy': 'cross-origin', 'Access-Control-Allow-Origin': '*'}
        for p in ('/space/start.html', '/space/closet.html?x=1', '/space/history.html#top', '/SPACE/phone.html'):
            self.assertEqual(self.h(p), {'Content-Security-Policy': SPACE, **cross}, p)
        self.assertEqual(self.h('/addon/host.html'), {'Content-Security-Policy': ADDON, 'Permissions-Policy':
                                                      'camera=(), microphone=(), geolocation=(), usb=(), serial=(), payment=()', **cross})
        for p in ('/', '/index.html', '/space/../index.html', '/%69ndex.html'):
            self.assertEqual(self.h(p), {'Content-Security-Policy-Report-Only': APP}, p)
        for p in ('/space/space.js', '/space/space.css', '/space/art/a.svg', '/addon/host.js', '/vendor/quickjs/q.wasm',
                  '/vendor/fonts/a.woff2'):
            self.assertEqual(self.h(p), cross, p)
        for p in ('/api/house', '/api/screen/state', '/data/house.json', '/js/main.js', '/css/app.css', '/spacex/a.html',
                  '/vendor/kokoro/model.onnx', '/persona/Taylor_ID.txt', '/space', '/addon', '/rig/rig.json',
                  '/api/space/x', '/space/../api/house', '/addon/../data/x.json'):
            self.assertEqual(self.h(p), {}, p)

    def test_never_served(self):
        for p in ('/hands/pair.py', '/hands/pairwords.txt', '/hands/', '/data/owner/pair.json', '/data/owner/pair_code.json',
                  '/vendor/quickjs/quickjs.wasm.map', '/vendor/quickjs/sub/x.js.map', '/Vendor/QuickJS/a.MAP'):
            self.assertTrue(self.m.blocked_static(p), p)
        for p in ('/vendor/quickjs/quickjs.wasm', '/vendor/fonts/a.woff2', '/space/start.html', '/js/x.map'):
            self.assertFalse(self.m.blocked_static(p), p)


class OnServer(TS.Base):
    def test_the_headers_on_the_wire(self):
        s = self.srv.start()
        cross = {'Cross-Origin-Resource-Policy': 'cross-origin', 'Access-Control-Allow-Origin': '*'}
        seen = {}
        for p in ('/', '/index.html', '/space/start.html', '/addon/host.html', '/space/space.js', '/vendor/fonts/x.woff2',
                  '/vendor/quickjs/x.wasm', '/js/main.js', '/api/house', '/api/screen/state', '/data/house.json',
                  '/hands/pairwords.txt', '/hands/pair.py', '/data/owner/pair.json', '/vendor/quickjs/a.js.map'):
            st, h, body = get(s.port, p)
            seen[p] = (st, {k: v for k, v in h.items() if k in WALLS})
            # every response, whatever it is, keeps cross-origin isolation (his voice's threads need it)
            self.assertEqual((h.get('Cross-Origin-Opener-Policy'), h.get('Cross-Origin-Embedder-Policy')),
                             ('same-origin', 'require-corp'), p)
        self.assertEqual(seen['/'], (200, {'Content-Security-Policy-Report-Only': APP}))
        self.assertEqual(seen['/index.html'], (200, {'Content-Security-Policy-Report-Only': APP}))
        self.assertEqual(seen['/space/start.html'][1], {'Content-Security-Policy': SPACE, **cross})
        self.assertEqual(seen['/addon/host.html'][1]['Content-Security-Policy'], ADDON)
        self.assertIn('camera=()', seen['/addon/host.html'][1]['Permissions-Policy'])
        for p in ('/space/space.js', '/vendor/fonts/x.woff2', '/vendor/quickjs/x.wasm'):
            self.assertEqual(seen[p][1], cross, p)
        self.assertEqual(seen['/js/main.js'], (200, {}))
        for p in ('/api/house', '/api/screen/state', '/data/house.json'):
            self.assertEqual(seen[p][1], {}, p)
        # never served: the pairing's words and code, the pairing itself, the engine's source maps
        for p in ('/hands/pairwords.txt', '/hands/pair.py', '/data/owner/pair.json', '/vendor/quickjs/a.js.map'):
            self.assertEqual(seen[p][0], 404, p)
        # HEAD the same
        st, h, _ = get(s.port, '/hands/pairwords.txt', method='HEAD')
        self.assertEqual(st, 404)

    def test_the_app_pages_reports_are_counted_never_their_words(self):
        s = self.srv.start()
        self.setup_done(s)
        rep = lambda d, u: json.dumps({'csp-report': {'document-uri': 'http://127.0.0.1:%d/?q=private-words' % s.port,
                                                      'violated-directive': d + " 'self'", 'effective-directive': d,
                                                      'blocked-uri': u, 'original-policy': '...',
                                                      'script-sample': 'secret sample'}}).encode()
        hdr = {'Content-Type': 'application/csp-report'}
        for _ in range(3):
            self.assertEqual(get(s.port, '/api/csp-report', 'POST', hdr, rep('script-src-elem', 'https://evil.example/x.js?k=v'))[0], 204)
        self.assertEqual(get(s.port, '/api/csp-report', 'POST', hdr, rep('require-trusted-types-for', 'trusted-types-sink'))[0], 204)
        lines = [x for x in self.jsonl('diary.jsonl') if x.get('kind') == 'csp']
        self.assertEqual([(x['directive'], x['blocked'], x['more']) for x in lines],
                         [('script-src-elem', 'https://evil.example', 0), ('require-trusted-types-for', 'trusted-types-sink', 0)])
        with open(self.dpath('diary.jsonl'), encoding='utf-8') as f:
            d = f.read()
        for w in ('private-words', 'secret sample', 'x.js', 'k=v'):
            self.assertNotIn(w, d)
        # the browser posts it with no page headers: never fenced, even from a stale tab
        self.assertEqual(get(s.port, '/api/csp-report', 'POST', dict(hdr, **{'X-Taylor-Build': 'old'}), rep('img-src', 'data'))[0], 204)
        # from anywhere else: refused, as every route
        st, _, _ = get(s.port, '/api/csp-report', 'POST', dict(hdr, Origin='https://evil.example'), rep('img-src', 'data'))
        self.assertEqual(st, 403)
        self.assertEqual(get(s.port, '/api/csp-report', 'POST', hdr, b'not json')[0], 400)
        self.assertEqual(get(s.port, '/api/csp-report', 'POST', hdr, b'{"x": 1}')[0], 400)


if __name__ == '__main__':
    unittest.main(verbosity=1)
