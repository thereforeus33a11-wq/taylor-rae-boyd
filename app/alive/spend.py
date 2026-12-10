"""What he costs today, per host (A2). Prices come from js/brains.js (the one table; serve.py parses its JSON). Each
reply is settled from Venice's `usage` (cached prompt tokens at the cache price), or estimated from characters when no
usage came back (marked est). The day turns over at the phone's local midnight. The runner's calls stop at the owner's
closed-app cap (house.closed.capUsd), except the owner's lane: the turn answering a message they sent from the
notification carries its input id and gets up to 3 calls past the cap.

The meter (hands slice 1, design 13.3): every call, from the page or the runner, goes in one of two lanes. The owner's
lane is a call carrying X-Taylor-Input with a valid id: a message they sent from the notification (the inbox) or an id
the page minted for something they said or typed (POST /api/meter/owner-input); each id gives 3 calls within 30
minutes. Everything else is his own lane, the condenser included. While the Hourly cost breaker is on, his lane stops
(429 {error: 'meter', lane: 'his', until}) past the page's hourly cap plus 10 brain calls in any hour, past
house.hands.spendPerHourCents in any hour or spendPerDayCents in the day, or under balanceFloorCents of Venice balance
when the house can read it; the owner's lane is never stopped below 200 brain calls an hour (or 20 above the page's
ceiling for turns addressed to him, when that is higher). With the breaker off, neither lane has a ceiling. The meter
stops brain calls only: a voice or a listen follows a turn that went through."""
import json
import os
import re
import threading
import time
import urllib.error
import urllib.request

OWNER_PASS = 3
OWNER_PASS_MS = 30 * 60_000
HOUSE_NOTE = ("Taylor's own moments with the app closed are done for today (%s of %s USD). He still answers you. "
              "Raise it in Settings.")

MINUTE_MS = 60_000
HOUR_MS = 60 * MINUTE_MS
LANES = ('his', 'owner')
PAGE_CAP = 120               # serve.py BREAKER_DEFAULT: the page's hourly cap when the owner set no number
HIS_OVER_PAGE = 10           # his lane: the page's cap plus this many brain calls an hour
OWNER_FLOOR = 200            # the owner's lane is never stopped below this many brain calls an hour
OWNER_OVER_PAGE = 20         # ... or this many above the page's ceiling for turns addressed to him (1.5 x its cap)
HANDS_MONEY = {'spendPerHourCents': (60, 0, 1000), 'spendPerDayCents': (300, 0, 5000),
               'balanceFloorCents': (200, 0, 10000)}     # house.hands: (default, lowest, highest)
BALANCE_EVERY_MS = 10 * MINUTE_MS     # the balance is read at most this often
BALANCE_GOOD_MS = 30 * MINUTE_MS      # a reading older than this is unreadable
BALANCE_PATH = '/api_keys/rate_limits'
MINTED_MAX = 500
KIND_RE = re.compile(r'^[a-z]{1,16}$')
_UNSET = object()

ROUTES = (
    ('GET', '/api/spend', 'r_spend', {}),
    ('GET', '/api/meter', 'r_meter', {'pair': True}),
    ('POST', '/api/meter/owner-input', 'r_owner_input', {'fenced': True}),
)


def hands_money(house, key):
    """house.hands' spend ceilings and floor, in cents: the owner's whole number in range, else the default."""
    d, lo, hi = HANDS_MONEY[key]
    hb = house.get('hands') if isinstance(house, dict) else None
    v = hb.get(key) if isinstance(hb, dict) else None
    if isinstance(v, int) and not isinstance(v, bool) and lo <= v <= hi:
        return v
    return d


def page_cap(api, house):
    """The page's hourly cap of brain calls (None with the Hourly cost breaker off)."""
    c = api.breaker_cap(house)
    if c == float('inf'):
        return None
    return c if isinstance(c, int) and not isinstance(c, bool) else PAGE_CAP


