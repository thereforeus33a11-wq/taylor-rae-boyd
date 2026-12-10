#!/usr/bin/env python3
"""His add-ons' store (hands/addons.py, H7): data/addons/index.json and each version's code, the limits (12 add-ons,
16 KB each, the last 50 versions, removed kept 30 days, 3 widgets in his corner, one theme worn), the owner's six
operations with the fact his page tells him, all_off (Reset to plain), and the three routes behind the pairing.
Scratch data under LIVE2/testdata.
    python3 -B tests/unit/hands/test_addons.py
"""
import json
import os
import shutil
import sys
import time
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tests', 'unit', 'alive'))
sys.path.insert(0, ROOT)
from hands import addons as A  # noqa: E402
import kit  # noqa: E402

LIVE2 = os.environ.get('TAYLOR_LIVE2') or os.path.join(ROOT, '..', 'live2')
TESTDATA = os.path.join(os.path.abspath(LIVE2), 'testdata')
RUN = os.path.join(TESTDATA, 'h7_addons_%d_%d' % (int(time.time()), os.getpid()))
T0 = 1_765_000_000_000
DAY = 24 * 3600_000
CLOCK = 'widget({ draw(api) { return api.text(api.now().h + ":" + api.now().m); } });'


def setUpModule():
    os.makedirs(RUN, exist_ok=True)
    kit.setUpModule()


def tearDownModule():
    kit.tearDownModule()
    if RUN.startswith(TESTDATA + os.sep) and os.path.isdir(RUN):
        shutil.rmtree(RUN)


_n = [0]


def store():
    """A store on a scratch data folder, with a ctx that records what it broadcasts and writes to the diary."""
    _n[0] += 1
    data = os.path.join(RUN, 'data%d' % _n[0])
    os.makedirs(data)
    ctx = types.SimpleNamespace(dp=lambda *p: os.path.join(data, *p), now_ms=lambda: T0, events=[], lines=[])
    ctx.broadcast = lambda e, d: ctx.events.append((e, json.loads(json.dumps(d))))
    ctx.diary = lambda o: ctx.lines.append(o)
    return A.init(ctx), ctx, data


