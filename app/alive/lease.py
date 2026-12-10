"""One mind at a time (A1). The lease says who holds his mind now: the visible page, or the runner (his life with the
app closed). State is in data/mind.json, so a restart never reuses an epoch: every serve.py start bumps it (boot), and
every grant bumps it again. Writes and brain calls carry X-Taylor-Mind: <epoch>; a wrong one gets the `lease` answer
(423 for /api/chat, 409 for writes), never `stale` (that is the stale-tab answer, checked first in serve.py).

on_leave(fn): fn({'id', 'epoch', 'why'}) runs whenever a page stops holding him (a grant to the runner or to another
page, its release, or its lease expiring), after the lease's lock is let go, so a callback may read the lease again."""
import contextlib
import hmac
import os
import secrets
import threading
import time

EXPIRE_MS = 15_000          # a lease with no beat for this long is free
PREEMPT_WAIT_S = 3.0        # a visible page waits this long for the runner's release, then takes him anyway
FROZEN_KEEP = 5

ROUTES = (
    ('GET', '/api/mind/state', 'r_state', {}),
    ('POST', '/api/mind/claim', 'r_claim', {}),
    ('POST', '/api/mind/beat', 'r_beat', {}),
    ('POST', '/api/mind/release', 'r_release', {}),
)


def scrub(api, v, depth=0):
    """The handoff, kid-scrubbed: any string where kid_hit fires is dropped (with its key or list slot)."""
    if depth > 12:
        return None
    if isinstance(v, str):
        return None if api.kid_hit(v) else v
    if isinstance(v, dict):
        out = {}
        for k, x in v.items():
            if isinstance(k, str) and api.kid_hit(k):
                continue
            y = scrub(api, x, depth + 1)
            if isinstance(x, str) and y is None:
                continue
            out[k] = y
        return out
    if isinstance(v, list):
        out = []
        for x in v:
            y = scrub(api, x, depth + 1)
            if isinstance(x, str) and y is None:
                continue
            out.append(y)
        return out
    return v


