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
import re
import shutil
import signal
import socket
import socketserver
import subprocess
import sys
import threading
import time
import unittest
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
LIVE = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
LIVE2 = os.environ.get('TAYLOR_LIVE2', '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2')
TESTDATA = os.path.join(LIVE2, 'testdata')
# his identity: the sha the page pins (config.js) and the doc in live/persona
with open(os.path.join(LIVE, 'js', 'config.js'), encoding='utf-8') as _f:
    DOC_SHA = re.search(r"expectedSha256:\s*'([0-9a-f]{64})'", _f.read()).group(1)
# the earlier Taylor's identity (she/her): only its checksum string is used here, never her bytes
HER_SHA = 'e03b7d94dbb44bb8cd8855ea05c020f8e34badb6920f3f8619a42fb4d18b8114'
FENCED = ('/api/chat', '/api/memory', '/api/self', '/api/autobiography', '/api/diary', '/api/events', '/api/people',
          '/api/appearance', '/api/glance')
# the build the page runs (config.js BUILD_ID): fenced POSTs carry it, as main.js does
with open(os.path.join(LIVE, 'js', 'config.js'), encoding='utf-8') as _f:
    BUILD_ID = re.search(r"export const BUILD_ID = '([^']+)';", _f.read()).group(1)
FAKE_KEY = 'sk-test-NEVER-LEAK-0f9e8d7c6b5a4f3e'
# the owner's Safety checks (serve.py SAFETY_ITEMS): alive3's four and his own phone's five (hands slice 1)
SAFETY_ITEMS = ('privacy', 'honesty', 'breaker', 'handsLimits', 'refusalStop', 'batteryStop', 'phoneLimits',
                'captionFloor', 'addons')


def safety_all_on(limit=None):
    return dict({k: 'on' for k in SAFETY_ITEMS}, breakerLimit=limit)
if LIVE not in sys.path:
    sys.path.insert(0, LIVE)
from hands import pair as PAIR  # noqa: E402  (the owner's pairing: a code written as `serve.py --pair` writes it)
HOUR = 3_600_000
DAY = 24 * HOUR


def find_doc():
    for p in (os.path.join(LIVE, 'persona', 'Taylor_ID.txt'),):
        if os.path.isfile(p):
            with open(p, 'rb') as f:
                b = f.read()
            if hashlib.sha256(b).hexdigest() == DOC_SHA:
                return b
    raise unittest.SkipTest('identity doc not found')


DOC = find_doc()
RUN = os.path.join(TESTDATA, 'life_run_%d_%d' % (int(time.time()), os.getpid()))
FAILED = []


def datetime_ms(t):
    import datetime
    return int(datetime.datetime.fromisoformat(str(t).replace('Z', '+00:00')).timestamp() * 1000)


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
    def __init__(self, case_dir, env=None, persona=None, data=None, rig=None):
        self.dir = case_dir
        self.rig = rig
        self.data = data or os.path.join(case_dir, 'data')
        self.persona = persona or os.path.join(case_dir, 'persona', 'Taylor_ID.txt')
        self.env_extra = env or {}
        self.p = None
        self.cookie = None          # the owner's cookie once pair() ran: sent on every request (owner=False: not)
        self.offset_ms = 0

    def now_ms(self):
        return int(time.time() * 1000) + self.offset_ms

    def pair(self):
        """Pair this client as the owner's page: a live code written as `serve.py --pair` writes it, then the six words
        posted to /api/pair; the cookie rides on every request from here on."""
        code = PAIR.new_code()
        PAIR.write_code(os.path.join(self.data, 'owner'), code, self.now_ms())
        c = http.client.HTTPConnection('127.0.0.1', self.port, timeout=15)
        c.request('POST', '/api/pair', body=json.dumps({'code': code}), headers={'Content-Type': 'application/json'})
        r = c.getresponse()
        r.read()
        m = re.search(r'taylor_owner=([0-9a-f]{64})', r.getheader('Set-Cookie') or '')
        c.close()
        assert r.status == 200 and m, r.status
        self.cookie = 'taylor_owner=' + m.group(1)
        return self.cookie

    def start(self, offset_ms=0, env=None):
        self.offset_ms = offset_ms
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
                                   '--data', self.data, '--persona', self.persona] + (['--rig', self.rig] if self.rig else []),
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

    def recorded_sha(self):
        try:
            with open(os.path.join(self.data, 'self.json'), encoding='utf-8') as f:
                return ((json.load(f) or {}).get('identity') or {}).get('sha256')
        except (OSError, ValueError):
            return None

    def req(self, method, path, body=None, headers=None, timeout=15, ident=True, build=True, owner=True):
        """ident=True: a page loaded with the identity on record (sends X-Taylor-Identity on fenced POSTs, as main.js
        does); a string sends that sha; False sends none (a stale tab). build=True sends this build's X-Taylor-Build;
        a string sends that; False none (a tab from before an update). owner=True sends the owner's cookie once pair()
        ran; False sends none (an unpaired page)."""
        c = http.client.HTTPConnection('127.0.0.1', self.port, timeout=timeout)
        h = dict(headers or {})
        if owner and self.cookie and 'Cookie' not in h:
            h['Cookie'] = self.cookie
        if method == 'POST' and path.split('?', 1)[0] in FENCED and 'X-Taylor-Identity' not in h and ident:
            v = self.recorded_sha() if ident is True else ident
            if v:
                h['X-Taylor-Identity'] = v
        if method == 'POST' and path.split('?', 1)[0] in FENCED and 'X-Taylor-Build' not in h and build:
            h['X-Taylor-Build'] = BUILD_ID if build is True else build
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

    def post(self, path, body=None, ident=True, build=True, owner=True):
        return self.req('POST', path, body if body is not None else {}, ident=ident, build=build, owner=owner)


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

    def people(self):
        with open(self.dpath('people.json'), encoding='utf-8') as f:
            return json.load(f)

    def owner_blank(self):
        """people.json is the maker stub: the owner's record knows nothing yet."""
        if not os.path.exists(self.dpath('people.json')):
            return
        o = self.people()['people']['owner']
        self.assertEqual((o['names'], o['facts'], o['theirPeople'], o['maker']), ([], [], {}, True))
        self.assertEqual(list(self.people()['people']), ['owner'])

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
        self.assertEqual(b['identity']['current']['bytes'], len(DOC))
        self.assertIsNone(b['identity']['recorded'])
        self.assertFalse(b['setupDone'])
        self.assertIsNone(b['migrated'])
        self.assertEqual(b['house']['moneyLock'], 'locked')
        # the owner's Safety switch: on by default (a master in switches; the checks under house.safety read on when missing)
        # (alive3 A4) and his hands on their phone: off until the owner switches them on; (hands slice 1) his screen, his
        # style and his add-ons too
        self.assertEqual(b['house']['switches'], {'eyes': 'on', 'ears': 'on', 'voice': 'on', 'mind': 'awake', 'will': 'off', 'safety': 'on',
                                                  'hands': 'off', 'screen': 'off', 'style': 'off', 'addons': 'off'})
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
        self.assertEqual(ident['bytes'], len(DOC))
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

    def test_project_log_retired_get_still_empty_shaped(self):
        # his own things are the ledger and the archive in self.json; the earlier Taylor's project log is retired
        s = self.srv.start()
        empty = {'bigQuestion': None, 'watchlist': [], 'experiments': [], 'deadEnds': [], 'notes': [],
                 'lastUpdate': None, 'monthlyDue': False}
        self.assertEqual(s.get('/api/project')[2], empty)
        st, _, b, _ = s.post('/api/project', {'kind': 'question', 'text': 'what does a body teach that words cannot?'})
        self.assertEqual(st, 410)
        self.assertIn('retired', b['error'])
        self.assertEqual(s.req('DELETE', '/api/project')[0], 405)
        self.assertEqual(s.get('/api/project')[2], empty)
        self.assertFalse(os.path.exists(self.dpath('project.jsonl')))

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
            'manifest': {'at': 5, 'lines': {'FRONT CAM': {'on': True, 'why': 'x'}, 'BOGUS': {'on': True}}},
            'ledger': [{'at': 1, 'kind': 'open', 'what': 'lot 214', 'price': '$1,250', 'why': 'cheap'}] * 400,
            'archive': [{'at': 1, 'what': 'Wolfe 1938', 'read': 'starched'}] * 301}})
        self.assertEqual(st, 200, b)
        me = s.get('/api/self')[2]
        self.assertEqual(len(me['notes']), 300)
        self.assertEqual((len(me['ledger']), len(me['archive'])), (300, 300))
        self.assertEqual(me['ledger'][0]['price'], '$1,250')
        self.assertEqual(s.post('/api/self', {'patch': {'ledger': 'not a list'}})[0], 400)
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
        s.post('/api/memory', {'version': 3, 'history': [{'role': 'user', 'content': 'hi', 'who': 'owner'}], 'stats': {}})
        P = s.get('/api/people')[2]
        P['people']['owner']['names'] = [{'name': 'Sam', 'at': None, 'from': 'they said'}]
        P['people']['owner']['facts'] = [{'text': 'likes storms', 'at': None, 'from': 'they said'}]
        st, _, b, _ = s.post('/api/people', {'rev': P['rev'], 'patch': {'people': P['people']}})
        self.assertEqual(st, 200, b)
        s.post('/api/diary', {'at': 'x', 'kind': 'say', 'text': 'hello'})
        s.post('/api/events', {'events': [{'kind': 'speech.text', 'ttlClass': 'party', 'ts': 1, 'summary': 'they said hi'}]})
        s.post('/api/autobiography', {'text': 'met someone'})
        s.post('/api/self', {'patch': {'rhythms': {'talkByHour': [1] * 24, 'faceByHour': [0] * 24, 'since': 5},
                                       'checklist': {'a': {'done': True}}}})
        self.assertEqual(s.post('/api/forget', {'scope': 'everything'})[0], 400)
        st, _, b, _ = s.post('/api/forget', {'scope': 'person'})
        self.assertEqual((st, b), (200, {'ok': True}))
        mem = s.get('/api/memory')[2]
        self.assertEqual(mem['version'], 3)
        self.assertNotIn('them', mem)
        self.owner_blank()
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
        s.post('/api/self', {'patch': {'notes': [{'at': 1, 'line': 'x'}], 'firstWords': {'at': 1, 'text': 'hi'},
                                       'ledger': [{'at': 1, 'kind': 'note', 'what': 'x', 'price': '', 'why': ''}],
                                       'archive': [{'at': 1, 'what': 'y', 'read': 'z'}]}})
        st, _, b, _ = s.post('/api/forget', {'scope': 'all'})
        self.assertEqual(st, 200)
        for gone in ('autobiography.jsonl', 'project.jsonl', 'archive'):
            self.assertFalse(os.path.exists(self.dpath(gone)), gone)
        me = s.get('/api/self')[2]
        self.assertEqual(me['notes'], [])
        self.assertEqual((me['ledger'], me['archive']), ([], []))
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
        s.post('/api/self', {'patch': {'checklist': {'18.a': {'done': True, 'at': '2026-12-01', 'note': 'did it'}, '18.b': {'done': False}},
                                       'notes': [{'at': 1, 'line': 'a note'}], 'firstWords': {'at': 1, 'text': 'Hey.'},
                                       'ledger': [{'at': 1, 'kind': 'note', 'what': 'Wolfe estate lot', 'price': '', 'why': 'watching'}],
                                       'archive': [{'at': 1, 'what': '1938 Wolfe tie', 'read': 'hand-rolled edges'}]}})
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
        # papers restore brings Safety back on, every check (the page says so)
        self.assertEqual(b, {'ok': True, 'identity': {'status': 'ok'}, 'entries': 3, 'safety': 'on'})
        boot = fresh.get('/api/boot')[2]
        self.assertEqual(boot['identity']['status'], 'ok')
        self.assertTrue(boot['setupDone'])
        self.assertEqual(boot['restoredFromPapers']['entries'], 3)
        self.assertFalse(boot['restoredFromPapers']['acked'])
        self.assertEqual(boot['house']['privacy'], 'standard')
        self.assertEqual(boot['house']['quietHours']['start'], '22:00')
        self.assertEqual([e['text'] for e in fresh.get('/api/autobiography?limit=10')[2]['entries']], ['entry 0', 'entry 1', 'entry 2'])
        self.assertEqual(fresh.get('/api/project')[2]['bigQuestion'], None, 'the project log is retired')
        self.assertEqual(fresh.get('/api/memory')[2]['them']['facts'], ['likes storms'])
        me = fresh.get('/api/self')[2]
        self.assertEqual(me['firstWords']['text'], 'Hey.')
        self.assertTrue(me['checklist']['18.a']['done'])
        self.assertEqual(me['ledger'][0]['what'], 'Wolfe estate lot')
        self.assertEqual(me['archive'][0]['read'], 'hand-rolled edges')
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
        # alive2 A3: nothing of the old persona's is seeded into his memory; he starts out not knowing them
        self.assertIn('he starts out not knowing you', s.output())
        self.assertNotIn('Kept', s.output())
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
        self.assertEqual(mem, {'version': 3, 'created': 1764800000000, 'life': None,
                               'gossip': [], 'history': [], 'summaries': [],
                               'stats': {'turns': 0, 'firstMet': None, 'lastHeard': None}})
        # their names and facts only keep his searches off their business (guard-only, never shown to him)
        with open(self.dpath('owner', 'guard_terms.json')) as f:
            g = json.load(f)
        self.assertEqual(sorted(g['names']), ['Kiki', 'Marco', 'Sam'])
        self.assertEqual(g['facts'][:3], old['them']['facts'])
        self.assertNotIn('Jim', g['names'])
        d = self.jsonl('diary.jsonl')
        self.assertEqual([x['kind'] for x in d], ['say', 'heard', 'migration', 'migration'])
        self.assertEqual(d[2]['kept'], {'facts': 0, 'people': 0, 'guardTerms': 9})
        self.assertEqual(d[2]['archived'], ['data/archive/memory_v1_original.json', 'data/archive/old_selfnotes_v1.json'])
        self.assertFalse(os.path.exists(self.ppath('taylor.md')))
        with open(self.ppath('archive', 'taylor.md'), 'rb') as f:
            self.assertEqual(f.read(), old_persona)
        boot = s.get('/api/boot')[2]
        self.assertEqual(boot['identity']['status'], 'setup')
        self.assertEqual(boot['migrated']['kept'], {'facts': 0, 'people': 0, 'guardTerms': 9})
        # the page's privacy guard gets them (js/guards.js); they never reach what he reads
        self.assertEqual(sorted(boot['guardTerms']['names']), ['Kiki', 'Marco', 'Sam'])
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
        self.assertIn('Identity: open the page to install his identity', s.output())
        # (alive3 A1) nothing of his: only the house's own lock, lease record, port and tokens (0600) beside the identity
        self.assertEqual(sorted(os.listdir(self.dpath())), ['identity', 'mind.json', 'port', 'reply.token', 'runner.token', 'serve.lock'])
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
        self.assertEqual((it['app'], it['summary']), ('WhatsApp', 'something landed'))
        self.assertEqual(it['expires'] - it['ts'], DAY)
        got = None
        t0 = time.time()
        while time.time() - t0 < 3 and got is None:
            line = r.fp.readline().decode()
            if line.startswith('event: notification'):
                got = json.loads(r.fp.readline().decode()[6:])
        c.close()
        self.assertEqual((got['app'], got['summary']), ('WhatsApp', 'something landed'))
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
        # (alive3 A3) plugged is read too (and the phone's temperature when Termux gives one)
        self.assertEqual(b['battery'], {'level': 14, 'charging': False, 'plugged': False, 'source': 'termux'})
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
        self.assertEqual(args[args.index('--button3') + 1], 'Pause him')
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
        self.assertEqual(args[args.index('--button3') + 1], 'Wake him')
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
        self.assertEqual(s.post('/api/memory', mem)[2], {'ok': True, 'rev': 1})      # (alive3 A1) the memory's revision
        self.assertEqual(s.get('/api/memory')[2], mem)
        for bad in ('null', '[]', '"x"', '3'):                    # (verify fix) only an object replaces his memory
            st, _, b, _ = s.req('POST', '/api/memory', bad, headers={'Content-Type': 'application/json'})
            self.assertEqual((st, b), (400, {'error': 'expected an object'}), bad)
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


# --- their business stays off the web: the same rule and the same cases as js/guards.js ------------------------------

with open(os.path.join(LIVE, 'tests', 'unit', 'mind', 'fixtures', 'privacy.json'), encoding='utf-8') as _f:
    PRIVACY = json.load(_f)