class TestStore(unittest.TestCase):
    def test_save_writes_index_and_version_files(self):
        s, ctx, data = store()
        self.assertEqual(s.index(), {})
        self.assertEqual(s.save('witching-hour', 'widget', 'witching hour', CLOCK, why='2 am gets a sign', frm='clock'), {'v': 1})
        self.assertEqual(s.save('witching-hour', 'widget', 'witching hour', CLOCK + '\n// two', why='again'), {'v': 2})
        idx = s.index()
        e = idx['witching-hour']
        self.assertEqual((e['kind'], e['name'], e['from'], e['v'], e['versions'], e['live'], e['waiting'], e['removed']),
                         ('widget', 'witching hour', 'clock', 2, [1, 2], False, False, None))
        self.assertEqual((e['why'], e['changed'], e['by'], e['lastError']), ('again', T0, 'him', None))
        with open(os.path.join(data, 'addons', 'witching-hour', 'v0001.js'), encoding='utf-8') as f:
            self.assertEqual(f.read(), CLOCK)
        self.assertEqual(s.source('witching-hour'), CLOCK + '\n// two')
        self.assertEqual(s.source('witching-hour', 1), CLOCK)
        self.assertEqual(s.source('witching-hour', '1'), CLOCK)
        for bad in (3, 0, 'x', None):
            if bad is not None:
                self.assertIsNone(s.source('witching-hour', bad))
        self.assertIsNone(s.source('nobody'))
        # the file names fit what his papers carry (serve.py _PAPERS_HANDS_NAME), and nothing else is in the folder
        m = kit.TS.load_serve('taylor_serve_addons_papers')
        for dp, _, fs in os.walk(os.path.join(data, 'addons')):
            for f in fs:
                rel = os.path.relpath(os.path.join(dp, f), data).replace(os.sep, '/')
                self.assertTrue(m._PAPERS_HANDS_NAME.match(rel), rel)
        self.assertFalse([f for f in os.listdir(os.path.join(data, 'addons')) if f.endswith('.tmp')])

    def test_names_and_kinds_and_ids(self):
        s, _, _ = store()
        for aid in ('', 'Big', '-x', 'a' * 41, '../x', 'a/b', 'a.b', 'x y', None):
            self.assertEqual(s.save(aid, 'widget', 'n', CLOCK), {'refused': True, 'reason': 'id'}, aid)
        self.assertEqual(s.save('a', 'gadget', 'n', CLOCK), {'refused': True, 'reason': 'kind'})
        self.assertEqual(s.save('a', 'widget', ' ‮\u0000 ', CLOCK), {'refused': True, 'reason': 'name'})
        self.assertEqual(s.save('a', 'widget', 'n', None), {'refused': True, 'reason': 'code'})
        self.assertEqual(s.save('a', 'widget', 'my‮ clock\n' + 'x' * 80, CLOCK), {'v': 1})
        self.assertEqual(s.index()['a']['name'], 'my clock ' + 'x' * 31)
        self.assertEqual(s.save('a', 'theme', 'n', CLOCK), {'refused': True, 'reason': 'kind'}, 'one kind for life')

    def test_16_kb_each_counted_in_bytes(self):
        s, _, _ = store()
        self.assertEqual(s.save('a', 'widget', 'n', 'x' * 16384), {'v': 1})
        self.assertEqual(s.save('a', 'widget', 'n', 'x' * 16385), {'refused': True, 'reason': 'size'})
        self.assertEqual(s.save('b', 'widget', 'n', 'é' * 8193), {'refused': True, 'reason': 'size'}, 'two bytes each')
        self.assertEqual(s.save('b', 'widget', 'n', 'é' * 8192), {'v': 1})

    def test_12_add_ons_removed_ones_not_counted(self):
        s, _, _ = store()
        for i in range(12):
            self.assertEqual(s.save('a%d' % i, 'widget', 'n', CLOCK), {'v': 1})
        self.assertEqual(s.save('a12', 'widget', 'n', CLOCK), {'refused': True, 'reason': 'count'})
        self.assertEqual(s.save('a3', 'widget', 'n', CLOCK), {'v': 2}, 'a new version of one he has is fine')
        self.assertEqual(s.owner('remove', 'a0')[0], 200)
        self.assertEqual(s.save('a12', 'widget', 'n', CLOCK), {'v': 1})
        self.assertEqual(s.save('a0', 'widget', 'n', CLOCK), {'refused': True, 'reason': 'removed'})
        # restoring past twelve is refused
        self.assertEqual(s.owner('restore', 'a0'), (409, {'error': 'twelve add-ons already'}))

    def test_the_last_50_versions_kept_and_the_one_in_use(self):
        s, _, data = store()
        for i in range(1, 56):
            self.assertEqual(s.save('a', 'widget', 'n', CLOCK + '//%d' % i), {'v': i})
        e = s.index()['a']
        self.assertEqual(e['versions'], list(range(6, 56)))
        self.assertEqual(sorted(os.listdir(os.path.join(data, 'addons', 'a'))), ['v%04d.js' % i for i in range(6, 56)])
        self.assertIsNone(s.source('a', 5))
        self.assertEqual(s.source('a', 6), CLOCK + '//6')
        # back one version, then keep saving: the one in use is never dropped
        for _ in range(3):
            self.assertEqual(s.owner('back', 'a')[0], 200)
        self.assertEqual(s.index()['a']['v'], 52)
        for i in range(56, 120):
            s.save('a', 'widget', 'n', CLOCK + '//%d' % i)
        e = s.index()['a']
        self.assertEqual(len(e['versions']), 50)
        self.assertEqual(e['v'], 119)

    def test_removed_kept_30_days_then_gone(self):
        s, ctx, data = store()
        s.save('a', 'widget', 'n', CLOCK)
        s.save('b', 'widget', 'n', CLOCK)
        self.assertEqual(s.owner('remove', 'a')[0], 200)
        self.assertEqual(s.index(now=T0 + 30 * DAY - 1)['a']['removed'], T0)
        self.assertEqual(s.source('a'), CLOCK, 'still there to view and restore')
        idx = s.index(now=T0 + 30 * DAY)
        self.assertNotIn('a', idx)
        self.assertIn('b', idx)
        self.assertFalse(os.path.exists(os.path.join(data, 'addons', 'a')))
        self.assertTrue(os.path.exists(os.path.join(data, 'addons', 'b', 'v0001.js')))

    def test_put_up_the_corner_holds_three_and_one_theme_is_worn(self):
        s, _, _ = store()
        for i in range(4):
            s.save('w%d' % i, 'widget', 'n', CLOCK)
        for i in range(3):
            self.assertEqual(s.put_up('w%d' % i, True), {'live': True})
        self.assertEqual(s.put_up('w3', True), {'refused': True, 'reason': 'corner'})
        self.assertEqual(sorted(e['slot'] for e in s.index().values() if e['live']), [1, 2, 3])
        self.assertEqual(s.put_up('w1', False), {'live': False})
        self.assertEqual(s.put_up('w3', True), {'live': True})
        self.assertEqual(s.index()['w3']['slot'], 2, 'the free slot')
        s.save('t1', 'theme', 'day', 'theme({style(){return {}}})')
        s.save('t2', 'theme', 'night', 'theme({style(){return {}}})')
        s.put_up('t1', True)
        s.put_up('t2', True)
        idx = s.index()
        self.assertEqual((idx['t1']['live'], idx['t2']['live']), (False, True))
        self.assertEqual(s.worn_theme(), 't2')
        s.put_up('t2', False)
        self.assertIsNone(s.worn_theme())
        s.put_up('t2', True)
        # the owner asked to see new ones first
        s.save('tool', 'tool', 'dice', 'tool({draw(){}})')
        self.assertEqual(s.put_up('tool', True, ask=True), {'waiting': True})
        self.assertEqual((s.index()['tool']['live'], s.index()['tool']['waiting']), (False, True))
        self.assertEqual(s.put_up('nope', True), {'refused': True, 'reason': 'missing'})

    def test_last_error(self):
        s, _, _ = store()
        s.save('a', 'widget', 'n', CLOCK)
        self.assertTrue(s.set_error('a', 'line 9 broke:\n"now" isn\'t set here'))
        self.assertEqual(s.index()['a']['lastError'], 'line 9 broke: "now" isn\'t set here')
        s.set_error('a', None)
        self.assertIsNone(s.index()['a']['lastError'])
        self.assertFalse(s.set_error('b', 'x'))

    def test_a_bad_index_file_reads_as_empty_and_bad_entries_are_skipped(self):
        s, _, data = store()
        os.makedirs(os.path.join(data, 'addons'))
        with open(os.path.join(data, 'addons', 'index.json'), 'w') as f:
            f.write('{nope')
        self.assertEqual(s.index(), {})
        with open(os.path.join(data, 'addons', 'index.json'), 'w') as f:
            json.dump({'../x': {'kind': 'widget'}, 'ok': {'kind': 'widget', 'v': 1, 'versions': [1]}, 'b': {'kind': 'gadget'},
                       'c': [1]}, f)
        self.assertEqual(list(s.index()), ['ok'])


