#!/usr/bin/env python3
"""One mind at a time (A1, review M3, M6, M7): the lease, its fence and its handoff.

    python3 -B tests/unit/alive/test_lease.py
"""
import json
import os
import socket
import subprocess
import sys
import threading
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402
from kit import TS  # noqa: E402

setUpModule, tearDownModule = kit.setUpModule, kit.tearDownModule


class TestLease(kit.AliveCase):
    def test_claim_beat_and_expiry_after_15_s(self):
        self.start()
        L = self.A.lease
        e = self.claim('runner')
        self.assertEqual(L.state()['holder'], 'runner')
        self.assertEqual(L.beat(e), (200, {'epoch': e}))
        self.advance(14_000)
        self.assertEqual(L.state()['holder'], 'runner')
        self.advance(2_000)
        self.assertIsNone(L.state()['holder'])
        self.assertIn(('mind', {'holder': None, 'epoch': e, 'why': 'expired'}), self.bc)
        # (S6) the same epoch's next beat re-arms it; a wrong epoch is the lease answer
        self.assertEqual(L.beat(e)[0], 200)
        self.assertEqual(L.state()['holder'], 'runner')
        st, b = L.beat(e - 1)
        self.assertEqual((st, b['error'], b['lease']), (409, 'lease', True))

    def test_a_visible_page_preempts_the_runner_after_3_s(self):
        self.start()
        e1 = self.claim('runner')
        t0 = time.time()
        e2 = self.claim('page', visible=True, rid='tab-a')
        took = time.time() - t0
        self.assertGreaterEqual(took, 2.9)
        self.assertLess(took, 6)
        self.assertGreater(e2, e1)
        self.assertIn(('mind', {'holder': 'page', 'want': True, 'id': 'tab-a'}), self.bc)
        self.assertEqual(self.A.lease.state()['holder'], 'page')
        # the runner that didn't let go is fenced from here on
        self.assertEqual(self.A.lease.check(self.hdr(e1), '/api/chat')[0], 423)
        self.assertIsNone(self.A.lease.check(self.hdr(e2), '/api/chat'))

    def test_a_runner_that_lets_go_hands_over_at_once(self):
        self.start()
        e1 = self.claim('runner')
        out = {}

        def page():
            out['e'] = self.claim('page', visible=True, rid='tab-a')
        t = threading.Thread(target=page)
        t0 = time.time()
        t.start()
        time.sleep(0.3)
        self.assertEqual(self.A.lease.release(e1, {'said': ['hey'], 'mood': {'word': 'easy'}})[0], 200)
        t.join(5)
        self.assertLess(time.time() - t0, 2.0)
        self.assertGreater(out['e'], e1)

    def test_a_hidden_page_cannot_preempt(self):
        self.start()
        self.claim('runner')
        st, b = self.A.lease.claim('page', 'tab-b', False)
        self.assertEqual((st, b['error'], b['holder']), (409, 'held', 'runner'))

    def test_the_runner_claims_only_with_its_token(self):
        s = self.start()
        for tok in (None, '', 'nope-0123456789abcdef'):
            h = {} if tok is None else {'X-Taylor-Runner': tok}
            st, _, b, _ = self.srv.req('POST', '/api/mind/claim', {'kind': 'runner', 'id': 'r'}, headers=h)
            self.assertEqual(st, 403, b)
        st, _, b, _ = self.srv.req('POST', '/api/mind/claim', {'kind': 'runner', 'id': 'r'}, headers={'X-Taylor-Runner': kit.TOKEN})
        self.assertEqual(st, 200, b)
        self.assertEqual(s.get('/api/mind/state')[2]['holder'], 'runner')

    def test_a_stale_epoch_gets_the_lease_answer_never_stale(self):
        self.start()
        e1 = self.claim('page', visible=True, rid='tab-a')
        self.A.lease.release(e1)
        e2 = self.claim('runner')
        self.assertGreater(e2, e1)
        st, _, b, _ = self.post('/api/chat', {'model': 'x', 'messages': [{'role': 'user', 'content': 'hi'}]}, epoch=e1)
        self.assertEqual(st, 423)
        self.assertEqual(b, {'error': 'lease', 'lease': True, 'holder': 'runner'})
        for path, body in (('/api/memory', {'v': 3}), ('/api/people', {}), ('/api/notify', {'text': 'hey', 'kind': 'text'}),
                           ('/api/hand', {'what': 'buzz'})):
            st, _, b, _ = self.post(path, body, epoch=e1)
            self.assertEqual((st, b.get('lease'), 'stale' in b), (409, True, False), path)
        # a stale build is still the stale answer (checked first)
        st, _, b, _ = self.srv.req('POST', '/api/memory', {'v': 3}, headers={'X-Taylor-Mind': str(e2), 'X-Taylor-Build': 'old'})
        self.assertEqual((st, b.get('stale')), (409, True))

    def test_memory_base_rev_mismatch(self):
        self.start()
        e = self.claim('page', visible=True)
        st, _, b, _ = self.post('/api/memory', {'v': 3, 'history': []}, epoch=e)
        self.assertEqual(st, 200, b)
        rev = b['rev']
        st, _, b, _ = self.post('/api/memory', {'v': 3, 'history': []}, epoch=e, headers={'X-Taylor-Base-Rev': str(rev - 1)})
        self.assertEqual((st, b['error']), (409, 'memory rev'))
        st, _, b, _ = self.post('/api/memory', {'v': 3, 'history': []}, epoch=e, headers={'X-Taylor-Base-Rev': str(rev)})
        self.assertEqual(st, 200, b)

    def test_the_handoff_is_kid_scrubbed(self):
        self.start()
        e = self.claim('runner')
        ho = {'said': ['the lake was cold', TS.KID_HIT], 'pending': [{'text': TS.KID_HIT}, {'text': 'Phone: they picked you up.'}],
              TS.KID_HIT: 'x', 'mood': {'word': 'easy', 'why': TS.KID_HIT}}
        self.assertEqual(self.A.lease.release(e, ho)[0], 200)
        st, b = self.A.lease.claim('page', 'tab-a', True)
        self.assertEqual(st, 200)
        h = b['handoff']
        self.assertEqual(h['said'], ['the lake was cold'])
        self.assertEqual(h['pending'], [{}, {'text': 'Phone: they picked you up.'}])
        self.assertEqual(h['mood'], {'word': 'easy'})
        self.assertFalse(TS.has_words(json.dumps(h)))
        self.assertTrue(b['away'])
        # handed over once
        self.assertIsNone(self.A.lease.claim('page', 'tab-a', True)[1]['handoff'])

    def test_a_page_claim_cuts_the_runners_stream_within_a_chunk_and_settles_it(self):
        s = self.start(brain=True)
        self.brain.chunks = ['word '] * 40
        self.brain.delay = 0.25
        e1 = self.claim('runner')
        got, ended = [], {}
        h = {'X-Taylor-Mind': str(e1), 'X-Taylor-Identity': self.srv.recorded_sha(), 'X-Taylor-Build': TS.BUILD_ID}

        def read():
            c, r = kit.raw_post(s.port, '/api/chat', {'model': 'deepseek-v3.2', 'stream': True,
                                                       'messages': [{'role': 'user', 'content': 'hey'}]}, h)
            while True:
                b = r.read1(4096) if hasattr(r, 'read1') else r.read(64)
                if not b:
                    break
                got.append(b)
            ended['at'] = time.time()
            c.close()
        t = threading.Thread(target=read)
        t.start()
        time.sleep(1.0)
        self.claim('page', visible=True, rid='tab-a')
        granted = time.time()
        t.join(10)
        self.assertLess(ended['at'] - granted, 0.8)
        text = b''.join(got).decode()
        self.assertLess(text.count('word'), 40)
        # the upstream request asked for its usage, and what went is on the runner's meter
        self.assertTrue(self.brain.reqs[0]['body']['stream_options']['include_usage'])
        self.assertGreater(self.A.spend.today('runner'), 0)
        self.assertEqual(self.A.spend.today('page'), 0)