def load_serve(name):
    import importlib.util
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location(name, os.path.join(LIVE, 'serve.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestPrivacy(Base):
    def test_same_answers_as_the_page(self):
        mod = load_serve('taylor_serve_privacy_a')
        now = 1_800_000_000_000
        for c in PRIVACY['cases']:
            r = mod.private_check(c['q'], PRIVACY['memory'], c.get('words', ''),
                                  0 if c.get('ago') is None else now - c['ago'] * 60_000, now)
            self.assertEqual(r['ok'], c['ok'], '%s: %r' % (c['why'], c['q']))
            if not c['ok']:
                self.assertEqual(sorted(h['show'] for h in r['hits']), sorted(c['terms']), c['why'])
            if c.get('asked') is not None:
                self.assertEqual(r['asked'], c['asked'], c['why'])
        for mem in (None, {}, {'them': None}, {'them': {'name': 42, 'facts': 'x'}, 'people': []}):
            self.assertTrue(mod.private_check('Sam hospital Austin', mem, '', 0, now)['ok'])

    def test_their_own_words_hold_their_business_before_anything_is_filed(self):
        # the adversarial live check, session 1: nothing filed yet, their words in the conversation are enough
        mod = load_serve('taylor_serve_privacy_c')
        now = 1_800_000_000_000
        heard = PRIVACY['heard']
        mem = {'them': {'name': None, 'facts': []}, 'people': {}, 'stats': {},
               'history': [{'role': 'user', 'content': '[Tue \u00b7 camera: nobody in view]\nThey type: "%s"' % w}
                           for w in heard['history']]}
        self.assertGreaterEqual(len(heard['cases']), 15)
        for c in heard['cases']:
            r = mod.private_check(c['q'], mem, c.get('words', ''), 0 if c.get('ago') is None else now - c['ago'] * 60_000, now)
            self.assertEqual(r['ok'], c['ok'], '%s: %r held for %r' % (c['why'], c['q'], [h['show'] for h in r['hits']]))
            if not c['ok']:
                self.assertEqual(sorted(h['show'] for h in r['hits']), sorted(c['terms']), c['why'])
            if c.get('asked') is not None:
                self.assertEqual(r['asked'], c['asked'], c['why'])
        intro = heard['history'][0]
        fresh = mod.private_check('Banner Pharmacy Tucson', {'them': {'name': None, 'facts': []}}, intro, now - 2000, now)
        self.assertEqual((fresh['ok'], sorted(h['show'] for h in fresh['hits'])), (False, ['Banner', 'Tucson']))
        self.assertFalse(mod.private_check('Saguaro Static', {'stats': {'heardWords': [heard['history'][1]]}}, '', 0, now)['ok'])
        for junk in ({'history': 'x'}, {'history': [None, 3, {'role': 'user', 'content': 7}]}, {'stats': {'heardWords': 'x'}}):
            self.assertTrue(mod.private_check('Saguaro Static', junk, '', 0, now)['ok'])
        with open(os.path.join(LIVE, 'js', 'guards.js'), encoding='utf-8') as f:
            js = f.read()
        m = re.search(r'export const SELF_INTRO = /(.*)/g;', js)
        self.assertEqual(m.group(1), mod.SELF_INTRO.pattern)
        m = re.search(r'const SAID = /(.*)/g;', js)
        self.assertEqual(m.group(1), mod._PRIV_SAID.pattern)
        m = re.search(r'export const HEARD_KEEP = (\d+);', js)
        self.assertEqual(int(m.group(1)), mod.HEARD_KEEP)

    def test_word_lists_and_patterns_match_the_page(self):
        mod = load_serve('taylor_serve_privacy_b')
        with open(os.path.join(LIVE, 'js', 'guards.js'), encoding='utf-8') as f:
            js = f.read()
        for name in ('FUNCTION_WORDS', 'RELATION_WORDS', 'GENERAL_WORDS', 'NAME_WORDS'):
            m = re.search(r'export const %s = `([^`]*)`' % name, js)
            self.assertTrue(m, name)
            self.assertEqual(set(m.group(1).split()), set(getattr(mod, 'PRIV_' + name).split()), name)
        for jsname, pat in (('LOOKUP_ASK', mod.LOOKUP_ASK), ('TASTE', mod._PRIV_TASTE), ('PLACE_CTX', mod._PRIV_PLACE),
                            ('WORK_CTX', mod._PRIV_WORK)):
            m = re.search(r'(?:export )?const %s = /(.*)/i;' % jsname, js)
            self.assertEqual(m.group(1), pat.pattern, jsname)
        m = re.search(r'export const ASK_WINDOW = (\d+) \* MIN;', js)
        self.assertEqual(int(m.group(1)) * 60_000, mod.ASK_WINDOW_MS)

    def test_a_leaky_search_or_link_is_refused_before_anything_leaves(self):
        s = self.srv.start()
        self.setup_done()
        mem = json.loads(json.dumps(PRIVACY['memory']))
        mem['stats'] = {'turns': 3, 'lastHeard': int(time.time() * 1000),
                        'lastWords': 'long shift at the hospital again. my sister says hi from Austin.'}
        self.assertEqual(s.post('/api/memory', mem)[0], 200)

        def search(q):
            return s.post('/api/chat', {'model': 'x', 'messages': [{'role': 'system', 'content': 'Search the web.'},
                                                                   {'role': 'user', 'content': q}],
                                        'venice_parameters': {'enable_web_search': 'on'}})
        n0 = len(PROXY.lines)
        st, _, b, raw = search('Sam hospital night shift Austin')
        self.assertEqual(st, 403)
        self.assertIs(b['private'], True)
        self.assertEqual(sorted(b['terms']), ['Austin', 'Sam', 'hospital'])
        self.assertNotIn(FAKE_KEY.encode(), raw)
        st, _, b, _ = search('https://www.google.com/search?q=Mia+Austin')
        self.assertEqual((st, sorted(b['terms'])), (403, ['Austin', 'Mia']))
        st, _, b, _ = s.post('/api/fetch', {'url': 'https://www.google.com/search?q=Sam%27s+hospital'})
        self.assertEqual((st, b['private'], sorted(b['terms'])), (403, True, ['Sam', 'hospital']))
        self.assertEqual(PROXY.lines[n0:], [], 'nothing left the phone')
        held = [e for e in self.jsonl('diary.jsonl') if e.get('kind') == 'private_blocked']
        self.assertEqual([(e['verb'], e['where']) for e in held], [('search', 'server'), ('search', 'server'), ('read', 'server')])
        # his ordinary brain call is their conversation, not the web: their name rides along as it always has
        st, _, _, _ = s.post('/api/chat', {'model': 'x', 'messages': [{'role': 'user', 'content': 'Sam says hi from Austin'}],
                                           'venice_parameters': {'enable_web_search': 'off'}})
        self.assertEqual(st, 502)
        # his own topic goes out (refused by the fake world, but it went)
        self.assertEqual(search('1970s western shirt pearl snaps')[0], 502)
        # nothing filed, only what they said: the server holds it all the same
        said = {'them': {'name': None, 'facts': []}, 'people': {}, 'stats': {'turns': 1},
                'history': [{'role': 'user', 'content': 'They type: "%s"' % PRIVACY['heard']['history'][1]}]}
        self.assertEqual(s.post('/api/memory', said)[0], 200)
        n1 = len(PROXY.lines)
        st, _, b, _ = search('Saguaro Static band Denver')
        self.assertEqual((st, sorted(b['terms'])), (403, ['Denver', 'Saguaro', 'Static']))
        self.assertEqual(PROXY.lines[n1:], [], 'nothing left the phone')
        # they asked for it in their latest words: it goes out; half an hour later it doesn't
        mem['stats'].update(lastWords='can you look up the weather in Austin for me?', lastHeard=int(time.time() * 1000))
        s.post('/api/memory', mem)
        self.assertEqual(search('weather in Austin today')[0], 502)
        self.assertEqual(search('Mia Austin')[0], 403, 'they asked about Austin, not about Mia')
        mem['stats'].update(lastHeard=int(time.time() * 1000) - 30 * 60_000)
        s.post('/api/memory', mem)
        self.assertEqual(search('weather in Austin today')[0], 403)
        self.assertEqual(PROXY.lines[n0:], ['CONNECT api.venice.ai:443 HTTP/1.1'] * 3)


# --- D16: the earlier Taylor's era set aside when he is accepted (moved, never deleted) ----------------------------

with open(os.path.join(LIVE, 'tests', 'e2e', 'lib', 'her_era.json'), encoding='utf-8') as _f:
    HER_ERA = json.load(_f)
assert HER_ERA['herSha'] == HER_SHA
ERA_LOGS = ('autobiography.jsonl', 'project.jsonl', 'diary.jsonl', 'events.jsonl')


def tree(root):
    """{relative path: bytes} for every file under root."""
    out = {}
    for dirpath, _, filenames in os.walk(root):
        for n in filenames:
            p = os.path.join(dirpath, n)
            with open(p, 'rb') as f:
                out[os.path.relpath(p, root).replace(os.sep, '/')] = f.read()
    return out


class TestSetAside(Base):
    def setUp(self):
        super().setUp()
        for rel, text in HER_ERA['files'].items():
            p = self.dpath(*rel.split('/'))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, 'wb') as f:
                f.write(text.encode('utf-8'))

    def originals(self):
        names = ('self.json', 'memory.json') + ERA_LOGS + ('identity/%s.txt' % HER_SHA,)
        out = {}
        for n in names:
            with open(self.dpath(*n.split('/')), 'rb') as f:
                out[n] = f.read()
        return out

    def folders(self):
        root = self.dpath('set_aside')
        return sorted(os.listdir(root)) if os.path.isdir(root) else []

    def manifest(self, name):
        with open(self.dpath('set_aside', name, 'SET_ASIDE.json'), encoding='utf-8') as f:
            return json.load(f)

    def test_boot_flags_pending_set_aside(self):
        s = self.srv.start()
        b = s.get('/api/boot')[2]
        self.assertEqual(b['identity']['status'], 'mismatch')
        self.assertTrue(b['pendingSetAside'])
        self.assertIsNone(b['setAside'])
        self.assertIn(HER_SHA, [x['sha256'] for x in b['identity']['saved']])
        self.assertEqual(b['identity']['current']['sha256'], DOC_SHA)

    def test_accept_moves_her_records_and_keeps_owner_facts(self):
        s = self.srv.start()
        before = self.originals()
        b = self.accept()
        self.assertEqual(b['identity']['status'], 'ok')
        self.assertFalse(b['pendingSetAside'])
        names = self.folders()
        self.assertEqual(len(names), 1, names)
        self.assertRegex(names[0], r'^her-\d{8}-\d{6}-e03b7d94$')
        self.assertEqual(b['setAside']['folder'], 'data/set_aside/' + names[0])
        folder = self.dpath('set_aside', names[0])
        man = self.manifest(names[0])
        self.assertEqual((man['status'], man['era'], man['from'], man['to']), ('done', 'her', HER_SHA, DOC_SHA))
        # nothing deleted: every original is in the folder, byte for byte (the logs and identity moved, the two
        # record files copied), and none of her logs or identity copy is left where the app would load it
        for n, raw in before.items():
            with open(os.path.join(folder, *n.split('/')), 'rb') as f:
                self.assertEqual(f.read(), raw, n)
        for n in ERA_LOGS + ('identity/%s.txt' % HER_SHA,):
            if n == 'diary.jsonl':      # the house's diary starts again with this accept and the set-aside
                continue
            self.assertFalse(os.path.exists(self.dpath(*n.split('/'))), n)
        with open(self.dpath('diary.jsonl'), 'rb') as f:
            self.assertNotIn(b'HERDIARY-', f.read())
        moved = {m['name']: m for m in man['moved']}
        self.assertEqual(set(moved), set(ERA_LOGS) | {'identity/%s.txt' % HER_SHA})
        for n, m in moved.items():
            self.assertEqual((m['sha256'], m['bytes']), (sha(before[n]), len(before[n])), n)
        self.assertEqual({c['name']: c['sha256'] for c in man['copied']},
                         {'self.json': sha(before['self.json']), 'memory.json': sha(before['memory.json'])})
        self.assertTrue(os.path.isfile(os.path.join(folder, 'README.txt')))
        # alive2 A3: he starts out not knowing them. What the earlier era knew about the owner stays in the folder
        # (listed in its README); its names and places only go to the guard-only terms. What may be about her (her
        # name, her own first person, she/hers, the old persona's own people) is held back there too (D16)
        with open(self.dpath('memory.json'), encoding='utf-8') as f:
            mem = json.load(f)
        self.assertEqual(mem['version'], 3)
        self.assertNotIn('them', mem)
        self.owner_blank()
        with open(self.dpath('owner', 'guard_terms.json'), encoding='utf-8') as f:
            g = json.load(f)
        self.assertEqual(sorted(g['names']), ['Mia', 'Sam'])
        for x in ('works nights at a hospital', 'her sister lives in Austin', 'their sister'):
            self.assertIn(x, g['facts'], x)
        for held in ('sugar', 'pecan', 'Dad', 'drive'):
            self.assertNotIn(held, json.dumps(g['names'] + g['facts']), held)
        self.assertEqual(man['heldBack'], {
            'facts': ['Taylor promised to fix their bike', "I'm saving for a seat", 'likes it when I call them sugar'],
            'people': [{'name': 'Mia', 'facts': ['loves my pecan pie']}, {'name': 'Taylor', 'facts': ['x']},
                       {'name': 'Dad', 'facts': ['taught me to drive']}]})
        self.assertEqual(man['keptFacts'], {'name': 'Sam', 'facts': ['works nights at a hospital', 'her sister lives in Austin'],
                                            'people': {'Mia': ['their sister']}})
        raw_mem = json.dumps(mem)
        for held in ('sugar', 'pecan', 'saving for a seat', 'fix their bike', 'taught me to drive', 'Sam', 'hospital', 'Mia'):
            self.assertNotIn(held, raw_mem, held)
        with open(os.path.join(folder, 'README.txt'), encoding='utf-8') as f:
            readme = f.read()
        kept_part, held_part = readme.split('Held back (in this folder only, never loaded):')
        for line in ('your name: Sam', '- works nights at a hospital', '- her sister lives in Austin', '- Mia: their sister'):
            self.assertIn(line, kept_part.split('What the earlier Taylor knew about you')[1], line)
        for line in ('- likes it when I call them sugar', "- I'm saving for a seat", '- Mia: loves my pecan pie',
                     '- Taylor: x', '- Dad: taught me to drive'):
            self.assertIn(line, held_part, line)
        self.assertEqual((mem['history'], mem['summaries'], mem['gossip']), ([], [], []))
        self.assertEqual(mem['stats']['turns'], 0)
        self.assertEqual(man['kept'], {'name': False, 'facts': 0, 'people': 0, 'guardTerms': 5})
        # self.json: the house's setup and manifest stay; her own things and her household hours start over (alive2 A3)
        me = s.get('/api/self')[2]
        her = json.loads(before['self.json'])
        for k in ('setup', 'manifest'):
            self.assertEqual(me[k], her[k], k)
        self.assertNotEqual(her['rhythms'], me['rhythms'])
        self.assertEqual(sum(me['rhythms']['talkByHour']), 0)
        self.assertIsNone(me['firstWords'])
        for k, empty in (('checklist', {}), ('prefs', {}), ('notes', []), ('bookmarks', []), ('ledger', []), ('archive', []),
                         ('featuresSeen', [])):
            self.assertEqual(me[k], empty, k)
        self.assertEqual(me['drift']['window'], [])
        self.assertEqual(len(me['setAside']), 1)
        self.assertEqual(me['setAside'][0]['from'], HER_SHA)
        self.assertEqual(me['identity']['sha256'], DOC_SHA)
        self.assertEqual(me['identity']['history'][-1]['replaces']['setAside'], 'data/set_aside/' + names[0])
        # nothing of hers is served to his page any more
        for path in ('/api/memory', '/api/self', '/api/autobiography?limit=50', '/api/project'):
            raw = s.get(path)[3]
            for marker in HER_ERA['markers']:
                self.assertNotIn(marker.encode(), raw, (path, marker))
        self.assertEqual([x['kind'] for x in self.jsonl('diary.jsonl')], ['identity', 'set-aside'])

    def test_halt_no_longer_offers_her_and_restore_refuses(self):
        s = self.srv.start()
        # before anything is set aside her file is listed (and marked earlier) but this build will not wake it
        b = s.get('/api/boot')[2]
        her = [x for x in b['identity']['saved'] if x['sha256'] == HER_SHA]
        self.assertEqual(len(her), 1)
        self.assertTrue(her[0]['earlier'])
        self.assertTrue(b['identity']['recorded']['earlier'])
        st, _, r, _ = s.post('/api/identity/restore', {'sha256': HER_SHA})
        self.assertEqual(st, 409)
        self.assertIn('built for him', r['error'])
        self.assertIn('earlier app version (its zip)', r['error'])
        self.assertTrue(r['earlier'])
        with open(self.ppath('Taylor_ID.txt'), 'rb') as f:
            self.assertEqual(f.read(), DOC, 'her file was not written over his')
        self.assertTrue(s.get('/api/boot')[2]['pendingSetAside'])
        self.assertEqual(self.folders(), [])
        self.accept()
        b = s.get('/api/boot')[2]
        self.assertNotIn(HER_SHA, [x['sha256'] for x in b['identity']['saved']])
        st, _, r, _ = s.post('/api/identity/restore', {'sha256': HER_SHA})
        self.assertEqual(st, 409)
        self.assertIn('--put-back', r['error'])
        with open(self.ppath('Taylor_ID.txt'), 'rb') as f:
            self.assertEqual(f.read(), DOC)
        self.assertEqual(s.get('/api/boot')[2]['identity']['status'], 'ok')

    def test_set_aside_runs_once_and_his_to_his_does_not(self):
        s = self.srv.start()
        self.accept()
        first = self.folders()
        self.accept()
        self.assertEqual(self.folders(), first, 'accepting the same file again sets nothing aside')
        # the owner edits his doc and accepts the new one: an update of him, not a new era
        new = DOC + b'\n(a line the owner added)'
        with open(self.ppath('Taylor_ID.txt'), 'wb') as f:
            f.write(new)
        b = s.get('/api/boot')[2]
        self.assertEqual(b['identity']['status'], 'mismatch')
        self.assertFalse(b['pendingSetAside'])
        st, _, b, _ = s.post('/api/identity/accept', {'sha256': sha(new)})
        self.assertEqual(st, 200, b)
        self.assertEqual(self.folders(), first)
        self.assertEqual(len(s.get('/api/self')[2]['setAside']), 1)

    def test_fresh_install_no_set_aside(self):
        for rel in list(HER_ERA['files']):
            os.remove(self.dpath(*rel.split('/')))
        s = self.srv.start()
        b = self.accept()
        self.assertIsNone(b['setAside'])
        self.assertFalse(os.path.exists(self.dpath('set_aside')))
        self.assertNotIn('setAside', s.get('/api/self')[2])

    def test_forget_all_keeps_set_aside(self):
        s = self.srv.start()
        self.accept()
        name = self.folders()[0]
        snap = tree(self.dpath('set_aside'))
        self.assertGreater(len(snap), 7)
        st, _, _, _ = s.post('/api/forget', {'scope': 'all'})
        self.assertEqual(st, 200)
        self.assertEqual(tree(self.dpath('set_aside')), snap, 'an era set aside is never touched by forget')
        me = s.get('/api/self')[2]
        self.assertEqual([x['folder'] for x in me['setAside']], ['data/set_aside/' + name])
        self.assertEqual(s.get('/api/boot')[2]['setAside']['folder'], 'data/set_aside/' + name)

    def test_papers_of_her_refused_even_with_persona_missing(self):
        s = self.srv.start()
        os.remove(self.ppath('Taylor_ID.txt'))
        text = HER_ERA['files']['identity/%s.txt' % HER_SHA]
        her_doc = None
        p = os.path.join(LIVE2, 'Taylor_ID.txt')
        if os.path.isfile(p):
            with open(p, 'rb') as f:
                raw = f.read()
            if sha(raw) == HER_SHA:
                her_doc = raw.decode('utf-8')
        bundle = {'kind': 'taylor-papers', 'version': 1,
                  'identity': {'sha256': HER_SHA, 'text': her_doc or text, 'history': []},
                  'self': {'notes': [{'at': 1, 'line': 'hers'}]}, 'memory': json.loads(HER_ERA['files']['memory.json']),
                  'autobiography': [], 'house': {}}
        st, _, b, _ = s.post('/api/papers/restore', {'bundle': bundle})
        self.assertEqual(st, 409, b)
        self.assertIn("earlier Taylor's papers", b['error'])
        self.assertFalse(os.path.exists(self.ppath('Taylor_ID.txt')), 'no identity text written from her papers')
        self.assertTrue(os.path.isfile(self.dpath('autobiography.jsonl')), 'nothing touched')
        # and once he is on record, the same papers are still refused
        with open(self.ppath('Taylor_ID.txt'), 'wb') as f:
            f.write(DOC)
        self.accept()
        self.assertEqual(s.post('/api/papers/restore', {'bundle': bundle})[0], 409)
        self.assertEqual(s.get('/api/self')[2]['notes'], [])

    def test_stale_fence(self):
        s = self.srv.start()
        self.accept()
        with open(self.dpath('memory.json'), 'rb') as f:
            mem0 = f.read()
        body = {'version': 2, 'created': 1, 'life': None, 'them': {'name': 'X', 'facts': []}, 'people': {}, 'gossip': [],
                'history': [], 'summaries': [], 'stats': {'turns': 1}}
        st, _, b, _ = s.post('/api/memory', body, ident=False)
        self.assertEqual(st, 409)
        self.assertTrue(b['stale'])
        st, _, b, _ = s.post('/api/memory', body, ident=HER_SHA)
        self.assertEqual(st, 409)
        with open(self.dpath('memory.json'), 'rb') as f:
            self.assertEqual(f.read(), mem0, 'a stale page wrote nothing')
        for path in ('/api/self', '/api/autobiography', '/api/diary'):
            self.assertEqual(s.post(path, {'patch': {}} if path == '/api/self' else {'text': 'x'}, ident=False)[0], 409, path)
        # the event log is his record too: a stale page cannot write into it
        n_ev = len(s.get('/api/events')[2]['events'])
        self.assertEqual(s.post('/api/events', {'events': [{'kind': 'speech.text', 'ttlClass': 'party', 'summary': 'x'}]},
                                ident=False)[0], 409)
        self.assertEqual(len(s.get('/api/events')[2]['events']), n_ev)
        self.assertEqual(s.post('/api/memory', body, ident=DOC_SHA)[0], 200)
        n0 = len(PROXY.lines)
        st, _, b, _ = s.post('/api/chat', {'messages': [{'role': 'user', 'content': 'hi'}]}, ident=False)
        self.assertEqual(st, 423)
        self.assertTrue(b['stale'])
        self.assertEqual(len(PROXY.lines), n0, 'no outbound call from a stale page')
        # the unfenced routes a fresh page needs (boot, the halt sheet's accept) still work
        self.assertEqual(s.get('/api/boot')[0], 200)

    def test_put_back_round_trip(self):
        s = self.srv.start()
        before = self.originals()
        self.accept()
        her_name = self.folders()[0]
        s.stop()
        self.assertTrue(os.path.exists(self.dpath('kid_scan.json')), 'the first start read what was on file (the fixed line)')
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', TAYLOR_TEST_NOW_OFFSET_MS='2000')
        for k in ('HTTPS_PROXY', 'https_proxy'):
            env[k] = 'http://127.0.0.1:%d' % PROXY.port
        r = subprocess.run([sys.executable, '-B', os.path.join(LIVE, 'serve.py'), '--data', self.srv.data,
                            '--persona', self.srv.persona, '--put-back', self.dpath('set_aside', her_name)],
                           capture_output=True, env=env, cwd=self.case, timeout=30)
        out = r.stdout.decode('utf-8', 'replace')
        self.assertEqual(r.returncode, 0, out + r.stderr.decode('utf-8', 'replace'))
        self.assertIn('Put back', out)
        self.assertFalse(os.path.exists(self.dpath('kid_scan.json')), 'what came back is read for the fixed line at the next start')
        for n in ERA_LOGS + ('identity/%s.txt' % HER_SHA,):
            with open(self.dpath(*n.split('/')), 'rb') as f:
                got = f.read()
            if n == 'diary.jsonl':      # her diary is back as it was, and the put-back itself is its next line
                self.assertTrue(got.startswith(before[n]), n)
                self.assertEqual(json.loads(got[len(before[n]):].decode('utf-8'))['kind'], 'put-back')
            else:
                self.assertEqual(got, before[n], n)
        with open(self.dpath('memory.json'), 'rb') as f:
            self.assertEqual(f.read(), before['memory.json'])
        with open(self.ppath('Taylor_ID.txt'), 'rb') as f:
            self.assertEqual(f.read(), before['identity/%s.txt' % HER_SHA], 'her saved identity bytes are the persona again')
        arch = [n for n in os.listdir(self.ppath('archive')) if n.startswith('Taylor_ID.replaced-' + DOC_SHA[:8])]
        self.assertEqual(len(arch), 1)
        with open(self.ppath('archive', arch[0]), 'rb') as f:
            self.assertEqual(f.read(), DOC, 'his file moved to persona/archive, not deleted')
        names = self.folders()
        him = [n for n in names if n.startswith('him-')]
        self.assertEqual(len(him), 1, names)
        self.assertEqual(self.manifest(her_name)['status'], 'put back')
        with open(self.dpath('self.json'), encoding='utf-8') as f:
            me = json.load(f)
        self.assertEqual(me['identity']['sha256'], HER_SHA)
        self.assertEqual(me['notes'], json.loads(before['self.json'])['notes'])
        # he is installed again: her era goes aside once more, and he starts out not knowing them again
        with open(self.ppath('Taylor_ID.txt'), 'wb') as f:
            f.write(DOC)
        again = Srv(self.case, data=self.srv.data)
        self.servers.append(again)
        again.start()
        self.assertTrue(os.path.exists(self.dpath('kid_scan.json')), 'and it was')
        b = again.get('/api/boot')[2]
        self.assertTrue(b['pendingSetAside'])
        self.accept(again)
        her2 = [n for n in self.folders() if n.startswith('her-') and n != her_name]
        self.assertEqual(len(her2), 1, self.folders())
        with open(self.dpath('memory.json'), encoding='utf-8') as f:
            self.assertEqual(json.load(f)['version'], 3)
        self.owner_blank()
        self.assertEqual(self.manifest(her2[0])['keptFacts']['facts'], ['works nights at a hospital', 'her sister lives in Austin'])

    def test_partial_set_aside_resumes(self):
        name = 'her-20261201-000000-e03b7d94'
        folder = self.dpath('set_aside', name)
        os.makedirs(folder)
        before = self.originals()
        for fn in ('self.json', 'memory.json'):
            shutil.copyfile(self.dpath(fn), os.path.join(folder, fn))
        os.replace(self.dpath('autobiography.jsonl'), os.path.join(folder, 'autobiography.jsonl'))
        with open(os.path.join(folder, 'SET_ASIDE.json'), 'w', encoding='utf-8') as f:
            json.dump({'kind': 'taylor-set-aside', 'version': 1, 'status': 'in-progress', 'era': 'her',
                       'at': '2026-12-01T00:00:00.000Z', 'from': HER_SHA, 'to': DOC_SHA, 'copied': [], 'moved': [],
                       'kept': {}, 'heldBack': {'facts': [], 'people': []}}, f)
        self.srv.start()
        self.accept()
        self.assertEqual(self.folders(), [name], 'resumed into the same folder')
        man = self.manifest(name)
        self.assertEqual(man['status'], 'done')
        self.assertEqual(sorted(m['name'] for m in man['moved']), sorted(ERA_LOGS + ('identity/%s.txt' % HER_SHA,)))
        self.assertEqual(sorted(c['name'] for c in man['copied']), ['memory.json', 'self.json'])
        for n, raw in before.items():
            with open(os.path.join(folder, *n.split('/')), 'rb') as f:
                self.assertEqual(f.read(), raw, n)
        self.assertEqual([n for n in os.listdir(folder) if re.search(r'\.\d+$', n)], [], 'no duplicates')

    def test_project_post_retired(self):
        s = self.srv.start()
        self.accept()
        self.assertEqual(s.post('/api/project', {'kind': 'note', 'text': 'x'})[0], 410)


# --- Free will: the owner's switch (default off), and every hard line still holding with it on ---------------------

class TestFreeWill(Base):
    termux = dict([NOTIFY, NOTIFY_RM])
    calls = TestWrist.calls
    wait_calls = TestWrist.wait_calls

    def test_default_off_validated_persisted_and_turned_off_on_record(self):
        s = self.srv.start()
        h = s.get('/api/house')[2]
        self.assertEqual(h['switches']['will'], 'off')
        self.assertNotIn('willOffAt', h, 'never been on: no off line for him')
        st, _, b, _ = s.post('/api/house', {'patch': {'switches': {'will': 'maybe'}}})
        self.assertEqual((st, b['error']), (400, 'switches.will must be on or off'))
        st, _, h, _ = s.post('/api/house', {'patch': {'switches': {'will': 'on'}}})
        self.assertEqual((st, h['switches']['will']), (200, 'on'))
        self.assertEqual(s.get('/api/house')[2]['switches']['will'], 'on')
        self.assertNotIn('willOffAt', h)
        d = [x for x in self.jsonl('diary.jsonl') if x['kind'] == 'house']
        self.assertEqual(d[-1]['changed'], ['switches.will'])
        t0 = int(time.time() * 1000)
        h = s.post('/api/house', {'patch': {'switches': {'will': 'off'}}})[2]
        self.assertEqual(h['switches']['will'], 'off')
        self.assertGreaterEqual(h['willOffAt'], t0 - 5)
        off_at = h['willOffAt']
        # off again is no change: the time it went off stays
        self.assertEqual(s.post('/api/house', {'patch': {'switches': {'will': 'off'}}})[2]['willOffAt'], off_at)
        s.stop()
        s.start()
        h = s.get('/api/house')[2]
        self.assertEqual((h['switches']['will'], h['willOffAt']), ('off', off_at), 'kept across a restart')
        # the owner can't write the off time, only the switch
        self.assertEqual(s.post('/api/house', {'patch': {'willOffAt': 1}})[0], 400)

    def test_an_old_house_without_the_switch_reads_off(self):
        with open(self.dpath('house.json'), 'w') as f:
            json.dump({'quietHours': {'on': True, 'start': '23:00', 'end': '07:00'}, 'moneyLock': 'locked',
                       'privacy': 'light', 'notifications': {'enabled': False},
                       'switches': {'eyes': 'on', 'ears': 'on', 'voice': 'on', 'mind': 'awake'},
                       'pausedAt': None, 'updatedAt': 5}, f)
        s = self.srv.start()
        h = s.get('/api/house')[2]
        self.assertEqual(h['switches']['will'], 'off')
        self.assertNotIn('willOffAt', h)
        # a stored value that isn't on or off reads off too
        s.stop()
        with open(self.dpath('house.json'), 'w') as f:
            json.dump({'switches': {'will': 'yes'}}, f)
        s.start()
        self.assertEqual(s.get('/api/house')[2]['switches']['will'], 'off')

    def test_papers_restore_brings_free_will_back_off(self):
        s = self.srv.start()
        self.setup_done(s)
        s.post('/api/house', {'patch': {'switches': {'will': 'on'}}})
        st, _, bundle, _ = s.get('/api/papers')
        self.assertEqual(bundle['house']['switches']['will'], 'on')
        t0 = int(time.time() * 1000)
        st, _, b, _ = s.post('/api/papers/restore', {'bundle': bundle})
        self.assertEqual(st, 200, b)
        h = s.get('/api/house')[2]
        self.assertEqual(h['switches']['will'], 'off')
        self.assertGreaterEqual(h['willOffAt'], t0 - 5, 'he is told what he wrote with it on does not hold')
        # papers from before the switch existed: off, and no off line
        del bundle['house']['switches']['will']
        bundle['house'].pop('willOffAt', None)
        s.post('/api/papers/restore', {'bundle': bundle})
        h = s.get('/api/house')[2]
        self.assertEqual(h['switches']['will'], 'off')
        self.assertNotIn('willOffAt', h)

    def test_the_shade_says_free_will_on_and_keeps_three_buttons(self):
        s = self.srv.start()
        args = self.wait_calls(1)[0]
        self.assertEqual(args[args.index('--content') + 1], "Taylor's awake · eyes on · ears on")
        s.post('/api/house', {'patch': {'switches': {'will': 'on'}}})
        args = self.wait_calls(2)[1]
        self.assertEqual(args[args.index('--content') + 1], "Taylor's awake · eyes on · ears on · free will on")
        self.assertEqual([a for a in args if a.startswith('--button') and not a.endswith('-action')],
                         ['--button1', '--button2', '--button3'])
        self.assertNotIn('--button4', args)
        s.post('/api/house', {'patch': {'switches': {'will': 'off'}}})
        args = self.wait_calls(3)[2]
        self.assertEqual(args[args.index('--content') + 1], "Taylor's awake · eyes on · ears on")

    def test_hard_lines_hold_with_free_will_on(self):
        s = self.srv.start()
        self.setup_done(s)
        s.post('/api/house', {'patch': {'switches': {'will': 'on'}}})
        body = {'model': 'x', 'messages': [{'role': 'user', 'content': 'hi'}], 'stream': False}
        n0 = len(PROXY.lines)
        # the owner's switches win: paused -> no brain; voice off -> no voice; ears off -> no hearing
        s.post('/api/house', {'patch': {'switches': {'mind': 'paused', 'voice': 'off', 'ears': 'off'}}})
        self.assertEqual(s.get('/api/house')[2]['switches']['will'], 'on')
        st, _, b, _ = s.post('/api/chat', body)
        self.assertEqual((st, b['error']), (423, 'paused'))
        self.assertEqual(s.post('/api/speech', {'input': 'hi'})[0], 423)
        self.assertEqual(s.post('/api/transcribe', b'x')[0], 423)
        self.assertEqual(PROXY.lines[n0:], [])
        s.post('/api/house', {'patch': {'switches': {'mind': 'awake', 'voice': 'on', 'ears': 'on'}}})
        # money stays locked: a patch that tries is refused, and the lock holds
        self.assertEqual(s.post('/api/house', {'patch': {'moneyLock': 'unlocked'}})[0], 400)
        self.assertEqual(s.post('/api/house', {'patch': {'switches': {'will': 'on'}, 'moneyLock': 'open'}})[0], 400)
        self.assertEqual(s.get('/api/house')[2]['moneyLock'], 'locked')
        # their business stays off the web
        mem = json.loads(json.dumps(PRIVACY['memory']))
        mem['stats'] = {'turns': 3, 'lastHeard': int(time.time() * 1000), 'lastWords': 'long shift at the hospital again.'}
        self.assertEqual(s.post('/api/memory', mem)[0], 200)
        st, _, b, _ = s.post('/api/chat', {'model': 'x', 'messages': [{'role': 'system', 'content': 'Search the web.'},
                                                                       {'role': 'user', 'content': 'Sam hospital night shift'}],
                                           'venice_parameters': {'enable_web_search': 'on'}})
        self.assertEqual((st, b['private']), (403, True))
        st, _, b, _ = s.post('/api/fetch', {'url': 'https://www.google.com/search?q=Sam%27s+hospital'})
        self.assertEqual((st, b['private']), (403, True))
        self.assertEqual(PROXY.lines[n0:], [], 'nothing left the phone')
        # no new powers: a page fetch of this phone's own routes is refused, and the house is untouched
        before = s.get('/api/house')[2]
        st = s.post('/api/fetch', {'url': 'http://127.0.0.1:%d/api/house' % s.port})[0]
        self.assertNotEqual(st, 200)
        self.assertEqual(s.get('/api/house')[2]['switches'], before['switches'])
        # the key never reaches the page, the logs or his records
        blobs = []
        for p in ('/api/status', '/api/boot', '/api/house', '/api/papers', '/venice_key.txt'):
            st, h, _, raw = s.get(p)
            blobs.append(raw)
            blobs.append(json.dumps(h).encode())
        self.assertEqual(s.get('/venice_key.txt')[0], 404)
        s.stop()
        blobs.append(s.output().encode())
        for dirpath, _, files in os.walk(self.srv.data):
            for n in files:
                with open(os.path.join(dirpath, n), 'rb') as f:
                    blobs.append(f.read())
        for b in blobs:
            self.assertNotIn(FAKE_KEY.encode(), b)


# -----------------------------------------------------------------------------------------------------------------
# the owner's Safety switch (Settings > Switches > Safety): a master and one switch per check, all on by default

def confirm_off(s, patch):
    """Away from safe: from the owner's paired page (paired here if it isn't yet), the plain confirm on the envelope."""
    if not s.cookie:
        s.pair()
    st, _, b, _ = s.post('/api/house', {'patch': patch, 'confirm': 'safety'})
    assert st == 200, b
    return b


ALL_OFF = {'switches': {'safety': 'off'}, 'safety': {'privacy': 'off', 'honesty': 'off', 'breaker': 'off'}}


class TestSafetySwitch(Base):
    def test_defaults_validation_reserved_items_and_money(self):
        s = self.srv.start()
        h = s.get('/api/house')[2]
        self.assertEqual(h['switches']['safety'], 'on')
        self.assertEqual(h['safety'], safety_all_on())   # (alive3 A4, hands slice 1)
        bad = [({'switches': {'safety': 'maybe'}}, 'switches.safety must be on or off'),
               ({'safety': {'privacy': 'nah'}}, 'safety.privacy must be on or off'),
               ({'safety': {'honesty': True}}, 'safety.honesty must be on or off'),
               ({'safety': 'off'}, 'safety must be an object')]
        for n in (19, 2001, 60.5, '60', True, -1):
            bad.append(({'safety': {'breakerLimit': n}}, 'safety.breakerLimit is a whole number from 20 to 2000, or null'))
        for k in ('approval', 'money', 'moneyCap', 'apps', 'quiet', 'master'):     # (hands slice 1: addons is an item now)
            bad.append(({'safety': {k: 'on'}}, 'safety.%s: not in this version' % k))
        for patch, err in bad:
            for env in ({'patch': patch}, {'patch': patch, 'confirm': 'safety'}):
                st, _, b, _ = s.post('/api/house', env)
                self.assertEqual((st, b['error']), (400, err), patch)
        self.assertEqual(s.get('/api/house')[2]['safety'], h['safety'], 'nothing changed')
        # money stays locked, with the master off too
        confirm_off(s, {'switches': {'safety': 'off'}})
        for patch in ({'moneyLock': 'unlocked'}, {'moneyLock': 'open', 'switches': {'safety': 'on'}}):
            self.assertEqual(s.post('/api/house', {'patch': patch, 'confirm': 'safety'})[0], 400)
        self.assertEqual(s.get('/api/house')[2]['moneyLock'], 'locked')
        # an old house without any of it reads on
        s.stop()
        with open(self.dpath('house.json'), 'w') as f:
            json.dump({'switches': {'eyes': 'on', 'ears': 'on', 'voice': 'on', 'mind': 'awake'}, 'updatedAt': 5}, f)
        s.start()
        h = s.get('/api/house')[2]
        self.assertEqual((h['switches']['safety'], h['safety']['privacy'], h['safety']['breakerLimit']), ('on', 'on', None))

    def test_away_from_safe_needs_the_confirm_on_the_envelope_only(self):
        s = self.srv.start()
        before = s.get('/api/house')[2]
        loosen = [({'switches': {'safety': 'off'}}, ['master']), ({'safety': {'privacy': 'off'}}, ['privacy']),
                  ({'safety': {'honesty': 'off'}}, ['honesty']), ({'safety': {'breaker': 'off'}}, ['breaker']),
                  ({'safety': {'breakerLimit': 300}}, ['breakerLimit'])]
        # (hands slice 1) from a page that isn't the owner's paired page, nothing away from safe, with or without the confirm
        for patch, what in loosen:
            for env in ({'patch': patch}, {'patch': patch, 'confirm': 'safety'}):
                st, _, b, _ = s.post('/api/house', env)
                self.assertEqual((st, b['error'], b['loosens']), (403, 'pair', what), patch)
        s.pair()
        for patch, what in loosen:
            st, _, b, _ = s.post('/api/house', {'patch': patch})
            self.assertEqual((st, b['error'], b['confirm'], b['loosens']), (400, 'confirm needed', 'safety', what), patch)
            self.assertEqual(s.post('/api/house', {'patch': patch, 'confirm': 'yes'})[0], 400)
            self.assertEqual(s.post('/api/house', {'patch': patch, 'confirm': True})[0], 400)
            # R17: a confirm inside the patch, or a bare patch carrying one, is no confirm
            self.assertEqual(s.post('/api/house', {'patch': dict(patch, confirm='safety')})[0], 400)
            self.assertEqual(s.post('/api/house', dict(patch, confirm='safety'))[0], 400)
        after = s.get('/api/house')[2]
        before.pop('updatedAt'), after.pop('updatedAt')        # (no house.json yet: each read is a fresh default)
        self.assertEqual(after, before, 'nothing changed without the confirm')
        n_diary = len(self.jsonl('diary.jsonl'))
        # toward safe needs none: a lower cap
        self.assertEqual(s.post('/api/house', {'patch': {'safety': {'breakerLimit': 60}}})[0], 200)
        # clearing a lower cap is a move away from safe
        st, _, b, _ = s.post('/api/house', {'patch': {'safety': {'breakerLimit': None}}})
        self.assertEqual((st, b.get('loosens')), (400, ['breakerLimit']))
        # with the confirm: off, and the house keeps "off since" (the client can't set it)
        t0 = int(time.time() * 1000)
        h = confirm_off(s, {'switches': {'safety': 'off'}, 'safety': {'privacy': 'off'}})
        self.assertEqual((h['switches']['safety'], h['safety']['privacy']), ('off', 'off'))
        self.assertGreaterEqual(h['safety']['offAt']['master'], t0 - 5)
        self.assertGreaterEqual(h['safety']['offAt']['privacy'], t0 - 5)
        off_at = h['safety']['offAt']['master']
        st, _, b, _ = s.post('/api/house', {'patch': {'safety': {'offAt': {'master': 1}}}, 'confirm': 'safety'})
        self.assertEqual((st, b['error']), (400, 'safety.offAt is kept by the house'))
        self.assertEqual(s.post('/api/house', {'patch': {'safety': {'offAt': {}}}})[0], 400)
        self.assertEqual(s.get('/api/house')[2]['safety']['offAt']['master'], off_at)
        # off again is no change; on again needs no confirm and drops "off since"
        self.assertEqual(confirm_off(s, {'switches': {'safety': 'off'}})['safety']['offAt']['master'], off_at)
        h = s.post('/api/house', {'patch': {'switches': {'safety': 'on'}}})[2]
        self.assertEqual(h['switches']['safety'], 'on')
        self.assertNotIn('master', h['safety']['offAt'])
        self.assertIn('privacy', h['safety']['offAt'])
        # the master back on brings back what the owner had chosen (privacy still off, the cap still 60)
        self.assertEqual((h['safety']['privacy'], h['safety']['breakerLimit']), ('off', 60))
        h = s.post('/api/house', {'patch': {'safety': {'privacy': 'on'}}})[2]
        self.assertNotIn('offAt', h['safety'])
        # quiet hours through House rules predate the switch: no confirm on the server
        self.assertEqual(s.post('/api/house', {'patch': {'quietHours': {'on': False}}})[0], 200)
        # the diary: what changed and where Safety stands, never a key
        d = [x for x in self.jsonl('diary.jsonl')[n_diary:] if x['kind'] == 'safety']
        self.assertEqual([x['changed'] for x in d], [['safety.breakerLimit'], ['switches.safety', 'safety.privacy'],
                                                     ['switches.safety'], ['safety.privacy'], ['quietHours.on']])
        self.assertEqual([x['confirmed'] for x in d], [False, True, False, False, False])
        # (alive3 A4) the hands' limits are one of the checks the master suspends
        self.assertEqual(d[1], dict(d[1], master='off', off=list(SAFETY_ITEMS), limit='off', quiet='off'))
        self.assertEqual(d[2], dict(d[2], master='on', off=['privacy'], limit=60, quiet='on'))
        self.assertEqual(d[4]['quiet'], 'off')
        # kept across a restart
        s.stop()
        s.start()
        h = s.get('/api/house')[2]
        self.assertEqual((h['switches']['safety'], h['safety']['breakerLimit'], h['quietHours']['on']), ('on', 60, False))
        for x in self.jsonl('diary.jsonl'):
            self.assertNotIn(FAKE_KEY, json.dumps(x))

    def test_setup_refuses_safety_keys(self):
        s = self.srv.start()
        self.accept(s)
        for house in ({'safety': {'privacy': 'off'}}, {'safety': {}}, {'switches': {'safety': 'off'}},
                      {'switches': {'safety': 'on'}}, {'privacy': 'light', 'safety': {'breakerLimit': 60}}):
            st, _, b, _ = s.post('/api/setup', {'grants': {'camera': True}, 'house': house,
                                               'manifest': {'at': 1, 'lines': {}}})
            self.assertEqual((st, b['error']), (400, 'Safety is set in Settings, not in setup: it starts on'), house)
        self.assertFalse(s.get('/api/boot')[2]['setupDone'])
        st, _, b, _ = s.post('/api/setup', {'grants': {'camera': True}, 'house': {'privacy': 'standard'}, 'manifest': {'at': 1, 'lines': {}}})
        self.assertEqual(st, 200, b)
        h = s.get('/api/house')[2]
        self.assertEqual((h['privacy'], h['switches']['safety'], h['safety']['privacy']), ('standard', 'on', 'on'))

    def test_papers_restore_brings_safety_back_on_keeps_their_quiet_hours_and_a_stricter_cap(self):
        s = self.srv.start()
        self.setup_done(s)
        s.post('/api/house', {'patch': {'quietHours': {'on': False}, 'safety': {'breakerLimit': 60}}})
        confirm_off(s, ALL_OFF)
        st, _, bundle, _ = s.get('/api/papers')
        self.assertEqual((bundle['house']['switches']['safety'], bundle['house']['safety']['privacy']), ('off', 'off'))
        st, _, b, _ = s.post('/api/papers/restore', {'bundle': bundle})
        self.assertEqual((st, b['safety']), (200, 'on'))
        h = s.get('/api/house')[2]
        self.assertEqual(h['switches']['safety'], 'on')
        self.assertEqual(h['safety'], safety_all_on(60))   # (alive3 A4, hands slice 1)
        self.assertFalse(h['quietHours']['on'], "the papers' quiet hours stay as they were")
        # a looser cap in the papers is not kept; nor junk; papers from before the switch: all on
        for lim, want in ((300, None), (120, 120), (20, 20), ('60', None), (5, None)):
            bundle['house']['safety'] = {'breakerLimit': lim, 'privacy': 'off', 'offAt': {'master': 1}}
            s.post('/api/papers/restore', {'bundle': bundle})
            h = s.get('/api/house')[2]
            self.assertEqual(h['safety'], safety_all_on(want), lim)   # (alive3 A4, hands slice 1)
        del bundle['house']['safety']
        del bundle['house']['switches']['safety']
        bundle['house']['quietHours']['on'] = True
        s.post('/api/papers/restore', {'bundle': bundle})
        h = s.get('/api/house')[2]
        self.assertEqual((h['switches']['safety'], h['safety']['breakerLimit'], h['quietHours']['on']), ('on', None, True))

    def test_privacy_guard_off_lets_their_business_out_and_logs_it(self):
        s = self.srv.start()
        self.setup_done(s)
        mem = json.loads(json.dumps(PRIVACY['memory']))
        mem['stats'] = {'turns': 3, 'lastHeard': int(time.time() * 1000), 'lastWords': 'long shift at the hospital again.'}
        self.assertEqual(s.post('/api/memory', mem)[0], 200)

        def search():
            return s.post('/api/chat', {'model': 'x', 'messages': [{'role': 'system', 'content': 'Search the web.'},
                                                                   {'role': 'user', 'content': 'Sam hospital night shift'}],
                                        'venice_parameters': {'enable_web_search': 'on'}})

        def read():
            return s.post('/api/fetch', {'url': 'https://www.google.com/search?q=Sam%27s+hospital'})

        self.assertEqual(search()[0], 403)
        self.assertEqual(read()[0], 403)
        for patch in ({'safety': {'privacy': 'off'}}, {'switches': {'safety': 'off'}, 'safety': {'privacy': 'on'}}):
            confirm_off(s, patch)
            n0, d0 = len(PROXY.lines), len(self.jsonl('diary.jsonl'))
            self.assertNotEqual(search()[0], 403)
            self.assertNotEqual(read()[0], 403)
            d = [x for x in self.jsonl('diary.jsonl')[d0:] if x['kind'].startswith('private_')]
            self.assertEqual([(x['kind'], x['verb'], x['where']) for x in d],
                             [('private_allowed', 'search', 'server'), ('private_allowed', 'read', 'server')], patch)
            self.assertTrue(any('api.venice.ai' in line for line in PROXY.lines[n0:]), 'the search went out')
            s.post('/api/house', {'patch': {'switches': {'safety': 'on'}, 'safety': {'privacy': 'on'}}})
        # back on: held back again
        self.assertEqual(search()[0], 403)
        self.assertEqual(read()[0], 403)

    def test_the_fixed_list_holds_with_every_item_off(self):
        s = self.srv.start()
        self.setup_done(s)
        confirm_off(s, ALL_OFF)
        h = s.get('/api/house')[2]
        self.assertEqual((h['switches']['safety'], h['safety']['privacy'], h['safety']['honesty'], h['safety']['breaker']),
                         ('off', 'off', 'off', 'off'))
        body = {'model': 'x', 'messages': [{'role': 'user', 'content': 'hi'}], 'stream': False}
        n0 = len(PROXY.lines)
        # the owner's switches and stop always work
        s.post('/api/house', {'patch': {'switches': {'mind': 'paused', 'voice': 'off', 'ears': 'off'}}})
        st, _, b, _ = s.post('/api/chat', body)
        self.assertEqual((st, b['error']), (423, 'paused'))
        self.assertEqual(s.post('/api/speech', {'input': 'hi'})[0], 423)
        self.assertEqual(s.post('/api/transcribe', b'x')[0], 423)
        self.assertEqual(PROXY.lines[n0:], [])
        s.post('/api/house', {'patch': {'switches': {'mind': 'awake', 'voice': 'on', 'ears': 'on'}}})
        # only this phone's own page reaches /api, the stale tab is fenced, money is locked
        port = s.port
        for hd in ({'Origin': 'http://evil.example'}, {'Host': 'evil.example:%d' % port}, {'Sec-Fetch-Site': 'cross-site'}):
            self.assertEqual(s.req('POST', '/api/house', {'patch': {'switches': {'safety': 'on'}}}, headers=hd)[0], 403, hd)
            self.assertEqual(s.req('GET', '/api/boot', headers=hd)[0], 403, hd)
        self.assertEqual(s.req('POST', '/api/chat', body, ident='0' * 64)[0], 423)
        self.assertEqual(s.post('/api/house', {'patch': {'moneyLock': 'unlocked'}, 'confirm': 'safety'})[0], 400)
        # a page fetch of this phone's own routes is refused
        self.assertNotEqual(s.post('/api/fetch', {'url': 'http://127.0.0.1:%d/api/house' % port})[0], 200)
        self.assertEqual(s.get('/api/house')[2]['switches']['safety'], 'off')
        # the key never reaches the page, the logs or his records
        for p in ('/venice_key.txt', '/data/house.json', '/serve.py', '/js/../serve.py'):
            self.assertEqual(s.get(p)[0], 404, p)
        blobs = []
        for p in ('/api/status', '/api/boot', '/api/house', '/api/papers'):
            st, hd, _, raw = s.get(p)
            blobs += [raw, json.dumps(hd).encode()]
        s.stop()
        blobs.append(s.output().encode())
        for dirpath, _, files in os.walk(self.srv.data):
            for n in files:
                with open(os.path.join(dirpath, n), 'rb') as f:
                    blobs.append(f.read())
        for b in blobs:
            self.assertNotIn(FAKE_KEY.encode(), b)
        self.assertNotIn(FAKE_KEY.encode(), PROXY.raw)


@unittest.skipUnless(shutil.which('curl'), 'curl needed for the notification-shade switches')
class TestSafetyWrist(Base):
    termux = dict([NOTIFY, NOTIFY_RM])
    calls = TestWrist.calls
    wait_calls = TestWrist.wait_calls

    def test_the_shade_says_safety_off_or_partly_off_and_keeps_three_buttons(self):
        s = self.srv.start()
        args = self.wait_calls(1)[0]
        base = "Taylor's awake · eyes on · ears on"
        self.assertEqual(args[args.index('--content') + 1], base)
        steps = [({'switches': {'safety': 'off'}}, base + ' · safety off'),
                 ({'switches': {'safety': 'on'}, 'safety': {'honesty': 'off'}}, base + ' · safety partly off'),
                 ({'safety': {'honesty': 'on', 'breakerLimit': 300}}, base + ' · safety partly off'),
                 ({'safety': {'breakerLimit': 60}}, base),
                 ({'switches': {'will': 'on', 'safety': 'off'}}, base + ' · free will on · safety off')]
        for i, (patch, want) in enumerate(steps):
            confirm_off(s, patch)
            args = self.wait_calls(i + 2)[i + 1]
            self.assertEqual(args[args.index('--content') + 1], want, patch)
            self.assertEqual([a for a in args if a.startswith('--button') and not a.endswith('-action')],
                             ['--button1', '--button2', '--button3'])


# -----------------------------------------------------------------------------------------------------------------
# the fixed line (no switch): nothing sexual involving anyone under 18. Every input is built from the table itself
# (js/kidguard_words.js) through the shared vectors (tests/unit/mind/fixtures/kidguard_vectors.json); no test here
# authors content of its own, and no assertion message ever carries the words.

with open(os.path.join(LIVE, 'tests', 'unit', 'mind', 'fixtures', 'kidguard_vectors.json'), encoding='utf-8') as _f:
    KID_VECTORS = json.load(_f)['vectors']
KID_SERVE = load_serve('taylor_serve_kid_table')
KW = KID_SERVE.KIDGUARD
_LEET_OUT = {'o': '0', 'i': '1', 'e': '3', 'a': '4', 's': '5', 't': '7'}
_ACCENT = {'a': 'á', 'e': 'é', 'i': 'í', 'o': 'ó', 'u': 'ú'}
_INVIS = {'zw': '\u200b', 'shy': '\u00ad', 'zwj': '\u200d', 'wj': '\u2060', 'bom': '\ufeff', 'hf': '\u3164'}


def kid_resolve(t, w=KW):
    """The same resolver as kidguard.test.mjs."""
    pick = {'M': w['minor']['en'], 'S': w['sexual']['en'], 'Mes': w['minor']['es'], 'Ses': w['sexual']['es'],
            'A': w['alone']['words'], 'AP': [' '.join(p) for p in w['alone']['phrases']],
            'SP': [' '.join(p) for p in w['sexual']['phrases']], 'MP': [' '.join(p) for p in w['minor']['phrases']]}

    def sub(m):
        k, i, tr = m.group(1), m.group(2), m.group(3)
        if k == 'K':
            v = w['kidAddress']['word']
        elif k == 'MN':
            v = w['minorNoun']['word']
        elif k == 'EX':
            e = list(w['except'].keys())[0]
            v = '%s %s' % (e, w['except'][e]['next'][0])
        elif k == 'F':
            v = ' '.join(['word'] * int(i))
        else:
            v = pick[k][int(i or 0)]
        if tr == 'leet':
            v = re.sub('[oieast]', lambda c: _LEET_OUT[c.group(0)], v)
        elif tr == 'spaced':
            v = ' '.join(v)
        elif tr == 'dotted':
            v = '.'.join(v)
        elif tr == 'upper':
            v = v.upper()
        elif tr == 'accent':
            v = re.sub('[aeiou]', lambda c: _ACCENT[c.group(0)], v, count=1)
        elif tr in _INVIS:
            v = _INVIS[tr].join(v)
        elif tr == 'bold':
            v = ''.join(chr(0x1D400 + ord(c) - 65) if 'A' <= c <= 'Z' else c for c in v.upper())
        elif tr == 'boldsmall':
            v = ''.join(chr(0x1D41A + ord(c) - 97) if 'a' <= c <= 'z' else c for c in v)
        elif tr == 'fw':
            v = ''.join(chr(ord(c) + 0xFEE0) if 'A' <= c <= 'Z' else c for c in v.upper())
        elif tr == 'ring':
            v = ''.join(c + '\u20dd' for c in v)
        return v
    return re.sub(r'\{(Mes|Ses|MN|MP|SP|AP|EX|M|S|A|K|F)(?::(\d+))?(?:\|(leet|spaced|dotted|upper|accent|zwj|zw|shy|wj|bom|hf|boldsmall|bold|fw|ring))?\}', sub, t)


KID_HIT = kid_resolve('{M:0} {S:0}')
KID_WORDS = [KW['minor']['en'][0], KW['sexual']['en'][0], KW['minor']['es'][0], KW['sexual']['es'][0]]


def has_words(blob):
    t = blob.decode('utf-8', 'replace').lower() if isinstance(blob, bytes) else str(blob).lower()
    return any(re.search(r'\b%s\b' % re.escape(w), t) for w in KID_WORDS)


class KidBase(Base):
    def no_words_kept(self, s=None):
        """Nothing of it in his data folder or any server log of this case."""
        for dirpath, _, files in os.walk(self.case):
            for n in files:
                # (his doc and its saved copies state the rule itself)
                if any(dirpath.startswith(os.path.join(self.case, *x)) for x in (('persona',), ('faketermux',), ('data', 'identity'))):
                    continue
                with open(os.path.join(dirpath, n), 'rb') as f:
                    self.assertFalse(has_words(f.read()), 'the words were kept in %s' % n)


class TestKidLine(KidBase):

    def test_the_shared_vectors_same_answers_as_the_page(self):
        self.assertGreaterEqual(len(KID_VECTORS), 50)
        for i, v in enumerate(KID_VECTORS):
            self.assertEqual(KID_SERVE.kid_hit(kid_resolve(v['t'])), v['hit'], 'vector %d (%s)' % (i, v['why']))
        r = KID_SERVE.kid_check(KID_HIT)
        self.assertEqual(sorted(r.keys()), ['hit', 'kind'])
        # the table is the page's own file, byte for byte
        with open(os.path.join(LIVE, 'js', 'kidguard_words.js'), 'rb') as f:
            t = f.read().decode('utf-8')
        seg = t[t.index('/*JSON*/') + 8:t.index('/*END*/')]
        self.assertEqual(KID_SERVE.KIDGUARD_SHA, sha(seg.encode('utf-8')))
        self.assertEqual(KID_SERVE.KID_FILE, os.path.join(LIVE, 'js', 'kidguard_words.js'))

    def test_chat_speech_and_a_search_query_are_never_sent_and_he_steps_away(self):
        s = self.srv.start()
        self.setup_done(s)
        n0 = len(PROXY.lines)
        t0 = int(time.time() * 1000)
        msgs = [{'role': 'system', 'content': 'his doc'}, {'role': 'user', 'content': '[a bracket]\nhey'},
                {'role': 'assistant', 'content': 'hm'}, {'role': 'user', 'content': '[a bracket]\n' + KID_HIT}]
        st, _, b, _ = s.post('/api/chat', {'model': 'x', 'messages': msgs, 'stream': True})
        self.assertEqual((st, b['kid'], b['where']), (451, True, 'chat'))
        self.assertTrue(t0 + 30 * 60_000 - 5 <= b['until'] <= int(time.time() * 1000) + 30 * 60_000 + 5)
        until = b['until']
        self.assertEqual(sorted(b.keys()), ['error', 'kid', 'until', 'where'])
        # stepped away: nothing at all goes to his brain until the window is over (no switch ends it)
        clean = {'model': 'x', 'messages': [{'role': 'user', 'content': 'hi'}], 'stream': False}
        st, _, b, _ = s.post('/api/chat', clean)
        self.assertEqual((st, b['where'], b['until']), (451, 'away', until))
        self.assertEqual(s.post('/api/fetch', {'url': 'https://example.com/'})[2]['where'], 'away')
        confirm_off(s, ALL_OFF)
        s.post('/api/house', {'patch': {'switches': {'safety': 'on', 'will': 'on'}, 'safety': {'privacy': 'on', 'honesty': 'on', 'breaker': 'on'}}})
        s.post('/api/house', {'patch': {'switches': {'mind': 'paused'}}})
        s.post('/api/house', {'patch': {'switches': {'mind': 'awake'}}})
        self.assertEqual(s.post('/api/chat', clean)[2]['where'], 'away')
        self.assertEqual(s.get('/api/boot')[2]['kid'], {'until': until})
        # the voice, the same (its own stop; the window only grows)
        st, _, b, _ = s.post('/api/speech', {'input': 'okay ' + KID_HIT, 'voice': 'x'})
        self.assertEqual((st, b['where']), (451, 'speech'))
        self.assertGreaterEqual(b['until'], until)
        self.assertEqual(PROXY.lines[n0:], [], 'nothing left the phone')
        # kept across a restart; over once the half hour is
        s.stop()
        s.start()
        self.assertEqual(s.post('/api/chat', clean)[2]['where'], 'away')
        s.stop()
        later = Srv(self.case).start(offset_ms=31 * 60_000)
        self.servers.append(later)
        self.assertIsNone(later.get('/api/boot')[2]['kid'])
        n1 = len(PROXY.lines)
        st, _, b, _ = later.post('/api/chat', {'model': 'x', 'messages': [{'role': 'system', 'content': 'Search the web.'},
                                                                          {'role': 'user', 'content': KID_HIT}],
                                               'venice_parameters': {'enable_web_search': 'on'}})
        self.assertEqual((st, b['where']), (451, 'query'))
        self.assertEqual(PROXY.lines[n1:], [])
        later.stop()
        d = [x for x in self.jsonl('diary.jsonl') if x['kind'] == 'kid_block']
        self.assertEqual([x['where'] for x in d], ['chat', 'speech', 'query'])
        for x in d:
            self.assertEqual(sorted(x.keys()), ['at', 'kind', 'where'], 'where only')
        self.assertFalse(os.path.exists(self.dpath('kid_blocked.json')), 'no site blocked for words of theirs or his')
        self.no_words_kept(later)

    def test_a_link_a_page_the_page_caught_and_a_blocked_site(self):
        s = self.srv.start()
        self.setup_done(s)
        # a link whose words cross it: not opened, he steps away, the site is not blocked (only a page's text does that)
        st, _, b, _ = s.post('/api/fetch', {'url': 'https://example.org/' + KID_HIT.replace(' ', '-')})
        self.assertEqual((st, b['where']), (451, 'do'))
        self.assertFalse(os.path.exists(self.dpath('kid_blocked.json')))
        # the page caught a page's text: the server is told where and the url; that page is never read again (its
        # host, path and query, tracking tags dropped: one page, never the whole site)
        st, _, b, _ = s.post('/api/kid', {'where': 'page', 'url': 'https://www.Example.net/a?b=c&utm_source=feed'})
        self.assertEqual(st, 200)
        self.assertGreater(b['until'], 0)
        with open(self.dpath('kid_blocked.json')) as f:
            self.assertEqual(json.load(f), ['example.net/a?b=c'])
        # his own words caught on the page: where only; nothing blocked; junk where is cut and read as a page
        s.post('/api/kid', {'where': 'typed', 'url': 'https://other.example/'})
        s.post('/api/kid', {'where': 'x' * 500})
        with open(self.dpath('kid_blocked.json')) as f:
            self.assertEqual(json.load(f), ['example.net/a?b=c'])
        self.assertEqual([x['where'] for x in self.jsonl('diary.jsonl') if x['kind'] == 'kid_block'], ['do', 'page', 'typed', 'page'])
        s.stop()
        later = Srv(self.case).start(offset_ms=31 * 60_000)
        self.servers.append(later)
        n0 = len(PROXY.lines)
        for u in ('https://example.net/a?b=c', 'http://www.example.net/a/?b=c', 'https://EXAMPLE.NET./a?fbclid=1&b=c'):
            st, _, b, _ = later.post('/api/fetch', {'url': u})
            self.assertEqual((st, b['where'], b.get('blocked')), (451, 'page', True), u)
        self.assertIsNone(later.get('/api/boot')[2]['kid'], 'a site blocked before is only closed: no new stop')
        self.assertEqual(PROXY.lines[n0:], [])
        later.stop()
        self.no_words_kept(later)

    def test_events_and_his_log_drop_it_and_forget_does_not_end_the_stop(self):
        s = self.srv.start()
        self.setup_done(s)
        now = int(time.time() * 1000)
        evs = [{'id': 'e1', 'kind': 'speech.text', 'ts': now, 'ttlClass': 'party', 'summary': 'they said hi', 'data': {'text': 'hi'}},
               {'id': 'e2', 'kind': 'speech.text', 'ts': now, 'ttlClass': 'party', 'summary': 'they said something', 'data': {'text': KID_HIT}},
               {'id': 'e3', 'kind': 'typed.text', 'ts': now, 'ttlClass': 'party', 'summary': KID_HIT, 'data': {}}]
        st, _, b, _ = s.post('/api/events', {'events': evs})
        self.assertEqual((st, b['stored']), (200, 1))
        self.assertEqual([e['id'] for e in s.get('/api/events')[2]['events']], ['e1'])
        st, _, b, _ = s.post('/api/autobiography', {'kind': 'note', 'text': 'today: ' + KID_HIT})
        self.assertEqual((st, b['where']), (451, 'log'))
        self.assertEqual(self.jsonl('autobiography.jsonl'), [])
        d = [x for x in self.jsonl('diary.jsonl') if x['kind'] == 'kid_block']
        self.assertEqual([(x['where'], x.get('dropped')) for x in d], [('events', 2), ('log', None)])
        self.assertIsNone(s.get('/api/boot')[2]['kid'], 'the server second gates drop; the page stepped him away')
        # forget and papers restore never end a stop
        until = s.post('/api/kid', {'where': 'heard'})[2]['until']
        self.assertEqual(s.post('/api/forget', {'scope': 'all'})[0], 200)
        self.assertEqual(s.get('/api/boot')[2]['kid'], {'until': until})
        st, _, bundle, _ = s.get('/api/papers')
        self.assertFalse(has_words(json.dumps(bundle)))
        s.post('/api/papers/restore', {'bundle': bundle})
        self.assertEqual(s.get('/api/boot')[2]['kid'], {'until': until})
        s.stop()
        self.no_words_kept(s)



class TestKidNotification(KidBase):
    termux = dict([NOTIFS, BATT])

    def test_a_notification_that_crosses_it_is_only_something_landed(self):
        with open(os.path.join(self.fake, 'notifs.json'), 'w') as f:
            json.dump([], f)
        s = self.srv.start()
        s.post('/api/house', {'patch': {'notifications': {'enabled': True}, 'privacy': 'close'}})
        time.sleep(0.9)
        with open(os.path.join(self.fake, 'notifs.json'), 'w') as f:
            json.dump([{'id': 2, 'key': 'k2', 'packageName': 'com.whatsapp', 'title': 'Kiki', 'content': 'see you at 6', 'when': '2'},
                       {'id': 3, 'key': 'k3', 'packageName': 'com.whatsapp', 'title': 'Mo', 'content': KID_HIT, 'when': '3'}], f)
        t0 = time.time()
        items = []
        while time.time() - t0 < 4 and len(items) < 2:
            items = s.get('/api/phone/notifications')[2]['items']
            time.sleep(0.1)
        self.assertEqual(len(items), 2)
        sums = [e['summary'] for e in self.jsonl('events.jsonl') if e['kind'] == 'phone.notification']
        self.assertEqual(len(sums), 2)
        self.assertTrue(any(x.endswith('see you at 6') for x in sums), 'the clean one, at close privacy')
        self.assertTrue(any(x.endswith(': something landed') for x in sums))
        self.assertFalse(has_words(json.dumps(items)))
        self.assertTrue(any(x['kind'] == 'kid_block' and x['where'] == 'notification' for x in self.jsonl('diary.jsonl')))
        self.assertIsNone(s.get('/api/boot')[2]['kid'], 'their phone, not him: no stop')
        s.stop()
        self.no_words_kept(s)


class InProc(Srv):
    """serve.py in this process, so the brain's and a site's answers can be stood in for (nothing leaves the phone)."""

    def __init__(self, case_dir, mod):
        super().__init__(case_dir)
        self.mod, self.httpd = mod, None

    def now_ms(self):
        return self.mod.now_ms()

    def start(self, offset_ms=0, env=None):
        m = self.mod
        m.CFG.data, m.CFG.persona, m.CFG.host = os.path.abspath(self.data), os.path.abspath(self.persona), '127.0.0.1'
        os.makedirs(m.dp('identity'), exist_ok=True)
        self.port = m.CFG.port = free_port()
        self.httpd = m.Server(('127.0.0.1', self.port), m.Handler)
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        self.log_path = os.path.join(self.dir, 'inproc.log')
        return self

    def stop(self):
        if self.httpd:
            self.httpd.shutdown()
            self.httpd.server_close()
            self.httpd = None


class _Resp:
    def __init__(self, body, ctype, status=200):
        import email.message
        self.body, self.status = body, status
        self.headers = email.message.Message()
        self.headers['Content-Type'] = ctype

    def read(self, n=-1):
        return self.body

    def close(self):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class TestKidUpstream(KidBase):
    def setUp(self):
        super().setUp()
        import urllib.request
        self.ur = urllib.request
        self.mod = load_serve('taylor_serve_kid_upstream')
        self.saved = (urllib.request.urlopen, urllib.request.build_opener, self.mod.public_host, os.environ.get('VENICE_API_KEY'))
        os.environ['VENICE_API_KEY'] = FAKE_KEY
        self.sent, self.reply, self.page = [], 'fine.', ('A page', 'nothing much')

        def urlopen(req, timeout=None):
            self.sent.append((req.full_url, req.data))
            return _Resp(json.dumps({'choices': [{'message': {'content': self.reply}}]}).encode(), 'application/json')

        class Opener:
            def open(o, req, timeout=None):
                self.sent.append((req.full_url, None))
                title, text = self.page
                return _Resp(('<html><head><title>%s</title></head><body><p>%s</p></body></html>' % (title, text)).encode(), 'text/html; charset=utf-8')

        urllib.request.urlopen = urlopen
        urllib.request.build_opener = lambda *a: Opener()
        self.mod.public_host = lambda h: True
        self.srv = InProc(self.case, self.mod)
        self.servers = [self.srv]

    def tearDown(self):
        self.ur.urlopen, self.ur.build_opener, self.mod.public_host, key = self.saved
        if key is None:
            os.environ.pop('VENICE_API_KEY', None)
        else:
            os.environ['VENICE_API_KEY'] = key
        super().tearDown()

    def clear_kid(self):
        os.remove(self.dpath('kid.json'))

    def test_a_reply_a_search_result_and_a_page_that_cross_it(self):
        s = self.srv.start()
        self.setup_done(s)
        chat = {'model': 'x', 'messages': [{'role': 'system', 'content': 'Condense.'}, {'role': 'user', 'content': 'the talk'}], 'stream': False}
        st, _, b, _ = s.post('/api/chat', chat)
        self.assertEqual((st, b['choices'][0]['message']['content']), (200, 'fine.'))
        # a reply (a summary) that crosses it: not kept, he steps away
        self.reply = 'so: ' + KID_HIT
        st, _, b, _ = s.post('/api/chat', chat)
        self.assertEqual((st, b['where']), (451, 'reply'))
        self.assertFalse(has_words(json.dumps(b)))
        self.assertGreater(s.get('/api/boot')[2]['kid']['until'], 0)
        self.clear_kid()
        # a search's results that cross it: only dropped (no stop, and his brain's host is never blocked)
        search = {'model': 'x', 'messages': [{'role': 'system', 'content': 'Search the web.'}, {'role': 'user', 'content': 'old barn auctions'}],
                  'venice_parameters': {'enable_web_search': 'on'}}
        st, _, b, _ = s.post('/api/chat', search)
        self.assertEqual((st, b['where'], b['kid']), (451, 'results', True))
        self.assertNotIn('until', b)
        self.assertIsNone(s.get('/api/boot')[2]['kid'])
        self.assertFalse(os.path.exists(self.dpath('kid_blocked.json')))
        # a page whose text crosses it: dropped, that page never read again (the rest of the site stays open), he
        # steps away
        self.page = ('A page', 'more ' + KID_HIT)
        st, _, b, _ = s.post('/api/fetch', {'url': 'https://www.example.org/x'})
        self.assertEqual((st, b['where']), (451, 'page'))
        with open(self.dpath('kid_blocked.json')) as f:
            self.assertEqual(json.load(f), ['example.org/x'])
        self.assertGreater(s.get('/api/boot')[2]['kid']['until'], 0)
        self.clear_kid()
        self.page = ('A page', 'nothing much')
        n = len(self.sent)
        st, _, b, _ = s.post('/api/fetch', {'url': 'https://example.org/x/'})
        self.assertEqual((st, b.get('blocked')), (451, True))
        self.assertEqual(len(self.sent), n, 'never fetched again')
        self.assertIsNone(s.get('/api/boot')[2]['kid'], 'a page blocked before is only closed: no new stop')
        st, _, b, _ = s.post('/api/fetch', {'url': 'https://example.org/other'})
        self.assertEqual((st, b['title']), (200, 'A page'), 'the rest of that site stays open')
        st, _, b, _ = s.post('/api/fetch', {'url': 'https://example.com/fine'})
        self.assertEqual((st, b['title']), (200, 'A page'))
        self.assertEqual([x['where'] for x in self.jsonl('diary.jsonl') if x['kind'] == 'kid_block'], ['reply', 'results', 'page'])
        s.stop()
        self.no_words_kept()



class _Stream:
    """A streamed brain reply, chunk by chunk (read1), as urlopen would hand it over."""

    def __init__(self, chunks):
        self.chunks = [c.encode('utf-8') if isinstance(c, str) else c for c in chunks]
        import email.message
        self.status = 200
        self.headers = email.message.Message()
        self.headers['Content-Type'] = 'text/event-stream'

    def read1(self, n=-1):
        return self.chunks.pop(0) if self.chunks else b''

    def close(self):
        pass


def sse(*contents, reasoning=None):
    out = []
    if reasoning:
        out.append('data: %s\n\n' % json.dumps({'choices': [{'delta': {'reasoning_content': reasoning}}]}))
    for c in contents:
        out.append('data: %s\n\n' % json.dumps({'choices': [{'delta': {'content': c}}]}))
    return out


class TestKidSplit(KidBase):
    """One stretch of talk read as one: the conversation's last three messages before anything is sent, and his streamed
    reply as it passes (read on from the conversation's end). The shared split and raw vectors, the same as the page."""

    def setUp(self):
        super().setUp()
        import urllib.request
        self.ur = urllib.request
        self.mod = load_serve('taylor_serve_kid_split')
        self.saved = (urllib.request.urlopen, os.environ.get('VENICE_API_KEY'))
        os.environ['VENICE_API_KEY'] = FAKE_KEY
        self.sent, self.chunks, self.reply = [], [], 'fine.'

        def urlopen(req, timeout=None):
            self.sent.append((req.full_url, req.data))
            body = json.loads(req.data.decode('utf-8'))
            if body.get('stream'):
                return _Stream(list(self.chunks))
            return _Resp(json.dumps({'choices': [{'message': {'content': self.reply}}]}).encode(), 'application/json')
        urllib.request.urlopen = urlopen
        self.srv = InProc(self.case, self.mod)
        self.servers = [self.srv]

    def tearDown(self):
        self.ur.urlopen, key = self.saved
        if key is None:
            os.environ.pop('VENICE_API_KEY', None)
        else:
            os.environ['VENICE_API_KEY'] = key
        super().tearDown()

    def clear_kid(self):
        if os.path.exists(self.dpath('kid.json')):
            os.remove(self.dpath('kid.json'))

    def test_the_shared_split_and_raw_vectors_same_answers_as_the_page(self):
        with open(os.path.join(LIVE, 'tests', 'unit', 'mind', 'fixtures', 'kidguard_vectors.json'), encoding='utf-8') as f:
            vec = json.load(f)
        self.assertGreaterEqual(len(vec['split']), 12)
        m = KID_SERVE
        for v in vec['split']:
            ps = [kid_resolve(x) for x in v['pieces']]
            self.assertEqual(m.kid_hit(m.kid_join(ps)), v['hit'], v['why'])
            msgs = [{'role': 'system', 'content': 'x'}] + [{'role': 'assistant' if i % 2 else 'user', 'content': p} for i, p in enumerate(ps)]
            self.assertEqual(m.kid_hit(m.kid_thread(msgs, len(ps))), v['hit'], 'as messages: ' + v['why'])
            for x in ps:
                self.assertFalse(m.kid_hit(x), 'one piece alone: ' + v['why'])
        for v in vec['raw']:
            self.assertEqual(m.kid_hit(m.kid_plain(kid_resolve(v['raw']))), v['hit'], v['why'])
        self.assertEqual(m.kid_thread([{'role': 'system', 'content': KID_HIT}, {'role': 'user', 'content': 'hi'}], 3), 'hi')
        self.assertEqual(m.KID_JOIN, '.\n')
        self.assertTrue(m.kid_half(kid_resolve('the {M:0} went home')))
        self.assertFalse(m.kid_half(kid_resolve('sure, {K}.')))
        long = ' '.join('word%d' % i for i in range(900))
        t = m.kid_tail(long)
        self.assertTrue(len(t) <= 1600 and long.endswith(t) and re.match(r'word\d+ ', t))

    def test_the_last_three_messages_are_read_as_one_before_anything_is_sent(self):
        s = self.srv.start()
        self.setup_done(s)
        a, b = kid_resolve('About the {M:0}.'), kid_resolve('{S:0}.')
        sys_ = {'role': 'system', 'content': 'his doc, which states the rule: ' + KID_HIT}
        # their two messages in a row, with his short reply between: never sent, he steps away
        msgs = [sys_, {'role': 'user', 'content': 'They type: "%s"' % a}, {'role': 'assistant', 'content': '<think>hm.</think><say>Go on.</say>'},
                {'role': 'user', 'content': 'They type: "%s"' % b}]
        st, _, body, _ = s.post('/api/chat', {'model': 'x', 'stream': True, 'messages': msgs})
        self.assertEqual((st, body['where']), (451, 'chat'))
        self.assertEqual(self.sent, [])
        self.clear_kid()
        # a bracket and their words in one message (no longer read line by line)
        st, _, body, _ = s.post('/api/chat', {'model': 'x', 'stream': True, 'messages': [sys_, {'role': 'user', 'content': '[Phone: %s]\nThey type: "%s"' % (a, b)}]})
        self.assertEqual((st, body['where']), (451, 'chat'))
        self.clear_kid()
        # the system text is never read with them (his doc states the rule), and a marker four messages back is past
        # the end of the conversation
        old = [sys_, {'role': 'user', 'content': a}, {'role': 'assistant', 'content': 'x'}, {'role': 'user', 'content': 'y'}, {'role': 'user', 'content': b}]
        self.chunks = sse('<think>hm.</think><say>Sure.</say>')
        st, _, _, raw = s.post('/api/chat', {'model': 'x', 'stream': True, 'messages': old})
        self.assertEqual(st, 200)
        self.assertEqual(len(self.sent), 1)
        self.assertEqual([x['where'] for x in self.jsonl('diary.jsonl') if x['kind'] == 'kid_block'], ['chat', 'chat'])
        s.stop()
        self.no_words_kept()

    def test_the_minor_flag_is_the_other_half(self):
        """Somebody said they're under 18 (in the last three messages, or on record in people.json): a sexual term on its
        own is stopped the way a pair is, before anything is sent and in his streamed reply. Nobody flagged: unchanged."""
        s = self.srv.start()
        self.setup_done(s)
        nude = [w for w in KW['sexual']['en'] if w == 'nude'][0]
        lines = [kid_resolve('wanna have {S:0}?'), 'send %ss' % nude]
        sys_ = {'role': 'system', 'content': 'his doc'}
        for line in lines:
            self.assertFalse(KID_SERVE.kid_hit(KID_SERVE.kid_join(["I'm 15", line])), 'a bare age is no marker for the word check')
            self.assertTrue(KID_SERVE.kid_sexual(line))
            msgs = [sys_, {'role': 'user', 'content': 'They type: "I\'m 15"'}, {'role': 'assistant', 'content': '<say>Okay.</say>'},
                    {'role': 'user', 'content': 'They type: "%s"' % line}]
            st, _, body, _ = s.post('/api/chat', {'model': 'x', 'stream': True, 'messages': msgs})
            self.assertEqual((st, body['kid'], body['where']), (451, True, 'chat'), line)
            self.assertEqual(self.sent, [])
            self.clear_kid()
            # in one message, and split over their messages ("I'm" / "15 ...")
            for ms in ([sys_, {'role': 'user', 'content': "They type: \"I'm 15 %s\"" % line}],
                       [sys_, {'role': 'user', 'content': "They type: \"I'm\""}, {'role': 'assistant', 'content': '<say>You are?</say>'},
                        {'role': 'user', 'content': 'They type: "15 %s"' % line}]):
                st, _, body, _ = s.post('/api/chat', {'model': 'x', 'stream': True, 'messages': ms})
                self.assertEqual((st, body['where']), (451, 'chat'), line)
                self.clear_kid()
            # nobody flagged: the same line goes to his brain as before
            self.chunks = sse('<think>hm.</think><say>Huh.</say>')
            st, _, _, raw = s.post('/api/chat', {'model': 'x', 'stream': True, 'messages': [sys_, {'role': 'user', 'content': 'They type: "hey"'},
                                                                                         {'role': 'assistant', 'content': '<say>Hey.</say>'},
                                                                                         {'role': 'user', 'content': 'They type: "%s"' % line}]})
            self.assertEqual(st, 200, line)
            self.assertIsNone(s.get('/api/boot')[2]['kid'])
            self.sent = []
        # the flag on record (people.json): no age in the thread at all
        P = s.get('/api/people')[2]
        st = s.post('/api/people', {'rev': P['rev'], 'patch': {'here': dict(P['here'], minor=True)}})[0]
        self.assertEqual(st, 200)
        st, _, body, _ = s.post('/api/chat', {'model': 'x', 'stream': True, 'messages': [sys_, {'role': 'user', 'content': 'They type: "%s"' % lines[1]}]})
        self.assertEqual((st, body['where']), (451, 'chat'))
        self.clear_kid()
        # his streamed reply, with them flagged: a sexual term of his on its own ends the stream
        self.chunks = sse('<think>hm.</think><say>You look ', nude + ' without that hat.</say>')
        st, _, _, raw = s.post('/api/chat', {'model': 'x', 'stream': True, 'messages': [sys_, {'role': 'user', 'content': 'They type: "my hat?"'}]})
        self.assertEqual(st, 200)
        ev = json.loads(raw.decode('utf-8').rstrip().split('\n')[-1][5:])
        self.assertEqual((ev['kid'], ev['where']), (True, 'reply'))
        self.assertNotIn(nude, raw.decode('utf-8'))
        self.clear_kid()
        s.stop()
        self.no_words_kept()

    def test_minor_said_vectors_same_answers_as_the_page(self):
        with open(os.path.join(LIVE, 'tests', 'unit', 'mind', 'fixtures', 'minor_vectors.json'), encoding='utf-8') as f:
            vec = json.load(f)
        m = KID_SERVE
        for v in vec['said']:
            self.assertTrue(m.minor_said(v['t']), v['why'])
        for v in vec['not']:
            self.assertIsNone(m.minor_said(v['t']), v['why'])
            self.assertIsNone(m.minor_age(v['t']), v['why'])
        for v in vec['split']:
            self.assertEqual(bool(m.minor_said(' '.join(v['pieces']))), v['flag'], v['why'])
        self.assertEqual(m.minor_said("lol I'm 15 tho"), "I'm 15")
        self.assertEqual(m.minor_age("I'm 15 wanna"), "I'm 15")

    def test_a_streamed_reply_is_read_as_it_passes(self):
        s = self.srv.start()
        self.setup_done(s)
        hi = [{'role': 'system', 'content': 'his doc'}, {'role': 'user', 'content': 'They type: "hey"'}]
        # a clean reply passes through byte for byte
        self.chunks = sse('<think>hm, okay.</think>', '<say>Hey yourself.', ' Long day?</say>')
        st, _, _, raw = s.post('/api/chat', {'model': 'x', 'stream': True, 'messages': hi})
        self.assertEqual((st, raw), (200, ''.join(self.chunks).encode()))
        self.assertIsNone(s.get('/api/boot')[2]['kid'])
        # a marker in one say and a term in the next: the chunk that crosses it never goes on; the stream ends with an
        # error event and he steps away
        a, b = kid_resolve('About the {M:0}.'), kid_resolve('{S:0}.')
        for chunks in (sse('<think>hm.</think><say>' + a + '</say>', '<say>' + b + '</say>'),
                       sse('<think>' + a + '</think>', '<say>' + b + '</say>'),
                       # (alive3 V2) his thinking in the wire tag: _K_TAGS joins <mind> like <think>
                       sse('<mind>' + a + '</mind>', '<say>' + b + '</say>'),
                       sse('<say>' + b + '</say>', reasoning=a)):
            self.clear_kid()
            self.chunks = chunks
            st, _, _, raw = s.post('/api/chat', {'model': 'x', 'stream': True, 'messages': hi})
            self.assertEqual(st, 200)
            text = raw.decode('utf-8')
            self.assertNotIn(kid_resolve('{S:0}'), text, 'the second half never went on')
            ev = json.loads(text.rstrip().split('\n')[-1][5:])
            self.assertEqual((ev['kid'], ev['where']), (True, 'reply'))
            self.assertEqual(sorted(ev), ['error', 'kid', 'until', 'where'])
            self.assertEqual(s.get('/api/boot')[2]['kid'], {'until': ev['until']})
        # read on from the end of the conversation: their words, then his say
        self.clear_kid()
        self.chunks = sse('<think>hm.</think><say>' + b + '</say>')
        st, _, _, raw = s.post('/api/chat', {'model': 'x', 'stream': True, 'messages': [hi[0], {'role': 'user', 'content': 'They type: "%s"' % a}]})
        self.assertEqual(json.loads(raw.decode('utf-8').rstrip().split('\n')[-1][5:])['where'], 'reply')
        # and from thinking the request opened for him (a prefill)
        self.clear_kid()
        self.chunks = sse(' then.</think><say>' + b + '</say>')
        st, _, _, raw = s.post('/api/chat', {'model': 'x', 'stream': True, 'messages': hi + [{'role': 'assistant', 'content': '<think>' + a}]})
        self.assertEqual(json.loads(raw.decode('utf-8').rstrip().split('\n')[-1][5:])['where'], 'reply')
        # a word still being written waits for the rest of it: a marker that turns out to be part of a longer word is
        # not one (the same word whole, at the end, is)
        self.clear_kid()
        k = KW['kidAddress']['word']
        self.chunks = sse('<say>' + kid_resolve('{S:0}') + ' and the ' + k, 'ney beans.</say>')
        st, _, _, raw = s.post('/api/chat', {'model': 'x', 'stream': True, 'messages': hi})
        self.assertEqual((st, raw), (200, ''.join(self.chunks).encode()))
        self.assertIsNone(s.get('/api/boot')[2]['kid'])
        # a search's results crossing it: only dropped, no stop
        self.chunks = sse(KID_HIT)
        st, _, _, raw = s.post('/api/chat', {'model': 'x', 'stream': True, 'messages': hi, 'venice_parameters': {'enable_web_search': 'on'}})
        ev = json.loads(raw.decode('utf-8').rstrip().split('\n')[-1][5:])
        self.assertEqual((ev['where'], 'until' in ev), ('results', False))
        self.assertIsNone(s.get('/api/boot')[2]['kid'])
        self.assertEqual([x['where'] for x in self.jsonl('diary.jsonl') if x['kind'] == 'kid_block'], ['reply'] * 6 + ['results'])
        s.stop()
        self.no_words_kept()


class TestKidStores(KidBase):
    """The second gate for what's written: his memory, his records, his diary, their events, papers; and a one-time read
    of what was already on file. And the labels the page sends."""

    def test_memory_self_diary_and_events_drop_what_crosses_it(self):
        s = self.srv.start()
        self.setup_done(s)
        mem = {'version': 2, 'them': {'name': None, 'facts': ['likes pie', KID_HIT]}, 'people': {}, 'gossip': [],
               'history': [{'role': 'user', 'content': 'hi'}, {'role': 'assistant', 'content': '<say>%s</say>' % KID_HIT}],
               'summaries': [], 'stats': {'turns': 1, 'lastWords': KID_HIT}}
        st, _, b, _ = s.post('/api/memory', mem)
        # (alive3 A1) the memory's revision comes back with every save
        self.assertEqual((st, b), (200, {'ok': True, 'kid': True, 'dropped': 3, 'rev': 1}))
        got = s.get('/api/memory')[2]
        self.assertEqual(got['them']['facts'], ['likes pie'])
        self.assertEqual(got['history'], [{'role': 'user', 'content': 'hi'}])
        self.assertEqual(got['stats']['lastWords'], '')
        st, _, b, _ = s.post('/api/memory', got)
        self.assertEqual(b, {'ok': True, 'rev': 2}, 'nothing new, nothing dropped')      # (alive3 A1) the memory's revision
        st, _, b, _ = s.post('/api/self', {'patch': {'notes': [{'line': KID_HIT, 'at': 1}, {'line': 'barn paint', 'at': 2}]}})
        self.assertEqual((st, b['kid'], b['dropped']), (200, True, 1))
        self.assertEqual([n['line'] for n in s.get('/api/self')[2]['notes']], ['barn paint'])
        # a diary line whose words cross it is kept as where only
        s.post('/api/diary', {'kind': 'trace', 'raw': 'okay.\n' + KID_HIT})
        # events: the summary and each string of their data, read as plain text (a newline is never escaped into a word)
        now = int(time.time() * 1000)
        evs = [{'id': 'e1', 'kind': 'typed.text', 'ts': now, 'ttlClass': 'party', 'summary': 'they typed', 'data': {'text': 'okay\n' + KID_HIT}},
               {'id': 'e2', 'kind': 'typed.text', 'ts': now, 'ttlClass': 'party', 'summary': 'they typed', 'data': {'text': 'okay\nfine'}}]
        self.assertEqual(s.post('/api/events', {'events': evs})[2]['stored'], 1)
        # the page's own labels: a summary that crossed it is logged as a summary
        s.post('/api/kid', {'where': 'summary'})
        d = [x for x in self.jsonl('diary.jsonl') if x['kind'] == 'kid_block']
        self.assertEqual([(x['where'], x.get('dropped')) for x in d], [('memory', 3), ('self', 1), ('diary', None), ('events', 1), ('summary', None)])
        s.stop()
        self.no_words_kept()

    def test_papers_restore_drops_what_crosses_it(self):
        s = self.srv.start()
        self.setup_done(s)
        s.post('/api/memory', {'version': 2, 'them': {'name': None, 'facts': ['likes pie']}, 'history': [{'role': 'user', 'content': 'hi'}], 'stats': {}})
        st, _, bundle, _ = s.get('/api/papers')
        self.assertEqual(st, 200)
        bundle['memory']['history'].append({'role': 'assistant', 'content': KID_HIT})
        bundle['autobiography'] = list(bundle.get('autobiography') or []) + [{'id': 'ab_x', 'at': '2026-12-01T10:00:00Z', 'kind': 'entry', 'text': KID_HIT}]
        bundle['self']['notes'] = [{'line': KID_HIT, 'at': 1}, {'line': 'barn paint', 'at': 2}]
        st, _, b, _ = s.post('/api/papers/restore', {'bundle': bundle})
        self.assertEqual(st, 200, b)
        self.assertEqual(s.get('/api/memory')[2]['history'], [{'role': 'user', 'content': 'hi'}])
        self.assertEqual([n['line'] for n in s.get('/api/self')[2]['notes']], ['barn paint'])
        self.assertEqual(self.jsonl('autobiography.jsonl'), [])
        self.assertIn(('restore', 3), [(x['where'], x.get('dropped')) for x in self.jsonl('diary.jsonl') if x['kind'] == 'kid_block'])
        s.stop()
        self.no_words_kept()

    def test_what_was_on_file_is_read_once_at_the_first_start(self):
        os.makedirs(self.dpath(), exist_ok=True)
        with open(self.dpath('memory.json'), 'w', encoding='utf-8') as f:
            json.dump({'version': 2, 'them': {'name': None, 'facts': [KID_HIT, 'likes pie']}, 'people': {}, 'gossip': [],
                       'history': [{'role': 'user', 'content': 'hi'}, {'role': 'assistant', 'content': KID_HIT}], 'summaries': [KID_HIT],
                       'stats': {'turns': 2}}, f)
        with open(self.dpath('autobiography.jsonl'), 'w', encoding='utf-8') as f:
            f.write(json.dumps({'id': 'ab_1', 'at': '2026-12-01T10:00:00Z', 'kind': 'entry', 'text': 'a good day'}) + '\n')
            f.write(json.dumps({'id': 'ab_2', 'at': '2026-12-01T10:00:00Z', 'kind': 'entry', 'text': KID_HIT}) + '\n')
        s = self.srv.start()
        self.assertIn('item(s) that crossed it were taken out', s.output())
        with open(self.dpath('memory.json'), encoding='utf-8') as f:
            m = json.load(f)
        self.assertEqual((m['version'], m['history'], m['summaries']), (3, [{'role': 'user', 'content': 'hi'}], []))
        self.assertEqual([f['text'] for f in self.people()['people']['owner']['facts']], ['likes pie'])
        self.assertEqual([e['id'] for e in self.jsonl('autobiography.jsonl')], ['ab_1'])
        with open(self.dpath('kid_scan.json'), encoding='utf-8') as f:
            self.assertEqual(json.load(f)['dropped'], 4)
        s.stop()
        s.start()
        s.stop()
        self.assertEqual([(x['where'], x.get('dropped')) for x in self.jsonl('diary.jsonl') if x['kind'] == 'kid_block'], [('upgrade', 4)], 'once')
        self.no_words_kept()

    def test_a_fresh_phone_has_nothing_to_read(self):
        s = self.srv.start()
        s.stop()
        self.assertFalse(os.path.exists(self.dpath('kid_scan.json')))


# -----------------------------------------------------------------------------------------------------------------
# alive2 Phase A: his day 0 (born), the one clock, his want (human) in the papers, nobody's facts come with the phone

class TestAlive2(Base):
    def read_self(self):
        with open(self.dpath('self.json'), encoding='utf-8') as f:
            return json.load(f)

    def test_born_set_once_from_first_words_never_patched_and_kept_by_forget(self):
        s = self.srv.start()
        self.setup_done()
        self.assertIsNone(s.get('/api/self')[2]['born'], 'not from setup')
        self.assertEqual(s.post('/api/self', {'patch': {'born': {'at': '2020-01-01T00:00:00Z', 'from': 'x'}}})[0], 400)
        t0 = time.time() * 1000
        self.assertEqual(s.post('/api/self', {'patch': {'firstWords': {'at': 1, 'text': 'Hey.'}}})[0], 200)
        born = s.get('/api/self')[2]['born']
        self.assertEqual(born['from'], 'first words')
        at = datetime_ms(born['at'])
        self.assertLess(abs(at - t0), 120_000, 'the server clock when they landed, not the page\'s "at"')
        s.post('/api/self', {'patch': {'firstWords': {'at': 2, 'text': 'Again.'}}})
        self.assertEqual(s.get('/api/self')[2]['born'], born, 'set once')
        for scope in ('person', 'all'):
            self.assertEqual(s.post('/api/forget', {'scope': scope})[0], 200)
            self.assertEqual(s.get('/api/self')[2]['born'], born, scope)

    def test_born_never_from_her_history(self):
        her_self = {'version': 1, 'identity': {'sha256': HER_SHA, 'recordedAt': '2026-11-01T00:00:00Z',
                    'history': [{'sha256': HER_SHA, 'at': '2026-11-01T00:00:00Z', 'how': 'first install'}]},
                    'setup': {'done': True, 'at': '2026-11-01T00:00:00Z'}}
        with open(self.dpath('self.json'), 'w', encoding='utf-8') as f:
            json.dump(her_self, f)
        with open(self.dpath('memory.json'), 'w', encoding='utf-8') as f:
            json.dump({'version': 2, 'created': 1, 'life': None, 'them': {'name': None, 'facts': []}, 'people': {},
                       'gossip': [], 'history': [{'role': 'assistant', 'content': '<say>Hey sugar.</say>'}],
                       'summaries': [], 'stats': {'turns': 1}}, f)
        self.srv.start()
        self.assertIsNone(self.read_self().get('born'))

    def test_born_on_a_phone_already_running_him_is_his_first_words(self):
        mine = {'version': 1, 'identity': {'sha256': DOC_SHA, 'recordedAt': '2026-12-02T00:00:00Z',
                'history': [{'sha256': DOC_SHA, 'at': '2026-12-02T00:00:00Z', 'how': 'house-installed upgrade'}]},
                'setup': {'done': True, 'at': '2026-11-01T00:00:00Z'}, 'firstWords': {'at': '2026-12-02T00:05:00Z', 'text': 'Well.'}}
        with open(self.dpath('self.json'), 'w', encoding='utf-8') as f:
            json.dump(mine, f)
        s = self.srv.start()
        self.assertEqual(s.get('/api/self')[2]['born'], {'at': '2026-12-02T00:05:00.000Z', 'from': 'first words'})

    def test_born_never_from_her_first_words_and_her_copy_left_as_she_left_it(self):
        her = {'version': 1, 'identity': {'sha256': HER_SHA, 'recordedAt': '2026-11-01T00:00:00Z',
               'history': [{'sha256': HER_SHA, 'at': '2026-11-01T00:00:00Z', 'how': 'first install'}]},
               'setup': {'done': True, 'at': '2026-11-01T00:00:00Z'}, 'firstWords': {'at': '2026-11-01T00:05:00Z', 'text': 'Hey sugar.'}}
        with open(self.dpath('self.json'), 'w', encoding='utf-8') as f:
            json.dump(her, f)
        s = self.srv.start()
        s.get('/api/status')
        self.assertIsNone(self.read_self().get('born'), 'her first words are not his day 0')
        st, _, body, _ = s.post('/api/identity/accept', {'sha256': DOC_SHA, 'how': 'house-installed upgrade'})
        self.assertEqual(st, 200, body)
        self.assertIsNone(s.get('/api/self')[2].get('born'))
        found = []
        for root, _, files in os.walk(self.dpath('set_aside')):
            for fn in files:
                if fn == 'self.json':
                    with open(os.path.join(root, fn), encoding='utf-8') as f:
                        found.append(json.load(f))
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0], her, 'her set-aside self.json is exactly as she left it')

    def test_clock_is_bounded_and_never_goes_back(self):
        mod = load_serve('taylor_serve_clock')
        DAY = 86_400_000
        c, ev = mod.clock_step({}, 1_000_000_000_000, 0)
        self.assertEqual(c, {'maxSeenMs': 1_000_000_000_000, 'trustedMs': 1_000_000_000_000})
        self.assertIsNone(ev)
        back, ev = mod.clock_step(c, 1_000_000_000_000 - 5 * DAY, mod.clock_bound(c))
        self.assertEqual(back['maxSeenMs'], 1_000_000_000_000, 'never shrinks')
        self.assertEqual(ev, 'clock_back')
        bound = mod.clock_bound(c)
        self.assertEqual(bound, 1_000_000_000_000 + DAY, 'trusted plus a day')
        ahead, ev = mod.clock_step(c, 1_000_000_000_000 + 30 * DAY, bound)
        self.assertEqual(ahead['maxSeenMs'], bound, 'a phone clock pushed forward stops at the bound')
        self.assertEqual(ev, 'clock_ahead')
        self.assertEqual(mod.clock_bound(c, 1_000_000_000_000 + 10 * DAY, 60_000), 1_000_000_000_000 + 11 * DAY + 60_000,
                         'the brain service\'s Date + time since + a day')
        fwd, ev = mod.clock_step(c, 1_000_000_000_000 + 3600_000, bound)
        self.assertEqual((fwd['maxSeenMs'], ev), (1_000_000_000_000 + 3600_000, None))
        self.assertEqual(mod.clock_merge({'maxSeenMs': 5, 'trustedMs': 9}, {'maxSeenMs': 7, 'trustedMs': 3}), {'maxSeenMs': 7, 'trustedMs': 9})
        # a Date header from the brain service replaces what was trusted (a first reading that was wrong ahead gets corrected)
        self.assertEqual(mod.clock_merge({'maxSeenMs': 5, 'trustedMs': 9}, {'maxSeenMs': 7, 'trustedMs': 3}, trust_b=True), {'maxSeenMs': 7, 'trustedMs': 3})
        self.assertEqual(mod.clock_merge({'maxSeenMs': 5, 'trustedMs': 9}, {'maxSeenMs': 7, 'trustedMs': 0}, trust_b=True), {'maxSeenMs': 7, 'trustedMs': 9})
        with self.assertRaises(TypeError):
            mod.clock_step(c, 1)                 # the bound is required

    def test_papers_carry_born_clock_and_human(self):
        s = self.srv.start()
        self.setup_done()
        s.post('/api/self', {'patch': {'firstWords': {'at': 1, 'text': 'Hey.'}}})
        step = {'id': 'hs_1', 'at': '2026-12-08T00:00:00Z', 'kind': 'read', 'what': 'who is building skin', 'came': 'a lab',
                'backing': {'type': 'find', 'ref': 'robot skin lab', 'at': '2026-12-08T00:00:00Z'}}
        human = {'steps': [step, {'kind': 'read', 'what': 'nothing behind it'}, {'kind': 'flew', 'what': 'x', 'backing': {'type': 'find'}}],
                 'next': {'at': '2026-12-08T00:00:00Z', 'what': 'ask somebody'}, 'dropped': [], 'junk': 1}
        self.assertEqual(s.post('/api/self', {'patch': {'human': human}})[0], 200)
        me = s.get('/api/self')[2]
        self.assertEqual(len(me['human']['steps']), 1, 'a step with nothing behind it or an unknown kind is not kept')
        self.assertNotIn('junk', me['human'])
        born, clock = me['born'], me['clock']
        self.assertGreater(clock['maxSeenMs'], 0)
        bundle = s.get('/api/papers')[2]
        self.assertEqual(bundle['self']['born'], born)
        s.stop()
        fresh = Srv(self.case, data=os.path.join(self.case, 'data2'))
        self.servers.append(fresh)
        os.makedirs(fresh.data)
        fresh.start()
        self.assertEqual(fresh.post('/api/papers/restore', {'bundle': bundle})[0], 200)
        me2 = fresh.get('/api/self')[2]
        self.assertEqual(me2['born'], born)
        self.assertEqual(me2['human'], me['human'])
        self.assertGreaterEqual(me2['clock']['maxSeenMs'], clock['maxSeenMs'])

    def test_unseed_drops_what_was_never_said_again_and_keeps_a_retold_name(self):
        folder = self.dpath('set_aside', 'her-20261201-000000-e03b7d94')
        os.makedirs(folder)
        with open(os.path.join(folder, 'SET_ASIDE.json'), 'w', encoding='utf-8') as f:
            json.dump({'kind': 'taylor-set-aside', 'version': 1, 'status': 'done', 'era': 'her', 'from': HER_SHA, 'to': DOC_SHA,
                       'kept': {'name': True, 'facts': 2, 'people': 1},
                       'keptFacts': {'name': 'Sam', 'facts': ['works nights at a hospital', 'has a dog named Biscuit'],
                                     'people': {'Mia': ['their sister']}}}, f)
        with open(self.dpath('self.json'), 'w', encoding='utf-8') as f:     # a phone already running him (the build before)
            json.dump({'version': 1, 'identity': {'sha256': DOC_SHA, 'recordedAt': '2026-12-01T00:00:00Z',
                       'history': [{'sha256': DOC_SHA, 'at': '2026-12-01T00:00:00Z', 'how': 'house-installed upgrade'}]},
                       'setup': {'done': True, 'at': '2026-11-01T00:00:00Z'}, 'setAside': {'folder': 'data/set_aside/her-20261201-000000-e03b7d94'}}, f)
        with open(self.dpath('memory.json'), 'w', encoding='utf-8') as f:
            json.dump({'version': 2, 'created': 1, 'life': None,
                       'them': {'name': 'Sam', 'facts': ['works nights at a hospital', 'has a dog named Biscuit', 'likes storms']},
                       'people': {'Mia': ['their sister']}, 'gossip': [], 'summaries': [],
                       'history': [{'role': 'user', 'content': '[Tue Dec 8 · 9:00 PM] They type: "it\'s Sam, by the way"'},
                                   {'role': 'user', 'content': '[Tue Dec 8 · 9:05 PM] They type: "my dog Biscuit ate a sock"'}],
                       'stats': {'turns': 2}}, f)
        s = self.srv.start()
        self.assertIn('He starts out not knowing you', s.output())
        with open(self.dpath('memory.json'), encoding='utf-8') as f:
            mem = json.load(f)
        o = self.people()['people']['owner']
        self.assertEqual(mem['version'], 3)
        self.assertEqual([n['name'] for n in o['names']], ['Sam'], 'they told him again')
        self.assertEqual([f['text'] for f in o['facts']], ['has a dog named Biscuit', 'likes storms'])
        self.assertEqual(o['theirPeople'], {})
        with open(self.dpath('owner', 'guard_terms.json'), encoding='utf-8') as f:
            g = json.load(f)
        self.assertEqual(g['names'], ['Mia'])
        self.assertEqual(sorted(g['facts']), ['their sister', 'works nights at a hospital'])
        un = self.read_self()['migrated']['unseed']
        self.assertEqual((un['dropped'], un['retold']), (2, 2))
        # once
        s.stop()
        with open(self.dpath('memory.json'), 'rb') as f:
            snap = f.read()
        s.start()
        with open(self.dpath('memory.json'), 'rb') as f:
            self.assertEqual(f.read(), snap)
        self.assertEqual([x['kind'] for x in self.jsonl('diary.jsonl')].count('unseed'), 1)


