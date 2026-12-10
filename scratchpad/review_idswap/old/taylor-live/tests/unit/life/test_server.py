#!/usr/bin/env python3
"""serve.py tests (stdlib unittest). Each case runs the real server on a random port with its own scratch --data and
--persona under LIVE2/testdata/ (never live/data). Outbound HTTPS from the server is pointed at a local fake proxy
that refuses every tunnel and records what was attempted, so no test can reach the network or spend anything, and
"no outbound call" is checked, not assumed. A fake key (never a real one) is passed through the environment.

    python3 tests/unit/life/test_server.py            (KEEP=1 keeps the scratch folders)
"""
import hashlib
import http.client
import json
import os
import shutil
import signal
import socket
import socketserver
import subprocess
import sys
import threading
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
LIVE = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
LIVE2 = os.environ.get('TAYLOR_LIVE2', '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2')
TESTDATA = os.path.join(LIVE2, 'testdata')
DOC_SHA = 'f40c3bc313d7a84df45e71c802e0979f11da6ac5d984bf77ecdc0fa6c1f1d1da'
FAKE_KEY = 'sk-test-NEVER-LEAK-0f9e8d7c6b5a4f3e'
HOUR = 3_600_000
DAY = 24 * HOUR


def find_doc():
    for p in (os.path.join(LIVE2, 'Taylor_ID.txt'), os.path.join(LIVE, 'persona', 'Taylor_ID.txt')):
        if os.path.isfile(p):
            with open(p, 'rb') as f:
                b = f.read()
            if hashlib.sha256(b).hexdigest() == DOC_SHA:
                return b
    raise unittest.SkipTest('identity doc not found')


DOC = find_doc()
RUN = os.path.join(TESTDATA, 'life_run_%d_%d' % (int(time.time()), os.getpid()))
FAILED = []


def sha(b):
    return hashlib.sha256(b).hexdigest()


def free_port():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    p = s.getsockname()[1]
    s.close()
    return p


class FakeProxy:
    """Stands in for the outside world: records each request line (e.g. CONNECT api.venice.ai:443) and refuses it."""

    def __init__(self):
        self.lines = []
        self.raw = b''
        outer = self

        class H(socketserver.BaseRequestHandler):
            def handle(self):
                data = b''
                self.request.settimeout(3)
                try:
                    while b'\r\n\r\n' not in data:
                        chunk = self.request.recv(4096)
                        if not chunk:
                            break
                        data += chunk
                except OSError:
                    pass
                outer.raw += data
                outer.lines.append(data.split(b'\r\n', 1)[0].decode('latin-1'))
                try:
                    self.request.sendall(b'HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\nConnection: close\r\n\r\n')
                except OSError:
                    pass

        class S(socketserver.ThreadingMixIn, socketserver.TCPServer):
            daemon_threads = True
            allow_reuse_address = True

        self.srv = S(('127.0.0.1', 0), H)
        self.port = self.srv.server_address[1]
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def close(self):
        self.srv.shutdown()
        self.srv.server_close()


PROXY = None


def setUpModule():
    global PROXY
    os.makedirs(RUN, exist_ok=True)
    PROXY = FakeProxy()


def tearDownModule():
    PROXY.close()
    if FAILED or os.environ.get('KEEP'):
        print('\nscratch kept: %s' % RUN)
        return
    # remove exactly what this run made: every file under RUN, one by one, then the folders
    real = os.path.realpath(RUN)
    assert real.startswith(os.path.realpath(TESTDATA) + os.sep) and '/life_run_' in real
    for dirpath, dirnames, filenames in os.walk(real, topdown=False):
        for name in filenames:
            os.remove(os.path.join(dirpath, name))
        for name in dirnames:
            p = os.path.join(dirpath, name)
            if os.path.islink(p):
                os.remove(p)
            else:
                os.rmdir(p)
    os.rmdir(real)


class Srv:
    def __init__(self, case_dir, env=None, persona=None, data=None):
        self.dir = case_dir
        self.data = data or os.path.join(case_dir, 'data')
        self.persona = persona or os.path.join(case_dir, 'persona', 'Taylor_ID.txt')
        self.env_extra = env or {}
        self.p = None

    def start(self, offset_ms=0, env=None):
        self.port = free_port()
        env_all = dict(os.environ)
        for k in ('NO_PROXY', 'no_proxy', 'HTTP_PROXY', 'http_proxy'):
            env_all.pop(k, None)
        proxy = 'http://127.0.0.1:%d' % PROXY.port
        env_all.update({'HTTPS_PROXY': proxy, 'https_proxy': proxy, 'VENICE_API_KEY': FAKE_KEY,
                        'TAYLOR_TEST_NOW_OFFSET_MS': str(offset_ms), 'TAYLOR_NOTIF_POLL_S': '0.3',
                        'TAYLOR_SSE_PING_S': '1', 'TAYLOR_TERMUX_TIMEOUT_S': '1', 'PYTHONDONTWRITEBYTECODE': '1'})
        env_all.update(self.env_extra)
        env_all.update(env or {})
        self.log_path = os.path.join(self.dir, 'server-%d.log' % self.port)
        self.log = open(self.log_path, 'wb')
        self.p = subprocess.Popen([sys.executable, '-B', os.path.join(LIVE, 'serve.py'), '--port', str(self.port),
                                   '--data', self.data, '--persona', self.persona],
                                  stdout=self.log, stderr=subprocess.STDOUT, env=env_all, cwd=self.dir)
        t0 = time.time()
        while time.time() - t0 < 15:
            try:
                c = http.client.HTTPConnection('127.0.0.1', self.port, timeout=2)
                c.request('GET', '/api/status')
                c.getresponse().read()
                return self
            except OSError:
                if self.p.poll() is not None:
                    break
                time.sleep(0.05)
        raise RuntimeError('server did not start: ' + self.output())

    def stop(self):
        if self.p and self.p.poll() is None:
            self.p.send_signal(signal.SIGTERM)
            try:
                self.p.wait(10)
            except subprocess.TimeoutExpired:
                self.p.kill()
                self.p.wait()
        if self.p:
            self.log.close()
        self.p = None

    def output(self):
        try:
            with open(self.log_path, 'rb') as f:
                return f.read().decode('utf-8', 'replace')
        except OSError:
            return ''

    def req(self, method, path, body=None, headers=None, timeout=15):
        c = http.client.HTTPConnection('127.0.0.1', self.port, timeout=timeout)
        h = dict(headers or {})
        if body is not None and not isinstance(body, (bytes, str)):
            body = json.dumps(body)
            h.setdefault('Content-Type', 'application/json')
        c.request(method, path, body=body, headers=h)
        r = c.getresponse()
        raw = r.read()
        c.close()
        ctype = r.getheader('Content-Type') or ''
        data = raw
        if 'json' in ctype:
            try:
                data = json.loads(raw.decode('utf-8'))
            except ValueError:
                pass
        return r.status, dict(r.getheaders()), data, raw

    def get(self, path):
        return self.req('GET', path)

    def post(self, path, body=None):
        return self.req('POST', path, body if body is not None else {})


class Base(unittest.TestCase):
    termux = None      # dict of fake command name -> shell body, or None for no Termux at all

    def setUp(self):
        self.case = os.path.join(RUN, self.id().split('.', 1)[1].replace('.', '_'))
        os.makedirs(os.path.join(self.case, 'persona'), exist_ok=True)
        os.makedirs(os.path.join(self.case, 'data'), exist_ok=True)
        with open(os.path.join(self.case, 'persona', 'Taylor_ID.txt'), 'wb') as f:
            f.write(DOC)
        env = {}
        if self.termux:
            self.fake = os.path.join(self.case, 'faketermux')
            os.makedirs(os.path.join(self.fake, 'bin'), exist_ok=True)
            for name, script in self.termux.items():
                p = os.path.join(self.fake, 'bin', name)
                with open(p, 'w') as f:
                    f.write('#!/bin/sh\n' + script + '\n')
                os.chmod(p, 0o755)
            env = {'PATH': os.path.join(self.fake, 'bin') + os.pathsep + os.environ.get('PATH', ''), 'FAKE_TERMUX_DIR': self.fake}
        self.srv = Srv(self.case, env=env)
        self.servers = [self.srv]

    def tearDown(self):
        for s in self.servers:
            s.stop()
        outcome = getattr(self, '_outcome', None)
        res = getattr(outcome, 'result', None)
        if res is not None and (any(t is self for t, _ in res.failures) or any(t is self for t, _ in res.errors)):
            FAILED.append(self.id())

    def dpath(self, *n):
        return os.path.join(self.srv.data, *n)

    def ppath(self, *n):
        return os.path.join(self.case, 'persona', *n)

    def accept(self, s=None):
        s = s or self.srv
        st, _, body, _ = s.post('/api/identity/accept', {'sha256': DOC_SHA})
        self.assertEqual(st, 200, body)
        return body

    def setup_done(self, s=None, house=None):
        s = s or self.srv
        self.accept(s)
        st, _, body, _ = s.post('/api/setup', {'grants': {'camera': True, 'microphone': True}, 'house': house or {},
                                               'manifest': {'at': 1, 'lines': {'FRONT CAM': {'on': True, 'why': 'camera allowed'}}}})
        self.assertEqual(st, 200, body)
        return body

    def jsonl(self, name):
        try:
            with open(self.dpath(name), encoding='utf-8') as f:
                return [json.loads(x) for x in f if x.strip()]
        except FileNotFoundError:
            return []


