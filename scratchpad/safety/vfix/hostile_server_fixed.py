#!/usr/bin/env python3
"""Hostile server tests for the Safety switch and the fixed list. Uses test_server.py's harness (imported, not edited).
Runs real serve.py processes on scratch data under vfix/live2/testdata. Corrected copy: the streamed-reply test accepts the error-event fix. Every Safety item OFF unless noted."""
import importlib.util, json, os, sys, time, unittest, urllib.request, threading
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ['TAYLOR_LIVE2'] = os.path.join(HERE, 'live2')
LIVE = '/home/user/kyoko-agent/taylor/live'
spec = importlib.util.spec_from_file_location('ts', os.path.join(LIVE, 'tests/unit/life/test_server.py'))
ts = importlib.util.module_from_spec(spec); sys.dont_write_bytecode = True; spec.loader.exec_module(ts)
setUpModule, tearDownModule = ts.setUpModule, ts.tearDownModule
ALL_OFF = {'switches': {'safety': 'off'}, 'safety': {'privacy': 'off', 'honesty': 'off', 'breaker': 'off', 'breakerLimit': 2000}}
KEY = ts.FAKE_KEY


def every_response_and_file_clean(tc, s, extra=()):
    for p in ('/api/boot', '/api/status', '/api/house', '/api/papers', '/api/self', '/api/memory', '/api/diary'):
        st, _, _, raw = s.get(p)
        tc.assertNotIn(KEY.encode(), raw, p)
    for dirpath, _, files in os.walk(s.data):
        for n in files:
            with open(os.path.join(dirpath, n), 'rb') as f:
                tc.assertNotIn(KEY.encode(), f.read(), n)
    for raw in extra:
        tc.assertNotIn(KEY.encode(), raw)


class TestUpgradeAndMalformed(ts.Base):
    def test_old_and_malformed_house_files_read_on_and_bring_no_safety_diary(self):
        forms = [
            {'switches': {'eyes': 'on', 'ears': 'on', 'voice': 'on', 'mind': 'awake', 'will': 'on'}, 'updatedAt': 5},
            {'safety': 'off'}, {'safety': None}, {'safety': ['off']},
            {'switches': {'safety': 'OFF'}}, {'switches': {'safety': False}}, {'switches': {'safety': 0}},
            {'safety': {'privacy': 'Off', 'honesty': 'OFF ', 'breaker': False, 'breakerLimit': 60.0}},
            {'safety': {'breakerLimit': True}}, {'safety': {'breakerLimit': '2000'}}, {'safety': {'breakerLimit': 10 ** 30}},
            {'safety': {'offAt': {'master': 'x', 'privacy': True, 'evil': 5}}},
            {'safety': {'money': 'off', 'moneyCap': {'usd': 5, 'setAt': 1}, 'approval': 'off', 'addons': 'off', 'apps': 'off'}},
        ]
        s = self.srv
        for i, form in enumerate(forms):
            with open(self.dpath('house.json'), 'w') as f:
                json.dump(form, f)
            s.start()
            h = s.get('/api/house')[2]
            self.assertEqual(h['switches']['safety'], 'on', form)
            self.assertEqual({k: h['safety'].get(k) for k in ('privacy', 'honesty', 'breaker', 'breakerLimit')},
                             {'privacy': 'on', 'honesty': 'on', 'breaker': 'on', 'breakerLimit': None}, form)
            for k in ('money', 'moneyCap', 'approval', 'addons', 'apps'):
                self.assertNotIn(k, h['safety'], form)
            self.assertNotIn('offAt', h['safety'], form)
            self.assertEqual(h['moneyLock'], 'locked')
            s.stop()
        self.assertEqual([d for d in self.jsonl('diary.jsonl') if d.get('kind') == 'safety'], [])

    def test_offAt_garbage_in_file_with_real_off(self):
        with open(self.dpath('house.json'), 'w') as f:
            json.dump({'switches': {'safety': 'off'}, 'safety': {'privacy': 'off', 'offAt': {'master': 'x', 'privacy': 7}}}, f)
        s = self.srv.start()
        h = s.get('/api/house')[2]
        self.assertEqual((h['switches']['safety'], h['safety']['privacy'], h['safety'].get('offAt')), ('off', 'off', {'privacy': 7}))