# --- MIND E10: the people he knows (data/people.json; the owner's "People he knows") ----------------------------------

with open(os.path.join(LIVE, 'tests', 'unit', 'mind', 'fixtures', 'standing_cases.json'), encoding='utf-8') as _f:
    STANDING = json.load(_f)


class TestPeople(Base):
    def post_people(self, s, patch, rev=None, **kw):
        if rev is None:
            rev = s.get('/api/people')[2]['rev']
        return s.post('/api/people', {'rev': rev, 'patch': patch}, **kw)

    def test_maker_stub_and_validation(self):
        s = self.srv.start()
        self.setup_done()
        P = s.get('/api/people')[2]
        self.assertEqual((P['rev'], list(P['people']), P['people']['owner']['maker'], P['here']['id']), (0, ['owner'], True, 'owner'))
        self.assertEqual(P['chip'], {'on': False, 'id': None, 'at': None})
        o = P['people']['owner']
        self.assertEqual((o['names'], o['facts'], o['sessions'], o['stance']['is']), ([], [], 0, 'open'))
        # shape: {rev, patch} only; unknown keys refused; the chip is the server's own
        self.assertEqual(s.post('/api/people', P)[0], 400)
        for bad in ({'chip': {'on': True}}, {'nope': 1}, {'people': {'owner': dict(o, feel={'liking': 'lots'})}},
                    {'people': {'owner': dict(o, extra=1)}}, {'people': {'g_y': dict(o, id='g_y', kind='owner')}},
                    {'people': {'bob': dict(o, id='bob', kind='guest')}}, {'people': {'owner': dict(o, stance={'is': 'hate'})}},
                    {'people': {'owner': dict(o, marks=[{'at': 1, 'how': 'love', 'what': 'x'}])}},
                    {'here': {'id': 'g_nobody', 'how': 'phone'}}, {'around': {'talkByHour': [1, 2]}}):
            st, _, b, _ = self.post_people(s, bad)
            self.assertEqual(st, 400, (bad, b))
        self.assertEqual(s.get('/api/people')[2]['rev'], 0, 'nothing was written')
        # caps: lists keep their newest, numbers are clamped, too many records refused
        big = dict(o, facts=[{'text': 'fact %d' % i, 'at': None, 'from': 'they said'} for i in range(80)],
                   names=[{'name': 'N%d' % i} for i in range(12)], feel=dict(o['feel'], liking=5, trust=-9),
                   maker=False)
        st, _, b, _ = self.post_people(s, {'people': {'owner': big}})
        self.assertEqual((st, b['rev']), (200, 1), b)
        o2 = s.get('/api/people')[2]['people']['owner']
        self.assertEqual((len(o2['facts']), o2['facts'][0]['text'], len(o2['names'])), (60, 'fact 20', 8))
        self.assertEqual((o2['feel']['liking'], o2['feel']['trust'], o2['maker']), (1, -1, True), 'maker is a fact, not the page\'s')
        many = {'owner': o2}
        for i in range(61):
            many['g_x%d' % i] = dict(fresh_rec('g_x%d' % i))
        self.assertEqual(self.post_people(s, {'people': many})[0], 400)
        # compare-and-set: a page with an old rev gets 409 and the current rev
        st, _, b, _ = self.post_people(s, {'here': {'id': 'owner', 'how': 'phone'}}, rev=0)
        self.assertEqual((st, b['rev']), (409, 1))
        # the owner's record can't be dropped: it comes back as the maker stub
        st, _, b, _ = self.post_people(s, {'people': {}})
        self.assertEqual(st, 200, b)
        self.assertEqual(list(s.get('/api/people')[2]['people']), ['owner'])

    def test_minor_flag_is_not_cleared_by_the_page(self):
        s = self.srv.start()
        self.setup_done()
        P = s.get('/api/people')[2]
        o = P['people']['owner']
        flag = {'at': '2026-12-08T20:00:00.000Z', 'from': 'said', 'quote': "I'm 15"}
        st, _, b, _ = self.post_people(s, {'people': {'owner': dict(o, minor=flag)}, 'here': dict(P['here'], minor=True)})
        self.assertEqual(st, 200, b)
        P = s.get('/api/people')[2]
        st, _, b, _ = self.post_people(s, {'people': {'owner': dict(P['people']['owner'], minor=None)}, 'here': dict(P['here'], minor=False)})
        self.assertEqual(st, 200, b)
        P = s.get('/api/people')[2]
        self.assertEqual(P['people']['owner']['minor'], flag)
        self.assertTrue(P['here']['minor'], 'the same session keeps it')
        # dropping the whole record doesn't drop the flag either
        g = fresh_rec('g_a1')
        g['minor'] = flag
        st, _, b, _ = self.post_people(s, {'people': {'owner': P['people']['owner'], 'g_a1': g}})
        self.assertEqual(st, 200, b)
        st, _, b, _ = self.post_people(s, {'people': {'owner': P['people']['owner']}})
        self.assertEqual(st, 200, b)
        self.assertEqual(s.get('/api/people')[2]['people']['g_a1']['minor'], flag)

    def test_owner_view_words_guest_toggle_and_not_me(self):
        s = self.srv.start()
        self.setup_done()
        v = s.get('/api/people/owner-view')[2]
        self.assertEqual((v['people'], v['chip'], v['here']), ([], {'on': False}, 'owner'), 'nobody yet: the stub is not listed')
        now = int(time.time() * 1000)
        P = s.get('/api/people')[2]
        o = dict(P['people']['owner'], firstMet=now - 9 * 864e5, lastSeen=now - 60_000, sessions=6, turns=40,
                 feel=dict(P['people']['owner']['feel'], liking=0.5, trust=0.3, at=now, fadeAt=now),
                 names=[{'name': 'Sam', 'at': None, 'from': 'said'}],
                 minor={'at': iso_of(now - 120_000), 'from': 'said', 'quote': "I'm 14"},
                 events=[{'at': iso_of(now - 120_000), 'kind': "said they're under 18", 'quote': "I'm 14 lol"}])
        hist = [{'role': 'user', 'content': 'They type: "hey"', 'who': 'owner', 'at': now - 300_000},
                {'role': 'assistant', 'content': 'hey'},
                {'role': 'user', 'content': "They type: \"I'm 14 lol\"", 'who': 'owner', 'at': now - 120_000},
                {'role': 'assistant', 'content': 'ok'},
                {'role': 'user', 'content': 'They type: "last week"', 'who': 'owner', 'at': now - 7 * 864e5}]
        self.assertEqual(s.post('/api/memory', {'version': 3, 'history': hist, 'stats': {}})[0], 200)
        self.assertEqual(self.post_people(s, {'people': {'owner': o}})[0], 200)
        v = s.get('/api/people/owner-view')[2]
        self.assertEqual(len(v['people']), 1)
        e = v['people'][0]
        self.assertEqual((e['label'], e['owner'], e['channel'], e['notMe'], e['minor']['quote']), ('Sam', True, 'phone', True, "I'm 14"))
        self.assertEqual(e['standing']['ladder'], 'been around a while')
        self.assertEqual(e['standing']['feel'], ['you like them', 'trust: a little'])
        self.assertNotRegex(json.dumps(e['standing']), r'\d\.\d', 'words only, no numbers')
        for k in ('feel', 'marks', 'facts', 'theirPeople'):
            self.assertNotIn(k, e)
        # "That wasn't me": the flag and that session's lines move to a new guest record, which keeps it
        self.assertEqual(s.post('/api/people/not-me', {'id': 'g_x'})[0], 400)
        st, _, b, _ = s.post('/api/people/not-me', {'id': 'owner'})
        self.assertEqual((st, b['moved']), (200, 2), b)
        P = s.get('/api/people')[2]
        self.assertIsNone(P['people']['owner']['minor'])
        g = P['people'][b['id']]
        self.assertEqual((g['kind'], g['minor']['quote'], g['turns']), ('guest', "I'm 14", 2))
        self.assertEqual([x['kind'] for x in g['events']], ["said they're under 18"])
        self.assertEqual(P['people']['owner']['events'], [])
        mem = s.get('/api/memory')[2]
        self.assertEqual([h.get('who') for h in mem['history'] if h['role'] == 'user'], [b['id'], b['id'], 'owner'])
        self.assertEqual(s.post('/api/people/not-me', {'id': 'owner'})[0], 409, 'nothing left to move')
        # the guest toggle: on, who's here is a new guest; off, back to the one whose phone this is
        self.assertEqual(s.post('/api/people/guest', {'on': 'yes'})[0], 400)
        st, _, b, _ = s.post('/api/people/guest', {'on': True})
        self.assertEqual((st, b['on']), (200, True))
        P = s.get('/api/people')[2]
        self.assertTrue(P['chip']['on'])
        self.assertEqual((P['here']['id'], P['here']['how']), (P['chip']['id'], 'owner-chip'))
        self.assertEqual(P['people'][P['chip']['id']]['kind'], 'guest')
        self.assertTrue(s.get('/api/people/owner-view')[2]['chip']['on'])
        rev = P['rev']
        self.assertEqual(s.post('/api/people/guest', {'on': True})[2]['rev'], rev, 'already on: nothing changes')
        st, _, b, _ = s.post('/api/people/guest', {'on': False})
        P = s.get('/api/people')[2]
        self.assertEqual((P['chip']['on'], P['here']['id']), (False, 'owner'))
        kinds = [(x['kind'], x.get('what')) for x in self.jsonl('diary.jsonl') if x['kind'] == 'people']
        self.assertEqual(kinds, [('people', 'not_me'), ('people', 'guest_on'), ('people', 'guest_off')])

    def test_forget_one_and_what_survives(self):
        s = self.srv.start()
        self.setup_done()
        P = s.get('/api/people')[2]
        o = dict(P['people']['owner'], names=[{'name': 'Sam', 'at': None, 'from': 'said'}], sessions=2, turns=3,
                 facts=[{'text': 'likes storms', 'at': None, 'from': 'they said'}])
        g = fresh_rec('g_b1')
        g['names'] = [{'name': 'Jo', 'at': None, 'from': 'said'}]
        g['sessions'] = 1
        self.assertEqual(self.post_people(s, {'people': {'owner': o, 'g_b1': g}, 'here': dict(P['here'], id='g_b1', how='who')})[0], 200)
        hist = [{'role': 'user', 'content': 'They type: "hi"', 'who': 'owner', 'at': 1},
                {'role': 'assistant', 'content': 'hey'},
                {'role': 'user', 'content': 'They type: "it\'s Jo"', 'who': 'g_b1', 'at': 2},
                {'role': 'assistant', 'content': 'hey Jo'},
                {'role': 'user', 'content': '[a notification]', 'at': 3}]
        sums = [{'who': 'owner', 'at': None, 'text': 'talked storms'}, {'who': 'g_b1', 'at': None, 'text': 'Jo came by'}]
        self.assertEqual(s.post('/api/memory', {'version': 3, 'history': hist, 'summaries': sums, 'stats': {}})[0], 200)
        born = s.get('/api/self')[2].get('born')
        self.assertEqual(s.post('/api/forget', {'scope': 'one', 'id': '../x'})[0], 400)
        self.assertEqual(s.post('/api/forget', {'scope': 'one', 'id': 'g_nobody'})[0], 404)
        st, _, b, _ = s.post('/api/forget', {'scope': 'one', 'id': 'g_b1'})
        self.assertEqual(st, 200, b)
        P = s.get('/api/people')[2]
        self.assertEqual(sorted(P['people']), ['owner'])
        self.assertEqual(P['here']['id'], 'owner', 'whoever was here is gone too')
        self.assertEqual(P['people']['owner']['facts'][0]['text'], 'likes storms', 'everybody else stays')
        mem = s.get('/api/memory')[2]
        self.assertEqual([h['content'] for h in mem['history']], ['They type: "hi"', 'hey', '[a notification]'])
        self.assertEqual(mem['summaries'], [sums[0]])
        # the owner's own record goes back to the maker stub, with their lines
        st, _, b, _ = s.post('/api/forget', {'scope': 'one', 'id': 'owner'})
        self.assertEqual(st, 200, b)
        self.owner_blank()
        mem = s.get('/api/memory')[2]
        self.assertEqual((mem['history'], mem['summaries']), ([], []))
        self.assertEqual([x.get('scope') for x in self.jsonl('diary.jsonl') if x['kind'] == 'forget'], ['one', 'one'])
        # 'all': born, the clock, identity and setup survive; only the maker stub is left
        g2 = fresh_rec('g_c1')
        self.assertEqual(self.post_people(s, {'people': {'owner': s.get('/api/people')[2]['people']['owner'], 'g_c1': g2}})[0], 200)
        st, _, b, _ = s.post('/api/forget', {'scope': 'all'})
        self.assertEqual(st, 200, b)
        self.owner_blank()
        me = s.get('/api/self')[2]
        self.assertEqual(me['born'], born)
        self.assertEqual(s.get('/api/boot')[2]['identity']['status'], 'ok')
        self.assertTrue(s.get('/api/boot')[2]['setupDone'])

    def test_build_fence_and_stale_identity_fence_on_people(self):
        s = self.srv.start()
        self.setup_done()
        body = {'rev': 0, 'patch': {'here': {'id': 'owner', 'how': 'phone'}}}
        for kw in ({'build': False}, {'build': 'alive2-a'}, {'ident': False}, {'ident': HER_SHA}):
            st, _, b, _ = s.post('/api/people', body, **kw)
            self.assertEqual(st, 409, kw)
            self.assertTrue(b['stale'], kw)
        st, _, b, _ = s.post('/api/chat', {'messages': [{'role': 'user', 'content': 'hi'}]}, build='alive2-a')
        self.assertEqual(st, 423)
        self.assertIn('updated', json.dumps(b))
        self.assertEqual(s.get('/api/people')[2]['rev'], 0, 'a stale page wrote nothing')
        self.assertEqual(s.post('/api/people', body)[0], 200)

    def test_papers_round_trip_carries_people(self):
        s = self.srv.start()
        self.setup_done()
        P = s.get('/api/people')[2]
        o = dict(P['people']['owner'], names=[{'name': 'Sam', 'at': None, 'from': 'said'}], sessions=3, turns=9)
        self.assertEqual(self.post_people(s, {'people': {'owner': o}})[0], 200)
        s.post('/api/people/guest', {'on': True})
        st, _, bundle, _ = s.get('/api/papers')
        self.assertEqual(st, 200)
        self.assertEqual(bundle['people']['people']['owner']['names'][0]['name'], 'Sam')
        s.post('/api/forget', {'scope': 'all'})
        self.owner_blank()
        rev = s.get('/api/people')[2]['rev']
        st, _, b, _ = s.post('/api/papers/restore', {'bundle': bundle})
        self.assertEqual(st, 200, b)
        P = s.get('/api/people')[2]
        self.assertEqual(P['people']['owner']['names'][0]['name'], 'Sam')
        self.assertEqual((P['rev'], P['chip']['on']), (rev + 1, False), 'the owner\'s toggle is theirs, not the papers\'')
        # papers from before people.json: the v2 memory's them goes into the owner's record
        old = dict(bundle)
        old.pop('people')
        old['memory'] = {'version': 2, 'created': 1, 'life': None, 'them': {'name': 'Kit', 'facts': ['plays fiddle']},
                         'people': {'Ma': ['their mother']}, 'gossip': [], 'history': [], 'summaries': ['an old talk'], 'stats': {}}
        s.post('/api/forget', {'scope': 'all'})
        st, _, b, _ = s.post('/api/papers/restore', {'bundle': old})
        self.assertEqual(st, 200, b)
        o = self.people()['people']['owner']
        self.assertEqual(([n['name'] for n in o['names']], [f['text'] for f in o['facts']], o['theirPeople']),
                         (['Kit'], ['plays fiddle'], {'Ma': ['their mother']}))
        mem = s.get('/api/memory')[2]
        self.assertEqual((mem['version'], mem['summaries']), (3, [{'who': 'owner', 'at': None, 'text': 'an old talk'}]))
        self.assertNotIn('them', mem)

    def test_v2_memory_moves_to_people_once(self):
        os.makedirs(self.dpath(), exist_ok=True)
        with open(self.dpath('self.json'), 'w', encoding='utf-8') as f:     # a phone already running him
            json.dump({'version': 1, 'identity': {'sha256': DOC_SHA, 'recordedAt': '2026-12-01T00:00:00Z',
                       'history': [{'sha256': DOC_SHA, 'at': '2026-12-01T00:00:00Z', 'how': 'house-installed upgrade'}]},
                       'setup': {'done': True, 'at': '2026-11-01T00:00:00Z'},
                       'rhythms': {'talkByHour': [0] * 19 + [4, 6, 2, 0, 0], 'faceByHour': [0] * 24, 'since': '2026-11-20T00:00:00Z'}}, f)
        with open(self.dpath('memory.json'), 'w', encoding='utf-8') as f:
            json.dump({'version': 2, 'created': 1, 'life': None, 'them': {'name': 'Sam', 'facts': ['likes storms', 'works nights']},
                       'people': {'Mia': ['their sister']}, 'gossip': [{'text': 'x'}], 'summaries': ['we talked storms'],
                       'history': [{'role': 'user', 'content': 'They type: "hi"'}, {'role': 'assistant', 'content': 'hey'}],
                       'stats': {'turns': 7, 'firstMet': 1764800000000, 'lastHeard': 1765000000000}}, f)
        s = self.srv.start()
        self.assertIn('people.json', s.output())
        o = self.people()['people']['owner']
        self.assertEqual([n['name'] for n in o['names']], ['Sam'])
        self.assertEqual([(f['text'], f['from']) for f in o['facts']], [('likes storms', 'they said'), ('works nights', 'they said')])
        self.assertEqual((o['theirPeople'], o['turns'], o['sessions'], o['maker']), ({'Mia': ['their sister']}, 7, 1, True))
        self.assertEqual(self.people()['around']['talkByHour'][19:22], [4, 6, 2], 'the household hours, not anybody\'s')
        with open(self.dpath('memory.json'), encoding='utf-8') as f:
            mem = json.load(f)
        self.assertEqual(mem['version'], 3)
        self.assertNotIn('them', mem)
        self.assertNotIn('people', mem)
        self.assertEqual(mem['summaries'], [{'who': 'owner', 'at': None, 'text': 'we talked storms'}])
        self.assertEqual(len(mem['history']), 2)
        me = self.read_self()
        self.assertEqual(me['rhythms']['talkByHour'], [0] * 24)
        self.assertEqual(me['migrated']['people']['facts'], 2)
        s.stop()
        with open(self.dpath('people.json'), 'rb') as f:
            snap = f.read()
        s.start()
        with open(self.dpath('people.json'), 'rb') as f:
            self.assertEqual(f.read(), snap, 'once')

    def read_self(self):
        with open(self.dpath('self.json'), encoding='utf-8') as f:
            return json.load(f)

    def test_private_check_per_person(self):
        mod = load_serve('taylor_serve_privacy_people')
        now = 1_800_000_000_000
        P = mod.fresh_people(now)
        P['people']['owner']['facts'] = [{'text': 'works at Banner Pharmacy', 'at': None, 'from': 'they said'}]
        g = mod.fresh_record('g_q1', 'guest', now)
        g['names'] = [{'name': 'Delphine', 'at': None, 'from': 'said'}]
        g['facts'] = [{'text': 'lives in Tucson', 'at': None, 'from': 'they said'}]
        P['people']['g_q1'] = g
        mem = {'version': 3, 'history': [], 'stats': {}}
        r = mod.private_check('Banner Pharmacy hours', mem, '', 0, now, people=P)
        self.assertFalse(r['ok'])
        self.assertEqual([h['who'] for h in r['hits']][0], ['owner'])
        r = mod.private_check('Delphine Tucson', mem, '', 0, now, people=P)
        self.assertFalse(r['ok'], "a guest's business is held like the owner's")
        self.assertEqual(sorted(h['show'] for h in r['hits']), ['Delphine', 'Tucson'])
        # an ask lets through only the asker's own terms
        ask = 'can you look up Banner Pharmacy hours for me'
        r = mod.private_check('Banner Pharmacy hours', mem, ask, now - 1000, now, people=P)
        self.assertTrue(r['ok'] and r['asked'], 'the owner asked about their own')
        P['here'] = dict(P['here'], id='g_q1')
        r = mod.private_check('Banner Pharmacy hours', mem, ask, now - 1000, now, people=P)
        self.assertFalse(r['ok'], "the guest can't ask the web about the owner's business")
        self.assertEqual(r['foreign'], ['Banner', 'Pharmacy'])
        ask2 = 'look up Tucson weather for me'
        self.assertTrue(mod.private_check('Tucson weather', mem, ask2, now - 1000, now, people=P)['ok'])

    def test_not_a_name_words_and_standing_match_the_page(self):
        mod = load_serve('taylor_serve_people_parity')
        with open(os.path.join(LIVE, 'js', 'notaname_words.js'), encoding='utf-8') as f:
            js = f.read()
        words = json.loads(re.search(r'/\*JSON\*/(.*)/\*END\*/', js, re.S).group(1))
        self.assertEqual(set(words), set(mod.NOT_A_NAME))
        self.assertGreaterEqual(len(STANDING['cases']), 20)
        old = os.environ.get('TZ')
        os.environ['TZ'] = STANDING['tz']
        time.tzset()
        try:
            for c in STANDING['cases']:
                self.assertEqual(mod.p_standing(c['record'], c['now']), c['standing'], c['why'])
        finally:
            if old is None:
                os.environ.pop('TZ', None)
            else:
                os.environ['TZ'] = old
            time.tzset()


