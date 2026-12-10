#!/usr/bin/env python3
"""The owner's pairing (hands/pair.py, H1a): six words from the shipped list, printed only on a terminal and never put
in a file, a response, the diary or the papers; one code, one pairing, gone after 30 minutes or the fifth wrong try;
the cookie's flags and only its hash kept (0600); --pair beside a running server, --unpair forgetting every pairing;
and every pair route refused to a forged Host, Origin or Sec-Fetch-Site. Each server case runs serve.py on its own
port with scratch data under LIVE2/testdata.

    python3 -B tests/unit/hands/test_pair.py
"""
import http.client
import json
import os
import pty
import re
import select
import socket
import stat
import subprocess
import sys
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tests', 'unit', 'life'))
sys.path.insert(0, ROOT)
import test_server as TS  # noqa: E402
from hands import pair as P  # noqa: E402

setUpModule, tearDownModule = TS.setUpModule, TS.tearDownModule
WORDS = P.load_words()
SERVE = os.path.join(ROOT, 'serve.py')


def files_text(root):
    out = []
    for d, _, names in os.walk(root):
        for n in names:
            with open(os.path.join(d, n), 'rb') as f:
                out.append(f.read().decode('utf-8', 'replace'))
    return '\n'.join(out)


def post(port, path, body, headers=None):
    c = http.client.HTTPConnection('127.0.0.1', port, timeout=15)
    h = {'Content-Type': 'application/json'}
    h.update(headers or {})
    c.request('POST', path, body=json.dumps(body), headers=h)
    r = c.getresponse()
    raw = r.read()
    c.close()
    try:
        data = json.loads(raw.decode('utf-8'))
    except ValueError:
        data = raw
    return r.status, r.getheader('Set-Cookie'), data, raw


def get(port, path, cookie=None):
    c = http.client.HTTPConnection('127.0.0.1', port, timeout=15)
    c.request('GET', path, headers={'Cookie': cookie} if cookie else {})
    r = c.getresponse()
    raw = r.read()
    c.close()
    return r.status, json.loads(raw.decode('utf-8')) if raw[:1] in (b'{', b'[') else raw, raw


def raw_http(port, lines):
    s = socket.create_connection(('127.0.0.1', port), timeout=10)
    s.sendall(('\r\n'.join(lines) + '\r\n\r\n').encode())
    buf = b''
    while True:
        b = s.recv(65536)
        if not b:
            break
        buf += b
    s.close()
    return int(buf.split(b' ', 2)[1]), buf


def cli(data, *args, env=None, tty=False):
    """serve.py --pair / --unpair as the owner runs it: on a terminal (tty=True: a pty), or into a pipe."""
    e = dict(os.environ)
    e.pop('TAYLOR_PAIR_CODE', None)
    e.update(env or {})
    cmd = [sys.executable, '-B', SERVE, '--data', data] + list(args)
    if not tty:
        r = subprocess.run(cmd, capture_output=True, text=True, env=e, timeout=30)
        return r.returncode, r.stdout + r.stderr
    master, slave = pty.openpty()
    p = subprocess.Popen(cmd, stdin=slave, stdout=slave, stderr=slave, env=e)
    os.close(slave)
    out = b''
    t0 = time.time()
    while time.time() - t0 < 30:
        r, _, _ = select.select([master], [], [], 0.2)
        if r:
            try:
                b = os.read(master, 65536)
            except OSError:
                break
            if not b:
                break
            out += b
        elif p.poll() is not None:
            break
    p.wait(10)
    os.close(master)
    return p.returncode, out.decode('utf-8', 'replace')


