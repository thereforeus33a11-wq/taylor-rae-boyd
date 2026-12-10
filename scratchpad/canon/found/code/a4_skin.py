#!/usr/bin/env python3
"""A4: skin replays, ported from the T8 build (new_body/detail/v3 s_face / s_arms / s_belly, v4 build4 fixes 5, 6, 8).

What this gives later steps (B1 nude front, body pieces, other views):
  1. t8_skin_delta: the exact T8 skin paint of the front, as a ratio map final/T5 over body skin (face, eyes, mouth,
     metal, tattoos, clothes, outline left out). Same-frame art (the nude front B1) takes it as base * ratio.
  2. Parametric ops that do not depend on the clothed art, so they replay on any new base:
       face_freckles()  the seeded face generator (seed 31012, BRIDGE_KEEP) with the round-4 recolour/opacity
       body_freckles    the arm dots, extracted from the final (their generator sampled image masks, so the dots
                        themselves are the canon, not the seed)
       flush()          the elbow / crook / knuckle / fingertip discs at round-3 + round-4 strength, plus new sites
                        for the nude (knees, chest, neck, ears) marked for review on B1 and not applied by default
       belly_depth()    the abdomen depth stage with optional tee-hem and belt masks (none on the nude) + the flank tone
Nothing here calls an image model. Inputs: T5 and final_E2_MB only (cand_A / T7 intermediates are not read).
"""
import sys, os, json, numpy as np, cv2
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from scipy import ndimage as ndi

H, W = 2903, 1936
YY, XX = np.mgrid[0:H, 0:W]
YYf, XXf = YY.astype(np.float32), XX.astype(np.float32)


def from_lab(lab):
    x = np.asarray(lab, np.float32)
    return np.clip(cv2.cvtColor(np.ascontiguousarray(x.reshape(-1, 1, 3)), cv2.COLOR_LAB2RGB).reshape(x.shape) * 255, 0, 255)


def box(x0, y0, x1, y1):
    return (XX >= x0) & (XX < x1) & (YY >= y0) & (YY < y1)


