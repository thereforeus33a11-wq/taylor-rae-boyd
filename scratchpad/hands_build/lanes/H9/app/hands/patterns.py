"""His patterns (stripes, gingham, houndstooth, leopard, toile lines) drawn by the house from a recipe into a PNG, for
his room and his wallpaper. House-made, never a picture of anything: a small tile of colour numbers repeated over the
whole 1080 x 2400 phone screen, written as a palette PNG with the standard library only (zlib, struct).

A recipe: {kind, colors, scale, angle, seed}
- kind: one of KINDS.
- colors: 1 to 4 colours, each '#rrggbb' or a chip name from space/chips.json; a kind that needs more takes its
  defaults for the rest.
- scale: the motif's size in px, SCALE_MIN to SCALE_MAX (stripes: one band; gingham: one check; houndstooth: one
  tooth-to-tooth repeat over two; leopard: one spot's reach; toile: a quarter of one wave).
- angle: 0, 45 or 90.
- seed: leopard's spots (an int); missing = taken from the rest of the recipe, so a recipe always draws the same.

Fast on a phone: the tile is P x P with P a whole period of the pattern at every angle, so only P distinct rows exist;
each is built from P pixels, repeated across the width, and the rows repeat down the height."""
import hashlib
import json
import math
import os
import random
import re
import struct
import zlib

ROUTES = ()

W, H = 1080, 2400
KINDS = ('stripes', 'gingham', 'houndstooth', 'leopard', 'toile')
ANGLES = (0, 45, 90)
SCALE_MIN, SCALE_MAX = 4, 120
MAX_COLORS = 4
HEX = re.compile(r'^#[0-9a-fA-F]{6}$')
DEFAULT_COLORS = {
    'stripes': ['#1b1b1f', '#e9e4d8'],
    'gingham': ['#f4f1ea', '#7a1f2b'],
    'houndstooth': ['#151515', '#ece7dc'],
    'leopard': ['#c99a55', '#2a1a10', '#7b4e25'],
    'toile': ['#f3efe4', '#27406b'],
}
MIN_COLORS = {'stripes': 2, 'gingham': 2, 'houndstooth': 2, 'leopard': 3, 'toile': 2}
CHIPS_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'space', 'chips.json')

# one houndstooth repeat, 8 x 8: a full square, an empty one, and the two split along the same diagonal (the teeth)
HOUNDSTOOTH = ('11110001',
               '11110011',
               '11110111',
               '11111111',
               '11100000',
               '11000000',
               '10000000',
               '00000000')


# --- the recipe ----------------------------------------------------------------------------------------------------

def chips(path=CHIPS_FILE):
    """{lower-case name: '#rrggbb'} from space/chips.json (a list of {name, hex} or a {name: hex} object); {} without
    the file."""
    try:
        with open(path, encoding='utf-8') as f:
            j = json.load(f)
    except (OSError, ValueError):
        return {}
    out = {}
    items = j.get('chips', j) if isinstance(j, dict) else j
    if isinstance(items, dict):
        items = [{'name': k, 'hex': v} for k, v in items.items()]
    for c in items if isinstance(items, list) else []:
        if isinstance(c, dict) and isinstance(c.get('name'), str) and isinstance(c.get('hex'), str) and HEX.match(c['hex']):
            out[c['name'].strip().lower()] = c['hex'].lower()
    return out


def color_hex(c, table=None):
    """'#rrggbb' (lower case) for a hex or a chip name; ValueError for anything else."""
    if isinstance(c, str) and HEX.match(c.strip()):
        return c.strip().lower()
    if isinstance(c, str) and c.strip():
        t = chips() if table is None else table
        h = t.get(c.strip().lower())
        if h:
            return h
    raise ValueError('colour %r is not a chip or #rrggbb' % (str(c)[:40],))


