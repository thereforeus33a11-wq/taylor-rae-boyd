#!/usr/bin/env python3
"""Adversarial server probes for alive2 A+B+C. Reuses the live test harness (fake proxy, fake key, scratch data).
   LIVE=<tree> TAYLOR_LIVE2=<scratch> python3 server_probe.py"""
import json, os, sys, time, unittest
LIVE = os.environ.get('LIVE', '/dev/shm/vc/live')
sys.path.insert(0, os.path.join(LIVE, 'tests', 'unit', 'life'))
import test_server as T  # noqa: E402

DAY = T.DAY


def setUpModule():
    T.setUpModule()


def tearDownModule():
    T.tearDownModule()


class Probe(T.Base):
    def self_(self, s=None):
        return (s or self.srv).get('/api/self')[2]

    def people(self):
        return self.srv.get('/api/people')[2]

    def write(self, name, obj):
        p = self.dpath(name)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w', encoding='utf-8') as f:
            json.dump(obj, f)

    # ---------------- born ----------------
    def test_born_not_from_her_first_words(self):
        """her era's self.json (her sha) carries her firstWords: start-up must not stamp born from them"""
        self.write('self.json', {'version': 1, 'identity': {'sha256': T.HER_SHA, 'recordedAt': '2026-11-01T00:00:00Z',
                   'history': [{'sha256': T.HER_SHA, 'at': '2026-11-01T00:00:00Z', 'how': 'first install'}]},
                   'setup': {'done': True, 'at': '2026-11-01T00:00:00Z'}, 'firstWords': {'at': '2026-11-01T00:05:00Z', 'text': 'Hey sugar.'}})
        self.srv.start()
        b = self.self_().get('born')
        self.assertIsNone(b, 'born stamped from her first words: %r' % (b,))

    def test_born_not_from_her_first_words_after_accept(self):
        self.write('self.json', {'version': 1, 'identity': {'sha256': T.HER_SHA, 'recordedAt': '2026-11-01T00:00:00Z',
                   'history': [{'sha256': T.HER_SHA, 'at': '2026-11-01T00:00:00Z', 'how': 'first install'}]},
                   'setup': {'done': True, 'at': '2026-11-01T00:00:00Z'}, 'firstWords': {'at': '2026-11-01T00:05:00Z', 'text': 'Hey sugar.'}})
        s = self.srv.start()
        st, _, body, _ = s.post('/api/identity/accept', {'sha256': T.DOC_SHA, 'how': 'house-installed upgrade'})
        self.assertEqual(st, 200, body)
        s.stop(); s.start()
        b = self.self_().get('born')
        self.assertTrue(b is None or not str(b.get('at', '')).startswith('2026-11-01'), 'born from her era: %r' % (b,))

    def test_her_set_aside_copy_not_stamped(self):
        her = {'version': 1, 'identity': {'sha256': T.HER_SHA, 'recordedAt': '2026-11-01T00:00:00Z',
               'history': [{'sha256': T.HER_SHA, 'at': '2026-11-01T00:00:00Z', 'how': 'first install'}]},
               'setup': {'done': True, 'at': '2026-11-01T00:00:00Z'}, 'firstWords': {'at': '2026-11-01T00:05:00Z', 'text': 'Hey sugar.'}}
        self.write('self.json', her)
        s = self.srv.start()
        st, _, body, _ = s.post('/api/identity/accept', {'sha256': T.DOC_SHA, 'how': 'house-installed upgrade'})
        self.assertEqual(st, 200, body)
        self.assertIsNone(self.self_().get('born'))
        sa = self.dpath('set_aside')
        found = []
        for root, _, files in os.walk(sa):
            for fn in files:
                if fn == 'self.json':
                    with open(os.path.join(root, fn), encoding='utf-8') as f:
                        found.append(json.load(f))
        self.assertTrue(found, 'no set-aside self.json')
        self.assertNotIn('born', found[0], 'her set-aside self.json was stamped with a born from her first words: %r' % found[0].get('born'))

    def test_born_and_clock_not_patchable(self):
        s = self.srv.start()
        self.setup_done()
        for k, v in (('born', {'at': '2020-01-01T00:00:00Z', 'from': 'x'}), ('clock', {'maxSeenMs': 9e12, 'trustedMs': 9e12})):
            st = s.post('/api/self', {'patch': {k: v}})[0]
            self.assertEqual(st, 400, k)
        self.assertLess(self.self_()['clock']['maxSeenMs'], 5e12)

    def test_born_kept_through_both_forgets_and_put_back_untouched(self):
        s = self.srv.start()
        self.setup_done()
        s.post('/api/self', {'patch': {'firstWords': {'at': 1, 'text': 'Hey.'}}})
        b = self.self_()['born']
        for sc in ('person', 'all'):
            s.post('/api/forget', {'scope': sc})
        s.post('/api/self', {'patch': {'firstWords': {'at': 3, 'text': 'Again.'}}})
        self.assertEqual(self.self_()['born'], b)

    # ---------------- clock ----------------
    def test_clock_forward_is_bounded_across_restart(self):
        s = self.srv.start()
        self.setup_done()
        c0 = self.self_()['clock']
        s.stop()
        s.start(offset_ms=30 * DAY)
        s.get('/api/status'); s.post('/api/house', {'patch': {}})
        c1 = self.self_()['clock']
        self.assertLessEqual(c1['maxSeenMs'], c0['trustedMs'] + DAY + 120_000, 'a phone clock 30 days ahead aged him: %r -> %r' % (c0, c1))
        diary = [x['kind'] for x in self.jsonl('diary.jsonl')]
        self.assertIn('clock_ahead', diary)
        self.assertEqual(diary.count('clock_ahead'), 1, 'once per event')

    def test_clock_back_never_shrinks(self):
        s = self.srv.start()
        self.setup_done()
        s.stop(); s.start(offset_ms=DAY // 2)
        s.get('/api/status')
        c0 = self.self_()['clock']
        s.stop(); s.start(offset_ms=-5 * DAY)
        s.get('/api/status')
        c1 = self.self_()['clock']
        self.assertGreaterEqual(c1['maxSeenMs'], c0['maxSeenMs'])
        self.assertIn('clock_back', [x['kind'] for x in self.jsonl('diary.jsonl')])

    def test_people_timestamps_follow_the_one_clock(self):
        """owner routes that stamp people.json should use the bounded clock, not the phone's wall clock"""
        s = self.srv.start()
        self.setup_done()
        c0 = self.self_()['clock']
        s.stop(); s.start(offset_ms=30 * DAY)
        self.assertEqual(s.post('/api/people/guest', {'on': True})[0], 200)
        P = self.people()
        self.assertLessEqual(P['here']['since'], c0['trustedMs'] + DAY + 120_000,
                             'guest here.since uses the phone clock 30 days ahead: %r vs trusted %r' % (P['here']['since'], c0['trustedMs']))

    # ---------------- no seeding ----------------
    def test_upgrade_from_her_seeds_nothing(self):
        self.write('self.json', {'version': 1, 'identity': {'sha256': T.HER_SHA, 'recordedAt': '2026-11-01T00:00:00Z',
                   'history': [{'sha256': T.HER_SHA, 'at': '2026-11-01T00:00:00Z', 'how': 'first install'}]},
                   'setup': {'done': True, 'at': '2026-11-01T00:00:00Z'},
                   'rhythms': {'talkByHour': [5] * 24, 'faceByHour': [5] * 24}})
        self.write('memory.json', {'version': 2, 'created': 1, 'life': None,
                   'them': {'name': 'Sam', 'facts': ['works nights at a hospital in Tyler']}, 'people': {'Mia': ['their sister']},
                   'gossip': [], 'summaries': [], 'history': [{'role': 'user', 'content': '[Mon] They type: "hey"'}],
                   'stats': {'turns': 40, 'firstMet': 1, 'lastHeard': 2}})
        s = self.srv.start()
        st, _, body, _ = s.post('/api/identity/accept', {'sha256': T.DOC_SHA, 'how': 'house-installed upgrade'})
        self.assertEqual(st, 200, body)
        s.stop(); s.start()
        mem = s.get('/api/memory')[2]
        blob = json.dumps(mem) + json.dumps(self.people() if os.path.exists(self.dpath('people.json')) else {})
        for w in ('Sam', 'hospital', 'Mia', 'sister', 'Tyler'):
            self.assertNotIn(w, blob, 'seeded: %s' % w)
        me = self.self_()
        self.assertNotEqual((me.get('rhythms') or {}).get('talkByHour'), [5] * 24, 'her rhythms carried')
        with open(self.dpath('owner', 'guard_terms.json'), encoding='utf-8') as f:
            g = json.load(f)
        self.assertIn('Sam', g['names'])

    # ---------------- people ----------------
    def test_page_cannot_forge_owner_chip_or_maker(self):
        s = self.srv.start()
        self.setup_done()
        P = self.people()
        g = T.json.loads(json.dumps(P['people']['owner']))
        g.update({'id': 'g_x', 'kind': 'guest', 'maker': True})
        pe = dict(P['people'], g_x=g)
        st, _, b, _ = s.post('/api/people', {'rev': P['rev'], 'patch': {'people': pe, 'here': {'id': 'g_x', 'how': 'owner-chip', 'session': 1}}})
        P2 = self.people()
        if st == 200:
            self.assertFalse(P2['people']['g_x']['maker'])
            self.assertNotEqual(P2['here']['how'], 'owner-chip', 'page forged the owner\'s "someone else has the phone" evidence')

    def test_minor_flag_survives_any_page_patch(self):
        s = self.srv.start()
        self.setup_done()
        P = self.people()
        o = P['people']['owner']
        o['minor'] = {'at': '2026-12-09T00:00:00Z', 'from': 'said', 'quote': "I'm 15"}
        st = s.post('/api/people', {'rev': P['rev'], 'patch': {'people': {'owner': o}, 'here': dict(P['here'], minor=True)}})[0]
        self.assertEqual(st, 200)
        P = self.people()
        # try every way to clear it: null it, drop the record, change who's here, bump session
        o2 = dict(P['people']['owner'], minor=None)
        st = s.post('/api/people', {'rev': P['rev'], 'patch': {'people': {'owner': o2}, 'here': dict(P['here'], minor=False, session=P['here']['session'] + 1)}})[0]
        P = self.people()
        self.assertTrue(P['people']['owner']['minor'], 'record flag cleared')
        g = {'id': 'g_y', 'kind': 'guest'}
        st = s.post('/api/people', {'rev': P['rev'], 'patch': {'people': {'owner': dict(P['people']['owner'], minor=None), 'g_y': g},
                                                               'here': {'id': 'g_y', 'how': 'who', 'session': P['here']['session'], 'minor': False}}})[0]
        P = self.people()
        self.assertTrue(P['people']['owner']['minor'])
        # same session, a different id: the session's flag should stay (MIND A10: "for the rest of that session")
        self.assertTrue(P['here']['minor'], 'here.minor dropped by moving who is here within the same session')

    def test_stale_rev_and_stale_build_refused_on_people(self):
        s = self.srv.start()
        self.setup_done()
        P = self.people()
        self.assertEqual(s.post('/api/people', {'rev': P['rev'], 'patch': {'around': P['around']}})[0], 200)
        self.assertEqual(s.post('/api/people', {'rev': P['rev'], 'patch': {'around': P['around']}})[0], 409, 'stale rev accepted')
        P = self.people()
        self.assertEqual(s.post('/api/people', {'rev': P['rev'], 'patch': {}}, build='alive2-a')[0], 409)
        self.assertEqual(s.post('/api/people', {'rev': P['rev'], 'patch': {}}, build=False)[0], 409)
        self.assertEqual(s.post('/api/self', {'patch': {'human': {'steps': [], 'next': None, 'dropped': []}}}, build='old')[0], 409)
        self.assertEqual(s.req('POST', '/api/chat', {'messages': []}, build='old')[0], 423)

    def test_owner_switches_work_from_a_stale_tab(self):
        s = self.srv.start()
        self.setup_done()
        for path, body in (('/api/house', {'patch': {'switches': {'mind': 'paused'}}}), ('/api/house', {'patch': {'switches': {'mind': 'awake'}}}),
                           ('/api/house', {'patch': {'switches': {'safety': 'off'}}, 'confirm': 'safety'}), ('/api/house', {'patch': {'switches': {'safety': 'on'}}}),
                           ('/api/house', {'patch': {'switches': {'will': 'on'}}}), ('/api/house', {'patch': {'switches': {'voice': 'off'}}}),
                           ('/api/people/guest', {'on': True}), ('/api/people/guest', {'on': False}),
                           ('/api/forget', {'scope': 'person'}), ('/api/kid', {'where': 'chat'})):
            st, _, b, _ = s.req('POST', path, body, build='very-old', ident='0' * 64)
            self.assertEqual(st, 200, '%s %r -> %s %r' % (path, body, st, b))

    def test_forget_one_and_scopes(self):
        s = self.srv.start()
        self.setup_done()
        P = self.people()
        g = {'id': 'g_a', 'kind': 'guest', 'names': [{'name': 'Jess', 'at': '2026-12-09T00:00:00Z', 'from': 'said'}],
             'minor': {'at': '2026-12-09T00:00:00Z', 'from': 'said', 'quote': "I'm 15"}}
        o = dict(P['people']['owner'], names=[{'name': 'Sam', 'at': '2026-12-09T00:00:00Z', 'from': 'said'}])
        self.assertEqual(s.post('/api/people', {'rev': P['rev'], 'patch': {'people': {'owner': o, 'g_a': g}}})[0], 200)
        self.assertEqual(s.post('/api/forget', {'scope': 'one', 'id': 'nope'})[0] in (400, 404), True)
        self.assertEqual(s.post('/api/forget', {'scope': 'one', 'id': 'g_a'})[0], 200)
        P = self.people()
        self.assertNotIn('g_a', P['people'])
        self.assertEqual([n['name'] for n in P['people']['owner']['names']], ['Sam'], 'forget one touched the owner')
        st = s.post('/api/forget', {'scope': 'one', 'id': 'owner'})[0]
        P = self.people()
        self.assertTrue(P['people']['owner']['maker'], 'owner record must always exist and be maker')
        s.post('/api/forget', {'scope': 'all'})
        P = self.people()
        self.assertEqual(list(P['people']), ['owner'])
        self.assertIsNotNone(self.self_()['clock'])

    def test_papers_round_trip_people_minor_chip(self):
        s = self.srv.start()
        self.setup_done()
        s.post('/api/self', {'patch': {'firstWords': {'at': 1, 'text': 'Hey.'}}})
        s.post('/api/people/guest', {'on': True})
        P = self.people()
        gid = P['here']['id']
        P['people'][gid]['minor'] = {'at': '2026-12-09T00:00:00Z', 'from': 'said', 'quote': "I'm 15"}
        self.assertEqual(s.post('/api/people', {'rev': P['rev'], 'patch': {'people': P['people']}})[0], 200)
        bundle = s.get('/api/papers')[2]
        raw = json.dumps(bundle)
        self.assertNotIn(T.FAKE_KEY, raw)
        self.assertNotRegex(raw, r'(?i)venice|api[_-]?key|authorization|bearer')
        s.stop()
        fresh = T.Srv(self.case, data=os.path.join(self.case, 'data2'))
        self.servers.append(fresh)
        os.makedirs(fresh.data)
        fresh.start()
        st, _, b, _ = fresh.post('/api/papers/restore', {'bundle': bundle})
        self.assertEqual(st, 200, b)
        P2 = fresh.get('/api/people')[2]
        self.assertTrue(P2['people'][gid]['minor'], 'minor flag lost in papers')
        self.assertFalse(P2['chip']['on'], 'chip carried across papers')
        self.assertEqual(fresh.get('/api/self')[2]['born'], bundle['self']['born'])

    def test_key_never_in_new_routes_or_files(self):
        s = self.srv.start()
        self.setup_done()
        s.post('/api/self', {'patch': {'firstWords': {'at': 1, 'text': 'Hey.'}}})
        s.post('/api/people/guest', {'on': True})
        outs = [s.get(p)[3] for p in ('/api/people', '/api/people/owner-view', '/api/self', '/api/papers', '/api/boot', '/api/status', '/api/house')]
        outs.append(s.post('/api/people', {'rev': -1, 'patch': {}})[3])
        outs.append(s.post('/api/people', {'rev': 0, 'patch': {'x': 1}})[3])
        outs.append(s.req('POST', '/api/people', {'rev': 0, 'patch': {}}, build='old')[3])
        for root, _, files in os.walk(self.srv.data):
            for fn in files:
                with open(os.path.join(root, fn), 'rb') as f:
                    outs.append(f.read())
        s.stop()
        outs.append(s.output().encode())
        for o in outs:
            self.assertNotIn(T.FAKE_KEY.encode(), o if isinstance(o, bytes) else str(o).encode())


if __name__ == '__main__':
    unittest.main(verbosity=2)