# -----------------------------------------------------------------------------------------------------------------

class TestIdentity(Base):
    def test_boot_statuses_setup_ok_mismatch_missing(self):
        s = self.srv.start()
        st, _, b, _ = s.get('/api/boot')
        self.assertEqual(st, 200)
        self.assertEqual(b['identity']['status'], 'setup')
        self.assertEqual(b['identity']['current']['sha256'], DOC_SHA)
        self.assertEqual(b['identity']['current']['bytes'], 55286)
        self.assertIsNone(b['identity']['recorded'])
        self.assertFalse(b['setupDone'])
        self.assertIsNone(b['migrated'])
        self.assertEqual(b['house']['moneyLock'], 'locked')
        self.assertEqual(b['house']['switches'], {'eyes': 'on', 'ears': 'on', 'voice': 'on', 'mind': 'awake'})
        self.assertFalse(b['house']['notifications']['enabled'])
        self.assertEqual(b['termux'], {'battery': False, 'notifications': False, 'notify': False})
        self.assertTrue(b['key'])
        for k in ('identity', 'setupDone', 'migrated', 'house', 'restoredFromPapers', 'key', 'termux', 'time'):
            self.assertIn(k, b)
        b = self.accept()
        self.assertEqual(b['identity']['status'], 'ok')
        self.assertEqual(b['identity']['recorded']['sha256'], DOC_SHA)
        self.assertEqual(b['identity']['recorded']['how'], 'house-installed upgrade')
        # the owner (or anyone) edits the file: she halts
        with open(self.ppath('Taylor_ID.txt'), 'ab') as f:
            f.write(b'\nextra line')
        self.assertEqual(s.get('/api/boot')[2]['identity']['status'], 'mismatch')
        os.remove(self.ppath('Taylor_ID.txt'))
        b = s.get('/api/boot')[2]
        self.assertEqual(b['identity']['status'], 'missing')
        self.assertIsNone(b['identity']['current'])
        self.assertEqual(b['identity']['recorded']['sha256'], DOC_SHA)

    def test_identity_doc_served_only_when_ok_or_setup(self):
        s = self.srv.start()
        st, h, _, raw = s.get('/api/identity/doc')
        self.assertEqual(st, 200)
        self.assertTrue(h['Content-Type'].startswith('text/plain'))
        self.assertEqual(raw, DOC)
        self.accept()
        self.assertEqual(s.get('/api/identity/doc')[3], DOC)
        with open(self.ppath('Taylor_ID.txt'), 'wb') as f:
            f.write(DOC.replace(b'TAYLOR RAE BOYD', b'TAYLOR R. BOYD', 1))
        st, _, b, _ = s.get('/api/identity/doc')
        self.assertEqual(st, 423)
        self.assertEqual(b['error'], 'identity mismatch')

    def test_accept_records_house_installed_upgrade_and_keeps_a_copy(self):
        s = self.srv.start()
        st, _, b, _ = s.post('/api/identity/accept', {'sha256': 'f' * 64})
        self.assertEqual(st, 409)
        self.assertEqual(s.get('/api/boot')[2]['identity']['status'], 'setup')
        self.accept()
        with open(self.dpath('self.json')) as f:
            me = json.load(f)
        ident = me['identity']
        self.assertEqual(ident['sha256'], DOC_SHA)
        self.assertEqual(ident['bytes'], 55286)
        self.assertEqual(len(ident['history']), 1)
        h = ident['history'][0]
        self.assertEqual((h['how'], h['by'], h['sha256']), ('house-installed upgrade', 'house', DOC_SHA))
        self.assertIsNone(h['replaces'])       # nothing older on this phone
        with open(self.dpath('identity', DOC_SHA + '.txt'), 'rb') as f:
            self.assertEqual(f.read(), DOC)
        self.accept()                          # idempotent
        with open(self.dpath('self.json')) as f:
            self.assertEqual(len(json.load(f)['identity']['history']), 1)
        d = self.jsonl('diary.jsonl')
        self.assertEqual([x['kind'] for x in d], ['identity'])

    def test_accept_replaces_the_old_persona_when_it_was_there(self):
        os.makedirs(self.ppath('archive'))
        old = b'old persona placeholder\n'
        with open(self.ppath('archive', 'taylor.md'), 'wb') as f:
            f.write(old)
        self.srv.start()
        b = self.accept()
        self.assertEqual(b['identity']['status'], 'ok')
        with open(self.dpath('self.json')) as f:
            h = json.load(f)['identity']['history'][0]
        self.assertEqual(h['replaces'], {'file': 'persona/taylor.md', 'name': 'the earlier persona (archived, never loaded)', 'sha256': sha(old)})

    def test_restore_recorded_and_accept_new_as_upgrade(self):
        s = self.srv.start()
        self.accept()
        changed = DOC + b'\n(house note)'
        with open(self.ppath('Taylor_ID.txt'), 'wb') as f:
            f.write(changed)
        self.assertEqual(s.get('/api/boot')[2]['identity']['status'], 'mismatch')
        st, _, b, _ = s.post('/api/identity/restore', {'sha256': 'a' * 64})
        self.assertEqual(st, 409)
        st, _, b, _ = s.post('/api/identity/restore', {'sha256': DOC_SHA})
        self.assertEqual(st, 200, b)
        self.assertEqual(b['identity']['status'], 'ok')
        with open(self.ppath('Taylor_ID.txt'), 'rb') as f:
            self.assertEqual(f.read(), DOC)
        moved = os.listdir(self.ppath('archive'))
        self.assertEqual(len(moved), 1)
        self.assertRegex(moved[0], r'^Taylor_ID\.replaced-%s-\d+\.txt$' % sha(changed)[:8])
        with open(self.ppath('archive', moved[0]), 'rb') as f:
            self.assertEqual(f.read(), changed)
        # now the owner decides the changed file is the upgrade
        with open(self.ppath('Taylor_ID.txt'), 'wb') as f:
            f.write(changed)
        st, _, b, _ = s.post('/api/identity/accept', {'sha256': sha(changed)})
        self.assertEqual(st, 200)
        self.assertEqual(b['identity']['status'], 'ok')
        with open(self.dpath('self.json')) as f:
            hist = json.load(f)['identity']['history']
        self.assertEqual([x['how'] for x in hist], ['house-installed upgrade', 'house-installed upgrade'])
        self.assertEqual(hist[1]['replaces']['sha256'], DOC_SHA)
        # and back again: any recorded one can be restored from its saved copy
        st, _, b, _ = s.post('/api/identity/restore', {'sha256': DOC_SHA})
        self.assertEqual(st, 200)
        self.assertEqual(b['identity']['status'], 'ok')
        self.assertEqual(b['identity']['recorded']['how'], 'house restored')
        with open(self.ppath('Taylor_ID.txt'), 'rb') as f:
            self.assertEqual(f.read(), DOC)

    def test_accept_refuses_a_file_that_is_not_utf8_and_takes_one_with_a_bom(self):
        s = self.srv.start()
        latin = DOC.replace(b'\xe2\x80\x94', b'\x97', 1) + b'\ncaf\xe9\n'
        with open(self.ppath('Taylor_ID.txt'), 'wb') as f:
            f.write(latin)
        st, _, b, _ = s.post('/api/identity/accept', {'sha256': sha(latin)})
        self.assertEqual(st, 409, b)
        self.assertIn('UTF-8', b['error'])
        self.assertFalse(os.path.exists(self.dpath('identity', sha(latin) + '.txt')))
        bom = b'\xef\xbb\xbf' + DOC
        with open(self.ppath('Taylor_ID.txt'), 'wb') as f:
            f.write(bom)
        st, _, b, _ = s.post('/api/identity/accept', {'sha256': sha(bom)})
        self.assertEqual(st, 200, b)
        self.assertEqual(b['identity']['status'], 'ok')
        self.assertEqual(b['identity']['current']['sha256'], sha(bom))

    def test_boot_lists_every_recorded_identity_with_a_saved_copy(self):
        s = self.srv.start()
        self.accept()
        changed = DOC + b'\n(house note)'
        with open(self.ppath('Taylor_ID.txt'), 'wb') as f:
            f.write(changed)
        st, _, b, _ = s.post('/api/identity/accept', {'sha256': sha(changed)})
        self.assertEqual(st, 200, b)
        saved = s.get('/api/boot')[2]['identity']['saved']
        self.assertEqual([x['sha256'] for x in saved], [DOC_SHA, sha(changed)])

    def test_chat_423_without_any_outbound_call(self):
        s = self.srv.start()
        body = {'model': 'x', 'messages': [{'role': 'user', 'content': 'hi'}], 'stream': True}
        n0 = len(PROXY.lines)
        st, _, b, _ = s.post('/api/chat', body)               # setup
        self.assertEqual((st, b['error']), (423, 'identity mismatch'))
        self.accept()
        with open(self.ppath('Taylor_ID.txt'), 'ab') as f:
            f.write(b' ')
        st, _, b, _ = s.post('/api/chat', body)               # mismatch
        self.assertEqual(st, 423)
        os.remove(self.ppath('Taylor_ID.txt'))
        st, _, b, _ = s.post('/api/chat', body)               # missing
        self.assertEqual(st, 423)
        self.assertEqual(len(PROXY.lines), n0, 'no outbound call while the identity is not verified')
        with open(self.ppath('Taylor_ID.txt'), 'wb') as f:
            f.write(DOC)
        # paused by the house: no brain; voice off: no cloud voice; ears off: no cloud hearing
        s.post('/api/house', {'patch': {'switches': {'mind': 'paused', 'voice': 'off', 'ears': 'off'}}})
        self.assertEqual(s.post('/api/chat', body)[2]['error'], 'paused')
        self.assertEqual(s.post('/api/speech', {'input': 'hi'})[0], 423)
        self.assertEqual(s.post('/api/transcribe', b'x')[0], 423)
        self.assertEqual(len(PROXY.lines), n0)
        # positive control: verified and awake -> exactly one attempt, to Venice only (refused by the fake world)
        s.post('/api/house', {'patch': {'switches': {'mind': 'awake', 'voice': 'on', 'ears': 'on'}}})
        st, _, b, raw = s.post('/api/chat', body)
        self.assertEqual(st, 502)
        self.assertEqual(PROXY.lines[n0:], ['CONNECT api.venice.ai:443 HTTP/1.1'])
        self.assertNotIn(FAKE_KEY.encode(), raw)
        self.assertNotIn(FAKE_KEY.encode(), PROXY.raw)