def lane_caps(cap):
    """The page's cap -> (his lane's brain calls an hour, the owner's lane's)."""
    return cap + HIS_OVER_PAGE, max(OWNER_FLOOR, -(-cap * 3 // 2) + OWNER_OVER_PAGE)


def find_usd(o):
    """The USD balance anywhere in Venice's rate_limits answer, as a float, or None."""
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(k, str) and k.upper() == 'USD' and isinstance(v, (int, float, str)) and not isinstance(v, bool):
                try:
                    return float(v)
                except ValueError:
                    return None
            x = find_usd(v)
            if x is not None:
                return x
    elif isinstance(o, list):
        for v in o:
            x = find_usd(v)
            if x is not None:
                return x
    return None


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """The balance read carries the key: it never follows a redirect anywhere."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _minute(ms):
    return int(ms) - int(ms) % MINUTE_MS


def _live(rows, now):
    """[[minute, n]] rows still inside the hour (a row counts for a full hour after its minute ends)."""
    return [r for r in rows if isinstance(r, list) and len(r) == 2 and now < r[0] + HOUR_MS + MINUTE_MS]


def _bump(rows, now, n):
    m = _minute(now)
    if rows and rows[-1][0] == m:
        rows[-1][1] = round(rows[-1][1] + n, 8)
    else:
        rows.append([m, n])
    return rows


def _until_under(rows, limit, now):
    """When the hour's total, now at or over limit, drops under it: the end of the row that takes it under."""
    total = sum(r[1] for r in rows)
    for r in rows:
        if total < limit:
            break
        total -= r[1]
        if total < limit:
            return r[0] + HOUR_MS + MINUTE_MS
    return None


def read_prices(root):
    """js/brains.js: {model: {in, out, cacheRead}} and OTHER_PRICES."""
    try:
        with open(os.path.join(root, 'js', 'brains.js'), encoding='utf-8') as f:
            t = f.read()
    except OSError:
        return {}, {}
    blocks = re.findall(r'/\*JSON\*/(.*?)/\*END\*/', t, re.S)
    brains, other = {}, {}
    try:
        for b in json.loads(blocks[0]) if blocks else []:
            if isinstance(b, dict) and isinstance(b.get('id'), str):
                brains[b['id']] = {k: b[k] for k in ('in', 'out', 'cacheRead') if isinstance(b.get(k), (int, float))}
        if len(blocks) > 1:
            other = json.loads(blocks[1])
    except ValueError:
        pass
    return brains, other if isinstance(other, dict) else {}


def chat_cost(prices, model, usage=None, chars_in=0, chars_out=0):
    """-> (usd, est). usage: Venice's (prompt_tokens, completion_tokens, prompt_tokens_details.cached_tokens)."""
    p = prices.get(model)
    est = False
    if not p:
        p = next(iter(prices.values()), {'in': 0.33, 'out': 1.32})
        est = True
    pin, pout = float(p.get('in') or 0), float(p.get('out') or 0)
    pcache = float(p['cacheRead']) if isinstance(p.get('cacheRead'), (int, float)) else pin
    if isinstance(usage, dict) and isinstance(usage.get('prompt_tokens'), (int, float)):
        prompt = float(usage.get('prompt_tokens') or 0)
        comp = float(usage.get('completion_tokens') or 0)
        det = usage.get('prompt_tokens_details') if isinstance(usage.get('prompt_tokens_details'), dict) else {}
        cached = min(prompt, float(det.get('cached_tokens') or 0))
        return ((prompt - cached) * pin + cached * pcache + comp * pout) / 1e6, est
    return ((chars_in / 4.09) * pin + (chars_out / 4.0) * pout) / 1e6, True


class StreamMeter:
    """Reads a chat stream as it passes: the last chunk carrying `usage`, and the characters of what came."""

    def __init__(self):
        self.buf = b''
        self.usage = None
        self.chars = 0
        self.text = ''
        self.search = []

    def feed(self, chunk):
        if not chunk:
            return
        self.buf += chunk
        while b'\n' in self.buf:
            line, self.buf = self.buf.split(b'\n', 1)
            line = line.strip()
            if not line.startswith(b'data:'):
                continue
            data = line[5:].strip()
            if not data or data == b'[DONE]':
                continue
            try:
                j = json.loads(data.decode('utf-8', 'replace'))
            except ValueError:
                continue
            if not isinstance(j, dict):
                continue
            if isinstance(j.get('usage'), dict):
                self.usage = j['usage']
            self.search += search_results(j)
            for c in j.get('choices') or []:
                d = (c or {}).get('delta') or (c or {}).get('message') or {}
                for k in ('content', 'reasoning_content'):
                    if isinstance(d.get(k), str):
                        self.chars += len(d[k])
                        if k == 'content' and len(self.text) < 20000:
                            self.text += d[k]


def search_results(j):
    """Venice's web search results in a reply (or a stream chunk): [{title, url, content}]."""
    if not isinstance(j, dict):
        return []
    out = j.get('venice_search_results')
    if not isinstance(out, list):
        vp = j.get('venice_parameters') if isinstance(j.get('venice_parameters'), dict) else {}
        out = vp.get('web_search_citations')
    return [x for x in out if isinstance(x, dict)] if isinstance(out, list) else []


class Spend:
    def __init__(self, api):
        self.api = api
        self.lock = threading.RLock()
        self.prices, self.other = read_prices(api.ROOT)
        self._here = threading.local()     # the lane gate gave this request, read back by its settle
        self._his_called = False           # a brain call of his since the last balance reading
        self._halt = threading.Event()
        self._loop = None
        self.balance_every_s = BALANCE_EVERY_MS / 1000.0

    def _day(self, now=None):
        now = self.api.now_ms() if now is None else now
        return time.strftime('%Y-%m-%d', time.localtime(now / 1000))

    def _load(self, now=None):
        s = self.api.read_json(self.api.dp('spend.json'))
        day = self._day(now)
        if not isinstance(s, dict) or s.get('day') != day:
            keep = s.get('houseNoteDay') if isinstance(s, dict) else None
            meter = s.get('meter') if isinstance(s, dict) else None     # the hour and the ids run across midnight
            s = {'day': day, 'page': 0.0, 'runner': 0.0, 'est': False, 'inputs': {}, 'houseNoteDay': keep}
            if isinstance(meter, dict):
                s['meter'] = meter
        s.setdefault('inputs', {})
        return s

    def _meter(self, s, now):
        """spend.json's meter part, pruned to what still counts: {calls, hour} per lane ([[minute, n]] rows), the
        day's spend per lane, the minted ids, each id's uses, the balance reading and the refusals already noted."""
        m = s.get('meter') if isinstance(s.get('meter'), dict) else {}
        out = {}
        for key in ('calls', 'hour'):
            d = m.get(key) if isinstance(m.get(key), dict) else {}
            out[key] = {ln: _live(d.get(ln) if isinstance(d.get(ln), list) else [], now) for ln in LANES}
        days = s.get('lanes') if isinstance(s.get('lanes'), dict) else {}
        s['lanes'] = {ln: float(days.get(ln) or 0.0) for ln in LANES}
        minted = m.get('minted') if isinstance(m.get('minted'), dict) else {}
        out['minted'] = {k: v for k, v in minted.items()
                         if isinstance(v, dict) and isinstance(v.get('at'), (int, float)) and now - v['at'] <= OWNER_PASS_MS}
        uses = m.get('uses') if isinstance(m.get('uses'), dict) else {}
        out['uses'] = {k: v for k, v in uses.items()
                       if isinstance(v, list) and len(v) == 2 and now - v[1] <= OWNER_PASS_MS}
        out['balance'] = m.get('balance') if isinstance(m.get('balance'), dict) else {}
        out['noted'] = {k: v for k, v in (m.get('noted') or {}).items() if isinstance(v, (int, float)) and v > now} \
            if isinstance(m.get('noted'), dict) else {}
        s['meter'] = out
        return out

    def _save(self, s):
        with self.api.LOCK:
            self.api.write_json(self.api.dp('spend.json'), s)

    def today(self, host):
        with self.lock:
            return float(self._load().get(host) or 0.0)

    def cap(self, house=None):
        h = house or self.api.load_house()
        c = (h.get('closed') or {}).get('capUsd')
        return float(c) if isinstance(c, (int, float)) and not isinstance(c, bool) else 0.5

    def add(self, host, usd, est=False, lane=_UNSET, call=False):
        """Count a cost: to the host's day (as before) and to the lane's hour and day. lane: the one gate gave this
        request (his when no gate ran); call: a brain call, counted in the lane's calls an hour."""
        host = 'runner' if host == 'runner' else 'page'
        if lane is _UNSET:
            lane = self._take_lane()
        lane = lane if lane in LANES else 'his'
        usd = max(0.0, float(usd))
        with self.lock:
            now = self.api.now_ms()
            s = self._load(now)
            m = self._meter(s, now)
            before = float(s.get(host) or 0)
            s[host] = round(before + usd, 8)
            if est:
                s['est'] = True
            s['lanes'][lane] = round(s['lanes'][lane] + usd, 8)
            _bump(m['hour'][lane], now, usd)
            if call:
                _bump(m['calls'][lane], now, 1)
                if lane == 'his':
                    self._his_called = True
            self._save(s)
            after = s[host]
        if host == 'runner':
            # (verify fix) the house says it when his own call crosses the cap, not only on the next refused call
            try:
                cap = self.cap()
                if before < cap <= after:
                    self.house_note(after, cap)
            except Exception:  # noqa: BLE001 - the note never breaks a settle
                pass
        return after

    def settle(self, host, model, usage=None, chars_in=0, chars_out=0, search=False):
        usd, est = chat_cost(self.prices, model, usage, chars_in, chars_out)
        if search:
            usd += float(self.other.get('webSearchPerCall') or 0.01)
            est = est or bool(self.other.get('est'))
        return self.add(host, usd, est, call=True)

    def settle_speech(self, host, chars):
        return self.add(host, chars * float(self.other.get('speechPer1MChars') or 15.0) / 1e6, bool(self.other.get('est')))

    def settle_transcribe(self, host, seconds, est=True):
        return self.add(host, seconds / 60.0 * float(self.other.get('transcribePerMin') or 0.006), est)

    def owner_pass(self, input_id):
        """The owner's lane: a message they sent (in the inbox, at most 30 min old) gets up to 3 calls past the cap."""
        if not isinstance(input_id, str) or not input_id.strip():
            return False
        input_id = input_id.strip()[:40]
        notify = getattr(self.api.alive, 'notify', None)
        item = notify.inbox_item(input_id) if notify else None
        if not item or self.api.now_ms() - int(item.get('at') or 0) > OWNER_PASS_MS:
            return False
        with self.lock:
            s = self._load()
            n = int(s['inputs'].get(input_id) or 0)
            if n >= OWNER_PASS:
                return False
            s['inputs'][input_id] = n + 1
            self._save(s)
        return True

    def gate(self, host, headers, house=None, kind=None):
        """Before any call goes to Venice, from the page or the runner: None (go) or the 429 body. First the runner's
        closed cap (unchanged), then the meter. kind: 'chat' (a brain call; also what None means), 'speech' or
        'transcribe' (counted in the lane, never stopped by the meter)."""
        self._here.lane = None
        house = house or self.api.load_house()
        if host == 'runner':
            closed = self._closed_gate(headers, house)
            if closed:
                return closed
        iid = headers.get('X-Taylor-Input') if headers is not None else None
        lane = 'owner' if self.lane_ok(iid) else 'his'
        if kind not in ('speech', 'transcribe'):
            refused = self.meter_gate(lane, house)
            if refused:
                return refused
        if lane == 'owner' and not self._use(iid):
            lane = 'his'        # its 3 calls went while this one waited: his lane, checked as his
            if kind not in ('speech', 'transcribe'):
                refused = self.meter_gate(lane, house)
                if refused:
                    return refused
        self._here.lane = lane
        return None

    def _closed_gate(self, headers, house):
        cap, spent = self.cap(house), self.today('runner')
        if spent < cap:
            return None
        if self.owner_pass(headers.get('X-Taylor-Input') if headers is not None else None):
            return None
        self.house_note(spent, cap)
        return {'error': 'closed cap', 'spent': round(spent, 4), 'cap': cap}

    def _take_lane(self):
        lane = getattr(self._here, 'lane', None)
        self._here.lane = None
        return lane

    # --- the meter: two lanes (design 13.3) -------------------------------------------------------------------------
    def lane_ok(self, input_id):
        """Is this an owner-lane id with a call left: an inbox message or a minted id, at most 30 min old, used
        fewer than 3 times."""
        if not isinstance(input_id, str) or not input_id.strip():
            return False
        input_id = input_id.strip()[:40]
        now = self.api.now_ms()
        with self.lock:
            s = self._load(now)
            m = self._meter(s, now)
            if input_id in m['minted']:
                at = m['minted'][input_id]['at']
            else:
                notify = getattr(self.api.alive, 'notify', None)
                item = notify.inbox_item(input_id) if notify else None
                if not item:
                    return False
                at = int(item.get('at') or 0)
            if now - at > OWNER_PASS_MS:
                return False
            return int((m['uses'].get(input_id) or [0])[0]) < OWNER_PASS

    def _use(self, input_id):
        input_id = input_id.strip()[:40]
        now = self.api.now_ms()
        with self.lock:
            s = self._load(now)
            m = self._meter(s, now)
            n, first = m['uses'].get(input_id) or [0, now]
            if n >= OWNER_PASS:
                return False
            m['uses'][input_id] = [n + 1, first]
            self._save(s)
        return True

    def meter_gate(self, lane, house, now=None):
        """None, or the 429 body: the lane's ceiling it is past, and until when."""
        cap = page_cap(self.api, house)
        if cap is None:
            return None                 # the Hourly cost breaker is off: no ceilings
        now = self.api.now_ms() if now is None else now
        his_calls, owner_calls = lane_caps(cap)
        with self.lock:
            s = self._load(now)
            m = self._meter(s, now)
            day_his = s['lanes']['his']
        why, until = None, None
        if lane == 'owner':
            rows = m['calls']['owner']
            if sum(r[1] for r in rows) >= owner_calls:
                why, until = 'calls', _until_under(rows, owner_calls, now)
        else:
            rows = m['calls']['his']
            hour_usd = hands_money(house, 'spendPerHourCents') / 100.0
            day_usd = hands_money(house, 'spendPerDayCents') / 100.0
            floor = hands_money(house, 'balanceFloorCents')
            bal = self.balance(now)
            if sum(r[1] for r in rows) >= his_calls:
                why, until = 'calls', _until_under(rows, his_calls, now)
            elif sum(r[1] for r in m['hour']['his']) >= hour_usd:
                why, until = 'hour', _until_under(m['hour']['his'], hour_usd, now) if hour_usd > 0 else None
            elif day_his >= day_usd:
                why, until = 'day', self._midnight(now)
            elif floor > 0 and bal is not None and bal < floor:
                until = int(m['balance'].get('at') or now) + BALANCE_EVERY_MS
                while until <= now:            # the reading after that one failed: the loop tries again 10 min on
                    until += BALANCE_EVERY_MS
                why = 'floor'
        if why is None:
            return None
        self._note(lane, why, until, now)
        return {'error': 'meter', 'lane': lane, 'why': why, 'until': until}

    def _midnight(self, now):
        t = time.localtime(now / 1000)
        start = time.mktime((t.tm_year, t.tm_mon, t.tm_mday, 0, 0, 0, 0, 0, -1))
        nxt = time.localtime(start + 36 * 3600)        # past any DST hour, then back to its midnight
        return int(time.mktime((nxt.tm_year, nxt.tm_mon, nxt.tm_mday, 0, 0, 0, 0, 0, -1)) * 1000)

    def _note(self, lane, why, until, now):
        """One diary line per refusal window (the page says it to him and the owner)."""
        key = lane + ':' + why
        with self.lock:
            s = self._load(now)
            m = self._meter(s, now)
            if key in m['noted']:
                return
            m['noted'][key] = until if isinstance(until, (int, float)) else now + HOUR_MS
            self._save(s)
        self.api.diary({'kind': 'meter', 'at': now, 'lane': lane, 'why': why, 'until': until})

    def mint(self, kind='say', at=None):
        """An owner input the page saw (the time and the kind, never the words) -> its id, 'p-' + 16 hex."""
        now = self.api.now_ms()
        iid = 'p-' + os.urandom(8).hex()
        with self.lock:
            s = self._load(now)
            m = self._meter(s, now)
            if len(m['minted']) >= MINTED_MAX:
                for k in sorted(m['minted'], key=lambda k: m['minted'][k]['at'])[:len(m['minted']) - MINTED_MAX + 1]:
                    del m['minted'][k]
            m['minted'][iid] = {'at': now, 'kind': kind}
            self._save(s)
        return iid

    # --- the balance floor ------------------------------------------------------------------------------------------
    def balance(self, now=None):
        """The Venice balance in cents from the last good reading (at most 30 min old), or None (unreadable)."""
        now = self.api.now_ms() if now is None else now
        with self.lock:
            b = self._meter(self._load(now), now)['balance']
        c, at = b.get('cents'), b.get('at')
        if isinstance(c, (int, float)) and isinstance(at, (int, float)) and now - at <= BALANCE_GOOD_MS:
            return c
        return None

    def balance_wanted(self, house=None):
        """A reading is worth taking: the floor applies (breaker on, floor above 0), there is a key, Venice is reached
        over https (the key never goes over plain http), and either his lane made a brain call since the last reading
        or the last reading kept (of any age) is under the floor. The floor's own refusals never reach a settle, so
        while it stops his lane the reading is still taken every 10 minutes: it stays good, the floor keeps holding,
        a failed reading is tried again 10 minutes on, and a top-up opens his lane at the next reading."""
        house = house or self.api.load_house()
        floor = hands_money(house, 'balanceFloorCents')
        if page_cap(self.api, house) is None or floor <= 0:
            return False
        if not self._his_called:
            now = self.api.now_ms()
            with self.lock:
                c = self._meter(self._load(now), now)['balance'].get('cents')
            if not isinstance(c, (int, float)) or c >= floor:
                return False
        return str(self.api.CFG.venice).startswith('https://') and bool(self.api.venice_key())

    def start(self):
        """At serve.py's start: the balance is read in the background, every 10 minutes of the server's own uptime at
        most (the first one 10 minutes in), only while it is wanted."""
        if self._loop is not None:
            return
        self._halt.clear()
        self._loop = threading.Thread(target=self._balance_loop, name='balance', daemon=True)
        self._loop.start()

    def stop(self):
        self._halt.set()
        self._loop = None

    def _balance_loop(self):
        while not self._halt.wait(self.balance_every_s):
            try:
                self.balance_tick()
            except Exception:  # noqa: BLE001 - the loop never stops on a bad reading
                pass

    def balance_tick(self):
        """One turn of the background loop: a reading when one is wanted (the cents, or None)."""
        if not self.balance_wanted():
            return None
        self._his_called = False
        return self.read_balance()

    def fetch_balance(self):
        """Venice's rate_limits -> the USD balance, or None. The key goes in the header here and nowhere else."""
        k = self.api.venice_key()
        if not k:
            return None
        req = urllib.request.Request(self.api.CFG.venice + BALANCE_PATH, headers={'Authorization': 'Bearer ' + k},
                                     method='GET')
        try:
            with urllib.request.build_opener(_NoRedirect).open(req, timeout=20) as r:
                if r.status != 200:
                    return None
                j = json.loads(r.read(200_000).decode('utf-8', 'replace'))
        except (urllib.error.URLError, OSError, ValueError):
            return None
        return find_usd(j.get('data', j) if isinstance(j, dict) else j)

    def read_balance(self):
        """One reading, kept in cents with its time; a failed one leaves the last good reading to age out."""
        try:
            usd = self.fetch_balance()
        except Exception:  # noqa: BLE001 - a reading never breaks anything
            usd = None
        if usd is None:
            return None
        now = self.api.now_ms()
        with self.lock:
            s = self._load(now)
            m = self._meter(s, now)
            m['balance'].update(cents=round(usd * 100, 2), at=now)
            self._save(s)
        return m['balance']['cents']

    def snapshot(self, house=None):
        """Both lanes, the hour and the day, with their ceilings (for the owner)."""
        house = house or self.api.load_house()
        now = self.api.now_ms()
        with self.lock:
            s = self._load(now)
            m = self._meter(s, now)
            lanes = dict(s['lanes'])
        cap = page_cap(self.api, house)
        his_calls, owner_calls = lane_caps(cap) if cap is not None else (None, None)
        bal = self.balance(now)
        on = cap is not None
        out = {'day': s['day'], 'breaker': 'on' if on else 'off', 'est': bool(s.get('est')),
               'balanceCents': bal if bal is not None else 'unreadable',
               'balanceFloorCents': hands_money(house, 'balanceFloorCents') if on else None}
        for ln in LANES:
            out[ln] = {'callsHour': int(sum(r[1] for r in m['calls'][ln])),
                       'spendHourCents': round(sum(r[1] for r in m['hour'][ln]) * 100, 2),
                       'spendDayCents': round(lanes[ln] * 100, 2)}
        out['his'].update(callsCap=his_calls,
                          spendHourCapCents=hands_money(house, 'spendPerHourCents') if on else None,
                          spendDayCapCents=hands_money(house, 'spendPerDayCents') if on else None)
        out['owner'].update(callsCap=owner_calls)
        return out

    def house_note(self, spent, cap):
        """The house (not him) says once a day that his own closed moments are done."""
        with self.lock:
            s = self._load()
            if s.get('houseNoteDay') == s['day']:
                return False
            s['houseNoteDay'] = s['day']
            self._save(s)
        notify = getattr(self.api.alive, 'notify', None)
        if notify:
            fmt = '%.2f' if cap >= 0.01 else '%.4f'
            notify.house(HOUSE_NOTE % (fmt % min(spent, cap), fmt % cap))
        self.api.diary({'kind': 'closed_cap', 'at': self.api.now_ms(), 'cap': cap})
        return True

    def view(self):
        with self.lock:
            s = self._load()
        return {'day': s['day'], 'page': round(float(s.get('page') or 0), 4),
                'runner': round(float(s.get('runner') or 0), 4), 'cap': self.cap(), 'est': bool(s.get('est'))}

    def r_spend(self, h, q):
        return 200, self.view()

    def r_meter(self, h, q):
        ok = getattr(self.api, 'owner_ok', None)
        if not callable(ok) or not ok(h):
            return 403, {'error': 'pair'}
        return 200, self.snapshot()

    def r_owner_input(self, h, body):
        """{at, kind} -> {id}. Only the page mints (the runner's owner input is the inbox's id)."""
        if self.api.alive.lease.host_of(h.headers) == 'runner':
            return 403, {'error': 'the page mints owner inputs'}
        if not isinstance(body, dict):
            return 400, {'error': 'expected an object'}
        kind = body.get('kind', 'say')
        if not isinstance(kind, str) or not KIND_RE.match(kind):
            return 400, {'error': 'kind is a short word'}
        return 200, {'id': self.mint(kind)}


def init(api):
    return Spend(api)
