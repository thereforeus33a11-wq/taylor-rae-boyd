"""His age and his aging record, on the server (AGING_SPEC section 3; review fixes 1, 2, 6, 7, 10; lead decisions 3, 5).

The Python copy of js/aging/agemath.js (the calendar, P, N, A0, the birthday rule, the curves, the clock step) and
js/aging/ledger.js (the hash chain, checkpoint fold, verify, the bounds and the merge, one request's flow), for serve.py
(AG4). Pure: no file, no clock and no randomness of its own; times are ms since 1970 UTC. The same inputs give the same
numbers and the same hashes as the JS (tests/unit/aging/test_aging.py checks it).
"""
import hashlib
import json
from decimal import Decimal
import math
import os
import re
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

DAY_MS = 86400000
HOUR_MS = 3600000
YEAR_MS = 365.2425 * DAY_MS
TEXAS_ZONE = 'America/Chicago'
TX = ZoneInfo(TEXAS_ZONE)
UTC = timezone.utc
EPOCH = datetime(1970, 1, 1, tzinfo=UTC)
# the earliest day 0 his code could have stamped (the day-0 design is dated 8 Dec 2026; a week of margin before it)
AGING_EPOCH = '2026-12-01T00:00:00.000Z'
A0_DAY0 = 22
A0_LIMIT = 23
CLOCK_SLACK_MS = DAY_MS
PMAX_SLACK_MS = 120000          # the Date header's whole seconds and network delay
CORRECT_WINDOW_MS = DAY_MS
CHAIN_CAP = 2000
CHAIN_KEEP = 1000
KINDS = ('tick', 'birthday', 'milestone', 'clock_back', 'clock_ahead', 'restore', 'repair', 'checkpoint')
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
          'November', 'December']
AU_KEY = re.compile(r'^AU\d+(?:_[LR])?$')
ISO_RE = re.compile(r'^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(\.\d{1,3})?(?:Z|[+-](\d{2}):(\d{2}))$')
# the last instant any time here may be (the end of year 9999: both languages write it the same way)
MAX_MS = 253402300799999
# the longest a run may go on from one Date header (the server's own running time since it): longer is not believed
MAX_SINCE_MS = math.floor(10 * YEAR_MS)
CURVES_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'js', 'aging', 'curves.json')
INF = float('inf')