class TestLocalOnly(Base):
    """Only her own page on this phone reaches /api: a foreign Origin, Host (DNS rebinding) or a cross-site fetch gets a 403."""

    def test_foreign_origin_host_and_cross_site_are_refused(self):
        s = self.srv.start()
        self.setup_done()
        port = s.port
        ok = [{}, {'Origin': 'http://127.0.0.1:%d' % port}, {'Origin': 'http://localhost:%d' % port, 'Host': 'localhost:%d' % port},
              {'Sec-Fetch-Site': 'same-origin'}, {'Sec-Fetch-Site': 'none'}]
        for h in ok:
            self.assertEqual(s.req('GET', '/api/boot', headers=h)[0], 200, h)
        bad = [{'Origin': 'http://evil.example'}, {'Origin': 'null'}, {'Origin': 'http://127.0.0.1:%d' % (port + 1)},
               {'Host': 'evil.example:%d' % port}, {'Host': 'evil.example'}, {'Sec-Fetch-Site': 'cross-site'},
               {'Sec-Fetch-Site': 'same-site'}]
        for h in bad:
            st, _, b, _ = s.req('GET', '/api/boot', headers=h)
            self.assertEqual(st, 403, h)
            self.assertNotIn('identity', b if isinstance(b, dict) else {})
        before = s.get('/api/boot')[2]['house']
        st, _, _, _ = s.req('POST', '/api/house', {'switches': {'eyes': 'off'}}, headers={'Origin': 'http://evil.example'})
        self.assertEqual(st, 403)
        st, _, _, _ = s.req('POST', '/api/forget', {'scope': 'all'}, headers={'Host': 'rebind.example:%d' % port})
        self.assertEqual(st, 403)
        self.assertEqual(s.get('/api/boot')[2]['house'], before)
        # the page itself (static files) still loads; only /api is held
        self.assertEqual(s.req('GET', '/', headers={'Origin': 'http://evil.example'})[0], 200)

    def test_house_updated_at_only_moves_forward(self):
        s = self.srv.start()
        self.setup_done()
        seen = []
        for v in ('off', 'on', 'off', 'on'):
            st, _, b, _ = s.post('/api/house', {'switches': {'eyes': v}})
            self.assertEqual(st, 200, b)
            seen.append(s.get('/api/boot')[2]['house']['updatedAt'])
        self.assertEqual(seen, sorted(set(seen)))


