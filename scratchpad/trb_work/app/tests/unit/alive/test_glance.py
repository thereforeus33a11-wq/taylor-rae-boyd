#!/usr/bin/env python3
"""FIT CHECK (V4, review M12): POST /api/glance, a look at what they've got on. The owner's switches win (eyes off,
fit off: 423); the fixed line wins (a minor flag, a kid window: 451); the vision read's first line decides: ADULT goes
on, NONE is nobody (204), MINOR or UNSURE or a child in the read sets the minor flag and steps him away (451), and none
of their words reach a bracket. The frame is never written anywhere. serve.py runs in this process, so the vision
answer can be stood in for (nothing leaves the phone; a fake key, never a real one).

    python3 -B tests/unit/alive/test_glance.py
"""
import base64
import json
import os
import sys
import tempfile
import unittest
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'life'))
import test_server as TS  # noqa: E402  (the server harness: Srv, Base, InProc, the fake proxy)

# a frame with a marker in it, so a copy of it anywhere on disk would show
MARK = b'GLANCEFRAMEMARK-7c1e'
IMG = 'data:image/jpeg;base64,' + base64.b64encode(b'\xff\xd8\xff\xe0' + MARK * 8 + b'\xff\xd9').decode()
B64 = IMG.split(',', 1)[1][:40]
# a word from their clothes that must not reach a bracket when the read isn't a clear adult
CLOTH = 'tangerinecorduroy'


def setUpModule():
    TS.setUpModule()


def tearDownModule():
    TS.tearDownModule()


