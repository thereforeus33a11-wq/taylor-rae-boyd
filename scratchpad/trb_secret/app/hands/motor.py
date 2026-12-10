"""The motor (H4): his move on a screenful turned into a plan with a body's timing. Reach, press, drag, the thumb that
misses now and then, letters one at a time with slips and fixes. Values from design 3.6; starting values, tuned by
watching him on the phone.

Pure and seeded: every function that draws takes a random.Random (screen.py seeds one per session and step, see
Motor.rng), touches nothing outside its arguments and uses the standard library only. A plan is the shape of plan
section 3.6, in frame CSS px with t in ms from the plan's start; the house script in his page plays it (space.js) and
the record keeps every gesture's timing. The plan's latencyMs and hesitateMs come before t = 0.

His phone is 412 x 915 CSS px, so millimetres convert at 6.3 CSS px a mm (160 CSS px an inch): the 1.2 mm spread is
about 7.6 px, the 1.5 mm low landing about 9.5 px, a 7 mm target 44 px.

It is there so his time on a screen takes a body's time."""
import math
import random

ROUTES = ()

PHONE = {'w': 412, 'h': 915}
PX_PER_MM = 6.3
SPREAD_PX = 7.6          # 1.2 mm: how far off centre the pad lands (one standard deviation on each axis)
LOW_PX = 9.5             # 1.5 mm: the pad lands under where he aims (his long nails)
SMALL_PX = 44            # 7 mm: under this a target can be missed
MISS_RATE = 0.04         # on small targets; onto dead space beside it, never onto another or a locked control
HOVER_RATE = 1 / 40      # a tap after a short hover (the owner's card shows it; the page ignores it)
OVERSHOOT_RATE = 1 / 25  # a scroll that goes past and comes back a bit
SHORT_RATE = 1 / 30      # a scroll that falls short
SLIP_RATE = 1 / 35       # a neighbouring key, per letter
QUICK_FIX = 0.7          # slips seen within one to three letters and fixed with backspaces
READ_WPM = 220           # a touch under average
SCREENFUL_MAX_MS = 90000  # at most 90 s on one screenful, whatever his pace (design 3.2)
FEEL_FRESH_MS = 60000    # his last feel shifts his pace while it is this fresh
STEP_MS = 16             # one stroke point a frame
SETTLE_STILL_MS = 300    # the look waits for the layout to be still this long (space.js), or SETTLE_MAX_MS
SETTLE_MAX_MS = 1500

# his energy band (js/life.js energyBand, through ENERGY_WORDS): durations x, slips and overshoots x
BANDS = {'sharp': (0.85, 0.7), 'fine': (1.0, 1.0), 'low': (1.2, 1.3), 'slow': (1.45, 1.6)}
BAND_NAMES = {'wide awake': 'sharp', 'sleepy': 'slow'}   # life.js's own names for the two ends
# where each band sits on life.js's energy (0-100: wide awake >= 80, fine >= 50, low >= 35, sleepy under 35), so
# session fatigue can move him smoothly from one band's numbers toward the next
BAND_ENERGY = {'sharp': 90.0, 'fine': 65.0, 'low': 42.5, 'slow': 25.0}
# life.js: talk adds 12 fatigue an hour (0.2 a minute), capped at 20; ten minutes on his phone count as twenty of talk
FATIGUE_PER_PHONE_MIN = 0.4
FATIGUE_MAX = 20.0

# his last feel (a face name, js/feel.js FACES), while fresh: what it multiplies
MOOD = {
    'annoyed': {'dur': 0.85, 'over': 1.5},
    'angry': {'dur': 0.85, 'over': 1.5},
    'grin': {'read': 1.15},
    'smile': {'read': 1.15},
    'surprised': {'read': 1.15},
    'think': {'read': 1.15},
    'sad': {'dur': 1.2},
    'worried': {'dur': 1.2},
}

FIELD_KINDS = {
    'casual': 'casual', 'text': 'casual', 'post': 'casual', 'bio': 'casual', 'note': 'casual', 'search': 'casual',
    'code': 'code', 'editor': 'code', 'address': 'code', 'url': 'code',
    'name': 'name', 'names': 'name', 'handle': 'name', 'signup': 'name',
}
LEFT_IN = {'casual': 0.02, 'code': 0.008, 'name': 0.0}   # share of words left with a slip in them

