"""The shared kit for tests/unit/alive (A8): serve.py loaded in this process (so the clock, the brain's answers and the
broadcasts can be stood in for), the stub Termux:API commands first on PATH with their own calls.jsonl per case, a mock
brain on this machine, and the lease helpers. Nothing reaches a phone, Venice or the network; the key is a fake one.

Every case's scratch folder sits under LIVE2/testdata (test_server.py's RUN folder, removed after a green run)."""
import http.client
import http.server
import json
import os
import socketserver
import sys
import threading
import time
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'life'))
import test_server as TS  # noqa: E402

LIVE = TS.LIVE
STUBS = os.path.join(LIVE, 'tests', 'stubs', 'bin')
TOKEN = 'runner-test-token-0123456789abcdef'


def setUpModule():
    TS.setUpModule()


def tearDownModule():
    TS.tearDownModule()


def stubs_on_path(env=None):
    env = os.environ if env is None else env
    p = env.get('PATH', '')
    if STUBS not in p.split(os.pathsep):
        env['PATH'] = STUBS + os.pathsep + p
    return env


def local_ms(hh, mm, day_offset=0):
    """Today (in this process's zone) at hh:mm, as epoch ms."""
    d = datetime.now().replace(hour=hh, minute=mm, second=0, microsecond=0)
    return int(d.timestamp() * 1000) + day_offset * 86_400_000


class MockBrain:
    """A brain on 127.0.0.1: answers /chat/completions (streamed or not) and /audio/speech, and keeps every request."""

    def __init__(self):
        self.reqs = []
        self.reply = 'fine.'
        self.usage = {'prompt_tokens': 1000, 'completion_tokens': 50}
        self.chunks = None          # a list of content pieces for a stream
        self.delay = 0.0            # seconds between stream chunks
        self.extra = {}             # more fields on a non-streamed answer
        me = self

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_POST(self):
                n = int(self.headers.get('Content-Length') or 0)
                raw = self.rfile.read(n) if n else b''
                try:
                    body = json.loads(raw.decode('utf-8'))
                except ValueError:
                    body = None
                me.reqs.append({'path': self.path, 'headers': dict(self.headers), 'body': body, 'at': time.time()})
                if self.path.endswith('/audio/speech'):
                    data = b'ID3fake-mp3'
                    self.send_response(200)
                    self.send_header('Content-Type', 'audio/mpeg')
                    self.send_header('Content-Length', str(len(data)))
                    self.end_headers()
                    self.wfile.write(data)
                    return
                if isinstance(body, dict) and body.get('stream'):
                    self.send_response(200)
                    self.send_header('Content-Type', 'text/event-stream')
                    self.end_headers()
                    try:
                        for piece in (me.chunks or [me.reply]):
                            ev = {'choices': [{'delta': {'content': piece}}]}
                            self.wfile.write(b'data: ' + json.dumps(ev).encode() + b'\n\n')
                            self.wfile.flush()
                            if me.delay:
                                time.sleep(me.delay)
                        so = body.get('stream_options') or {}
                        if so.get('include_usage'):
                            self.wfile.write(b'data: ' + json.dumps({'choices': [], 'usage': me.usage}).encode() + b'\n\n')
                        self.wfile.write(b'data: [DONE]\n\n')
                        self.wfile.flush()
                    except (BrokenPipeError, ConnectionResetError):
                        pass
                    return
                out = {'choices': [{'message': {'content': me.reply}}], 'usage': me.usage, **me.extra}
                data = json.dumps(out).encode()
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(data)))
                self.end_headers()
                self.wfile.write(data)

        class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
            daemon_threads = True
            allow_reuse_address = True

        self.httpd = S(('127.0.0.1', 0), H)
        self.url = 'http://127.0.0.1:%d' % self.httpd.server_address[1]
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()


