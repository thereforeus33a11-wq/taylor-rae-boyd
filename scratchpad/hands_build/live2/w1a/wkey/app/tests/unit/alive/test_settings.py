#!/usr/bin/env python3
"""The owner's settings on the server (V1): GET/POST /api/settings, data/settings.json, validated field by field.
Runs the real serve.py the way tests/unit/life/test_server.py does (scratch data, a fake proxy, a fake key).

    python3 -B tests/unit/alive/test_settings.py
"""
import json
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'life'))
import test_server as TS  # noqa: E402  (the server harness: Srv, Base, the fake proxy)

LIVE = TS.LIVE
with open(os.path.join(LIVE, 'js', 'brains.js'), encoding='utf-8') as _f:
    _t = _f.read()
BRAINS = json.loads(_t[_t.index('/*JSON*/') + 8:_t.index('/*END*/')])
PICKABLE = [b['id'] for b in BRAINS if not b.get('hidden')]
HIDDEN = [b['id'] for b in BRAINS if b.get('hidden')]


def setUpModule():
    TS.setUpModule()


def tearDownModule():
    TS.tearDownModule()


class TestSettings(TS.Base):
    def setUp(self):
        super().setUp()
        self.srv.start()

    def stored(self):
        try:
            with open(self.dpath('settings.json'), encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return None

    def test_none_until_posted_then_kept(self):
        st, _, body, _ = self.srv.get('/api/settings')
        self.assertEqual(st, 200)
        self.assertIsNone(body['settings'])
        st, _, body, _ = self.srv.post('/api/settings', {'model': PICKABLE[3], 'modelPicked': True, 'voice': 'am_echo',
                                                          'speed': 1.1, 'captions': False, 'engine': 'phone', 'ears': 'phone'})
        self.assertEqual(st, 200, body)
        self.assertEqual(body['settings']['model'], PICKABLE[3])
        self.assertEqual(self.stored()['model'], PICKABLE[3])
        st, _, body, _ = self.srv.get('/api/settings')
        self.assertEqual(body['settings']['voice'], 'am_echo')
        self.assertIs(body['settings']['captions'], False)
        # a later post changes only what it carries
        st, _, body, _ = self.srv.post('/api/settings', {'model': ''})
        self.assertEqual(st, 200, body)
        self.assertEqual(body['settings']['model'], '')
        self.assertEqual(body['settings']['voice'], 'am_echo')
        # and survives a restart
        self.srv.stop()
        self.srv.start()
        st, _, body, _ = self.srv.get('/api/settings')
        self.assertEqual((body['settings']['model'], body['settings']['speed']), ('', 1.1))

    def test_every_pickable_brain_is_accepted(self):
        for mid in [''] + PICKABLE:
            st, _, body, _ = self.srv.post('/api/settings', {'model': mid})
            self.assertEqual(st, 200, (mid, body))

    def test_unknown_or_hidden_model_refused_400(self):
        for mid in ['gpt-something', 'x' * 300, 3, None] + HIDDEN:
            st, _, body, _ = self.srv.post('/api/settings', {'model': mid})
            self.assertEqual(st, 400, (mid, body))
        self.assertIsNone(self.stored())

    def test_field_validation(self):
        bad = [{'voice': 'af_bella'}, {'voice': 7}, {'speed': 0.4}, {'speed': 2.5}, {'speed': 'fast'},
               {'engine': 'mars'}, {'ears': 'satellite'}, {'captions': 'yes'}, {'modelPicked': 1}]
        for b in bad:
            st, _, body, _ = self.srv.post('/api/settings', b)
            self.assertEqual(st, 400, (b, body))
        self.assertIsNone(self.stored())
        for b in [{'speed': 0.5}, {'speed': 2.0}, {'engine': 'auto'}, {'engine': 'cloud'}, {'ears': 'cloud'}, {'voice': 'am_onyx'}]:
            st, _, body, _ = self.srv.post('/api/settings', b)
            self.assertEqual(st, 200, (b, body))

    def test_unknown_fields_dropped(self):
        st, _, body, _ = self.srv.post('/api/settings', {'model': '', 'key': 'sk-nope', 'framing': 'face'})
        self.assertEqual(st, 200, body)
        self.assertNotIn('key', self.stored())
        self.assertNotIn('framing', self.stored())

    def test_local_only_and_not_fenced(self):
        # no identity or build header needed (the settings are the owner's), but a foreign page is refused
        st, _, body, _ = self.srv.post('/api/settings', {'model': ''}, ident=False, build=False)
        self.assertEqual(st, 200, body)
        st, _, body, _ = self.srv.req('POST', '/api/settings', {'model': ''}, headers={'Origin': 'http://evil.example'})
        self.assertEqual(st, 403)
        st, _, body, _ = self.srv.req('GET', '/api/settings', headers={'Origin': 'http://evil.example'})
        self.assertEqual(st, 403)

    def test_the_brain_table_is_read_at_boot(self):
        sys.path.insert(0, LIVE)
        try:
            serve = TS.load_serve('serve_settings_probe')
        finally:
            sys.path.pop(0)
        self.assertEqual([b['id'] for b in serve.BRAINS], [b['id'] for b in BRAINS])
        self.assertTrue(re.match(r'^alive3-', serve.BUILD_ID))


if __name__ == '__main__':
    unittest.main(verbosity=2)