WEIGHTY = ('apply', 'set as wallpaper', 'run', 'save', 'put up')

QWERTY = ('1234567890', 'qwertyuiop', 'asdfghjkl', 'zxcvbnm')


def _neighbours():
    out = {}
    for r, row in enumerate(QWERTY):
        for c, ch in enumerate(row):
            near = []
            for rr, cc in ((r, c - 1), (r, c + 1), (r - 1, c), (r - 1, c + 1), (r + 1, c - 1), (r + 1, c)):
                if 0 <= rr < len(QWERTY) and 0 <= cc < len(QWERTY[rr]):
                    near.append(QWERTY[rr][cc])
            out[ch] = tuple(near)
    return out


NEIGHBOURS = _neighbours()


def neighbour(ch, rng):
    """A key next to ch on a QWERTY layout, in ch's case; None for a key with none (symbols, space)."""
    near = NEIGHBOURS.get(ch.lower())
    if not near:
        return None
    k = rng.choice(near)
    return k.upper() if ch.isupper() else k


# ---- pace ----

def _band(band):
    b = BAND_NAMES.get(str(band or '').strip().lower(), str(band or '').strip().lower())
    return b if b in BANDS else 'fine'


def _interp(energy, i):
    pts = sorted((BAND_ENERGY[b], BANDS[b][i]) for b in BANDS)
    if energy <= pts[0][0]:
        return pts[0][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if energy <= x1:
            return y0 + (y1 - y0) * (energy - x0) / (x1 - x0)
    return pts[-1][1]


def _feel_face(feel):
    """The face of his last feel while it is fresh: from None, a face name (taken as fresh) or {face | name, ageMs}."""
    if not feel:
        return None
    if isinstance(feel, str):
        return feel.strip().lower()
    if isinstance(feel, dict):
        face = feel.get('face') or feel.get('name')
        age = feel.get('ageMs')
        if not isinstance(face, str):
            return None
        if age is None or not isinstance(age, (int, float)) or age < 0 or age >= FEEL_FRESH_MS:
            return None
        return face.strip().lower()
    return None


def pace(band='fine', feel=None, fatigue_min=0):
    """His pace for a move: band is his energy band ('sharp' | 'fine' | 'low' | 'slow', or life.js's 'wide awake' and
    'sleepy'); feel his last feel ({face, ageMs}, used while under 60 s old); fatigue_min his minutes on his phone this
    session, counted as twice that of talk on his energy, so the band's numbers drift toward the next band's.

    Returns {band, energy, dur, read, slip, over, face}: dur multiplies every duration, read every take-in, linger and
    hesitation, slip the slip and miss rates, over the overshoot rate."""
    b = _band(band)
    try:
        minutes = max(0.0, float(fatigue_min or 0))
    except (TypeError, ValueError):
        minutes = 0.0
    energy = BAND_ENERGY[b] - min(FATIGUE_MAX, minutes * FATIGUE_PER_PHONE_MIN)
    dur, slip = _interp(energy, 0), _interp(energy, 1)
    face = _feel_face(feel)
    m = MOOD.get(face, {})
    dur *= m.get('dur', 1.0)
    read = dur * m.get('read', 1.0)
    over = slip * m.get('over', 1.0)
    return {'band': b, 'energy': round(energy, 2), 'dur': round(dur, 4), 'read': round(read, 4), 'slip': round(slip, 4),
            'over': round(over, 4), 'face': face if face in MOOD else None}


FINE = pace()


def _pace(p):
    return p if isinstance(p, dict) and 'dur' in p else FINE


def _rng(rng):
    return rng if rng is not None else random.Random(0)


def _ms(v):
    return int(round(v))


# ---- taking a screenful in ----

def take_in_ms(mode, words=0, page_new=False, pace=None, rng=None):
    """How long the screen is held still for his look, in ms (design 3.2), times his pace. mode: 'glance' (1.2 to
    2.5 s, 2 to 4 s on a page just opened, never under 0.8 s), 'skim' (words x 0.3 at 220 a minute, at least 2 s),
    'read' (words at 220 a minute, 3 to 90 s) or 'closer' (2 to 6 s; 'look closer' too). Never over 90 s a screenful,
    his pace applied. Without rng a range gives its middle."""
    p = _pace(pace)
    m = 'closer' if mode in ('closer', 'look closer') else mode
    try:
        n = max(0, int(words or 0))
    except (TypeError, ValueError):
        n = 0

    def pick(lo, hi):
        return rng.uniform(lo, hi) if rng is not None else (lo + hi) / 2

    if m == 'glance':
        base = pick(2000, 4000) if page_new else pick(1200, 2500)
    elif m == 'skim':
        base = max(2000.0, n * 0.3 / READ_WPM * 60000)
    elif m == 'read':
        base = min(float(SCREENFUL_MAX_MS), max(3000.0, n / READ_WPM * 60000))
    elif m == 'closer':
        base = pick(2000, 6000)
    else:
        raise ValueError('mode: ' + str(mode))
    ms = base * p['read']
    if m == 'glance':
        ms = max(800.0, ms)
    return _ms(min(float(SCREENFUL_MAX_MS), ms))


def hesitation(weighty=True, pace=None, rng=None):
    """The beat before something weighty (Apply, Set as wallpaper, Run, Save, Put up): 0.5 to 2 s times his pace; 0
    for anything else."""
    if not weighty:
        return 0
    p = _pace(pace)
    base = _rng(rng).uniform(500, 2000)
    return _ms(base * p['read'])


def is_weighty(label):
    """True for a control whose visible label is one of the weighty ones."""
    s = ' '.join(str(label or '').lower().split())
    return any(s == w or s.startswith(w + ' ') for w in WEIGHTY)


# ---- geometry ----

def _box(b):
    return {'x': float(b['x']), 'y': float(b['y']), 'w': max(1.0, float(b['w'])), 'h': max(1.0, float(b['h'])),
            'id': b.get('id')}


def _inside(x, y, b, pad=0.0):
    return b['x'] - pad <= x <= b['x'] + b['w'] + pad and b['y'] - pad <= y <= b['y'] + b['h'] + pad


def _centre(b):
    return b['x'] + b['w'] / 2, b['y'] + b['h'] / 2


def _vp(viewport):
    v = viewport or PHONE
    return {'w': float(v.get('w', PHONE['w'])), 'h': float(v.get('h', PHONE['h']))}


def _rest(vp):
    """Where his thumb rests over the phone between moves: lower right."""
    return vp['w'] * 0.7, vp['h'] * 0.85


def _others(box, others):
    out = []
    for o in others or ():
        ob = _box(o)
        if ob['id'] is not None and ob['id'] == box['id']:
            continue
        if (ob['x'], ob['y'], ob['w'], ob['h']) == (box['x'], box['y'], box['w'], box['h']):
            continue
        out.append(ob)
    return out


def tap_latency(distance, size, pace=None, rng=None):
    """From the end of his turn and dwell to the touch: 300 ms + 150 ms x log2(1 + distance / size), plus or minus
    20%, times his pace, kept within 250 to 1,400 ms. Without rng no jitter."""
    p = _pace(pace)
    base = 300 + 150 * math.log2(1 + max(0.0, float(distance)) / max(1.0, float(size)))
    jitter = rng.uniform(0.8, 1.2) if rng is not None else 1.0
    return _ms(min(1400.0, max(250.0, base * jitter * p['dur'])))


def _land(box, blockers, rng):
    cx, cy = _centre(box)
    lo_x, hi_x = box['x'] + min(1.0, box['w'] / 2), box['x'] + box['w'] - min(1.0, box['w'] / 2)
    lo_y, hi_y = box['y'] + min(1.0, box['h'] / 2), box['y'] + box['h'] - min(1.0, box['h'] / 2)
    for _ in range(24):
        x = min(hi_x, max(lo_x, cx + rng.gauss(0, SPREAD_PX)))
        y = min(hi_y, max(lo_y, cy + LOW_PX + rng.gauss(0, SPREAD_PX)))
        if not any(_inside(x, y, o, pad=1.0) for o in blockers):
            return x, y
    # crowded: the first free point on a grid over the box, the centre if none
    for fy in (0.6, 0.5, 0.75, 0.4, 0.25, 0.9, 0.1):
        for fx in (0.5, 0.35, 0.65, 0.2, 0.8, 0.05, 0.95):
            x, y = box['x'] + box['w'] * fx, box['y'] + box['h'] * fy
            if not any(_inside(x, y, o, pad=1.0) for o in blockers):
                return x, y
    return cx, cy


def _dead_space(box, blockers, vp, rng):
    """A point just beside the target that is on nothing: not the target, not another control, inside the screen."""
    for _ in range(40):
        side = rng.choices(('below', 'left', 'right', 'above'), (0.5, 0.2, 0.2, 0.1))[0]
        gap = rng.uniform(3, 12)
        if side in ('below', 'above'):
            x = rng.uniform(box['x'], box['x'] + box['w']) + rng.gauss(0, SPREAD_PX / 3)
            y = box['y'] + box['h'] + gap if side == 'below' else box['y'] - gap
        else:
            y = rng.uniform(box['y'], box['y'] + box['h']) + LOW_PX / 2
            x = box['x'] + box['w'] + gap if side == 'right' else box['x'] - gap
        if not (1 <= x <= vp['w'] - 1 and 1 <= y <= vp['h'] - 1):
            continue
        if _inside(x, y, box, pad=1.0) or any(_inside(x, y, o, pad=2.0) for o in blockers):
            continue
        return x, y
    return None


def _pt(t, x, y, phase):
    return {'t': _ms(t), 'x': round(x, 1), 'y': round(y, 1), 'phase': phase}


def _plan(kind, target=None, latency=0, hesitate=0, points=None, keys=None, missed=False, **more):
    out = {'kind': kind, 'target': target, 'latencyMs': _ms(latency), 'hesitateMs': _ms(hesitate),
           'points': points or [], 'keys': keys or [], 'missed': bool(missed)}
    out.update(more)
    return out


def plan_none():
    """A move with no motion (read, skim, look closer, a wait)."""
    return _plan('none')


def plan_tap(box, from_pt=None, pace=None, rng=None, others=(), viewport=None, weighty=False, hold=False):
    """A beat, then the touch. box is the target {x, y, w, h, id} in frame CSS px; from_pt where his thumb was
    ({x, y}, or resting lower right); others every other touchable on screen, locked ones included. On a target under
    7 mm, 4% (times his slips) land on dead space beside it (missed: true); otherwise the press lands inside the target
    off centre and a touch low, never on another control. Held 60 to 150 ms (600 to 900 for hold)."""
    p, rng, vp = _pace(pace), _rng(rng), _vp(viewport)
    b = _box(box)
    blockers = _others(b, others)
    cx, cy = _centre(b)
    fx, fy = (float(from_pt['x']), float(from_pt['y'])) if from_pt else _rest(vp)
    size = min(b['w'], b['h'])
    latency = tap_latency(math.hypot(cx - fx, cy - fy), size, p, rng)
    held = (rng.uniform(600, 900) if hold else rng.uniform(60, 150)) * p['dur']
    missed = False
    point = None
    if size < SMALL_PX and rng.random() < MISS_RATE * p['slip']:
        point = _dead_space(b, blockers, vp, rng)
        missed = point is not None
    if point is None:
        point = _land(b, blockers, rng)
    x, y = point
    more = {}
    if rng.random() < HOVER_RATE:
        more['hover'] = {'x': round(x + rng.gauss(0, 3), 1), 'y': round(y - rng.uniform(8, 20), 1),
                         'ms': _ms(rng.uniform(120, 400) * p['dur'])}
    hes = hesitation(weighty, p, rng)
    points = [_pt(0, x, y, 'down'), _pt(held, x, y, 'up')]
    return _plan('hold' if hold else 'tap', b['id'], latency, hes, points, missed=missed, **more)


def plan_hold(box, from_pt=None, pace=None, rng=None, others=(), viewport=None, weighty=False):
    """A long press, 600 to 900 ms; it lands as a tap does."""
    return plan_tap(box, from_pt, pace, rng, others, viewport, weighty, hold=True)


# ---- strokes ----

def min_jerk(tau):
    """The minimum-jerk position profile, 0 to 1 over tau 0 to 1."""
    tau = min(1.0, max(0.0, tau))
    return 10 * tau ** 3 - 15 * tau ** 4 + 6 * tau ** 5


def _sagitta(p0, p1, pivot, rng):
    """How far a thumb's arc bows out from the straight line between p0 and p1, pivoting at the base of his thumb."""
    c = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
    r = max(c / 2 + 1, math.hypot(mx - pivot[0], my - pivot[1]))
    s = r - math.sqrt(max(0.0, r * r - (c / 2) ** 2))
    return min(c * 0.08, 36.0, s * rng.uniform(0.8, 1.2)) + rng.uniform(1.5, 4.0)


def _stroke(p0, p1, dur, rng, vp, release_tau=1.0, rest=0.0, t0=0.0):
    """Points along a thumb's arc from p0 to p1 with a minimum-jerk speed. release_tau under 1 lets go while still
    moving (a flick): the path ends at p1 at that point of the profile. rest holds still before the lift."""
    pivot = (vp['w'] + 60, vp['h'] + 80)
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    c = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / c, dx / c
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
    if (mx + nx - pivot[0]) ** 2 + (my + ny - pivot[1]) ** 2 < (mx - pivot[0]) ** 2 + (my - pivot[1]) ** 2:
        nx, ny = -nx, -ny   # bow away from the pivot
    s = _sagitta(p0, p1, pivot, rng)
    ctl = (mx + nx * 2 * s, my + ny * 2 * s)
    end_s = min_jerk(release_tau)
    n = max(2, int(math.ceil(dur / STEP_MS)))
    pts = []
    for i in range(n + 1):
        t = dur * i / n
        u = min_jerk(release_tau * i / n) / end_s
        x = (1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * ctl[0] + u * u * p1[0]
        y = (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * ctl[1] + u * u * p1[1]
        x = min(vp['w'] - 1, max(1.0, x))
        y = min(vp['h'] - 1, max(1.0, y))
        phase = 'down' if i == 0 else ('up' if i == n and rest <= 0 else 'move')
        pts.append(_pt(t0 + t, x, y, phase))
    if rest > 0:
        pts.append(_pt(t0 + dur + rest, pts[-1]['x'], pts[-1]['y'], 'up'))
    # the speed at the moment of letting go, px a ms (0 when he rested first)
    v = (0.0, 0.0)
    if rest <= 0 and len(pts) >= 2:
        a, b = pts[-2], pts[-1]
        dt = max(1, b['t'] - a['t'])
        v = ((b['x'] - a['x']) / dt, (b['y'] - a['y']) / dt)
    return pts, v


def plan_scroll(direction='down', amount=None, speed=None, viewport=None, pace=None, rng=None):
    """A thumb stroke to scroll. A flick (quick, or a lot) lasts 100 to 250 ms over 55 to 90% of the viewport, let go
    while moving, and settles in 450 to 900 ms; a drag (slow, or a bit) lasts 300 to 600 ms and rests 80 to 200 ms
    before the lift. 1 in 25 overshoots and comes back a bit (a second, small drag); 1 in 30 falls short."""
    p, rng, vp = _pace(pace), _rng(rng), _vp(viewport)
    d = 'up' if str(direction).lower().strip() == 'up' else 'down'
    a = str(amount or '').lower().strip()
    sp = str(speed or '').lower().strip()
    flick = sp == 'quick' or (sp != 'slow' and a == 'a lot')
    if flick:
        frac = rng.uniform(0.55, 0.9)
        dur = rng.uniform(100, 250) * p['dur']
    else:
        frac = rng.uniform(0.55, 0.8) if a == 'a lot' else rng.uniform(0.25, 0.45)
        dur = rng.uniform(300, 600) * p['dur']
    r = rng.random()
    overshoot = r < OVERSHOOT_RATE * p['over']
    short = not overshoot and r < OVERSHOOT_RATE * p['over'] + SHORT_RATE * p['slip']
    if overshoot:
        frac *= rng.uniform(1.08, 1.2)
    elif short:
        frac *= rng.uniform(0.55, 0.8)
    frac = min(frac, 0.92)
    dist = frac * vp['h']
    x0 = rng.uniform(0.55, 0.8) * vp['w']
    x1 = min(vp['w'] - 8, max(8.0, x0 + rng.uniform(-30, 12)))
    margin = 0.04 * vp['h']
    if d == 'down':   # content up: the thumb moves up the screen
        y0 = rng.uniform(min(vp['h'] - margin, dist + margin), vp['h'] - margin)
        y1 = y0 - dist
    else:
        y0 = rng.uniform(margin, max(margin, vp['h'] - margin - dist))
        y1 = y0 + dist
    fx, fy = _rest(vp)
    latency = tap_latency(math.hypot(x0 - fx, y0 - fy), 120, p, rng)
    if flick:
        rest = 0.0
        settle = rng.uniform(450, 900) * p['dur']
        pts, v = _stroke((x0, y0), (x1, y1), dur, rng, vp, release_tau=rng.uniform(0.6, 0.78))
    else:
        rest = rng.uniform(80, 200) * p['dur']
        settle = 0.0
        pts, v = _stroke((x0, y0), (x1, y1), dur, rng, vp, rest=rest)
    more = {'gesture': 'flick' if flick else 'drag', 'direction': d, 'durationMs': _ms(dur), 'restMs': _ms(rest),
            'settleMs': _ms(settle), 'distancePx': round(dist, 1), 'releaseV': [round(v[0], 3), round(v[1], 3)],
            'overshoot': overshoot, 'short': short}
    if overshoot:
        back = dist * rng.uniform(0.1, 0.25)
        gap = rng.uniform(150, 350) * p['dur']
        t0 = pts[-1]['t'] + settle + gap
        bx0 = rng.uniform(0.55, 0.8) * vp['w']
        by0 = vp['h'] * rng.uniform(0.45, 0.6)
        by1 = by0 + back if d == 'down' else by0 - back
        bdur = rng.uniform(300, 600) * p['dur']
        brest = rng.uniform(80, 200) * p['dur']
        bpts, _ = _stroke((bx0, by0), (bx0 + rng.uniform(-6, 6), by1), bdur, rng, vp, rest=brest, t0=t0)
        pts = pts + bpts
        more['backPx'] = round(back, 1)
    return _plan('stroke', None, latency, 0, pts, **more)


def plan_swipe(box, direction='left', pace=None, rng=None, viewport=None):
    """A sideways stroke on that thing (a carousel, a story, a slider in his Closet): 150 to 300 ms across most of it,
    let go while moving."""
    p, rng, vp = _pace(pace), _rng(rng), _vp(viewport)
    b = _box(box)
    left = str(direction).lower().strip() != 'right'
    y = min(b['y'] + b['h'] - 1, max(b['y'] + 1, b['y'] + b['h'] / 2 + LOW_PX / 2 + rng.gauss(0, SPREAD_PX / 2)))
    xa = b['x'] + b['w'] * rng.uniform(0.7, 0.85)
    xb = b['x'] + b['w'] * rng.uniform(0.15, 0.3)
    x0, x1 = (xa, xb) if left else (xb, xa)
    dur = rng.uniform(150, 300) * p['dur']
    fx, fy = _rest(vp)
    latency = tap_latency(math.hypot(x0 - fx, y - fy), min(b['w'], b['h']), p, rng)
    pts, v = _stroke((x0, y), (x1, y + rng.uniform(-8, 8)), dur, rng, vp, release_tau=rng.uniform(0.7, 0.85))
    return _plan('stroke', b['id'], latency, 0, pts, gesture='swipe', direction='left' if left else 'right',
                 durationMs=_ms(dur), releaseV=[round(v[0], 3), round(v[1], 3)])


def plan_slider(box, from_val, to_val, pace=None, rng=None, viewport=None, from_pt=None):
    """Grab a slider's knob where it is (from_val, 0 to 1 along the track) and drag it to to_val: 300 to 600 ms, a rest
    of 80 to 200 ms, then the lift; where it ends is a thumb's aim, a couple of px either way."""
    p, rng, vp = _pace(pace), _rng(rng), _vp(viewport)
    b = _box(box)
    fv = min(1.0, max(0.0, float(from_val)))
    tv = min(1.0, max(0.0, float(to_val)))
    y = b['y'] + b['h'] / 2
    x0 = b['x'] + fv * b['w'] + rng.gauss(0, 2)
    x1 = min(b['x'] + b['w'], max(b['x'], b['x'] + tv * b['w'] + rng.gauss(0, 2)))
    y0 = y + rng.gauss(0, 2)
    fx, fy = (float(from_pt['x']), float(from_pt['y'])) if from_pt else _rest(vp)
    latency = tap_latency(math.hypot(x0 - fx, y0 - fy), min(b['h'], SMALL_PX), p, rng)
    dur = rng.uniform(300, 600) * p['dur']
    rest = rng.uniform(80, 200) * p['dur']
    pts, _ = _stroke((x0, y0), (x1, y0 + rng.uniform(-4, 4)), dur, rng, vp, rest=rest)
    value = round((x1 - b['x']) / b['w'], 4)
    return _plan('stroke', b['id'], latency, 0, pts, gesture='slide', durationMs=_ms(dur), restMs=_ms(rest),
                 value=value)


def plan_back(pace=None, rng=None, viewport=None):
    """The edge-swipe back: 150 to 250 ms in from the left edge, let go while moving."""
    p, rng, vp = _pace(pace), _rng(rng), _vp(viewport)
    x0 = rng.uniform(1, 6)
    y0 = vp['h'] * rng.uniform(0.35, 0.7)
    x1 = x0 + rng.uniform(110, 180)
    y1 = y0 + rng.uniform(-20, 20)
    dur = rng.uniform(150, 250) * p['dur']
    fx, fy = _rest(vp)
    latency = tap_latency(math.hypot(x0 - fx, y0 - fy), 60, p, rng)
    pts, v = _stroke((x0, y0), (x1, y1), dur, rng, vp, release_tau=rng.uniform(0.7, 0.85))
    return _plan('back', None, latency, 0, pts, gesture='edge', durationMs=_ms(dur),
                 releaseV=[round(v[0], 3), round(v[1], 3)])


# ---- typing ----

def field_kind(kind):
    """'casual' (a post, a bio, a note, a search), 'code' (code, an address) or 'name' (names, handles, sign-up
    fields, his own names for things)."""
    return FIELD_KINDS.get(str(kind or '').lower().strip(), 'casual')


def _key(ch):
    return 'Enter' if ch == '\n' else ('Tab' if ch == '\t' else ch)


def _typed(keys):
    out = []
    for k in keys:
        if k['key'] == 'Backspace':
            if out:
                out.pop()
        else:
            out.append('\n' if k['key'] == 'Enter' else ('\t' if k['key'] == 'Tab' else k['key']))
    return ''.join(out)


def plan_type(text, kind='casual', pace=None, rng=None):
    """His thumb puts text in the field with focus, one key at a time: about three letters a second (180 to 260 ms
    inside a word, 150 to 400 more between words, 0.5 to 2 s before a sentence, about 250 more for a digit or symbol).
    A slip onto a neighbouring key about once in 35 letters (times his slips); 70% are seen within one to three letters
    and fixed with backspaces (120 to 180 ms each); the rest are seen at the word's end and fixed, or left in: about 2%
    of words in casual text, at most 1% in code and addresses, none in names. A slipped key carries slip: true and fix:
    'quick', 'late' or 'left'. The first key is at t = 0; the lead before it is latencyMs. Returns the plan with typed
    (what ends up in the field), slips and leftIn (words)."""
    p, rng = _pace(pace), _rng(rng)
    text = str(text or '')
    fk = field_kind(kind)
    p_slip = SLIP_RATE * p['slip']
    eligible = sum(1 for ch in text if ch.lower() in NEIGHBOURS)
    nwords = max(1, len(text.split()))
    per_word = eligible / nwords * p_slip
    unseen = 1 - QUICK_FIX
    p_leave = min(1.0, LEFT_IN[fk] / (per_word * unseen)) if per_word > 0 and LEFT_IN[fk] > 0 else 0.0

    keys = []
    state = {'t': 0.0, 'first': True, 'lead': 0.0}

    def gap(i):
        ch = text[i]
        before = text[:i]
        if state['first']:
            state['first'] = False
            g = rng.uniform(500, 2000)
            state['lead'] = g * p['dur']
            return None
        g = rng.uniform(180, 260)
        if not ch.isspace():
            stripped = before.rstrip(' ')
            if before.endswith('\n') or (before != stripped and stripped[-1:] != '' and stripped[-1:] in '.!?'):
                g = rng.uniform(500, 2000)
            elif before[-1:] in (' ', '\t'):
                g += rng.uniform(150, 400)
        if not ch.isalpha() and not ch.isspace():
            g += 250 * rng.uniform(0.85, 1.15)
        return g * p['dur']

    def press(key, g, slip=None):
        if g is not None:
            state['t'] += g
        k = {'t': _ms(state['t']), 'key': key}
        if slip:
            k['slip'] = True
            k['fix'] = slip
        keys.append(k)
        return k

    def backspaces(n):
        for _ in range(n):
            press('Backspace', rng.uniform(120, 180) * p['dur'])

    def word_end(i):
        j = i
        while j < len(text) and not text[j].isspace():
            j += 1
        return j

    slips = 0
    left_words = set()
    word_no = 0
    i = 0
    while i < len(text):
        ch = text[i]
        if i > 0 and not ch.isspace() and text[i - 1].isspace():
            word_no += 1
        g = gap(i)
        wrong = neighbour(ch, rng) if ch.lower() in NEIGHBOURS and rng.random() < p_slip else None
        if wrong is None:
            press(_key(ch), g)
            i += 1
            continue
        slips += 1
        slipped = press(wrong, g, slip='quick')
        end = word_end(i)
        if rng.random() < QUICK_FIX:
            k = min(rng.randint(0, 2), end - i - 1)
            for j in range(i + 1, i + 1 + k):
                press(_key(text[j]), rng.uniform(180, 260) * p['dur'])
            backspaces(k + 1)
            for j in range(i, i + 1 + k):
                press(_key(text[j]), rng.uniform(180, 260) * p['dur'])
            i += k + 1
        elif rng.random() < p_leave:
            slipped['fix'] = 'left'
            left_words.add(word_no)
            i += 1
        else:
            slipped['fix'] = 'late'
            for j in range(i + 1, end):
                press(_key(text[j]), rng.uniform(180, 260) * p['dur'])
            backspaces(end - i)
            for j in range(i, end):
                press(_key(text[j]), rng.uniform(180, 260) * p['dur'])
            i = end
    return _plan('keys', None, state['lead'], 0, [], keys, field=fk, typed=_typed(keys), slips=slips,
                 leftIn=len(left_words), durationMs=keys[-1]['t'] if keys else 0)


class Motor:
    """One serve.py's motor. It keeps no state: screen.py calls the plan functions with a Random from rng()."""

    def __init__(self, ctx):
        self.ctx = ctx

    @staticmethod
    def rng(*parts):
        """A Random seeded from the parts (session, step, ...): the same move in the same step plans the same."""
        return random.Random('motor:' + ':'.join(str(x) for x in parts))

    pace = staticmethod(pace)
    take_in_ms = staticmethod(take_in_ms)
    hesitation = staticmethod(hesitation)
    is_weighty = staticmethod(is_weighty)
    tap_latency = staticmethod(tap_latency)
    plan_none = staticmethod(plan_none)
    plan_tap = staticmethod(plan_tap)
    plan_hold = staticmethod(plan_hold)
    plan_scroll = staticmethod(plan_scroll)
    plan_swipe = staticmethod(plan_swipe)
    plan_slider = staticmethod(plan_slider)
    plan_back = staticmethod(plan_back)
    plan_type = staticmethod(plan_type)
    field_kind = staticmethod(field_kind)


def init(ctx):
    return Motor(ctx)