class TestRecords(Base):
    def test_autobiography_is_append_only(self):
        s = self.srv.start()
        ids = []
        for t in ('first entry', 'second entry', 'third entry'):
            st, _, b, _ = s.post('/api/autobiography', {'text': t})
            self.assertEqual(st, 200)
            self.assertRegex(b['entry']['id'], r'^ab_\d+_\d+$')
            self.assertEqual(b['entry']['kind'], 'entry')
            ids.append(b['entry']['id'])
        st, _, b, _ = s.post('/api/autobiography', {'text': 'I had that wrong', 'kind': 'correction', 'corrects': ids[1]})
        self.assertEqual(st, 200)
        self.assertEqual(b['entry']['corrects'], ids[1])
        self.assertEqual(s.post('/api/autobiography', {'text': 'x', 'kind': 'correction', 'corrects': 'ab_nope'})[0], 400)
        self.assertEqual(s.post('/api/autobiography', {'text': '   '})[0], 400)
        self.assertEqual(s.post('/api/autobiography', {'text': 'x', 'kind': 'rewrite'})[0], 400)
        st, _, b, _ = s.post('/api/autobiography', {'text': 'y' * 2500, 'kind': 'manual'})
        self.assertEqual(len(b['entry']['text']), 2000)
        with open(self.dpath('autobiography.jsonl'), 'rb') as f:
            before = f.read()
        for m in ('PUT', 'PATCH', 'DELETE'):
            st, h, _, _ = s.req(m, '/api/autobiography', {'text': 'gone'})
            self.assertEqual(st, 405, m)
        with open(self.dpath('autobiography.jsonl'), 'rb') as f:
            self.assertEqual(f.read(), before)
        st, _, b, _ = s.get('/api/autobiography?limit=3')
        self.assertEqual(b['count'], 5)
        self.assertEqual([e['text'][:6] for e in b['entries']], ['third ', 'I had ', 'yyyyyy'])
        self.assertEqual(len(s.get('/api/autobiography')[2]['entries']), 5)
        st, _, me, _ = s.get('/api/self')
        self.assertEqual(me['abCount'], 5)
        self.assertEqual(me['abLast']['kind'], 'manual')

    def test_project_log_and_derived_state(self):
        s = self.srv.start()
        st, _, b, _ = s.get('/api/project')
        self.assertEqual(b, {'bigQuestion': None, 'watchlist': [], 'experiments': [], 'deadEnds': [], 'notes': [],
                             'lastUpdate': None, 'monthlyDue': False})
        s.post('/api/project', {'kind': 'question', 'text': 'what does a body teach that words cannot?'})
        s.post('/api/project', {'kind': 'question', 'text': 'can a habit be grown on purpose?'})
        for i in range(10):
            s.post('/api/project', {'kind': 'watch', 'text': 'watch %d' % i})
        s.post('/api/project', {'kind': 'experiment', 'text': 'hum before answering', 'result': 'felt fake'})
        s.post('/api/project', {'kind': 'deadend', 'text': 'counting heartbeats', 'why': 'no heart to count'})
        s.post('/api/project', {'kind': 'note', 'text': 'read about haptics'})
        self.assertEqual(s.post('/api/project', {'kind': 'boss', 'text': 'x'})[0], 400)
        self.assertEqual(s.req('DELETE', '/api/project')[0], 405)
        st, _, b, _ = s.get('/api/project')
        self.assertEqual(b['bigQuestion']['text'], 'can a habit be grown on purpose?')
        self.assertEqual([w['text'] for w in b['watchlist']], ['watch %d' % i for i in range(2, 10)])
        self.assertEqual(b['experiments'][0]['result'], 'felt fake')
        self.assertEqual(b['deadEnds'][0]['why'], 'no heart to count')
        self.assertEqual(len(b['notes']), 1)
        self.assertFalse(b['monthlyDue'])
        self.assertEqual(len(self.jsonl('project.jsonl')), 15)
        s.stop()
        later = Srv(self.case).start(offset_ms=31 * DAY)
        self.servers.append(later)
        self.assertTrue(later.get('/api/project')[2]['monthlyDue'])

    def test_self_patch_whitelist(self):
        s = self.srv.start()
        self.accept()
        for bad in ({'identity': {'sha256': 'x'}}, {'setup': {'done': True}}, {'whatever': 1}, {'notes': 'not a list'}):
            st, _, b, _ = s.post('/api/self', {'patch': bad})
            self.assertEqual(st, 400, bad)
        with open(self.dpath('self.json')) as f:
            self.assertEqual(json.load(f)['identity']['sha256'], DOC_SHA)
        st, _, b, _ = s.post('/api/self', {'patch': {
            'checklist': {'18.selfhood.1': {'done': True, 'at': 'x', 'note': 'n'}}, 'prefs': {'like:storms': {'kind': 'like', 'text': 'storms', 'w': 0.8}},
            'notes': [{'at': 1, 'line': 'l'}] * 400, 'bookmarks': [], 'drift': {'window': list(range(150)), 'alerts': []},
            'featuresSeen': ['face-2d'], 'firstWords': {'at': 1, 'text': 'Well, look at you.'},
            'rhythms': {'talkByHour': [0] * 24, 'faceByHour': [0] * 24, 'since': 1}, 'budget': {'day': '2026-12-04', 'spont': 3},
            'manifest': {'at': 5, 'lines': {'FRONT CAM': {'on': True, 'why': 'x'}, 'BOGUS': {'on': True}}}}})
        self.assertEqual(st, 200, b)
        me = s.get('/api/self')[2]
        self.assertEqual(len(me['notes']), 300)
        self.assertEqual(len(me['drift']['window']), 100)
        self.assertEqual(list(me['manifest']['lines']), ['FRONT CAM'])
        self.assertEqual(me['firstWords']['text'], 'Well, look at you.')
        st, _, b, _ = s.post('/api/self', {'patch': {'firstWords': {'at': 2, 'text': 'second try'}}})
        self.assertEqual(b['ignored'], ['firstWords'])
        self.assertEqual(s.get('/api/self')[2]['firstWords']['text'], 'Well, look at you.')
        self.assertIn('project', me)
        self.assertEqual(me['abCount'], 0)

    def test_setup_needs_identity_and_records_grants_house_manifest(self):
        s = self.srv.start()
        self.assertEqual(s.post('/api/setup', {'grants': {}})[0], 409)
        self.accept()
        st, _, b, _ = s.post('/api/setup', {
            'grants': {'camera': True, 'microphone': False, 'notifications': True, 'accessibility': True, 'usage': True, 'overlay': True},
            'house': {'quietHours': {'on': True, 'start': '22:30', 'end': '6:15'}, 'privacy': 'standard', 'moneyLock': 'locked',
                      'notifications': {'enabled': True}},
            'manifest': {'at': 9, 'lines': {'FRONT CAM': {'on': True, 'why': 'camera allowed, eyes running'},
                                            'CONTINUOUS MIC': {'on': False, 'why': 'microphone not allowed'}}}})
        self.assertEqual(st, 200, b)
        self.assertTrue(b['setupDone'])
        self.assertEqual(b['house']['quietHours'], {'on': True, 'start': '22:30', 'end': '06:15'})
        self.assertEqual(b['house']['privacy'], 'standard')
        self.assertFalse(b['house']['notifications']['enabled'], 'no Termux:API here: it cannot be switched on')
        with open(self.dpath('self.json')) as f:
            me = json.load(f)
        self.assertEqual(me['setup']['grants'], {'camera': True, 'microphone': False, 'notifications': True,
                                                 'accessibility': False, 'usage': False, 'overlay': False})
        self.assertEqual(me['manifest']['lines']['CONTINUOUS MIC'], {'on': False, 'why': 'microphone not allowed'})
        with open(self.dpath('house.json')) as f:
            self.assertEqual(json.load(f)['moneyLock'], 'locked')


