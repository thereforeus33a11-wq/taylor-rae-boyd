"""The phone's settings within his reach (wallpaper, lock screen, brightness, music volume) through Termux:API, each
only while Hands is on and its tick in house.hands.phoneAllowed is on; what the phone had before is kept so the
owner can put it back.

The commands, and nothing else (command()):
- termux-wallpaper -f FILE, and termux-wallpaper -l -f FILE as well while the lockScreen tick is on. Never -u: the
  only file is one this module drew from his shelf recipe into data/phone/render/ (or the owner's own original).
- termux-brightness N, 25 to 255 (never under 25, whatever Safety says: FIXED 2), or termux-brightness auto.
- termux-volume music N, the music stream only.
Each runs from an argument list (never a shell), in the house's phone environment.

His set (/api/phoneset/set, {what, value, why}), in order: Hands on; not paused; the row's tick; not quiet hours
(ctx.quiet_now: the quiet item on and the clock inside the window); the value in range; with Phone-setting limits on
(Safety phoneLimits), music at most 70% of its maximum, 2 wallpapers a phone day and 6 changes in any hour; the
original kept first; then the command. A refusal is a fact: {refused, fact: {key: 'phone_refused', fills: {what,
why}}}. A change is {applied, fact: {key: 'phone_set', fills: {what, value}}}, one line in data/phone/log.jsonl with his
why, a diary line, the SSE phoneset {change} with the toast's text, and a quiet notification on their phone.

The originals (data/phone/originals.json, original_wallpaper.*, original_lock.*):
- music: read with termux-volume before his first change since the last put back;
- brightness: `settings get system screen_brightness` when that answers 0-255, otherwise the level (or auto) the owner
  gave in Settings;
- the wallpaper and the lock screen: the file the owner picks once (at most 20 MB, sent as base64).

The owner (/api/phoneset/owner, paired): {op: 'originals', wallpaper?, lock?, brightness?}, {op: 'putback', what},
{op: 'putbackAll'}. session_ended() puts everything back when house.hands.putBackOnEnd is on (off by default)."""
import base64
import binascii
import hashlib
import json
import os
import re
import shutil
import subprocess
import threading
import time

from hands import patterns as PAT

WHATS = ('wallpaper', 'brightness', 'volume')
BRIGHT_MIN, BRIGHT_MAX = 25, 255            # FIXED 2: never under 25
VOLUME_LIMIT_PCT = 70
WALLPAPERS_A_DAY = 2
CHANGES_AN_HOUR = 6
HOUR_MS = 3_600_000
FILE_MAX = 20 * 1024 * 1024                 # the owner's wallpaper file, decoded
B64_MAX = (FILE_MAX + 2) // 3 * 4 + 4       # the same file as base64 (about 26.7 MB), checked before decoding
OWNER_MAX = 28 * 1024 * 1024                # the owner route's body
SET_MAX = 64 * 1024
TOO_BIG = "That picture's over 20 MB: pick a smaller copy"
WHY_MAX = 300
NAME_MAX = 80
RUN_TIMEOUT_S = 8
SHELF_ID = re.compile(r'^[A-Za-z0-9_-]{1,64}$')
RENDER_NAME = re.compile(r'^[0-9a-f]{16}\.png$')
NOTE_ID = 'taylor-phoneset'
IMAGE_MAGIC = ((b'\x89PNG\r\n\x1a\n', 'png'), (b'\xff\xd8\xff', 'jpg'), (b'GIF87a', 'gif'), (b'GIF89a', 'gif'))
# what each row is called in his line and in the owner's toast
SAID = {'wallpaper': 'their wallpaper', 'wallpaper+lock': 'their wallpaper and lock screen',
        'brightness': 'their brightness', 'volume': 'their music volume'}
OWNER_SAID = {'wallpaper': 'your wallpaper', 'wallpaper+lock': 'your wallpaper and lock screen',
              'brightness': 'your brightness', 'volume': 'your music volume'}
# the {why} of a refusal (phone_refused); the page words each one (js/hands_words.js)
WHY_KEYS = ('hands', 'paused', 'not_yours', 'quiet', 'range', 'floor', 'volume_cap', 'wallpapers_day',
            'changes_hour', 'originals', 'not_shelf', 'failed')

