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
DATE_CONFIRM_MS = 10 * 60000    # a Date far ahead is applied only when a second one this much later agrees
# the owner's birthday (DECISIONS ET): May 28. Every record starts with it; A0 is made from it
OWNER_BIRTHDAY = {'month': 5, 'day': 28, 'feb29': 'feb28', 'from': 'owner', 'via': 'DECISIONS ET',
                  'answeredAt': '2026-12-10T00:00:00.000-06:00'}
# the owner's chest and belly hair answer (DECISIONS GB ruling 1): yes
OWNER_CHEST = {'share': 1, 'answeredAt': '2026-12-10T00:00:00.000-06:00', 'via': 'DECISIONS GB'}
LIFE_MIN = 0.85
LIFE_MAX = 1.15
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


def genesis_birthday(stored, at_iso):
    """the birthday a record starts with: a valid stored one as it is, else the owner's (May 28), first set at the
    record's own start (as agemath.js genesisBirthday)"""
    if birthday_valid(stored):
        return _clone(stored)
    return dict(OWNER_BIRTHDAY, setAt=at_iso, firstSetAt=at_iso, corrected=0)


def _time_ok(ms):
    return fin(ms) and 0 <= ms <= MAX_MS


def birthday_set(cur, req, now_ms, born_ms):
    """the owner's birthday: the first setting (only an older build's record has none), then one correction within 24
    hours of the first setting that does not lower the age he says now. A correction is a new answer: from the owner,
    by the route, answered now. Only 'corrected' exactly 0 leaves the correction unused -> (status, birthday or None,
    error or None)"""
    if not _time_ok(now_ms):
        return 500, None, 'no time to date it by'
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
        return 200, {'month': month, 'day': day, 'feb29': feb29, 'from': 'owner', 'via': 'route', 'answeredAt': now,
                     'setAt': now, 'firstSetAt': now, 'corrected': 0}, None
    if int(cur['month']) == month and int(cur['day']) == day and _feb29_of(int(cur['month']), int(cur['day']), cur.get('feb29')) == feb29:
        return 200, cur, None
    first = to_ms(cur.get('firstSetAt') or cur.get('setAt'))
    c = cur.get('corrected')
    if not (fin(c) and c == 0):
        return 409, None, 'his birthday was already corrected once'
    if first is None or now_ms - first > CORRECT_WINDOW_MS:
        return 409, None, 'his birthday can only be corrected within 24 hours of setting it'
    # the age he says now can't be checked without his day 0: refused, never let through
    if not _time_ok(born_ms):
        return 500, None, "his day 0 can't be read, so the age he says can't be checked"
    if stated_age(now_ms, born_ms, want) < stated_age(now_ms, born_ms, cur):
        return 409, None, 'that would make him younger than the age he says now'
    return 200, {'month': month, 'day': day, 'feb29': feb29, 'from': 'owner', 'via': 'route', 'answeredAt': now,
                 'setAt': now, 'firstSetAt': cur.get('firstSetAt') or cur.get('setAt'), 'corrected': 1}, None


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
        set_at = to_ms(birthday.get('answeredAt') or birthday.get('firstSetAt') or birthday.get('setAt'))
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


# --- how his life goes: the life factor on a few forward-only rows (section 15.6.3) ----------------------------------

def life_factor(curves, rid, inputs):
    """f = clamp(1 + sum of k x (input - norm), 0.85, 1.15) over the inputs with data (as agemath.js lifeFactor)"""
    feeds = curves.get('lifeFeeds', {}).get(rid) if isinstance(curves.get('lifeFeeds'), dict) else None
    if not isinstance(feeds, dict):
        return 1
    s = 0
    for name, fd in feeds.items():
        v = inputs.get(name) if isinstance(inputs, dict) else None
        if not fin(v) or not isinstance(fd, dict) or not fin(fd.get('k')) or not fin(fd.get('norm')):
            continue
        s += fd['k'] * (v - fd['norm'])
    return min(LIFE_MAX, max(LIFE_MIN, 1 + s))


def aged_next(curves, rid, prev, p_last, p_now, a0, f):
    """one step of a row with a life factor: prev + the curve's own increase times f; never down (as agemath.js)"""
    frm = prev if fin(prev) and prev > 0 else 0
    if not fin(p_last) or not fin(p_now) or not fin(a0):
        return frm
    ff = min(LIFE_MAX, max(LIFE_MIN, f)) if fin(f) else 1
    c_last = amount(curves, rid, p_last, a0)
    c_now = amount(curves, rid, p_now, a0)
    if not c_now > c_last:
        return frm
    if ff == 1 and frm == c_last:
        return c_now
    return frm + (c_now - c_last) * ff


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


