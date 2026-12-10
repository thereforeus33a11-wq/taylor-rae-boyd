#!/usr/bin/env python3
"""The runner's supervision (A1, review M3, M4, M5): one child, only when every condition holds, its environment built
from scratch (never the key), its stdin a pipe, backoff after crashes and a stop after five. A fake `node` stands in.

    python3 -B tests/unit/alive/test_supervisor.py
"""
import json
import os
import stat
import sys
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402
from kit import TS  # noqa: E402

setUpModule, tearDownModule = kit.setUpModule, kit.tearDownModule

FAKE_NODE = r'''#!/usr/bin/env python3
import json, os, signal, stat, sys, time
D = os.path.dirname(os.path.abspath(__file__))
def rd(n, d=''):
    try:
        return open(os.path.join(D, n)).read().strip()
    except OSError:
        return d
if sys.argv[1:2] == ['--version']:
    print(rd('version', 'v22.1.0'))
    sys.exit(0)
with open('/proc/self/environ', 'rb') as f:
    names = sorted(x.split(b'=', 1)[0].decode() for x in f.read().split(b'\0') if x)
with open(os.path.join(D, 'env.json'), 'w') as f:
    json.dump({'names': names, 'key': 'VENICE_API_KEY' in os.environ, 'fifo': stat.S_ISFIFO(os.fstat(0).st_mode),
               'argv': sys.argv[1:]}, f)
with open(os.path.join(D, 'starts'), 'a') as f:
    f.write('1\n')
if rd('mode') == 'crash':
    sys.exit(3)
if rd('mode') == 'quick':
    sys.exit(0)
def term(*a):
    open(os.path.join(D, 'term'), 'w').write('1')
    sys.exit(0)
signal.signal(signal.SIGTERM, term)
sys.stdin.buffer.read()
open(os.path.join(D, 'eof'), 'w').write('1')
'''