def normalize(recipe):
    """The recipe as the house draws it: {kind, colors (hex, at least the kind's minimum), scale, angle, seed}.
    ValueError with a plain reason for anything outside the ranges."""
    if not isinstance(recipe, dict):
        raise ValueError('a pattern recipe is an object')
    kind = recipe.get('kind')
    if kind not in KINDS:
        raise ValueError('pattern kind must be one of ' + ', '.join(KINDS))
    cols = recipe.get('colors')
    if cols is None:
        cols = []
    if not isinstance(cols, list) or len(cols) > MAX_COLORS:
        raise ValueError('colors is a list of at most %d' % MAX_COLORS)
    table = None
    if any(isinstance(c, str) and not HEX.match(c.strip()) for c in cols):
        table = chips()
    cols = [color_hex(c, table) for c in cols]
    cols = cols + DEFAULT_COLORS[kind][len(cols):]
    cols = cols[:max(MIN_COLORS[kind], len(cols))]
    scale = recipe.get('scale', 24)
    if isinstance(scale, bool) or not isinstance(scale, (int, float)) or not SCALE_MIN <= scale <= SCALE_MAX:
        raise ValueError('scale is %d to %d' % (SCALE_MIN, SCALE_MAX))
    angle = recipe.get('angle', 0)
    if isinstance(angle, bool) or angle not in ANGLES:
        raise ValueError('angle is 0, 45 or 90')
    out = {'kind': kind, 'colors': cols, 'scale': int(round(scale)), 'angle': int(angle)}
    seed = recipe.get('seed')
    if seed is None:
        seed = int(hashlib.sha256(json.dumps(out, sort_keys=True).encode()).hexdigest()[:8], 16)
    if isinstance(seed, bool) or not isinstance(seed, int) or not 0 <= seed < 2 ** 32:
        raise ValueError('seed is a whole number from 0')
    out['seed'] = seed
    return out


def recipe_id(recipe):
    """16 hex from the normalized recipe: the same recipe, the same id (and the same file)."""
    return hashlib.sha256(json.dumps(normalize(recipe), sort_keys=True).encode()).hexdigest()[:16]


# --- the tiles: P x P colour numbers, T[row][col] ----------------------------------------------------------------------