class Lease:
    def __init__(self, api):
        self.api = api
        self.lock = threading.RLock()
        self.cond = threading.Condition(self.lock)
        self._data = None
        self.m = None
        self.handoff = None
        self.streams = {}
        self._sid = 0
        self.tokens = {}
        self._leave_fns = []
        self._left = []
        self._depth = threading.local()

    # --- who is told when a page lets go of him (hands slice 1: his own phone closes) ------------------------------------
    def on_leave(self, fn):
        if callable(fn) and fn not in self._leave_fns:
            self._leave_fns.append(fn)

    @contextlib.contextmanager
    def _held(self):
        """The lease's lock; the page-left callbacks queued inside run once this thread lets the outermost hold go."""
        d = getattr(self._depth, 'n', 0)
        with self.lock:
            self._depth.n = d + 1
            try:
                yield
            finally:
                self._depth.n = d
        if d == 0:
            self._fire_left()

    def _page_left(self, m, why):
        if m.get('holder') == 'page':
            self._left.append({'id': m.get('id'), 'epoch': m.get('epoch'), 'why': why})

    def _fire_left(self):
        with self.lock:
            left, self._left = self._left, []
        for info in left:
            for fn in list(self._leave_fns):
                try:
                    fn(dict(info))
                except Exception:       # one listener's failure never holds the lease or the others
                    pass

    # --- state ------------------------------------------------------------------------------------------------
    def _path(self):
        return self.api.dp('mind.json')

    def _fresh(self):
        return {'holder': None, 'kind': None, 'id': None, 'epoch': 0, 'beatAt': 0, 'since': 0, 'visible': False,
                'released': False, 'freeAt': self.api.now_ms(), 'runnerRan': False, 'frozen': []}

    def _load(self):
        if self._data == self.api.CFG.data and self.m is not None:
            return self.m
        m = self.api.read_json(self._path())
        f = self._fresh()
        if isinstance(m, dict):
            for k in f:
                if k in m:
                    f[k] = m[k]
            if not isinstance(f['epoch'], int) or isinstance(f['epoch'], bool) or f['epoch'] < 0:
                f['epoch'] = 0
            if not isinstance(f['frozen'], list):
                f['frozen'] = []
        self.m, self._data = f, self.api.CFG.data
        return f

    def _save(self):
        with self.api.LOCK:
            self.api.write_json(self._path(), self.m)

    def state(self):
        """The lease now (a holder whose last beat is over 15 s old has let go)."""
        with self._held():
            m = self._load()
            if m['holder'] and self.api.now_ms() - int(m['beatAt'] or 0) > EXPIRE_MS:
                self._page_left(m, 'expired')
                m['holder'], m['visible'], m['freeAt'] = None, False, self.api.now_ms()
                self._save()
                self.api.broadcast('mind', {'holder': None, 'epoch': m['epoch'], 'why': 'expired'})
            return m

    def boot(self):
        """(review, M3) At every serve.py start, before the first request: a new epoch, nobody holding."""
        with self.lock:
            self._data = None
            m = self._load()
            m.update({'epoch': int(m['epoch']) + 1, 'holder': None, 'kind': None, 'id': None, 'visible': False,
                      'released': False, 'freeAt': self.api.now_ms(), 'beatAt': 0})
            self._save()
            return m['epoch']

    def free_for_ms(self):
        m = self.state()
        return 0 if m['holder'] else max(0, self.api.now_ms() - int(m.get('freeAt') or 0))

    def holder(self):
        return self.state()['holder']

    # --- tokens (new on every boot; written after the bind) -------------------------------------------------------
    def write_tokens(self, port):
        test = os.environ.get('TAYLOR_RUNNER_TOKEN') or ''
        self.tokens = {'runner': test if len(test) >= 16 else secrets.token_hex(24), 'reply': secrets.token_hex(24)}
        for name in ('runner', 'reply'):
            p = self.api.dp(name + '.token')
            fd = os.open(p + '.tmp', os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, 'w') as f:
                f.write(self.tokens[name])
            os.chmod(p + '.tmp', 0o600)
            os.replace(p + '.tmp', p)
        with open(self.api.dp('port'), 'w') as f:
            f.write(str(int(port)))

    def token(self, name):
        t = self.tokens.get(name)
        if not t:
            try:
                with open(self.api.dp(name + '.token'), encoding='utf-8') as f:
                    t = f.read().strip()
            except OSError:
                t = ''
        return t

    def token_ok(self, name, got):
        t = self.token(name)
        return bool(t) and isinstance(got, str) and hmac.compare_digest(t.encode(), got.strip().encode())

    # --- the fence ---------------------------------------------------------------------------------------------
    def answer(self, path):
        m = self.state()
        return (423 if path == '/api/chat' else 409), {'error': 'lease', 'lease': True, 'holder': m['holder']}

    def epoch_of(self, headers):
        v = (headers.get('X-Taylor-Mind') or '').strip()
        if not v:
            return None
        try:
            return int(v)
        except ValueError:
            return -1

    def check(self, headers, path):
        """None when the request may go; else (code, body), the `lease` answer. A request with no epoch goes only while
        nobody holds him (first setup, the owner's own tools); one with an epoch goes only with the current one."""
        e = self.epoch_of(headers)
        m = self.state()
        if e is None:
            return None if m['holder'] is None else self.answer(path)
        if e != m['epoch'] or m.get('released'):
            return self.answer(path)
        return None

    def host_of(self, headers):
        """'runner' when the request's epoch is the runner's lease (the header alone isn't trusted), else 'page'."""
        e = self.epoch_of(headers)
        m = self.state()
        return 'runner' if e is not None and e == m['epoch'] and m.get('kind') == 'runner' else 'page'

    def is_runner(self, headers):
        e = self.epoch_of(headers)
        m = self.state()
        return e is not None and e == m['epoch'] and m.get('kind') == 'runner' and m['holder'] == 'runner'

    # --- in-flight streams (review, M6) -----------------------------------------------------------------------------
    def open_stream(self, headers):
        with self.lock:
            self._sid += 1
            ev = threading.Event()
            self.streams[self._sid] = {'epoch': self.epoch_of(headers), 'cancel': ev}
            return self._sid, ev

    def close_stream(self, sid):
        with self.lock:
            self.streams.pop(sid, None)

    def _cancel_older(self, epoch):
        for s in list(self.streams.values()):
            if s['epoch'] is None or s['epoch'] < epoch:
                s['cancel'].set()

    # --- grant, beat, release ---------------------------------------------------------------------------------
    def _grant(self, kind, rid, visible):
        m = self._load()
        prev_kind = m.get('kind')
        self._page_left(m, 'grant')
        away = bool(kind == 'page' and m.get('runnerRan'))
        now = self.api.now_ms()
        m.update({'holder': kind, 'kind': kind, 'id': rid, 'epoch': int(m['epoch']) + 1, 'beatAt': now, 'since': now,
                  'visible': bool(visible), 'released': False})
        if kind == 'runner':
            m['runnerRan'] = True
        elif kind == 'page':
            m['runnerRan'] = False
        self._save()
        if kind == 'page':
            # (review, S22) the page is open: his shown notification lines start over
            n = getattr(getattr(self.api, 'alive', None), 'notify', None)
            if n is not None and hasattr(n, 'page_open'):
                n.page_open()
        self._cancel_older(m['epoch'])
        ho, self.handoff = self.handoff, None
        self.api.broadcast('mind', {'holder': kind, 'epoch': m['epoch'], 'id': rid})
        self.api.diary({'kind': 'mind', 'holder': kind, 'epoch': m['epoch'], 'from': prev_kind, 'at': now})
        out = {'epoch': m['epoch'], 'handoff': ho, 'away': away, 'frozen': m.get('frozen') or []}
        return 200, out

    def claim(self, kind, rid, visible, token=None):
        if kind not in ('page', 'runner'):
            return 400, {'error': 'kind is page or runner'}
        if kind == 'runner' and not self.token_ok('runner', token):
            return 403, {'error': 'the runner claims with its token'}
        rid = str(rid or '')[:80]
        with self._held():
            m = self.state()
            if m['holder'] is None:
                return self._grant(kind, rid, visible)
            if m['holder'] == kind and m['id'] == rid and not m.get('released'):
                # the same page (or runner) asking again: it still holds him
                m['beatAt'], m['visible'] = self.api.now_ms(), bool(visible) if kind == 'page' else m['visible']
                self._save()
                ho, self.handoff = self.handoff, None
                return 200, {'epoch': m['epoch'], 'handoff': ho, 'away': False, 'same': True,
                             'frozen': m.get('frozen') or []}
            if kind == 'page' and visible:
                # a visible page always wins (review, S5: the last visible page too): ask the holder to let go, wait up
                # to 3 s, then a new epoch whether it did or not (the fence stops one that didn't)
                self.api.broadcast('mind', {'holder': 'page', 'want': True, 'id': rid})
                t_end = time.time() + PREEMPT_WAIT_S
                while time.time() < t_end:
                    if self.state()['holder'] is None:
                        break
                    self.cond.wait(0.05)
                return self._grant(kind, rid, visible)
            return 409, {'error': 'held', 'holder': m['holder']}

    def beat(self, epoch, visible=None):
        with self._held():
            m = self.state()
            if not isinstance(epoch, int) or isinstance(epoch, bool) or epoch != m['epoch'] or m.get('released'):
                return 409, {'error': 'lease', 'lease': True, 'holder': m['holder']}
            if m['holder'] is None:
                # (review, S6) an expired lease with the still-current epoch is re-armed
                m['holder'] = m.get('kind')
            m['beatAt'] = self.api.now_ms()
            if visible is not None and m['holder'] == 'page':
                m['visible'] = bool(visible)
            self._save()
            return 200, {'epoch': m['epoch']}

    def release(self, epoch, handoff=None):
        with self._held():
            m = self.state()
            if not isinstance(epoch, int) or isinstance(epoch, bool) or epoch != m['epoch'] or m.get('released'):
                return 409, {'error': 'lease', 'lease': True, 'holder': m['holder']}
            was = m['holder'] or m.get('kind')
            if m.get('kind') == 'page':
                self._left.append({'id': m.get('id'), 'epoch': m.get('epoch'), 'why': 'release'})
            m.update({'holder': None, 'visible': False, 'released': True, 'freeAt': self.api.now_ms()})
            self._save()
            if isinstance(handoff, dict):
                self.handoff = scrub(self.api, handoff)
            self.cond.notify_all()
        self.api.broadcast('mind', {'holder': None, 'epoch': epoch, 'from': was})
        return 200, {'ok': True}

    # --- the freeze record (review, M21) ------------------------------------------------------------------------
    def note_frozen(self, frm, to):
        with self.lock:
            m = self._load()
            m['frozen'] = (list(m.get('frozen') or []) + [{'from': int(frm), 'to': int(to)}])[-FROZEN_KEEP:]
            self._save()

    def frozen(self):
        return list(self._load().get('frozen') or [])

    # --- routes -------------------------------------------------------------------------------------------------
    def r_state(self, h, q):
        m = self.state()
        return 200, {'holder': m['holder'], 'epoch': m['epoch'], 'since': m['since'], 'visible': m['visible']}

    def r_claim(self, h, obj):
        return self.claim(obj.get('kind'), obj.get('id'), bool(obj.get('visible')), h.headers.get('X-Taylor-Runner'))

    def r_beat(self, h, obj):
        return self.beat(obj.get('epoch'), obj.get('visible') if 'visible' in obj else None)

    def r_release(self, h, obj):
        return self.release(obj.get('epoch'), obj.get('handoff'))


def init(api):
    return Lease(api)
