#!/usr/bin/env python3
"""His Permissions page (A5, review M21): each probe with the stubs present, missing, failing and hanging; a switch off
is `off` with no probe; the confirm items; Check again; Node under 20; and the freeze detector.

    python3 -B tests/unit/alive/test_perms.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402
from kit import TS  # noqa: E402

setUpModule, tearDownModule = kit.setUpModule, kit.tearDownModule
from alive import perms as PM  # noqa: E402

MIN = 60_000


class TestPerms(kit.AliveCase):
    def setUp(self):
        super().setUp()
        self.nd = os.path.join(self.case, 'fakenode')
        os.makedirs(self.nd, exist_ok=True)
        self.node('v22.1.0')
        os.environ['PATH'] = self.nd + os.pathsep + os.environ['PATH']
        os.environ['TAYLOR_PROBE_TIMEOUT_S'] = '1'
        self.P = self.A.perms

    def node(self, version):
        p = os.path.join(self.nd, 'node')
        with open(p, 'w') as f:
            f.write('#!/bin/sh\necho %s\n' % version)
        os.chmod(p, 0o755)

    def items(self, force=True):
        return {i['id']: i for i in self.P.view(force=force)['items']}

    def test_every_row_is_listed(self):
        self.start()
        it = self.P.view(force=True)['items']
        self.assertEqual([i['id'] for i in it], [x[0] for x in PM.ITEMS])
        for i in it:
            self.assertIn(i['state'], ('granted', 'missing', 'off'))
            self.assertTrue(i['fix'] and i['gives'] and i['group'])

    def test_present_missing_failing_hanging(self):
        self.start()
        self.assertEqual(self.items()['termux-api-app']['state'], 'granted')
        self.assertEqual(self.items()['battery']['state'], 'granted')
        self.answer('termux-battery-status', {'code': 1})
        self.assertEqual(self.items()['termux-api-app']['state'], 'missing')
        self.answer('termux-battery-status', {'sleep': 3})
        i = self.items()
        self.assertEqual(i['termux-api-app']['state'], 'missing')
        self.assertIn("didn't answer", i['termux-api-app']['detail'])
        os.remove(os.path.join(self.stub, 'termux-battery-status.json'))
        os.environ['PATH'] = os.pathsep.join(p for p in os.environ['PATH'].split(os.pathsep) if p != kit.STUBS)
        i = self.items()
        self.assertEqual((i['termux-api-pkg']['state'], i['termux-api-app']['state']), ('missing', 'missing'))

    def test_a_switch_off_is_off_and_never_probed(self):
        self.start({'senses': {'place': 'off', 'camClosed': 'off', 'micClosed': 'off', 'clipboard': 'off'}})
        i = self.items()
        for pid in ('location', 'camera', 'mic', 'clipboard', 'hands'):
            self.assertEqual(i[pid]['state'], 'off', pid)
        for cmd in ('termux-location', 'termux-camera-photo', 'termux-camera-info', 'termux-microphone-record', 'termux-clipboard-get'):
            self.assertEqual(self.calls(cmd), [], cmd)
        self.house({'senses': {'place': 'on'}})
        self.assertEqual(self.items()['location']['state'], 'granted')
        self.assertEqual(len(self.calls('termux-location')), 1)

    def test_confirm_items(self):
        self.start()
        self.assertEqual(self.items()['overlay']['state'], 'missing')
        st, v = self.P.confirm('overlay')
        self.assertEqual(st, 200)
        i = {x['id']: x for x in v['items']}
        self.assertEqual((i['overlay']['state'], i['overlay']['detail'], i['overlay']['confirmed']), ('granted', 'you said', True))
        self.assertEqual(self.P.confirm('node')[0], 400)
        self.assertEqual(self.P.confirm('nope')[0], 400)

    def test_check_again_resets_the_fails(self):
        self.start()
        self.mod.TERMUX.fails['termux-sensor'] = 3
        st, v = self.P.recheck()
        self.assertEqual(st, 200)
        self.assertEqual({k: v for k, v in self.mod.TERMUX.fails.items() if v}, {})
        self.assertTrue(self.mod.TERMUX.ok('termux-sensor'))

    def test_the_closed_life_row_says_when_the_spend_cap_is_reached(self):
        # (verify fix) past the owner's day cap the row no longer says "running now"
        self.start({'closed': {'capUsd': 0.5}})
        self.assertNotIn('spend cap', self.items()['runner']['detail'])
        self.A.spend.add('runner', 0.6)
        r = self.items()['runner']
        self.assertEqual((r['state'], r['detail']), ('granted', "today's spend cap reached (0.50 USD)"))

    def test_node_under_20_is_missing(self):
        self.start()
        self.node('v18.19.0')
        self.P.recheck()
        n = self.items()['node']
        self.assertEqual(n['state'], 'missing')
        self.assertIn('v18.19.0', n['detail'])
        self.node('v20.11.1')
        self.P.recheck()
        self.assertEqual(self.items()['node']['state'], 'granted')

    def test_the_freeze_detector(self):
        self.start()
        self.P.confirm('battery-opt')
        self.assertEqual(self.items()['battery-opt']['state'], 'granted')
        t0 = kit.local_ms(14, 5)
        self.at(t0 + 47 * MIN)
        self.assertIsNone(self.P.tick(t0))
        ev = self.P.tick(t0 + 47 * MIN)
        self.assertEqual(ev, {'from': t0, 'to': t0 + 47 * MIN})
        self.assertTrue([d for d in self.diary('frozen')])
        b = self.items()['battery-opt']
        self.assertEqual(b['state'], 'missing')
        self.assertEqual(b['detail'], 'Android froze him for 47 min at 2:05 PM')
        # 50 s between ticks is nothing
        self.assertIsNone(self.P.tick(t0 + 47 * MIN + 50_000))
        self.assertEqual(len(self.diary('frozen')), 1)
        # a freeze older than a day no longer counts
        self.at(t0 + 47 * MIN + 25 * 3_600_000)
        self.assertEqual(self.items()['battery-opt']['state'], 'granted')
        # what the page reads at claim time
        self.assertEqual(self.A.lease.frozen()[-1], {'from': t0, 'to': t0 + 47 * MIN})


if __name__ == '__main__':
    unittest.main(verbosity=2)
