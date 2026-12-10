"""His style (the Closet): data/style/current.json, versions.jsonl and his shelf; /api/style, /api/style/apply (his
changes, with a write token, or a theme) and /api/style/owner. H6 wrote the store and the rules; H15 adds the routes.

His style is a theme layer of his own: tokens and choices, never CSS. Colours are chip names from space/chips.json or
#rrggbb; fonts are the phone's own or an id from space/fonts.json; stickers, phone cases and keyboard skins are ids from
the house sheet (space/art/stickers.json, H8); a pattern is the recipe hands/patterns.py draws (H9). Every change passes validate_style before anything is stored.

The store:
- current.json holds the style in force, with its version number v and the owner's hold (held).
- versions.jsonl gets one line per applied change: {v, at, by, change: {key: [old, new]}, why, session?, op?}, where by
  is 'him', 'owner' or 'theme:<id>'. Past 500 lines the oldest fold into one snapshot line ({by: 'fold', snapshot}), so
  the file stays at 500 lines and every version still in it can be rebuilt.
- shelf/<id>.json holds his pattern recipes ({id, name, recipe, at}); shelf_get(id) gives {name, recipe}.

The rules, on his changes and a theme's (the owner's own operations pass the value rules only):
- known keys only, values in range, colours and ids from the house tables;
- while Readable captions (Safety captionFloor) is on: caption ink on its glass at 4.5:1 or more, and his corner's
  text, which is the same ink on the same glass, the same; the caption size at least 19 px;
- at most 4 changes a minute and 120 a day; one theme changes it at most once a minute; nothing while it is held.
A refusal is {key, fills, field}: the key of its line in js/hands_words.js, never the words themselves."""
import json
import math
import os
import re
import threading
import time

ROUTES = ()

KEYS = ('wall', 'glass', 'ink', 'accent', 'accent2', 'line', 'fonts', 'finish', 'room', 'stickers', 'corner',
        'layout', 'names', 'phone')
COLOUR_KEYS = ('wall', 'glass', 'ink', 'accent', 'accent2', 'line')
NESTED = ('fonts', 'finish', 'room', 'corner', 'layout', 'names', 'phone')

PLAIN = {
    'wall': 'fog', 'glass': 'smoke', 'ink': 'chalk', 'accent': 'aqua', 'accent2': 'peach', 'line': 'steel',
    'fonts': {'caption': 'phone', 'card': 'phone', 'corner': 'phone'},
    'finish': {'radius': 16, 'blur': 10, 'border': 'none', 'shadow': 'none', 'grain': 'none'},
    'room': {'kind': 'solid', 'stops': [], 'angle': 180, 'pattern': None, 'blur': 0, 'dim': 0},
    'stickers': [],
    'corner': {'side': 'right', 'size': 'small', 'widgets': []},
    'layout': {'captionPos': 'bottom', 'captionSize': 19, 'cardSide': 'right', 'framing': None},
    'names': {'room': 'Room', 'start': 'Start', 'closet': 'Closet', 'workshop': 'Workshop', 'phone': 'Phone',
              'phoneName': 'Phone', 'widgets': {}},
    'phone': {'case': 'plain', 'keyboard': 'plain', 'thumb': 'aqua'},
}

RADIUS = (0, 28)
BLUR = (0, 20)
BORDERS = ('none', 'hairline', 'double', 'stitched', 'dashed')
SHADOWS = ('none', 'soft', 'hard')
GRAINS = ('none', 'light')
ROOM_KINDS = ('solid', 'gradient', 'pattern')
PATTERNS = ('stripes', 'gingham', 'houndstooth', 'leopard', 'toile')
PATTERN_ANGLES = (0, 45, 90)           # hands/patterns.py's (H9): its ANGLES, SCALE_MIN/MAX, MAX_COLORS, seed
PATTERN_SCALE = (4, 120)               # px: one band, check, tooth repeat, spot or wave quarter
PATTERN_COLORS = (2, 4)
SEED_MAX = 2 ** 32
ROOM_BLUR = (0, 20)
ROOM_DIM = (0, 80)                     # per cent
STICKERS_MAX = 12
SLOTS = tuple(['corner-%d' % i for i in range(1, 5)] + ['left-%d' % i for i in range(1, 4)] +
              ['right-%d' % i for i in range(1, 4)] + ['start-%d' % i for i in range(1, 7)])