def clock_step(cur, wall_ms, net, high_ms=None):
    """-> (clock, event or None, capped). With a Date: trusted = Date, maxSeenMs moves on to Date + since, and a stored
    maxSeenMs more than a day past the later of Date + since and high_ms (the highest time the phone's own files vouch
    for) is capped there. With none: as today (as agemath.js clockStep)."""
    c = clock_clean(cur)
    w = math.floor(wall_ms) if fin(wall_ms) and 0 < wall_ms <= MAX_MS else None   # not a time: no reading
    nms = net_ms_of(net)
    ev = None
    capped = False
    if nms is not None:
        c['trustedMs'] = math.floor(net['dateMs'])
    bound = None
    if nms is not None:
        bound = math.floor(high_ms if fin(high_ms) and high_ms > nms else nms) + CLOCK_SLACK_MS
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


def _pending_of(p):
    if not isinstance(p, dict) or not fin(p.get('dateMs')) or not fin(p.get('netMs')):
        return None
    return {'dateMs': math.floor(p['dateMs']), 'netMs': p['netMs'],
            'wallMs': math.floor(p['wallMs']) if fin(p.get('wallMs')) else None}


def date_gate(net, est_ms, wall_ms, pending):
    """a Date more than a day ahead of the phone's own estimate is held until a second Date, at least 10 minutes later,
    agrees with it within a day (lead ruling FZ; as agemath.js dateGate) -> {netMs, held, pending, fresh}"""
    n = net_ms_of(net)
    p = _pending_of(pending)
    if n is None:
        return {'netMs': None, 'held': False, 'pending': p, 'fresh': False}
    if not (fin(est_ms) and est_ms > 0) or n <= est_ms + CLOCK_SLACK_MS:
        return {'netMs': n, 'held': False, 'pending': None, 'fresh': False}
    w = math.floor(wall_ms) if fin(wall_ms) and 0 < wall_ms <= MAX_MS else None
    if p:
        walls = w is not None and p['wallMs'] is not None
        gap = (n - p['netMs']) - (w - p['wallMs']) if walls else n - p['netMs']
        apart = w - p['wallMs'] if walls else math.floor(net['dateMs']) - p['dateMs']
        if abs(gap) <= CLOCK_SLACK_MS:
            if apart >= DATE_CONFIRM_MS:
                return {'netMs': n, 'held': False, 'pending': None, 'fresh': False}
            return {'netMs': None, 'held': True, 'pending': p, 'fresh': False}
    return {'netMs': None, 'held': True, 'pending': {'dateMs': math.floor(net['dateMs']), 'netMs': n, 'wallMs': w},
            'fresh': True}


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

def a0_for(born_ms, genesis_birthday_field):
    """A0, derived, never read from a file (lead ruling FZ): his exact age on day 0 by the owner's birthday. Only a
    record from an older build, whose genesis carries no birthday, was made at 22 exactly and keeps it (AG-1)."""
    return age_at_day0(born_ms, OWNER_BIRTHDAY if birthday_valid(genesis_birthday_field) else None)


def owner_seed():
    return {'chestBellyHair': dict(OWNER_CHEST, history=[dict(OWNER_CHEST)])}


def ledger_new(at, born_at, curves_sha, birthday=None, p=None, clock_ms=None, rebuilt=False):
    """genesis: day 0, A0 (derived), the owner's birthday first set at genesis, the curves' sha; birthday is the
    calendar one if the owner set one before genesis (as ledger.js ledgerNew)"""
    born_ms = to_ms(born_at)
    gb = genesis_birthday(None, at)
    a0 = a0_for(born_ms, gb)
    g = {'at': at, 'bornAt': born_at, 'A0': a0, 'birthday': gb, 'curves': curves_sha or None}
    if rebuilt:
        g['rebuilt'] = True
    g['hash'] = genesis_hash(g)
    p = p if fin(p) else a0
    clock_ms = clock_ms if fin(clock_ms) else born_ms
    return {'version': 1, 'genesis': g, 'birthday': _clone(birthday) if birthday_valid(birthday) else _clone(gb),
            'hw': {'P': p, 'clockMs': clock_ms, 'at': iso_of(clock_ms)}, 'use': {'since': at}, 'life': {'since': at},
            'aged': {}, 'lines': {}, 'milestones': [], 'told': {'birthdayN': [], 'notice': {}}, 'owner': owner_seed(),
            'chain': []}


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
# each: {from, bornAt, A0, hwP, clock, use, life, aged, owner, lines, ledger, birthday}. hwP is the raw hw.P field only;
# a ledger's chain is read in the merge once verified. A0 is only checked against his age on day 0, never taken.

