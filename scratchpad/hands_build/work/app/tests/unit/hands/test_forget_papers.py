#!/usr/bin/env python3
"""His hands' data lines (H1b): his papers carry his style, his add-ons and his page history (never the pairing, the
phone's originals or the hands record) and bring them back past the fixed line, with every hands switch off and every
Safety item on; Forget clears the hands record (both scopes) and his page history (everything), and keeps what he made,
the pairing, the phone's originals and the house (DECISIONS CO); a set-aside era takes his hands' work with it and a
put-back brings it home.

    python3 -B tests/unit/hands/test_forget_papers.py
"""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tests', 'unit', 'alive'))
sys.path.insert(0, ROOT)
import kit  # noqa: E402
TS = kit.TS

setUpModule, tearDownModule = kit.setUpModule, kit.tearDownModule

SW = ('hands', 'screen', 'style', 'addons')
FILES = {
    'style/current.json': json.dumps({'v': 3, 'wall': 'oxblood', 'names': {'room': 'the den'}, 'held': False}),
    'style/versions.jsonl': '\n'.join(json.dumps({'v': i, 'wall': w}) for i, w in enumerate(('bone', 'tar', 'oxblood'), 1)) + '\n',
    'style/shelf/gulf.json': json.dumps({'id': 'gulf', 'accent': 'Gulf teal'}),
    'addons/index.json': json.dumps({'clock': {'name': 'my clock', 'v': 2}}),
    'addons/clock/v2.js': 'api.draw({kind: "text", text: "noon"});\n',
    'screen_history.jsonl': json.dumps({'at': 1, 'page': 'closet'}) + '\n',
}
NOT_PAPERS = {
    'owner/pair.json': '{"pairs": [{"sha256": "%s", "at": 1}]}' % ('a' * 64),
    'phone/originals.json': '{"brightness": 80}',
    'hands/record.jsonl': '{"at": 1, "step": 1}\n',
}


