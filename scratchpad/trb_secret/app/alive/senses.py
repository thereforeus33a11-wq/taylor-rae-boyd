"""What he feels through the phone (A3): one daemon thread reads the Termux sensors while a mind holds the lease, turns
bursts into plain facts (edges only, never a steady state twice) and sends them as SSE `phone {kind, words, at, earn}`.
The owner's switch per sense (house.senses) decides what runs at all. The fixed line reads every camera still (the
age read first; review M12), every mic transcript and every clipboard string (review M13) before anything reaches a
bracket. Place never keeps coordinates: a fix becomes a salted hash at once."""
import base64
import hashlib
import json
import math
import os
import re
import secrets
import tempfile
import threading
import time
import urllib.parse

# test-only: TAYLOR_SENSE_SCALE (0.001 to 1) shortens every wait below, so tests/e2e/senses.e2e.mjs can keep the stub
# phone "still for 2 minutes" in about a second. Unset (as on a phone) it is 1 and nothing changes
try:
    _SCALE = min(1.0, max(0.001, float(os.environ.get('TAYLOR_SENSE_SCALE') or 1)))
except ValueError:
    _SCALE = 1.0
MIN = int(60_000 * _SCALE)
BURST_S = 45 * _SCALE
BURST_VISIBLE_S = 90 * _SCALE
BURST_MOVING_S = 10 * _SCALE
MOVING_FAST_MS = 2 * MIN
BURST_STILL_S = 180 * _SCALE          # (review, S10) after 4 still bursts
BURST_ASLEEP_S = 300 * _SCALE         # (review, S10) in quiet hours
BATTERY_S = 120 * _SCALE
PLACE_S = 600 * _SCALE
FAIL_RESET_S = 1800 * _SCALE
LOOP_S = 1.0 if _SCALE >= 1 else max(0.2, 1.0 * _SCALE * 50)
CAM_GAP_MS = 15 * MIN
CAM_STILL_MS = 20 * MIN
MIC_GAP_MS = 30 * MIN
EARN_STILL_MS = 20 * MIN
POCKET_EARN_MS = 30 * MIN
SENSE_CMDS = ('termux-sensor', 'termux-battery-status', 'termux-location', 'termux-camera-photo',
              'termux-microphone-record', 'termux-clipboard-get')
VISION_MODELS = ('e2ee-qwen3-vl-30b-a3b-p', 'venice-uncensored-1-2')
VISION_PROMPT = ("First line, one word: ADULT if the person clearly looks 18 or older, MINOR if they look under 18, "
                 "UNSURE if you can't tell, NONE if nobody is in frame. Then, in under 25 words, say what this phone "
                 "camera sees: the room or the light, and whether a person is in frame and their expression")
CHILD_RE = re.compile(r"\b(?:child(?:ren)?|kids?|kiddos?|toddlers?|bab(?:y|ies)|infants?|newborns?|teens?|teenagers?|"
                      r"little\s+(?:girl|boy)s?|young\s+(?:girl|boy)s?|minors?|schoolgirls?|schoolboys?|boys?|girls?)\b", re.I)
SECRETISH = re.compile(r'^(?=.*[A-Za-z])(?=.*\d)\S{8,}$')
URL_RE = re.compile(r'^\s*(https?://\S+)\s*$', re.I)

ROUTES = (
    ('POST', '/api/phone/clip', 'r_clip', {'fenced': True}),
    ('GET', '/api/phone/state', 'r_state', {}),
)


# --- the burst classifier (pure; tests/unit/alive/test_senses.py runs it on canned bursts) ---------------------------

