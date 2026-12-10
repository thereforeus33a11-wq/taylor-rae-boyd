"""Stage 3: neck strokes, red elbow dash, crook creases, wrist/knuckle creases, upper-arm freckles, flush lift."""
import numpy as np, cv2
from common import *
from paint import *
rng = np.random.default_rng(31013)
FL = hexc('#f08a80')
CREASE = hexc('#b8705f')     # fix1: warm red-brown for creases/tendons (multiply)
NECK_OP, CROOK_OP = 0.30, 0.36
WRIST_OP, KNUCK_OP = 0.25, 0.24     # fix2
CREASE_PALE = hexc('#ee8862')        # fix2: same red-brown multiply family, lighter for the very pale wrist/knuckle skin

def local_bg(OUT, region, Lmin=68, s=4):
    lab = tolab(OUT); sk = (region & (lab[..., 0] > Lmin)).astype(np.float32)
    bg = np.stack([gblur(OUT[..., c] * sk, s) for c in range(3)], -1) / np.maximum(gblur(sk, s), 1e-4)[..., None]
    return bg, lab

def neck_stage(OUT, log):
    OUT = OUT.copy()
    nk = NECK & (YY >= 526) & (YY <= 584) & skin.astype(bool)
    L = tolab(OUT)[..., 0]
    Lmed = cv2.medianBlur(np.clip(L * 2.55, 0, 255).astype(np.uint8), 9).astype(np.float32) / 2.55
    d = Lmed - L
    nearobj = cv2.dilate(objects.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    cand = (d > 1.3) & nk & ~nearobj
    n, lb, st, _ = cv2.connectedComponentsWithStats(cand.astype(np.uint8))
    strokes = np.zeros((H, W), bool)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if h >= 14 and a >= 12 and a / (w * h) < 0.5:       # long, thin, mostly vertical-diagonal
            strokes |= lb == i
    log['neck_stroke_px'] = int(strokes.sum())
    # corridor around each old stroke (core + its faint light fringe): replace by a normalised blur of the
    # surrounding skin (the core itself excluded), feathered in
    core = cv2.dilate(strokes.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    corr = cv2.dilate(strokes.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))) > 0
    src = (nk & ~core).astype(np.float32)
    num = np.stack([gblur(OUT[..., c] * src, 4.0) for c in range(3)], -1)
    smooth = num / np.maximum(gblur(src, 4.0), 1e-4)[..., None]
    wc = gblur(corr.astype(np.float32), 1.5) * nk
    OUT = OUT + wc[..., None] * (smooth - OUT)
    # new tendon strokes: curved, tapered, aimed at the sternum notch, low opacity, head line colour
    ok = gblur(nk.astype(np.float32), 0.7) * nk
    for (p0, p1, p2, segs) in (((903, 530), (913, 557), (940, 575), ((0.05, 0.55), (0.62, 0.96))),
                               ((999, 532), (987, 558), (959, 575), ((0.04, 0.5), (0.58, 0.95)))):
        a = stroke(bez(p0, p1, p2), 1.6, segs=segs, taper=1.3)
        a = gblur(a, 0.5) * ok
        OUT = mult(OUT, a * NECK_OP, CREASE)          # fix1: red-brown multiply (SPEC 1), was grey-brown INK over
        sh = gblur(stroke(bez((p0[0] + (3 if p0[0] < 950 else -3), p0[1]), p1, p2), 4.0, taper=1.0), 2.0) * ok   # soft shade beside it
        OUT = mult(OUT, sh * 0.10, hexc('#dc9888'))
    # sternum notch: a small soft warm wedge just above the collar
    notch = gblur(stroke(bez((943.5, 570.0), (950, 580.5), (956.5, 570.0)), 3.0, taper=0.6), 1.3) * ok
    OUT = mult(OUT, notch * 0.30, hexc('#dc9888'))
    return OUT