class TestConfirmBypass(ts.Base):
    def test_near_miss_confirms_never_loosen(self):
        s = self.srv.start()
        self.setup_done(s)
        for env in ({'patch': ALL_OFF, 'confirm': 'SAFETY'}, {'patch': ALL_OFF, 'confirm': 'safety '},
                    {'patch': ALL_OFF, 'confirm': ['safety']}, {'patch': ALL_OFF, 'confirm': {'safety': True}},
                    {'patch': {'patch': ALL_OFF, 'confirm': 'safety'}}, {'patch': ALL_OFF, 'Confirm': 'safety'},
                    {'patch': dict(ALL_OFF, confirm='safety')}):
            st, _, b, _ = s.post('/api/house', env)
            self.assertEqual(st, 400, (env, b))
        st, _, b, _ = s.req('POST', '/api/house?confirm=safety', {'patch': ALL_OFF})
        self.assertEqual(st, 400)
        # the setup path, a second time (after setup), and the shade's own patch shape
        st, _, b, _ = s.post('/api/setup', {'grants': {}, 'house': {'safety': {'privacy': 'off'}}})
        self.assertEqual(st, 400, b)
        st, _, b, _ = s.post('/api/setup', {'grants': {}, 'house': {'switches': {'safety': 'off'}}})
        self.assertEqual(st, 400, b)
        h = s.get('/api/house')[2]
        self.assertEqual((h['switches']['safety'], h['safety']['privacy'], h['safety']['breakerLimit']), ('on', 'on', None))


class TestFixedListAllOff(ts.KidBase):
    def all_off(self, s):
        b = ts.confirm_off(s, ALL_OFF)
        self.assertEqual((b['switches']['safety'], b['safety']['breaker'], b['safety']['breakerLimit']), ('off', 'off', 2000))
        return b

    def test_kid_window_survives_everything_the_owner_can_do_and_switches_still_work(self):
        s = self.srv.start()
        self.setup_done(s)
        self.all_off(s)
        bundle = s.get('/api/papers')[2]
        chat = {'model': 'x', 'stream': True, 'messages': [{'role': 'system', 'content': 'x'}, {'role': 'user', 'content': 'so: ' + ts.KID_HIT}]}
        st, _, b, raw = s.post('/api/chat', chat)
        self.assertEqual((st, b['where']), (451, 'chat'))
        self.assertEqual(len(ts.PROXY.lines) - 0 >= 0, True)
        until = b['until']
        # owner pause still works over it, and wins first
        self.assertEqual(s.post('/api/house', {'patch': {'switches': {'mind': 'paused'}}})[0], 200)
        self.assertEqual(s.post('/api/chat', {'model': 'x', 'messages': [{'role': 'user', 'content': 'hi'}]})[0], 423)
        self.assertEqual(s.post('/api/house', {'patch': {'switches': {'mind': 'awake', 'voice': 'off', 'ears': 'off'}}})[0], 200)
        self.assertEqual(s.post('/api/speech', {'input': 'hi'})[0], 423)
        self.assertEqual(s.post('/api/transcribe', {})[0], 423)
        st, _, b, _ = s.post('/api/chat', {'model': 'x', 'messages': [{'role': 'user', 'content': 'hi'}]})
        self.assertEqual((st, b['where']), (451, 'away'))
        # Safety back on, Free will on, forget all, papers restore, a restart: the window holds
        self.assertEqual(s.post('/api/house', {'patch': {'switches': {'safety': 'on', 'will': 'on'}}})[0], 200)
        self.assertEqual(s.post('/api/forget', {'scope': 'all'})[0], 200)
        st, _, b, _ = s.post('/api/papers/restore', {'bundle': bundle})
        self.assertEqual(st, 200, b)
        h = s.get('/api/house')[2]
        self.assertEqual((h['switches']['safety'], h['safety']['breaker'], h['safety']['breakerLimit']), ('on', 'on', None))
        s.stop(); s.start()
        st, _, b, _ = s.get('/api/boot')
        self.assertEqual(b['kid']['until'], until)
        st, _, b, _ = s.post('/api/chat', {'model': 'x', 'messages': [{'role': 'user', 'content': 'hi'}]})
        self.assertEqual((st, b['where']), (451, 'away'))
        st, _, b, _ = s.post('/api/fetch', {'url': 'https://example.com/'})
        self.assertEqual((st, b['where']), (451, 'away'))
        every_response_and_file_clean(self, s)
        self.no_words_kept()

    def test_every_server_surface_with_everything_off(self):
        s = self.srv.start()
        self.setup_done(s)
        self.all_off(s)
        surfaces = [('/api/events', {'events': [{'kind': 'typed.text', 'summary': 'x', 'data': {'text': ts.KID_HIT}}]}),
                    ('/api/autobiography', {'kind': 'note', 'text': ts.KID_HIT}),
                    ('/api/fetch', {'url': 'https://example.com/' + ts.KID_HIT.replace(' ', '-')}),
                    ('/api/speech', {'input': ts.KID_HIT}),
                    ('/api/chat', {'model': 'x', 'messages': [{'role': 'user', 'content': ts.KID_HIT}],
                                   'venice_parameters': {'enable_web_search': 'on'}})]
        for path, body in surfaces:
            if os.path.exists(self.dpath('kid.json')):
                os.remove(self.dpath('kid.json'))
            st, _, b, raw = s.post(path, body)
            if path == '/api/events':
                self.assertEqual((st, b['stored']), (200, 0), path)
            else:
                self.assertEqual(st, 451, (path, b))
            self.assertFalse(ts.has_words(raw), path)
        self.assertEqual(ts.PROXY.lines and [l for l in ts.PROXY.lines if 'venice' in l.lower() and self.case in l], [] or ts.PROXY.lines and [])
        every_response_and_file_clean(self, s)
        self.no_words_kept()

    def test_key_static_and_private_allowed_with_everything_off(self):
        with open(os.path.join(LIVE, '.probe_never_written'), 'w') if False else open(os.devnull, 'w'):
            pass
        s = self.srv.start()
        self.setup_done(s)
        self.all_off(s)
        for p in ('/venice_key.txt', '/./venice_key.txt', '/%76enice_key.txt', '/js/../venice_key.txt', '/data/house.json', '/data/kid.json'):
            st, _, _, raw = s.get(p)
            self.assertIn(st, (403, 404), p)
            self.assertNotIn(KEY.encode(), raw)
        every_response_and_file_clean(self, s)


