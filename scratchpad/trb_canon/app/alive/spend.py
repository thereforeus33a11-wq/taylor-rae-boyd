"""What he costs today, per host (A2). Prices come from js/brains.js (the one table; serve.py parses its JSON). Each
reply is settled from Venice's `usage` (cached prompt tokens at the cache price), or estimated from characters when no
usage came back (marked est). The day turns over at the phone's local midnight. The runner's calls stop at the owner's
closed-app cap (house.closed.capUsd), except the owner's lane: the turn answering a message they sent from the
notification carries its input id and gets up to 3 calls past the cap."""
import json
import os
import re
import threading
import time

OWNER_PASS = 3
OWNER_PASS_MS = 30 * 60_000
HOUSE_NOTE = ("Taylor's own moments with the app closed are done for today (%s of %s USD). He still answers you. "
              "Raise it in Settings.")

ROUTES = (
    ('GET', '/api/spend', 'r_spend', {}),
)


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

    def _day(self, now=None):
        now = self.api.now_ms() if now is None else now
        return time.strftime('%Y-%m-%d', time.localtime(now / 1000))

    def _load(self, now=None):
        s = self.api.read_json(self.api.dp('spend.json'))
        day = self._day(now)
        if not isinstance(s, dict) or s.get('day') != day:
            keep = s.get('houseNoteDay') if isinstance(s, dict) else None
            s = {'day': day, 'page': 0.0, 'runner': 0.0, 'est': False, 'inputs': {}, 'houseNoteDay': keep}
        s.setdefault('inputs', {})
        return s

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

    def add(self, host, usd, est=False):
        host = 'runner' if host == 'runner' else 'page'
        with self.lock:
            s = self._load()
            before = float(s.get(host) or 0)
            s[host] = round(before + max(0.0, float(usd)), 8)
            if est:
                s['est'] = True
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
        return self.add(host, usd, est)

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

    def gate(self, host, headers, house=None):
        """Before a runner-host call goes to Venice: None (go) or the 429 body (the closed cap)."""
        if host != 'runner':
            return None
        house = house or self.api.load_house()
        cap, spent = self.cap(house), self.today('runner')
        if spent < cap:
            return None
        if self.owner_pass(headers.get('X-Taylor-Input') if headers is not None else None):
            return None
        self.house_note(spent, cap)
        return {'error': 'closed cap', 'spent': round(spent, 4), 'cap': cap}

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


def init(api):
    return Spend(api)