def copy_from_ledger(ledger, frm='ledger'):
    if not isinstance(ledger, dict):
        return None
    g = ledger.get('genesis') if isinstance(ledger.get('genesis'), dict) else {}
    hw = ledger.get('hw') if isinstance(ledger.get('hw'), dict) else {}

    def obj(k):
        return ledger.get(k) if isinstance(ledger.get(k), dict) else None
    return {'from': frm, 'ledger': ledger, 'bornAt': g.get('bornAt'), 'A0': g.get('A0'), 'hwP': hw.get('P'), 'clock': None,
            'use': obj('use'), 'life': obj('life'), 'aged': obj('aged'), 'owner': obj('owner'), 'lines': obj('lines'),
            'birthday': ledger.get('birthday')}


def copy_from_self(s, frm='self'):
    if not isinstance(s, dict):
        return None
    hw = s.get('agingHw') if isinstance(s.get('agingHw'), dict) else {}
    born = s.get('born')
    return {'from': frm, 'ledger': None, 'bornAt': born.get('at') if isinstance(born, dict) else None,
            'A0': hw.get('A0'), 'hwP': hw.get('P'), 'clock': s.get('clock') if isinstance(s.get('clock'), dict) else None,
            'use': None, 'life': None, 'aged': None, 'owner': None, 'lines': None, 'birthday': None}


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
    return {'from': 'page', 'ledger': None, 'bornAt': None, 'A0': None, 'hwP': cache.get('P'), 'clock': None,
            'use': None, 'life': None, 'aged': None, 'owner': None, 'lines': None, 'birthday': None}


def last_verified_ms(ledger, check):
    """the latest time a verified ledger shows: genesis and every entry up to the first that fails"""
    if not isinstance(ledger, dict) or not check or not check.get('genesisOk'):
        return None
    t = to_ms(ledger['genesis'].get('at'))
    chain = ledger.get('chain') if isinstance(ledger.get('chain'), list) else []
    for e in chain[:check['good']]:
        a = to_ms(e.get('at')) if isinstance(e, dict) else None
        if a is not None and (t is None or a > t):
            t = a
    return t


def trust_high_of(copies, net_ms):
    """the highest trusted time this run, with a Date only: the Date, or, when both of the phone's own files show a
    later time, the earlier of the two (as ledger.js trustHighOf)"""
    if not fin(net_ms):
        return None
    main = next((c for c in copies if c and c.get('from') == 'ledger'), None)
    sc = next((c for c in copies if c and c.get('from') == 'self' and c.get('clock') is not None), None)
    last = None
    if main:
        chk = main.get('check') if isinstance(main.get('check'), dict) else verify_ledger(main['ledger'])
        last = last_verified_ms(main['ledger'], chk)
    self_max = clock_clean(sc['clock'])['maxSeenMs'] if sc else 0
    return max(net_ms, min(last, self_max)) if last is not None and self_max > 0 else net_ms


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


def _use_unit(k):
    return HOUR_MS if AU_KEY.match(k) or k == 'runH' else 0


LIFE_UNITS = {'stressH': HOUR_MS, 'sleepH': HOUR_MS, 'moveH': HOUR_MS, 'healthDays': DAY_MS}


def _life_unit(k):
    return LIFE_UNITS.get(k, 0)


def aged_row(curves, k):
    """a row that may carry an aged amount: one with life feeds in the curves"""
    lf = curves.get('lifeFeeds')
    return bool(isinstance(lf, dict) and isinstance(lf.get(k), dict) and row_of(curves, k))


def _by_answered(lst):
    return [e for _ms, _i, e in sorted(((to_ms(e['answeredAt']), i, e) for i, e in enumerate(lst)), key=lambda x: (x[0], x[1]))]