ROUTES = (
    ('GET', '/api/phoneset', 'r_state', {'pair': True}),
    ('POST', '/api/phoneset/set', 'r_set', {'pair': True, 'switches': ['hands'], 'awake': True, 'writeToken': True,
                                             'max': SET_MAX}),
    ('POST', '/api/phoneset/owner', 'r_owner', {'pair': True, 'max': OWNER_MAX}),
)


class Refused(Exception):
    def __init__(self, why, **fills):
        super().__init__(why)
        self.why = why
        self.fills = fills


def command(what, value, lock=False):
    """The one place a phone-settings command is built: a list of plain arguments, or ValueError. what: 'wallpaper'
    (value: a file path; lock: the lock screen's), 'brightness' (25-255 or 'auto'), 'volume' (the music stream's
    level, 0 or more)."""
    if what == 'wallpaper':
        if not isinstance(value, str) or not value or value.startswith('-'):
            raise ValueError('wallpaper file')
        return ['termux-wallpaper', '-l', '-f', value] if lock else ['termux-wallpaper', '-f', value]
    if what == 'brightness':
        if value == 'auto':
            return ['termux-brightness', 'auto']
        if isinstance(value, bool) or not isinstance(value, int) or not BRIGHT_MIN <= value <= BRIGHT_MAX:
            raise ValueError('brightness is 25 to 255 or auto')
        return ['termux-brightness', str(value)]
    if what == 'volume':
        if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 1000:
            raise ValueError('volume level')
        return ['termux-volume', 'music', str(value)]
    raise ValueError('not a phone setting')


def allowed(args):
    """True only for the argument lists command() builds (the tests' allowlist check)."""
    if not isinstance(args, list) or not all(isinstance(a, str) for a in args) or not args:
        return False
    c = args[0]
    if c == 'termux-wallpaper':
        return args[1:2] == ['-f'] and len(args) == 3 or args[1:3] == ['-l', '-f'] and len(args) == 4
    if c == 'termux-brightness':
        return len(args) == 2 and (args[1] == 'auto' or args[1].isdigit() and BRIGHT_MIN <= int(args[1]) <= BRIGHT_MAX)
    if c == 'termux-volume':
        return len(args) == 3 and args[1] == 'music' and args[2].isdigit()
    return False


def _clean(text, n):
    s = re.sub(r'[\x00-\x1f\x7f-\x9f؜‎‏‪-‮⁦-⁩]', ' ', str(text or ''))
    s = re.sub(r'\s+', ' ', s).strip()
    return s[:n]


def _music(out):
    """{level, max} for the music stream from termux-volume's answer, or None."""
    try:
        j = json.loads(out or '')
    except ValueError:
        return None
    for s in j if isinstance(j, list) else []:
        if isinstance(s, dict) and s.get('stream') == 'music':
            lv, mx = s.get('volume'), s.get('max_volume')
            if isinstance(lv, int) and isinstance(mx, int) and mx > 0 and 0 <= lv <= mx:
                return {'level': lv, 'max': mx}
    return None