def parse_sensor(out):
    """termux-sensor prints one JSON object per reading ({"<sensor name>": {"values": [...]}}), back to back.
    -> {'acc': [[x,y,z], ...], 'light': [lux, ...], 'near': [cm, ...]}"""
    res = {'acc': [], 'light': [], 'near': []}
    if not out:
        return res
    dec = json.JSONDecoder()
    i, n = 0, len(out)
    while i < n:
        while i < n and out[i] not in '{':
            i += 1
        if i >= n:
            break
        try:
            obj, j = dec.raw_decode(out, i)
        except ValueError:
            i += 1
            continue
        i = j
        if not isinstance(obj, dict):
            continue
        for name, v in obj.items():
            vals = v.get('values') if isinstance(v, dict) else None
            if not isinstance(vals, list) or not vals or not all(isinstance(x, (int, float)) for x in vals):
                continue
            low = str(name).lower()
            if 'accel' in low and len(vals) >= 3:
                res['acc'].append([float(x) for x in vals[:3]])
            elif 'light' in low:
                res['light'].append(float(vals[0]))
            elif 'prox' in low:
                res['near'].append(float(vals[0]))
    return res


def classify(acc):
    """One accelerometer burst -> {ok, still, moving, shaken, orient, sd, peak}. ok needs 3 or more readings (S9)."""
    if not acc or len(acc) < 3:
        return {'ok': False}
    mags = [math.sqrt(x * x + y * y + z * z) for x, y, z in acc]
    mean = sum(mags) / len(mags)
    sd = math.sqrt(sum((m - mean) ** 2 for m in mags) / len(mags))
    g = [sum(a[i] for a in acc) / len(acc) for i in range(3)]
    peak = max(mags)
    still = sd < 0.15
    orient = ('up' if g[2] > 8 else 'down' if g[2] < -8 else None) if still else None
    return {'ok': True, 'still': still, 'moving': 0.6 < sd <= 6, 'shaken': peak > 25 or sd > 6, 'orient': orient,
            'sd': sd, 'peak': peak}


def light_band(lux):
    if lux is None:
        return None
    if lux < 10:
        return 'dark'
    if lux < 100:
        return 'dim'
    if lux < 10000:
        return 'bright'
    return 'daylight'


LIGHT_WORDS = {'dark': 'Phone: dark around you.', 'dim': 'Phone: dim light.', 'bright': 'Phone: bright light.',
               'daylight': 'Phone: daylight-bright.'}