class Words(unittest.TestCase):
    def test_the_list(self):
        self.assertEqual(len(WORDS), 1024)
        self.assertEqual(len(set(WORDS)), 1024)
        for w in WORDS:
            self.assertRegex(w, r'^[a-z]{3,8}$')
        code = P.new_code()
        self.assertEqual(len(code.split()), 6)
        self.assertTrue(all(w in WORDS for w in code.split()))
        self.assertNotEqual(P.new_code(), P.new_code())
        # typed loosely, the same code
        self.assertEqual(P.norm('  Oak, MAPLE-river\tstone  owl  fox '), 'oak maple river stone owl fox')
        self.assertTrue(P.code_ok('a b c d e f'))
        self.assertFalse(P.code_ok('a b c d e'))
        # the cookie parser takes only a 256-bit hex value under its own name
        v = 'ab' * 32
        self.assertEqual(P.cookie_from('x=1; taylor_owner=%s; y=2' % v), v)
        for bad in (None, '', 'taylor_owner=zz', 'taylor_owner=%s0' % v, 'other=%s' % v, 'taylor_owner="\\x"; ;;'):
            self.assertIsNone(P.cookie_from(bad), bad)


class Pairing(TS.Base):
    def start(self, code=None):
        env = {'TAYLOR_PAIR_CODE': code} if code else {}
        self.srv.env_extra.update(env)
        return self.srv.start()

    def test_a_right_code_pairs_once_and_only_its_hash_is_kept(self):
        code = P.new_code()
        s = self.start(code)
        self.assertEqual(get(s.port, '/api/pair')[1], {'paired': False})
        owner = self.dpath('owner')
        self.assertEqual(stat.S_IMODE(os.stat(owner).st_mode), 0o700)
        with open(os.path.join(owner, 'pair_code.json')) as f:
            c = json.load(f)
        self.assertEqual(set(c), {'sha256', 'expires', 'tries'})
        self.assertEqual(c['sha256'], P.sha(code))
        self.assertAlmostEqual(c['expires'], time.time() * 1000 + 30 * 60_000, delta=60_000)
        # typed with capitals and commas, the same code
        st, set_cookie, b, _ = post(s.port, '/api/pair', {'code': code.upper().replace(' ', ', ')})
        self.assertEqual((st, b), (200, {'paired': True}))
        m = re.fullmatch(r'taylor_owner=([0-9a-f]{64}); HttpOnly; SameSite=Strict; Path=/; Max-Age=31536000', set_cookie)
        self.assertTrue(m, set_cookie)
        value = m.group(1)
        pj = os.path.join(owner, 'pair.json')
        self.assertEqual(stat.S_IMODE(os.stat(pj).st_mode), 0o600)
        with open(pj) as f:
            kept = json.load(f)
        self.assertEqual([e['sha256'] for e in kept['pairs']], [P.sha(value)])
        self.assertNotIn(value, json.dumps(kept))
        self.assertFalse(os.path.exists(os.path.join(owner, 'pair_code.json')), 'the code is used up')
        self.assertEqual(get(s.port, '/api/pair', 'taylor_owner=' + value)[1], {'paired': True})
        self.assertEqual(get(s.port, '/api/pair', 'taylor_owner=' + 'cd' * 32)[1], {'paired': False})
        # the same code again: no live code
        st, sc, b, _ = post(s.port, '/api/pair', {'code': code})
        self.assertEqual((st, sc, b), (403, None, {'error': 'pair', 'how': 'run python serve.py --pair in Termux'}))
        # a second pairing (another code from --pair beside the running server) is kept beside the first
        code2 = P.new_code()
        self.assertEqual(cli(s.data, '--pair', env={'TAYLOR_PAIR_CODE': code2})[0], 0)
        st, sc2, _, _ = post(s.port, '/api/pair', {'code': code2})
        self.assertEqual(st, 200)
        v2 = re.search(r'taylor_owner=([0-9a-f]{64})', sc2).group(1)
        for v in (value, v2):
            self.assertEqual(get(s.port, '/api/pair', 'taylor_owner=' + v)[1], {'paired': True})
        # a paired cookie lets a move away from safe through; the same request without it doesn't
        st, _, b, _ = s.req('POST', '/api/house', {'patch': {'switches': {'hands': 'on'}}}, headers={'Cookie': 'taylor_owner=' + v2})
        self.assertEqual(st, 200, b)
        st, _, b, _ = s.req('POST', '/api/house', {'patch': {'switches': {'screen': 'on'}}})
        self.assertEqual((st, b['error']), (403, 'pair'))
        # nothing of either code or cookie anywhere: the data folder, the diary, the server's own output, the papers
        st, _, papers, _ = s.get('/api/papers')
        self.assertEqual(st, 200)
        blob = files_text(s.data) + s.output() + json.dumps(papers) + json.dumps(s.get('/api/boot')[2])
        for secret in (code, code2, value, v2):
            self.assertNotIn(secret, blob)
        d = [x for x in self.jsonl('diary.jsonl') if x.get('kind') == 'pair']
        self.assertEqual([x['paired'] for x in d], [True, False, True])

    def test_five_wrong_codes_throw_it_away(self):
        code = P.new_code()
        s = self.start(code)
        wrong = ' '.join(reversed(code.split())) if len(set(code.split())) > 1 else 'oak oak oak oak oak oak'
        if P.norm(wrong) == P.norm(code):
            wrong = 'zzz ' * 6
        for left in (4, 3, 2, 1):
            st, sc, b, _ = post(s.port, '/api/pair', {'code': wrong})
            self.assertEqual((st, sc, b), (403, None, {'error': 'pair', 'wrong': True, 'left': left}))
        st, sc, b, _ = post(s.port, '/api/pair', {'code': wrong})
        self.assertEqual((st, b), (403, {'error': 'pair', 'how': 'run python serve.py --pair in Termux'}))
        self.assertFalse(os.path.exists(self.dpath('owner', 'pair_code.json')))
        # the right words now do nothing: a new code is needed
        st, sc, b, _ = post(s.port, '/api/pair', {'code': code})
        self.assertEqual((st, sc, b.get('how')), (403, None, 'run python serve.py --pair in Termux'))
        for bad in ({}, {'code': 5}, {'code': 'x' * 401}):
            self.assertEqual(post(s.port, '/api/pair', bad)[0], 400, bad)
        self.assertFalse(os.path.exists(self.dpath('owner', 'pair.json')))

    def test_a_code_runs_out_after_thirty_minutes(self):
        s = self.start()
        code = P.new_code()
        P.write_code(self.dpath('owner'), code, int(time.time() * 1000) - 31 * 60_000)
        st, sc, b, _ = post(s.port, '/api/pair', {'code': code})
        self.assertEqual((st, b.get('how')), (403, 'run python serve.py --pair in Termux'))
        self.assertFalse(os.path.exists(self.dpath('owner', 'pair_code.json')))

    def test_unpair_forgets_every_pairing(self):
        s = self.start()
        cookie = s.pair()
        self.assertTrue(get(s.port, '/api/pair', cookie)[1]['paired'])
        rc, out = cli(s.data, '--unpair')
        self.assertEqual(rc, 0, out)
        self.assertIn('Every paired page is forgotten', out)
        self.assertEqual(get(s.port, '/api/pair', cookie)[1], {'paired': False})
        st, _, b, _ = s.post('/api/house', {'patch': {'switches': {'hands': 'on'}}})
        self.assertEqual((st, b['error']), (403, 'pair'))
        self.assertFalse(os.path.exists(self.dpath('owner', 'pair.json')))

    def test_every_pair_route_refuses_a_foreign_request(self):
        s = self.start()
        cookie = s.pair()
        body = json.dumps({'code': P.new_code()})
        for extra in (['Host: evil.example'], ['Host: 127.0.0.1:%d' % s.port, 'Origin: http://evil.example'],
                      ['Host: 127.0.0.1:%d' % s.port, 'Origin: null'],
                      ['Host: 127.0.0.1:%d' % s.port, 'Sec-Fetch-Site: cross-site'],
                      ['Host: 127.0.0.1:%d' % s.port, 'Sec-Fetch-Site: same-site']):
            st, raw = raw_http(s.port, ['GET /api/pair HTTP/1.0'] + extra + ['Cookie: ' + cookie])
            self.assertEqual(st, 403, extra)
            self.assertNotIn(b'paired', raw)
            st, raw = raw_http(s.port, ['POST /api/pair HTTP/1.0'] + extra + ['Content-Type: application/json',
                                                                              'Content-Length: %d' % len(body)])
            self.assertEqual(st, 403, extra)
            self.assertNotIn(b'Set-Cookie', raw)
            # the owner's cookie from a foreign page loosens nothing
            hb = json.dumps({'patch': {'switches': {'hands': 'on'}}})
            st, raw = raw_http(s.port, ['POST /api/house HTTP/1.0'] + extra + ['Cookie: ' + cookie, 'Content-Type: application/json',
                                                                               'Content-Length: %d' % len(hb)])
            self.assertEqual(st, 403, extra)
        self.assertEqual(s.get('/api/house')[2]['switches']['hands'], 'off')
        # the pairing's files are never served
        for p in ('/data/owner/pair.json', '/data/owner/pair_code.json', '/hands/pairwords.txt', '/hands/pair.py'):
            self.assertEqual(s.get(p)[0], 404, p)

    def test_the_code_is_printed_only_on_a_terminal(self):
        data = self.dpath()
        # into a pipe (boot.log): no code at all, and a line saying where to run it
        rc, out = cli(data, '--pair')
        self.assertEqual(rc, 1)
        self.assertIn('Termux window', out)
        self.assertFalse(os.path.exists(os.path.join(data, 'owner', 'pair_code.json')))
        # on a terminal: six words, and they are the live code
        rc, out = cli(data, '--pair', tty=True)
        self.assertEqual(rc, 0, out)
        found = re.search(r'\n {4}([a-z]+(?: [a-z]+){5})\s', out)
        self.assertTrue(found, out)
        code = found.group(1)
        self.assertTrue(all(w in WORDS for w in code.split()))
        with open(os.path.join(data, 'owner', 'pair_code.json')) as f:
            self.assertEqual(json.load(f)['sha256'], P.sha(code))
        # the server's start with nothing paired and its output going to boot.log: nothing printed, no code written
        os.remove(os.path.join(data, 'owner', 'pair_code.json'))
        boot = os.path.join(data, 'boot.log')
        e = dict(os.environ, VENICE_API_KEY=TS.FAKE_KEY)
        e.pop('TAYLOR_PAIR_CODE', None)
        with open(boot, 'ab') as log:
            p = subprocess.Popen([sys.executable, '-B', SERVE, '--port', str(TS.free_port()), '--data', data,
                                  '--persona', self.ppath('Taylor_ID.txt')], stdout=log, stderr=subprocess.STDOUT, env=e)
        try:
            t0 = time.time()
            while time.time() - t0 < 15:
                with open(boot, encoding='utf-8', errors='replace') as f:
                    if 'Taylor is at' in f.read():
                        break
                time.sleep(0.1)
        finally:
            p.terminate()
            p.wait(10)
        with open(boot, encoding='utf-8', errors='replace') as f:
            text = f.read()
        self.assertIn('Taylor is at', text)
        self.assertFalse(os.path.exists(os.path.join(data, 'owner', 'pair_code.json')))
        self.assertNotIn(code, text)
        self.assertFalse(re.search(r'\n {4}[a-z]+(?: [a-z]+){5}\n', text), 'no six words in boot.log')
        # on a terminal with nothing paired, the server's start prints a code (and it works)
        port = TS.free_port()
        master, slave = pty.openpty()
        p = subprocess.Popen([sys.executable, '-B', SERVE, '--port', str(port), '--data', data,
                              '--persona', self.ppath('Taylor_ID.txt')], stdin=slave, stdout=slave, stderr=slave, env=e)
        os.close(slave)
        out = b''
        try:
            t0 = time.time()
            while time.time() - t0 < 20 and b'Taylor is at' not in out:
                r, _, _ = select.select([master], [], [], 0.2)
                if r:
                    out += os.read(master, 65536)
            text = out.decode('utf-8', 'replace')
            found = re.search(r'\n {4}([a-z]+(?: [a-z]+){5})\s', text)
            self.assertTrue(found, text)
            st, sc, b, _ = post(port, '/api/pair', {'code': found.group(1)})
            self.assertEqual((st, b), (200, {'paired': True}))
        finally:
            p.terminate()
            p.wait(10)
            os.close(master)
        # the test knob: six words or nothing
        rc, out = cli(data, '--pair', env={'TAYLOR_PAIR_CODE': 'only three words'})
        self.assertEqual(rc, 1)
        self.assertNotIn('only three words', out)


if __name__ == '__main__':
    unittest.main()