class PhoneSet:
    def __init__(self, ctx):
        self.ctx = ctx
        self.lock = threading.RLock()

    # --- the house's helpers, through ctx ------------------------------------------------------------------------
    def path(self, *parts):
        f = getattr(self.ctx, 'data', None) or getattr(self.ctx, 'dp')
        return f('phone', *parts)

    def now(self):
        return int(self.ctx.now_ms())

    def house(self):
        f = getattr(self.ctx, 'load_house', None) or getattr(self.ctx, 'house')
        return f()

    def env(self):
        f = getattr(self.ctx, 'termux_env', None)
        env = dict(f()) if f else {}
        env.setdefault('PATH', os.environ.get('PATH', '/usr/bin:/bin'))
        return env

    def _say(self, kind, *a):
        f = getattr(self.ctx, kind, None)
        if f:
            try:
                f(*a)
            except Exception:
                pass

    def run(self, args):
        """stdout, or None (missing, failed, hung). Only the allowlist's lists, and the two readers."""
        env = self.env()
        if not shutil.which(args[0], path=env['PATH']):
            return None
        try:
            r = subprocess.run(args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                               timeout=RUN_TIMEOUT_S, env=env)
        except (subprocess.TimeoutExpired, OSError):
            return None
        return r.stdout.decode('utf-8', 'replace') if r.returncode == 0 else None

    def _set_cmd(self, args):
        if not allowed(args):
            raise Refused('failed')
        if self.run(args) is None:
            raise Refused('failed')

    # --- the files ----------------------------------------------------------------------------------------------
    def _read(self, name, default):
        try:
            with open(self.path(name), encoding='utf-8') as f:
                j = json.load(f)
            return j if isinstance(j, type(default)) else default
        except (OSError, ValueError):
            return default

    def _write(self, name, obj):
        os.makedirs(self.path(), exist_ok=True)
        p = self.path(name)
        tmp = p + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(obj, f, ensure_ascii=False)
        os.replace(tmp, p)

    def originals(self):
        return self._read('originals.json', {})

    def changed(self):
        """What he changed since the owner last put it back: {what: {value, at}}."""
        return self._read('changed.json', {})

    def log(self):
        out = []
        try:
            with open(self.path('log.jsonl'), encoding='utf-8') as f:
                for line in f:
                    try:
                        j = json.loads(line)
                    except ValueError:
                        continue
                    if isinstance(j, dict):
                        out.append(j)
        except OSError:
            pass
        return out

    def _append(self, obj):
        os.makedirs(self.path(), exist_ok=True)
        cut = self.now() - 30 * 24 * HOUR_MS
        keep = [j for j in self.log() if int(j.get('at') or 0) >= cut]
        keep.append(obj)
        tmp = self.path('log.jsonl.tmp')
        with open(tmp, 'w', encoding='utf-8') as f:
            for j in keep:
                f.write(json.dumps(j, ensure_ascii=False) + '\n')
        os.replace(tmp, self.path('log.jsonl'))

    def recent(self, ms):
        """His changes (not the owner's put backs) in the last ms: what a PHONESET claim needs behind it."""
        cut = self.now() - ms
        return [j for j in self.log() if j.get('by') == 'him' and int(j.get('at') or 0) >= cut]

    # --- the rendered wallpaper ---------------------------------------------------------------------------------
    def render_dir(self):
        return self.path('render')

    def rendered_ok(self, path):
        """A file this module drew: inside data/phone/render/, named by its recipe, the bytes it wrote then."""
        try:
            real = os.path.realpath(path)
        except (TypeError, ValueError):
            return False
        if os.path.dirname(real) != os.path.realpath(self.render_dir()) or not RENDER_NAME.match(os.path.basename(real)):
            return False
        want = self._read('rendered.json', {}).get(os.path.basename(real))
        try:
            with open(real, 'rb') as f:
                return bool(want) and hashlib.sha256(f.read()).hexdigest() == want
        except OSError:
            return False

    def shelf(self, sid):
        """{name, recipe} for a shelf id: his style's shelf (hands/style.py shelf_get) when it offers one, otherwise
        data/style/shelf/<id>.json ({name, recipe} or the recipe itself)."""
        if not isinstance(sid, str) or not SHELF_ID.match(sid):
            raise Refused('not_shelf')
        st = getattr(getattr(self.ctx, 'hands', None), 'style', None)
        got = None
        if st is not None and hasattr(st, 'shelf_get'):
            got = st.shelf_get(sid)
        else:
            f = getattr(self.ctx, 'data', None) or getattr(self.ctx, 'dp')
            try:
                with open(f('style', 'shelf', sid + '.json'), encoding='utf-8') as fh:
                    got = json.load(fh)
            except (OSError, ValueError):
                got = None
        if not isinstance(got, dict):
            raise Refused('not_shelf')
        recipe = got.get('recipe') if isinstance(got.get('recipe'), dict) else got
        try:
            recipe = PAT.normalize(recipe)
        except ValueError:
            raise Refused('not_shelf')
        return {'id': sid, 'name': _clean(got.get('name') or recipe['kind'], NAME_MAX), 'recipe': recipe}

    def render(self, item):
        path, sha = PAT.Patterns(self.ctx).render_to(item['recipe'], self.render_dir())
        idx = self._read('rendered.json', {})
        idx[os.path.basename(path)] = sha
        self._write('rendered.json', idx)
        return path

    # --- the checks ---------------------------------------------------------------------------------------------
    def _limits_on(self, h):
        return bool(self.ctx.safety_on(h, 'phoneLimits'))

    def _rates(self, what, h):
        if not self._limits_on(h):
            return
        now = self.now()
        mine = [j for j in self.log() if j.get('by') == 'him']
        if len([j for j in mine if now - int(j.get('at') or 0) < HOUR_MS]) >= CHANGES_AN_HOUR:
            raise Refused('changes_hour', n=CHANGES_AN_HOUR)
        if what == 'wallpaper':
            day = time.localtime(now / 1000)[:3]
            if len([j for j in mine if j.get('what') == 'wallpaper'
                    and time.localtime(int(j.get('at') or 0) / 1000)[:3] == day]) >= WALLPAPERS_A_DAY:
                raise Refused('wallpapers_day', n=WALLPAPERS_A_DAY)

    def read_brightness(self):
        out = self.run(['settings', 'get', 'system', 'screen_brightness'])
        s = (out or '').strip()
        return int(s) if s.isdigit() and 0 <= int(s) <= 255 else None

    def read_music(self):
        return _music(self.run(['termux-volume']))

    def _keep_original(self, what, lock):
        """What the phone had, kept before his first change since the last put back (FIXED: never changed without
        it)."""
        org = self.originals()
        ch = self.changed()
        if what == 'wallpaper':
            if not self._file(org.get('wallpaper')) or lock and not self._file(org.get('lock')):
                raise Refused('originals')
            return
        if what in ch and what in org:
            return
        if what == 'volume':
            m = self.read_music()
            if not m:
                raise Refused('originals')
            org['volume'] = {'level': m['level'], 'max': m['max'], 'at': self.now()}
        elif what == 'brightness':
            b = self.read_brightness()
            if b is not None:
                org['brightness'] = {'value': b, 'from': 'phone', 'at': self.now()}
            elif (org.get('owner') or {}).get('brightness') is not None:
                org['brightness'] = {'value': org['owner']['brightness'], 'from': 'owner', 'at': self.now()}
            else:
                raise Refused('originals')
        self._write('originals.json', org)

    def _file(self, rec):
        if not isinstance(rec, dict) or not isinstance(rec.get('file'), str) or not re.match(r'^original_(wallpaper|lock)\.(png|jpg|gif|webp)$', rec['file']):
            return None
        p = self.path(rec['file'])
        return p if os.path.isfile(p) else None

    # --- his set ------------------------------------------------------------------------------------------------
    def set(self, what, value, why=''):
        """-> (200, {applied, fact, change}) or (200, {refused, fact})."""
        why = _clean(why, WHY_MAX)
        with self.lock:
            try:
                return 200, self._set(what, value, why)
            except Refused as r:
                fills = {'what': SAID.get(what, 'that'), 'why': r.why}
                fills.update({k: v for k, v in r.fills.items()})
                return 200, {'refused': True, 'fact': {'key': 'phone_refused', 'fills': fills}}

    def _set(self, what, value, why):
        if what not in WHATS:
            raise Refused('range')
        h = self.house()
        sw = h.get('switches') or {}
        if sw.get('hands') != 'on':
            raise Refused('hands')
        if sw.get('mind') == 'paused':
            raise Refused('paused')
        pa = (h.get('hands') or {}).get('phoneAllowed') or {}
        if pa.get(what) is not True:
            raise Refused('not_yours')
        if self.ctx.quiet_now():
            raise Refused('quiet')
        lock = what == 'wallpaper' and pa.get('lockScreen') is True
        item = None
        if what == 'brightness':
            if value != 'auto':
                if isinstance(value, bool) or not isinstance(value, int) or value > BRIGHT_MAX:
                    raise Refused('range')
                if value < BRIGHT_MIN:
                    raise Refused('floor', min=BRIGHT_MIN)
        elif what == 'volume':
            if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 100:
                raise Refused('range')
            if self._limits_on(h) and value > VOLUME_LIMIT_PCT:
                raise Refused('volume_cap', pct=VOLUME_LIMIT_PCT)
        else:
            item = self.shelf(value)
        self._rates(what, h)
        self._keep_original(what, lock)
        key = 'wallpaper+lock' if lock else what
        if what == 'wallpaper':
            f = self.render(item)
            if not self.rendered_ok(f):
                raise Refused('not_shelf')
            self._set_cmd(command('wallpaper', f))
            if lock:
                self._set_cmd(command('wallpaper', f, lock=True))
            shown, value_out = "his '%s'" % item['name'], {'shelf': item['id'], 'name': item['name']}
        elif what == 'brightness':
            self._set_cmd(command('brightness', value))
            shown, value_out = ('auto' if value == 'auto' else '%d of 255' % value), value
        else:
            mx = (self.originals().get('volume') or {}).get('max') or 15
            level = value * mx // 100 if self._limits_on(h) else int(round(value * mx / 100))
            self._set_cmd(command('volume', level))
            shown, value_out = '%d%%' % value, value
        at = self.now()
        ch = self.changed()
        ch[what] = {'value': value_out, 'at': at}
        if lock:
            ch['lock'] = {'value': value_out, 'at': at}
        self._write('changed.json', ch)
        self._append({'at': at, 'by': 'him', 'what': what, 'lock': lock, 'value': value_out, 'why': why})
        toast = 'Taylor set %s to %s.' % (OWNER_SAID[key], shown)
        change = {'what': what, 'lock': lock, 'value': value_out, 'shown': shown, 'why': why, 'at': at, 'by': 'him',
                  'toast': toast}
        self._say('diary', {'kind': 'phoneset', 'what': what, 'lock': lock, 'value': value_out, 'why': why})
        self._say('broadcast', 'phoneset', {'change': change})
        self._note(toast, why)
        return {'applied': True, 'fact': {'key': 'phone_set', 'fills': {'what': SAID[key], 'value': shown}},
                'change': change}

    def _note(self, toast, why):
        """A quiet notification on their phone with the toast and his why, as plain arguments."""
        content = toast + (' "%s"' % why if why else '')
        self.run(['termux-notification', '--id', NOTE_ID, '--group', 'taylor', '--priority', 'low',
                  '--title', 'Taylor changed your phone', '--content', content])

    # --- the owner ----------------------------------------------------------------------------------------------
    def take_originals(self, body):
        """{wallpaper?: {data (base64)}, lock?: {data}, brightness?: 0-255 | 'auto' | None (the owner's level for a
        phone whose brightness doesn't read)}. Music is never the owner's to give: it is read before his first change."""
        org = self.originals()
        wrote = []
        for key in ('wallpaper', 'lock'):
            part = body.get(key)
            if part is None:
                continue
            b64 = part.get('data') if isinstance(part, dict) else part
            if not isinstance(b64, str) or not b64:
                return 400, {'error': 'the %s file is empty' % key}
            if ',' in b64[:100] and b64.startswith('data:'):
                b64 = b64.split(',', 1)[1]
            if len(b64) > B64_MAX:
                return 400, {'error': TOO_BIG, 'tooBig': True}
            try:
                raw = base64.b64decode(b64, validate=True)
            except (binascii.Error, ValueError):
                return 400, {'error': "that file didn't come through: pick it again"}
            if len(raw) > FILE_MAX:
                return 400, {'error': TOO_BIG, 'tooBig': True}
            ext = next((e for m, e in IMAGE_MAGIC if raw.startswith(m)), None)
            if ext is None and raw[:4] == b'RIFF' and raw[8:12] == b'WEBP':
                ext = 'webp'
            if ext is None:
                return 400, {'error': 'that file is not a picture (PNG, JPEG, WebP or GIF)'}
            os.makedirs(self.path(), exist_ok=True)
            name = 'original_%s.%s' % ('wallpaper' if key == 'wallpaper' else 'lock', ext)
            for old in os.listdir(self.path()):
                if old.startswith('original_%s.' % ('wallpaper' if key == 'wallpaper' else 'lock')) and old != name:
                    os.remove(self.path(old))
            tmp = self.path(name + '.tmp')
            with open(tmp, 'wb') as f:
                f.write(raw)
            os.replace(tmp, self.path(name))
            org[key] = {'file': name, 'bytes': len(raw), 'at': self.now()}
            wrote.append(key)
        if 'brightness' in body:
            b = body['brightness']
            if b is None:
                org.setdefault('owner', {}).pop('brightness', None)
            elif b == 'auto' or isinstance(b, int) and not isinstance(b, bool) and 0 <= b <= 255:
                org.setdefault('owner', {})['brightness'] = b
                wrote.append('brightness')
            else:
                return 400, {'error': 'brightness is 0 to 255 or auto'}
        self._write('originals.json', org)
        self._say('diary', {'kind': 'phoneset', 'op': 'originals', 'took': wrote})
        return 200, self.state()

    def put_back(self, what, by='owner'):
        """One row back to what the phone had -> the fact for him, or a Refused."""
        org, ch = self.originals(), self.changed()
        if what not in WHATS:
            raise Refused('range')
        if what not in ch:
            return None
        if what == 'wallpaper':
            f = self._file(org.get('wallpaper'))
            if not f:
                raise Refused('originals')
            self._set_cmd(command('wallpaper', f))
            if 'lock' in ch:
                fl = self._file(org.get('lock'))
                if fl:
                    self._set_cmd(command('wallpaper', fl, lock=True))
                ch.pop('lock', None)
        elif what == 'brightness':
            v = (org.get('brightness') or {}).get('value')
            if v is None:
                raise Refused('originals')
            # FIXED 2 holds on the way back too: a dark original is put back at the floor
            self._set_cmd(command('brightness', v if v == 'auto' else max(BRIGHT_MIN, min(BRIGHT_MAX, int(v)))))
        else:
            v = (org.get('volume') or {}).get('level')
            if v is None:
                raise Refused('originals')
            self._set_cmd(command('volume', int(v)))
        ch.pop(what, None)
        self._write('changed.json', ch)
        at = self.now()
        self._append({'at': at, 'by': by, 'what': what, 'back': True})
        return {'what': what, 'at': at, 'by': by}

    def put_back_all(self, by='owner'):
        done, failed = [], []
        with self.lock:
            for what in WHATS:
                try:
                    r = self.put_back(what, by)
                except Refused:
                    failed.append(what)
                    continue
                if r:
                    done.append(what)
        return done, failed

    def owner(self, body):
        op = body.get('op')
        if op == 'originals':
            with self.lock:
                return self.take_originals(body)
        if op == 'putback':
            what = body.get('what')
            with self.lock:
                try:
                    r = self.put_back(what)
                except Refused as e:
                    return 409, {'error': "couldn't put it back", 'why': e.why}
            if r is None:
                return 200, dict(self.state(), back=[])
            fact = {'key': 'phone_back', 'fills': {'what': SAID[what].replace('their ', '')}}
            self._told('putback', [what], fact)
            return 200, dict(self.state(), back=[what], fact=fact)
        if op == 'putbackAll':
            done, failed = self.put_back_all()
            fact = {'key': 'phone_all_back', 'fills': {}} if done else None
            if done:
                self._told('putbackAll', done, fact)
            return 200, dict(self.state(), back=done, failed=failed, fact=fact)
        return 400, {'error': 'op is originals, putback or putbackAll'}

    def _told(self, op, whats, fact):
        self._say('diary', {'kind': 'phoneset', 'op': op, 'back': whats})
        self._say('broadcast', 'phoneset', {'change': {'back': whats, 'op': op, 'at': self.now(), 'by': 'owner'}})
        self._say('add_events', [{'kind': 'phoneset_back', 'ts': self.now(), 'ttlClass': 'party', 'source': 'house',
                                  'data': {'back': whats, 'fact': fact}}])

    def session_ended(self):
        """H12 calls this when his session closes: with putBackOnEnd on, everything he changed goes back."""
        h = self.house()
        if (h.get('hands') or {}).get('putBackOnEnd') is not True or not self.changed():
            return []
        done, _ = self.put_back_all(by='session')
        if done:
            self._told('sessionEnd', done, {'key': 'phone_all_back', 'fills': {}})
        return done

    # --- what the pages read -----------------------------------------------------------------------------------
    def state(self, probe=False):
        """The rows, what he set last, which originals are kept, the limits. probe: also ask the phone whether its
        brightness reads (the owner's Settings shows the level box only when it doesn't)."""
        h = self.house()
        pa = (h.get('hands') or {}).get('phoneAllowed') or {}
        org, ch = self.originals(), self.changed()
        return {'rows': {w: bool(pa.get(w) is True) for w in WHATS + ('lockScreen',)},
                'last': ch,
                'originals': {'wallpaper': bool(self._file(org.get('wallpaper'))), 'lock': bool(self._file(org.get('lock'))),
                              'brightness': (org.get('owner') or {}).get('brightness'),
                              'brightnessReads': (self.read_brightness() is not None) if probe else None},
                'limits': self._limits_on(h), 'putBackOnEnd': (h.get('hands') or {}).get('putBackOnEnd') is True}

    # --- the routes ---------------------------------------------------------------------------------------------
    def r_state(self, handler, q):
        return 200, self.state(probe=True)

    def r_set(self, handler, obj):
        return self.set(obj.get('what'), obj.get('value'), obj.get('why'))

    def r_owner(self, handler, obj):
        return self.owner(obj)


def init(ctx):
    return PhoneSet(ctx)