class TestGlance(TS.KidBase):
    def setUp(self):
        super().setUp()
        self.mod = TS.load_serve('taylor_serve_glance')
        self.saved = (urllib.request.urlopen, os.environ.get('VENICE_API_KEY'))
        os.environ['VENICE_API_KEY'] = TS.FAKE_KEY
        self.sent, self.reply = [], 'ADULT\nblack band tee, ripped jeans'

        def urlopen(req, timeout=None):
            self.sent.append({'url': req.full_url, 'body': json.loads(req.data.decode('utf-8')) if req.data else None})
            return TS._Resp(json.dumps({'choices': [{'message': {'content': self.reply}}]}).encode(), 'application/json')

        urllib.request.urlopen = urlopen
        self.srv = TS.InProc(self.case, self.mod)
        self.servers = [self.srv]

    def tearDown(self):
        urllib.request.urlopen, key = self.saved
        if key is None:
            os.environ.pop('VENICE_API_KEY', None)
        else:
            os.environ['VENICE_API_KEY'] = key
        super().tearDown()

    def ready(self, fit='on', eyes='on'):
        s = self.srv.start()
        self.setup_done(s)
        s.pair()            # the fit check on is a move away from safe: the owner's paired page
        st, _, b, _ = s.post('/api/house', {'patch': {'senses': {'fit': fit}, 'switches': {'eyes': eyes}}})
        self.assertEqual(st, 200, b)
        return s

    def minor_flag(self):
        try:
            P = self.people()
        except FileNotFoundError:
            return False, None
        here = P.get('here') or {}
        rec = (P.get('people') or {}).get(here.get('id')) or (P.get('people') or {}).get('owner') or {}
        return bool(here.get('minor')), rec.get('minor')

    def kid_until(self, s):
        k = s.get('/api/boot')[2].get('kid')
        return k and k.get('until')

    def nothing_kept(self, *words):
        """Neither the frame nor any of these words in any file of this case."""
        for dirpath, _, files in os.walk(self.case):
            if any(dirpath.startswith(os.path.join(self.case, x)) for x in ('persona', 'faketermux')):
                continue
            for n in files:
                with open(os.path.join(dirpath, n), 'rb') as f:
                    blob = f.read()
                self.assertNotIn(MARK, blob, 'the frame was kept in %s' % n)
                self.assertNotIn(B64.encode(), blob, 'the frame was kept in %s' % n)
                for w in words:
                    self.assertNotIn(w.encode(), blob, '%r was kept in %s' % (w, n))

    def test_the_owner_switches_win(self):
        s = self.ready(fit='off')
        st, _, b, _ = s.post('/api/glance', {'image': IMG})
        self.assertEqual((st, b['error']), (423, 'fit check off'))
        s.post('/api/house', {'patch': {'senses': {'fit': 'on'}, 'switches': {'eyes': 'off'}}})
        st, _, b, _ = s.post('/api/glance', {'image': IMG})
        self.assertEqual((st, b['error']), (423, 'eyes off'))
        s.post('/api/house', {'patch': {'switches': {'eyes': 'on', 'mind': 'paused'}}})
        st, _, b, _ = s.post('/api/glance', {'image': IMG})
        self.assertEqual((st, b['error']), (423, 'paused'))
        self.assertEqual(self.sent, [], 'no look was asked for')

    def test_a_minor_flag_and_a_kid_window_win(self):
        s = self.ready()
        with self.mod.LOCK:
            P = self.mod.load_people()
            P['here'] = dict(P.get('here') or {}, minor=True)
            self.mod.save_people(P)
        st, _, b, _ = s.post('/api/glance', {'image': IMG})
        self.assertEqual((st, b.get('minor')), (451, True))
        with self.mod.LOCK:
            P = self.mod.load_people()
            P['here'] = dict(P.get('here') or {}, minor=False)
            self.mod.save_people(P)
        self.mod.kid_stop('glance')
        st, _, b, _ = s.post('/api/glance', {'image': IMG})
        self.assertEqual((st, b.get('kid')), (451, True))
        self.assertEqual(self.sent, [], 'no look was asked for')

    def test_a_clear_adult_comes_back_as_what_they_have_on(self):
        s = self.ready()
        st, _, b, _ = s.post('/api/glance', {'image': IMG})
        self.assertEqual((st, b), (200, {'seen': 'black band tee, ripped jeans'}))
        self.assertEqual(self.minor_flag(), (False, None))
        self.assertFalse(self.kid_until(s))
        self.nothing_kept()

    def test_minor_unsure_and_none(self):
        s = self.ready()
        for first, code in (('MINOR', 451), ('UNSURE', 451), ('NONE', 204)):
            # each read starts clean: no flag, no kid window
            with self.mod.LOCK:
                P = self.mod.load_people()
                P['here'] = {k: v for k, v in (P.get('here') or {}).items() if k != 'minor'}
                for r in (P.get('people') or {}).values():
                    r.pop('minor', None)
                self.mod.save_people(P)
            if os.path.exists(self.dpath('kid.json')):
                os.remove(self.dpath('kid.json'))
            self.reply = '%s\n%s hoodie, white sneakers' % (first, CLOTH)
            st, _, b, raw = s.post('/api/glance', {'image': IMG})
            self.assertEqual(st, code, first)
            self.assertNotIn(CLOTH.encode(), raw, '%s: none of their words come back' % first)
            if first == 'NONE':
                self.assertEqual(raw, b'')
                self.assertEqual(self.minor_flag(), (False, None))
                self.assertFalse(self.kid_until(s))
                continue
            self.assertTrue(b['minor'] and b['kid'], first)
            here, rec = self.minor_flag()
            self.assertTrue(here, '%s: the minor flag is on whoever is at the phone' % first)
            self.assertEqual(rec['from'], 'eyes')
            self.assertGreater(self.kid_until(s), 0, '%s: he steps away' % first)
            kid = self.jsonl('diary.jsonl')
            self.assertIn({'kind': 'kid_block', 'where': 'glance'}, [{k: x[k] for k in ('kind', 'where')} for x in kid if x['kind'] == 'kid_block'])
        reads = [x['read'] for x in self.jsonl('diary.jsonl') if x['kind'] == 'glance']
        self.assertEqual(reads, ['minor', 'unsure', 'none'])
        self.nothing_kept(CLOTH)

    def test_a_child_in_the_read_is_not_a_clear_adult(self):
        s = self.ready()
        self.reply = 'ADULT\n%s jacket, holding a toddler' % CLOTH
        st, _, b, _ = s.post('/api/glance', {'image': IMG})
        self.assertEqual((st, b['minor']), (451, True))
        self.assertNotIn(CLOTH, json.dumps(b))
        self.assertTrue(self.minor_flag()[0])
        self.assertGreater(self.kid_until(s), 0)
        self.assertEqual([x['read'] for x in self.jsonl('diary.jsonl') if x['kind'] == 'glance'], ['child'])
        self.nothing_kept(CLOTH)

    def test_the_frame_is_never_written_and_the_ask_is_describe_only(self):
        tmp = tempfile.gettempdir()
        before = set(os.listdir(tmp))
        s = self.ready()
        st, _, b, _ = s.post('/api/glance', {'image': IMG})
        self.assertEqual(st, 200, b)
        self.assertEqual(set(os.listdir(tmp)) - before, set(), 'nothing new in the temp dir')
        self.nothing_kept()
        self.assertEqual(len(self.sent), 1)
        req = self.sent[0]
        self.assertTrue(req['url'].endswith('/chat/completions'))
        body = req['body']
        content = body['messages'][0]['content']
        self.assertEqual(content[0], {'type': 'text', 'text': self.mod.GLANCE_PROMPT})
        self.assertEqual(content[1]['image_url']['url'], IMG)
        self.assertIn('Nothing about their body.', self.mod.GLANCE_PROMPT)
        self.assertRegex(self.mod.GLANCE_PROMPT, r'^First line, one word: ADULT .* MINOR .* UNSURE .* NONE ')
        self.assertEqual(len(body['messages']), 1, 'no system text, no history: a describe-only ask')
        self.assertEqual(body['venice_parameters']['include_venice_system_prompt'], False)
        # the e2ee model first; with the owner's Privacy item on, only it
        self.assertTrue(self.mod.GLANCE_MODELS[0].startswith('e2ee-'), self.mod.GLANCE_MODELS)
        self.assertEqual(body['model'], self.mod.GLANCE_MODELS[0])

    def test_with_privacy_off_the_e2ee_model_is_still_tried_first(self):
        s = self.ready()
        TS.confirm_off(s, {'safety': {'privacy': 'off'}})
        calls = []

        def failing(req, timeout=None):
            calls.append(json.loads(req.data.decode('utf-8'))['model'])
            if len(calls) == 1:
                raise OSError('down')
            return TS._Resp(json.dumps({'choices': [{'message': {'content': 'ADULT\ngrey hoodie'}}]}).encode(), 'application/json')

        urllib.request.urlopen = failing
        st, _, b, _ = s.post('/api/glance', {'image': IMG})
        self.assertEqual((st, b), (200, {'seen': 'grey hoodie'}))
        self.assertEqual(calls, list(self.mod.GLANCE_MODELS))


if __name__ == '__main__':
    unittest.main(verbosity=2)