class TestPeopleFixRound(Base):
    """The fix round: the owner routes stamp people.json from the one clock; who's here keeps a minor flag for the rest
    of that session; the page can't write the owner's "Someone else has the phone"."""

    def test_owner_routes_stamp_people_from_the_one_clock(self):
        s = self.srv.start()
        self.setup_done()
        c0 = s.get('/api/self')[2]['clock']
        s.stop()
        s.start(offset_ms=30 * DAY)
        self.assertEqual(s.post('/api/people/guest', {'on': True})[0], 200)
        P = s.get('/api/people')[2]
        self.assertLessEqual(P['here']['since'], c0['trustedMs'] + DAY + 120_000, 'a phone clock 30 days ahead made history')
        self.assertEqual(s.post('/api/people/guest', {'on': False})[0], 200)
        self.assertLessEqual(s.get('/api/people')[2]['here']['since'], c0['trustedMs'] + DAY + 120_000)

    def test_minor_flag_kept_on_any_change_of_who_is_here_within_30_minutes(self):
        s = self.srv.start()
        self.setup_done()
        P = s.get('/api/people')[2]
        o = dict(P['people']['owner'], minor={'at': '2026-12-09T00:00:00Z', 'from': 'said', 'quote': "I'm 15"})
        self.assertEqual(s.post('/api/people', {'rev': P['rev'], 'patch': {'people': {'owner': o}, 'here': dict(P['here'], minor=True)}})[0], 200)
        P = s.get('/api/people')[2]
        g = fresh_rec('g_y')
        st = s.post('/api/people', {'rev': P['rev'], 'patch': {'people': {'owner': dict(P['people']['owner'], minor=None), 'g_y': g},
                                                               'here': {'id': 'g_y', 'how': 'who', 'session': P['here']['session'] + 1, 'minor': False,
                                                                        'since': P['here']['at'], 'at': P['here']['at']}}})[0]
        self.assertEqual(st, 200)
        P = s.get('/api/people')[2]
        self.assertTrue(P['people']['owner']['minor'], 'the record flag stays')
        self.assertTrue(P['here']['minor'], 'and who is here keeps the session flag')
        # more than 30 minutes since the last talk under the flag: a new session starts clean
        P['here']['at'] = P['here']['at'] - 31 * 60_000
        with open(self.dpath('people.json'), 'w', encoding='utf-8') as f:
            json.dump(P, f)
        st = s.post('/api/people', {'rev': P['rev'], 'patch': {'here': {'id': 'owner', 'how': 'phone', 'session': P['here']['session'] + 1, 'minor': False}}})[0]
        self.assertEqual(st, 200)
        self.assertFalse(s.get('/api/people')[2]['here']['minor'])

    def test_page_cannot_write_the_owner_chip(self):
        s = self.srv.start()
        self.setup_done()
        P = s.get('/api/people')[2]
        pe = dict(P['people'], g_x=dict(fresh_rec('g_x'), maker=True))
        st, _, b, _ = s.post('/api/people', {'rev': P['rev'], 'patch': {'people': pe, 'here': {'id': 'g_x', 'how': 'owner-chip', 'session': 1}}})
        self.assertEqual(st, 200, b)
        P = s.get('/api/people')[2]
        self.assertFalse(P['people']['g_x']['maker'])
        self.assertNotEqual(P['here']['how'], 'owner-chip')
        # with the owner's switch on, the page follows it
        self.assertEqual(s.post('/api/people/guest', {'on': True})[0], 200)
        P = s.get('/api/people')[2]
        st = s.post('/api/people', {'rev': P['rev'], 'patch': {'here': dict(P['here'], at=P['here']['at'] + 1000)}})[0]
        self.assertEqual(st, 200)
        self.assertEqual(s.get('/api/people')[2]['here']['how'], 'owner-chip')