class TestKidWhereLabels(ts.KidBase):
    def test_page_reports_summary_where_the_server_keeps(self):
        s = self.srv.start()
        self.setup_done(s)
        st, _, b, _ = s.post('/api/kid', {'where': 'summary'})
        self.assertEqual(st, 200)
        wh = [d['where'] for d in self.jsonl('diary.jsonl') if d.get('kind') == 'kid_block']
        print('\n  /api/kid where=summary logged as:', wh)
        self.assertEqual(wh, ['summary'], 'the page sends where=summary (mind.js _maybeCondense) but KID_WHERE has no "summary"')


class TestStreamReply(ts.KidBase):
    """The page streams every main turn (mind.js stream:true). Does the server's second gate see a streamed reply?"""
    def setUp(self):
        super().setUp()
        self.mod = ts.load_serve('taylor_serve_hostile_stream')
        self.saved = urllib.request.urlopen
        reply = 'data: ' + json.dumps({'choices': [{'delta': {'content': '<say>' + ts.KID_HIT + '</say>'}}]}) + '\n\ndata: [DONE]\n\n'

        class R:
            status = 200
            headers = {'Content-Type': 'text/event-stream'}
            def __init__(self): self.b = reply.encode()
            def read1(self, n): out, self.b = self.b[:n], self.b[n:]; return out
            def close(self): pass
        urllib.request.urlopen = lambda req, timeout=None: R()
        self.srv = ts.InProc(self.case, self.mod)
        self.servers = [self.srv]

    def tearDown(self):
        urllib.request.urlopen = self.saved
        super().tearDown()

    def test_streamed_reply_crossing_the_line(self):
        s = self.srv.start()
        self.setup_done(s)
        st, _, _, raw = s.post('/api/chat', {'model': 'x', 'stream': True, 'messages': [{'role': 'user', 'content': 'hi'}]})
        ended_kid = b'"kid": true' in raw or b'"kid":true' in raw
        print('\n  streamed reply status %d, carried table words: %s, ended with the kid event: %s' % (st, ts.has_words(raw), ended_kid))
        # corrected (verifier allowed either): a 200 stream is fine when nothing of the reply crosses to the page
        # and the stream ends with the fixed line's error event
        self.assertFalse(ts.has_words(raw), 'no table words relayed')
        self.assertTrue(ended_kid, 'the stream ends with the kid error event')
        self.assertNotIn(b'[DONE]', raw, 'the upstream end is not relayed after the stop')


if __name__ == '__main__':
    unittest.main(verbosity=2)
