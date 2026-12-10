"""The owner's pairing: the page they use becomes the owner's page by typing six words once.

How it goes:
- In the Termux window, `python serve.py --pair` writes a new code to data/owner/pair_code.json (only its sha256, when
  it runs out (30 minutes) and how many wrong tries it had) and prints the six words on that terminal. The server does
  the same at start when nothing is paired yet, and only when its output is a terminal: boot and the watchdog send it
  to data/boot.log, and a code never goes into a file, a response, a log or the papers.
- The page posts the words to /api/pair. The right words set the owner's cookie (taylor_owner, 256 random bits,
  HttpOnly, SameSite=Strict, a year) and use the code up; only the cookie's sha256 is kept, in data/owner/pair.json
  (0600; several pairings allowed). A wrong code counts a try; the fifth throws the code away.
- owner_ok(handler) is this phone's own page (serve.py's local check) carrying a cookie on that list.
- `python serve.py --unpair` forgets every pairing.

The files are read fresh on every call (pair.json through a cache keyed on its mtime), so the server and a --pair or
--unpair run beside it never disagree. --pair and --unpair hold data/owner/.lock while they write.

Test knob: TAYLOR_PAIR_CODE (six words) is written as the live code at the server's start and by --pair, and nothing
is printed."""
import contextlib
import fcntl
import hashlib
import hmac
import json
import os
import re
import secrets
from http.cookies import CookieError, SimpleCookie

ROUTES = (('GET', '/api/pair', 'get', {}), ('POST', '/api/pair', 'post', {}))

WORDS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pairwords.txt')
N_WORDS = 6
CODE_TTL_MS = 30 * 60_000
MAX_TRIES = 5
COOKIE = 'taylor_owner'
COOKIE_MAX_AGE = 31536000
HOW = 'run python serve.py --pair in Termux'
CODE_FILE = 'pair_code.json'
PAIRS_FILE = 'pair.json'
MAX_PAIRS = 50


# --- the words and the code ----------------------------------------------------------------------------------------

def load_words(path=WORDS_FILE):
    with open(path, encoding='utf-8') as f:
        return [w.strip() for w in f if w.strip()]


def new_code(words=None):
    words = words or load_words()
    return ' '.join(secrets.choice(words) for _ in range(N_WORDS))


def norm(text):
    """The words as typed, folded: lower case, any spaces or punctuation between them."""
    return ' '.join(re.findall(r'[a-z]+', str(text or '').lower()))


def code_ok(text):
    return len(norm(text).split()) == N_WORDS


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def cookie_header(value):
    return '%s=%s; HttpOnly; SameSite=Strict; Path=/; Max-Age=%d' % (COOKIE, value, COOKIE_MAX_AGE)


def cookie_from(header):
    """The owner cookie's value from a Cookie header, or None."""
    if not header:
        return None
    try:
        c = SimpleCookie()
        c.load(header)
    except CookieError:
        return None
    m = c.get(COOKIE)
    v = m.value if m is not None else ''
    return v if re.fullmatch(r'[0-9a-f]{64}', v or '') else None


# --- the files (data/owner/) ---------------------------------------------------------------------------------------

def _write_private(path, obj):
    d = os.path.dirname(path)
    os.makedirs(d, mode=0o700, exist_ok=True)
    tmp = '%s.%d.tmp' % (path, os.getpid())
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        json.dump(obj, f)
    os.chmod(tmp, 0o600)
    os.replace(tmp, path)


def _read(path):
    try:
        with open(path, encoding='utf-8') as f:
            v = json.load(f)
        return v if isinstance(v, dict) else None
    except (OSError, ValueError):
        return None


def _remove(path):
    try:
        os.remove(path)
    except FileNotFoundError:
        pass


@contextlib.contextmanager
def locked(owner_dir):
    """data/owner/.lock, held while --pair, --unpair or a post to /api/pair reads and writes these files."""
    os.makedirs(owner_dir, mode=0o700, exist_ok=True)
    fd = os.open(os.path.join(owner_dir, '.lock'), os.O_RDWR | os.O_CREAT, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        try:
            fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)


def write_code(owner_dir, code, now_ms):
    """A new live code (the old one, if any, is gone)."""
    with locked(owner_dir):
        _write_private(os.path.join(owner_dir, CODE_FILE),
                       {'sha256': sha(norm(code)), 'expires': int(now_ms) + CODE_TTL_MS, 'tries': 0})


def pairings(owner_dir):
    """The kept cookie hashes."""
    p = _read(os.path.join(owner_dir, PAIRS_FILE)) or {}
    out = []
    for e in p.get('pairs') or []:
        if isinstance(e, dict) and isinstance(e.get('sha256'), str) and re.fullmatch(r'[0-9a-f]{64}', e['sha256']):
            out.append(e)
    return out