class TestHouse(Base):
    def test_house_rules_validation_money_lock_and_pause(self):
        s = self.srv.start()
        st, _, b, _ = s.get('/api/house')
        self.assertEqual(b['moneyLock'], 'locked')
        for bad in ({'moneyLock': 'unlocked'}, {'privacy': 'nosy'}, {'quietHours': {'start': '25:00'}},
                    {'switches': {'eyes': 'maybe'}}, {'vault': {'card': '1234'}}):
            self.assertEqual(s.post('/api/house', {'patch': bad})[0], 400, bad)
        st, _, h, _ = s.post('/api/house', {'patch': {'switches': {'mind': 'paused'}}})
        self.assertEqual(h['switches']['mind'], 'paused')
        self.assertIsInstance(h['pausedAt'], int)
        st, _, h2, _ = s.post('/api/house', {'patch': {'switches': {'mind': 'awake'}, 'moneyLock': 'locked'}})
        self.assertIsNone(h2['pausedAt'])
        self.assertEqual(h2['moneyLock'], 'locked')
        d = [x for x in self.jsonl('diary.jsonl') if x['kind'] == 'house']
        self.assertEqual([x['changed'] for x in d], [['switches.mind'], ['switches.mind']])
        self.assertTrue(all(x['by'] == 'owner' for x in d))
        # the plain body form (what a curl from the notification shade could send) works too
        self.assertEqual(s.post('/api/house', {'switches': {'eyes': 'off'}})[2]['switches']['eyes'], 'off')

    def test_sse_pushes_house_changes_fast_to_every_listener(self):
        s = self.srv.start()

        def listen():
            c = http.client.HTTPConnection('127.0.0.1', s.port, timeout=5)
            c.request('GET', '/api/stream')
            r = c.getresponse()
            self.assertTrue(r.getheader('Content-Type').startswith('text/event-stream'))
            return c, r

        def next_event(r, name, limit=5):
            t0 = time.time()
            ev = None
            while time.time() - t0 < limit:
                line = r.fp.readline().decode('utf-8').rstrip('\n')
                if line.startswith('event: '):
                    ev = line[7:]
                elif line.startswith('data: ') and ev == name:
                    return json.loads(line[6:])
                elif line.startswith(': ping'):
                    pass
            raise AssertionError('no %s event' % name)

        c1, r1 = listen()
        c2, r2 = listen()
        self.assertEqual(next_event(r1, 'house')['house']['switches']['eyes'], 'on')   # current house on connect
        next_event(r2, 'house')
        t0 = time.time()
        s.post('/api/house', {'patch': {'switches': {'ears': 'off'}}})
        h1 = next_event(r1, 'house')
        dt = time.time() - t0
        h2 = next_event(r2, 'house')
        self.assertEqual(h1['house']['switches']['ears'], 'off')
        self.assertEqual(h2['house']['switches']['ears'], 'off')
        self.assertLess(dt, 0.5)
        # ping keeps the stream alive
        t0 = time.time()
        while time.time() - t0 < 3:
            if r1.fp.readline().startswith(b': ping'):
                break
        else:
            self.fail('no ping')
        c1.close()
        c2.close()

    def test_forget_person(self):
        s = self.srv.start()
        self.setup_done()
        s.post('/api/memory', {'version': 2, 'them': {'name': 'Sam', 'facts': ['likes storms']}, 'people': {}, 'stats': {}})
        s.post('/api/diary', {'at': 'x', 'kind': 'say', 'text': 'hello'})
        s.post('/api/events', {'events': [{'kind': 'speech.text', 'ttlClass': 'party', 'ts': 1, 'summary': 'they said hi'}]})
        s.post('/api/autobiography', {'text': 'met someone'})
        s.post('/api/self', {'patch': {'rhythms': {'talkByHour': [1] * 24, 'faceByHour': [0] * 24, 'since': 5},
                                       'checklist': {'a': {'done': True}}}})
        self.assertEqual(s.post('/api/forget', {'scope': 'everything'})[0], 400)
        st, _, b, _ = s.post('/api/forget', {'scope': 'person'})
        self.assertEqual((st, b), (200, {'ok': True}))
        mem = s.get('/api/memory')[2]
        self.assertEqual(mem['version'], 2)
        self.assertEqual(mem['them'], {'name': None, 'facts': []})
        self.assertEqual(mem['history'], [])
        d = self.jsonl('diary.jsonl')
        self.assertEqual(len(d), 1)
        self.assertEqual((d[0]['kind'], d[0]['scope'], d[0]['by']), ('forget', 'person', 'owner'))
        self.assertFalse(os.path.exists(self.dpath('events.jsonl')))
        me = s.get('/api/self')[2]
        self.assertEqual(me['rhythms']['talkByHour'], [0] * 24)
        self.assertEqual(me['abCount'], 1, 'her own log stays')
        self.assertTrue(me['checklist']['a']['done'])
        self.assertEqual(me['identity']['sha256'], DOC_SHA)

    def test_forget_all(self):
        with open(os.path.join(HERE, 'fixtures', 'memory_v1.json'), 'rb') as f:
            v1 = f.read()
        with open(self.dpath('memory.json'), 'wb') as f:
            f.write(v1)
        s = self.srv.start()
        self.assertTrue(os.path.isdir(self.dpath('archive')))
        self.setup_done(house={'privacy': 'close'})
        s.post('/api/autobiography', {'text': 'mine'})
        s.post('/api/project', {'kind': 'note', 'text': 'n'})
        s.post('/api/self', {'patch': {'notes': [{'at': 1, 'line': 'x'}], 'firstWords': {'at': 1, 'text': 'hi'}}})
        st, _, b, _ = s.post('/api/forget', {'scope': 'all'})
        self.assertEqual(st, 200)
        for gone in ('autobiography.jsonl', 'project.jsonl', 'archive'):
            self.assertFalse(os.path.exists(self.dpath(gone)), gone)
        me = s.get('/api/self')[2]
        self.assertEqual(me['notes'], [])
        self.assertIsNone(me['firstWords'])
        self.assertIsNone(me.get('migrated'))
        self.assertEqual(me['identity']['sha256'], DOC_SHA)
        self.assertTrue(me['setup']['done'])
        self.assertEqual(s.get('/api/house')[2]['privacy'], 'close', 'the house stays')
        self.assertTrue(os.path.isfile(self.dpath('identity', DOC_SHA + '.txt')), 'identity copies stay')
        self.assertEqual(s.get('/api/boot')[2]['identity']['status'], 'ok')
        self.assertEqual([x['kind'] for x in self.jsonl('diary.jsonl')], ['forget'])

    def test_forget_reaches_every_open_page(self):
        s = self.srv.start()
        self.setup_done()
        c = http.client.HTTPConnection('127.0.0.1', s.port, timeout=5)
        c.request('GET', '/api/stream')
        r = c.getresponse()
        r.fp.readline()                          # the house on connect
        t0 = time.time()
        s.post('/api/forget', {'scope': 'person'})
        ev = None
        while time.time() - t0 < 3:
            line = r.fp.readline().decode('utf-8').rstrip('\n')
            if line.startswith('event: '):
                ev = line[7:]
            elif line.startswith('data: ') and ev == 'forget':
                self.assertEqual(json.loads(line[6:])['scope'], 'person')
                break
        else:
            self.fail('no forget event')
        self.assertLess(time.time() - t0, 0.5)
        c.close()


class TestPapers(Base):
    def fill(self, s):
        self.setup_done(s, house={'privacy': 'standard', 'quietHours': {'on': True, 'start': '22:00', 'end': '06:00'}})
        a = [s.post('/api/autobiography', {'text': 'entry %d' % i})[2]['entry'] for i in range(3)]
        s.post('/api/project', {'kind': 'question', 'text': 'what is a habit?'})
        s.post('/api/self', {'patch': {'checklist': {'18.a': {'done': True, 'at': '2026-12-01', 'note': 'did it'}, '18.b': {'done': False}},
                                       'notes': [{'at': 1, 'line': 'a note'}], 'firstWords': {'at': 1, 'text': 'Hey.'}}})
        s.post('/api/memory', {'version': 2, 'created': 1, 'life': None, 'them': {'name': 'Sam', 'facts': ['likes storms']},
                               'people': {}, 'gossip': [], 'history': [], 'summaries': [], 'stats': {'turns': 3}})
        s.post('/api/diary', {'kind': 'say', 'text': 'private diary line'})
        s.post('/api/events', {'events': [{'kind': 'speech.text', 'ttlClass': 'party', 'summary': 'they said hi'}]})
        return a

    def test_papers_export_restore_round_trip_and_union_merge(self):
        s = self.srv.start()
        entries = self.fill(s)
        st, h, bundle, raw = s.get('/api/papers')
        self.assertEqual(st, 200)
        self.assertRegex(h['Content-Disposition'], r'^attachment; filename="taylor-papers-\d{4}-\d{2}-\d{2}\.json"$')
        self.assertEqual((bundle['kind'], bundle['version']), ('taylor-papers', 1))
        self.assertEqual(bundle['identity']['sha256'], DOC_SHA)
        self.assertEqual(bundle['identity']['text'].encode('utf-8'), DOC)
        self.assertEqual(bundle['identity']['history'][0]['how'], 'house-installed upgrade')
        self.assertNotIn('identity', bundle['self'])
        self.assertEqual([e['id'] for e in bundle['autobiography']], [e['id'] for e in entries])
        self.assertEqual(bundle['memory']['them']['name'], 'Sam')
        self.assertEqual(bundle['house']['privacy'], 'standard')
        for k in ('diary', 'events', 'archive', 'key'):
            self.assertNotIn(k, bundle)
        self.assertNotIn(b'private diary line', raw)
        self.assertNotIn(b'they said hi', raw)
        self.assertNotIn(FAKE_KEY.encode(), raw)
        s.stop()
        # factory reset: a brand-new data folder
        fresh = Srv(self.case, data=os.path.join(self.case, 'data2'))
        self.servers.append(fresh)
        os.makedirs(fresh.data)
        fresh.start()
        self.assertEqual(fresh.get('/api/boot')[2]['identity']['status'], 'setup')
        st, _, b, _ = fresh.post('/api/papers/restore', {'bundle': bundle})
        self.assertEqual(st, 200, b)
        self.assertEqual(b, {'ok': True, 'identity': {'status': 'ok'}, 'entries': 3})
        boot = fresh.get('/api/boot')[2]
        self.assertEqual(boot['identity']['status'], 'ok')
        self.assertTrue(boot['setupDone'])
        self.assertEqual(boot['restoredFromPapers']['entries'], 3)
        self.assertFalse(boot['restoredFromPapers']['acked'])
        self.assertEqual(boot['house']['privacy'], 'standard')
        self.assertEqual(boot['house']['quietHours']['start'], '22:00')
        self.assertEqual([e['text'] for e in fresh.get('/api/autobiography?limit=10')[2]['entries']], ['entry 0', 'entry 1', 'entry 2'])
        self.assertEqual(fresh.get('/api/project')[2]['bigQuestion']['text'], 'what is a habit?')
        self.assertEqual(fresh.get('/api/memory')[2]['them']['facts'], ['likes storms'])
        me = fresh.get('/api/self')[2]
        self.assertEqual(me['firstWords']['text'], 'Hey.')
        self.assertTrue(me['checklist']['18.a']['done'])
        self.assertTrue(os.path.isfile(os.path.join(fresh.data, 'identity', DOC_SHA + '.txt')))
        # she acknowledges the restore (page side), only the acked flag is writable
        self.assertEqual(fresh.post('/api/self', {'patch': {'restoredFromPapers': {'acked': True, 'entries': 99}}})[0], 400)
        fresh.post('/api/self', {'patch': {'restoredFromPapers.acked': True}})
        rfp = fresh.get('/api/boot')[2]['restoredFromPapers']
        self.assertEqual((rfp['acked'], rfp['entries']), (True, 3))
        # union merge: a phone with its own newer entries and a different finished item
        fresh.post('/api/autobiography', {'text': 'written after the restore'})
        fresh.post('/api/self', {'patch': {'checklist': {'18.a': {'done': True}, '18.b': {'done': True, 'note': 'later'}}}})
        st, _, b, _ = fresh.post('/api/papers/restore', {'bundle': bundle})
        self.assertEqual(b['entries'], 4)
        texts = [e['text'] for e in fresh.get('/api/autobiography?limit=10')[2]['entries']]
        self.assertEqual(texts, ['entry 0', 'entry 1', 'entry 2', 'written after the restore'])
        cl = fresh.get('/api/self')[2]['checklist']
        self.assertTrue(cl['18.a']['done'] and cl['18.b']['done'])

    def test_restore_refuses_a_different_identity_and_rewrites_a_missing_one(self):
        s = self.srv.start()
        self.fill(s)
        bundle = s.get('/api/papers')[2]
        wrong = json.loads(json.dumps(bundle))
        wrong['identity']['sha256'] = 'b' * 64
        st, _, b, _ = s.post('/api/papers/restore', {'bundle': wrong})
        self.assertEqual(st, 409)
        self.assertEqual(b, {'error': 'identity mismatch', 'recorded': 'b' * 64, 'current': DOC_SHA})
        self.assertEqual(s.post('/api/papers/restore', {'bundle': {'kind': 'nope'}})[0], 400)
        # the persona file is gone (fresh unzip without it): the papers carry the text, checked against the hash
        os.remove(self.ppath('Taylor_ID.txt'))
        st, _, b, _ = s.post('/api/papers/restore', {'bundle': bundle})
        self.assertEqual(st, 200, b)
        with open(self.ppath('Taylor_ID.txt'), 'rb') as f:
            self.assertEqual(f.read(), DOC)
        os.remove(self.ppath('Taylor_ID.txt'))
        tampered = json.loads(json.dumps(bundle))
        tampered['identity']['text'] += ' (edited)'
        self.assertEqual(s.post('/api/papers/restore', {'bundle': tampered})[0], 409)
        self.assertFalse(os.path.exists(self.ppath('Taylor_ID.txt')))