def merge_copies(copies_in, ctx):
    """bounds first (a failing value is dropped and logged), then the merge rule. A0 is derived, never taken from a
    copy. ctx and the ceiling (high, tEv, Pmax, Pkeep) as in ledger.js mergeCopies."""
    curves = ctx['curves']
    net = ctx.get('netMs') if fin(ctx.get('netMs')) else None
    epoch = ctx.get('epochMs') if fin(ctx.get('epochMs')) else AGING_EPOCH_MS
    # only a Date gives a time to stamp new things with (a new genesis, use.at)
    now_ms = None if net is None else ctx['nowMs'] if fin(ctx.get('nowMs')) else net
    repairs, held = [], []

    def drop(frm, what, value, why):
        repairs.append({'from': frm, 'what': what, 'value': value, 'why': why})
    copies = [c for f in ORDER for c in copies_in if c and c.get('from') == f]
    for c in copies:
        if c.get('ledger') is not None:
            c['check'] = c['check'] if isinstance(c.get('check'), dict) else verify_ledger(c['ledger'])
        else:
            c['check'] = None
    high = trust_high_of(copies, net)
    # day 0 may run up to a day past the highest trusted time; without a Date there is no upper check
    upper = high + CLOCK_SLACK_MS if high is not None else INF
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

    born_of = {}
    for c in copies:
        if c.get('bornAt') is not None:
            ms = to_ms(c['bornAt'])
            if ms is None or ms < epoch or ms > upper:
                drop(c['from'], 'bornAt', c['bornAt'], 'outside AGING_EPOCH..network date')
            else:
                born_of[id(c)] = ms
    main_ok = bool(main and main['check']['ok'] and id(main) in born_of)
    # aging.json's genesis verifies (whatever became of the chain after it): its day 0 is the record's own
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
        return {'bornAt': None, 'A0': None, 'P': None, 'Pmax': None, 'Pkeep': None, 'high': high, 'hwP': None,
                'pending': True, 'held': held, 'waiting': [], 'clock': None, 'use': None, 'life': None, 'aged': None,
                'owner': None, 'lines': None, 'birthday': None, 'told': None, 'milestones': [], 'ledger': None,
                'waits': False, 'repairs': repairs, 'diary': _diary(repairs), 'ask': ask, 'noBorn': True}
    for c in copies:
        if id(c) in born_of and born_of[id(c)] != born and not (restore_older and c['from'] not in PAPERS):
            drop(c['from'], 'bornAt', c['bornAt'], 'disagrees with day 0')

    def of_this_born(c):
        return bool(c and c.get('ledger') is not None and c['check']['genesisOk']
                    and to_ms(c['ledger']['genesis'].get('bornAt')) == born)
    papers_ledger = next((c for c in copies if c['from'] == 'papers'), None)

    # A0, derived (lead ruling FZ); a verified genesis whose stored A0 is not his age on day 0 by its own birthday is
    # not carried on (its day 0 and chain still count)
    a0_bad = set()
    for c in copies:
        if c.get('A0') is None or c.get('ledger') is None or not c['check']['genesisOk']:
            continue
        gms = to_ms(c['ledger']['genesis'].get('bornAt'))
        if not fin(c['A0']) or (gms is not None and not _near(c['A0'], a0_for(gms, c['ledger']['genesis'].get('birthday')))):
            a0_bad.add(id(c))
    order = [papers_ledger, main] if restore_older else [main, papers_ledger]
    a0_src = next((c for c in order if of_this_born(c) and id(c) not in a0_bad), None)
    a0 = a0_for(born, a0_src['ledger']['genesis'].get('birthday')) if a0_src else age_at_day0(born, OWNER_BIRTHDAY)
    for c in copies:
        a = c.get('A0')
        if a is None:
            continue
        if not fin(a) or a < A0_DAY0 or a >= A0_LIMIT:
            drop(c['from'], 'A0', a, 'outside [22, 23)')
            if c.get('ledger') is not None:
                a0_bad.add(id(c))
        elif c.get('ledger') is not None and not c['check']['genesisOk']:
            if not _near(a, a0):
                drop(c['from'], 'A0', a, 'its genesis does not verify')
        elif id(c) in a0_bad:
            drop(c['from'], 'A0', a, 'not his age on day 0 by its birthday')
        elif c.get('ledger') is not None:
            if of_this_born(c) and not _near(a, a0):
                drop(c['from'], 'A0', a, 'disagrees with his age on day 0')
                a0_bad.add(id(c))
        elif not _near(a, a0) and not (restore_older and c['from'] not in PAPERS):
            drop(c['from'], 'A0', a, 'disagrees with his age on day 0')
    own = main if of_this_born(main) else None      # the phone's own record

    # clocks: any stored maxSeenMs more than a day past the highest trusted time is capped there (logged)
    bound = math.floor(high) + CLOCK_SLACK_MS if high is not None else None
    clock = None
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
        clock = {'maxSeenMs': max(clock['maxSeenMs'], k['maxSeenMs']),
                 'trustedMs': max(clock['trustedMs'], k['trustedMs'])} if clock else k
    # without a Date: only as far as both of the phone's own files vouch (aging.json's chain + a day, self.json's clock)
    t_ev = None
    if net is None:
        own_last = last_verified_ms(own['ledger'], own['check']) if own else None
        own_t = own_last + DAY_MS if own_last is not None else None
        sc = next((c for c in copies if c['from'] == 'self' and c.get('clock') is not None), None)
        self_t = clock_clean(sc['clock'])['maxSeenMs'] if sc else 0
        if own_t is not None and self_t > 0:
            t_ev = min(own_t, self_t)

    t_net = net + PMAX_SLACK_MS if net is not None else None
    if high is not None:
        t_keep = high + CLOCK_SLACK_MS + PMAX_SLACK_MS
    else:
        t_keep = t_ev + PMAX_SLACK_MS if t_ev is not None else born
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

    offline = net is None
    hw_vals = []

    def take(c, what, v, log):
        if net is not None and v <= pmax:
            hw_vals.append(v)
        elif v <= pkeep:
            hw_vals.append(v)
            if net is not None:
                held.append({'from': c['from'], 'what': what, 'value': v})
        elif offline:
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

    # use and life: per key, no more than the time from day 0 to the copy's own save, and ahead of the verified
    # record by no more than the real time between the two saves (as ledger.js)
    def counters(field, unit_of, too_many, extra):
        base = main[field] if main_ok and not restore_older and isinstance(main.get(field), dict) else None
        base_at = None
        if base is not None:
            base_at = to_ms(base.get('at'))
            if base_at is None:
                mh = main['ledger'].get('hw') if isinstance(main['ledger'].get('hw'), dict) else {}
                base_at = to_ms(mh.get('at'))
        if base_at is not None and base_at > t_keep:
            base_at = t_keep
        out = {}
        since = None
        for c in copies:
            u = c.get(field)
            if not isinstance(u, dict):
                continue
            c_at = to_ms(u.get('at'))
            if c_at is None or c_at > t_keep:
                c_at = t_keep
            for k, v in u.items():
                if k == 'since':
                    s = to_ms(v)
                    if s is not None and (since is None or s < since):
                        since = s
                    continue
                if k == 'at':
                    continue
                what = field + '.' + k
                unit = unit_of(k)
                if not unit:
                    drop(c['from'], what, v, 'unknown key')
                    continue
                if not fin(v) or v < 0:
                    drop(c['from'], what, v, 'not a non-negative number')
                    continue
                if v > (c_at + PMAX_SLACK_MS - born) / unit:
                    if offline:
                        wait(c['from'], what, v)
                    else:
                        drop(c['from'], what, v, too_many)
                    continue
                if extra and extra(c, u, k, v):
                    continue
                b = base[k] if base is not None and fin(base.get(k)) else 0
                if base is not None and c is not main and base_at is not None and v > b \
                        and v - b > (abs(c_at - base_at) + PMAX_SLACK_MS) / unit:
                    if offline:
                        wait(c['from'], what, v)
                    else:
                        drop(c['from'], what, v, 'grew faster than real time')
                    continue
                out[k] = max(out.get(k, 0), v)
        out['since'] = iso_of(since) if since is not None else iso_of(born)
        if now_ms is not None:
            out['at'] = iso_of(now_ms)
        elif base_at is not None:
            out['at'] = iso_of(base_at)
        return out

    def run_cap(c, u, k, v):
        run_h = u.get('runH') if fin(u.get('runH')) and u.get('runH') > 0 else 0
        if k != 'runH' and v > run_h + PMAX_SLACK_MS / HOUR_MS:
            drop(c['from'], 'use.' + k, v, 'more than his running hours')
            return True
        return False
    use = counters('use', _use_unit, 'more hours than since day 0', run_cap)
    life = counters('life', _life_unit, 'more than the time since day 0', None)

    # aged (AG-6): each life-factor row's amount, from 0 to 1.15 x its curve at Pkeep
    aged = {}
    for c in copies:
        ag = c.get('aged')
        if not isinstance(ag, dict):
            continue
        for k, v in ag.items():
            if not aged_row(curves, k):
                drop(c['from'], 'aged.' + k, v, 'unknown row')
                continue
            if not fin(v) or v < 0:
                drop(c['from'], 'aged.' + k, v, 'not a non-negative number')
                continue
            if v > LIFE_MAX * amount(curves, k, pkeep, a0) + 1e-12:
                if offline:
                    wait(c['from'], 'aged.' + k, v)
                else:
                    drop(c['from'], 'aged.' + k, v, 'above 1.15 x its curve at Pmax')
                continue
            aged[k] = max(aged.get(k, 0), v)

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
                if offline:
                    wait(c['from'], 'lines.' + k, v)
                else:
                    drop(c['from'], 'lines.' + k, v, 'above its curve at Pmax x 1.6')
                continue
            lines[k] = max(lines.get(k, 0), v)

    # the owner's answers (DECISIONS GB): every readable answer any ledger copy carries (offline only the phone's own
    # record's), with a Date never one answered after the ceiling, and the seed; the latest answeredAt is current
    answers = [dict(OWNER_CHEST)]

    def answer(frm, e):
        a = to_ms(e.get('answeredAt')) if isinstance(e, dict) else None
        if not isinstance(e, dict) or not fin(e.get('share')) or e['share'] < 0 or e['share'] > 1 or a is None:
            drop(frm, 'owner.chestBellyHair', None, 'unreadable answer')
            return
        if not offline and a > t_keep:
            drop(frm, 'owner.chestBellyHair', e['answeredAt'], 'answered after real time')
            return
        x = {'share': e['share'], 'answeredAt': e['answeredAt'], 'via': e['via'] if isinstance(e.get('via'), str) else None}
        if not any(to_ms(y['answeredAt']) == a and y['share'] == x['share'] and y['via'] == x['via'] for y in answers):
            answers.append(x)
    for c in copies:
        if c.get('ledger') is None or not isinstance(c.get('owner'), dict) or (offline and c is not own):
            continue
        for k in c['owner']:
            if k != 'chestBellyHair':
                drop(c['from'], 'owner.' + k, None, 'unknown key')
        if 'chestBellyHair' not in c['owner']:
            continue
        ch = c['owner']['chestBellyHair']
        if not isinstance(ch, dict):
            drop(c['from'], 'owner.chestBellyHair', None, 'unreadable answer')
            continue
        if isinstance(ch.get('history'), list):
            for e in ch['history']:
                answer(c['from'], e)
        elif 'history' in ch:
            drop(c['from'], 'owner.chestBellyHair.history', None, 'not a list')
        answer(c['from'], {'share': ch.get('share'), 'answeredAt': ch.get('answeredAt'), 'via': ch.get('via')})
    history = _by_answered(answers)
    cur = history[-1]
    owner = {'chestBellyHair': {'share': cur['share'], 'answeredAt': cur['answeredAt'], 'via': cur['via'],
                                'history': history}}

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
    birthday = _clone(birthday)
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
    if offline and waiting:
        waits = True   # nothing is written while a value waits for a Date
    elif any(c.get('ledger') is not None for c in copies) or ctx.get('expectLedger'):
        def a0_ok(c):
            return of_this_born(c) and id(c) not in a0_bad and fin(c.get('A0')) and _near(c['A0'], a0)
        keep = None
        if restore_older:
            if a0_ok(papers_ledger):
                keep = papers_ledger
        elif a0_ok(main):
            keep = main
        elif a0_ok(papers_ledger):
            keep = papers_ledger
        if offline and keep is not own:
            keep = None    # offline only the phone's own verified record is carried on
        if keep:
            ledger = _clone(keep['ledger'])
            good = keep_good[id(keep)]
            ledger['chain'] = _clone(_chain_of(keep)[:good])
        elif not offline:
            ledger = ledger_new(iso_of(now_ms), iso_of(born), ctx.get('curvesSha'), birthday=birthday, rebuilt=True)
        else:
            waits = True
        if ledger:
            if not offline:
                t_ms = min(cmax if fin(cmax) and cmax > 0 else net, net)
            else:
                t_ms = to_ms(ledger['genesis'].get('at'))
                t_ms = born if t_ms is None else t_ms
                for e in ledger['chain']:
                    a = to_ms(e.get('at'))
                    if a is not None and a > t_ms:
                        t_ms = a
            # a lost calendar birthday falls back to genesis'; an older build's record with none anywhere gets the
            # owner's as its first setting, with a birthday entry (AG-1)
            seeded = False
            if not birthday and birthday_valid(ledger['genesis'].get('birthday')):
                birthday = _clone(ledger['genesis']['birthday'])
            if not birthday:
                birthday = genesis_birthday(None, iso_of(t_ms))
                seeded = True
            ledger['birthday'] = birthday
            ledger['hw'] = {'P': hw_p, 'clockMs': t_ms, 'at': iso_of(t_ms)}
            ledger['use'] = use
            ledger['life'] = life
            ledger['aged'] = aged
            ledger['lines'] = lines
            ledger['told'] = told
            ledger['milestones'] = milestones
            ledger['owner'] = owner
            last_p = ledger['chain'][-1]['P'] if ledger['chain'] else -INF
            e_p = max(hw_p, last_p)
            if restore_older:
                ledger = append(ledger, {'at': iso_of(t_ms), 'kind': 'restore', 'P': e_p, 'clockMs': t_ms, 'olderBorn': True})
            if repairs or (main and not main['check']['ok']):
                ledger = append(ledger, {'at': iso_of(t_ms), 'kind': 'repair', 'P': e_p, 'clockMs': t_ms,
                                         'found': ['%s %s: %s' % (r['from'], r['what'], r['why']) for r in repairs[:20]]})
            if seeded:
                ledger = append(ledger, {'at': iso_of(t_ms), 'kind': 'birthday', 'P': e_p, 'clockMs': t_ms,
                                         'month': birthday['month'], 'day': birthday['day'], 'corrected': 0, 'seeded': True})
            if e_p > hw_p:
                hw_p = e_p
                ledger['hw']['P'] = hw_p
    return {'bornAt': iso_of(born), 'A0': a0, 'P': p, 'Pmax': pmax, 'Pkeep': pkeep, 'high': high, 'hwP': hw_p,
            'pending': offline, 'held': held, 'waiting': waiting, 'clock': clock, 'use': use, 'life': life, 'aged': aged,
            'owner': owner, 'lines': lines, 'birthday': birthday, 'told': told, 'milestones': milestones,
            'ledger': ledger, 'waits': waits, 'repairs': repairs, 'diary': _diary(repairs), 'ask': ask}