class TestOwner(unittest.TestCase):
    def setUp(self):
        self.s, self.ctx, _ = store()
        self.s.save('clock', 'widget', 'witching hour', CLOCK)
        self.s.save('clock', 'widget', 'witching hour', CLOCK + '//2')
        self.s.put_up('clock', True)

    def fact(self, key):
        return {'key': key, 'fills': {'kind': 'widget', 'name': 'witching hour'}}

    def test_each_op_answers_the_index_and_his_fact_and_tells_the_page(self):
        s, ctx = self.s, self.ctx
        st, b = s.owner('off', 'clock')
        self.assertEqual((st, b['fact'], b['index']['clock']['live']), (200, self.fact('addon_off'), False))
        self.assertEqual(ctx.events[-1], ('addons', {'index': b['index'], 'fact': self.fact('addon_off')}))
        self.assertEqual(ctx.lines[-1], {'kind': 'addon', 'op': 'off', 'id': 'clock', 'v': 2, 'by': 'owner', 'at': T0})
        st, b = s.owner('back', 'clock')
        self.assertEqual((st, b['fact'], b['index']['clock']['v']), (200, self.fact('addon_back'), 1))
        self.assertEqual(s.owner('back', 'clock'), (409, {'error': 'no earlier version'}))
        st, b = s.owner('remove', 'clock')
        self.assertEqual((st, b['fact'], b['index']['clock']['removed']), (200, self.fact('addon_remove'), T0))
        self.assertEqual(s.owner('remove', 'clock')[0], 409)
        st, b = s.owner('restore', 'clock')
        self.assertEqual((st, 'fact' in b, b['index']['clock']['removed'], b['index']['clock']['live']), (200, False, None, False))
        self.assertEqual(ctx.events[-1], ('addons', {'index': b['index']}))
        self.assertEqual(s.owner('restore', 'clock')[0], 409)

    def test_approve_and_decline_what_waits(self):
        s = self.s
        s.put_up('clock', False)
        self.assertEqual(s.owner('approve', 'clock'), (409, {'error': 'not waiting'}))
        s.put_up('clock', True, ask=True)
        st, b = s.owner('approve', 'clock')
        self.assertEqual((st, b['fact'], b['index']['clock']['live'], b['index']['clock']['waiting']), (200, self.fact('addon_ok'), True, False))
        s.put_up('clock', False)
        s.put_up('clock', True, ask=True)
        st, b = s.owner('decline', 'clock')
        self.assertEqual((st, b['fact'], b['index']['clock']['live'], b['index']['clock']['waiting']), (200, self.fact('addon_no'), False, False))
        # his corner filled up while it waited: approving a fourth widget is refused, and it keeps waiting
        self.assertEqual(s.put_up('clock', True, ask=True), {'waiting': True})
        for i in range(3):
            s.save('w%d' % i, 'widget', 'n', CLOCK)
            s.put_up('w%d' % i, True)
        self.assertEqual(s.owner('approve', 'clock'), (409, {'error': 'his corner holds three'}))
        self.assertTrue(s.index()['clock']['waiting'])
        self.assertEqual(s.put_up('clock', True, ask=True), {'refused': True, 'reason': 'corner'})

    def test_bad_ops(self):
        self.assertEqual(self.s.owner('delete', 'clock')[0], 400)
        self.assertEqual(self.s.owner(None, 'clock')[0], 400)
        self.assertEqual(self.s.owner('off', 'nobody'), (404, {'error': 'no such add-on'}))
        self.assertEqual(self.s.owner('off', None)[0], 404)

    def test_all_off_keeps_them_on_his_bench(self):
        s, ctx = self.s, self.ctx
        s.save('t', 'theme', 'night', 'theme({style(){return {}}})')
        s.put_up('t', True)
        s.save('idle', 'tool', 'dice', 'tool({draw(){}})')
        n = len(ctx.events)
        self.assertEqual(sorted(s.all_off('owner')), ['clock', 't'])
        idx = s.index()
        self.assertEqual([k for k, e in idx.items() if e['live']], [])
        self.assertEqual(sorted(idx), ['clock', 'idle', 't'], 'kept')
        self.assertEqual(s.source('clock'), CLOCK + '//2')
        self.assertEqual(ctx.events[n:], [('addons', {'index': idx})])
        self.assertEqual(ctx.lines[-1], {'kind': 'addon', 'op': 'all_off', 'ids': ['clock', 't'], 'by': 'owner', 'at': T0})
        self.assertEqual(s.all_off('owner'), [])
        self.assertEqual(len(ctx.events), n + 1, 'nothing to say the second time')

    def test_no_words_of_his_in_the_diary_or_the_event(self):
        s, ctx = self.s, self.ctx
        s.save('clock', 'widget', 'witching hour', CLOCK, why='2 am gets a sign')
        s.owner('off', 'clock')
        self.assertNotIn('witching', json.dumps(ctx.lines))
        self.assertNotIn('2 am', json.dumps(ctx.lines))
        self.assertNotIn('api.now', json.dumps(ctx.events), 'no code goes out with the index')