class TestSupervisor(kit.AliveCase):
    def setUp(self):
        super().setUp()
        self.nd = os.path.join(self.case, 'fakenode')
        os.makedirs(self.nd, exist_ok=True)
        p = os.path.join(self.nd, 'node')
        with open(p, 'w') as f:
            f.write(FAKE_NODE)
        os.chmod(p, 0o755)
        os.environ['PATH'] = self.nd + os.pathsep + os.environ['PATH']
        self.S = self.A.supervisor
        self.S.free_ms = 0
        self.S.scale = 0.01

    def tearDown(self):
        self.S.stop()
        super().tearDown()

    def fake(self, name, value=None):
        p = os.path.join(self.nd, name)
        if value is None:
            try:
                with open(p) as f:
                    return f.read()
            except OSError:
                return None
        with open(p, 'w') as f:
            f.write(value)

    def starts(self):
        return len((self.fake('starts') or '').split())

    def wait(self, cond, limit=5):
        t0 = time.time()
        while time.time() - t0 < limit:
            if cond():
                return True
            time.sleep(0.05)
        return False

    def test_spawns_only_when_every_condition_holds(self):
        # M5: identity not accepted yet, then no key
        self.start(setup=False)
        self.assertEqual(self.S.why_not(), 'identity')
        self.S.tick()
        self.assertEqual(self.starts(), 0)
        self.setup_done()
        self.A.api.venice_key = lambda: ''
        self.assertEqual(self.S.why_not(), 'no key')
        self.S.tick()
        self.assertEqual(self.starts(), 0)
        self.A.api.venice_key = lambda: TS.FAKE_KEY
        for patch, why in (({'closed': {'life': 'off'}}, 'off'), ({'switches': {'mind': 'paused'}}, 'paused')):
            self.house(patch)
            self.assertEqual(self.S.why_not(), why)
            self.S.tick()
            self.assertEqual(self.starts(), 0)
            self.house({'closed': {'life': 'on'}, 'switches': {'mind': 'awake'}})
        self.fake('version', 'v18.19.0')
        self.S.check_node(force=True)
        self.assertEqual(self.S.why_not(), 'no node')
        self.fake('version', 'v20.0.0')
        self.S.check_node(force=True)
        # the lease: held, then free for less than 20 s
        self.S.free_ms = 20_000
        e = self.claim('page', visible=True)
        self.assertEqual(self.S.why_not(), 'held')
        self.A.lease.release(e)
        self.assertEqual(self.S.why_not(), 'held')
        self.advance(21_000)
        self.assertIsNone(self.S.why_not())
        self.S.tick()
        self.assertTrue(self.wait(lambda: self.starts() == 1))
        # never two children
        for _ in range(3):
            self.S.tick()
        time.sleep(0.3)
        self.assertEqual((self.starts(), self.S.spawns), (1, 1))
        self.assertEqual(self.S.view()['state'], 'running')

    def test_not_before_setup_is_done(self):
        # (verify fix) identity accepted and a key there, setup not finished: he waits, no node is started
        s = self.start(setup=False)
        self.accept(s)
        self.assertEqual(self.S.why_not(), 'setup')
        for _ in range(5):
            self.S.tick()
        time.sleep(0.2)
        self.assertEqual((self.starts(), self.S.spawns), (0, 0))
        self.assertEqual(self.S.view()['state'], 'setup')
        items = {x['id']: x for x in self.A.perms.view(force=True)['items']}
        self.assertEqual((items['runner']['state'], items['runner']['detail']), ('missing', 'waits for you to finish setup'))
        self.setup_done(s)
        self.assertIsNone(self.S.why_not())

    def test_a_runner_that_leaves_at_once_backs_off_and_is_no_crash(self):
        # (verify fix) a clean exit right after its start, again and again: backoff (scaled 0.1: 0.5 s, 3 s), never a
        # start every tick, never counted toward the five-crash stop
        self.fake('mode', 'quick')
        self.start()
        self.S.scale = 0.1
        t0 = time.time()
        while time.time() - t0 < 1.5:
            self.S.tick()
            time.sleep(0.02)
        self.assertGreaterEqual(self.starts(), 1)
        self.assertLessEqual(self.starts(), 2)
        self.assertEqual(self.S.crashes, [])
        self.assertFalse(self.S.stopped)
        self.assertGreater(self.S.next_at, time.time())
        # the app took him back right after a start: that's a handoff, not churn
        self.S.next_at, self.S.streak = 0, 3
        self.S.tick()
        p = self.S.proc
        self.assertIsNotNone(p)
        self.assertTrue(self.wait(lambda: p.poll() is not None))
        self.claim('page', visible=True)
        self.S.tick()
        self.assertEqual(self.S.streak, 0)

    def test_the_childs_environment_is_built_from_scratch_and_its_stdin_is_a_pipe(self):
        os.environ['VENICE_API_KEY'] = 'dummy-not-a-real-key-0000'
        os.environ['SOMETHING_ELSE'] = 'x'
        try:
            self.start()
            self.S.tick()
            self.assertTrue(self.wait(lambda: self.fake('env.json')))
            env = json.loads(self.fake('env.json'))
        finally:
            os.environ.pop('SOMETHING_ELSE', None)
        self.assertFalse(env['key'])
        allowed = {'PATH', 'HOME', 'PREFIX', 'TMPDIR', 'LANG', 'TZ', 'TAYLOR_RUNNER_TOKEN', 'TAYLOR_DATA'}
        self.assertEqual(set(env['names']) - allowed, set())
        self.assertIn('TAYLOR_RUNNER_TOKEN', env['names'])
        self.assertTrue(env['fifo'])
        self.assertEqual(env['argv'][0], os.path.join(kit.LIVE, 'runner', 'runner.mjs'))
        # M3: closing its stdin (serve.py gone) ends it
        self.S.proc.stdin.close()
        self.assertTrue(self.wait(lambda: self.fake('eof')))

    def test_sigterm_on_stop(self):
        self.start()
        self.S.tick()
        self.assertTrue(self.wait(lambda: self.fake('env.json')))
        time.sleep(0.3)
        self.S.stop()
        self.assertEqual(self.fake('term'), '1')
        self.assertIsNone(self.S.proc)

    def test_it_leaves_when_paused_or_closed_life_goes_off(self):
        self.start()
        self.S.tick()
        self.assertTrue(self.wait(lambda: self.fake('env.json')))
        self.house({'switches': {'mind': 'paused'}})
        self.S.tick()
        self.assertIsNotNone(self.S.proc)       # it gets 10 s to leave on its own
        self.S.off_since = time.time() - 11
        self.S.tick()
        self.assertIsNone(self.S.proc)

    def test_backoff_then_a_stop_after_five_crashes_in_30_min(self):
        self.fake('mode', 'crash')
        self.start()
        gaps = []
        for i in range(5):
            self.S.next_at = 0          # the backoff itself is checked below, not waited out
            self.S.tick()
            self.assertIsNotNone(self.S.proc, 'start %d' % (i + 1))
            p = self.S.proc
            self.assertTrue(self.wait(lambda: p.poll() is not None))
            t = time.time()
            self.S.tick()
            gaps.append(round((self.S.next_at - t) / self.S.scale))
            if i == 0:
                self.S.tick()           # inside the backoff: no start
                self.assertIsNone(self.S.proc)
        self.assertEqual(self.starts(), 5)
        self.assertEqual(gaps, [5, 30, 120, 600, 600])
        self.assertTrue(self.S.stopped)
        self.assertEqual(self.S.view()['state'], 'stopped')
        note = [c for c in self.calls('termux-notification') if 'taylor-house' in c['args']]
        self.assertEqual(len(note), 1)
        self.assertIn('His closed life stopped', ' '.join(note[0]['args']))
        # stopped: no more starts until the owner taps Restart
        self.S.next_at = 0
        self.S.tick()
        time.sleep(0.2)
        self.assertEqual(self.starts(), 5)
        items = {x['id']: x for x in self.A.perms.view(force=True)['items']}
        self.assertTrue(items['runner']['restart'])
        self.assertEqual(items['runner']['state'], 'missing')
        self.fake('mode', 'run')
        st, v = self.S.restart()
        self.assertEqual(st, 200)
        self.S.tick()
        self.assertTrue(self.wait(lambda: self.starts() == 6))
        self.assertEqual(self.S.crashes, [])


if __name__ == '__main__':
    unittest.main(verbosity=2)