def read_age(files, ctx):
    """one request on the server: the Date (held if it runs far ahead), clock, merge, genesis, tick -> {files: {ledger,
    self}, Pvis, floor, P, Pmax, pending, diary, ask, wrote, held, waiting, datePending, dateApplied}. files: {ledger,
    self, page?, papers?}; ctx: {wallMs, net, datePending?, curves, curvesSha, herEra?, birthday?, restore?}. As
    ledger.js readAge."""
    s0 = files.get('self')
    st = {'gate': None, 'gate_diary': []}

    def bail(why):
        gate = st['gate']
        r = {'files': {'ledger': files.get('ledger'), 'self': s0}, 'Pvis': None, 'floor': None, 'P': None, 'Pmax': None,
             'pending': True, 'diary': list(st['gate_diary']), 'ask': None, 'wrote': False, 'held': [], 'waiting': [],
             'datePending': gate['pending'] if gate else None,
             'dateApplied': bool(gate and gate['netMs'] is not None)}
        if why is not None:
            r['why'] = why
        return r
    if ctx.get('herEra'):
        return bail('her era')
    s = s0
    self_born_bad = None
    led = files.get('ledger')
    check = verify_ledger(led) if isinstance(led, dict) else None
    born = s.get('born') if isinstance(s, dict) else None
    if not isinstance(born, dict) or to_ms(born.get('at')) is None:
        g = led['genesis'] if check and check['genesisOk'] else None
        if not g or to_ms(g.get('bornAt')) is None:
            return bail('no day 0 yet')
        self_born_bad = {'value': None if not isinstance(s, dict) else born.get('at') if isinstance(born, dict) else born}
        s = s if isinstance(s, dict) else {}
    self_copy = copy_from_self(s)
    if self_born_bad:
        self_copy['bornAt'] = None
    ledger_copy = copy_from_ledger(led)
    if ledger_copy:
        ledger_copy['check'] = check
    copies = [c for c in [ledger_copy, self_copy] + copy_from_papers(files.get('papers'))
              + [copy_from_page(files.get('page'))] if c]

    # the Date, unless it runs far ahead of the phone's own estimate of now
    wall_ms = ctx.get('wallMs')
    wall = math.floor(wall_ms) if fin(wall_ms) and 0 < wall_ms <= MAX_MS else 0
    lv = last_verified_ms(led, check) if ledger_copy else None
    sb = to_ms(self_copy['bornAt'])
    smax = clock_clean(self_copy['clock'])['maxSeenMs']
    est = max(wall, sb if sb is not None else 0, min(lv, smax) if lv is not None and smax > 0 else 0)
    gate = date_gate(ctx.get('net'), est, wall_ms, ctx.get('datePending'))
    st['gate'] = gate
    if gate['fresh']:
        st['gate_diary'] = [{'kind': 'date_held', 'dateMs': gate['pending']['dateMs'], 'netMs': gate['pending']['netMs'],
                             'estMs': est}]
    nms = gate['netMs']
    net = ctx.get('net') if nms is not None else None
    high = trust_high_of(copies, nms)
    stored = None
    bound = math.floor(high) + CLOCK_SLACK_MS if high is not None else None
    for c in copies:
        if c.get('clock') is None:
            continue
        k = clock_clean(c['clock'])
        if bound is not None:
            k['maxSeenMs'] = min(k['maxSeenMs'], bound)
            k['trustedMs'] = min(k['trustedMs'], bound)
        stored = {'maxSeenMs': max(stored['maxSeenMs'], k['maxSeenMs']),
                  'trustedMs': max(stored['trustedMs'], k['trustedMs'])} if stored else k
    clock, ev, _capped = clock_step(stored, wall_ms, net, high)
    first = led is None and not isinstance(s.get('agingHw'), dict)
    m = merge_copies(copies, {'curves': ctx['curves'], 'curvesSha': ctx.get('curvesSha'), 'netMs': nms, 'nowMs': nms,
                              'clockMaxMs': clock['maxSeenMs'], 'expectLedger': not first,
                              'birthday': ctx.get('birthday'), 'restore': ctx.get('restore'),
                              'selfBornBad': self_born_bad})
    m_diary = list(st['gate_diary']) + list(m['diary'])
    if m['ask']:
        r = bail(None)
        r['ask'] = m['ask']
        return r
    if m.get('noBorn'):
        return dict(bail('no day 0 inside its bounds'), diary=m_diary)
    if m['waiting']:
        # no Date this run, and a copy above what the phone's own files vouch for: it waits, nothing is written
        hw_waits = any(w['what'] in ('hw.P', 'chain') for w in m['waiting'])
        return dict(bail('waits for a Date'), Pvis=None if hw_waits else m['hwP'], floor=m['hwP'], diary=m_diary,
                    waiting=m['waiting'])
    ledger = m['ledger']
    if not ledger and nms is None:
        # no Date this run and no verified record to carry on: a new genesis waits for the first Date
        return dict(bail('genesis waits for a Date'), Pvis=m['hwP'], floor=m['hwP'], diary=m_diary, held=m['held'])
    t_ms = min(clock['maxSeenMs'], nms) if nms is not None else None
    if not ledger:
        ledger = ledger_new(iso_of(nms), m['bornAt'], ctx.get('curvesSha'), birthday=m['birthday'], p=m['hwP'],
                            clock_ms=t_ms)
        ledger['hw']['P'] = max(ledger['hw']['P'], m['hwP'])
    diary = list(m_diary)
    if ev:
        diary.append({'kind': ev, 'phoneMs': math.floor(wall_ms), 'clockMs': clock['maxSeenMs']})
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
            'held': m['held'], 'waiting': [], 'datePending': gate['pending'], 'dateApplied': nms is not None}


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
    if not isinstance(ledger, dict) or not isinstance(ledger.get('genesis'), dict) or not isinstance(ledger.get('hw'), dict) \
            or not isinstance(ledger.get('chain'), list):
        return 500, ledger, 'no aging record'
    born_ms = to_ms(ledger['genesis'].get('bornAt'))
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