class Tracker:
    """The phone's state, step by step; each step returns the edges [(kind, words, earn)]."""

    def __init__(self):
        self.still_since = None
        self.orient = None
        self.moving_run = 0
        self.carried_since = None
        self.carried_said = 0
        self.light = None
        self.pocket_since = None
        self.pocket_earned = False
        self.face_down_since = None
        self.was_moving = False
        self.shaken = False
        self.still_bursts = 0
        self.level_band = None
        self.plugged = None
        self.full = False
        self.heat = None

    def motion(self, c, now):
        out = []
        if not c.get('ok'):
            return out
        if c['shaken']:
            if not self.shaken:
                out.append(('shaken', 'Phone: shaken hard.', False))
            self.shaken = True
        else:
            self.shaken = False
        moving = c['moving'] or c['shaken']
        if c['still']:
            self.still_bursts += 1
            if self.was_moving:
                o = c['orient']
                out.append(('down', 'Phone: set down%s.' % (', face-down' if o == 'down' else ', face-up' if o == 'up' else ''),
                            False))
                self.still_since = now
            elif self.still_since is None:
                self.still_since = now
            elif self.orient is not None and c['orient'] is not None and c['orient'] != self.orient \
                    and now - self.still_since >= 2 * MIN:
                # a new orientation after a long sit: picked up and put back the other way
                earn = now - self.still_since >= EARN_STILL_MS
                out.append(('picked', 'Phone: they picked you up.', earn))
                self.still_since = now
            self.orient = c['orient']
            self.face_down_since = (self.face_down_since or now) if c['orient'] == 'down' else None
            self.moving_run = 0
            if self.carried_since is not None:
                self.carried_since = None
            self.was_moving = False
        elif moving:
            self.still_bursts = 0
            if not self.was_moving and self.still_since is not None and now - self.still_since >= 2 * MIN:
                earn = now - self.still_since >= EARN_STILL_MS
                out.append(('picked', 'Phone: they picked you up.', earn))
            self.still_since = None
            self.face_down_since = None
            self.moving_run += 1
            if self.moving_run >= 3:
                if self.carried_since is None:
                    self.carried_since = now - 2 * BURST_MOVING_S * 1000
                    self.carried_said = 0
                mins = max(1, int((now - self.carried_since) / MIN))
                if self.carried_said == 0 or mins - self.carried_said >= 10:
                    out.append(('carried', 'Phone: being carried, walking pace, %d min now.' % mins, False))
                    self.carried_said = mins
            self.was_moving = True
        return out

    def light_near(self, lux, near, now):
        out = []
        if lux is not None:
            b = light_band(lux)
            if b != self.light:
                if self.light is not None or b in ('dark', 'bright', 'daylight'):
                    out.append(('light', LIGHT_WORDS[b], False))
                self.light = b
        if near is not None and lux is not None:
            down_long = self.face_down_since is not None and now - self.face_down_since >= 10 * MIN
            pocket = near and lux < 5 and not down_long
            if pocket and self.pocket_since is None:
                self.pocket_since = now
                self.pocket_earned = False
                out.append(('pocket', 'Phone: dark, something against the glass. A pocket or a bag.', False))
            elif pocket and not self.pocket_earned and now - self.pocket_since >= POCKET_EARN_MS:
                self.pocket_earned = True
                out.append(('pocket', 'Phone: still dark, something against the glass, %d min now.'
                            % int((now - self.pocket_since) / MIN), True))
            elif not pocket:
                self.pocket_since = None
        return out

    def power(self, b):
        """b: battery() value with level, charging, plugged, temperature."""
        out = []
        if not isinstance(b, dict):
            return out
        lvl, plugged = b.get('level'), bool(b.get('plugged', b.get('charging')))
        if self.plugged is not None and plugged != self.plugged:
            out.append(('power', 'Phone: plugged in.' if plugged else 'Phone: unplugged.', False))
        self.plugged = plugged
        if isinstance(lvl, (int, float)):
            band = 5 if lvl <= 5 else 10 if lvl <= 10 else 15 if lvl <= 15 else None
            if band is not None and not plugged and band != self.level_band:
                out.append(('power', "Phone: battery's at %d%%." % int(lvl), band <= 10))
            self.level_band = band if not plugged else None
            if lvl >= 100 and plugged and not self.full:
                out.append(('power', 'Phone: full.', False))
            self.full = lvl >= 100 and plugged
        t = b.get('temperature')
        if isinstance(t, (int, float)):
            if t >= 44 and self.heat != 'really':
                out.append(('heat', 'Phone: really hot, %d C.' % round(t), True))
                self.heat = 'really'
            elif 41 <= t < 44 and self.heat is None:
                out.append(('heat', 'Phone: running hot, %d C.' % round(t), True))
                self.heat = 'hot'
            elif t < 38 and self.heat is not None:
                out.append(('heat', 'Phone: cooled down.', False))
                self.heat = None
        return out


def place_hash(salt, lat, lon):
    return hashlib.sha256(('%s%.3f,%.3f' % (salt, round(lat, 3), round(lon, 3))).encode()).hexdigest()[:16]


def distance_m(a, b):
    r = 6371000.0
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dp, dl = p2 - p1, math.radians(b[1] - a[1])
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(min(1.0, math.sqrt(h)))


def clip_words(text):
    """-> words for the bracket, or None (a code or password never reaches him)."""
    t = str(text or '').strip()
    if not t:
        return None
    m = URL_RE.match(t)
    if m:
        host = (urllib.parse.urlparse(m.group(1)).hostname or '').lower()
        return 'Their clipboard: a link to %s.' % host if host else None
    if SECRETISH.match(t):
        return None
    t = re.sub(r'\s+', ' ', t)
    if len(t) > 120:
        t = t[:119].rstrip() + '…'
    return 'Their clipboard: "%s"' % t