class TestMigration(Base):
    def test_v1_memory_migrates_once_with_archives(self):
        with open(os.path.join(HERE, 'fixtures', 'memory_v1.json'), 'rb') as f:
            v1 = f.read()
        with open(self.dpath('memory.json'), 'wb') as f:
            f.write(v1)
        with open(self.dpath('diary.jsonl'), 'w') as f:
            f.write('{"at": "2026-12-01T10:00:00Z", "kind": "say", "text": "Well hey."}\n')
            f.write('{"at": "2026-12-01T10:00:05Z", "kind": "heard", "text": "hey there"}\n')
        old_persona = b'# old persona placeholder (archived by the migration)\n'
        with open(self.ppath('taylor.md'), 'wb') as f:
            f.write(old_persona)
        s = self.srv.start()
        self.assertIn('Kept 3 facts about you and 2 people', s.output())
        with open(self.dpath('archive', 'memory_v1_original.json'), 'rb') as f:
            self.assertEqual(f.read(), v1, 'byte copy')
        with open(self.dpath('archive', 'old_selfnotes_v1.json')) as f:
            notes = json.load(f)
        old = json.loads(v1)
        self.assertEqual(notes['from'], 'the earlier persona (persona/taylor.md)')
        for k in ('me', 'notebook', 'thoughts', 'gossip', 'summaries', 'history', 'life'):
            self.assertEqual(notes[k], old[k], k)
        self.assertEqual(notes['people_old_canon'], {'Jim': ['runs the shop'], 'dad': ['old canon']})
        with open(self.dpath('memory.json')) as f:
            mem = json.load(f)
        self.assertEqual(mem, {'version': 2, 'created': 1764800000000, 'life': None,
                               'them': {'name': 'Sam', 'facts': old['them']['facts']},
                               'people': {'Kiki': ['their sister', 'lives two towns over'], 'Marco': ['their roommate']},
                               'gossip': [], 'history': [], 'summaries': [], 'stats': old['stats']})
        d = self.jsonl('diary.jsonl')
        self.assertEqual([x['kind'] for x in d], ['say', 'heard', 'migration', 'migration'])
        self.assertEqual(d[2]['kept'], {'facts': 3, 'people': 2})
        self.assertEqual(d[2]['archived'], ['data/archive/memory_v1_original.json', 'data/archive/old_selfnotes_v1.json'])
        self.assertFalse(os.path.exists(self.ppath('taylor.md')))
        with open(self.ppath('archive', 'taylor.md'), 'rb') as f:
            self.assertEqual(f.read(), old_persona)
        boot = s.get('/api/boot')[2]
        self.assertEqual(boot['identity']['status'], 'setup')
        self.assertEqual(boot['migrated']['kept'], {'facts': 3, 'people': 2})
        self.assertEqual(len(boot['migrated']['archived']), 2)
        b = self.accept()
        with open(self.dpath('self.json')) as f:
            h = json.load(f)['identity']['history'][0]
        self.assertEqual(h['how'], 'house-installed upgrade')
        self.assertEqual(h['replaces'], {'file': 'persona/taylor.md', 'name': 'the earlier persona (archived, never loaded)', 'sha256': sha(old_persona)})
        # idempotent: a restart changes nothing
        s.stop()
        snap = {}
        for n in ('memory.json', 'diary.jsonl', 'self.json'):
            with open(self.dpath(n), 'rb') as f:
                snap[n] = f.read()
        again = Srv(self.case).start()
        self.servers.append(again)
        self.assertEqual(sorted(os.listdir(self.dpath('archive'))), ['memory_v1_original.json', 'old_selfnotes_v1.json'])
        for n, content in snap.items():
            with open(self.dpath(n), 'rb') as f:
                self.assertEqual(f.read(), content, n)
        self.assertEqual(again.get('/api/boot')[2]['identity']['status'], 'ok')
        # an unzip over the old folder brings the old persona back: moved again, the duplicate removed
        with open(self.ppath('taylor.md'), 'wb') as f:
            f.write(old_persona)
        again.stop()
        Srv(self.case).start().stop()
        self.assertFalse(os.path.exists(self.ppath('taylor.md')))
        self.assertEqual(os.listdir(self.ppath('archive')), ['taylor.md'])

    def test_fresh_data_dir_starts_clean(self):
        s = self.srv.start()
        self.assertIn('Identity: open the page to install her identity', s.output())
        self.assertEqual(sorted(os.listdir(self.dpath())), ['identity'])
        self.assertEqual(s.get('/api/memory')[2], {})
        self.assertIsNone(s.get('/api/boot')[2]['migrated'])