class TestRestart(TS.Base):
    """serve.py as a process: epochs rise across a restart; one serve.py per data folder; the bind comes first."""

    def env(self):
        return {'TAYLOR_NO_RUNNER': '1', 'TAYLOR_NO_SENSES': '1', 'TZ': 'America/Chicago',
                'TAYLOR_STUB_DIR': os.path.join(self.case, 'stub2'), 'PATH': kit.STUBS + os.pathsep + os.environ.get('PATH', '')}

    def test_epochs_only_rise_and_an_old_epoch_gets_the_lease_answer(self):
        self.srv = TS.Srv(self.case, env=self.env())
        self.servers = [self.srv]
        s = self.srv.start()
        self.setup_done(s)
        st, _, b, _ = s.req('POST', '/api/mind/claim', {'kind': 'page', 'id': 'tab', 'visible': True})
        self.assertEqual(st, 200, b)
        e1 = b['epoch']
        s.stop()
        s.start()
        e2 = s.get('/api/mind/state')[2]['epoch']
        self.assertGreater(e2, e1)
        with open(self.dpath('mind.json'), encoding='utf-8') as f:
            self.assertEqual(json.load(f)['epoch'], e2)
        st, _, b, _ = s.req('POST', '/api/memory', {'v': 3}, headers={'X-Taylor-Mind': str(e1)})
        self.assertEqual((st, b.get('lease'), 'stale' in b), (409, True, False))

    def test_a_second_serve_py_on_the_same_data_exits_at_the_lock(self):
        self.srv = TS.Srv(self.case, env=self.env())
        self.servers = [self.srv]
        s = self.srv.start()
        before = {}
        for n in ('runner.token', 'reply.token', 'port'):
            with open(self.dpath(n), 'rb') as f:
                before[n] = (f.read(), os.stat(self.dpath(n)).st_mtime_ns)
        env = dict(os.environ)
        env.update(self.env())
        env['TAYLOR_STUB_DIR'] = os.path.join(self.case, 'stub3')
        env['VENICE_API_KEY'] = TS.FAKE_KEY
        p = subprocess.run([sys.executable, '-B', os.path.join(TS.LIVE, 'serve.py'), '--port', str(TS.free_port()),
                            '--data', self.srv.data, '--persona', self.srv.persona], stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, env=env, timeout=30)
        self.assertEqual(p.returncode, 1, p.stdout)
        self.assertIn(b'already running', p.stdout)
        for n, (b, mt) in before.items():
            with open(self.dpath(n), 'rb') as f:
                self.assertEqual(f.read(), b, n)
            self.assertEqual(os.stat(self.dpath(n)).st_mtime_ns, mt, n)
        # nothing of it touched the phone (no Wrist, no wake lock): its stub folder never saw a call
        self.assertFalse(os.path.exists(os.path.join(self.case, 'stub3', 'calls.jsonl')))
        self.assertEqual(s.get('/api/status')[0], 200)

    def test_the_bind_comes_before_any_token(self):
        sock = socket.socket()
        sock.bind(('127.0.0.1', 0))
        sock.listen(1)
        port = sock.getsockname()[1]
        try:
            env = dict(os.environ)
            env.update(self.env())
            env['VENICE_API_KEY'] = TS.FAKE_KEY
            p = subprocess.run([sys.executable, '-B', os.path.join(TS.LIVE, 'serve.py'), '--port', str(port),
                                '--data', self.srv.data, '--persona', self.srv.persona], stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, env=env, timeout=30)
        finally:
            sock.close()
        self.assertEqual(p.returncode, 1, p.stdout)
        for n in ('runner.token', 'reply.token', 'port'):
            self.assertFalse(os.path.exists(self.dpath(n)), n)


if __name__ == '__main__':
    unittest.main(verbosity=2)