def fin(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def is_int(x):
    return (isinstance(x, int) and not isinstance(x, bool)) or (isinstance(x, float) and math.isfinite(x) and x.is_integer())


def to_ms(v):
    """an ISO time (or a number of ms) -> ms, else None. Only real calendar dates (the same checks as agemath.js
    toMs) and only 1970..9999."""
    if fin(v):
        return v if 0 <= v <= MAX_MS else None
    if not isinstance(v, str):
        return None
    m = ISO_RE.match(v)
    if not m:
        return None
    y, mo, d, h, mi, sec = (int(x) for x in m.groups()[:6])
    if y < 1 or mo < 1 or mo > 12 or d < 1 or d > days_in_month(y, mo) or h > 23 or mi > 59 or sec > 59:
        return None
    if m.group(8) is not None and (int(m.group(8)) > 23 or int(m.group(9)) > 59):
        return None
    try:
        dt = datetime.fromisoformat(v.replace('Z', '+00:00'))
    except ValueError:
        return None
    ms = (dt - EPOCH) // timedelta(milliseconds=1)
    return ms if 0 <= ms <= MAX_MS else None


def iso_of(ms):
    d = EPOCH + timedelta(milliseconds=int(ms))
    return '%04d-%02d-%02dT%02d:%02d:%02d.%03dZ' % (d.year, d.month, d.day, d.hour, d.minute, d.second,
                                                   d.microsecond // 1000)


AGING_EPOCH_MS = (datetime.fromisoformat(AGING_EPOCH.replace('Z', '+00:00')) - EPOCH) // timedelta(milliseconds=1)


def load_curves(path=CURVES_PATH):
    with open(path, 'rb') as f:
        b = f.read()
    return json.loads(b.decode('utf-8')), hashlib.sha256(b).hexdigest()


# --- the Texas calendar ---------------------------------------------------------------------------------------------

def texas_date(ms):
    d = (EPOCH + timedelta(milliseconds=math.floor(ms))).astimezone(TX)
    return (d.year, d.month, d.day)


def texas_midnight_ms(y, m, d):
    return (datetime(y, m, d, tzinfo=TX) - EPOCH) // timedelta(milliseconds=1)


def is_leap(y):
    return (y % 4 == 0 and y % 100 != 0) or y % 400 == 0


def days_in_month(y, m):
    return [31, 29 if is_leap(y) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1]


def _key(y, m, d):
    return y * 10000 + m * 100 + d


def kept_on(y, month, day, feb29='feb28'):
    """the date a month/day is kept on in year y: Feb 29 falls on Feb 28 in other years (or Mar 1 if the owner says)"""
    if month == 2 and day == 29 and not is_leap(y):
        return (y, 3, 1) if feb29 == 'mar1' else (y, 2, 28)
    return (y, month, day)


def birthday_valid(b):
    if not isinstance(b, dict):
        return False
    month, day = b.get('month'), b.get('day')
    if not is_int(month) or not is_int(day):
        return False
    month, day = int(month), int(day)
    if month < 1 or month > 12:
        return False
    return 1 <= day <= days_in_month(2000, month)


def birth_anchor(born_ms, birthday):
    y0, m0, d0 = texas_date(born_ms)
    given = birthday_valid(birthday)
    month = int(birthday['month']) if given else m0
    day = int(birthday['day']) if given else d0
    feb29 = 'mar1' if given and birthday.get('feb29') == 'mar1' else 'feb28'
    k = kept_on(y0, month, day, feb29)
    birth_year = y0 - A0_DAY0 if _key(*k) <= _key(y0, m0, d0) else y0 - A0_DAY0 - 1
    return {'month': month, 'day': day, 'feb29': feb29, 'given': given, 'birthYear': birth_year}


def stated_age(now_ms, born_ms, birthday):
    """N: whole years since his birth date, on the Texas calendar"""
    a = birth_anchor(born_ms, birthday)
    t = texas_date(now_ms)
    k = kept_on(t[0], a['month'], a['day'], a['feb29'])
    return t[0] - a['birthYear'] - (1 if _key(*t) < _key(*k) else 0)


def last_birthday(now_ms, born_ms, birthday):
    a = birth_anchor(born_ms, birthday)
    t = texas_date(now_ms)
    k = kept_on(t[0], a['month'], a['day'], a['feb29'])
    return k if _key(*t) >= _key(*k) else kept_on(t[0] - 1, a['month'], a['day'], a['feb29'])


def age_at_day0(born_ms, birthday):
    """A0: 22 exactly with no birthday; with one, 22 plus the part of his birthday-year gone by on day 0"""
    if not birthday_valid(birthday):
        return A0_DAY0
    last = last_birthday(born_ms, born_ms, birthday)
    a = birth_anchor(born_ms, birthday)
    nxt = kept_on(last[0] + 1, a['month'], a['day'], a['feb29'])
    frm = texas_midnight_ms(*last)
    to = texas_midnight_ms(*nxt)
    f = (born_ms - frm) / (to - frm)
    return A0_DAY0 + min(max(f, 0), 0.999999999)


def physical_age(t_ms, born_ms, a0):
    return a0 + (t_ms - born_ms) / YEAR_MS


def p_max(net_ms, born_ms, a0, slack_ms=PMAX_SLACK_MS):
    return a0 + (net_ms + slack_ms - born_ms) / YEAR_MS


def _feb29_of(month, day, flag):
    return 'mar1' if month == 2 and day == 29 and flag == 'mar1' else 'feb28'


def birthday_set(cur, req, now_ms, born_ms):
    """the owner's birthday: once, then one correction within 24 hours of the first setting that does not lower the age
    he says now -> (status, birthday or None, error or None)"""
    r = req if isinstance(req, dict) else {}

    def num(v):
        if isinstance(v, str) and re.match(r'^\d{1,2}$', v):
            return int(v)
        return v
    month, day = num(r.get('month')), num(r.get('day'))
    want = {'month': month, 'day': day}
    if not birthday_valid(want):
        return 400, None, 'a month (1-12) and a day that month has'
    month, day = int(month), int(day)
    # the Feb 29 choice only means something for Feb 29 (else always feb28: flipping it is the same birthday)
    feb29 = _feb29_of(month, day, r.get('feb29'))
    want = {'month': month, 'day': day, 'feb29': feb29}
    now = iso_of(now_ms)
    if not birthday_valid(cur):
        return 200, {'month': month, 'day': day, 'feb29': feb29, 'from': 'owner', 'setAt': now, 'firstSetAt': now,
                     'corrected': 0}, None
    if int(cur['month']) == month and int(cur['day']) == day and _feb29_of(int(cur['month']), int(cur['day']), cur.get('feb29')) == feb29:
        return 200, cur, None
    first = to_ms(cur.get('firstSetAt') or cur.get('setAt'))
    if (cur.get('corrected') or 0) >= 1:
        return 409, None, 'his birthday was already corrected once'
    if first is None or now_ms - first > CORRECT_WINDOW_MS:
        return 409, None, 'his birthday can only be corrected within 24 hours of setting it'
    if fin(born_ms) and stated_age(now_ms, born_ms, want) < stated_age(now_ms, born_ms, cur):
        return 409, None, 'that would make him younger than the age he says now'
    return 200, {'month': month, 'day': day, 'feb29': feb29, 'from': 'owner', 'setAt': now,
                 'firstSetAt': cur.get('firstSetAt') or cur.get('setAt'), 'corrected': 1}, None


def _day_count(a, b):
    from datetime import date
    return (date(*b) - date(*a)).days


def birthday_bracket(now_ms, born_ms, birthday, told):
    """the bracket his mind gets once per year of age (told.birthdayN is kept here, server-side, so the page and the
    closed-app runner don't both say it) -> {text, N, told} or None. The same words as agemath.js birthdayBracket."""
    n = stated_age(now_ms, born_ms, birthday)
    said = list(told.get('birthdayN')) if isinstance(told, dict) and isinstance(told.get('birthdayN'), list) else []
    if n <= A0_DAY0 or n in said:
        return None
    nxt = dict(told) if isinstance(told, dict) else {}
    nxt['birthdayN'] = sorted(said + [k for k in range(A0_DAY0 + 1, n + 1) if k not in said])
    if not birthday_valid(birthday):
        text = "[You're %d now.]" % n
    else:
        last = last_birthday(now_ms, born_ms, birthday)
        t = texas_date(now_ms)
        on = '%s %d' % (MONTHS[int(birthday['month']) - 1], int(birthday['day']))
        set_at = to_ms(birthday.get('firstSetAt') or birthday.get('setAt'))
        late = set_at is not None and _day_count(last, texas_date(set_at)) > 0
        if _day_count(last, t) == 0:
            text = "[It's your birthday. You're %d today.]" % n
        elif late:
            text = "[Your birthday's %s, they told you. That makes you %d since then.]" % (on, n)
        else:
            text = "[Your birthday was %s. You're %d now.]" % (on, n)
    return {'text': text, 'N': n, 'told': nxt}


# --- the curves -----------------------------------------------------------------------------------------------------

def smooth(a, b, p):
    if p <= a:
        return 0
    if p >= b:
        return 1
    x = (p - a) / (b - a)
    return 3 * x * x - 2 * x * x * x


def row_of(curves, rid):
    by = curves.get('_byId')
    if by is None:
        by = {r['id']: r for r in curves['rows']}
        curves['_byId'] = by
    return by.get(rid)


def _raw(curves, row, p, a0):
    c = row['curve']
    t = c['type']
    if t == 'ramp':
        return 0 if c.get('v') is None else c['v'] * smooth(c['a'], c['b'], p)
    if t == 'lin':
        return c['r'] * (p - a0)
    if t == 'rampLin':
        return smooth(c['a'], c['b'], p) * c['r'] * max(0, p - c['a'])
    if t == 'of':
        return c['k'] * amount(curves, c['row'], p, a0)
    return 0


def amount(curves, rid, p, a0=A0_DAY0, u=1):
    """one row's aging amount at P: f(P) - f(A0), never below 0, times the use factor for a line row"""
    row = row_of(curves, rid)
    if not row or row.get('enabled') is False or not fin(p) or not fin(a0) or not fin(u):
        return 0
    at = max(p, a0)
    if row['curve']['type'] == 'of':
        v = _raw(curves, row, at, a0)
    else:
        v = _raw(curves, row, at, a0) - _raw(curves, row, a0, a0)
    return max(0, v) * (u if row.get('line') else 1)


def use_of(curves, line, use):
    s = 0
    for au, w in (curves['lineFeeds'].get(line) or {}).items():
        v = use.get(au) if isinstance(use, dict) else None
        s += w * (v if fin(v) else 0)
    return s


def use_ref_of(curves, line, run_h):
    s = 0
    for au, w in (curves['lineFeeds'].get(line) or {}).items():
        r = curves['useRef'].get(re.sub(r'_[LR]$', '', au))
        s += w * (r if fin(r) else curves['useRef']['default']) * (run_h / 24)
    return s


def use_factor(curves, line, use):
    f = curves['useFactor']
    run_h = use['runH'] if isinstance(use, dict) and fin(use.get('runH')) else 0
    ref = use_ref_of(curves, line, run_h)
    if not ref > 0:
        return 1
    return min(f['max'], max(f['min'], f['base'] + f['slope'] * use_of(curves, line, use) / ref))


def line_next(curves, rid, prev, p, a0, use, days=None):
    """a static line only deepens; given the days since prev, no faster than the section 4.5 budget (as agemath.js)"""
    row = row_of(curves, rid)
    u = use_factor(curves, row['line'], use) if row and row.get('line') else 1
    frm = prev if fin(prev) else 0
    to = amount(curves, rid, p, a0, u)
    if not (to > frm) or not row or not fin(days) or days < 0:
        return max(frm, to)
    return min(to, frm + days * line_rate(curves, row))


def measure_of(curves, row, x2=False):
    """how a row's change is measured (as agemath.js measureOf): outlines in px, maps as weights, tints in levels"""
    sc = (curves['scales']['bodyPxPerMm'] if row.get('scale') == 'body' else curves['scales']['facePxPerMm']) * (2 if x2 else 1)
    if row.get('kind') == 'outline':
        return 'outlinePx', sc
    if row.get('kind') == 'shape':
        return 'outlinePx', sc * row['refMm']
    if row.get('kind') == 'map':
        return 'map', 1
    return 'tintLevels', curves['budget']['tintLevelsPerUnit']


def line_rate(curves, row):
    """the most a row may grow in a day under the budget, in its own units"""
    kind, k = measure_of(curves, row)
    day = curves['budget']['perDay'][kind]
    m30 = curves['budget']['per30'].get(kind)
    return min(day, INF if m30 is None else m30 / 30) / k


def line_max(curves, rid, p, a0):
    return amount(curves, rid, p, a0, curves['lineCap'])


# --- the one clock with the network's Date moving it on -----------------------------------------------------------

def clock_clean(c):
    c = c if isinstance(c, dict) else {}

    def n(x):
        return math.floor(x) if fin(x) and 0 < x <= MAX_MS else 0
    return {'maxSeenMs': n(c.get('maxSeenMs')), 'trustedMs': n(c.get('trustedMs'))}


def net_ms_of(net):
    """the network's time this run (agemath.js netOf): None for a reading that can't be real"""
    if not isinstance(net, dict) or not fin(net.get('dateMs')):
        return None
    if net['dateMs'] < AGING_EPOCH_MS or net['dateMs'] > MAX_MS:
        return None
    s = net.get('sinceMs')
    s = 0 if s is None else s
    if not fin(s) or s > MAX_SINCE_MS:
        return None
    t = net['dateMs'] + max(0, s)
    return t if t <= MAX_MS else None


def clock_step(cur, wall_ms, net):
    """-> (clock, event or None, capped). With a Date: trusted = Date, maxSeenMs moves on to Date + since, and a stored
    maxSeenMs past Date + since + 1 day is capped there. With none: as today."""
    c = clock_clean(cur)
    w = math.floor(wall_ms) if fin(wall_ms) and 0 < wall_ms <= MAX_MS else None   # not a time: no reading
    nms = net_ms_of(net)
    ev = None
    capped = False
    if nms is not None:
        c['trustedMs'] = math.floor(net['dateMs'])
    bound = None
    if nms is not None:
        bound = math.floor(nms) + CLOCK_SLACK_MS
    elif c['trustedMs'] > 0:
        bound = c['trustedMs'] + CLOCK_SLACK_MS
    elif w is not None:
        c['trustedMs'] = w
        bound = w + CLOCK_SLACK_MS
    if nms is not None and c['maxSeenMs'] > bound:
        c['maxSeenMs'] = bound
        capped = True
    if w is not None:
        if w > bound:
            ev = 'clock_ahead'
        elif c['maxSeenMs'] and w < c['maxSeenMs'] - 60000:
            ev = 'clock_back'
        c['maxSeenMs'] = max(c['maxSeenMs'], min(w, bound))
    if nms is not None:
        c['maxSeenMs'] = max(c['maxSeenMs'], math.floor(nms))
    return c, ev, capped


# --- the canonical text and hashes (the same bytes as ledger.js) --------------------------------------------------

SAFE_INT = 2 ** 53 - 1


def canon_num(x):
    """the same text as ledger.js canonNum: whole numbers up to 2^53 as digits, any other number by its shortest
    round-trip digits, plain for exponents -7..20, else d.ddde+N"""
    if not fin(x):
        raise ValueError('not a finite number in a ledger entry')
    if isinstance(x, int) and abs(x) <= SAFE_INT:
        return str(x)
    try:
        x = float(x)
    except OverflowError:
        raise ValueError('not a finite number in a ledger entry')
    if x == 0:
        return '0'
    if x.is_integer() and abs(x) <= SAFE_INT:
        return '%d' % x
    t = Decimal(repr(abs(x))).as_tuple()
    digits = ''.join(str(d) for d in t.digits)
    e = t.exponent + len(digits) - 1
    digits = digits.rstrip('0') or '0'
    return ('-' if x < 0 else '') + _plain_or_exp(digits, e)


def _plain_or_exp(digits, e):
    if -7 <= e < 21:
        if e >= len(digits) - 1:
            return digits + '0' * (e - len(digits) + 1)
        if e >= 0:
            return digits[:e + 1] + '.' + digits[e + 1:]
        return '0.' + '0' * (-e - 1) + digits
    return digits[0] + ('.' + digits[1:] if len(digits) > 1 else '') + 'e' + ('-' if e < 0 else '+') + str(abs(e))


def canon(v):
    if v is None:
        return 'null'
    if isinstance(v, bool):
        return 'true' if v else 'false'
    if isinstance(v, (int, float)):
        return canon_num(v)
    if isinstance(v, str):
        return json.dumps(v, ensure_ascii=False)
    if isinstance(v, (list, tuple)):
        return '[' + ','.join(canon(x) for x in v) + ']'
    return '{' + ','.join(json.dumps(k, ensure_ascii=False) + ':' + canon(v[k]) for k in sorted(v)) + '}'


def sha256_hex(s):
    return hashlib.sha256(s.encode('utf-8')).hexdigest()


def _without_hash(o):
    return {k: v for k, v in o.items() if k != 'hash'}


def genesis_hash(g):
    return sha256_hex(canon(_without_hash(g)))


def entry_hash(e):
    return sha256_hex((e.get('prev') or '') + canon(_without_hash(e)))


def _clone(x):
    return None if x is None else json.loads(json.dumps(x))


# --- the ledger -------------------------------------------------------------------------------------------------

def ledger_new(at, born_at, curves_sha, a0=None, birthday=None, p=None, clock_ms=None, rebuilt=False):
    born_ms = to_ms(born_at)
    a0 = a0 if fin(a0) else age_at_day0(born_ms, birthday)
    g = {'at': at, 'bornAt': born_at, 'A0': a0, 'birthday': _clone(birthday) if birthday_valid(birthday) else None,
         'curves': curves_sha or None}
    if rebuilt:
        g['rebuilt'] = True
    g['hash'] = genesis_hash(g)
    p = p if fin(p) else a0
    clock_ms = clock_ms if fin(clock_ms) else born_ms
    return {'version': 1, 'genesis': g, 'birthday': g['birthday'], 'hw': {'P': p, 'clockMs': clock_ms, 'at': iso_of(clock_ms)},
            'use': {'since': at}, 'lines': {}, 'milestones': [], 'told': {'birthdayN': [], 'notice': {}}, 'chain': []}


def _last_hash(ledger):
    c = ledger['chain']
    if not c:
        return ledger['genesis']['hash']
    e = c[-1]
    return e['last'] if e['kind'] == 'checkpoint' else e['hash']


def append(ledger, e):
    L = _clone(ledger)
    entry = dict(_clone(e))
    entry.pop('hash', None)
    entry['prev'] = _last_hash(L)
    entry['hash'] = entry_hash(entry)
    L['chain'].append(entry)
    return fold(L) if len(L['chain']) > CHAIN_CAP else L


def tick(ledger, at_ms, p):
    c = ledger['chain']
    last_ms = to_ms(c[-1]['at']) if c else to_ms(ledger['genesis']['at'])
    if last_ms is not None and at_ms - last_ms < DAY_MS:
        return ledger
    return append(ledger, {'at': iso_of(at_ms), 'kind': 'tick', 'P': p, 'clockMs': at_ms})


def _checkpoint(run):
    first, last = run[0], run[-1]
    kinds, folded = {}, 0
    for e in run:
        if e['kind'] == 'checkpoint':
            folded += e['folded']
            for k, n in (e.get('kinds') or {}).items():
                kinds[k] = kinds.get(k, 0) + n
        else:
            folded += 1
            kinds[e['kind']] = kinds.get(e['kind'], 0) + 1
    cp = {'at': last['at'], 'kind': 'checkpoint', 'P': last['P'], 'clockMs': last['clockMs'], 'prev': first['prev'],
          'last': last['last'] if last['kind'] == 'checkpoint' else last['hash'], 'folded': folded,
          'fromAt': first.get('fromAt') or first['at'], 'kinds': kinds}
    cp['hash'] = entry_hash(cp)
    return cp


def fold(ledger, cap=CHAIN_CAP, keep=CHAIN_KEEP):
    L = _clone(ledger)
    chain = L['chain']
    if len(chain) <= cap:
        return L

    def foldable(e):
        return e['kind'] in ('tick', 'checkpoint')
    limit = len(chain) - 100
    excess = len(chain) - keep
    out, i = [], 0
    while i < len(chain):
        if excess > 0 and i < limit and foldable(chain[i]):
            j = i
            while j < limit and foldable(chain[j]) and j - i < excess + 1:
                j += 1
            run = chain[i:j]
            if len(run) >= 2:
                out.append(_checkpoint(run))
                excess -= len(run) - 1
            else:
                out.append(run[0])
            i = j
        else:
            out.append(chain[i])
            i += 1
    chain = out
    if len(chain) > cap:
        k = len(chain) - keep + 1
        chain = [_checkpoint(chain[:k])] + chain[k:]
    L['chain'] = chain
    return L


def verify_ledger(ledger):
    """-> {ok, genesisOk, good, why, P}"""
    def bad(why, good=0, gok=False, p=None):
        return {'ok': False, 'genesisOk': gok, 'good': good, 'why': why, 'P': p}
    v = ledger.get('version') if isinstance(ledger, dict) else None
    if not isinstance(ledger, dict) or isinstance(v, bool) or v != 1:   # True == 1 in Python, not in JS
        return bad('not a ledger')
    g = ledger.get('genesis')
    if not isinstance(g, dict) or not isinstance(g.get('hash'), str):
        return bad('no genesis')
    try:
        h = genesis_hash(g)
    except (ValueError, TypeError, AttributeError):
        return bad('genesis unreadable')
    if h != g['hash']:
        return bad('genesis hash')
    chain = ledger.get('chain')
    if not isinstance(chain, list):
        return bad('no chain', 0, True)
    prev = g['hash']
    last_p = g['A0'] if fin(g.get('A0')) else -INF
    for i, e in enumerate(chain):
        if not isinstance(e, dict) or e.get('kind') not in KINDS:
            return bad('entry %d kind' % i, i, True, last_p)
        if e.get('prev') != prev:
            return bad('entry %d link' % i, i, True, last_p)
        try:
            eh = entry_hash(e)
        except (ValueError, TypeError, AttributeError):
            return bad('entry %d unreadable' % i, i, True, last_p)
        if eh != e.get('hash'):
            return bad('entry %d hash' % i, i, True, last_p)
        if not fin(e.get('P')) or e['P'] < last_p:
            return bad('entry %d P went down' % i, i, True, last_p)
        last_p = e['P']
        prev = e['last'] if e['kind'] == 'checkpoint' else e['hash']
    return {'ok': True, 'genesisOk': True, 'good': len(chain), 'why': None, 'P': last_p}


# --- the copies -------------------------------------------------------------------------------------------------
# each: {from, bornAt, A0, a0Birthday, hwP, clock, use, lines, ledger, birthday}. hwP is the raw hw.P field only; a
# ledger's chain is read in the merge once verified. a0Birthday is the birthday A0 was made from (genesis.birthday;
# self.json carries it beside A0).

def copy_from_ledger(ledger, frm='ledger'):
    if not isinstance(ledger, dict):
        return None
    g = ledger.get('genesis') if isinstance(ledger.get('genesis'), dict) else {}
    hw = ledger.get('hw') if isinstance(ledger.get('hw'), dict) else {}
    return {'from': frm, 'ledger': ledger, 'bornAt': g.get('bornAt'), 'A0': g.get('A0'), 'a0Birthday': g.get('birthday'),
            'hwP': hw.get('P'), 'clock': None,
            'use': ledger.get('use') if isinstance(ledger.get('use'), dict) else None,
            'lines': ledger.get('lines') if isinstance(ledger.get('lines'), dict) else None,
            'birthday': ledger.get('birthday')}


def copy_from_self(s, frm='self'):
    if not isinstance(s, dict):
        return None
    hw = s.get('agingHw') if isinstance(s.get('agingHw'), dict) else {}
    born = s.get('born')
    return {'from': frm, 'ledger': None, 'bornAt': born.get('at') if isinstance(born, dict) else None,
            'A0': hw.get('A0'), 'a0Birthday': hw.get('birthday'), 'hwP': hw.get('P'),
            'clock': s.get('clock') if isinstance(s.get('clock'), dict) else None,
            'use': None, 'lines': None, 'birthday': None}


def copy_from_papers(bundle):
    if not isinstance(bundle, dict):
        return []
    out = []
    if isinstance(bundle.get('aging'), dict):
        out.append(copy_from_ledger(bundle['aging'], 'papers'))
    if isinstance(bundle.get('self'), dict):
        out.append(copy_from_self(bundle['self'], 'papersSelf'))
    return [c for c in out if c]


def copy_from_page(cache):
    if not isinstance(cache, dict):
        return None
    return {'from': 'page', 'ledger': None, 'bornAt': None, 'A0': None, 'a0Birthday': None, 'hwP': cache.get('P'),
            'clock': None, 'use': None, 'lines': None, 'birthday': None}


ORDER = ('ledger', 'self', 'papers', 'papersSelf', 'page')
PAPERS = ('papers', 'papersSelf')


def _diary(repairs):
    return [{'kind': 'aging_repair', 'from': r['from'], 'what': r['what'], 'value': r['value'], 'why': r['why']}
            for r in repairs]


def _near(a, b):
    return abs(a - b) <= 1e-9


def _chain_of(c):
    ch = c['ledger'].get('chain')
    return ch if isinstance(ch, list) else []


def merge_copies(copies_in, ctx):
    """bounds first (a failing value is dropped and logged), then the merge rule. ctx and the ceiling (tEv, Pmax,
    Pkeep) as in ledger.js mergeCopies."""
    curves = ctx['curves']
    net = ctx.get('netMs') if fin(ctx.get('netMs')) else None
    epoch = ctx.get('epochMs') if fin(ctx.get('epochMs')) else AGING_EPOCH_MS
    # day 0 was stamped from his clock, which may run up to a day past network time: that much is allowed. Without a
    # Date this run there is no upper check (a later day 0 only ever makes him younger, and P isn't computed then)
    upper = net + CLOCK_SLACK_MS if net is not None else INF
    # only a Date gives a time to stamp new things with (a new genesis, use.at)
    now_ms = None if net is None else ctx['nowMs'] if fin(ctx.get('nowMs')) else net
    repairs, held = [], []

    def drop(frm, what, value, why):
        repairs.append({'from': frm, 'what': what, 'value': value, 'why': why})
    copies = [c for f in ORDER for c in copies_in if c and c.get('from') == f]
    for c in copies:
        c['check'] = verify_ledger(c['ledger']) if c.get('ledger') is not None else None
    main = next((c for c in copies if c['from'] == 'ledger'), None)
    if not main and ctx.get('expectLedger'):
        drop('ledger', 'ledger', None, 'missing')
    if main and not main['check']['ok']:
        drop('ledger', 'chain', main['check']['good'], main['check']['why'])
    # self.json's day 0 missing or unreadable: read_age only goes on when aging.json's genesis verifies
    if ctx.get('selfBornBad'):
        drop('self', 'born.at', ctx['selfBornBad'].get('value'), 'missing or unreadable')
    for c in copies:
        if c['from'] == 'papers' and not c['check']['ok']:
            drop('papers', 'chain', c['check']['good'], c['check']['why'])

    # day 0 and A0 in their bounds; the A0 of a genesis whose hash fails is not believed at all
    born_of, a0_of, a0_unverified = {}, {}, []
    for c in copies:
        if c.get('bornAt') is not None:
            ms = to_ms(c['bornAt'])
            if ms is None or ms < epoch or ms > upper:
                drop(c['from'], 'bornAt', c['bornAt'], 'outside AGING_EPOCH..network date')
            else:
                born_of[id(c)] = ms
        if c.get('A0') is not None:
            a = c['A0']
            if not fin(a) or a < A0_DAY0 or a >= A0_LIMIT:
                drop(c['from'], 'A0', a, 'outside [22, 23)')
            elif c.get('ledger') is not None and not c['check']['genesisOk']:
                a0_unverified.append(c)
            else:
                a0_of[id(c)] = a
    main_ok = bool(main and main['check']['ok'] and id(main) in born_of)
    # aging.json's genesis verifies (whatever became of the chain after it): its day 0 and A0 are the record's own,
    # and no other copy may move them (as ledger.js mergeCopies)
    main_g = bool(main and main['check']['genesisOk'] and id(main) in born_of)
    phone = [c for c in copies if c['from'] not in PAPERS]
    from_papers = [c for c in copies if c['from'] in PAPERS]

    def earliest(lst):
        best = None
        for c in lst:
            if id(c) in born_of and (best is None or born_of[id(c)] < best):
                best = born_of[id(c)]
        return best
    born = born_of[id(main)] if main_g else earliest(phone)
    restore_older = False
    ask = None
    if ctx.get('restore'):
        pb = earliest(from_papers)
        if pb is not None and born is not None and pb < born:
            if ctx['restore'].get('confirmOlderBorn'):
                restore_older = True
                born = pb
            else:
                ask = {'papersBornAt': iso_of(pb), 'phoneBornAt': iso_of(born), 'gapMs': born - pb}
                copies = phone
    if born is None:
        born = earliest(copies)
    if born is None:
        return {'bornAt': None, 'A0': None, 'a0Birthday': None, 'P': None, 'Pmax': None, 'Pkeep': None, 'hwP': None,
                'pending': True, 'held': held, 'waiting': [], 'clock': None, 'use': None, 'lines': None, 'birthday': None, 'told': None,
                'milestones': [], 'ledger': None, 'waits': False, 'repairs': repairs, 'diary': _diary(repairs),
                'ask': ask, 'noBorn': True}
    for c in copies:
        if id(c) in born_of and born_of[id(c)] != born and not (restore_older and c['from'] not in PAPERS):
            drop(c['from'], 'bornAt', c['bornAt'], 'disagrees with day 0')

    def of_this_born(c):
        return bool(c and c.get('ledger') is not None and c['check']['genesisOk']
                    and to_ms(c['ledger']['genesis'].get('bornAt')) == born)

    bdays = []
    for c in copies:
        if of_this_born(c) and birthday_valid(c['ledger']['genesis'].get('birthday')):
            bdays.append(c['ledger']['genesis']['birthday'])
    for c in copies:
        if c.get('ledger') is None and birthday_valid(c.get('a0Birthday')):
            bdays.append(c['a0Birthday'])
    if birthday_valid(ctx.get('birthday')):
        bdays.append(ctx['birthday'])
    bdays.append(None)

    def a0_fits(a):
        return any(_near(age_at_day0(born, b), a) for b in bdays)
    papers_ledger = next((c for c in copies if c['from'] == 'papers'), None)
    if restore_older and papers_ledger and papers_ledger['check']['ok'] and id(papers_ledger) in a0_of:
        a0 = a0_of[id(papers_ledger)]
    elif main_g and id(main) in a0_of and not restore_older:
        a0 = a0_of[id(main)]
    else:
        vals = []
        for c in [x for x in (from_papers if restore_older else copies) if id(x) in a0_of]:
            a = a0_of[id(c)]
            if of_this_born(c) or a0_fits(a):
                vals.append(a)
            else:
                drop(c['from'], 'A0', c['A0'], 'no birthday on record gives it')
                del a0_of[id(c)]
        a0 = max(vals) if vals else age_at_day0(born, ctx.get('birthday'))
    for c in a0_unverified:
        if c['A0'] != a0:
            drop(c['from'], 'A0', c['A0'], 'its genesis does not verify')
    for c in copies:
        if id(c) in a0_of and a0_of[id(c)] != a0 and not (restore_older and c['from'] not in PAPERS):
            drop(c['from'], 'A0', c['A0'], 'disagrees with genesis')
    a0_birthday = next((b for b in bdays if _near(age_at_day0(born, b), a0)), None)
    own = main if of_this_born(main) else None      # the phone's own record

    # clocks capped at the network bound (logged); with a Date the phone's own clocks count toward t_ev, without one
    # a clock can only lower it (below)
    bound = math.floor(net) + CLOCK_SLACK_MS if net is not None else None
    clock = None
    t_ev = [None]

    def seen(t):
        if fin(t) and (t_ev[0] is None or t > t_ev[0]):
            t_ev[0] = t
    for c in copies:
        if c.get('clock') is None:
            continue
        k = clock_clean(c['clock'])
        # (a few seconds over is the Date header's whole seconds, not an error: capped without a log line)
        if bound is not None and k['maxSeenMs'] > bound:
            if k['maxSeenMs'] > bound + PMAX_SLACK_MS:
                drop(c['from'], 'clock.maxSeenMs', k['maxSeenMs'], 'past the network bound')
            k['maxSeenMs'] = bound
        if bound is not None and k['trustedMs'] > bound:
            if k['trustedMs'] > bound + PMAX_SLACK_MS:
                drop(c['from'], 'clock.trustedMs', k['trustedMs'], 'past the network bound')
            k['trustedMs'] = bound
        if bound is not None and c['from'] not in PAPERS and k['maxSeenMs'] > 0:
            seen(k['maxSeenMs'])
        clock = {'maxSeenMs': max(clock['maxSeenMs'], k['maxSeenMs']),
                 'trustedMs': max(clock['trustedMs'], k['trustedMs'])} if clock else k
    own_t = None
    if own:
        t = to_ms(own['ledger']['genesis'].get('at'))
        for e in _chain_of(own)[:own['check']['good']]:
            a = to_ms(e.get('at')) if isinstance(e, dict) else None
            if a is not None and (t is None or a > t):
                t = a
        if t is not None:
            own_t = t + DAY_MS   # hw may be up to a day past the last entry (ticks are daily)
    if bound is not None:
        seen(own_t)
    else:
        # without a Date: only as far as both of the phone's own files vouch (aging.json's chain, self.json's clock)
        sc = next((c for c in copies if c['from'] == 'self' and c.get('clock') is not None), None)
        self_t = clock_clean(sc['clock'])['maxSeenMs'] if sc else 0
        if own_t is not None and self_t > 0:
            t_ev[0] = min(own_t, self_t)
    t_ev = t_ev[0]

    t_net = net + PMAX_SLACK_MS if net is not None else None
    t_ev_s = t_ev + PMAX_SLACK_MS if t_ev is not None else None
    if net is not None:
        t_keep = max(t_net, min(t_net + CLOCK_SLACK_MS, t_ev_s if t_ev_s is not None else -INF))
    else:
        t_keep = t_ev_s if t_ev_s is not None else born
    p = pmax = None
    cmax = ctx.get('clockMaxMs')
    if net is not None:
        cm = cmax if fin(cmax) and cmax > 0 else net
        p = physical_age(min(cm, net), born, a0)
        pmax = max(a0, physical_age(t_net, born, a0))
    pkeep = max(a0, physical_age(t_keep, born, a0))

    waiting = []

    def wait(frm, what, value):
        waiting.append({'from': frm, 'what': what, 'value': value})
    keep_good = {}
    for c in copies:
        if not of_this_born(c):
            continue
        g = c['check']['good']
        cut = None
        for i, e in enumerate(_chain_of(c)[:g]):
            a = to_ms(e.get('at'))
            if e['P'] > pkeep or a is None or a > t_keep:
                cut = i
                break
        keep_good[id(c)] = g if cut is None else cut
        if cut is not None:
            if net is None:
                wait(c['from'], 'chain', cut)
            else:
                drop(c['from'], 'chain', cut, 'entry past real time')

    hw_vals = []

    def take(c, what, v, log):
        if net is not None and v <= pmax:
            hw_vals.append(v)
        elif v <= pkeep:
            hw_vals.append(v)
            if net is not None:
                held.append({'from': c['from'], 'what': what, 'value': v})
        elif net is None:
            wait(c['from'], what, v)
        elif log:
            drop(c['from'], what, v, 'above Pmax')
    for c in copies:
        if c.get('hwP') is not None and not fin(c['hwP']):
            drop(c['from'], 'hw.P', c['hwP'], 'not a number')
    for c in copies:
        if fin(c.get('hwP')):
            take(c, 'hw.P', c['hwP'], True)
    for c in copies:
        g = keep_good.get(id(c))
        if g:
            take(c, 'chain.P', _chain_of(c)[g - 1]['P'], False)
    hw_p = max([a0] + hw_vals + [p if p is not None else -INF])

    base = main['use'] if main_ok and not restore_older and isinstance(main.get('use'), dict) else None
    base_at = None
    if base is not None:
        base_at = to_ms(base.get('at'))
        if base_at is None:
            mh = main['ledger'].get('hw') if isinstance(main['ledger'].get('hw'), dict) else {}
            base_at = to_ms(mh.get('at'))
    if base_at is not None and t_keep is not None and base_at > t_keep:
        base_at = t_keep
    use = {}
    since = None
    if t_keep is not None:
        for c in copies:
            u = c.get('use')
            if not isinstance(u, dict):
                continue
            c_at = to_ms(u.get('at'))
            if c_at is None or c_at > t_keep:
                c_at = t_keep
            run_h = u.get('runH') if fin(u.get('runH')) and u.get('runH') > 0 else 0
            for k, v in u.items():
                if k == 'since':
                    s = to_ms(v)
                    if s is not None and (since is None or s < since):
                        since = s
                    continue
                if k == 'at':
                    continue
                if not AU_KEY.match(k) and k != 'runH':
                    drop(c['from'], 'use.' + k, v, 'unknown key')
                    continue
                if not fin(v) or v < 0:
                    drop(c['from'], 'use.' + k, v, 'not a non-negative number')
                    continue
                b = base[k] if base is not None and fin(base.get(k)) else 0
                if v > (c_at + PMAX_SLACK_MS - born) / HOUR_MS:
                    if net is None:
                        wait(c['from'], 'use.' + k, v)
                    else:
                        drop(c['from'], 'use.' + k, v, 'more hours than since day 0')
                    continue
                if k != 'runH' and v > run_h + PMAX_SLACK_MS / HOUR_MS:
                    drop(c['from'], 'use.' + k, v, 'more than his running hours')
                    continue
                if base is not None and c is not main and base_at is not None and v > b \
                        and v - b > (abs(c_at - base_at) + PMAX_SLACK_MS) / HOUR_MS:
                    if net is None:
                        wait(c['from'], 'use.' + k, v)
                    else:
                        drop(c['from'], 'use.' + k, v, 'grew faster than real time')
                    continue
                use[k] = max(use.get(k, 0), v)
    use['since'] = iso_of(since) if since is not None else iso_of(born)
    if now_ms is not None:
        use['at'] = iso_of(now_ms)
    elif base_at is not None:
        use['at'] = iso_of(base_at)

    lines = {}
    for c in copies:
        ln = c.get('lines')
        if not isinstance(ln, dict):
            continue
        for k, v in ln.items():
            row = row_of(curves, k)
            if not row or not row.get('line'):
                drop(c['from'], 'lines.' + k, v, 'unknown line')
                continue
            if not fin(v) or v < 0:
                drop(c['from'], 'lines.' + k, v, 'not a non-negative number')
                continue
            if v > line_max(curves, k, pkeep, a0) + 1e-12:
                if net is None:
                    wait(c['from'], 'lines.' + k, v)
                else:
                    drop(c['from'], 'lines.' + k, v, 'above its curve at Pmax x 1.6')
                continue
            lines[k] = max(lines.get(k, 0), v)

    ledgers = [c for c in copies if c.get('ledger') is not None]
    src = papers_ledger if restore_older else main if main_ok else None
    birthday = src['ledger'].get('birthday') if src and birthday_valid(src['ledger'].get('birthday')) else None
    if not birthday:
        for c in ledgers:
            if birthday_valid(c['ledger'].get('birthday')):
                birthday = c['ledger']['birthday']
                break
    if not birthday and birthday_valid(ctx.get('birthday')):
        birthday = ctx['birthday']
    told = {'birthdayN': [], 'notice': {}}
    ms = {}
    for c in ledgers:
        t = c['ledger'].get('told') if isinstance(c['ledger'].get('told'), dict) else {}
        for n in t.get('birthdayN') if isinstance(t.get('birthdayN'), list) else []:
            if is_int(n) and n not in told['birthdayN']:
                told['birthdayN'].append(n)
        for k, v in (t.get('notice') if isinstance(t.get('notice'), dict) else {}).items():
            a = to_ms(v)
            if a is not None and (told['notice'].get(k) is None or a < to_ms(told['notice'][k])):
                told['notice'][k] = iso_of(a)
        for m in c['ledger'].get('milestones') if isinstance(c['ledger'].get('milestones'), list) else []:
            if isinstance(m, dict) and fin(m.get('P')) and m['P'] <= pkeep and m['P'] not in ms:
                ms[m['P']] = _clone(m)
    told['birthdayN'].sort()
    milestones = sorted(ms.values(), key=lambda m: m['P'])

    ledger = None
    waits = False
    if net is None and waiting:
        waits = True   # nothing is written while a value waits for a Date
    elif any(c.get('ledger') is not None for c in copies) or ctx.get('expectLedger'):
        keep = None
        if restore_older:
            if of_this_born(papers_ledger):
                keep = papers_ledger
        elif of_this_born(main) and a0_of.get(id(main)) == a0:
            keep = main
        elif of_this_born(papers_ledger) and a0_of.get(id(papers_ledger)) == a0:
            keep = papers_ledger
        if net is None and keep is not own:
            keep = None    # offline only the phone's own verified record is carried on
        if keep:
            ledger = _clone(keep['ledger'])
            good = keep_good[id(keep)]
            ledger['chain'] = _clone(_chain_of(keep)[:good])
        elif net is not None:
            ledger = ledger_new(iso_of(now_ms), iso_of(born), ctx.get('curvesSha'), a0=a0, birthday=a0_birthday,
                                rebuilt=True)
        else:
            waits = True
        if ledger:
            if net is not None:
                t_ms = min(cmax if fin(cmax) and cmax > 0 else net, net)
            else:
                t_ms = to_ms(ledger['genesis'].get('at'))
                t_ms = born if t_ms is None else t_ms
                for e in ledger['chain']:
                    a = to_ms(e.get('at'))
                    if a is not None and a > t_ms:
                        t_ms = a
            ledger['birthday'] = birthday
            ledger['hw'] = {'P': hw_p, 'clockMs': t_ms, 'at': iso_of(t_ms)}
            ledger['use'] = use
            ledger['lines'] = lines
            ledger['told'] = told
            ledger['milestones'] = milestones
            last_p = ledger['chain'][-1]['P'] if ledger['chain'] else -INF
            e_p = max(hw_p, last_p)
            if restore_older:
                ledger = append(ledger, {'at': iso_of(t_ms), 'kind': 'restore', 'P': e_p, 'clockMs': t_ms, 'olderBorn': True})
            if repairs or (main and not main['check']['ok']):
                ledger = append(ledger, {'at': iso_of(t_ms), 'kind': 'repair', 'P': e_p, 'clockMs': t_ms,
                                         'found': ['%s %s: %s' % (r['from'], r['what'], r['why']) for r in repairs[:20]]})
            if e_p > hw_p:
                hw_p = e_p
                ledger['hw']['P'] = hw_p
    return {'bornAt': iso_of(born), 'A0': a0, 'a0Birthday': a0_birthday, 'P': p, 'Pmax': pmax, 'Pkeep': pkeep,
            'hwP': hw_p, 'pending': net is None, 'held': held, 'waiting': waiting, 'clock': clock, 'use': use, 'lines': lines,
            'birthday': birthday, 'told': told, 'milestones': milestones, 'ledger': ledger, 'waits': waits,
            'repairs': repairs, 'diary': _diary(repairs), 'ask': ask}


def read_age(files, ctx):
    """one request on the server: clock, merge, genesis, tick -> {files: {ledger, self}, Pvis, floor, P, Pmax, pending,
    diary, ask, wrote, held, waiting}. files: {ledger, self, page?, papers?}; ctx: {wallMs, net, curves, curvesSha,
    herEra?, birthday?, restore?}. A net reading that can't be real counts as no Date; a wallMs that isn't a time is no
    phone reading. Without a Date a copy the phone's own files can't vouch for waits: nothing is written and Pvis is
    None (he holds what he shows) until a Date judges it. A self.json whose day 0 is missing or unreadable is
    repaired from aging.json's genesis when that verifies (as ledger.js readAge)."""
    s0 = files.get('self')

    def bail(why):
        r = {'files': {'ledger': files.get('ledger'), 'self': s0}, 'Pvis': None, 'floor': None, 'P': None, 'Pmax': None,
             'pending': True, 'diary': [], 'ask': None, 'wrote': False, 'held': [], 'waiting': []}
        if why is not None:
            r['why'] = why
        return r
    if ctx.get('herEra'):
        return bail('her era')
    s = s0
    self_born_bad = None
    born = s.get('born') if isinstance(s, dict) else None
    if not isinstance(born, dict) or to_ms(born.get('at')) is None:
        led = files.get('ledger')
        g = led['genesis'] if isinstance(led, dict) and verify_ledger(led)['genesisOk'] else None
        if not g or to_ms(g.get('bornAt')) is None:
            return bail('no day 0 yet')
        self_born_bad = {'value': None if not isinstance(s, dict) else born.get('at') if isinstance(born, dict) else born}
        s = s if isinstance(s, dict) else {}
    nms = net_ms_of(ctx.get('net'))
    net = ctx.get('net') if nms is not None else None
    self_copy = copy_from_self(s)
    if self_born_bad:
        self_copy['bornAt'] = None
    copies = [c for c in [copy_from_ledger(files.get('ledger')), self_copy] + copy_from_papers(files.get('papers'))
              + [copy_from_page(files.get('page'))] if c]
    stored = None
    bound = math.floor(nms) + CLOCK_SLACK_MS if nms is not None else None
    for c in copies:
        if c.get('clock') is None:
            continue
        k = clock_clean(c['clock'])
        if bound is not None:
            k['maxSeenMs'] = min(k['maxSeenMs'], bound)
            k['trustedMs'] = min(k['trustedMs'], bound)
        stored = {'maxSeenMs': max(stored['maxSeenMs'], k['maxSeenMs']),
                  'trustedMs': max(stored['trustedMs'], k['trustedMs'])} if stored else k
    clock, ev, _capped = clock_step(stored, ctx.get('wallMs'), net)
    first = files.get('ledger') is None and not isinstance(s.get('agingHw'), dict)
    m = merge_copies(copies, {'curves': ctx['curves'], 'curvesSha': ctx.get('curvesSha'), 'netMs': nms, 'nowMs': nms,
                              'clockMaxMs': clock['maxSeenMs'], 'expectLedger': not first,
                              'birthday': ctx.get('birthday'), 'restore': ctx.get('restore'),
                              'selfBornBad': self_born_bad})
    if m['ask']:
        r = bail(None)
        r['ask'] = m['ask']
        return r
    if m.get('noBorn'):
        return dict(bail('no day 0 inside its bounds'), diary=m['diary'])
    if m['waiting']:
        # no Date this run, and a copy above what the phone's own files vouch for: it waits, nothing is written
        hw_waits = any(w['what'] in ('hw.P', 'chain') for w in m['waiting'])
        return dict(bail('waits for a Date'), Pvis=None if hw_waits else m['hwP'], floor=m['hwP'], diary=m['diary'],
                    waiting=m['waiting'])
    ledger = m['ledger']
    if not ledger and nms is None:
        # no Date this run and no verified record to carry on: a new genesis waits for the first Date
        return dict(bail('genesis waits for a Date'), Pvis=m['hwP'], floor=m['hwP'], diary=m['diary'], held=m['held'])
    t_ms = min(clock['maxSeenMs'], nms) if nms is not None else None
    if not ledger:
        ledger = ledger_new(iso_of(nms), m['bornAt'], ctx.get('curvesSha'), a0=m['A0'], birthday=m['a0Birthday'],
                            p=m['hwP'], clock_ms=t_ms)
        ledger['birthday'] = m['birthday']
        ledger['hw']['P'] = max(ledger['hw']['P'], m['hwP'])
    diary = list(m['diary'])
    if ev:
        diary.append({'kind': ev, 'phoneMs': math.floor(ctx['wallMs']), 'clockMs': clock['maxSeenMs']})
    if ev in ('clock_back', 'clock_ahead'):
        last_kind = ledger['chain'][-1]['kind'] if ledger['chain'] else None
        if last_kind != ev:
            ledger = append(ledger, {'at': iso_of(t_ms if t_ms is not None else ledger['hw']['clockMs']), 'kind': ev,
                                     'P': ledger['hw']['P'], 'clockMs': clock['maxSeenMs']})
    if t_ms is not None:
        ledger = tick(ledger, t_ms, ledger['hw']['P'])
    # self.json's clock is never behind the time its own hw.P stands for (as in ledger.js readAge)
    t_hw = min(MAX_MS, math.ceil(to_ms(ledger['genesis']['bornAt']) + (ledger['hw']['P'] - ledger['genesis']['A0']) * YEAR_MS) + 1)
    clock = dict(clock, maxSeenMs=max(clock['maxSeenMs'], t_hw))
    self_out = dict(s, clock=clock, agingHw={'P': ledger['hw']['P'], 'A0': ledger['genesis']['A0'],
                                             'birthday': ledger['genesis'].get('birthday')})
    if self_born_bad:
        # a half-written day 0 put back from genesis (logged above as aging_repair)
        b = born if isinstance(born, dict) else {}
        self_out['born'] = dict(b, at=ledger['genesis']['bornAt'],
                                **{'from': b['from'] if isinstance(b.get('from'), str) else 'aging record'})
    elif to_ms(born['at']) != to_ms(ledger['genesis']['bornAt']):
        self_out['born'] = dict(born, at=ledger['genesis']['bornAt'])
    return {'files': {'ledger': ledger, 'self': self_out}, 'Pvis': ledger['hw']['P'], 'floor': ledger['hw']['P'],
            'P': m['P'], 'Pmax': m['Pmax'], 'pending': m['pending'], 'diary': diary, 'ask': None, 'wrote': True,
            'held': m['held'], 'waiting': []}


def use_add(use, add, now_ms):
    """one hourly write of his face's use: each increment a number >= 0, no more than the real hours since the last
    save; one that isn't is dropped and logged. A clock reading earlier than the last save gives no hours, and the
    save time never moves back -> (use, repairs)"""
    u = dict(use) if isinstance(use, dict) else {}
    repairs = []
    last = to_ms(u.get('at'))
    now = now_ms if fin(now_ms) and 0 <= now_ms <= MAX_MS else None
    hours = 1 if last is None else 0 if now is None else max(0, (now - last) / HOUR_MS)
    for k, v in (add.items() if isinstance(add, dict) else []):
        if not AU_KEY.match(k) and k != 'runH':
            repairs.append({'from': 'page', 'what': 'use.' + k, 'value': v, 'why': 'unknown key'})
            continue
        if not fin(v) or v < 0:
            repairs.append({'from': 'page', 'what': 'use.' + k, 'value': v, 'why': 'not a non-negative number'})
            continue
        if now is None:
            repairs.append({'from': 'page', 'what': 'use.' + k, 'value': v, 'why': 'no clock reading'})
            continue
        if v > hours + PMAX_SLACK_MS / HOUR_MS:
            repairs.append({'from': 'page', 'what': 'use.' + k, 'value': v, 'why': 'grew faster than real time'})
            continue
        u[k] = (u[k] if fin(u.get(k)) else 0) + v
    if now is not None:
        u['at'] = iso_of(last if last is not None and last > now else now)
    return u, repairs


def set_birthday(ledger, req, now_ms, p=None):
    """the owner's month/day on the record. After genesis it changes only the calendar: genesis and A0 never change.
    -> (status, ledger, error)"""
    born_ms = to_ms(ledger['genesis']['bornAt'])
    status, bday, err = birthday_set(ledger.get('birthday'), req, now_ms, born_ms)
    if status != 200:
        return status, ledger, err
    if bday is ledger.get('birthday'):
        return 200, ledger, None
    L = _clone(ledger)
    L['birthday'] = bday
    chain_p = L['chain'][-1]['P'] if L['chain'] else -INF
    L = append(L, {'at': iso_of(now_ms), 'kind': 'birthday', 'P': max(p if fin(p) else -INF, L['hw']['P'], chain_p),
                   'clockMs': now_ms, 'month': bday['month'], 'day': bday['day'], 'corrected': bday['corrected']})
    return 200, L, None


# --- what forget keeps, and when genesis may be written ----------------------------------------------------------

# "forget everything" keeps these in self.json (serve.py's keep list gains agingHw), and never touches data/aging.json
FORGET_KEEPS_SELF = ('version', 'identity', 'setup', 'setAside', 'born', 'clock', 'agingHw')


def forget_keep(s):
    """self.json after "forget everything": only what his life can't lose"""
    s = s if isinstance(s, dict) else {}
    return {k: s[k] for k in FORGET_KEEPS_SELF if k in s}


def genesis_due(s, her_era, ledger):
    """the aging record is started only on his own self.json with a day 0, and only once"""
    if ledger is not None or her_era or not isinstance(s, dict):
        return False
    born = s.get('born')
    return isinstance(born, dict) and to_ms(born.get('at')) is not None