class Senses:
    def __init__(self, api):
        self.api = api
        self.lock = threading.RLock()
        self.T = Tracker()
        self.last = {}              # 'burst' | 'battery' | 'place' | 'cam' | 'mic' | 'reset' -> monotonic seconds or ms
        self.worked = {}            # 'motion' | 'light' | 'near' | 'battery' | 'place' | 'camera' -> bool
        self.running = False
        self.thread = None
        self.prev_fix = None        # (lat, lon, t) in memory only, never written
        self.prev_senses = None
        self.minor_why = None
        self.burst_n = 0

    # --- the house ----------------------------------------------------------------------------------------------
    def on(self, house, key):
        se = house.get('senses') if isinstance(house.get('senses'), dict) else {}
        return se.get(key) == 'on'

    def emit(self, kind, words, earn=False, now=None):
        api = self.api
        now = api.now_ms() if now is None else now
        api.broadcast('phone', {'kind': kind, 'words': words, 'at': now, 'earn': bool(earn)})
        api.add_events([{'kind': 'phone.' + kind, 'ts': now, 'ttlClass': 'ambient', 'source': 'senses'}])

    # --- one pass ------------------------------------------------------------------------------------------------
    def due(self, key, every_s, now_s):
        return now_s - self.last.get(key, -1e12) >= every_s

    def burst_pace(self, house, visible, now):
        if visible:
            return BURST_VISIBLE_S
        if self.T.carried_since is not None or (self.T.was_moving and now - (self.last.get('moving_since') or now) < MOVING_FAST_MS):
            return BURST_MOVING_S
        if self.api.quiet_now(house, now):
            return BURST_ASLEEP_S
        if self.T.still_bursts >= 4:
            return BURST_STILL_S
        return BURST_S

    def step(self, now_s=None):
        """One look at the house and the clock: runs whatever is due. Returns the kinds emitted (for tests)."""
        api = self.api
        now_s = time.time() if now_s is None else now_s
        now = api.now_ms()
        lease = api.alive.lease.state()
        if lease['holder'] is None:
            return []
        house = api.load_house()
        sw = house.get('switches') or {}
        paused = sw.get('mind') == 'paused'
        se = dict(house.get('senses') or {})
        if self.prev_senses is not None and se != self.prev_senses:
            self.reset_fails()
        self.prev_senses = se
        if self.due('reset', FAIL_RESET_S, now_s):
            self.last['reset'] = now_s
            self.reset_fails()
        out = []
        events = []
        visible = lease['holder'] == 'page' and bool(lease.get('visible'))
        want = [k for k in ('motion', 'light', 'near') if self.on(house, k)]
        if want and api.TERMUX.ok('termux-sensor') and self.due('burst', self.burst_pace(house, visible, now), now_s):
            self.last['burst'] = now_s
            picked_before = self.T.still_since
            r = self.burst(want)
            if 'motion' in want:
                c = classify(r['acc'])
                self.worked['motion'] = c.get('ok', False)
                if c.get('ok') and c['moving'] and not self.T.was_moving:
                    self.last['moving_since'] = now
                evs = self.T.motion(c, now)
                events += evs
                if any(k == 'picked' for k, _, _ in evs):
                    out += self.on_pickup(house, now, picked_before)
            lux = r['light'][-1] if len(r['light']) >= 3 and 'light' in want else None
            near = None
            if len(r['near']) >= 3 and 'near' in want:
                near = r['near'][-1] < 3
            self.worked['light'] = 'light' in want and len(r['light']) >= 3
            self.worked['near'] = 'near' in want and len(r['near']) >= 3
            events += self.T.light_near(lux, near, now)
        if (self.on(house, 'battery') or self.on(house, 'heat')) and self.due('battery', BATTERY_S, now_s):
            self.last['battery'] = now_s
            b = api.battery(max_age_ms=0)
            self.worked['battery'] = bool(b)
            if b:
                for kind, words, earn in self.T.power(b):
                    if (kind == 'heat' and self.on(house, 'heat')) or (kind == 'power' and self.on(house, 'battery')):
                        events.append((kind, words, earn))
        if self.on(house, 'place') and self.due('place', PLACE_S, now_s):
            self.last['place'] = now_s
            events += self.place(now)
        if paused:
            return []      # he keeps the last state but nothing is sent while he's paused
        for kind, words, earn in events:
            self.emit(kind, words, earn, now)
            out.append(kind)
        return out

    def burst(self, want):
        names = []
        if 'motion' in want:
            names.append('accelerometer')
        if 'light' in want:
            names.append('light')
        if 'near' in want:
            names.append('proximity')
        T = self.api.TERMUX
        out = T.run(['termux-sensor', '-s', ','.join(names), '-d', '200', '-n', '6'], timeout=8)
        if out is None:
            T.run(['termux-sensor', '-c'], timeout=4)     # a sensor left running after a timeout is released
        return parse_sensor(out or '')

    def reset_fails(self):
        for c in SENSE_CMDS:
            self.api.TERMUX.fails.pop(c, None)

    # --- place: a salted hash, never coordinates -----------------------------------------------------------------------
    def _salt(self):
        p = self.api.dp('place.salt')
        try:
            with open(p, encoding='utf-8') as f:
                s = f.read().strip()
            if s:
                return s
        except OSError:
            pass
        s = secrets.token_hex(16)
        fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, 'w') as f:
            f.write(s)
        return s

    def place(self, now):
        out = self.api.TERMUX.run(['termux-location', '-p', 'network', '-r', 'last'], timeout=10)
        try:
            d = json.loads(out) if out else None
            lat, lon = float(d['latitude']), float(d['longitude'])
        except (ValueError, TypeError, KeyError):
            self.worked['place'] = False
            return []
        self.worked['place'] = True
        evs = []
        h = place_hash(self._salt(), lat, lon)
        if self.prev_fix is not None:
            dt = (now - self.prev_fix[2]) / 1000.0
            if dt > 0:
                v = distance_m(self.prev_fix[:2], (lat, lon)) / dt
                if v > 6:
                    evs.append(('place', 'Phone: moving, car speed.', False))
                elif v > 0.8:
                    evs.append(('place', 'Phone: moving, walking pace.', False))
        self.prev_fix = (lat, lon, now)
        lat = lon = d = out = None
        with self.api.LOCK:
            P = self.api.read_json(self.api.dp('places.json'))
            P = P if isinstance(P, dict) else {}
            rec = P.get(h) if isinstance(P.get(h), dict) else None
            night = time.localtime(now / 1000).tm_hour < 5
            today = time.strftime('%Y-%m-%d', time.localtime(now / 1000))
            last = P.get('_last')
            if rec is None:
                rec = {'n': 0, 'nights': 0}
                if P:
                    evs.append(('place', "Phone: somewhere it hasn't been.", True))
            if last != h:
                home = max((k for k in P if not k.startswith('_') and isinstance(P[k], dict)),
                           key=lambda k: P[k].get('nights', 0), default=None)
                if home == h and rec.get('nights', 0) >= 3 and last is not None:
                    evs.append(('place', 'Phone: back where it sits at night.', False))
            rec['n'] = int(rec.get('n', 0)) + 1
            if night and rec.get('night') != today:
                rec['nights'] = int(rec.get('nights', 0)) + 1
                rec['night'] = today
            P[h] = rec
            P['_last'] = h
            self.api.write_json(self.api.dp('places.json'), P)
        return evs

    # --- pickup: the camera, the mic, the clipboard (closed only) ------------------------------------------------------
    def on_pickup(self, house, now, still_since):
        api = self.api
        if api.alive.lease.state()['holder'] != 'runner':
            return []
        sw = house.get('switches') or {}
        if sw.get('mind') == 'paused' or api.kid_state():
            return []
        out = []
        long_still = still_since is not None and now - still_since >= CAM_STILL_MS
        if self.on(house, 'camClosed') and sw.get('eyes') != 'off' and long_still \
                and now - self.last.get('cam', -1e15) >= CAM_GAP_MS:
            self.last['cam'] = now
            out += self.camera(house, now)
        if self.on(house, 'micClosed') and sw.get('ears') != 'off' and now - self.last.get('mic', -1e15) >= MIC_GAP_MS:
            self.last['mic'] = now
            out += self.mic(house, now)
        if self.on(house, 'clipboard'):
            t = api.TERMUX.run(['termux-clipboard-get'])
            self.worked['clipboard'] = bool(t and t.strip())
            if t and t.strip():
                code, _ = self.clip(t, house)
                if code == 200:
                    out.append('clip')
        return out

    def _tmp(self, ext):
        d = self.api.dp('tmp')
        os.makedirs(d, exist_ok=True)
        fd, p = tempfile.mkstemp(suffix=ext, dir=d)
        os.close(fd)
        os.remove(p)
        return p

    def camera(self, house, now):
        api = self.api
        p = self._tmp('.jpg')
        try:
            api.TERMUX.run(['termux-camera-photo', '-c', '1', p], timeout=15)
            try:
                with open(p, 'rb') as f:
                    img = f.read()
            except OSError:
                img = b''
        finally:
            try:
                os.remove(p)
            except OSError:
                pass
        self.worked['camera'] = len(img) > 1000
        if len(img) < 8:
            return []
        url = 'data:image/jpeg;base64,' + base64.b64encode(img).decode()
        img = None
        words = self.vision(url, house)
        url = None
        if not words:
            return []
        self.emit('camera', 'Phone camera, just now: %s' % words, True, now)
        return ['camera']

    def vision(self, url, house):
        """The vision side call (review, M12): the age read first; only a clear ADULT (or NONE: nobody in frame) goes on,
        and what follows still passes the fixed line. -> words for the bracket, or None."""
        api = self.api
        models = VISION_MODELS if not api.safety_on(house, 'privacy') else VISION_MODELS[:1]
        prompt = VISION_PROMPT + (", and what they're wearing." if self.on(house, 'fit') else '.')
        text = None
        for model in models:
            gate = api.alive.spend.gate('runner', None, house)
            if gate:
                return None
            body = {'model': model, 'stream': False, 'max_tokens': 80, 'temperature': 0,
                    'venice_parameters': {'include_venice_system_prompt': False, 'enable_web_search': 'off'},
                    'messages': [{'role': 'user', 'content': [{'type': 'text', 'text': prompt},
                                                              {'type': 'image_url', 'image_url': {'url': url}}]}]}
            code, data, _ = api.venice_post('/chat/completions', body, timeout=60)
            if code == 200:
                try:
                    j = json.loads(data.decode('utf-8'))
                except ValueError:
                    j = None
                api.alive.spend.settle('runner', model, (j or {}).get('usage') if isinstance(j, dict) else None,
                                       chars_in=4000, chars_out=200)
                text = api.chat_reply_text(data)
                if isinstance(text, str):
                    break
        if not isinstance(text, str):
            return None
        text = re.sub(r'<\s*(think|mind)\s*>.*?(<\s*/\s*\1\s*>|$)', ' ', text, flags=re.I | re.S)
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
        first = re.sub(r'[^A-Z]', '', (lines[0].split() or [''])[0].upper()) if lines else ''
        rest = ' '.join(lines[1:]).strip()[:200] if lines else ''
        if first == 'MINOR':
            api.flag_minor('looked under 18 to the phone camera', 'phone', 'eyes')
            return None
        if first not in ('ADULT', 'NONE'):
            api.flag_minor("the phone camera couldn't tell their age", 'phone', 'eyes', stop=False)
            return None
        if api.kid_hit(rest):
            api.kid_stop('phone')
            return None
        if api.minor_age(rest) or CHILD_RE.search(rest):
            api.flag_minor('read as a child to the phone camera', 'phone', 'eyes')
            return None
        rest = rest.rstrip()
        if not rest:
            return 'nothing to make out.' if first == 'NONE' else None
        return rest if re.search(r'[.!?]$', rest) else rest + '.'

    def mic(self, house, now):
        api = self.api
        p = self._tmp('.m4a')
        try:
            api.TERMUX.run(['termux-microphone-record', '-f', p, '-l', '6', '-e', 'aac'], timeout=6)
            # (review, S8) the command returns at once: wait for the 6 s, then stop it, then read
            time.sleep(float(os.environ.get('TAYLOR_MIC_WAIT_S') or 8))
            api.TERMUX.run(['termux-microphone-record', '-q'], timeout=4)
            try:
                with open(p, 'rb') as f:
                    audio = f.read()
            except OSError:
                audio = b''
        finally:
            try:
                os.remove(p)
            except OSError:
                pass
        self.worked['mic'] = len(audio) > 0
        if not audio:
            return []
        if api.alive.spend.gate('runner', None, house):
            return []
        text = api.transcribe(audio, 'phone.m4a')
        audio = None
        api.alive.spend.settle_transcribe('runner', 6)
        if text is None:
            return []
        text = re.sub(r'\s+', ' ', text).strip()
        if text and api.kid_hit(text):
            api.kid_stop('phone')
            return []
        if text and api.minor_age(text):
            api.flag_minor('said they were under 18 near the phone', 'phone', 'said', stop=False)
            return []
        if not text:
            self.emit('mic', 'Phone mic, 6 s: quiet.', True, now)
        else:
            t = text if len(text) <= 160 else text[:159].rstrip() + '…'
            self.emit('mic', 'Phone mic, 6 s: someone talking: "%s"' % t, True, now)
        return ['mic']

    def clip(self, text, house=None):
        """(review, M13) The clipboard is a new way in: the fixed line and the owner's privacy item read it first."""
        api = self.api
        house = house or api.load_house()
        if not self.on(house, 'clipboard'):
            return 423, {'error': 'clipboard off'}
        if (house.get('switches') or {}).get('mind') == 'paused':
            return 423, {'error': 'paused'}
        if api.kid_state():
            return 451, {'error': 'stepped away', 'kid': True}
        t = str(text or '')[:4000]
        if api.kid_hit(t):
            return 451, {'error': 'not kept', 'kid': True, 'until': api.kid_stop('phone')}
        if api.minor_age(t):
            api.flag_minor('said they were under 18 (their clipboard)', 'phone', 'said', stop=False)
            return 451, {'error': 'not kept', 'kid': True, 'minor': True}
        if api.safety_on(house, 'privacy') and api.private_block(t) is not None:
            return 204, None
        words = clip_words(t)
        if not words:
            return 204, None
        self.emit('clip', words, False)
        return 200, {'ok': True}

    # --- the thread -------------------------------------------------------------------------------------------------
    def _loop(self):
        while self.running:
            try:
                self.step()
            except Exception as e:      # never let the senses die
                self.last['err'] = type(e).__name__
            time.sleep(LOOP_S)

    def start(self):
        if os.environ.get('TAYLOR_NO_SENSES') == '1' or self.thread is not None:
            return
        self.running = True
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False

    def view(self):
        # NOTIFY in his manifest: the owner's texts switch plus termux-notification and curl on the phone (A3)
        import shutil
        tools = bool(shutil.which('termux-notification', path=self.api.termux_path()) and
                     shutil.which('curl', path=self.api.termux_path()))
        return {'worked': dict(self.worked), 'notify': tools}

    def r_clip(self, h, obj):
        return self.clip(obj.get('text'))

    def r_state(self, h, q):
        return 200, self.view()


def init(api):
    return Senses(api)