CORNER_SIDES = ('left', 'right')
CORNER_SIZES = ('small', 'medium', 'large')
WIDGETS_MAX = 3
CAPTION_POS = ('bottom', 'middle')
CAPTION_SIZE = (12, 40)
CARD_SIDES = ('left', 'right')
FRAMINGS = (None, 'face', 'bust', 'full')       # None: the owner's framing
NAME_KEYS = ('room', 'start', 'closet', 'workshop', 'phone', 'phoneName')
NAME_MAX = 40
WIDGET_NAMES_MAX = 12
WHY_MAX = 200

# Readable captions (the Safety item captionFloor): WCAG contrast of his caption ink on his glass, which the page draws
# at GLASS_ALPHA (js/style.js holds the same number); checked against the glass over white and over black, the worst
# of what can sit behind it
GLASS_ALPHA = 0.86
FLOOR_RATIO = 4.5
CAPTION_MIN_PX = 19

PER_MINUTE = 4
PER_DAY = 120
THEME_GAP_MS = 60_000
MINUTE_MS = 60_000
DAY_MS = 24 * 3600_000

VERSIONS_MAX = 500
SHELF_MAX = 100

HEX = re.compile(r'^#[0-9a-f]{6}$')
ID = re.compile(r'^[a-z0-9][a-z0-9_-]{0,39}$')
SHELF_ID = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$')     # inside hands/phoneset.py's ^[A-Za-z0-9_-]{1,64}$
_CUT = re.compile('[\u0000-\u001f\u007f-\u009f؜‎‏‪-‮⁦-⁩]')

APP_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _copy(x):
    return json.loads(json.dumps(x))


def plain():
    """His style with nothing of his in it: today's look (the owner's tokens in css/app.css), version 0, not held."""
    s = _copy(PLAIN)
    s['v'] = 0
    s['held'] = False
    return s


def clean_text(t, n):
    """Control and direction-override characters out, whitespace folded, cut to n."""
    t = _CUT.sub(' ', str(t if t is not None else ''))
    return ' '.join(t.split())[:n]


def _refuse(key, field, **fills):
    return {'key': key, 'fills': fills, 'field': field}


def _bad(field):
    return _refuse('style_refused_bad', field)


def _int_in(v, lo_hi):
    return isinstance(v, int) and not isinstance(v, bool) and lo_hi[0] <= v <= lo_hi[1]


# --- the house tables -------------------------------------------------------------------------------------------------

class Tables:
    """space/chips.json, space/fonts.json and the house sheet (space/art/stickers.json, H8's: {stickers, cases,
    keyboards}, each a list of ids). A missing sheet means no stickers and only the plain case and keyboard."""

    def __init__(self, root=APP_ROOT):
        def load(*p):
            try:
                with open(os.path.join(root, *p), encoding='utf-8') as f:
                    return json.load(f)
            except (OSError, ValueError):
                return None
        chips = (load('space', 'chips.json') or {}).get('chips') or []
        self.chips = {}
        for c in chips:
            if isinstance(c, dict) and isinstance(c.get('name'), str) and HEX.match(str(c.get('hex', '')).lower()):
                self.chips[c['name'].lower()] = (c['name'], c['hex'].lower())
        fonts = load('space', 'fonts.json') or {}
        self.fonts = {'phone'} | {f['id'] for f in (fonts.get('fonts') or [])
                                  if isinstance(f, dict) and isinstance(f.get('id'), str)}
        sheet = load('space', 'art', 'stickers.json') or {}
        ids = lambda k: {x for x in (sheet.get(k) or []) if isinstance(x, str) and ID.match(x)}
        self.stickers = ids('stickers')
        self.cases = {'plain'} | ids('cases')
        self.keyboards = {'plain'} | ids('keyboards')

    def colour(self, v):
        """A chip name (any case; stored as the book writes it) or #rrggbb (stored lower case); None if neither."""
        if not isinstance(v, str):
            return None
        s = v.strip()
        if HEX.match(s.lower()):
            return s.lower()
        c = self.chips.get(s.lower())
        return c[0] if c else None

    def hex(self, v):
        c = self.colour(v)
        if c is None:
            return None
        return c if c.startswith('#') else self.chips[c.lower()][1]