class AliveCase(TS.KidBase):
    """serve.py in this process, with the stubs first on PATH and their own calls.jsonl for this case."""

    def setUp(self):
        super().setUp()
        self.stub = os.path.join(self.case, 'stub')
        os.makedirs(self.stub, exist_ok=True)
        self._env = {k: os.environ.get(k) for k in ('PATH', 'TAYLOR_STUB_DIR', 'VENICE_API_KEY', 'TAYLOR_TORCH_S',
                                                     'TAYLOR_PROBE_TIMEOUT_S', 'TAYLOR_MIC_WAIT_S')}
        stubs_on_path()
        os.environ['TAYLOR_STUB_DIR'] = self.stub
        os.environ['VENICE_API_KEY'] = TS.FAKE_KEY
        self.mod = TS.load_serve('taylor_serve_alive_%s' % self.id().rsplit('.', 1)[1])
        self.A = self.mod.ALIVE
        self.bc = []
        orig = self.mod.broadcast

        def bc(event, data):
            self.bc.append((event, json.loads(json.dumps(data))))
            orig(event, data)
        self.mod.broadcast = bc
        self.A.api.broadcast = bc
        hands = getattr(self.mod, 'HANDS', None)      # (hands slice 1) its ctx is late-bound too, once it is mounted
        if hands is not None and getattr(hands, 'ctx', None) is not None:
            hands.ctx.broadcast = bc
        self.srv = TS.InProc(self.case, self.mod)
        self.servers = [self.srv]
        self.brain = None

    def tearDown(self):
        try:
            self.A.stop()
        except Exception:
            pass
        if self.brain:
            self.brain.close()
        for k, v in self._env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        super().tearDown()

    # --- the server ----------------------------------------------------------------------------------------------
    def start(self, house=None, setup=True, brain=False):
        s = self.srv.start()
        self.mod.CFG.now_offset = 0
        if brain:
            self.brain = MockBrain()
            self.mod.CFG.venice = self.brain.url
        self.A.lease.boot()
        os.environ['TAYLOR_RUNNER_TOKEN'] = TOKEN
        try:
            self.A.lease.write_tokens(s.port)
        finally:
            os.environ.pop('TAYLOR_RUNNER_TOKEN', None)
        if setup:
            self.setup_done(s)
        if house:
            self.house(house)
        return s

    def house(self, patch, confirm='safety', owner=True):
        """The owner's change, as from their paired page with the plain confirm (owner=False: an unpaired page)."""
        return self.mod.set_house(patch, confirm=confirm, owner=owner)

    def at(self, ms):
        """The fake clock: serve.py's now is ms from here on."""
        self.mod.CFG.now_offset = int(ms) - int(time.time() * 1000)

    def advance(self, ms):
        self.mod.CFG.now_offset += int(ms)

    # --- the lease -----------------------------------------------------------------------------------------------
    def claim(self, kind='runner', visible=False, rid=None):
        st, b = self.A.lease.claim(kind, rid or kind + '-1', visible, TOKEN if kind == 'runner' else None)
        self.assertEqual(st, 200, b)
        return b['epoch']

    def hdr(self, epoch, **more):
        h = {'X-Taylor-Mind': str(epoch)}
        h.update(more)
        return h

    def post(self, path, body, epoch=None, headers=None):
        h = dict(headers or {})
        if epoch is not None:
            h['X-Taylor-Mind'] = str(epoch)
        return self.srv.req('POST', path, body, headers=h)

    # --- the stubs -----------------------------------------------------------------------------------------------
    def calls(self, cmd=None):
        p = os.path.join(self.stub, 'calls.jsonl')
        if not os.path.exists(p):
            return []
        with open(p, encoding='utf-8') as f:
            out = [json.loads(x) for x in f if x.strip()]
        return [c for c in out if cmd is None or c['cmd'] == cmd]

    def answer(self, cmd, ans):
        with open(os.path.join(self.stub, cmd + '.json'), 'w', encoding='utf-8') as f:
            json.dump(ans, f)

    def phone_events(self):
        return [d for e, d in self.bc if e == 'phone']

    def diary(self, kind=None):
        return [e for e in self.jsonl('diary.jsonl') if kind is None or e.get('kind') == kind]

    def minor_here(self):
        try:
            return bool((self.people().get('here') or {}).get('minor'))
        except FileNotFoundError:
            return False


def raw_post(port, path, body, headers, timeout=30):
    c = http.client.HTTPConnection('127.0.0.1', port, timeout=timeout)
    data = json.dumps(body).encode()
    h = {'Content-Type': 'application/json', 'Content-Length': str(len(data))}
    h.update(headers)
    c.request('POST', path, body=data, headers=h)
    return c, c.getresponse()