def set_chest_belly_hair(ledger, req, now_ms):
    """the owner's chest and belly hair answer: a share from 0 (no) to 1 (yes), or True / False, joins the history
    dated now, by the route; the latest answeredAt is current (as ledger.js setChestBellyHair) -> (status, ledger,
    error)"""
    if not _time_ok(now_ms):
        return 500, ledger, 'no time to date it by'
    r = req if isinstance(req, dict) else {}
    share = r.get('share')
    share = 1 if share is True else 0 if share is False else share
    if not fin(share) or share < 0 or share > 1:
        return 400, ledger, 'a share from 0 (no) to 1 (yes)'
    L = _clone(ledger)
    o = L.get('owner') if isinstance(L.get('owner'), dict) else {}
    cur = o['chestBellyHair'] if isinstance(o.get('chestBellyHair'), dict) else owner_seed()['chestBellyHair']
    lst = [e for e in (cur.get('history') if isinstance(cur.get('history'), list) else [])
           if isinstance(e, dict) and fin(e.get('share')) and 0 <= e['share'] <= 1 and to_ms(e.get('answeredAt')) is not None]
    lst.append({'share': share, 'answeredAt': iso_of(now_ms), 'via': 'route'})
    history = _by_answered(lst)
    last = history[-1]
    L['owner'] = dict(o, chestBellyHair={'share': last['share'], 'answeredAt': last['answeredAt'], 'via': last['via'],
                                         'history': history})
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