def dash_stage(OUT, log):
    """reddish, too saturated crease/contour pixels on the arms -> warm toward #502726 at lower opacity"""
    OUT = OUT.copy()
    reg = (cv2.dilate((ARM_L | ARM_R).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0) & ~outline & ~objects
    bg, lab = local_bg(OUT, reg)
    lt = tolab(T)
    red = reg & ((lab[..., 1] - lt[..., 1]) > 7) & (lab[..., 0] < 72) & (lab[..., 0] > 44)
    n, lb, st, _ = cv2.connectedComponentsWithStats(red.astype(np.uint8))
    keep = np.zeros((H, W), bool)
    for i in range(1, n):
        if st[i, 4] >= 5: keep |= lb == i
    keep = cv2.dilate(keep.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    keep &= reg & (YY >= 905) & (lab[..., 0] > 40)      # contour cores (dark ink) are never lightened
    conf = gblur((reg & (lab[..., 0] > 68)).astype(np.float32), 4)
    keep &= conf > 0.25
    Lbg = tolab(bg)[..., 0]
    al = np.clip((Lbg - lab[..., 0]) / np.maximum(Lbg - 20, 1), 0, 1)
    tgt = bg * (1 - 0.78 * al[..., None]) + INK * 0.78 * al[..., None]
    w = gblur(keep.astype(np.float32), 0.6) * keep
    OUT = OUT + w[..., None] * (tgt - OUT)
    log['dash_px'] = int(keep.sum())
    return OUT

def crook_stage(OUT, log):
    """clean crease stroke on T5's own crook tick (measured on T5 at 6x), plus a small soft wedge on the dark side"""
    OUT = OUT.copy()
    # fix1: crease = red-brown multiply, finer tapered ends, lower opacity; the right one cut to ~20 px
    for (p, dx, comp, sg) in ((((582, 939), (584, 952), (592, 966)), 3.5, ARM_L, (0.06, 0.92)),
                              (((1327, 951), (1329.5, 968), (1330, 989)), -3.5, ARM_R, (0.24, 0.80))):
        ok = gblur(comp.astype(np.float32), 0.6) * comp * (skin_now(OUT) > 0)
        a = stroke(bez(*p), 1.8, segs=(sg,), taper=1.8)
        wedge = gblur(stroke(bez(*[(q[0] + dx, q[1] + 1) for q in p]), 5.0, taper=0.8), 2.2)
        OUT = mult(OUT, wedge * ok * 0.22, hexc('#dc9888'))
        OUT = mult(OUT, gblur(a, 0.6) * ok * CROOK_OP, CREASE)
    return OUT

def crease_stage(OUT, log):
    OUT = OUT.copy()
    handsk = (HAND_L | HAND_R) & ~objects
    ok = gblur(handsk.astype(np.float32), 0.6) * handsk
    # wrist creases, parallel to the cuff's lower edge
    for (p0, p1, p2) in (((329, 1238), (339, 1253), (356, 1263)), ((1526, 1270), (1540, 1262), (1557, 1249))):
        a = stroke(bez(p0, p1, p2), 1.6, segs=((0.04, 0.96),), taper=1.8)
        fold = gblur(stroke(bez(*[(q[0], q[1] + 3.5) for q in (p0, p1, p2)]), 4.0, taper=1.0), 1.6)
        OUT = mult(OUT, fold * ok * 0.14, hexc('#dc9888'))
        OUT = mult(OUT, gblur(a, 0.6) * ok * WRIST_OP, CREASE_PALE)     # fix2: red-brown multiply, was grey INK over
    # knuckle arcs at the finger bases (convex toward the wrist), very light
    for (cx, cy, ang) in ((214, 1300, -35), (252, 1298, -30), (1622, 1303, 25), (1658, 1300, 20), (1694, 1308, 18)):
        t = np.linspace(-0.9, 0.9, 40)
        ca, sa = np.cos(np.radians(ang)), np.sin(np.radians(ang))
        px = 5.5 * t; py = -2.2 * (1 - t ** 2)
        pts = np.stack([cx + px * ca - py * sa, cy + px * sa + py * ca], 1)
        a = stroke(pts, 1.2, taper=1.6)
        OUT = mult(OUT, gblur(a, 0.6) * ok * KNUCK_OP, CREASE_PALE)      # fix2: red-brown multiply, was grey INK over
    return OUT

def arm_freckles(OUT, log):
    OUT = OUT.copy()
    tee = objects & (box(520, 740, 780, 905) | box(1150, 740, 1420, 905))
    dt = cv2.distanceTransform((~tee).astype(np.uint8), cv2.DIST_L2, 5)
    Lnow = tolab(OUT)[..., 0]
    terr = [hexc('#f0a08c'), hexc('#de877d'), hexc('#cf8068')]
    brown = [hexc('#c88f74'), hexc('#b47a62'), hexc('#a26a55')]
    dots = []
    for comp, ylim in ((ARM_L, 930), (ARM_R, 935)):
        sk = comp & (Lnow > 62) & (YY < ylim)
        line = cv2.dilate((comp & (Lnow < 60)).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        sk &= ~line & (dt > 3) & (dt < 60)
        ys, xs = np.nonzero(sk)
        pts = []; tries = 0
        parents = []
        while len(parents) < 5 and tries < 5000:
            tries += 1; i = rng.integers(len(xs)); x, y = xs[i], ys[i]
            if rng.uniform() < np.exp(-dt[y, x] / 20.0): parents.append((x, y))
        def okp(x, y, d): return all((x - q[0]) ** 2 + (y - q[1]) ** 2 >= ((d + q[2]) / 2 * 1.4 + 1.5) ** 2 for q in pts)
        for (px_, py_) in parents:
            k = rng.integers(2, 5)
            for _ in range(30):
                if k <= 0: break
                x = px_ + rng.normal(0, 7); y = py_ + rng.normal(0, 5)
                xi, yi = int(round(x)), int(round(y))
                if not sk[yi, xi]: continue
                q = np.exp(-dt[yi, xi] / 24.0)
                d = float(np.clip(rng.lognormal(np.log(3.0), 0.32) * (0.8 + 0.3 * q), 1.6, 5.0))
                if okp(x, y, d): pts.append((x, y, d, q)); k -= 1
        tries = 0
        while len(pts) < 21 and tries < 6000:
            tries += 1; i = rng.integers(len(xs)); x, y = xs[i] + rng.uniform(-.5, .5), ys[i] + rng.uniform(-.5, .5)
            q = np.exp(-dt[ys[i], xs[i]] / 20.0)
            if rng.uniform() > q: continue
            d = float(np.clip(rng.lognormal(np.log(2.8), 0.32) * (0.8 + 0.3 * q), 1.5, 4.8))
            if okp(x, y, d): pts.append((x, y, d, q))
        for (x, y, d, q) in pts:
            t = min(rng.uniform(0.2, 1.0), 0.6); k = int(np.clip(rng.normal(0.8 + q, 0.6), 0, 2))
            col = np.clip((1 - t) * terr[k] + t * brown[k] + rng.normal(0, 4, 3), 0, 255)
            al = float(np.clip(rng.uniform(0.4, 0.75) * (0.6 + 0.5 * q), 0.22, 0.72))
            dots.append((x, y, d, col, al, rng.uniform(0, 180), rng.uniform(1.0, 1.4), rng.uniform(0.3, 0.8)))
    log['arm_freckles'] = len(dots)
    SS = 4
    for (x0, y0, x1, y1) in ((520, 780, 760, 960), (1170, 780, 1420, 960)):
        w, h = (x1 - x0) * SS, (y1 - y0) * SS
        acc_a = np.zeros((h, w), np.float32); acc_c = np.zeros((h, w, 3), np.float32)
        for (x, y, d, col, al, ang, ecc, soft) in dots:
            if not (x0 + 4 < x < x1 - 4 and y0 + 4 < y < y1 - 4): continue
            m = np.zeros((h, w), np.uint8)
            c = (int(round((x - x0) * SS)), int(round((y - y0) * SS)))
            cv2.ellipse(m, c, (max(1, int(round(d * SS / 2 * ecc))), max(1, int(round(d * SS / 2 / ecc)))), ang, 0, 360, 255, -1, cv2.LINE_AA)
            mf = gblur(m / 255.0, SS * soft); mf = mf / max(mf.max(), 1e-3) * al
            acc_c = acc_c * (1 - mf[..., None]) + col * mf[..., None]; acc_a = acc_a + mf * (1 - acc_a)
        a = cv2.resize(acc_a, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
        cc = cv2.resize(acc_c, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA) / np.maximum(a[..., None], 1e-5)
        skw = skin_now(OUT[y0:y1, x0:x1]) * (ARM_L | ARM_R)[y0:y1, x0:x1]
        a = a * gblur(skw, 0.6) * skw
        base = hexc('#f1d3c5')
        sub = OUT[y0:y1, x0:x1]
        OUT[y0:y1, x0:x1] = sub * (1 - a[..., None]) + (0.75 * (sub * cc / base) + 0.25 * cc) * a[..., None]
    return OUT

def flush_lift(OUT, log):
    OUT = OUT.copy()
    f = np.zeros((H, W), np.float32)
    def addf(m, op):
        nonlocal f; f = np.maximum(f, m * op)
    addf(disc(566, 928, 20, 28, 0.45, 35), 0.05); addf(disc(1366, 930, 20, 28, 0.45, -35), 0.05)     # elbow points
    addf(disc(600, 950, 13, 11, 0.5), 0.04); addf(disc(1324, 958, 13, 11, 0.5), 0.04)               # crooks
    for (x, y) in [(210, 1306), (252, 1304), (292, 1322), (323, 1339), (1612, 1306), (1652, 1310), (1692, 1320), (1722, 1333)]:
        addf(disc(x, y, 6, 5, 0.7), 0.045)                                                           # knuckles
    for (x, y) in [(163, 1396), (218, 1425), (272, 1420), (318, 1394), (1772, 1354), (1740, 1386), (1682, 1399), (1612, 1390)]:
        addf(disc(x, y, 5, 5, 0.7), 0.045)                                                           # fingertips
    sk = skin_now(OUT) * (ARM_L | ARM_R | HAND_L | HAND_R)
    f = f * gblur(sk, 0.8) * sk
    return over(OUT, f, FL)