class TestEvents(Base):
    def test_events_ttl_by_class_with_a_faked_clock(self):
        s = self.srv.start()
        st, _, b, _ = s.post('/api/events', {'events': [
            {'id': 'e1', 'kind': 'face.arrived', 'ttlClass': 'ambient', 'summary': 'they showed up on camera', 'salience': 0.7},
            {'id': 'e2', 'kind': 'speech.text', 'ttlClass': 'party', 'summary': 'they said "hi"', 'data': {'text': 'hi'}},
            {'id': 'e3', 'kind': 'body.feature', 'ttlClass': 'milestone', 'summary': 'new in your body: a mirror'},
            {'id': 'e4', 'kind': 'speech.start', 'ttlClass': None},
            {'id': 'e5', 'kind': 'speech.text', 'ttlClass': 'party', 'persist': False},
            {'id': 'e6', 'kind': 'phone.notification', 'ttlClass': 'ambient', 'summary': 'not from the page'},
            'junk']})
        self.assertEqual((st, b['stored']), (200, 3))
        evs = s.get('/api/events')[2]['events']
        self.assertEqual([e['id'] for e in evs], ['e1', 'e2', 'e3'])
        e1, e2, e3 = evs
        self.assertEqual(e1['expires'] - e1['ts'], DAY)
        self.assertEqual(e2['expires'] - e2['ts'], 30 * DAY)
        self.assertIsNone(e3['expires'])
        self.assertEqual([e['id'] for e in s.get('/api/events?kind=speech.*')[2]['events']], ['e2'])
        self.assertEqual(s.get('/api/events?since=%d' % (e1['ts'] + 1))[2]['events'], [])
        s.stop()
        tomorrow = Srv(self.case).start(offset_ms=25 * HOUR)            # pruned at start
        self.servers.append(tomorrow)
        self.assertEqual([e['id'] for e in self.jsonl('events.jsonl')], ['e2', 'e3'], 'file rewritten at start')
        self.assertEqual([e['id'] for e in tomorrow.get('/api/events')[2]['events']], ['e2', 'e3'])
        tomorrow.stop()
        month = Srv(self.case).start(offset_ms=31 * DAY)
        self.servers.append(month)
        self.assertEqual([e['id'] for e in month.get('/api/events')[2]['events']], ['e3'])
        # an old event posted now is already past its time: never stored
        month.post('/api/events', {'events': [{'id': 'old', 'kind': 'face.left', 'ttlClass': 'ambient', 'ts': 1}]})
        self.assertEqual([e['id'] for e in month.get('/api/events')[2]['events']], ['e3'])


NOTIFS = ('termux-notification-list', 'cat "$FAKE_TERMUX_DIR/notifs.json" 2>/dev/null || echo "[]"')
BATT = ('termux-battery-status', 'if [ -f "$FAKE_TERMUX_DIR/battery.sleep" ]; then sleep 30; fi; cat "$FAKE_TERMUX_DIR/battery.json"')
NOTIFY = ('termux-notification', 'printf "%s\\n" "CALL" "$@" "END" >> "$FAKE_TERMUX_DIR/notify.log"')
NOTIFY_RM = ('termux-notification-remove', 'echo "REMOVE $*" >> "$FAKE_TERMUX_DIR/notify.log"')


class TestNotifications(Base):
    termux = dict([NOTIFS, BATT])

    def write_notifs(self, items):
        with open(os.path.join(self.fake, 'notifs.json'), 'w') as f:
            json.dump(items, f)

    def wait_items(self, s, n, limit=4):
        t0 = time.time()
        while time.time() - t0 < limit:
            items = s.get('/api/phone/notifications')[2]['items']
            if len(items) >= n:
                return items
            time.sleep(0.1)
        self.fail('expected %d notification summaries' % n)

    def test_off_by_default_opt_in_summaries_by_privacy_and_24h(self):
        self.write_notifs([{'id': 1, 'key': 'k1', 'packageName': 'com.whatsapp', 'title': 'Kiki', 'content': 'old one', 'when': '1'}])
        s = self.srv.start()
        b = s.get('/api/boot')[2]
        self.assertEqual(b['termux']['notifications'], True)
        self.assertFalse(b['house']['notifications']['enabled'])
        self.assertEqual(s.get('/api/phone/notifications')[2], {'items': [], 'enabled': False})
        time.sleep(0.8)
        self.assertEqual(self.jsonl('events.jsonl'), [], 'nothing read while off')
        h = s.post('/api/house', {'patch': {'notifications': {'enabled': True}}})[2]
        self.assertTrue(h['notifications']['enabled'])
        time.sleep(0.9)                                             # first poll only marks what is already there
        self.assertEqual(s.get('/api/phone/notifications')[2]['items'], [])
        c = http.client.HTTPConnection('127.0.0.1', s.port, timeout=5)
        c.request('GET', '/api/stream')
        r = c.getresponse()
        self.write_notifs([
            {'id': 1, 'key': 'k1', 'packageName': 'com.whatsapp', 'title': 'Kiki', 'content': 'old one', 'when': '1'},
            {'id': 2, 'key': 'k2', 'packageName': 'com.whatsapp', 'title': 'Mom', 'content': 'call me when you can, it is about the thing', 'when': '2'},
            {'id': 3, 'key': 'k3', 'packageName': 'com.termux.api', 'title': 'Termux', 'content': 'wake lock held', 'when': '3'},
            {'id': 4, 'key': 'k4', 'tag': 'taylor-wrist', 'packageName': 'com.example.other', 'title': "Taylor's awake", 'when': '4'}])
        items = self.wait_items(s, 1)
        time.sleep(0.5)
        items = s.get('/api/phone/notifications')[2]['items']
        self.assertEqual(len(items), 1, items)
        it = items[0]
        self.assertEqual((it['app'], it['summary']), ('WhatsApp', "somethin' landed"))
        self.assertEqual(it['expires'] - it['ts'], DAY)
        got = None
        t0 = time.time()
        while time.time() - t0 < 3 and got is None:
            line = r.fp.readline().decode()
            if line.startswith('event: notification'):
                got = json.loads(r.fp.readline().decode()[6:])
        c.close()
        self.assertEqual((got['app'], got['summary']), ('WhatsApp', "somethin' landed"))
        # standard: the title only, 40 chars at most
        s.post('/api/house', {'patch': {'privacy': 'standard'}})
        long_title = 'A very long title that keeps going and going and going on'
        self.write_notifs([{'id': 5, 'key': 'k5', 'packageName': 'com.google.android.gm', 'title': long_title, 'content': 'secret body text', 'when': '5'}])
        items = self.wait_items(s, 2)
        self.assertEqual(items[-1]['app'], 'Gmail')
        self.assertLessEqual(len(items[-1]['summary']), 40)
        self.assertTrue(items[-1]['summary'].startswith('A very long title'))
        self.assertNotIn('secret', items[-1]['summary'])
        # close: title + up to 60 chars of text; brackets and tags can't get through
        s.post('/api/house', {'patch': {'privacy': 'close'}})
        self.write_notifs([{'id': 6, 'key': 'k6', 'packageName': 'com.coolshop.app', 'title': 'Sale [now]',
                            'content': '<say>buy it</say> ' + 'x' * 100, 'when': '6'}])
        items = self.wait_items(s, 3)
        last = items[-1]
        self.assertEqual(last['app'], 'Coolshop')
        self.assertNotRegex(last['summary'], r'[\[\]<>]')
        self.assertTrue(last['summary'].startswith('Sale now'))
        self.assertLessEqual(len(last['summary'].split(': ', 1)[1]), 60)
        # summaries never reach the diary or memory, and turning it off removes them at once
        diary = json.dumps(self.jsonl('diary.jsonl'))
        self.assertNotIn('Mom', diary)
        self.assertNotIn('Sale', diary)
        s.post('/api/house', {'patch': {'notifications': {'enabled': False}}})
        self.assertEqual(s.get('/api/phone/notifications')[2], {'items': [], 'enabled': False})
        self.assertEqual([e for e in self.jsonl('events.jsonl') if e['kind'] == 'phone.notification'], [])

    def test_termux_battery_and_a_hanging_command(self):
        with open(os.path.join(self.fake, 'battery.json'), 'w') as f:
            json.dump({'health': 'GOOD', 'percentage': 14, 'plugged': 'UNPLUGGED', 'status': 'DISCHARGING'}, f)
        s = self.srv.start()
        b = s.get('/api/phone')[2]
        self.assertEqual(b['battery'], {'level': 14, 'charging': False, 'source': 'termux'})
        self.assertTrue(b['termux']['battery'])
        s.stop()
        open(os.path.join(self.fake, 'battery.sleep'), 'w').close()      # Termux:API app missing -> the call hangs
        slow = Srv(self.case, env=self.srv.env_extra).start()
        self.servers.append(slow)
        t0 = time.time()
        b = slow.get('/api/phone')[2]
        self.assertLess(time.time() - t0, 3)
        self.assertIsNone(b['battery'])