class TestRoutes(kit.AliveCase):
    """The three routes in serve.py's gate: the pairing first, no switch (the owner reads and acts while Hands is off)."""

    def setUp(self):
        super().setUp()
        self.s = self.start()
        self.s.pair()
        self.X = self.mod.HANDS.addons
        self.X.save('clock', 'widget', 'witching hour', CLOCK)
        self.X.save('clock', 'widget', 'witching hour', CLOCK + '//2')
        self.X.put_up('clock', True)

    def test_they_are_mounted_with_the_plans_opts(self):
        R = self.mod.HANDS.routes
        self.assertEqual(R[('GET', '/api/addons')][1], {'pair': True})
        self.assertEqual(R[('GET', '/api/addons/source')][1], {'pair': True})
        self.assertEqual(R[('POST', '/api/addons/owner')][1], {'pair': True})
        self.assertIn('/api/addons/owner', self.mod.FENCE_EXEMPT)

    def test_reading_with_the_pairing_and_not_without(self):
        st, _, b, _ = self.s.req('GET', '/api/addons')
        self.assertEqual((st, sorted(b['index']), b['index']['clock']['v']), (200, ['clock'], 2))
        st, _, b, _ = self.s.req('GET', '/api/addons/source?id=clock&v=1')
        self.assertEqual((st, b), (200, {'id': 'clock', 'v': 1, 'code': CLOCK}))
        st, _, b, _ = self.s.req('GET', '/api/addons/source?id=clock')
        self.assertEqual((st, b['v'], b['code']), (200, 2, CLOCK + '//2'))
        for q in ('id=clock&v=9', 'id=nobody', 'id=../index.json', 'v=1', 'id=clock&v=x'):
            self.assertEqual(self.s.req('GET', '/api/addons/source?' + q)[0], 404, q)
        for p in ('/api/addons', '/api/addons/source?id=clock'):
            self.assertEqual(self.s.req('GET', p, owner=False)[0:3:2], (403, {'error': 'pair'}), p)
        # with every hands switch off the owner still reads
        self.house({'switches': {'hands': 'off', 'addons': 'off'}})
        self.assertEqual(self.s.req('GET', '/api/addons')[0], 200)
        # the store itself is never served as a file
        for p in ('/data/addons/index.json', '/data/addons/clock/v0001.js'):
            self.assertEqual(self.s.req('GET', p)[0], 404, p)

    def test_the_owners_ops_from_any_tab_and_his_fact_over_the_stream(self):
        stale = {'X-Taylor-Build': 'alive2-z', 'Content-Type': 'application/json'}
        st, _, b, _ = self.s.req('POST', '/api/addons/owner', {'op': 'off', 'id': 'clock'}, headers=stale)
        self.assertEqual((st, b['fact'], b['index']['clock']['live']),
                         (200, {'key': 'addon_off', 'fills': {'kind': 'widget', 'name': 'witching hour'}}, False))
        self.assertEqual([d for e, d in self.bc if e == 'addons'][-1], {'index': b['index'], 'fact': b['fact']})
        self.assertEqual(self.diary('addon')[-1]['op'], 'off')
        st, _, b, _ = self.s.req('POST', '/api/addons/owner', {'op': 'off', 'id': 'clock'}, headers=stale, owner=False)
        self.assertEqual((st, b), (403, {'error': 'pair'}))
        # while he's paused and while Hands is off, the owner's ops go on
        self.house({'switches': {'mind': 'paused', 'hands': 'off'}})
        self.assertEqual(self.s.req('POST', '/api/addons/owner', {'op': 'back', 'id': 'clock'}, headers=stale)[0], 200)
        self.assertEqual(self.s.req('POST', '/api/addons/owner', {'op': 'nope', 'id': 'clock'}, headers=stale)[0], 400)
        self.assertEqual(self.s.req('POST', '/api/addons/owner', [1], headers=stale)[0], 400)

    def test_all_off_through_the_mount(self):
        self.assertEqual(self.mod.HANDS.addons.all_off('owner'), ['clock'])
        self.assertFalse(self.X.index()['clock']['live'])


if __name__ == '__main__':
    unittest.main()