# ------------------------------------------------------------------ T5 masks (same thresholds as v3 common.py)
def t5_masks(T):
    Ti = T.astype(int); R, G, B = Ti[..., 0], Ti[..., 1], Ti[..., 2]
    gray = T.mean(2)
    m = {}
    m['EYES'] = box(862, 292, 946, 372) | box(952, 276, 1068, 364)
    skin = (R > 150) & (R >= G) & (G >= B - 5) & ((R - B) > 12) & ((R - B) < 120)
    filled = cv2.morphologyEx(skin.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    filled = ndi.binary_fill_holes(filled).astype(np.uint8)
    _, lbl = cv2.connectedComponents(filled)
    comp = lambda x, y: lbl == lbl[y, x]
    m['ARM_imgL'], m['HAND_imgL'] = comp(620, 900), comp(300, 1290)      # his right arm / hand
    m['ARM_imgR'], m['HAND_imgR'] = comp(1300, 900), comp(1620, 1290)    # his left arm / hand
    m['BELLY'] = comp(951, 1150)
    m['NECK'] = filled.astype(bool) & box(840, 515, 1065, 640)
    m['FACE'] = skin & box(830, 230, 1100, 497)
    m['skin'] = skin
    m['outline'] = (np.abs(R - B) < 16) & (np.abs(R - G) < 16) & (gray > 120) & (gray < 215)
    dark = gray < 90
    obj = cv2.morphologyEx(dark.astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)) > 0
    m['objects_core'] = obj
    m['objects'] = cv2.dilate(obj.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    metal = box(912, 1058, 982, 1150) & (((R - B) < 22) | (gray < 175))
    m['metal'] = cv2.dilate(metal.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    bl = m['BELLY']
    tat = (bl | (cv2.dilate(bl.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0)) & \
        (box(730, 1110, 830, 1185) | box(1080, 1110, 1190, 1185)) & (((R - B) < 20) | (gray < 150))
    m['tattoo'] = cv2.dilate(tat.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    m['BODY'] = m['ARM_imgL'] | m['HAND_imgL'] | m['ARM_imgR'] | m['HAND_imgR'] | bl | m['NECK']
    return m


def skin_now(X):
    return ((X[..., 0] > 140) & (X[..., 0] >= X[..., 1]) & ((X[..., 0] - X[..., 2]) > 12)).astype(np.float32)


# ------------------------------------------------------------------ paint helpers (v3 paint.py)
def bez(p0, p1, p2, n=120):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * np.array(p0, float) + 2 * (1 - t) * t * np.array(p1, float) + t ** 2 * np.array(p2, float)


def stroke(pts, wmax, segs=((0.0, 1.0),), taper=1.0, ss=4):
    pts = np.asarray(pts, float)
    x0, y0 = np.floor(pts.min(0) - wmax - 4).astype(int); x1, y1 = np.ceil(pts.max(0) + wmax + 4).astype(int)
    w, h = (x1 - x0) * ss, (y1 - y0) * ss
    m = np.zeros((h, w), np.float32); n = len(pts)
    for i in range(n - 1):
        t = i / (n - 1)
        sg = [(a, b) for a, b in segs if a <= t <= b]
        if not sg: continue
        a, b = sg[0]; tt = (t - a) / max(b - a, 1e-6)
        wv = wmax * np.sin(np.pi * np.clip(tt, 0.0, 1.0)) ** taper
        if wv < 0.15: continue
        p = (pts[i] - [x0, y0]) * ss; q = (pts[i + 1] - [x0, y0]) * ss
        tmp = np.zeros((h, w), np.uint8)
        cv2.line(tmp, (int(round(p[0])), int(round(p[1]))), (int(round(q[0])), int(round(q[1]))), 255,
                 max(1, int(round(wv * ss))), cv2.LINE_AA)
        m = np.maximum(m, tmp / 255.0 * min(1.0, wv / 0.6))
    small = cv2.resize(m, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    full = np.zeros((H, W), np.float32)
    ys0, xs0 = max(y0, 0), max(x0, 0)
    full[ys0:y1, xs0:x1] = small[ys0 - y0:, xs0 - x0:]
    return full


def disc(cx, cy, rx, ry, feather_frac=0.33, ang=0.0):
    ca, sa = np.cos(np.radians(ang)), np.sin(np.radians(ang))
    r = 2 * max(rx, ry)
    x0, x1 = int(cx - r), int(cx + r) + 1; y0, y1 = int(cy - r), int(cy + r) + 1
    m = np.zeros((H, W), np.float32)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    u = ((xx - cx) * ca + (yy - cy) * sa) / rx; v = (-(xx - cx) * sa + (yy - cy) * ca) / ry
    d = np.sqrt(u * u + v * v); f = feather_frac
    val = np.clip((1 + f / 2 - d) / f, 0, 1); val = val * val * (3 - 2 * val)
    m[y0:y1, x0:x1] = val
    return m


def over(O, a, col): return O + a[..., None] * (np.asarray(col, np.float32) - O)
def mult(O, a, col): return O * (1 - a[..., None]) + (O * np.asarray(col, np.float32) / 255.0) * a[..., None]


def soft_region(poly, feather):
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.round(np.asarray(poly)).astype(np.int32)], 255)
    return gblur(m / 255.0, feather)


# ------------------------------------------------------------------ 1. face freckles (seeded generator, rounds 3 + 4)
BRIDGE_KEEP = [(935.3, 380.0, 935.3, 380.0, 2.4, 0.36, 0.45), (945.3, 377.0, 945.3, 378.4, 2.3, 0.32, 0.30),
               (943.7, 387.3, 943.7, 387.3, 2.2, 0.34, 0.55), (941.7, 380.2, 941.2, 381.0, 1.6, 0.30, 0.40)]
FACE_BOX = (840, 340, 1080, 430)
BASEF = hexc('#f9e1d5')
F5 = dict(op=1.5, sat=0.8, normal=0.55, cap=0.86)


def face_freckle_dots(seed=31012):
    """The exact dot list of s_face.face_stage (draw order and rng use unchanged). Returns dots with their
    supersampled masks' parameters; the image enters only at the masking step."""
    rng = np.random.default_rng(seed)
    def lid(x): return np.interp(x, [866, 900, 930, 960, 1000, 1060], [366, 366, 366, 360, 356, 352])
    def dens(x, y):
        l = lid(x)
        if y < l + 7 or y > 412 or x < 862 or x > 1062: return 0.0
        yc = l + 19 + 0.0006 * (x - 950) ** 2
        py = np.exp(-((y - yc) / 9.0) ** 2)
        px = 0.25 * np.exp(-((x - 950) / 62.0) ** 2)
        px += 0.75 * np.exp(-((x - 936) / 13.0) ** 2) * np.exp(-((y - 374) / 9) ** 2) / max(py, 1e-3) * py
        px += 0.70 * np.exp(-((x - 907) / 17.0) ** 2)
        px += 0.85 * np.exp(-((x - 984) / 19.0) ** 2)
        px += 0.30 * np.exp(-((x - 1022) / 18.0) ** 2)
        return float(np.clip(px * py, 0, 1))
    pts = []
    def ok(x, y, d):
        return all((x - q[0]) ** 2 + (y - q[1]) ** 2 >= ((d + q[2]) / 2 * 1.15 + 0.6) ** 2 for q in pts)
    def size(p):
        d = rng.lognormal(np.log(2.75), 0.36)
        if rng.uniform() < 0.08: d = rng.uniform(3.8, 5.4)
        return float(np.clip(d * (0.78 + 0.3 * p), 1.5, 6.0))
    parents = [(938, 372, 0.9), (941, 381, 0.8)]
    while len(parents) < 14:
        x, y = rng.uniform(862, 1062), rng.uniform(360, 412)
        p = dens(x, y)
        if rng.uniform() < p ** 1.3: parents.append((x, y, p))
    for (px_, py_, p) in parents:
        nkid = int(rng.integers(2, 6))
        for _ in range(nkid * 4):
            if nkid <= 0: break
            x = px_ + rng.normal(0, 5.5); y = py_ + rng.normal(0, 3.5)
            q = dens(x, y)
            if q < 0.05: continue
            d = size(q)
            if ok(x, y, d): pts.append((x, y, d, q)); nkid -= 1
    tries = 0
    while len(pts) < 58 and tries < 8000:
        tries += 1
        x, y = rng.uniform(862, 1062), rng.uniform(360, 412)
        q = dens(x, y)
        if rng.uniform() > q * 0.8: continue
        d = size(q)
        if ok(x, y, d): pts.append((x, y, d, q))
    terr = [hexc('#f0a08c'), hexc('#de877d'), hexc('#cf8068'), hexc('#bd6763')]
    brown = [hexc('#c88f74'), hexc('#b47a62'), hexc('#a26a55'), hexc('#8f5d4b')]
    dots = []
    for (x, y, d, q) in pts:
        t = rng.uniform(0.25, 1.0)
        k = int(np.clip(rng.normal(1.3 + 1.2 * q, 0.8), 0, 3))
        col = (1 - t) * terr[k] + t * brown[k]
        col = np.clip(col + rng.normal(0, 4, 3), 0, 255)
        al = float(np.clip(rng.uniform(0.32, 0.7) * (0.7 + 0.45 * q), 0.2, 0.74))
        if d > 4.0: al *= 0.68; k = min(k, 1); col = (1 - t) * terr[k] + t * brown[k]
        shadow = x < 928
        if shadow: al *= 0.72; col = np.clip(col * 1.06 + 6, 0, 255)
        soft = float(rng.uniform(0.25, 0.9)) * (1.0 if d > 2.2 else 0.7)
        ecc = float(rng.uniform(1.0, 1.45)); ang = float(rng.uniform(0, 180))
        lobe = None
        if d > 3.4 and rng.uniform() < 0.45:
            a_ = rng.uniform(0, 2 * np.pi); r_ = d * 0.33
            add = rng.uniform() < 0.6
            lobe = (float(a_), float(r_), bool(add))
        if 925 <= x <= 951 and 366 <= y <= 393:
            kp = [k_ for k_ in BRIDGE_KEEP if abs(k_[0] - x) < 0.06 and abs(k_[1] - y) < 0.06]
            if not kp: continue
            _, _, nx, ny, nd, nal, nt = kp[0]
            x, y, d, al, soft = nx, ny, nd, nal, 0.55
            col = (1 - nt) * hexc('#de877d') + nt * hexc('#cf8068'); lobe = None
        dots.append(dict(x=float(x), y=float(y), d=float(d), al=float(al), soft=float(soft), ecc=ecc, ang=ang,
                         col=[float(c) for c in col], lobe=lobe, shadow=bool(shadow)))
    return dots


def render_dots(dots, region, ss=4, offset=(0.0, 0.0), scale=1.0):
    """Dots -> (alpha, colour) over region (x0, y0, x1, y1) of the frame. offset/scale move them for another frame."""
    x0, y0, x1, y1 = region
    w, h = (x1 - x0) * ss, (y1 - y0) * ss
    acc_a = np.zeros((h, w), np.float32); acc_c = np.zeros((h, w, 3), np.float32)
    for dt in dots:
        x = offset[0] + dt['x'] * scale; y = offset[1] + dt['y'] * scale; d = dt['d'] * scale
        m = np.zeros((h, w), np.uint8)
        c = (int(round((x - x0) * ss)), int(round((y - y0) * ss)))
        cv2.ellipse(m, c, (max(1, int(round(d * ss / 2 * dt['ecc']))), max(1, int(round(d * ss / 2 / dt['ecc'])))),
                    dt['ang'], 0, 360, 255, -1, cv2.LINE_AA)
        if dt.get('lobe'):
            a_, r_, add = dt['lobe']; r_ *= scale
            c2 = (int(round(c[0] + np.cos(a_) * r_ * ss)), int(round(c[1] + np.sin(a_) * r_ * ss)))
            if add: cv2.circle(m, c2, max(1, int(d * ss * 0.27)), 255, -1, cv2.LINE_AA)
            else: cv2.circle(m, c2, max(1, int(d * ss * 0.22)), 0, -1, cv2.LINE_AA)
        mf = gblur(m / 255.0, ss * dt['soft'])
        mf = mf / max(mf.max(), 1e-3) * dt['al']
        col = np.asarray(dt['col'], np.float32)
        acc_c = acc_c * (1 - mf[..., None]) + col * mf[..., None]
        acc_a = acc_a + mf * (1 - acc_a)
    a = cv2.resize(acc_a, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    num = cv2.resize(acc_c, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    colm = num / np.maximum(a[..., None], 1e-5)
    fa = np.zeros((H, W), np.float32); fc = np.zeros((H, W, 3), np.float32)
    fa[y0:y1, x0:x1] = a; fc[y0:y1, x0:x1] = colm
    return fa, fc


def face_freckles(X, keep_out, nose_soft=None, dots=None):
    """Apply the face freckles to base X (float RGB) the way round 4 left them (fix 5 recolour + opacity).
    keep_out: bool mask of eyes / studs / hair where no dot may land."""
    dots = dots if dots is not None else face_freckle_dots()
    fa, fc = render_dots(dots, FACE_BOX)
    ok = skin_now(X) * (~keep_out) * box(830, 230, 1100, 470)
    fa = fa * gblur(ok, 0.6) * ok
    fa[keep_out] = 0
    if nose_soft is not None: fa *= nose_soft
    lt = np.clip((fc.mean(2) - 120) / 70.0, 0, 1)[..., None]
    tgt = lt * hexc('#de877d') + (1 - lt) * hexc('#bd6763')
    fc2 = fc + F5['sat'] * (tgt - fc)
    fa2 = np.clip(1 - (1 - fa) ** F5['op'], 0, F5['cap'])[..., None]
    nm = F5['normal']
    out = X * (1 - fa2) + ((1 - nm) * (X * fc2 / BASEF) + nm * fc2) * fa2
    return out, fa2[..., 0], dots


# ------------------------------------------------------------------ 2. flush
FLUSH = hexc('#f08a80')
FLUSH_SITES = [  # (name, kind, cx, cy, rx, ry, feather, angle, round-3 opacity, round-4 opacity, round-3 shape)
    ('elbow_R', 'elbow', 566, 928, 20, 28, 0.6, 35, 0.05, 0.17, (20, 28, 0.45)),
    ('elbow_L', 'elbow', 1366, 930, 20, 28, 0.6, -35, 0.05, 0.17, (20, 28, 0.45)),
    ('crook_R', 'crook', 600, 950, 13, 11, 0.6, 0, 0.04, 0.10, (13, 11, 0.5)),
    ('crook_L', 'crook', 1324, 958, 13, 11, 0.6, 0, 0.04, 0.10, (13, 11, 0.5)),
] + [(f'knuckle_{"R" if x < 950 else "L"}{i % 4 + 1}', 'knuckle', x, y, 7, 6, 0.8, 0, 0.045, 0.17, (6, 5, 0.7))
     for i, (x, y) in enumerate([(210, 1306), (252, 1304), (292, 1322), (323, 1339),
                                 (1612, 1306), (1652, 1310), (1692, 1320), (1722, 1333)])] \
  + [(f'fingertip_{"R" if x < 950 else "L"}{i % 4 + 1}', 'fingertip', x, y, 6, 6, 0.8, 0, 0.045, 0.24, (5, 5, 0.7))
     for i, (x, y) in enumerate([(163, 1396), (218, 1425), (272, 1420), (318, 1394),
                                 (1772, 1354), (1740, 1386), (1682, 1399), (1612, 1390)])]
# new sites for the nude front (positions from anchors_v2 / spec rows; NOT applied by default: review on B1)
NUDE_SITES_PROPOSED = [
    dict(name='knee_R', kind='knee', at='anchors_v2 pivots knee_R', r=[26, 20], opacity=0.12),
    dict(name='knee_L', kind='knee', at='anchors_v2 pivots knee_L', r=[26, 20], opacity=0.12),
    dict(name='chest_centre', kind='chest', at='sternum between the nipple rows, 0.5 head below the choker', r=[60, 26], opacity=0.06),
    dict(name='neck_base', kind='neck', at='front of the neck above the choker', r=[34, 12], opacity=0.05),
    dict(name='ear_R', kind='ear', at='ear rim, above the hoop', r=[6, 10], opacity=0.10),
    dict(name='ear_L', kind='ear', at='ear rim, above the hoop', r=[6, 10], opacity=0.10),
]


def flush(X, allow, rounds=(3, 4), sites=None, L_min=55):
    """Round 3 then round 4 flush discs, 'over' #f08a80, limited to skin in allow (bool)."""
    sites = sites or FLUSH_SITES
    out = X
    for rnd in rounds:
        f = np.zeros((H, W), np.float32)
        for (nm, kind, cx, cy, rx, ry, fe, ang, o3, o4, sh3) in sites:
            if rnd == 3: m = disc(cx, cy, sh3[0], sh3[1], sh3[2], ang) * o3
            else: m = disc(cx, cy, rx, ry, fe, ang) * o4
            f = np.maximum(f, m)
        sk = skin_now(out) * allow
        if rnd == 4: sk = sk * (to_lab(out)[..., 0] > L_min)
        f = f * gblur(sk, 0.8) * sk
        out = over(out, f, FLUSH)
    return out


FLUSH_GAIN = {}      # per-kind opacity gain for other views (filled by main; fix round 2)
BELLY_STRENGTH = {}


# ------------------------------------------------------------------ 3. belly depth (round 3 stage + round 4 flank tone)
SH = hexc('#e7ae9c'); DEEP = hexc('#dc9888'); CREAM = hexc('#fbe8dc'); HIP_OP = 0.30
BELLY_GEOM = dict(cx=946, navel=(946, 1097),
                  flank_L_x=[800, 796, 792, 797, 806], flank_R_x=[1094, 1098, 1102, 1097, 1088],
                  flank_y=[1040, 1080, 1110, 1150, 1185], oval=(946, 1128, 150, 50),
                  iliac=[(146, 1086), (134, 1140), (98, 1180)])


def belly_depth(X, skin_mask, tee=None, belt=None, k=1.0, g=BELLY_GEOM, flank_tone=True, X_ref=None):
    """skin_mask: belly skin minus metal (bool). tee / belt: bool masks of the hem and belt, or None (nude)."""
    O = X.copy()
    skb = skin_mask.astype(np.float32) * skin_now(O)
    skb = gblur(skb, 0.6) * skb
    xs = XXf; cx = g['cx']
    if tee is not None:
        dhem = cv2.distanceTransform((~tee).astype(np.uint8), cv2.DIST_L2, 5)
        hh = 8.0 + 5.0 * np.clip(np.abs(xs - cx) / 230.0, 0, 1) ** 1.5 + 1.0 * np.sin(xs / 23.0)
        band = np.clip((hh - dhem) / 3.0, 0, 1) * (YY < 1092)
        O = mult(O, gblur(band, 1.8) * skb * 0.44 * k, SH)
    xl = lambda y: np.interp(y, g['flank_y'], g['flank_L_x'])
    xr = lambda y: np.interp(y, g['flank_y'], g['flank_R_x'])
    ys = np.arange(1030, 1195)
    fl = soft_region([(690, 1030)] + [(xl(y), y) for y in ys] + [(690, 1195)], 5.0)
    fr = soft_region([(1230, 1030)] + [(xr(y), y) for y in ys] + [(1230, 1195)], 5.0)
    dL = np.clip((xl(YY) - xs) / 80.0, 0, 1) ** 1.2; dR = np.clip((xs - xr(YY)) / 80.0, 0, 1) ** 1.2
    O = mult(O, fl * (0.15 + 0.32 * dL) * skb * k, SH)
    O = mult(O, fr * (0.20 + 0.36 * dR) * skb * k, SH)
    rL = soft_region([(xl(y) + 1, y) for y in ys] + [(xl(y) + 9, y) for y in ys[::-1]], 2.5)
    rR = soft_region([(xr(y) - 9, y) for y in ys] + [(xr(y) - 1, y) for y in ys[::-1]], 2.5)
    O = over(O, (rL * 0.20 + rR * 0.12) * skb * (YY > 1066) * k, CREAM)
    ox, oy, ax, ay = g['oval']
    e = np.sqrt(((xs - ox) / ax) ** 2 + ((YYf - oy) / ay) ** 2)
    outside = np.clip((e - 0.92) / 0.35, 0, 1) * np.clip((YYf - 1088) / 30.0, 0, 1)
    O = mult(O, gblur(outside, 3.0) * skb * 0.36 * k, SH)
    if belt is not None:
        dbelt = cv2.distanceTransform((~belt).astype(np.uint8), cv2.DIST_L2, 5)
        fold = np.clip((6.5 - dbelt) / 3.0, 0, 1) * (np.abs(xs - cx) < 120) * np.clip(1 - np.abs(xs - cx) / 120.0, 0, 1) ** 0.5
        O = mult(O, gblur(fold, 1.0) * skb * 0.32 * k, SH)
    for side in (-1, 1):
        (a0, b0), (a1, b1), (a2, b2) = g['iliac']
        p0 = (cx + side * a0, b0); p1 = (cx + side * a1, b1); p2 = (cx + side * a2, b2)
        sh = gblur(stroke(bez((p0[0] + side * 7, p0[1]), (p1[0] + side * 8, p1[1]), (p2[0] + side * 8, p2[1] + 2)), 11.0, taper=0.7), 3.0)
        O = mult(O, sh * skb * 0.58 * k, DEEP)
        rg = gblur(stroke(bez((p0[0] - side * 5, p0[1] + 4), (p1[0] - side * 6, p1[1]), (p2[0] - side * 5, p2[1] - 2)), 4.0, taper=0.8), 2.0)
        O = over(O, rg * skb * 0.22 * k, CREAM)
        ln = gblur(stroke(bez(p0, p1, p2), 1.6, segs=((0.52, 0.90),), taper=1.4), 0.7)
        O = mult(O, ln * skb * HIP_OP * k, hexc('#b8705f'))
    groove = soft_region([(942.5, 1058), (949.5, 1058), (948.5, 1090), (943.5, 1090)], 1.6)
    groove *= np.clip((YYf - 1056) / 6.0, 0, 1) * np.clip((1094 - YYf) / 6.0, 0, 1)
    O = mult(O, groove * skb * 0.55 * k, DEEP)
    gw = soft_region([(931, 1058), (962, 1058), (956, 1094), (936, 1094)], 4.0) * np.clip((1098 - YYf) / 8.0, 0, 1)
    O = mult(O, gw * skb * 0.30 * k, SH)
    gl = soft_region([(936.0, 1062), (939.5, 1062), (940.5, 1088), (937.5, 1088)], 1.2)
    O = over(O, gl * skb * 0.16 * k, CREAM)
    for pcx in (906, 988):
        O = over(O, disc(pcx, 1078, 30, 13, 0.8, 0) * skb * 0.10 * k, CREAM)
    nx, ny = g['navel']
    O = mult(O, disc(nx, ny, 17, 24, 0.7) * skb * 0.18 * k, DEEP)
    if flank_tone:      # round 4 fix 8: the flank shade pulled toward warm peach (needs the pre-shade reference)
        ref = X if X_ref is None else X_ref
        side = np.clip((xl(YY) - xs + 10) / 40.0, 0, 1) + np.clip((xs - xr(YY) + 10) / 40.0, 0, 1)
        lb = to_lab(O); l5 = to_lab(ref)
        shade = np.clip((l5[..., 0] - lb[..., 0] - 2.0) / 8.0, 0, 1)
        w = gblur(np.clip(side, 0, 1) * shade * skb, 1.0) * skb * (YY >= 1040) * (YY <= 1195)
        s = 1 - 0.15 * w
        lb2 = lb.copy(); lb2[..., 1] *= s; lb2[..., 2] *= s; lb2[..., 0] += 1.2 * w
        O = O + (from_lab(lb2) - O) * (w > 0.005)[..., None]
    return O


# ------------------------------------------------------------------ main: extract, port, check

def body_freckle_gen(mask, seed, stats, min_gap=6.0):
    """Seeded body freckles for skin the front art does not show. Dots follow the front's measured density, sizes and
    depths (stats from the extracted arm dots); positions are a jittered blue-noise draw inside `mask`, so a re-run with
    the same seed and mask gives the same dots. Returns [dict(x, y, area, dL)] in the mask's frame."""
    rng = np.random.default_rng(seed)
    ys, xs = np.nonzero(mask)
    n = int(round(stats['density_per_kpx'] * len(ys) / 1000.0))
    pts = []
    order = rng.permutation(len(ys))
    for k in order:
        if len(pts) >= n: break
        x, y = xs[k] + rng.uniform(-0.5, 0.5), ys[k] + rng.uniform(-0.5, 0.5)
        if all((x - p[0]) ** 2 + (y - p[1]) ** 2 >= min_gap ** 2 for p in pts):
            pts.append((x, y))
    return [dict(x=round(float(x), 1), y=round(float(y), 1), area=int(rng.choice(stats['area'])), dL=float(rng.choice(stats['dL'])))
            for x, y in pts]

def main():
    T = load_rgb(T5).astype(np.float32)
    F = load_rgb(FINAL).astype(np.float32)
    M = t5_masks(T)
    checks = []
    def chk(name, val, ok, gated=True, detail=None):
        checks.append(dict(check=name, value=val, ok=bool(ok), gated=gated, detail=detail))
        print(('PASS' if ok else 'FAIL') if gated else 'info', name, val)

    # ---- 1. exact T8 skin delta (ratio map) over body skin, face/eyes/mouth/items/clothes/outline left out
    face_zone = box(820, 220, 1110, 500)
    region = (cv2.dilate(M['BODY'].astype(np.uint8), np.ones((13, 13), np.uint8)) > 0) & ~M['outline'] & \
        ~M['objects_core'] & ~M['metal'] & ~M['tattoo'] & ~face_zone & (YY > 500)
    diff = np.abs(F - T).max(2) > 0
    region &= diff | M['BODY']
    ratio = np.where(region[..., None], (F + 1.0) / (T + 1.0), 1.0).astype(np.float16)
    rec = np.clip(np.round((T + 1.0) * ratio.astype(np.float32) - 1.0), 0, 255)
    err = np.abs(rec - F)[region]
    chk('T5 x skin ratio reproduces the final over body skin (max level error)', float(err.max()), True, False,
        detail='info only, hollow as a test (verify round 1): ratio = (F+1)/(T+1), so T x ratio = F by construction; this only confirms the float16 storage round-trips')
    chk('share of body-skin pixels exactly equal after replay', round(float((err.max(1) == 0).mean()), 4), True, False)
    ys, xs = np.nonzero(region); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    p = out_path(FOUND, 'skin', 't8_skin_ratio.npz')
    np.savez_compressed(p, ratio=ratio[y0:y1, x0:x1], mask=region[y0:y1, x0:x1], origin=np.array([x0, y0]))
    changed_px = int((diff & region).sum())
    chk('body-skin pixels the T8 paint changed (front)', changed_px, True, False)
    # outside region the final differs from T5 only in: face zone, metal/tattoo edges, object cores, outline
    rest = diff & ~region & ~face_zone
    chk('changed pixels outside the skin ratio map (metal / tattoo / line edges, kept as art)', int(rest.sum()), True, False)

    # ---- 2. face freckles: seeded generator vs the final
    keep = M['EYES'] | ((XX - 930) ** 2 + (YY - 396) ** 2 <= 12 ** 2) | ((XX - 1034) ** 2 + (YY - 284) ** 2 <= 12 ** 2)
    dots = face_freckle_dots()
    chk('face freckle dots from seed 31012 (round 3 kept 47 after the bridge thin-out)', len(dots), len(dots) == 47)
    Lf = to_lab(F)[..., 0]
    Lt = to_lab(T)[..., 0]
    hits = []; contrasts = []
    for dt in dots:
        xi, yi = int(round(dt['x'])), int(round(dt['y']))
        if keep[yi, xi]: continue
        r = max(3, int(dt['d'] + 3))
        ring = Lf[yi - r - 2:yi + r + 3, xi - r - 2:xi + r + 3].copy()
        yy, xx = np.mgrid[-r - 2:r + 3, -r - 2:r + 3]
        rr = np.hypot(xx, yy)
        ringv = np.median(ring[(rr >= r) & (rr <= r + 2)])
        c = float(Lf[yi - 1:yi + 2, xi - 1:xi + 2].min() - ringv)
        contrasts.append(c); hits.append(c <= -1.5)
    hr = float(np.mean(hits))
    chk('ported face dots that sit on a darker spot in the final (centre vs ring, dL <= -1.5)', round(hr, 3), hr >= 0.85,
        detail=dict(n=len(hits), median_dL=round(float(np.median(contrasts)), 2)))
    # control: the same test at 300 random skin points of the freckle band (the dots must beat chance clearly)
    rng = np.random.default_rng(5)
    bandc = box(866, 370, 1060, 410) & ~keep & (skin_now(F) > 0)
    ysc, xsc = np.nonzero(bandc); ctrl = []
    for i in rng.integers(len(xsc), size=300):
        xi, yi, r = xsc[i], ysc[i], 5
        ring = Lf[yi - r - 2:yi + r + 3, xi - r - 2:xi + r + 3]
        yy, xx = np.mgrid[-r - 2:r + 3, -r - 2:r + 3]; rr = np.hypot(xx, yy)
        ctrl.append(Lf[yi - 1:yi + 2, xi - 1:xi + 2].min() - np.median(ring[(rr >= r) & (rr <= r + 2)]) <= -1.5)
    chk('control: same test at 300 random band points (should be much lower)', round(float(np.mean(ctrl)), 3), np.mean(ctrl) < hr - 0.4)
    # alpha correlation: the ported freckle alpha vs the final's local darkening in the freckle band (eyes excluded)
    _, fa2, _ = face_freckles(T, keep, dots=dots)
    # freckles only darken: compare with the darkening part of a band-pass; skin L > 60 keeps lashes and hair out
    hp = gblur(Lf, 0.7) - gblur(Lf, 2.0)
    band = box(860, 366, 1064, 414) & ~keep & (skin_now(F) > 0) & (Lf > 60)
    r_corr = float(np.corrcoef(fa2[band], -np.minimum(hp[band], 0))[0, 1])
    chk('correlation of the ported freckle alpha with the final local darkening (freckle band)', round(r_corr, 3), r_corr >= 0.5)

    # ---- 3. body freckles: extracted from the final (arms under the sleeves)
    dL = gblur(Lf, 1.2) - gblur(Lf, 4.0)
    armz = (M['ARM_imgL'] | M['ARM_imgR']) & (YY < 935) & (YY > 760) & (skin_now(F) > 0)
    armz &= ~(cv2.dilate((M['outline'] | M['objects_core']).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0)
    cand = (dL < -1.6) & armz
    n, lb, st, cen = cv2.connectedComponentsWithStats(cand.astype(np.uint8))
    bdots = []
    for i in range(1, n):
        if 2 <= st[i, 4] <= 40:
            x, y = cen[i]; mm = lb == i
            bdots.append(dict(x=round(float(x), 1), y=round(float(y), 1), area=int(st[i, 4]),
                              dL=round(float(dL[mm].min()), 2), rgb=[int(v) for v in F[mm].mean(0)],
                              side='R' if x < 950 else 'L'))
    nR = sum(d['side'] == 'R' for d in bdots); nL = len(bdots) - nR
    # stats for skin no front pixel shows (side, back, inner arm): density per skin px, size and depth distributions
    bstats = dict(density_per_kpx=round(1000.0 * len(bdots) / max(int(armz.sum()), 1), 4),
                  zone_px=int(armz.sum()), area=sorted(d['area'] for d in bdots), dL=sorted(d['dL'] for d in bdots),
                  rgb_mean=[int(v) for v in np.mean([d['rgb'] for d in bdots], 0)])
    g = body_freckle_gen(armz, 31012, bstats)
    chk('body freckle generator on the front arm zone: dot count vs the extracted count (stats replay)',
        dict(generated=len(g), extracted=len(bdots)), True, False,
        detail='info: the density comes from the same zone, so the count matches by construction; this only shows the generator runs and is seeded')
    chk('arm freckles found in the final (round 3 painted up to 21 a side)', dict(R=nR, L=nL), 8 <= nR <= 30 and 8 <= nL <= 30)

    # ---- 4. flush: ported discs vs the final's warm shift at each site
    allow = (M['ARM_imgL'] | M['ARM_imgR'] | M['HAND_imgL'] | M['HAND_imgR'])
    Ffl = flush(T, allow)
    labF = to_lab(F); labT = to_lab(T); labP = to_lab(Ffl)
    site_rows = []
    for s in FLUSH_SITES:
        nm, kind, cx, cy, rx, ry = s[:6]
        dm = disc(cx, cy, rx * 0.6, ry * 0.6, 0.5) > 0.5
        dm &= allow & (skin_now(F) > 0) & (labF[..., 0] > 55)
        if dm.sum() < 3: site_rows.append(dict(site=nm, n=int(dm.sum()))); continue
        da_final = float((labF[..., 1] - labT[..., 1])[dm].mean())
        da_port = float((labP[..., 1] - labT[..., 1])[dm].mean())
        site_rows.append(dict(site=nm, kind=kind, n=int(dm.sum()), da_final=round(da_final, 2), da_port=round(da_port, 2)))
    good = [r for r in site_rows if 'da_final' in r]
    warm = np.mean([r['da_final'] > 0.5 for r in good])
    chk('flush sites where the final is redder than T5 (a* up > 0.5)', round(float(warm), 3), warm >= 0.9,
        detail=dict(sites=len(good)))
    rr = np.corrcoef([r['da_final'] for r in good], [r['da_port'] for r in good])[0, 1]
    chk('flush: per-site a* shift, port vs final (correlation)', round(float(rr), 3), rr >= 0.5, detail=site_rows)
    # strength (fix round 2): correlation alone passed a port that is ~0.83x the final on average and ~0.55x at the
    # right elbow and first knuckle. The port's strength is gated, and a per-kind gain is calibrated for other views
    # (the T8 painter's final strokes are not readable, so the gain is what reproduces the final's mean shift per kind)
    strength = float(np.mean([r['da_port'] for r in good]) / np.mean([r['da_final'] for r in good]))
    weak = [dict(site=r['site'], ratio=round(r['da_port'] / r['da_final'], 2)) for r in good if r['da_port'] < 0.7 * r['da_final']]
    chk('flush strength: mean port a* shift / mean final a* shift (uncalibrated port; info)', round(strength, 3), True, False,
        detail=dict(weak_sites_below_0p7=weak, mean_of_site_ratios=round(float(np.mean([r['da_port'] / r['da_final'] for r in good])), 3),
                    note='the round-3 + round-4 discs as written reproduce about this share of the final\'s flush; the strength '
                         'gate is on the calibrated port below, which is what other views use'))
    kinds = sorted(set(r['kind'] for r in good))
    gain = {k: float(np.clip(np.mean([r['da_final'] for r in good if r['kind'] == k]) / max(np.mean([r['da_port'] for r in good if r['kind'] == k]), 1e-3), 0.8, 1.8))
            for k in kinds}
    cal_sites = [s_[:8] + (min(s_[8] * gain.get(s_[1], 1.0), 0.6), min(s_[9] * gain.get(s_[1], 1.0), 0.6), s_[10]) for s_ in FLUSH_SITES]
    Fcal = flush(T, allow, sites=cal_sites); labC = to_lab(Fcal)
    cal_rows = []
    for s_, r in zip(FLUSH_SITES, site_rows):
        if 'da_final' not in r: continue
        nm, kind, cx, cy, rx, ry = s_[:6]
        dm = disc(cx, cy, rx * 0.6, ry * 0.6, 0.5) > 0.5
        dm &= allow & (skin_now(F) > 0) & (labF[..., 0] > 55)
        cal_rows.append(dict(site=nm, kind=kind, da_final=r['da_final'], da_cal=round(float((labC[..., 1] - labT[..., 1])[dm].mean()), 2)))
    per_kind = {k: round(float(np.mean([c['da_cal'] for c in cal_rows if c['kind'] == k]) / np.mean([c['da_final'] for c in cal_rows if c['kind'] == k])), 3) for k in kinds}
    chk('flush strength after the per-kind gain (for other views): port / final per kind', per_kind,
        all(0.85 <= v <= 1.15 for v in per_kind.values()),
        detail=dict(gain={k: round(v, 3) for k, v in gain.items()}, bar='0.85-1.15 per kind',
                    note='the gain is fitted on these same sites (a calibration, not an out-of-sample test); single sites still vary (worst listed)',
                    worst_sites=sorted(cal_rows, key=lambda c: c['da_cal'] / c['da_final'])[:4]))
    FLUSH_GAIN.update({k: round(v, 3) for k, v in gain.items()})

    # ---- 5. belly depth: port on T5 vs the final's belly
    bskin = M['BELLY'] & ~M['metal']
    tee = M['objects_core'] & box(690, 1000, 1230, 1075)
    belt = M['objects_core'] & box(690, 1130, 1230, 1200)
    Bp = belly_depth(T, bskin, tee, belt)
    ev = bskin & ~M['tattoo'] & (skin_now(F) > 0) & ~(cv2.dilate(M['outline'].astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) \
        & (YY >= 1040) & (YY <= 1195)
    de_port = de2000(to_lab(Bp)[ev], labF[ev]); de_t5 = de2000(labT[ev], labF[ev])
    chk('belly: dE2000 of the parametric port on T5 vs the final (T5 vs final as baseline)',
        dict(port=round(float(de_port.mean()), 2), t5=round(float(de_t5.mean()), 2), port_p95=round(float(np.percentile(de_port, 95)), 2),
             gate=round(float(0.6 * de_t5.mean()), 2), margin=round(float(0.6 * de_t5.mean() - de_port.mean()), 2)),
        de_port.mean() < 0.6 * de_t5.mean(), detail='the real belly test: the port alone, gate 0.6 x the T5 baseline; thin margin, p95 stays high (the pre-round-3 belly paint is not in any allowed input)')
    dLp = (to_lab(Bp)[..., 0] - labT[..., 0])[ev]; dLf = (labF[..., 0] - labT[..., 0])[ev]
    chk('belly: correlation of the port shade (dL) with the final shade (rest is the earlier belly paint, not readable)',
        round(float(np.corrcoef(dLp, dLf)[0, 1]), 3), True, False)
    # belly depth strength (fix round 2): how much of the final's shading the port alone carries
    bstr = float(np.mean(np.minimum(dLp, 0)) / min(np.mean(np.minimum(dLf, 0)), -1e-3))
    chk('belly depth strength: mean darkening, port alone / final (info: other views carry this)', round(bstr, 3), True, False,
        detail='other views take the port plus a tone fitted there; with no such tone they show a shallower belly than the front by this factor')
    BELLY_STRENGTH['port_over_final_darkening'] = round(bstr, 3)
    # the earlier belly paint (before round 3) is not in any allowed input, so it is kept as a measured smooth tone
    # field (final / port, sigma 8): port + tone is the front belly; other views take the port and a tone fitted there
    evf = ev.astype(np.float32)
    rt = np.where(ev[..., None], (F + 1) / (Bp + 1), 0)
    tone = np.stack([gblur(rt[..., c], 8.0) for c in range(3)], -1) / np.maximum(gblur(evf, 8.0)[..., None], 1e-4)
    tone = np.where(gblur(evf, 8.0)[..., None] > 1e-3, tone, 1.0)
    P2 = (Bp + 1) * tone - 1
    de2 = de2000(to_lab(P2)[ev], labF[ev])
    chk('belly: port + measured tone field vs the final (mean, p95 dE2000)',
        dict(mean=round(float(de2.mean()), 2), p95=round(float(np.percentile(de2, 95)), 2)), True, False,
        detail='info only, hollow as a test (verify round 1): the tone field is gblur(final / port) taken from the final itself, so this measures only the blur loss; the real belly test is the parametric port alone (gated above)')
    yb, xb = np.nonzero(ev); tb = (int(xb.min()), int(yb.min()), int(xb.max()) + 1, int(yb.max()) + 1)
    np.savez_compressed(out_path(FOUND, 'skin', 'belly_tone_front.npz'),
                        tone=tone[tb[1]:tb[3], tb[0]:tb[2]].astype(np.float16), origin=np.array(tb[:2]))
    # nude mode runs (no hem, no belt) without error and stays inside the belly skin
    Bn = belly_depth(T, bskin, None, None)
    outside_change = int((np.abs(Bn - T).max(2) > 0.5)[~bskin].sum())
    chk('nude mode (no hem / belt): pixels changed outside belly skin', outside_change, outside_change == 0)

    # ---- per-region dE numbers: final vs T5 vs full replay (ratio path)
    regions = dict(arms=M['ARM_imgL'] | M['ARM_imgR'], hands=M['HAND_imgL'] | M['HAND_imgR'], belly=M['BELLY'], neck=M['NECK'])
    per = {}
    for k_, mk in regions.items():
        mk = mk & region
        per[k_] = dict(px=int(mk.sum()), dE_T5_vs_final_mean=round(float(de2000(labT[mk], labF[mk]).mean()), 2),
                       dE_replay_vs_final_max=round(float(de2000(to_lab(rec)[mk], labF[mk]).max()), 2))
    chk('per-region dE (T8 paint strength, and the ratio replay error)', per, True, False,
        detail='info only, hollow as a test (verify round 1): the replay error is the same identity as the ratio check; the dE T5 vs final numbers are the paint strength, for reference')

    # ---- save the parametric ops as data
    ops = dict(made='W1 A4', base_md5=dict(T5=md5(T5), final=md5(FINAL)),
               ratio_map=dict(file='skin/t8_skin_ratio.npz', origin=[int(x0), int(y0)], size=[int(x1 - x0), int(y1 - y0)],
                              use='same-frame art: out = (base + 1) * ratio - 1 inside mask; for other frames use the ops',
                              coverage='only skin visible in the final (arms, hands, neck, belly strip); it says nothing about skin first shown on B1 under the tee, jeans or straps: that skin takes the parametric ops (belly port, flush, freckle rules) and its own checks on B1'),
               face_freckles=dict(seed=31012, n=len(dots), region=FACE_BOX, round4=F5, base_skin='#f9e1d5',
                                  keep_out='eyes, nose stud r12 at (930,396), brow stud r12 at (1034,284)', dots=dots),
               body_freckles=dict(source='extracted from final_E2_MB (arms)', dots=bdots, stats=bstats,
                                  generator='body_freckle_gen(mask, seed, stats) in a4_skin.py',
                                  view_rule=('front: the extracted dots as they are. Side, back, three-quarter and pose views: a dot on skin the front shows is carried '
                                             'through that view\'s x_map with the A2 cylinder wrap (same row, dropped when its visible share < 0.3); skin the front '
                                             'does not show (outer and back of the arm, shoulders, back) gets body_freckle_gen with the front stats, seed 31012 + '
                                             'a fixed region index, density 0.5x on skin that sees less sun (inner arm). His left side is never a mirror of his right: '
                                             'each side keeps its own dots, like the tattoos.')),
               flush=dict(colour='#f08a80', rounds='3 then 4, over', sites=[dict(name=s[0], kind=s[1], c=[s[2], s[3]], r=[s[4], s[5]],
                          feather=s[6], angle=s[7], op_r3=s[8], op_r4=s[9]) for s in FLUSH_SITES],
                          proposed_nude_sites=NUDE_SITES_PROPOSED,
                          view_gain=dict(FLUSH_GAIN, use='other views: multiply op_r3 and op_r4 by the gain of the site\'s kind (cap 0.6); '
                                         'the uncalibrated port gives about 0.74x the front\'s mean flush (0.83x as a mean of site ratios; fix round 2)')),
               belly=dict(geometry=BELLY_GEOM, colours=dict(shade='#e7ae9c', deep='#dc9888', cream='#fbe8dc', crease='#b8705f'),
                          hip_crease_op=HIP_OP, flank_tone=dict(chroma=0.15, lift=1.2),
                          note='tee hem band and belt fold only when those masks are given; nude: pass None',
                          view_strength=dict(BELLY_STRENGTH, note='the port alone carries this share of the front belly\'s darkening; '
                                             'other views fit their own tone, or they show a shallower belly than the front')))
    save_json(ops, FOUND, 'skin', 'skin_ops.json')
    # a check image: half-size full figure, three panels (T5, port-on-T5 = belly + flush + face freckles, final)
    P = belly_depth(flush(T, allow), bskin, tee, belt)
    P, _, _ = face_freckles(P, keep, dots=dots)
    strip = np.concatenate([T, P, F], 1)
    small = cv2.resize(np.clip(strip, 0, 255).astype(np.uint8), (strip.shape[1] // 3, strip.shape[0] // 3), interpolation=cv2.INTER_AREA)
    save_png(small, FOUND, 'checks', 'a4_T5_port_final_third.png')
    nf = sum(1 for c in checks if c['gated'] and not c['ok'])
    save_json(dict(n_gated=sum(c['gated'] for c in checks), n_fail=nf,
                   note='verify round 1: 3 checks that could not fail by construction (ratio replay, per-region replay error, port + tone field) were demoted to info; the A4 total is 9 real gated checks',
                   checks=checks), FOUND, 'checks', 'a4_checks.json')
    print('a4 gated', sum(c['gated'] for c in checks), 'fail', nf)


if __name__ == '__main__':
    main()