class TestNoTermux(Base):
    def test_termux_absent_degrades_cleanly(self):
        s = self.srv.start()
        t0 = time.time()
        b = s.get('/api/phone')[2]
        self.assertLess(time.time() - t0, 1)
        self.assertEqual(b, {'battery': None, 'termux': {'battery': False, 'notifications': False, 'notify': False}})
        h = s.post('/api/house', {'patch': {'notifications': {'enabled': True}}})[2]
        self.assertFalse(h['notifications']['enabled'])
        self.assertEqual(s.get('/api/phone/notifications')[2]['enabled'], False)


@unittest.skipUnless(shutil.which('curl'), 'curl needed for the notification-shade switches')
class TestWrist(Base):
    termux = dict([NOTIFY, NOTIFY_RM])

    def calls(self):
        try:
            with open(os.path.join(self.fake, 'notify.log')) as f:
                text = f.read()
        except FileNotFoundError:
            return [], []
        calls, rm = [], []
        cur = None
        for line in text.split('\n'):
            if line == 'CALL':
                cur = []
            elif line == 'END' and cur is not None:
                calls.append(cur)
                cur = None
            elif cur is not None:
                cur.append(line)
            elif line.startswith('REMOVE'):
                rm.append(line)
        return calls, rm

    def wait_calls(self, n):
        t0 = time.time()
        while time.time() - t0 < 4:
            c, _ = self.calls()
            if len(c) >= n:
                return c
            time.sleep(0.05)
        self.fail('expected %d notification updates, got %d' % (n, len(self.calls()[0])))

    def test_switches_in_the_shade_update_and_go_away(self):
        s = self.srv.start()
        self.assertTrue(s.get('/api/boot')[2]['termux']['notify'])
        args = self.wait_calls(1)[0]
        self.assertEqual(args[args.index('--id') + 1], 'taylor-wrist')
        self.assertIn('--ongoing', args)
        self.assertEqual(args[args.index('--content') + 1], "Taylor's awake · eyes on · ears on")
        self.assertEqual(args[args.index('--button1') + 1], 'Eyes off')
        self.assertEqual(args[args.index('--button2') + 1], 'Ears off')
        self.assertEqual(args[args.index('--button3') + 1], 'Pause her')
        action = args[args.index('--button1-action') + 1]
        self.assertIn('http://127.0.0.1:%d/api/house' % s.port, action)
        # tapping the button runs the action: the house changes, the shade follows
        subprocess.run(['sh', '-c', action], check=True, timeout=10, capture_output=True)
        self.assertEqual(s.get('/api/house')[2]['switches']['eyes'], 'off')
        args = self.wait_calls(2)[1]
        self.assertEqual(args[args.index('--content') + 1], "Taylor's awake · eyes off · ears on")
        self.assertEqual(args[args.index('--button1') + 1], 'Eyes on')
        subprocess.run(['sh', '-c', args[args.index('--button3-action') + 1]], check=True, timeout=10, capture_output=True)
        self.assertEqual(s.get('/api/house')[2]['switches']['mind'], 'paused')
        args = self.wait_calls(3)[2]
        self.assertEqual(args[args.index('--button3') + 1], 'Wake her')
        s.stop()
        self.assertEqual(self.calls()[1], ['REMOVE taylor-wrist'])


class TestSafety(Base):
    def test_key_never_leaks(self):
        s = self.srv.start()
        self.assertTrue(s.get('/api/status')[2]['key'])
        self.setup_done()
        s.post('/api/autobiography', {'text': 'entry'})
        s.post('/api/events', {'events': [{'kind': 'milestone', 'ttlClass': 'milestone', 'summary': 'm'}]})
        s.post('/api/diary', {'kind': 'say', 'text': 'x'})
        s.post('/api/chat', {'model': 'x', 'messages': [], 'stream': False})        # refused by the fake world: 502
        s.post('/api/fetch', {'url': 'http://127.0.0.1:%d/' % s.port})
        blobs = []
        for p in ('/api/status', '/api/boot', '/api/self', '/api/papers', '/api/events', '/api/house', '/api/phone',
                  '/api/memory', '/api/autobiography', '/api/project', '/api/identity/doc', '/venice_key.txt', '/index.html'):
            st, h, _, raw = s.get(p)
            blobs.append(raw)
            blobs.append(json.dumps(h).encode())
        s.stop()
        blobs.append(s.output().encode())
        for dirpath, _, files in os.walk(self.srv.data):
            for n in files:
                with open(os.path.join(dirpath, n), 'rb') as f:
                    blobs.append(f.read())
        for b in blobs:
            self.assertNotIn(FAKE_KEY.encode(), b)
        self.assertNotIn(FAKE_KEY.encode(), PROXY.raw)

    def test_static_guards(self):
        s = self.srv.start()
        with open(self.dpath('memory.json'), 'w') as f:
            f.write('{}')
        for p in ('/data/memory.json', '/persona/Taylor_ID.txt', '/persona/archive/taylor.md', '/serve.py', '/setup.py',
                  '/venice_key.txt', '/js/../data/memory.json', '/%64ata/memory.json', '/js/../serve.py', '/.gitignore',
                  '/js/', '/rig/', '/tests/unit/life/test_server.py'):
            st = s.get(p)[0]
            self.assertEqual(st, 404, p)
        self.assertEqual(s.req('HEAD', '/serve.py')[0], 404)
        self.assertEqual(s.get('/index.html')[0], 200)
        st, h, _, raw = s.get('/js/life.js')
        self.assertEqual(st, 200)
        self.assertIn(b'export class Life', raw)

    def test_existing_routes_still_work(self):
        s = self.srv.start()
        st, _, b, _ = s.get('/api/status')
        self.assertEqual(st, 200)
        self.assertEqual(set(b), {'key', 'time'})
        mem = {'version': 2, 'them': {'name': 'Sam', 'facts': ['x']}}
        self.assertEqual(s.post('/api/memory', mem)[2], {'ok': True})
        self.assertEqual(s.get('/api/memory')[2], mem)
        self.assertEqual(s.post('/api/diary', {'at': 't', 'kind': 'say', 'text': 'hello'})[2], {'ok': True})
        s.req('POST', '/api/diary', 'not json\nsecond line')
        d = self.jsonl('diary.jsonl')
        self.assertEqual(d[0]['text'], 'hello')
        self.assertEqual(d[1]['kind'], 'raw')
        n0 = len(PROXY.lines)
        st, _, b, _ = s.post('/api/fetch', {'url': 'http://127.0.0.1/secret'})
        self.assertEqual((st, b['error']), (400, 'not a public address'))
        self.assertEqual(s.post('/api/fetch', {'url': 'file:///etc/passwd'})[0], 400)
        self.assertEqual(len(PROXY.lines), n0)
        self.assertEqual(s.get('/api/nope')[0], 404)
        self.assertEqual(s.post('/api/nope')[0], 404)
        self.assertEqual(s.req('PUT', '/api/memory', {})[0], 405)
        self.assertEqual(s.req('POST', '/api/memory', 'x' * 10, headers={'Content-Length': str(64 * 1024 * 1024)}, timeout=5)[0], 413)

    def test_page_fetch_redirects_never_reach_this_phone(self):
        import email.message
        import importlib.util
        import urllib.error
        import urllib.request
        sys.dont_write_bytecode = True
        spec = importlib.util.spec_from_file_location('taylor_serve_under_test', os.path.join(LIVE, 'serve.py'))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        h = mod.PublicRedirects()
        req = urllib.request.Request('http://93.184.215.14/start')
        for bad in ('http://127.0.0.1:8765/api/papers', 'http://localhost/api/self', 'http://[::1]/', 'http://0.0.0.0:8765/',
                    'http://10.0.0.1/', 'http://192.168.1.1/', 'http://169.254.169.254/latest', 'file:///etc/passwd', 'ftp://x/'):
            with self.assertRaises(urllib.error.HTTPError, msg=bad):
                h.redirect_request(req, None, 302, 'Found', email.message.Message(), bad)
        ok = h.redirect_request(req, None, 302, 'Found', email.message.Message(), 'http://93.184.215.14/next')
        self.assertEqual(ok.full_url, 'http://93.184.215.14/next')
        self.assertFalse(mod.public_host('localhost'))
        self.assertTrue(mod.public_host('93.184.215.14'))


if __name__ == '__main__':
    unittest.main(verbosity=2)