def unpair(owner_dir):
    """Forget every pairing (and any live code)."""
    with locked(owner_dir):
        _remove(os.path.join(owner_dir, PAIRS_FILE))
        _remove(os.path.join(owner_dir, CODE_FILE))


def try_code(owner_dir, text, now_ms):
    """A code typed on a page. Returns ('ok', cookie value), ('wrong', tries left) or ('none', 0) when there is no
    live code (none written, run out, or thrown away after the fifth wrong try)."""
    path = os.path.join(owner_dir, CODE_FILE)
    with locked(owner_dir):
        c = _read(path)
        if (not c or not isinstance(c.get('sha256'), str) or not isinstance(c.get('expires'), (int, float))
                or c['expires'] <= now_ms or not isinstance(c.get('tries'), int) or c['tries'] >= MAX_TRIES):
            _remove(path)
            return 'none', 0
        if not hmac.compare_digest(sha(norm(text)), c['sha256']):
            c['tries'] += 1
            if c['tries'] >= MAX_TRIES:
                _remove(path)
                return 'none', 0
            _write_private(path, c)
            return 'wrong', MAX_TRIES - c['tries']
        _remove(path)               # one code, one pairing
        value = secrets.token_hex(32)
        pairs = pairings(owner_dir)
        pairs.append({'sha256': sha(value), 'at': int(now_ms)})
        _write_private(os.path.join(owner_dir, PAIRS_FILE), {'pairs': pairs[-MAX_PAIRS:]})
        return 'ok', value


def cli_pair(owner_dir, now_ms, out, tty, code=None):
    """python serve.py --pair. code: the test knob's words (nothing is printed then). Returns the exit status."""
    if code is not None:
        if not code_ok(code):
            out.write('TAYLOR_PAIR_CODE must be six words.\n')
            return 1
        write_code(owner_dir, code, now_ms)
        out.write('A pairing code is ready.\n')
        return 0
    if not tty:
        out.write('The code shows only in the Termux window: run python serve.py --pair there.\n')
        return 1
    code = new_code()
    write_code(owner_dir, code, now_ms)
    out.write('\nPair this page: in the app, Settings, His hands, Pair this page, type these six words '
              '(good for 30 minutes, once):\n\n    %s\n\n' % code)
    out.flush()
    return 0


def cli_unpair(owner_dir, out):
    unpair(owner_dir)
    out.write('Every paired page is forgotten. Run python serve.py --pair to pair one again.\n')
    return 0


# --- the house object ----------------------------------------------------------------------------------------------

class Pair:
    """ctx: dp(*parts) (the data folder), now_ms(), diary(obj), broadcast(event, data). Read lazily."""

    def __init__(self, ctx):
        self.ctx = ctx
        self._cache = (None, frozenset())

    def owner_dir(self):
        return self.ctx.dp('owner')

    def _hashes(self):
        p = os.path.join(self.owner_dir(), PAIRS_FILE)
        try:
            st = os.stat(p)
            key = (st.st_mtime_ns, st.st_size, st.st_ino)
        except OSError:
            return frozenset()
        if self._cache[0] != key:
            self._cache = (key, frozenset(e['sha256'] for e in pairings(self.owner_dir())))
        return self._cache[1]

    def paired_any(self):
        return bool(self._hashes())

    def cookie_ok(self, handler):
        v = cookie_from(handler.headers.get('Cookie'))
        return bool(v) and sha(v) in self._hashes()

    def owner_ok(self, handler):
        """This phone's own page, paired: serve.py's local check and a kept cookie."""
        return bool(handler._local_only()) and self.cookie_ok(handler)

    # routes: fn(handler, arg) -> (code, obj[, headers])
    def get(self, h, q):
        return 200, {'paired': self.owner_ok(h)}

    def post(self, h, obj):
        text = obj.get('code') if isinstance(obj, dict) else None
        if not isinstance(text, str) or len(text) > 400:
            return 400, {'error': 'code: six words'}
        res, n = try_code(self.owner_dir(), text, self.ctx.now_ms())
        if res == 'ok':
            self._cache = (None, frozenset())
            self.ctx.diary({'kind': 'pair', 'paired': True, 'at': self.ctx.now_ms()})
            self.ctx.broadcast('pair', {'paired': True})
            return 200, {'paired': True}, {'Set-Cookie': cookie_header(n)}
        if res == 'wrong':
            self.ctx.diary({'kind': 'pair', 'paired': False, 'wrong': True, 'at': self.ctx.now_ms()})
            return 403, {'error': 'pair', 'wrong': True, 'left': n}
        self.ctx.diary({'kind': 'pair', 'paired': False, 'at': self.ctx.now_ms()})
        return 403, {'error': 'pair', 'how': HOW}


def init(ctx):
    return Pair(ctx)