# --- contrast (WCAG 2 relative luminance) --------------------------------------------------------------------------------

def _rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def luminance(h):
    def lin(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(c) for c in _rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def over(fg, alpha, bg):
    """fg at alpha over bg, rounded half up per channel (the same as js/style.js)."""
    f, b = _rgb(fg), _rgb(bg)
    return '#' + ''.join('%02x' % int(math.floor(alpha * x + (1 - alpha) * y + 0.5)) for x, y in zip(f, b))


def caption_contrast(ink_hex, glass_hex):
    """The worst contrast of his caption ink on his glass, the glass over white and over black."""
    return min(contrast(ink_hex, over(glass_hex, GLASS_ALPHA, '#ffffff')),
               contrast(ink_hex, over(glass_hex, GLASS_ALPHA, '#000000')))


# --- the rules -------------------------------------------------------------------------------------------------------------

def _check_value(key, v, t):
    """None if v is a whole valid value for key, else a refusal. Returns (normalised value, refusal)."""
    if key in COLOUR_KEYS:
        c = t.colour(v)
        return (c, None) if c else (None, _bad(key))
    if not isinstance(v, (dict, list)) and key != 'stickers':
        return None, _bad(key)
    if key == 'fonts':
        if not isinstance(v, dict) or set(v) != set(PLAIN['fonts']):
            return None, _bad(key)
        for k, f in v.items():
            if f not in t.fonts:
                return None, _bad('fonts.' + k)
        return dict(v), None
    if key == 'finish':
        if not isinstance(v, dict) or set(v) != set(PLAIN['finish']):
            return None, _bad(key)
        ok = (_int_in(v['radius'], RADIUS) and _int_in(v['blur'], BLUR) and v['border'] in BORDERS and
              v['shadow'] in SHADOWS and v['grain'] in GRAINS)
        return (dict(v), None) if ok else (None, _bad(key))
    if key == 'room':
        return _check_room(v, t)
    if key == 'stickers':
        if not isinstance(v, list) or len(v) > STICKERS_MAX:
            return None, _bad(key)
        out, slots = [], set()
        for s in v:
            if not isinstance(s, dict) or set(s) != {'id', 'slot'} or s['id'] not in t.stickers or \
                    s['slot'] not in SLOTS or s['slot'] in slots:
                return None, _bad(key)
            slots.add(s['slot'])
            out.append({'id': s['id'], 'slot': s['slot']})
        return out, None
    if key == 'corner':
        if not isinstance(v, dict) or set(v) != set(PLAIN['corner']):
            return None, _bad(key)
        w = v['widgets']
        ok = (v['side'] in CORNER_SIDES and v['size'] in CORNER_SIZES and isinstance(w, list) and len(w) <= WIDGETS_MAX
              and all(isinstance(x, str) and ID.match(x) for x in w) and len(set(w)) == len(w))
        return ({'side': v['side'], 'size': v['size'], 'widgets': list(w)}, None) if ok else (None, _bad(key))
    if key == 'layout':
        if not isinstance(v, dict) or set(v) != set(PLAIN['layout']):
            return None, _bad(key)
        ok = (v['captionPos'] in CAPTION_POS and _int_in(v['captionSize'], CAPTION_SIZE) and
              v['cardSide'] in CARD_SIDES and v['framing'] in FRAMINGS)
        return (dict(v), None) if ok else (None, _bad(key))
    if key == 'names':
        if not isinstance(v, dict) or set(v) != set(PLAIN['names']):
            return None, _bad(key)
        out = {}
        for k in NAME_KEYS:
            n = v[k]
            if not isinstance(n, str) or not clean_text(n, NAME_MAX + 1) or len(clean_text(n, NAME_MAX + 1)) > NAME_MAX:
                return None, _bad('names.' + k)
            out[k] = clean_text(n, NAME_MAX)
        w = v['widgets']
        if not isinstance(w, dict) or len(w) > WIDGET_NAMES_MAX:
            return None, _bad('names.widgets')
        out['widgets'] = {}
        for wid, n in w.items():
            c = clean_text(n, NAME_MAX + 1) if isinstance(n, str) else ''
            if not ID.match(str(wid)) or not c or len(c) > NAME_MAX:
                return None, _bad('names.widgets')
            out['widgets'][wid] = c
        return out, None
    if key == 'phone':
        if not isinstance(v, dict) or set(v) != set(PLAIN['phone']):
            return None, _bad(key)
        thumb = t.colour(v['thumb'])
        if v['case'] not in t.cases or v['keyboard'] not in t.keyboards or not thumb:
            return None, _bad(key)
        return {'case': v['case'], 'keyboard': v['keyboard'], 'thumb': thumb}, None
    return None, _bad(key)


def _check_pattern(p, t):
    """A recipe hands/patterns.py draws: {kind, colors (2 to 4), scale (px), angle, seed?}; None if not."""
    if not isinstance(p, dict) or not {'kind', 'colors', 'scale', 'angle'} <= set(p) <= {'kind', 'colors', 'scale',
                                                                                           'angle', 'seed'}:
        return None
    cols = p['colors']
    if p['kind'] not in PATTERNS or not _int_in(p['scale'], PATTERN_SCALE) or p['angle'] not in PATTERN_ANGLES or \
            isinstance(p['angle'], bool) or not isinstance(cols, list) or \
            not PATTERN_COLORS[0] <= len(cols) <= PATTERN_COLORS[1]:
        return None
    if 'seed' in p and not _int_in(p['seed'], (0, SEED_MAX - 1)):
        return None
    norm = [t.colour(c) for c in cols]
    if not all(norm):
        return None
    out = {'kind': p['kind'], 'colors': norm, 'scale': p['scale'], 'angle': p['angle']}
    if 'seed' in p:
        out['seed'] = p['seed']
    return out


def _check_room(v, t):
    if not isinstance(v, dict) or set(v) != set(PLAIN['room']):
        return None, _bad('room')
    stops = v['stops']
    if v['kind'] not in ROOM_KINDS or not isinstance(stops, list) or not _int_in(v['angle'], (0, 359)) or \
            not _int_in(v['blur'], ROOM_BLUR) or not _int_in(v['dim'], ROOM_DIM):
        return None, _bad('room')
    norm = [t.colour(c) for c in stops]
    if not all(norm):
        return None, _bad('room.stops')
    pattern = None
    if v['kind'] == 'solid' and len(norm) > 1:
        return None, _bad('room.stops')
    if v['kind'] == 'gradient' and not 2 <= len(norm) <= 3:
        return None, _bad('room.stops')
    if v['kind'] == 'pattern':
        pattern = _check_pattern(v['pattern'], t)
        if pattern is None or norm:
            return None, _bad('room.pattern')
    elif v['pattern'] is not None:
        return None, _bad('room.pattern')
    return {'kind': v['kind'], 'stops': norm, 'angle': v['angle'], 'pattern': pattern, 'blur': v['blur'],
            'dim': v['dim']}, None


def readable(style, tables):
    """(ok, refusal) for Readable captions: the caption pair and the caption size."""
    ink, glass = tables.hex(style['ink']), tables.hex(style['glass'])
    if ink is None or glass is None or caption_contrast(ink, glass) < FLOOR_RATIO:
        return False, _refuse('style_refused_captions', 'ink/glass')
    if style['layout']['captionSize'] < CAPTION_MIN_PX:
        return False, _refuse('style_refused_captions', 'layout.captionSize')
    return True, None


def validate_style(cur, change, caption_floor_on, tables=None):
    """(new, None) or (None, refusal). cur is the style in force; change holds some top-level keys, and a nested key
    (fonts, finish, room, corner, layout, names, phone) may carry only some of its own keys: they merge into cur's.
    room.pattern, stickers and the lists inside are replaced whole. v and held are never his to set."""
    t = tables or Tables()
    if not isinstance(change, dict) or not change:
        return None, _bad('change')
    for k in change:
        if k not in KEYS:
            return None, _bad(str(k)[:40])
    base = normalise(cur, t)
    new = _copy(base)
    for k, v in change.items():
        if k in NESTED:
            if not isinstance(v, dict) or not v or any(sk not in PLAIN[k] for sk in v):
                return None, _bad(k)
            merged = dict(base[k])
            merged.update(_copy(v))
            v = merged
        val, why = _check_value(k, v, t)
        if why:
            return None, why
        new[k] = val
    if caption_floor_on:
        ok, why = readable(new, t)
        if not ok:
            return None, why
    return new, None


def normalise(obj, tables=None):
    """A whole style from whatever was stored: each key that fails its rule reads as plain's (a hand-edited file)."""
    t = tables or Tables()
    out = plain()
    if not isinstance(obj, dict):
        return out
    for k in KEYS:
        if k in obj:
            val, why = _check_value(k, obj[k], t)
            if not why:
                out[k] = val
    v = obj.get('v')
    out['v'] = v if isinstance(v, int) and not isinstance(v, bool) and v >= 0 else 0
    out['held'] = obj.get('held') is True
    return out


def diff(a, b):
    """{key: [old, new]} for each top-level style key that differs."""
    return {k: [_copy(a[k]), _copy(b[k])] for k in KEYS if a.get(k) != b.get(k)}


def _by_ok(by):
    return by in ('him', 'owner') or (isinstance(by, str) and by.startswith('theme:') and bool(ID.match(by[6:])))


def _counted(line):
    by = line.get('by') if isinstance(line, dict) else None
    return by == 'him' or (isinstance(by, str) and by.startswith('theme:'))


# --- the store ----------------------------------------------------------------------------------------------------------

class Style:
    def __init__(self, ctx):
        self.ctx = ctx
        self._lock = threading.RLock()
        self._tables = None

    # the place
    def _dir(self, *p):
        return self.ctx.dp('style', *p)

    @property
    def tables(self):
        if self._tables is None:
            self._tables = Tables(getattr(self.ctx, 'ROOT', None) or APP_ROOT)
        return self._tables

    def _now(self, now):
        return int(now if now is not None else self.ctx.now_ms())

    def _write(self, path, text):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = '%s.%d.tmp' % (path, threading.get_ident())
        with open(tmp, 'w', encoding='utf-8') as f:
            f.write(text)
        os.replace(tmp, path)

    def _lines(self):
        out = []
        try:
            with open(self._dir('versions.jsonl'), encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        try:
                            obj = json.loads(line)
                        except ValueError:
                            continue
                        if isinstance(obj, dict) and isinstance(obj.get('v'), int):
                            out.append(obj)
        except OSError:
            pass
        return out

    def _dump(self, lines):
        return ''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in lines)

    def floor_on(self, house=None):
        h = self.ctx.load_house() if house is None else house
        return bool(self.ctx.safety_on(h, 'captionFloor'))

    # reading
    def current(self):
        """The style in force (plain when nothing is stored)."""
        with self._lock:
            try:
                with open(self._dir('current.json'), encoding='utf-8') as f:
                    obj = json.load(f)
            except (OSError, ValueError):
                obj = None
            if obj is None:
                lines = self._lines()
                s = self.state_at(lines[-1]['v'], lines) if lines else None
                return s if s is not None else plain()
            return normalise(obj, self.tables)

    def versions(self, n=50):
        """The last n version lines, oldest first."""
        with self._lock:
            return self._lines()[-n:] if n else []

    def state_at(self, v, lines=None):
        """The style as it stood right after version v (plain at 0), or None once v has folded away or never was."""
        with self._lock:
            lines = self._lines() if lines is None else lines
            s = plain()
            if v == 0 and not (lines and lines[0].get('by') == 'fold'):
                return s
            found = False
            for i, line in enumerate(lines):
                if line.get('by') == 'fold':
                    if i != 0:
                        continue
                    if v < line['v']:
                        return None
                    s = normalise(dict(line.get('snapshot') or {}, v=line['v']), self.tables)
                    s['held'] = False
                    found = line['v'] == v
                    continue
                if line['v'] > v:
                    break
                for k, pair in (line.get('change') or {}).items():
                    if k in KEYS and isinstance(pair, list) and len(pair) == 2:
                        s[k] = _copy(pair[1])
                s['v'] = line['v']
                found = found or line['v'] == v
            if not found:
                return None
            out = normalise(s, self.tables)
            out['held'] = False
            return out

    # the rate (his changes and a theme's)
    def rate_refusal(self, by, now=None, lines=None):
        if not (by == 'him' or by.startswith('theme:')):
            return None
        now = self._now(now)
        lines = self._lines() if lines is None else lines
        mine = [x for x in lines if _counted(x) and isinstance(x.get('at'), int)]
        if by.startswith('theme:') and any(x['by'] == by and now - x['at'] < THEME_GAP_MS for x in mine):
            return _refuse('style_refused_theme', 'rate')
        if sum(1 for x in mine if now - x['at'] < MINUTE_MS) >= PER_MINUTE:
            return _refuse('style_refused_rate', 'rate', n=PER_MINUTE)
        if sum(1 for x in mine if now - x['at'] < DAY_MS) >= PER_DAY:
            return _refuse('style_refused_day', 'rate', n=PER_DAY)
        return None

    # writing
    def _commit(self, cur, new, by, why, now, session=None, op=None, lines=None):
        """Stores new as the next version. Returns {current, v} (no new version when nothing differs)."""
        change = diff(cur, new)
        if not change:
            return {'current': cur, 'v': cur['v'], 'same': True}
        lines = self._lines() if lines is None else lines
        v = max([cur['v']] + [x['v'] for x in lines]) + 1
        line = {'v': v, 'at': now, 'by': by, 'change': change, 'why': clean_text(why, WHY_MAX)}
        if session is not None:
            line['session'] = clean_text(session, 40)
        if op:
            line['op'] = op
        lines = lines + [line]
        if len(lines) > VERSIONS_MAX:
            lines = self._fold(lines)
        out = _copy(new)
        out['v'] = v
        out['held'] = cur['held']
        self._write(self._dir('versions.jsonl'), self._dump(lines))
        self._write(self._dir('current.json'), json.dumps(out, ensure_ascii=False, indent=1) + '\n')
        return {'current': out, 'v': v}

    def _fold(self, lines):
        """The oldest lines into one snapshot line, so the file holds VERSIONS_MAX lines."""
        cut = len(lines) - VERSIONS_MAX + 1
        old, keep = lines[:cut], lines[cut:]
        last = old[-1]
        snap = self.state_at(last['v'], old)
        if snap is None:
            snap = plain()
        snap = {k: snap[k] for k in KEYS}
        folded = sum((x.get('folded') or 1) if x.get('by') == 'fold' else 1 for x in old)
        return [{'v': last['v'], 'at': last.get('at'), 'by': 'fold', 'snapshot': snap, 'folded': folded}] + keep

    def apply(self, change, by, why='', session=None, now=None):
        """His change ('him'), a theme's ('theme:<id>') or the owner's ('owner'): {current, v} or {refused, reason}."""
        if not _by_ok(by):
            return {'refused': True, 'reason': _bad('by')}
        now = self._now(now)
        with self._lock:
            cur = self.current()
            lines = self._lines()
            if by != 'owner':
                if cur['held']:
                    return {'refused': True, 'reason': _refuse('style_refused_held', 'held')}
                r = self.rate_refusal(by, now, lines)
                if r:
                    return {'refused': True, 'reason': r}
            new, r = validate_style(cur, change, self.floor_on(), self.tables)
            if r:
                return {'refused': True, 'reason': r}
            return self._commit(cur, new, by, why, now, session=session, lines=lines)

    # the owner's operations (H15's /api/style/owner calls these)
    def reset(self, now=None):
        """Back to plain as a new version; his versions stay."""
        with self._lock:
            cur = self.current()
            return self._commit(cur, plain(), 'owner', '', self._now(now), op='reset')

    def goto(self, v, now=None):
        """The style as it was right after version v, as a new version. None when v is gone."""
        with self._lock:
            lines = self._lines()
            then = self.state_at(v, lines) if isinstance(v, int) and not isinstance(v, bool) else None
            if then is None:
                return None
            cur = self.current()
            out = self._commit(cur, then, 'owner', '', self._now(now), op='goto:%d' % v, lines=lines)
            return out

    def undo(self, now=None):
        """Takes back his (or a theme's) latest change that is still in force, key by key. None when there is none."""
        with self._lock:
            lines = self._lines()
            undone = {int(x['op'][5:]) for x in lines if str(x.get('op', '')).startswith('undo:')}
            target = next((x for x in reversed(lines) if _counted(x) and x['v'] not in undone), None)
            if target is None:
                return None
            cur = self.current()
            new = _copy(cur)
            for k, pair in (target.get('change') or {}).items():
                if k in KEYS and isinstance(pair, list) and len(pair) == 2:
                    new[k] = _copy(pair[0])
            new = normalise(new, self.tables)
            new['held'] = cur['held']
            out = self._commit(cur, new, 'owner', '', self._now(now), op='undo:%d' % target['v'], lines=lines)
            out['what'] = sorted((target.get('change') or {}).keys())
            return out

    def set_held(self, held):
        """The owner's hold: stored in current.json; no version (it changes nothing he sees but the lock)."""
        with self._lock:
            cur = self.current()
            cur['held'] = bool(held)
            self._write(self._dir('current.json'), json.dumps(cur, ensure_ascii=False, indent=1) + '\n')
            return cur

    # his shelf of pattern recipes
    def shelf_get(self, sid):
        """{id, name, recipe} for one shelf id (hands/phoneset.py draws his wallpaper from it), or None. A file holding
        {name, recipe} or the bare recipe reads the same."""
        if not isinstance(sid, str) or not SHELF_ID.match(sid):
            return None
        with self._lock:
            try:
                with open(self._dir('shelf', sid + '.json'), encoding='utf-8') as f:
                    obj = json.load(f)
            except (OSError, ValueError):
                return None
            if not isinstance(obj, dict):
                return None
            raw = obj.get('recipe') if isinstance(obj.get('recipe'), dict) else obj
            r = _check_pattern({k: raw[k] for k in raw if k in ('kind', 'colors', 'scale', 'angle', 'seed')}, self.tables)
            if r is None:
                return None
            name = obj.get('name') if isinstance(obj.get('recipe'), dict) else ''
            return {'id': sid, 'name': clean_text(name, NAME_MAX), 'recipe': r, 'at': obj.get('at')}

    def shelf(self):
        """Every recipe on his shelf, by id."""
        with self._lock:
            try:
                names = sorted(os.listdir(self._dir('shelf')))
            except OSError:
                return []
            out = (self.shelf_get(n[:-5]) for n in names if n.endswith('.json') and not n.startswith('.'))
            return [x for x in out if x]

    def shelf_put(self, sid, recipe, name='', now=None):
        """Keeps one pattern recipe on his shelf ({id, name, recipe, at}); None when the id or recipe is bad or the
        shelf is full."""
        with self._lock:
            if not isinstance(sid, str) or not SHELF_ID.match(sid):
                return None
            r = _check_pattern(recipe, self.tables)
            if r is None:
                return None
            have = {x['id'] for x in self.shelf()}
            if sid not in have and len(have) >= SHELF_MAX:
                return None
            obj = {'id': sid, 'name': clean_text(name, NAME_MAX), 'recipe': r, 'at': self._now(now)}
            self._write(self._dir('shelf', sid + '.json'), json.dumps(obj, ensure_ascii=False) + '\n')
            return obj


def init(ctx):
    return Style(ctx)
