"""The runner's supervision (A1): one child, ever. `node runner/runner.mjs --port P`, its stdin a pipe (when serve.py
dies, even killed, the runner reads EOF and exits; review M3), its environment built from scratch (review M4: nothing
is copied from os.environ, so a VENICE_API_KEY there never reaches node). It starts when his closed life is on, Node is
20 or later, he isn't paused, the lease has been free 20 s, his identity is accepted and a key is there (review M5).
Crashes restart after 5 s, 30 s, 2 min, 10 min; five in 30 min stop it until the owner taps Restart. A clean exit
within 30 s of its start (verify fix: nothing it needs is ready yet) backs off the same way, without counting as a crash,
unless the app took him back or the owner paused him or turned his closed life off. He doesn't start before setup's done."""
import os
import re
import shutil
import signal
import subprocess
import threading
import time

BACKOFF_S = (5, 30, 120, 600)
QUICK_S = 30            # a runner that leaves sooner than this didn't really run (verify fix)
CRASH_WINDOW_S = 30 * 60
CRASH_STOP = 5
ENV_KEYS = ('PATH', 'HOME', 'PREFIX', 'TMPDIR', 'LANG', 'TZ')
NODE_MIN = 20
STOPPED_NOTE = 'His closed life stopped. Open his Permissions page to restart it.'

ROUTES = (
    ('GET', '/api/runner/state', 'r_state', {}),
    ('POST', '/api/runner/restart', 'r_restart', {}),
)


def _f(name, default):
    try:
        return float(os.environ.get(name) or default)
    except ValueError:
        return default