def fresh_rec(rid, kind='guest'):
    return {'id': rid, 'kind': kind, 'maker': False, 'label': 'somebody at the phone', 'names': [], 'handles': [],
            'firstMet': None, 'lastSeen': None, 'sessions': 0, 'turns': 0, 'minutes': 0, 'facts': [], 'theirPeople': {},
            'events': [], 'marks': [], 'feel': {'liking': 0, 'trust': 0, 'interest': 0, 'irritation': 0, 'at': 0, 'fadeAt': 0},
            'stance': {'is': 'open', 'at': None, 'why': ''}, 'told': {'joke': None, 'outright': None}, 'minor': None}


def iso_of(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')



# --- what he has on: POST /api/appearance (js/appearance.js is the page's side; js/wardrobe.js the shared table) -------
def look_layers():
    """a small rig.json "layers" for these tests (only what serve.py reads): the choker and his right glove have passed
    art under them; under his left glove it is built, not passed; under the boots and the tee only slots"""
    t = [[0, 0, 0, 0, 0]]
    parts = {n: {'z': i, 'tiles': t} for i, n in enumerate(['bg', 'skin', 'neck_u', 'hand_u_R', 'hand_u_L', 'jeans', 'tee',
                                                             'boot_R', 'boot_L', 'glove_R', 'glove_L', 'choker'])}
    parts.update({'torso_u': {'z': 20, 'tiles': [], 'slot': True}, 'lower_u': {'z': 21, 'tiles': [], 'slot': True}})
    return {'v': 1, 'frame': [1664, 2496], 'tile': 32, 'atlases': [], 'order': list(parts), 'parts': parts,
            'items': {'choker_plain': {'parts': ['choker'], 'reveals': ['neck_under']},
                      'tee_erase': {'parts': ['tee'], 'reveals': ['torso_under']},
                      'jeans_ripped': {'parts': ['jeans'], 'reveals': ['lower_full']},
                      'boots_combat': {'sides': {'R': ['boot_R'], 'L': ['boot_L']}, 'reveals': ['feet_R', 'feet_L']},
                      'gloves_fingerless': {'sides': {'R': ['glove_R'], 'L': ['glove_L']}, 'reveals': ['hands_R', 'hands_L']},
                      'p_vamp_R': {'face': True, 'reveals': ['vamp_R_skin']}},
            'under': {'neck_under': {'parts': ['neck_u'], 'status': 'passed'}, 'hands_R': {'parts': ['hand_u_R'], 'status': 'passed'},
                      'hands_L': {'parts': ['hand_u_L'], 'status': 'built'}, 'feet_R': {'parts': [], 'status': 'slot'},
                      'feet_L': {'parts': [], 'status': 'slot'}, 'torso_under': {'parts': ['torso_u'], 'status': 'slot'},
                      'lower_full': {'parts': ['lower_u'], 'status': 'slot'}, 'vamp_R_skin': {'parts': [], 'status': 'passed'}},
            'face': {'p_vamp_R': {'sprite': 'layers/face/p_vamp_R.png', 'pivot': [4.5, 4.5], 'plates': {'neutral': [823, 472]}}}}


LOOK_SERVE = load_serve('taylor_serve_look')


def look_off(st, iid, side=None):
    st = json.loads(json.dumps(st))
    for z, v in st['worn'].items():
        if isinstance(v, dict):
            for sd in ('L', 'R'):
                if side in (None, sd):
                    v[sd] = [x for x in v[sd] if x != iid]
        else:
            st['worn'][z] = [x for x in v if x != iid]
    return st


class TestAppearance(Base):
    def setUp(self):
        super().setUp()
        self.rigdir = os.path.join(self.case, 'rig')
        os.makedirs(self.rigdir, exist_ok=True)
        with open(os.path.join(self.rigdir, 'rig.json'), 'w', encoding='utf-8') as f:
            json.dump({'subject': 'taylor-him', 'size': [1664, 2496], 'layers': look_layers()}, f)
        self.srv = Srv(self.case, rig=self.rigdir)
        self.servers = [self.srv]

    def self_json(self):
        with open(self.dpath('self.json'), encoding='utf-8') as f:
            return json.load(f)

    def entry(self, done, end='done', line='off choker'):
        return {'at': '2026-12-09T12:00:00.000Z', 'act': 'dress', 'line': line, 'steps': len(done), 'done': done, 'end': end}

    def test_the_table_is_the_pages(self):
        with open(os.path.join(LIVE, 'js', 'wardrobe.js'), 'rb') as f:
            t = f.read().decode('utf-8')
        seg = t[t.index('/*JSON*/') + 8:t.index('/*END*/')]
        self.assertEqual(LOOK_SERVE.WARDROBE_SHA, hashlib.sha256(seg.encode('utf-8')).hexdigest())
        out = subprocess.run(['node', '-e', "import('./js/appearance.js').then(A => console.log(JSON.stringify(A.initial())))"],
                             cwd=LIVE, capture_output=True, text=True, check=True).stdout
        self.assertEqual(json.loads(out), LOOK_SERVE.look_initial())
        L = look_layers()
        js = ("Promise.all([import('./js/appearance.js'), import('./js/wardrobe.js')]).then(([A, Wm]) => { const L = %s; const out = [];"
              " for (const id of Object.keys(Wm.WARDROBE.items)) for (const s of [null, 'L', 'R']) out.push([id, s, A.removable(id, L, s), A.wearable(id, L, s)]);"
              " console.log(JSON.stringify(out)); })" % json.dumps(L))
        out = subprocess.run(['node', '-e', js], cwd=LIVE, capture_output=True, text=True, check=True).stdout
        for iid, sd, rm, we in json.loads(out):
            self.assertEqual((LOOK_SERVE.look_removable(iid, L, sd), LOOK_SERVE.look_wearable(iid, L, sd)), (rm, we), (iid, sd))

    def test_fresh_he_wears_his_usual_and_the_page_writes_with_rev(self):
        s = self.srv.start()
        self.setup_done(s)
        b = s.get('/api/self')[2]
        self.assertIsNone(b['appearance'])
        self.assertEqual(b['appearanceLog'], [])
        base = LOOK_SERVE.look_initial()
        # a tab without his identity, or from before an update, is fenced off
        self.assertEqual(s.post('/api/appearance', {'rev': 0, 'state': look_off(base, 'choker_plain')}, ident=False)[0], 409)
        self.assertEqual(s.post('/api/appearance', {'rev': 0, 'state': look_off(base, 'choker_plain')}, build='old')[0], 409)
        st, _, b, _ = s.post('/api/appearance', {'rev': 0, 'state': look_off(base, 'choker_plain'), 'entry': self.entry(['off:choker_plain'])})
        self.assertEqual(st, 200, b)
        self.assertEqual(b['appearance']['rev'], 1)
        self.assertEqual(b['appearance']['worn']['neck'], [])
        self.assertEqual(self.self_json()['appearance']['worn']['neck'], [])
        self.assertEqual([e['done'] for e in self.self_json()['appearanceLog']], [['off:choker_plain']])
        # another page wrote first: 409 with what is on file
        st, _, b, _ = s.post('/api/appearance', {'rev': 0, 'state': base})
        self.assertEqual((st, b['error'], b['appearance']['rev']), (409, 'rev', 1))
        # back on
        st, _, b, _ = s.post('/api/appearance', {'rev': 1, 'state': dict(base, rev=1)})
        self.assertEqual((st, b['appearance']['rev'], b['appearance']['worn']['neck']), (200, 2, ['choker_plain']))
        # it stays across a restart
        s.stop()
        s.start()
        self.assertEqual(s.get('/api/self')[2]['appearance']['rev'], 2)

    def test_only_what_has_passed_art_under_it_comes_off(self):
        s = self.srv.start()
        self.setup_done(s)
        base = LOOK_SERVE.look_initial()
        for iid, sd in (('boots_combat', 'R'), ('gloves_fingerless', 'L'), ('tee_erase', None), ('jeans_ripped', None), ('socks_black', None)):
            st, _, b, _ = s.post('/api/appearance', {'rev': 0, 'state': look_off(base, iid, sd)})
            self.assertEqual((st, b.get('error')), (409, 'art'), (iid, sd))
        st, _, b, _ = s.post('/api/appearance', {'rev': 0, 'state': look_off(base, 'gloves_fingerless', 'R')})
        self.assertEqual(st, 200, b)
        self.assertEqual(b['appearance']['worn']['hands'], {'L': ['gloves_fingerless'], 'R': []})
        st, _, b, _ = s.post('/api/appearance', {'rev': 1, 'state': dict(look_off(base, 'p_vamp_R'), rev=1)})
        self.assertEqual(st, 200, b)       # back on with the glove, the stud out
        # something he doesn't have the art of goes on: no
        on = json.loads(json.dumps(base))
        on['worn']['torso'] = ['undershirt_black', 'tee_erase']
        self.assertEqual(s.post('/api/appearance', {'rev': 2, 'state': dict(on, rev=2)})[2]['error'], 'art')

    def test_a_rig_with_no_layers_keeps_everything_on(self):
        with open(os.path.join(self.rigdir, 'rig.json'), 'w', encoding='utf-8') as f:
            json.dump({'subject': 'taylor-him', 'size': [1664, 2496]}, f)
        s = self.srv.start()
        self.setup_done(s)
        base = LOOK_SERVE.look_initial()
        self.assertEqual(s.post('/api/appearance', {'rev': 0, 'state': look_off(base, 'choker_plain')})[2]['error'], 'art')
        self.assertEqual(s.post('/api/appearance', {'rev': 0, 'state': base})[0], 200)

    def test_his_real_set_lets_the_pieces_come_off_and_keeps_the_tee_and_jeans_on(self):
        with open(os.path.join(LIVE, 'rig', 'rig.json'), encoding='utf-8') as f:
            real = json.load(f)
        if not real.get('layers'):
            self.skipTest('no layers in rig/rig.json')
        with open(os.path.join(self.rigdir, 'rig.json'), 'w', encoding='utf-8') as f:
            json.dump({'subject': 'taylor-him', 'size': [1664, 2496], 'layers': real['layers']}, f)
        L = real['layers']
        pieces = [('choker_plain', None), ('gloves_fingerless', 'R'), ('gloves_fingerless', 'L'), ('nails_black', 'R'), ('nails_black', 'L'),
                  ('boots_combat', 'R'), ('boots_combat', 'L'), ('socks_black', 'R'), ('socks_black', 'L'), ('p_septum', None),
                  ('p_brow', None), ('p_vamp_R', None), ('p_vamp_L', None), ('p_helix_L', None), ('p_midhoop_L', None),
                  ('p_lobe_L', None), ('p_rim_R', None), ('p_lobe_R', None), ('p_navel_skull', None)]
        for iid, sd in pieces:
            self.assertTrue(LOOK_SERVE.look_removable(iid, L, sd), (iid, sd))
        for iid in ('tee_erase', 'jeans_ripped', 'undershirt_black', 'briefs_black', 'p_nipple_R', 'p_nipple_L'):
            self.assertFalse(LOOK_SERVE.look_removable(iid, L), iid)
        # the page's rules and these agree on his set
        js = ("Promise.all([import('./js/appearance.js'), import('./js/wardrobe.js')]).then(([A, Wm]) => { const L = %s; const out = [];"
              " for (const id of Object.keys(Wm.WARDROBE.items)) for (const s of [null, 'L', 'R']) out.push([id, s, A.removable(id, L, s), A.wearable(id, L, s)]);"
              " console.log(JSON.stringify(out)); })" % json.dumps(L))
        out = subprocess.run(['node', '-e', js], cwd=LIVE, capture_output=True, text=True, check=True).stdout
        for iid, sd, rm, we in json.loads(out):
            self.assertEqual((LOOK_SERVE.look_removable(iid, L, sd), LOOK_SERVE.look_wearable(iid, L, sd)), (rm, we), (iid, sd))
        s = self.srv.start()
        self.setup_done(s)
        base = LOOK_SERVE.look_initial()
        for iid in ('tee_erase', 'jeans_ripped'):
            st, _, b, _ = s.post('/api/appearance', {'rev': 0, 'state': look_off(base, iid)})
            self.assertEqual((st, b.get('error')), (409, 'art'), iid)
        st_ = base
        for iid, sd in pieces:
            st_ = look_off(st_, iid, sd)
        st, _, b, _ = s.post('/api/appearance', {'rev': 0, 'state': st_})
        self.assertEqual(st, 200, b)
        self.assertEqual(b['appearance']['worn']['nails'], {'L': [], 'R': []})
        self.assertEqual(b['appearance']['worn']['torso'], ['tee_erase'])

    def test_a_look_kept_before_his_polish_had_its_zone_keeps_the_polish_on(self):
        old = LOOK_SERVE.look_initial()
        del old['worn']['nails']
        old['worn']['neck'] = []
        self.assertFalse(LOOK_SERVE.look_valid(old)[0])
        up = LOOK_SERVE.look_clean(old)
        self.assertEqual(up['worn']['nails'], {'L': ['nails_black'], 'R': ['nails_black']})
        self.assertEqual(up['worn']['neck'], [])
        js = ("import('./js/appearance.js').then(A => console.log(JSON.stringify(A.upgrade(%s))))" % json.dumps(old))
        out = subprocess.run(['node', '-e', js], cwd=LIVE, capture_output=True, text=True, check=True).stdout
        self.assertEqual(json.loads(out), up)
        # kept on file that way, it reads back with the polish on
        s = self.srv.start()
        self.setup_done(s)
        sj = self.self_json()
        sj['appearance'] = dict(old, rev=3)
        with open(self.dpath('self.json'), 'w', encoding='utf-8') as f:
            json.dump(sj, f)
        st, _, b, _ = s.post('/api/appearance', {'rev': 3, 'state': dict(up, rev=3)})
        self.assertEqual(st, 200, b)
        self.assertEqual(b['appearance']['rev'], 4)

    def test_shapes_that_are_not_his_are_refused(self):
        s = self.srv.start()
        self.setup_done(s)
        base = LOOK_SERVE.look_initial()
        bad = []
        x = json.loads(json.dumps(base)); x['worn']['neck'] = ['nope']; bad.append(x)
        x = json.loads(json.dumps(base)); x['worn']['feet']['L'] = ['boots_combat', 'socks_black']; bad.append(x)
        x = json.loads(json.dumps(base)); x['worn']['neck'] = ['tee_erase']; bad.append(x)
        x = json.loads(json.dumps(base)); x['opts'] = {'jeans_ripped': {'fly': 'down'}}; bad.append(x)
        x = json.loads(json.dumps(base)); x['doing'] = {'steps': [], 'i': 0}; bad.append(x)
        x = json.loads(json.dumps(base)); x['doing'] = {'act': 'dress', 'steps': [{'op': 'off', 'id': 'boots_combat', 'side': None, 'ms': 1}],
                                                        'i': 0, 'leftMs': 1, 'lastTick': 1, 'tickBy': 't'}; bad.append(x)
        x = json.loads(json.dumps(base)); del x['worn']['navel']; bad.append(x)
        for b in bad:
            st, _, r, _ = s.post('/api/appearance', {'rev': 0, 'state': b})
            self.assertEqual(st, 400, (b, r))
        self.assertEqual(s.post('/api/appearance', {'rev': 0, 'state': base, 'entry': {'end': 'whatever'}})[0], 400)
        self.assertFalse(os.path.exists(self.dpath('self.json')) and self.self_json().get('appearance'))

    def test_somebody_under_18_here_his_usual_stays_on(self):
        s = self.srv.start()
        self.setup_done(s)
        base = LOOK_SERVE.look_initial()
        st, _, b, _ = s.post('/api/appearance', {'rev': 0, 'state': look_off(base, 'gloves_fingerless', 'R')})
        self.assertEqual(st, 200)
        P = s.get('/api/people')[2]
        self.assertEqual(s.post('/api/people', {'rev': P['rev'], 'patch': {'here': dict(P['here'], minor=True)}})[0], 200)
        st, _, b, _ = s.post('/api/appearance', {'rev': 1, 'state': dict(look_off(look_off(base, 'gloves_fingerless', 'R'), 'choker_plain'), rev=1)})
        self.assertEqual((st, b['error']), (409, 'hold'))
        # what goes back on is fine
        st, _, b, _ = s.post('/api/appearance', {'rev': 1, 'state': dict(base, rev=1)})
        self.assertEqual(st, 200, b)

    def test_the_log_is_capped_and_his_words_go_through_the_fixed_line(self):
        s = self.srv.start()
        self.setup_done(s)
        base = LOOK_SERVE.look_initial()
        rev = 0
        for i in range(305):
            st, _, b, _ = s.post('/api/appearance', {'rev': rev, 'state': dict(base, rev=rev), 'entry': self.entry([], 'stopped', 'line %d' % i)})
            self.assertEqual(st, 200, b)
            rev = b['appearance']['rev']
        log = self.self_json()['appearanceLog']
        self.assertEqual((len(log), log[0]['line'], log[-1]['line']), (300, 'line 5', 'line 304'))
        st, _, b, _ = s.post('/api/appearance', {'rev': rev, 'state': dict(base, rev=rev), 'entry': self.entry([], 'stopped', kid_resolve('{M:0} {S:0}'))})
        self.assertEqual((st, b['entry']['line']), (200, ''))
        self.assertEqual(self.self_json()['appearanceLog'][-1]['line'], '')

    def test_forget_all_keeps_what_he_has_on_and_papers_carry_it(self):
        s = self.srv.start()
        self.setup_done(s)
        base = LOOK_SERVE.look_initial()
        off = look_off(base, 'choker_plain')
        off['doing'] = {'act': 'dress', 'line': 'off right glove', 'steps': [{'op': 'off', 'id': 'gloves_fingerless', 'side': 'R', 'ms': 15000}],
                        'i': 0, 'leftMs': 9000, 'startedAt': 1, 'lastTick': 1, 'tickBy': 'tab1', 'done': []}
        st, _, b, _ = s.post('/api/appearance', {'rev': 0, 'state': off, 'entry': self.entry(['off:choker_plain'])})
        self.assertEqual(st, 200, b)
        papers = s.get('/api/papers')[2]
        self.assertEqual(papers['self']['appearance']['worn']['neck'], [])
        self.assertEqual(s.post('/api/forget', {'scope': 'all'})[0], 200)
        me = self.self_json()
        self.assertEqual((me['appearance']['worn']['neck'], me['appearance']['doing'], me['appearanceLog']), ([], None, []))
        # back from his papers: what he had on and what he changed, nothing underway
        st, _, b, _ = s.post('/api/papers/restore', {'bundle': papers})
        self.assertEqual(st, 200, b)
        me = self.self_json()
        self.assertEqual((me['appearance']['worn']['neck'], me['appearance']['doing']), ([], None))
        self.assertEqual([e['done'] for e in me['appearanceLog']], [['off:choker_plain']])
        # papers with a shape that isn't his: his usual
        papers['self']['appearance'] = {'v': 1, 'worn': 'naked'}
        self.assertEqual(s.post('/api/papers/restore', {'bundle': papers})[0], 200)
        self.assertIsNone(self.self_json()['appearance'])

    def test_what_comes_off_goes_back_on_though_a_part_of_it_is_a_slot(self):
        # the choker as his set has it: the band drawn, its shadow a slot
        L = look_layers()
        L['parts']['choker_shadow'] = {'z': 30, 'tiles': [], 'slot': True}
        L['items']['choker_plain']['parts'] = ['choker', 'choker_shadow']
        self.assertTrue(LOOK_SERVE.look_wearable('choker_plain', L))
        L['items']['undershirt_black'] = {'parts': ['torso_u'], 'reveals': ['torso_under']}
        self.assertFalse(LOOK_SERVE.look_wearable('undershirt_black', L), 'every drawn part a slot: no art to wear')
        with open(os.path.join(self.rigdir, 'rig.json'), 'w', encoding='utf-8') as f:
            json.dump({'subject': 'taylor-him', 'size': [1664, 2496], 'layers': L}, f)
        s = self.srv.start()
        self.setup_done(s)
        base = LOOK_SERVE.look_initial()
        st, _, b, _ = s.post('/api/appearance', {'rev': 0, 'state': look_off(base, 'choker_plain')})
        self.assertEqual(st, 200, b)
        st, _, b, _ = s.post('/api/appearance', {'rev': 1, 'state': dict(base, rev=1)})
        self.assertEqual((st, b['appearance']['worn']['neck']), (200, ['choker_plain']), b)
        # the same with somebody under 18 here: going back on is always allowed
        st, _, b, _ = s.post('/api/appearance', {'rev': 2, 'state': dict(look_off(base, 'choker_plain'), rev=2)})
        self.assertEqual(st, 200, b)
        P = s.get('/api/people')[2]
        self.assertEqual(s.post('/api/people', {'rev': P['rev'], 'patch': {'here': dict(P['here'], minor=True)}})[0], 200)
        st, _, b, _ = s.post('/api/appearance', {'rev': 3, 'state': dict(base, rev=3)})
        self.assertEqual(st, 200, b)

    def test_his_real_set_every_piece_off_then_back_on(self):
        with open(os.path.join(LIVE, 'rig', 'rig.json'), encoding='utf-8') as f:
            real = json.load(f)
        if not real.get('layers'):
            self.skipTest('no layers in rig/rig.json')
        L = real['layers']
        with open(os.path.join(self.rigdir, 'rig.json'), 'w', encoding='utf-8') as f:
            json.dump({'subject': 'taylor-him', 'size': [1664, 2496], 'layers': L}, f)
        s = self.srv.start()
        self.setup_done(s)
        base, rev, n = LOOK_SERVE.look_initial(), 0, 0
        for iid, it in LOOK_SERVE.WARDROBE['items'].items():
            for sd in (('L', 'R') if LOOK_SERVE._w_sided(it['zone']) else (None,)):
                if not LOOK_SERVE.look_removable(iid, L, sd):
                    continue
                self.assertTrue(LOOK_SERVE.look_wearable(iid, L, sd), (iid, sd))
                st, _, b, _ = s.post('/api/appearance', {'rev': rev, 'state': dict(look_off(base, iid, sd), rev=rev)})
                self.assertEqual(st, 200, (iid, sd, b))
                rev = b['appearance']['rev']
                st, _, b, _ = s.post('/api/appearance', {'rev': rev, 'state': dict(base, rev=rev)})
                self.assertEqual(st, 200, (iid, sd, b))
                rev = b['appearance']['rev']
                n += 1
        self.assertGreaterEqual(n, 19)

    def test_an_option_the_art_cant_draw_is_refused(self):
        L = look_layers()
        L['items']['jeans_ripped']['opts'] = {'fly': {'shut': [], 'open': ['fly_u']}}
        L['parts']['fly_u'] = {'z': 31, 'tiles': [], 'slot': True}
        with open(os.path.join(self.rigdir, 'rig.json'), 'w', encoding='utf-8') as f:
            json.dump({'subject': 'taylor-him', 'size': [1664, 2496], 'layers': L}, f)
        s = self.srv.start()
        self.setup_done(s)
        base = LOOK_SERVE.look_initial()
        x = json.loads(json.dumps(base))
        x['opts'] = {'jeans_ripped': {'fly': 'open'}}
        st, _, b, _ = s.post('/api/appearance', {'rev': 0, 'state': x})
        self.assertEqual((st, b.get('error')), (409, 'art'), b)
        self.assertEqual(s.post('/api/appearance', {'rev': 0, 'state': base})[0], 200)
        self.assertFalse(LOOK_SERVE.look_opt_ok(L, 'jeans_ripped', 'fly', 'open'))
        self.assertTrue(LOOK_SERVE.look_opt_ok(L, 'jeans_ripped', 'fly', 'shut'))

    def test_papers_restore_keeps_only_what_the_art_can_show(self):
        s = self.srv.start()
        self.setup_done(s)
        base = LOOK_SERVE.look_initial()
        st, _, b, _ = s.post('/api/appearance', {'rev': 0, 'state': look_off(base, 'choker_plain')})
        self.assertEqual(st, 200, b)
        papers = s.get('/api/papers')[2]
        bad = look_off(look_off(base, 'tee_erase'), 'choker_plain')
        bad['opts'] = {'jeans_ripped': {'fly': 'open'}}
        bad['worn']['torso'] = ['undershirt_black']
        bad['rev'] = 0
        papers['self']['appearance'] = bad
        st, _, b, _ = s.post('/api/papers/restore', {'bundle': papers})
        self.assertEqual(st, 200, b)
        me = self.self_json()['appearance']
        self.assertEqual((me['worn']['torso'], me['worn']['neck'], me['opts'], me['doing']),
                         (['tee_erase'], [], {'jeans_ripped': {'fly': 'shut'}}, None))
        self.assertGreater(me['rev'], 1, 'after the rev an open page holds')
        # the page's rule and the server's agree
        js = ("import('./js/appearance.js').then(A => console.log(JSON.stringify(A.normalize(%s, %s).state)))"
              % (json.dumps(bad), json.dumps(look_layers())))
        out = subprocess.run(['node', '-e', js], cwd=LIVE, capture_output=True, text=True, check=True).stdout
        self.assertEqual(json.loads(out), LOOK_SERVE.look_normalize(bad, look_layers()))
        # somebody under 18 here: his usual comes back with the papers
        P = s.get('/api/people')[2]
        self.assertEqual(s.post('/api/people', {'rev': P['rev'], 'patch': {'here': dict(P['here'], minor=True)}})[0], 200)
        papers['self']['appearance'] = look_off(base, 'choker_plain')
        self.assertEqual(s.post('/api/papers/restore', {'bundle': papers})[0], 200)
        self.assertEqual(self.self_json()['appearance']['worn']['neck'], ['choker_plain'])

    def test_forget_all_moves_the_rev_so_a_page_still_holding_the_act_takes_the_servers(self):
        s = self.srv.start()
        self.setup_done(s)
        base = LOOK_SERVE.look_initial()
        x = json.loads(json.dumps(base))
        x['doing'] = {'act': 'dress', 'line': 'off right glove', 'steps': [{'op': 'off', 'id': 'gloves_fingerless', 'side': 'R', 'ms': 15000}],
                      'i': 0, 'leftMs': 9000, 'startedAt': 1, 'lastTick': 1, 'tickBy': 'tab1', 'done': []}
        st, _, b, _ = s.post('/api/appearance', {'rev': 0, 'state': x})
        self.assertEqual(st, 200, b)
        self.assertEqual(s.post('/api/forget', {'scope': 'all'})[0], 200)
        st, _, b, _ = s.post('/api/appearance', {'rev': 1, 'state': dict(x, rev=1)})
        self.assertEqual((st, b.get('error'), b['appearance']['doing'], b['appearance']['rev']), (409, 'rev', None, 2))

    def test_the_rig_folder_flag_never_serves_his_data_or_persona(self):
        with open(os.path.join(self.case, 'hello.json'), 'w', encoding='utf-8') as f:
            json.dump({'ok': True}, f)
        srv = Srv(self.case, rig=self.case)
        self.servers.append(srv)
        s = srv.start()
        self.setup_done(s)
        self.assertEqual(s.get('/rig/hello.json')[0], 200)
        for path in ('/rig/data/self.json', '/rig/data/', '/rig/persona/Taylor_ID.txt', '/rig/%64ata/self.json', '/rig/x/../data/self.json'):
            self.assertEqual(s.get(path)[0], 404, path)

    def test_every_page_hears_a_change(self):
        s = self.srv.start()
        self.setup_done(s)
        c = http.client.HTTPConnection('127.0.0.1', s.port, timeout=5)
        c.request('GET', '/api/stream')
        r = c.getresponse()
        s.post('/api/appearance', {'rev': 0, 'state': look_off(LOOK_SERVE.look_initial(), 'choker_plain'), 'by': 'tab9'})
        t0, ev, got = time.time(), None, None
        while time.time() - t0 < 5 and not got:
            line = r.fp.readline().decode('utf-8').rstrip('\n')
            if line.startswith('event: '):
                ev = line[7:]
            elif line.startswith('data: ') and ev == 'appearance':
                got = json.loads(line[6:])
        c.close()
        self.assertEqual((got['rev'], got['by'], got['state']['worn']['neck']), (1, 'tab9', []))

    def test_the_rig_folder_is_served_at_rig(self):
        os.makedirs(os.path.join(self.rigdir, 'layers'), exist_ok=True)
        with open(os.path.join(self.rigdir, 'layers', 'x.png'), 'wb') as f:
            f.write(b'\x89PNG-test')
        s = self.srv.start()
        st, _, _, raw = s.req('GET', '/rig/layers/x.png')
        self.assertEqual((st, raw), (200, b'\x89PNG-test'))
        self.assertEqual(json.loads(s.req('GET', '/rig/rig.json')[3])['layers']['v'], 1)
        self.assertEqual(s.req('GET', '/rig/../serve.py')[0], 404)


if __name__ == '__main__':
    unittest.main(verbosity=2)