def _stripes(r):
    s, n = r['scale'], len(r['colors'])
    p = s * n
    return [[(y // s) % n] * p for y in range(p)]


def _gingham(r):
    s = r['scale']
    p = 2 * s
    # 0 the ground, 1 where both bands cross, 2 where one band is (the colour halfway)
    return [[(1 if (y // s) % 2 and (x // s) % 2 else 2 if (y // s) % 2 or (x // s) % 2 else 0) for x in range(p)]
            for y in range(p)]


def _houndstooth(r):
    cell = max(1, int(round(r['scale'] * 2 / 8)))
    p = 8 * cell
    return [[1 - int(HOUNDSTOOTH[y // cell][x // cell]) for x in range(p)] for y in range(p)]


def _leopard(r):
    s = r['scale']
    p = 6 * s
    rng = random.Random(r['seed'])
    t = [[0] * p for _ in range(p)]
    cell = p / 3
    for i in range(9):                      # one spot in each ninth of the tile, nudged, so they never bunch up
        cx = (i % 3 + 0.5 + rng.uniform(-0.3, 0.3)) * cell + (cell / 2 if (i // 3) % 2 else 0)
        cy = (i // 3 + 0.5 + rng.uniform(-0.3, 0.3)) * cell
        rx = rng.uniform(0.55, 0.95) * s
        ry = rx * rng.uniform(0.65, 1.0)
        rot = rng.uniform(0, math.pi)
        gap0 = rng.uniform(0, 2 * math.pi)
        gap = rng.uniform(0.5, 1.2)
        cr, sr = math.cos(rot), math.sin(rot)
        reach = int(math.ceil(max(rx, ry))) + 1      # under p / 2, so no spot meets its own copy
        # each row only from where the spot starts to where it ends (the ellipse solved for x), not the whole box
        qa = cr * cr / (rx * rx) + sr * sr / (ry * ry)
        qb = 2 * cr * sr * (1 / (rx * rx) - 1 / (ry * ry))
        qc = sr * sr / (rx * rx) + cr * cr / (ry * ry)
        for yy in range(int(cy) - reach, int(cy) + reach + 1):
            dy = yy - cy
            disc = (qb * dy) ** 2 - 4 * qa * (qc * dy * dy - 1)
            if disc < 0:
                continue
            half = math.sqrt(disc) / (2 * qa)
            mid = -qb * dy / (2 * qa)
            lo = max(int(cx) - reach, int(math.floor(cx + mid - half)) - 1)
            hi = min(int(cx) + reach, int(math.ceil(cx + mid + half)) + 1)
            for xx in range(lo, hi + 1):
                dx = xx - cx
                u, v = dx * cr + dy * sr, -dx * sr + dy * cr
                d = math.hypot(u / rx, v / ry)
                if d > 1:
                    continue
                if d < 0.62:
                    t[yy % p][xx % p] = 2
                else:
                    a = (math.atan2(v, u) - gap0) % (2 * math.pi)
                    if a > gap:             # a rosette's ring is broken once
                        t[yy % p][xx % p] = 1
    return t


def _toile(r):
    s = r['scale']
    p = 4 * s
    w = max(1.0, s / 10)
    amp = p / 7
    t = [[0] * p for _ in range(p)]
    for x in range(p):
        for k, phase in ((0.25, 0.0), (0.75, math.pi)):
            c = p * k + amp * math.sin(2 * math.pi * x / p + phase)
            for y in range(int(c - w - 1), int(c + w + 2)):
                if abs(y - c) <= w / 2 + 0.5:
                    t[y % p][x] = 1
    # a small ring between the waves, once a repeat
    ring = s * 0.45
    near = int(math.ceil(ring + w / 2 + 0.3)) + 1     # only the ring's own square, never the whole tile (under p / 2)
    for cx, cy in ((p // 2, 0), (0, p // 2)):
        for dy in range(-near, near + 1):
            for dx in range(-near, near + 1):
                if abs(math.hypot(dx, dy) - ring) <= w / 2 + 0.3:
                    t[(cy + dy) % p][(cx + dx) % p] = 1
    return t


TILES = {'stripes': _stripes, 'gingham': _gingham, 'houndstooth': _houndstooth, 'leopard': _leopard, 'toile': _toile}


def _palette(r):
    rgb = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in r['colors']]
    if r['kind'] == 'gingham':
        a, b = rgb[0], rgb[1]
        rgb = [a, b, tuple((x + y) // 2 for x, y in zip(a, b))]
    return rgb


def rows(recipe):
    """(the P distinct rows as bytes of colour numbers, each W wide, P): row y of the picture is rows[y % P]."""
    r = normalize(recipe)
    t = TILES[r['kind']](r)
    p = len(t)
    reps = W // p + 1
    out = []
    if r['angle'] == 0:
        lines = [bytes(row) for row in t]
    elif r['angle'] == 90:
        lines = [bytes(col) for col in zip(*t)]
    else:                                   # 45: along the tile's diagonal; every row and column repeats after P
        tb = [bytes(row) for row in t]
        lines = [bytes([tb[(x + y) % p][(x - y) % p] for x in range(p)]) for y in range(p)]
    for line in lines:
        out.append((line * reps)[:W])
    return out, p


def _chunk(kind, data):
    c = kind + data
    return struct.pack('>I', len(data)) + c + struct.pack('>I', zlib.crc32(c) & 0xffffffff)


def render(recipe, width=W, height=H):
    """PNG bytes, width x height (the phone's 1080 x 2400 unless a test asks for less)."""
    r = normalize(recipe)
    lines, p = rows(r)
    pal = _palette(r)
    if width != W:
        lines = [(ln * (width // W + 1))[:width] for ln in lines]
    raw = b''.join(b'\x00' + lines[y % p] for y in range(height))
    return (b'\x89PNG\r\n\x1a\n'
            + _chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 3, 0, 0, 0))
            + _chunk(b'PLTE', b''.join(bytes(c) for c in pal))
            + _chunk(b'IDAT', zlib.compress(raw, 6))
            + _chunk(b'IEND', b''))


def png_info(data):
    """(width, height, colour numbers per pixel row) for a PNG this module wrote, after checking every chunk's CRC
    and the pixel data's length; ValueError otherwise."""
    if not isinstance(data, (bytes, bytearray)) or data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('not a PNG')
    i, ihdr, idat, end = 8, None, b'', False
    while i < len(data):
        n = struct.unpack('>I', data[i:i + 4])[0]
        kind, body = data[i + 4:i + 8], data[i + 8:i + 8 + n]
        crc = struct.unpack('>I', data[i + 8 + n:i + 12 + n])[0]
        if zlib.crc32(kind + body) & 0xffffffff != crc:
            raise ValueError('bad CRC in ' + kind.decode('latin-1'))
        if kind == b'IHDR':
            ihdr = struct.unpack('>IIBBBBB', body)
        elif kind == b'IDAT':
            idat += body
        elif kind == b'IEND':
            end = True
            break
        i += 12 + n
    if not ihdr or not end:
        raise ValueError('missing IHDR or IEND')
    w, h = ihdr[0], ihdr[1]
    raw = zlib.decompress(idat)
    if len(raw) != h * (w + 1):
        raise ValueError('pixel data is the wrong size')
    return w, h, raw


class Patterns:
    def __init__(self, ctx):
        self.ctx = ctx

    def render_to(self, recipe, folder):
        """Draw the recipe into folder/<recipe id>.png (the same recipe is the same file and the same bytes; PhoneSet
        reuses one it drew before while its bytes are unchanged) -> (path, sha256)."""
        rid = recipe_id(recipe)
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, rid + '.png')
        data = render(recipe)
        tmp = path + '.tmp'
        with open(tmp, 'wb') as f:
            f.write(data)
        os.replace(tmp, path)
        return path, hashlib.sha256(data).hexdigest()


def init(ctx):
    return Patterns(ctx)