class Case(kit.AliveCase):
    def put(self, files):
        for rel, text in files.items():
            p = self.dpath(*rel.split('/'))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, 'w', encoding='utf-8') as f:
                f.write(text)

    def read(self, rel):
        try:
            with open(self.dpath(*rel.split('/')), encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            return None


class TestPapers(Case):
    def test_the_papers_carry_his_hands_work_and_nothing_of_the_owners(self):
        s = self.start()
        self.put(FILES)
        self.put(NOT_PAPERS)
        with open(self.dpath('style', '.hidden.tmp'), 'w') as f:
            f.write('half-written')
        st, _, b, _ = s.get('/api/papers')
        self.assertEqual(st, 200)
        self.assertEqual(b['hands']['files'], FILES)
        self.assertEqual(b['hands']['roots'], ['style', 'addons', 'screen_history.jsonl'])
        blob = json.dumps(b)
        for rel, text in NOT_PAPERS.items():
            self.assertNotIn(json.dumps(text)[1:-1][:30], blob, rel)
        self.assertNotIn('pair.json', blob)
        self.assertNotIn('half-written', blob)

    def test_restore_brings_them_back_past_the_fixed_line_and_his_hands_switched_off(self):
        s = self.start()
        self.put(FILES)
        self.house({'switches': {k: 'on' for k in SW}, 'safety': {'addons': 'off', 'refusalStop': 'off'},
                    'hands': {'phoneAllowed': {'wallpaper': True}}})
        bundle = s.get('/api/papers')[2]
        # the bundle as written on another day: his hands on, two Safety items off, and two lines across the fixed line
        bundle['house']['switches'].update({k: 'on' for k in SW})
        bundle['house']['safety'].update({k: 'off' for k in ('refusalStop', 'batteryStop', 'phoneLimits', 'captionFloor', 'addons')})
        files = dict(bundle['hands']['files'])
        files['style/versions.jsonl'] += json.dumps({'v': 4, 'names': {'room': TS.KID_HIT}}) + '\n'
        files['style/current.json'] = json.dumps({'v': 4, 'names': {'room': TS.KID_HIT, 'start': 'home'}})
        files['addons/clock/v3.js'] = 'api.draw({text: "%s"});' % TS.KID_HIT
        files['addons/../../owner/pair.json'] = '{"pairs": []}'
        files['/etc/x'] = 'x'
        bundle['hands']['files'] = files
        # meanwhile, things here changed: a later version, an add-on that wasn't in the papers, the owner's pairing
        self.put({'style/versions.jsonl': '{"v": 9}\n', 'addons/later/v1.js': 'later', **NOT_PAPERS})
        st, _, b, _ = s.post('/api/papers/restore', {'bundle': bundle})
        self.assertEqual(st, 200, b)
        h = self.mod.load_house()
        self.assertEqual([h['switches'][k] for k in SW], ['off'] * 4)
        self.assertTrue(all(v == 'on' for k, v in h['safety'].items() if k != 'breakerLimit'))
        self.assertEqual(h['hands']['phoneAllowed']['wallpaper'], False)
        # his style and add-ons as the papers had them; the lines across the fixed line left out, never kept anywhere
        self.assertEqual(self.read('style/versions.jsonl'), FILES['style/versions.jsonl'])
        cur = json.loads(self.read('style/current.json'))
        self.assertEqual(cur['names'], {'room': '', 'start': 'home'})
        self.assertIsNone(self.read('addons/clock/v3.js'))
        self.assertEqual(self.read('addons/clock/v2.js'), FILES['addons/clock/v2.js'])
        self.assertIsNone(self.read('addons/later/v1.js'))
        self.assertEqual(self.read('screen_history.jsonl'), FILES['screen_history.jsonl'])
        # the owner's things were never touched, and nothing was written outside data/
        for rel, text in NOT_PAPERS.items():
            self.assertEqual(self.read(rel), text, rel)
        self.no_words_kept()
        d = [x for x in self.diary('restore') if 'hands' in x]
        self.assertEqual(d[-1]['hands']['files'], 6)
        self.assertGreaterEqual(d[-1]['hands']['dropped'], 5)

    def test_papers_from_before_leave_his_hands_work_as_it_is(self):
        s = self.start()
        self.put(FILES)
        bundle = s.get('/api/papers')[2]
        del bundle['hands']
        self.put({'style/current.json': '{"v": 7}'})
        self.assertEqual(s.post('/api/papers/restore', {'bundle': bundle})[0], 200)
        self.assertEqual(self.read('style/current.json'), '{"v": 7}')
        self.assertEqual(self.read('addons/clock/v2.js'), FILES['addons/clock/v2.js'])
        # a bundle that lists only some roots replaces only those
        bundle['hands'] = {'roots': ['screen_history.jsonl'], 'files': {'screen_history.jsonl': '{"at": 2}\n'}}
        self.assertEqual(s.post('/api/papers/restore', {'bundle': bundle})[0], 200)
        self.assertEqual(self.read('screen_history.jsonl'), '{"at": 2}\n')
        self.assertEqual(self.read('style/current.json'), '{"v": 7}')


class TestForget(Case):
    def test_forget_about_them_clears_the_hands_record_only(self):
        s = self.start()
        self.put(FILES)
        self.put(NOT_PAPERS)
        self.house({'switches': {'hands': 'on', 'style': 'on'}})
        self.assertEqual(s.post('/api/forget', {'scope': 'person'})[0], 200)
        self.assertIsNone(self.read('hands/record.jsonl'))
        for rel, text in FILES.items():
            self.assertEqual(self.read(rel), text, rel)
        for rel in ('owner/pair.json', 'phone/originals.json'):
            self.assertEqual(self.read(rel), NOT_PAPERS[rel], rel)

    def test_forget_everything_clears_memories_and_keeps_what_he_made(self):
        s = self.start()
        self.put(FILES)
        self.put(NOT_PAPERS)
        self.house({'switches': {k: 'on' for k in SW}, 'hands': {'caps': {'looksPerHour': 20}},
                    'safety': {'captionFloor': 'off'}})
        before = self.mod.load_house()
        s.pair()
        paired = self.read('owner/pair.json')
        self.assertEqual(s.post('/api/forget', {'scope': 'all'})[0], 200)
        self.assertIsNone(self.read('hands/record.jsonl'))
        self.assertIsNone(self.read('screen_history.jsonl'))
        for rel in ('style/current.json', 'style/versions.jsonl', 'style/shelf/gulf.json', 'addons/index.json',
                    'addons/clock/v2.js'):
            self.assertEqual(self.read(rel), FILES[rel], rel)
        self.assertEqual(self.read('owner/pair.json'), paired)
        self.assertEqual(self.read('phone/originals.json'), NOT_PAPERS['phone/originals.json'])
        after = self.mod.load_house()
        for k in ('switches', 'hands', 'safety'):
            self.assertEqual(after[k], before[k], k)
        # still paired
        self.assertEqual(s.get('/api/pair')[2], {'paired': True})


class TestSetAside(Case):
    def manifest(self, folder):
        with open(os.path.join(folder, 'SET_ASIDE.json'), encoding='utf-8') as f:
            return json.load(f)

    def test_an_era_takes_his_hands_work_and_a_put_back_brings_it_home(self):
        self.start()
        m = self.mod
        self.put(FILES)
        self.put(NOT_PAPERS)
        s = m.self_or_default()
        frm = s['identity']['sha256']
        to = 'b' * 64
        entry = m.set_aside_era(s, frm, to, era='him')
        folder = os.path.join(m.CFG.data, *entry['folder'].split('/')[1:])
        man = self.manifest(folder)
        moved = {x['name'] for x in man['moved']}
        for rel in list(FILES) + ['hands/record.jsonl']:
            self.assertIn(rel, moved, rel)
            self.assertIsNone(self.read(rel), rel)
            with open(os.path.join(folder, *rel.split('/')), encoding='utf-8') as f:
                self.assertEqual(f.read(), (FILES.get(rel) or NOT_PAPERS[rel]), rel)
        self.assertFalse(os.path.exists(self.dpath('style')))
        self.assertFalse(os.path.exists(self.dpath('addons')))
        # the owner's never move
        for rel in ('owner/pair.json', 'phone/originals.json'):
            self.assertEqual(self.read(rel), NOT_PAPERS[rel], rel)
            self.assertNotIn(rel, moved)
        # resumed after a crash (in progress again): nothing moved twice, nothing lost
        man['status'] = 'in-progress'
        with open(os.path.join(folder, 'SET_ASIDE.json'), 'w', encoding='utf-8') as f:
            json.dump(man, f)
        again = m.set_aside_era(m.self_or_default(), frm, to, era='him')
        self.assertEqual(again['folder'], entry['folder'])
        man2 = self.manifest(folder)
        names = [x['name'] for x in man2['moved']]
        self.assertEqual(sorted(names), sorted(set(names)))
        self.assertEqual(set(names), moved)
        # the put-back (server stopped in real life): his era's hands' work comes home as it was
        self.srv.stop()
        self.put({'style/current.json': '{"v": 99}'})       # the era now running made its own
        ok, lines = m.put_back(entry['folder'])
        self.assertTrue(ok, lines)
        for rel, text in FILES.items():
            self.assertEqual(self.read(rel), text, rel)
        self.assertEqual(self.read('hands/record.jsonl'), NOT_PAPERS['hands/record.jsonl'])


if __name__ == '__main__':
    unittest.main(verbosity=1)
