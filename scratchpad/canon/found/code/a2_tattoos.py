#!/usr/bin/env python3
"""A2: his tattoos as vector code, from their written specs (CANON_PLAN §1.5; DECISIONS DC, DD, DE, DG, DH; OUTFIT_SPEC
§2.3-2.4 and §3.5). No reference image is used. The two hip swooshes are vectorised from their visible tops in
final_E2_MB and completed under the belt.

Every tattoo is a list of vector layers in the FRONT frame at 1x (paths + width profiles). They render at any scale,
re-project onto other views through `project()` (provisional cylinder body until the proxy exists), and stamp onto skin
with `stamp()`. The 正 tally takes N marker marks (look state `tally.marker`), drawn as their own washable layer.

Run: nice python3 a2_tattoos.py   -> found/tattoos/*.png (1x and 2x RGBA), tattoos.json, checks/a2_checks.json
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from vec import *

ANCH = json.load(open(os.path.join(FOUND, 'anchors_v2.json')))
CXL = ANCH['pivots']['neckLow']['x']          # centre line 950.5

# ---- ink colours ----
# swoosh ink, measured on the art (median Lab of the visible swoosh cores; A1 items): grey healed ink
SWOOSH_LAB = np.array([46.0, 6.2, 6.0])
def lab2rgb(lab):
    x = np.array(lab, np.float32).reshape(1, 1, 3)
    return (cv2.cvtColor(x, cv2.COLOR_LAB2RGB).reshape(3) * 255).clip(0, 255)
INK_LINE = lab2rgb([20.0, 3.0, 1.0])          # black line ink, healed (slightly lifted, faint warm cast from the skin)
INK_WASH = lab2rgb(SWOOSH_LAB)                # the same grey as the swooshes, for shading washes
INK_BRUSH = lab2rgb([14.0, 2.0, 0.5])         # the tally: black brushy ink
MARKER = lab2rgb([17.0, 3.0, -9.0])           # washable marker: blue-black felt tip, flatter


class Layer:
    """A vector layer: list of ('fill', poly) / ('stroke', pts, widths) / ('dot', c, r) with one colour and opacity."""

    def __init__(self, name, colour, opacity=1.0, texture=None):
        self.name, self.colour, self.opacity, self.texture = name, np.asarray(colour, np.float32), opacity, texture
        self.ops = []

    def fill(self, poly):
        self.ops.append(('fill', np.asarray(poly, float)))

    def stroke(self, pts, widths, caps=True):
        self.ops.append(('stroke', np.asarray(pts, float), np.asarray(widths, float), caps))

    def dot(self, c, r):
        self.ops.append(('dot', np.asarray(c, float), float(r)))

    def points(self):
        out = []
        for op in self.ops:
            out.append(op[1] if op[0] != 'dot' else op[1][None])
        return np.vstack(out)

    def transformed(self, fn):
        L2 = Layer(self.name, self.colour, self.opacity, self.texture)
        for op in self.ops:
            if op[0] == 'fill':
                L2.ops.append(('fill', fn(op[1])))
            elif op[0] == 'stroke':
                L2.ops.append(('stroke', fn(op[1]), op[2], op[3]))
            else:
                L2.ops.append(('dot', fn(op[1][None])[0], op[2]))
        return L2

    def to_json(self):
        js = []
        for op in self.ops:
            if op[0] == 'fill':
                js.append(dict(op='fill', poly=np.round(op[1], 2).tolist()))
            elif op[0] == 'stroke':
                js.append(dict(op='stroke', pts=np.round(op[1], 2).tolist(), widths=np.round(op[2], 3).tolist()))
            else:
                js.append(dict(op='dot', c=np.round(op[1], 2).tolist(), r=round(op[2], 3)))
        return dict(name=self.name, colour=[round(float(v), 1) for v in self.colour], opacity=self.opacity, ops=js)


def render_layers(layers, scale=1.0, pad=6, bbox=None):
    """Render layers (front-frame coords) at `scale` into a straight-alpha RGBA float image. Returns (rgba, (x0, y0))
    with (x0, y0) the frame position of the top-left pixel at that scale."""
    if bbox is None:
        pts = np.vstack([l.points() for l in layers])
        x0, y0 = np.floor(pts.min(0) - pad); x1, y1 = np.ceil(pts.max(0) + pad)
    else:
        x0, y0, x1, y1 = bbox
    w, h = int(round((x1 - x0) * scale)), int(round((y1 - y0) * scale))
    rgb = np.zeros((h, w, 3), np.float32); a = np.zeros((h, w), np.float32)
    for l in layers:
        cv = Canvas(w, h, 0, 0)
        for op in l.ops:
            if op[0] == 'fill':
                cv.fill((op[1] - [x0, y0]) * scale)
            elif op[0] == 'stroke':
                cv.stroke((op[1] - [x0, y0]) * scale, op[2] * scale, round_caps=op[3])
            else:
                cv.dot((op[1] - [x0, y0]) * scale, op[2] * scale)
        al = cv.alpha() * l.opacity
        if l.texture is not None:
            al *= l.texture(w, h, scale)
        rgb = l.colour * al[..., None] + rgb * (1 - al[..., None])     # premultiplied over
        a = al + a * (1 - al)
    rgb = np.where(a[..., None] > 1e-6, rgb / np.maximum(a[..., None], 1e-6), 0)
    return np.dstack([rgb, a]), (x0, y0)


def stamp(base, rgba, origin, k_mult=0.55, skin_ref=(241, 211, 197)):
    """Composite a rendered tattoo onto skin pixels: ink sits in the skin, so part multiply (takes the skin's own
    light and shade) and part normal (keeps the ink's hue)."""
    out = base.astype(np.float32).copy()
    x0, y0 = int(round(origin[0])), int(round(origin[1]))
    h, w = rgba.shape[:2]
    sub = out[y0:y0 + h, x0:x0 + w]
    a = rgba[..., 3:4]; ink = rgba[..., :3]
    mixed = k_mult * (sub * ink / np.asarray(skin_ref, np.float32)) + (1 - k_mult) * ink
    out[y0:y0 + h, x0:x0 + w] = sub * (1 - a) + mixed * a
    return out


# ------------------------------------------------------------------ texture for brush ink
def brush_texture(seed):
    def tex(w, h, scale):
        rng = np.random.default_rng(seed)
        n = rng.normal(0, 1, (max(h // 3, 2), max(w // 3, 2))).astype(np.float32)
        n = cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)
        n = cv2.GaussianBlur(n, (0, 0), 0.8 * scale)
        n = n / (n.std() + 1e-6)
        return np.clip(0.93 + 0.07 * n, 0.78, 1.0)
    return tex


# ------------------------------------------------------------------ rose with a leafy vine (his left pec to the shoulder)
def leaf(base, tip, width, serr=0, side=1):
    """A pointed leaf from base to tip: two cubic edges, optional small serration, plus a centre vein."""
    base, tip = np.asarray(base, float), np.asarray(tip, float)
    d = tip - base; L = np.linalg.norm(d); u = d / L; n = np.array([-u[1], u[0]])
    e1 = bez3(base, base + u * L * 0.25 + n * width * 0.9, base + u * L * 0.7 + n * width * 0.55, tip, n=40)
    e2 = bez3(tip, base + u * L * 0.7 - n * width * 0.5, base + u * L * 0.25 - n * width * 0.85, base, n=40)
    if serr:
        k = np.arange(len(e1)); e1 = e1 + n * (0.9 * np.sign(np.sin(k * np.pi / 5)) * (k > 6) * (k < 36))[:, None] * serr
    poly = np.vstack([e1, e2[1:]])
    vein = bez2(base + u * L * 0.05, base + u * L * 0.5 + n * width * 0.12 * side, base + u * L * 0.88, n=24)
    return poly, vein


def rose_layers():
    A = ANCH['design_anchors']['rose']
    cx, cy = A['bloom_centre']; R = A['bloom_r']
    line = Layer('rose_line', INK_LINE, 0.95)
    wash = Layer('rose_wash', INK_WASH, 0.38)
    rot = np.radians(-12)
    Rm = np.array([[np.cos(rot), -np.sin(rot)], [np.sin(rot), np.cos(rot)]])
    def P(pts):
        pts = np.atleast_2d(np.asarray(pts, float))
        return pts @ Rm.T * (R / 44.0) + [cx, cy]
    LW = 2.1
    def ink(pts, w=LW, t0=0.18, t1=0.3):
        pts = P(pts); line.stroke(pts, w * taper(len(pts), t0, t1, 0.35))
    # centre spiral curl
    th = np.linspace(0.3, 2.35 * np.pi, 90); r = 2.2 + 2.1 * th
    ink(np.stack([np.cos(th) * r * 1.05, np.sin(th) * r * 0.82 - 3], 1), 1.8)
    # inner cupped petals (front lip and back lip of the cup)
    ink(bez3((-19, -1), (-14, -21), (13, -23), (19, -4)), 2.0)
    ink(bez3((-21, 1), (-16, 17), (15, 18), (21, -1)), 2.1)
    ink(bez3((-21, 1), (-18, 4), (-13, 3), (-10, 8)), 1.4)                 # turned lip
    ink(bez3((21, -1), (17, 3), (12, 2), (9, 8)), 1.4)
    # outer petals: five lobes round the cup, each with a curled edge
    petals = [(-150, -95, 40), (-100, -35, 43), (-40, 25, 42), (25, 95, 41), (95, 160, 39), (160, 215, 36)]
    for i, (a0, a1, rr) in enumerate(petals):
        a0r, a1r = np.radians(a0), np.radians(a1)
        p0 = np.array([np.cos(a0r), np.sin(a0r)]) * rr * 0.78
        p3 = np.array([np.cos(a1r), np.sin(a1r)]) * rr * 0.78
        m0 = np.array([np.cos(a0r + 0.3), np.sin(a0r + 0.3)]) * rr * 1.18
        m1 = np.array([np.cos(a1r - 0.3), np.sin(a1r - 0.3)]) * rr * 1.18
        pts = bez3(p0, m0, m1, p3, n=50)
        ink(pts, 2.2 if i in (0, 5) else 2.0)
        # curl: a short inner stroke near the petal's leading end
        am = np.radians(a0 + (a1 - a0) * 0.3)
        c0 = np.array([np.cos(am), np.sin(am)]) * rr * 0.98
        c1 = np.array([np.cos(am + 0.35), np.sin(am + 0.35)]) * rr * 0.8
        ink(bez2(c0, (c0 + c1) / 2 * 0.92, c1, n=20), 1.3, 0.3, 0.4)
        # wash: a crescent of shade on the inner side of each petal
        inner = bez3(p0 * 0.92, m0 * 0.8, m1 * 0.8, p3 * 0.92, n=40)
        inner2 = bez3(p3 * 0.86, m1 * 0.66, m0 * 0.66, p0 * 0.86, n=40)
        wash.fill(P(np.vstack([inner, inner2])))
    # cup shade
    wash.fill(P(np.vstack([bez3((-19, -1), (-14, -21), (13, -23), (19, -4), n=40), bez3((19, -4), (10, -12), (-10, -10), (-19, -1), n=40)])))
    # leaves at the bloom
    for base, tip, w in [((-30, 30), (-72, 52), 13), ((34, 26), (70, 54), 12), ((-36, -24), (-70, -36), 10)]:
        poly, vein = leaf(P(base)[0], P(tip)[0], w * R / 44.0, serr=0.7)
        wash.fill(poly)
        line.stroke(np.vstack([poly, poly[:1]]), np.full(len(poly) + 1, 1.7))
        line.stroke(vein, 1.1 * taper(len(vein), 0.1, 0.5, 0.3))
    # vine: from behind the bloom's upper right, up to the top of his left shoulder, with thorns and leaves
    v0 = P((30, -30))[0]; v3 = np.array(A['vine_end'], float)
    vine = bez3(v0, v0 + [26, -40], v3 + [-30, 52], v3, n=90)
    line.stroke(vine, 2.4 * taper(len(vine), 0.08, 0.25, 0.45))
    vine2 = vine + normals(vine) * 2.6      # a second thin line: the stem has width
    line.stroke(vine2[5:-8], 1.1 * taper(len(vine2) - 13, 0.1, 0.3, 0.3))
    for t, sgn in [(0.22, 1), (0.38, -1), (0.55, 1), (0.71, -1), (0.86, 1)]:
        i = int(t * (len(vine) - 1)); p = vine[i]; n = normals(vine)[i] * sgn
        d = vine[min(i + 3, len(vine) - 1)] - vine[max(i - 3, 0)]; d /= np.linalg.norm(d)
        line.fill(np.array([p + d * 2.4, p - d * 2.4, p + n * 6.5 + d * 2.0]))       # thorn
    for t, sgn, ln, w in [(0.3, -1, 30, 10), (0.48, 1, 26, 9), (0.66, -1, 24, 8), (0.82, 1, 20, 7)]:
        i = int(t * (len(vine) - 1)); p = vine[i]; n = normals(vine)[i] * sgn
        d = vine[min(i + 3, len(vine) - 1)] - vine[max(i - 3, 0)]; d /= np.linalg.norm(d)
        tip = p + (n * 0.85 + d * 0.5) * ln
        poly, vein = leaf(p, tip, w, serr=0.6, side=sgn)
        wash.fill(poly)
        line.stroke(np.vstack([poly, poly[:1]]), np.full(len(poly) + 1, 1.5))
        line.stroke(vein, 1.0 * taper(len(vein), 0.1, 0.5, 0.3))
    return [wash, line]


# ------------------------------------------------------------------ heart outline above the pubic hair
def heart_layers():
    A = ANCH['design_anchors']['heart']
    cx, cy = A['centre']; w, h = A['w'], A['h']; yb = A['bottom_point_y']
    t = np.linspace(-np.pi, np.pi, 400)
    x = 16 * np.sin(t) ** 3
    y = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)
    sx = w / (x.max() - x.min()); sy = h / (y.max() - y.min())
    X = cx + x * sx; Y = yb - (y - y.min()) * sy
    pts = np.stack([X, Y], 1)
    # start and end at the bottom point; a hand-inked weight: a touch heavier on the lobes, thinner into the point
    wd = 2.5 * (0.78 + 0.22 * np.sin(np.linspace(0, np.pi, len(pts))) ** 0.5)
    line = Layer('heart_line', INK_LINE, 0.95)
    line.stroke(pts, wd)
    return [line]


# ------------------------------------------------------------------ the 正 tally: 12 inked + N marker marks
ZHENG = [  # stroke order used when counting with 正; char-local units 0..1 (x right, y down)
    ((0.12, 0.10), (0.50, 0.075), (0.88, 0.085)),     # 1 top bar
    ((0.50, 0.10), (0.505, 0.50), (0.50, 0.90)),      # 2 centre vertical
    ((0.50, 0.50), (0.66, 0.49), (0.80, 0.495)),      # 3 short middle bar, right
    ((0.24, 0.44), (0.245, 0.68), (0.24, 0.90)),      # 4 left short vertical
    ((0.04, 0.925), (0.50, 0.905), (0.96, 0.915)),    # 5 bottom bar
]


def tally_geometry(n_marks):
    A = ANCH['design_anchors']['tally']
    a0 = np.array(A['axis_top'], float); a1 = np.array(A['axis_bottom'], float)
    u = (a1 - a0) / np.linalg.norm(a1 - a0)            # down the run
    ang = np.arctan2(u[0], u[1])                       # tilt from vertical
    ch = A['char_h']; cw = 0.86 * ch; gap = A['gap']
    Rm = np.array([[np.cos(-ang), -np.sin(-ang)], [np.sin(-ang), np.cos(-ang)]])
    strokes = []
    for k in range(n_marks):
        ci, si = divmod(k, 5)
        top_c = a0 + u * (ci * (ch + gap))              # top-centre of the char box on the axis
        (p0, p1, p2) = ZHENG[si]
        loc = np.array([p0, p1, p2]) * [cw, ch] - [cw / 2, 0]
        pts = loc @ Rm.T + top_c
        strokes.append(dict(index=k + 1, char=ci + 1, stroke=si + 1, pts=pts))
    return strokes, ang


def tally_layers(n_marker=0, seed=40213):
    rng = np.random.default_rng(seed)
    strokes, ang = tally_geometry(12 + n_marker)
    ink = Layer('tally_ink', INK_BRUSH, 0.96, texture=brush_texture(seed))
    mk = Layer('tally_marker', MARKER, 0.86)
    for s in strokes:
        p0, p1, p2 = s['pts']
        if s['index'] <= 12:
            jit = rng.normal(0, 0.6, (3, 2)); jit[0] *= 0.5
            pts = bez2(p0 + jit[0], p1 + jit[1] * 1.6, p2 + jit[2], n=40)
            hor = s['stroke'] in (1, 3, 5)
            # brush: pressed entry (a small blob), body, lift-off taper; the bottom bar ends with a press
            wmax = 6.0 if hor else 5.6
            prof = taper(len(pts), 0.12, 0.45 if s['stroke'] != 5 else 0.2, 0.25)
            prof[:5] *= np.linspace(1.25, 1.0, 5)
            ink.stroke(pts, wmax * prof)
        else:
            jit = rng.normal(0, 0.9, (3, 2))
            pts = bez2(p0 + jit[0], p1 + jit[1] * 2.0, p2 + jit[2], n=40)
            mk.stroke(pts, np.full(len(pts), 3.2))
    return [ink] + ([mk] if n_marker else []), strokes


# ------------------------------------------------------------------ hip swooshes (vectorised from the art, completed)
SWOOSH_FIT = {  # quadratic centre line (tip, control, end), max width, width exponent; fitted to the visible tops
    # by IoU (code in this file's fit_swooshes); the lower halves (hidden by the belt in the art) are the completion
    'R': None, 'L': None}


BELT_LINE_DL = 4.0


def swoosh_mask_from_art(fr, side, wash=False):
    """Visible swoosh ink above the belt. wash=False: the dark rim ink only (C* < 12, L* < 64), as in round 0.
    wash=True: the rim plus the lighter grey wash fill (C* < 21, L* < 66), the whole visible tattoo (fix round 1)."""
    x0, y0, x1, y1 = (748, 1128, 812, 1176) if side == 'R' else (1082, 1126, 1146, 1176)
    L = fr.L[y0:y1, x0:x1]; C = fr.C[y0:y1, x0:x1]
    belt = cv2.morphologyEx((L < 26).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
    vis = np.zeros_like(belt)
    for j in range(belt.shape[1]):
        b = np.flatnonzero(belt[:, j]); top = b.min() if b.size else belt.shape[0]
        last = max(top - 1, 0)
        # fix round 2: the belt's grey top-edge line is anti-aliased into the 1-2 rows above the belt, so those rows of
        # swoosh ink are 5-10 L* darker than the ink just above (a dark seam line on B1 once the belt is gone). They
        # are belt, not tattoo: up to 2 such rows (each darker than the row above by > BELT_LINE_DL) leave the visible
        # place and the completion covers them.
        for _ in range(2):
            if last >= 2 and L[last - 1, j] < L[last - 2, j] - BELT_LINE_DL:
                last -= 1
            else:
                break
        vis[:last, j] = True
    ink = ((C < 21) & (L < 66) if wash else (C < 12) & (L < 64)) & (L > 30) & vis
    if wash:
        # the belt's grey top-edge line runs on past the swoosh: in a column where the only "ink" lies within 4 rows
        # above the belt top, it is that line, not tattoo
        for j in range(belt.shape[1]):
            b = np.flatnonzero(belt[:, j]); top = b.min() if b.size else belt.shape[0]
            if not ink[:max(top - 4, 0), j].any():
                ink[:, j] = False
    ink = cv2.morphologyEx(ink.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) > 0
    from scipy import ndimage as ndi
    lb, n = ndi.label(ink); sz = ndi.sum(ink, lb, range(1, n + 1)); ink = lb == (1 + np.argmax(sz))
    return ndi.binary_fill_holes(ink).astype(np.float32), vis.astype(np.float32), (x0, y0, x1, y1)


def swoosh_poly(p, fast=False):
    """Outline of the swoosh. fast=True: the plain offset polygon (used only for the coarse fit search); otherwise the
    swept outline, which never crosses itself (fix round 2: the left arch's inner apex folded into a small loop)."""
    c = bez2((p[0], p[1]), (p[2], p[3]), (p[4], p[5]), n=80)
    t = np.linspace(0, 1, 80)
    w = p[6] * np.sin(np.pi * t) ** np.clip(p[7], 0.3, 2.0) + 0.3
    return stroke_poly(c, w) if fast else sweep_outline(c, w)


# lower ends of every fit (fix round 2): OUTFIT §2 wants the whole swoosh above the canon waistband (y 1190) with a
# small gap of skin under its lower tip. Every end that lies low (the left arch has two) is held to rows 1176-1186 on
# the centre line, and the rendered sprite (fill + rim) must end by row 1187, leaving rows 1188-1189 as skin.
WAISTBAND_Y, END_LO, END_HI, SPRITE_BOTTOM_MAX = 1190, 1176, 1186, 1187


def swoosh_low_ends(p, top_y):
    """The fit's ends that are lower ends (below the visible top + 12): both for an arch, one for a crescent."""
    return [y for y in (p[1], p[5]) if y > top_y + 12]


def fit_swooshes(fr, wash=False, arch=()):
    """arch: sides fitted as a two-prong arch (both ends low, the control point high), e.g. fit A of the left hip. An
    arch has two lower ends and both are held to the end window, so the fit cannot slip out of the window by turning
    into a crescent (fix round 2)."""
    from scipy.optimize import minimize
    out = {}
    for side in 'RL':
        ink, vis, box = swoosh_mask_from_art(fr, side, wash)
        x0, y0, x1, y1 = box
        ys, xs = np.nonzero(ink); top = (xs[ys.argmin()] + x0, ys.min() + y0)
        xlo, xhi = xs.min() + x0 - 6, xs.max() + x0 + 6
        def rend(p, fast=False):
            cv = Canvas(x1 - x0, y1 - y0, x0, y0); cv.fill(swoosh_poly(p, fast)); return cv.alpha()
        def loss(p, fast=True):
            a = rend(p, fast)
            iou = (np.minimum(a, ink) * vis).sum() / max((np.maximum(a, ink) * vis).sum(), 1)
            # every lower end (fix round 2: v1 held only p[5] for fit A, so the left arch's other prong sat at 1189.1)
            ep = lambda y: 0.0 if END_LO <= y <= END_HI else 0.05 * min(abs(y - END_LO), abs(y - END_HI))
            low = [p[1], p[5]] if side in arch else swoosh_low_ends(p, top[1])
            pen = sum(ep(y) for y in low) + (ep(p[5]) if not low else 0.0)
            if side in arch and p[3] > top[1] - 10:
                pen += 0.05 * (p[3] - (top[1] - 10))          # an arch keeps its control point above the visible top
            # the hidden part is otherwise free: the rendered outline must end above the waistband with a skin gap
            # (a blunt end reaches below its centre-line end), and the ends and control stay near the visible ink
            # (else a crescent can trail off sideways under the belt)
            yb = float(swoosh_poly(p, fast)[:, 1].max())
            if yb > SPRITE_BOTTOM_MAX - 0.5: pen += 0.05 * (yb - (SPRITE_BOTTOM_MAX - 0.5))
            for xq in (p[0], p[2], p[4]):
                if xq < xlo: pen += 0.05 * (xlo - xq)
                if xq > xhi: pen += 0.05 * (xq - xhi)
            return 1 - iou + pen
        best = None
        sg = 1 if side == 'R' else -1
        if side in arch:
            xl, xr = xs.min() + x0, xs.max() + x0
            seeds = [[xr - 4, 1183, top[0], top[1] + dc, xl + 4, 1183, w, sk]
                     for dc in (-30, -22) for w in (16, 20, 24) for sk in (0.6, 0.8)]
        else:
            seeds = [[top[0], top[1] - 1, top[0] + sg * dx, top[1] + 22, top[0] + sg * (dx + 6), 1181, w, sk]
                     for dx in (8, 14, 20) for w in ((12, 18, 24) if wash else (8, 12, 16))
                     for sk in ((0.3, 0.7) if wash else (0.7, 1.0))]
        for p0 in seeds:
            r = minimize(loss, p0, method='Nelder-Mead', options=dict(maxiter=600, xatol=0.05, fatol=1e-4))
            if best is None or r.fun < best.fun:
                best = r
        # refine on the swept outline that is actually rendered (the search above used the fast offset polygon)
        best = minimize(lambda q: loss(q, fast=False), best.x, method='Nelder-Mead', options=dict(maxiter=200, xatol=0.05, fatol=1e-4))
        a = rend(best.x)
        iou = (np.minimum(a, ink) * vis).sum() / max((np.maximum(a, ink) * vis).sum(), 1)
        out[side] = dict(params=[round(float(v), 3) for v in best.x], iou_visible=round(float(iou), 3),
                         visible_px=int(ink.sum()), box=box, top_y=int(top[1]), shape='arch' if side in arch else 'crescent',
                         low_ends=[round(float(y), 2) for y in ([best.x[1], best.x[5]] if side in arch else swoosh_low_ends(best.x, top[1]))])
    return out


def swoosh_layers(fit, side):
    fill = Layer(f'swoosh_{side}', INK_WASH, 0.97)
    poly = swoosh_poly(fit[side]['params'])
    fill.fill(poly)
    rim = Layer(f'swoosh_{side}_rim', lab2rgb([33.0, 6.0, 5.0]), 0.6)
    rim.stroke(np.vstack([poly, poly[:1]]), np.full(len(poly) + 1, 1.0), caps=False)
    return [fill, rim]


# ---- front rule (fix round 1): on the front frame the art's own swoosh pixels stay; only the part the belt hides in
# the art is stamped from the vector (the completion). Other views take the whole vector through the projection.
SWOOSH_DEFAULT = {'R': 'B', 'L': 'A'}   # until O1: R = the full-wash fit (matches the visible fill), L = the arch


def swoosh_hidden_mask(fr, side, pad=0):
    """Front-frame bool mask of where the art does NOT show the swoosh's place (below the belt top, per column)."""
    _, vis, (x0, y0, x1, y1) = swoosh_mask_from_art(fr, side)
    m = np.ones((H, W), bool)
    m[y0:y1, x0:x1] = vis < 0.5
    m[:y0] = False                                # above the box the art shows skin: nothing to complete there
    return m


def hip_bare_skin(fr, side, Y0=1112, Y1=1200):
    """Bare hip skin where the belt is in the art (shared with O1): the art's own skin shading continued downward by
    inpainting, the swoosh ink held out. Returns (crop, base, to_skin, sk, box): the art crop, the crop with the belt
    replaced by continued skin, the replaced pixels, the local median skin colour and the crop box (X0, Y0, X1, Y1)."""
    F = fr.rgb
    _, vis, (x0, y0, x1, y1) = swoosh_mask_from_art(fr, side)
    X0, X1 = x0, x1
    crop = F[Y0:Y1, X0:X1].copy()
    hid = swoosh_hidden_mask(fr, side)[Y0:Y1, X0:X1]
    Lc = fr.L[Y0:Y1, X0:X1]; Cc = fr.C[Y0:Y1, X0:X1]
    sk = np.median(crop[(~hid) & (Lc > 68) & (Cc > 15)].reshape(-1, 3), 0)
    # the belt's own top edge line (1-3 px of grey outline above the belt) is belt, not skin or tattoo: it goes to skin
    # too, except where it is the swoosh's own ink
    inkw, _, (ix0, iy0, ix1, iy1) = swoosh_mask_from_art(fr, side, wash=True)
    ink_c = np.zeros(hid.shape, bool); ink_c[iy0 - Y0:iy1 - Y0, ix0 - X0:ix1 - X0] = inkw > 0.5
    hid_up = hid.copy()
    for k in (1, 2, 3):
        hid_up[:-k] |= hid[k:]
    to_skin = hid_up & ~(ink_c & ~hid)
    tmp = crop.copy(); tmp[ink_c] = sk.astype(np.uint8)
    skin_fill = cv2.inpaint(tmp, to_skin.astype(np.uint8), 6, cv2.INPAINT_TELEA)
    base = crop.astype(np.float32).copy(); base[to_skin] = skin_fill[to_skin]
    return crop, base, to_skin, sk, (X0, Y0, X1, Y1)


K_MULT = 0.55


def _unstamp(P, S, a, sk, k=K_MULT):
    """The ink colour that stamp() turns into the colour P on skin S at alpha a (per channel; inverse of stamp)."""
    a = max(float(a), 0.35)
    return np.clip((P - S * (1 - a)) / (a * (k * S / sk + (1 - k))), 0, 255)


def swoosh_completion(fit, side, fr, k_blend=6, k_col=12):
    """RGBA (front-frame crop) of the part the art hides. Just under the art's last visible row the completion starts
    from the art's own run (the wash + rim width the art shows there) and blends into the vector over `k_blend` rows,
    in alpha AND in colour (fix round 2): the first hidden row carries, per column, the ink colour that reproduces the
    art's last visible swoosh colour once stamped on the continued hip skin, and the ink eases to the vector's wash over
    the blend rows. The alpha blends over `k_blend` rows; the colour eases (smoothstep) over `k_col` rows, because the
    art's seam tone (L* 49-62) and the vector wash (L* 46) differ by up to dE 8 and a 6-row colour ramp left 2+ dE
    steps per row. Returns the RGBA, its origin and the seam numbers (columns and tone)."""
    layers = swoosh_layers(fit, side)
    rgba, (ox, oy) = render_layers(layers, 1, pad=k_blend + 4)
    ox, oy = int(ox), int(oy); h_, w_ = rgba.shape[:2]
    hid = swoosh_hidden_mask(fr, side)[oy:oy + h_, ox:ox + w_]
    ink, vis, (x0, y0, x1, y1) = swoosh_mask_from_art(fr, side, wash=True)
    crop, base, to_skin, sk, (X0, Y0, X1, Y1) = hip_bare_skin(fr, side)
    lab_art = fr.lab
    va = rgba[..., 3].copy(); a = va * hid
    fill = np.asarray(INK_WASH, np.float32)
    rgb = np.where(va[..., None] > 0.05, rgba[..., :3], fill).astype(np.float32)
    # per column: the art's seam colour (mean of its last two visible ink rows) and the last visible row
    seam = {}
    for j in range(x1 - x0):
        col = np.flatnonzero(vis[:, j] > 0.5)
        if not col.size: continue
        r = col.max(); rows = [rr for rr in (r - 1, r) if rr >= 0 and ink[rr, j] > 0.5]
        if rows:
            seam[j] = (r, np.mean([fr.rgb[y0 + rr, x0 + j].astype(np.float32) for rr in rows], 0))
    js_ = sorted(seam)
    for j in range(x1 - x0):
        col = np.flatnonzero(vis[:, j] > 0.5)
        if not col.size: continue
        r = col.max(); xx = x0 + j - ox
        if not (0 <= xx < w_): continue
        art = float(ink[r, j] > 0.5)
        jn = min(js_, key=lambda q: abs(q - j)) if js_ else None      # nearest column with art ink at the seam
        for k in range(1, k_col + 1):
            yy = y0 + r + k - oy
            if 0 <= yy < h_ and hid[yy, xx]:
                if k <= k_blend:
                    t = k / float(k_blend + 1)
                    a[yy, xx] = (1 - t) * art + t * va[yy, xx]
                if jn is not None and a[yy, xx] > 0.02:
                    S = base[y0 + r + k - Y0, x0 + j - X0]
                    ink_seam = _unstamp(seam[jn][1], S, a[yy, xx], sk)
                    u = (k - 1) / float(k_col); tc = u * u * (3 - 2 * u)          # smoothstep
                    rgb[yy, xx] = (1 - tc) * ink_seam + tc * rgb[yy, xx]
    out = np.dstack([rgb, a])
    # seam: on the first hidden row under each visible column, completion vs the art's last visible row; tone: the
    # completion stamped on the continued skin vs the art's last visible swoosh colour (dE2000), and the row-to-row
    # tone steps through the blend rows
    full = np.zeros((H, W, 4), np.float32); full[oy:oy + h_, ox:ox + w_] = out
    rr_, _ = render_layers(layers[1:], 1, bbox=(ox, oy, ox + w_, oy + h_))
    rim_full = np.zeros((H, W), bool); rim_full[oy:oy + h_, ox:ox + w_] = rr_[..., 3] > 0.25
    rimp = rim_full[Y0:Y1, X0:X1]
    part = full[Y0:Y1, X0:X1]
    st = np.clip(stamp(base, part, (0, 0), skin_ref=tuple(sk)), 0, 255)
    lab_st = to_lab(st)
    mism = cols_art = cols_comp = 0; tone = []; steps = []
    for j in range(x1 - x0):
        col = np.flatnonzero(vis[:, j] > 0.5)
        if not col.size: continue
        r = col.max(); xx = x0 + j - ox; yy = y0 + r + 1 - oy
        if not (0 <= xx < w_ and 0 <= yy < h_): continue
        ia, ic = ink[r, j] > 0.5, a[yy, xx] > 0.5
        cols_art += int(ia); cols_comp += int(ic); mism += int(ia != ic)
        if ia and ic:
            cy_, cx_ = y0 + r + 1 - Y0, x0 + j - X0
            tone.append(float(de2000(lab_art[y0 + r, x0 + j], lab_st[cy_, cx_])))
            prev = lab_art[y0 + r, x0 + j]
            for k in range(1, k_col + 2):
                yk = y0 + r + k - Y0
                if yk >= lab_st.shape[0] or part[yk, cx_, 3] < 0.5 or rimp[yk, cx_]: break     # the vector's own rim ends the run
                steps.append(float(de2000(prev, lab_st[yk, cx_]))); prev = lab_st[yk, cx_]
    return out, (ox, oy), dict(seam_cols_art=cols_art, seam_cols_completion=cols_comp, seam_cols_mismatch=mism,
                               overlap_with_visible_art_px=int((a > 0.02)[~hid].sum()),
                               seam_tone_dE_mean=round(float(np.mean(tone)), 2) if tone else None,
                               seam_tone_dE_p90=round(float(np.percentile(tone, 90)), 2) if tone else None,
                               seam_tone_cols=len(tone),
                               blend_step_dE_max=round(float(max(steps)), 2) if steps else None,
                               blend_step_dE_p90=round(float(np.percentile(steps, 90)), 2) if steps else None)


def _self_crossings(poly):
    """Number of proper crossings between non-adjacent edges of a closed polygon."""
    P = np.asarray(poly, float); n = len(P); Q = np.roll(P, -1, 0)
    def orient(a, b, c):
        return np.sign((b[..., 0] - a[..., 0]) * (c[..., 1] - a[..., 1]) - (b[..., 1] - a[..., 1]) * (c[..., 0] - a[..., 0]))
    cnt = 0
    for i in range(n):
        j = np.arange(i + 2, n)
        if i == 0: j = j[j != n - 1]
        if not j.size: continue
        a, b = P[i][None], Q[i][None]; c, d = P[j], Q[j]
        o1, o2, o3, o4 = orient(a, b, c), orient(a, b, d), orient(c, d, a), orient(c, d, b)
        cnt += int(((o1 * o2 < 0) & (o3 * o4 < 0)).sum())
    return cnt


# ------------------------------------------------------------------ projection to other views (provisional)
def body_section(y, x, fr_mask):
    """Cross-section ellipse at row y for a surface point at x: centre and half-width from the figure run that
    contains x (front silhouette), depth half-axis 0.75 of the half-width (provisional until the proxy body)."""
    row = fr_mask[int(round(y))]
    r = np.flatnonzero(np.diff(np.r_[0, row.astype(np.int8), 0]))
    runs = list(zip(r[::2], r[1::2] - 1))
    for a, b in runs:
        if a <= x <= b:
            return (a + b) / 2, (b - a) / 2, 0.75 * (b - a) / 2
    return x, 1.0, 0.75


def project(layers, yaw_deg, fr_mask, pivot_x=None):
    """Wrap front-frame layers onto a cylinder-section body and view it turned by yaw (0 front, +90 his left side
    toward the viewer and he faces image-left, -90 his right side toward the viewer, 180 back). Returns new layers in the view frame plus the share of points visible."""
    yaw = np.radians(yaw_deg)
    vis_all = []
    def fn(pts):
        out = []
        for x, y in pts:
            c, a, b = body_section(y, x, fr_mask)
            s = np.clip((x - c) / max(a, 1), -1, 1)
            phi = np.arcsin(s)                      # angle round the section, 0 = facing front
            X = a * np.sin(phi); Z = b * np.cos(phi)
            # turn the body by yaw about the section centre; the viewer looks along -Z
            Xv = X * np.cos(yaw) - Z * np.sin(yaw)      # +yaw turns him to his right: his left (+X) comes to face the viewer
            Zv = X * np.sin(yaw) + Z * np.cos(yaw)
            vis_all.append(Zv > 0)
            cx = (pivot_x if pivot_x is not None else c)
            out.append((cx + Xv, y))
        return np.array(out)
    new = [l.transformed(fn) for l in layers]
    return new, float(np.mean(vis_all)) if vis_all else 0.0


# ------------------------------------------------------------------ build all, write sprites and checks
def main():
    from detect import Frame
    fr = Frame(load_rgb(FINAL))
    fitA = fit_swooshes(fr, arch=('L',))          # A: the dark rim ink only (round 0 fit: R thin crescent, L two-prong arch)
    fitB = fit_swooshes(fr, wash=True)            # B: rim + wash fill, both ends above the waistband
    fits = dict(A=fitA, B=fitB)
    fit = {s_: fits[SWOOSH_DEFAULT[s_]][s_] for s_ in 'RL'}
    tats = {
        'rose': rose_layers(),
        'heart': heart_layers(),
        'tally_inked': tally_layers(0)[0],
        'swoosh_R': swoosh_layers(fit, 'R'),
        'swoosh_L': swoosh_layers(fit, 'L'),
    }
    tally_mk, strokes = tally_layers(4)
    tats['tally_marker_demo4'] = [tally_mk[1]]
    meta = {}
    checks = []
    for name, layers in tats.items():
        for sc in (1, 2):
            rgba, (x0, y0) = render_layers(layers, sc)
            arr = np.clip(np.round(np.dstack([rgba[..., :3], rgba[..., 3] * 255])), 0, 255).astype(np.uint8)
            save_png(arr, FOUND, 'tattoos', f'{name}_{sc}x.png')
            if sc == 1:
                a = rgba[..., 3]
                ys, xs = np.nonzero(a > 0.05)
                bb = [float(x0 + xs.min()), float(y0 + ys.min()), float(x0 + xs.max()), float(y0 + ys.max())]
                meta[name] = dict(origin_1x=[float(x0), float(y0)], bbox_1x=bb, size_1x=[round(bb[2] - bb[0], 1), round(bb[3] - bb[1], 1)],
                                  ink_px_1x=round(float(a.sum()), 1), layers=[l.to_json() for l in layers])
    # ---- checks ----
    comp = {}
    for s in 'RL':
        opt = SWOOSH_DEFAULT[s]
        # IoU of both fits against the whole visible tattoo (rim + wash), the honest target
        iouw = {}
        for o, ff in fits.items():
            ink_w, vis_w, bx = swoosh_mask_from_art(fr, s, wash=True)
            cvx = Canvas(bx[2] - bx[0], bx[3] - bx[1], bx[0], bx[1]); cvx.fill(swoosh_poly(ff[s]['params'])); a_ = cvx.alpha()
            iouw[o] = round(float((np.minimum(a_, ink_w) * vis_w).sum() / max((np.maximum(a_, ink_w) * vis_w).sum(), 1)), 3)
        checks.append(dict(check=f'swoosh {s} IoU with the whole visible tattoo (rim + wash), default fit {opt}', value=iouw,
                           bar='default >= 0.80', ok=iouw[opt] >= 0.80,
                           note='A fits the dark rim only (its own-mask IoU %.3f), B the rim + wash (%.3f)' % (fitA[s]['iou_visible'], fitB[s]['iou_visible'])))
        for o in 'AB':
            # every fit is an owner option, so every fit is gated (fix round 2: v1 checked only p[5] for fit A and so
            # skipped the left arch's other prong at 1189.1, past its own bar)
            pr = fits[o][s]['params']; low = fits[o][s]['low_ends'] or [pr[5]]
            rgba_v, (vx0, vy0) = render_layers(swoosh_layers(fits[o], s), 1)
            ys_v = np.nonzero(rgba_v[..., 3] > 0.05)[0]; bot = int(vy0 + ys_v.max())
            checks.append(dict(check=f'swoosh {s} fit {o}{" (default)" if o == opt else ""}: every lower end above the canon waistband (y {WAISTBAND_Y}) on the centre line',
                               value=dict(ends=[round(pr[1], 2), round(pr[5], 2)], lower_ends=[round(v, 2) for v in low]),
                               bar=f'max(lower ends) <= {END_HI}', ok=max(low) <= END_HI))
            checks.append(dict(check=f'swoosh {s} fit {o}{" (default)" if o == opt else ""}: rendered sprite (fill + rim) ends with a gap of skin above the waistband',
                               value=dict(bottom_row=bot, skin_rows_to_waistband=WAISTBAND_Y - 1 - bot),
                               bar=f'bottom row <= {SPRITE_BOTTOM_MAX} (2+ skin rows above y {WAISTBAND_Y})', ok=bot <= SPRITE_BOTTOM_MAX))
            rgba_c, (cx0, cy0), sn = swoosh_completion(fits[o], s, fr)
            arr = np.clip(np.round(np.dstack([rgba_c[..., :3], rgba_c[..., 3] * 255])), 0, 255).astype(np.uint8)
            save_png(arr, FOUND, 'tattoos', f'swoosh_{s}_completion_{o}_1x.png')
            comp[f'{s}_{o}'] = dict(origin_1x=[float(cx0), float(cy0)], **sn)
            checks.append(dict(check=f'swoosh {s} completion {o}: tone across the seam (stamped on the continued hip skin vs the art\'s last visible swoosh row)',
                               value=dict(dE_mean=sn['seam_tone_dE_mean'], dE_p90=sn['seam_tone_dE_p90'], cols=sn['seam_tone_cols']),
                               bar='mean dE2000 <= 2', ok=sn['seam_tone_dE_mean'] is not None and sn['seam_tone_dE_mean'] <= 2.0))
            checks.append(dict(check=f'swoosh {s} completion {o}: no tone jump through the blend rows (row-to-row dE2000 down each seam column)',
                               value=dict(max=sn['blend_step_dE_max'], p90=sn['blend_step_dE_p90']),
                               bar='p90 <= 2', ok=sn['blend_step_dE_p90'] is not None and sn['blend_step_dE_p90'] <= 2.0))
        sn = comp[f'{s}_{opt}']
        checks.append(dict(check=f'swoosh {s} front completion ({opt}) never covers the art\'s visible swoosh place', value=sn['overlap_with_visible_art_px'],
                           bar='0 px', ok=sn['overlap_with_visible_art_px'] == 0))
        checks.append(dict(check=f'swoosh {s} seam: columns where the completion\'s first row and the art\'s last visible row disagree ({opt})',
                           value=dict(mismatch=sn['seam_cols_mismatch'], art=sn['seam_cols_art'], completion=sn['seam_cols_completion']),
                           bar='<= 3 columns', ok=sn['seam_cols_mismatch'] <= 3))
        # the swept outline never crosses itself (fix round 2: the left arch's inner apex folded into a loop)
        for o in 'AB':
            poly = swoosh_poly(fits[o][s]['params'])
            nself = _self_crossings(poly)
            checks.append(dict(check=f'swoosh {s} fit {o}: outline is simple (no self-crossing; the rim draws no loop)', value=nself,
                               bar='0 crossings', ok=nself == 0))
    # sizes against STUDY's planning sizes (rose ~200x330, swoosh ~40x70, heart ~70x60, tally ~110x330)
    for name, (tw, th) in dict(rose=(200, 330), heart=(70, 60), tally_inked=(110, 330), swoosh_R=(40, 70), swoosh_L=(40, 70)).items():
        w, h = meta[name]['size_1x']
        checks.append(dict(check=f'{name} size vs the plan size', value=[w, h], plan=[tw, th], ok=None, note='info: planning sizes, not a spec'))
    n_inked = sum(1 for s in strokes if s['index'] <= 12)
    checks.append(dict(check='tally inked marks', value=n_inked, bar='12 (two 正 and 2 strokes of a third)', ok=n_inked == 12))
    chars = sorted(set(s['char'] for s in strokes if s['index'] <= 12))
    checks.append(dict(check='tally chars used by the inked 12', value=chars, ok=chars == [1, 2, 3]))
    third = [s['stroke'] for s in strokes if s['index'] <= 12 and s['char'] == 3]
    checks.append(dict(check='third 正 begun with strokes', value=third, ok=third == [1, 2]))
    # what the left-thigh almond slit shows: EVERY stroke (both inks, all characters) is counted (fix round 1)
    alph = []
    for s in strokes:
        L1 = Layer('one', INK_BRUSH); p0, p1, p2 = s['pts']; L1.stroke(bez2(p0, p1, p2, 40), np.full(40, 5.5))
        r1, (sx0, sy0) = render_layers([L1], 1)
        alph.append((s, r1[..., 3], int(sx0), int(sy0)))
    def shares(win):
        out = []
        for s, a, sx0, sy0 in alph:
            w_ = win[sy0:sy0 + a.shape[0], sx0:sx0 + a.shape[1]]
            sh = float((a * w_).sum() / max(a.sum(), 1e-6))
            if sh > 0.005: out.append(dict(char=s['char'], stroke=s['stroke'], index=s['index'], share=round(sh, 3)))
        return out
    rows_win = np.zeros((H, W), bool); rows_win[1480:1561] = True
    sh_rows = shares(rows_win)
    checks.append(dict(check='strokes inside the OUTFIT §3.5 slit rows y 1480-1560 (every stroke counted)', value=sh_rows, ok=None,
                       note='info: those rows also take the second 正\'s top stroke and part of its vertical, so the slit numbers are refitted below'))
    # fitted slit: an almond 150 px wide, tilted 8 deg up toward the outside, placed so that 2-3 strokes of the first 正
    # show (share >= 0.4) and no ink of any other character shows (share <= 0.005); searched near the spec rows
    best = None
    for cy in range(1470, 1531, 2):
        for hh in range(24, 61, 4):
            for cx in range(1180, 1236, 5):
                win = np.zeros((H, W), np.uint8)
                cv2.ellipse(win, (cx, cy), (75, hh // 2), -8.0, 0, 360, 1, -1)
                sh = shares(win > 0)
                c1 = [d for d in sh if d['char'] == 1 and d['share'] >= 0.4]; oth = max([d['share'] for d in sh if d['char'] >= 2], default=0.0)
                if 2 <= len(c1) <= 3 and oth <= 0.005:
                    sc = abs(cy - 1520) + 0.2 * abs(cx - 1205) - 0.3 * hh
                    if best is None or sc < best[0]:
                        ys_ = np.nonzero((win > 0).any(1))[0]
                        best = (sc, dict(centre=[cx, cy], w=150, h=hh, tilt_deg_up_outward=8.0, rows=[int(ys_.min()), int(ys_.max())], shown=sh))
    slit = best[1] if best else None
    n_c1 = sum(1 for d in slit['shown'] if d['char'] == 1 and d['share'] >= 0.4) if slit else 0
    n_oth = sum(1 for d in slit['shown'] if d['char'] >= 2) if slit else 99
    checks.append(dict(check='fitted almond slit shows 2-3 strokes of the first 正 and nothing of any other (OUTFIT §3.5; for E3)',
                       value=slit, bar='2-3 first-正 strokes with share >= 0.4; no ink of any other character (share <= 0.005)', ok=bool(slit) and 2 <= n_c1 <= 3 and n_oth == 0))
    # strap clearance: the vine runs outside the strap line (x 1085 at the band, 1105 at the shoulder)
    rose_pts = np.vstack([op[1] for op in tats['rose'][1].ops if op[0] == 'stroke'])
    upper = rose_pts[rose_pts[:, 1] < 690]
    strap_x = lambda y: 1085 + (1105 - 1085) * (765 - y) / (765 - 590)
    clear = float(np.min(upper[:, 0] - strap_x(upper[:, 1]))) if len(upper) else None
    checks.append(dict(check='vine above the bloom stays outside the strap line (his left strap runs along its inner edge)',
                       value=round(clear, 1), bar='> 0 px', ok=clear is not None and clear > 0))
    # bandeau: the top edge (y 765 sides / 775 centre) cuts the lower third of the bloom
    A = ANCH['design_anchors']['rose']; by0, by1 = A['bloom_centre'][1] - A['bloom_r'], A['bloom_centre'][1] + A['bloom_r']
    share_below = (by1 - 768) / (by1 - by0)
    checks.append(dict(check='share of the bloom below the bandeau top (lower third)', value=round(share_below, 2), bar='0.25-0.40',
                       ok=0.25 <= share_below <= 0.40))
    hb = meta['heart']['bbox_1x']
    checks.append(dict(check='heart bottom point at the canon waistband centre (y 1230)', value=round(hb[3], 1), bar='1226-1236',
                       ok=1226 <= hb[3] <= 1236))
    checks.append(dict(check='heart centred on the body centre line', value=round((hb[0] + hb[2]) / 2 - CXL, 2), bar='|dx| <= 1',
                       ok=abs((hb[0] + hb[2]) / 2 - CXL) <= 1))
    # projections (provisional cylinder body from the clothed front silhouette)
    proj = {}
    for name in ('rose', 'swoosh_R', 'swoosh_L', 'tally_inked', 'heart'):
        for yaw in (37, 90, -37, -90, 180):
            _, vis = project(tats[name], yaw, fr.inner)
            proj.setdefault(name, {})[str(yaw)] = round(vis, 2)
    checks.append(dict(check='visible share per view (provisional cylinder body; + = his left toward the viewer)', value=proj,
                       ok=(proj['rose']['180'] == 0 and proj['heart']['180'] == 0 and proj['rose']['90'] > proj['rose']['-90']),
                       note='front tattoos vanish in the back view; the rose and tally favour his-left views'))
    js = dict(made='2026-12-10', frame='front 1x (1936x2903)', anchors=os.path.relpath(os.path.join(FOUND, 'anchors_v2.json'), S),
              base_md5=ANCH['meta']['base_md5'], colours=dict(line=INK_LINE.round(1).tolist(), wash=INK_WASH.round(1).tolist(),
              brush=INK_BRUSH.round(1).tolist(), marker=MARKER.round(1).tolist()),
              swoosh_fit=fit, swoosh_fits=fits, swoosh_default=SWOOSH_DEFAULT, swoosh_completion=comp,
              swoosh_front_rule=('front frame: keep the art\'s own swoosh pixels; stamp only swoosh_<side>_completion_<fit>_1x.png '
                                 '(the part the belt hides in the art). Other views: the whole vector through the projection. '
                                 'Fits A (dark rim only) and B (rim + wash) are both on O1; the default is R=B, L=A until the owner picks.'),
              tally_slit_fit=slit, tally_strokes=[dict(index=s['index'], char=s['char'], stroke=s['stroke'], pts=np.round(s['pts'], 2).tolist()) for s in strokes],
              tattoos=meta, stamp='stamp(base, rgba, origin): ink = 0.55 multiply + 0.45 normal over the skin',
              status='DRAFT for owner look-over O1; not to be stamped on any view before O1')
    save_json(js, FOUND, 'tattoos', 'tattoos.json')
    nf = sum(1 for c in checks if c['ok'] is False)
    save_json(dict(n_gated=sum(1 for c in checks if c['ok'] is not None), n_fail=nf, checks=checks), FOUND, 'checks', 'a2_checks.json')
    for c in checks:
        print('PASS' if c['ok'] else ('info' if c['ok'] is None else 'FAIL'), c['check'], c.get('value'))


if __name__ == '__main__':
    main()