class Supervisor:
    def __init__(self, api):
        self.api = api
        self.lock = threading.RLock()
        self.proc = None
        self.crashes = []
        self.streak = 0
        self.next_at = 0.0
        self.stopped = False
        self.last_err = ''
        self.node = None            # {'version': 'v22.1.0', 'major': 22} or {'major': 0}
        self.running = False
        self.thread = None
        self.off_since = None
        self.every = max(0.1, _f('TAYLOR_SUPERVISE_S', 5))
        self.free_ms = int(max(0.0, _f('TAYLOR_RUNNER_FREE_S', 20)) * 1000)
        self.scale = max(0.001, _f('TAYLOR_RUNNER_BACKOFF_SCALE', 1))
        self.spawns = 0
        self.spawned_at = 0.0

    # --- node ---------------------------------------------------------------------------------------------------
    def check_node(self, force=False):
        if self.node is not None and not force:
            return self.node
        exe = shutil.which('node')
        info = {'major': 0, 'version': None}
        if exe:
            try:
                r = subprocess.run([exe, '--version'], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                   stderr=subprocess.DEVNULL, timeout=8, env=self.env(token=''))
                v = r.stdout.decode('utf-8', 'replace').strip()
                m = re.match(r'^v?(\d+)\.', v)
                if m:
                    info = {'major': int(m.group(1)), 'version': v}
            except (subprocess.TimeoutExpired, OSError):
                pass
        self.node = info
        return info

    # --- the child's environment (review, M4) -------------------------------------------------------------------------
    def env(self, token=None):
        out = {}
        for k in ENV_KEYS:
            v = os.environ.get(k)
            if v:
                out[k] = v
        out.setdefault('PATH', '/data/data/com.termux/files/usr/bin:/usr/bin:/bin')
        if token is None:
            token = self.api.alive.lease.token('runner')
        if token:
            out['TAYLOR_RUNNER_TOKEN'] = token
            out['TAYLOR_DATA'] = os.path.abspath(self.api.CFG.data)
        return out

    # --- when he may run closed ----------------------------------------------------------------------------------
    def why_not(self):
        """None when every condition holds, else the first one that doesn't (a plain word for the Permissions page)."""
        api = self.api
        h = api.load_house()
        if (h.get('closed') or {}).get('life') != 'on':
            return 'off'
        if (h.get('switches') or {}).get('mind') == 'paused':
            return 'paused'
        if self.check_node()['major'] < NODE_MIN:
            return 'no node'
        if api.identity_state()['status'] != 'ok':
            return 'identity'
        if not api.setup_done():
            return 'setup'
        if not api.venice_key():
            return 'no key'
        if api.alive.lease.free_for_ms() < self.free_ms:
            return 'held'
        return None

    def spawn(self):
        with self.lock:
            if self.proc is not None and self.proc.poll() is None:
                return False
            exe = shutil.which('node')
            if not exe:
                return False
            script = os.path.join(self.api.ROOT, 'runner', 'runner.mjs')
            self.proc = subprocess.Popen([exe, script, '--port', str(int(self.api.CFG.port))], stdin=subprocess.PIPE,
                                         stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, env=self.env(),
                                         cwd=self.api.ROOT, close_fds=True)
            self.spawns += 1
            self.spawned_at = time.time()
            threading.Thread(target=self._read_err, args=(self.proc,), daemon=True).start()
            self.api.diary({'kind': 'runner', 'what': 'start', 'at': self.api.now_ms()})
            return True

    def _read_err(self, p):
        try:
            for line in iter(p.stderr.readline, b''):
                t = line.decode('utf-8', 'replace').strip()
                if t:
                    self.last_err = t[:200]
        except (OSError, ValueError):
            pass

    def _reap(self):
        p = self.proc
        if p is None:
            return
        rc = p.poll()
        if rc is None:
            return
        self.proc = None
        for pipe in (p.stdin, p.stderr):
            try:
                pipe.close()
            except (OSError, AttributeError):
                pass
        now = time.time()
        lived = now - (self.spawned_at or now)
        if lived >= QUICK_S:
            self.streak = 0
        if rc == 0:
            self.api.diary({'kind': 'runner', 'what': 'exit', 'code': 0, 'at': self.api.now_ms()})
            if lived >= QUICK_S or self._handed_off():
                self.streak = 0
                self.next_at = now
                return
            # (verify fix) it left at once on its own: something it needs isn't ready. Back off like a crash (it
            # isn't one: it never counts toward the stop), so it can't start again every tick
            self.next_at = now + BACKOFF_S[min(self.streak, len(BACKOFF_S) - 1)] * self.scale
            self.streak += 1
            return
        self.crashes = [t for t in self.crashes if now - t < CRASH_WINDOW_S] + [now]
        self.next_at = now + BACKOFF_S[min(self.streak, len(BACKOFF_S) - 1)] * self.scale
        self.streak += 1
        self.api.diary({'kind': 'runner', 'what': 'crash', 'code': rc, 'at': self.api.now_ms()})
        if len(self.crashes) >= CRASH_STOP:
            self.stopped = True
            self.api.diary({'kind': 'runner', 'what': 'stopped', 'at': self.api.now_ms()})
            notify = getattr(self.api.alive, 'notify', None)
            if notify:
                notify.house(STOPPED_NOTE)

    def _handed_off(self):
        """A quick clean exit that's no churn: the app took his mind, or the owner paused him or turned it off."""
        try:
            if self.api.alive.lease.holder() == 'page':
                return True
            h = self.api.load_house()
            return (h.get('closed') or {}).get('life') != 'on' or (h.get('switches') or {}).get('mind') == 'paused'
        except Exception:
            return False

    def tick(self):
        with self.lock:
            self._reap()
            why = self.why_not()
            if self.proc is not None:
                # the runner leaves on its own when he's paused or his closed life is off; it gets 10 s, then a stop
                if why in ('off', 'paused'):
                    self.off_since = self.off_since or time.time()
                    if time.time() - self.off_since > 10:
                        self.terminate()
                else:
                    self.off_since = None
                return
            self.off_since = None
            if self.stopped or why is not None or time.time() < self.next_at:
                return
            self.spawn()

    def _loop(self):
        while self.running:
            try:
                self.tick()
            except Exception as e:      # never let the supervisor die
                self.last_err = 'supervisor: %s' % type(e).__name__
            time.sleep(self.every)

    def start(self):
        if os.environ.get('TAYLOR_NO_RUNNER') == '1' or self.thread is not None:
            return
        self.running = True
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()

    def terminate(self):
        """SIGTERM, wait 3 s, then SIGKILL."""
        with self.lock:
            p = self.proc
            if p is None:
                return
            if p.poll() is None:
                try:
                    p.send_signal(signal.SIGTERM)
                    p.wait(3)
                except subprocess.TimeoutExpired:
                    p.kill()
                    try:
                        p.wait(3)
                    except subprocess.TimeoutExpired:
                        pass
                except OSError:
                    pass
            for pipe in (p.stdin, p.stderr):
                try:
                    pipe.close()
                except (OSError, AttributeError):
                    pass
            self.proc = None

    def stop(self):
        self.running = False
        self.terminate()

    def restart(self):
        with self.lock:
            self.stopped, self.crashes, self.streak, self.next_at = False, [], 0, 0.0
            self.check_node(force=True)
        self.api.diary({'kind': 'runner', 'what': 'restart', 'by': 'owner', 'at': self.api.now_ms()})
        return 200, self.view()

    def view(self):
        with self.lock:
            alive = self.proc is not None and self.proc.poll() is None
            why = None if alive else self.why_not()
            state = 'running' if alive else 'stopped' if self.stopped else (why or 'waiting')
            return {'state': state, 'lastErr': self.last_err if self.stopped else '', 'crashes': len(self.crashes),
                    'node': (self.node or {}).get('version')}

    def r_state(self, h, q):
        return 200, self.view()

    def r_restart(self, h, obj):
        return self.restart()


def init(api):
    return Supervisor(api)
