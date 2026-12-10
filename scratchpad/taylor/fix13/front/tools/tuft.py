"""procedural pubic tuft for the bare front view.
- restores the clothed fringe wisps that show above the waistband (so clothed and bare match there)
- adds a small soft tuft of fine wavy cream-blonde strands under it, growing down and in, sparse at the edges.
"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, cv2
from PIL import Image
from paint import catmull

ROOT = os.path.join(HERE, '..')
CORE_A = np.array((228, 208, 170), np.float32)   # #E4D0AA
CORE_B = np.array((240, 224, 184), np.float32)   # lighter cream used by the clothed fringe
EDGE = np.array((196, 168, 134), np.float32)     # #C4A886


def cover(pts, wfun, box, ss=8, n=10):
    """antialiased coverage of a tapered stroke along a Catmull-Rom spline, rendered at ss x and area-averaged."""
    x0, y0, x1, y1 = box
    C = catmull(pts, n)
    seg = np.diff(C, axis=0); sl = np.hypot(seg[:, 0], seg[:, 1]); cum = np.concatenate([[0], np.cumsum(sl)])
    t = cum / max(cum[-1], 1e-6)
    w = wfun(t)
    can = np.zeros(((y1 - y0) * ss, (x1 - x0) * ss), np.uint8)
    P = ((C - [x0, y0]) * ss).round().astype(np.int32)
    for i in range(len(P) - 1):
        th = max(1, int(round(0.5 * (w[i] + w[i + 1]) * ss)))
        cv2.line(can, tuple(P[i]), tuple(P[i + 1]), 255, th, cv2.LINE_8)
        cv2.circle(can, tuple(P[i + 1]), max(0, th // 2), 255, -1)
    a = cv2.resize(can.astype(np.float32) / 255, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    return a


def taper_w(wmax, root=0.15, tip=0.65, wmin=0.15):
    def f(t):
        w = np.ones_like(t)
        w = np.minimum(w, np.clip(t / root, 0, 1) ** 0.7)
        w = np.minimum(w, np.clip((1 - t) / tip, 0, 1) ** 0.9)
        return wmin + (wmax - wmin) * w
    return f


def envelope(y):
    """tuft centre x and half width as a function of y (image coordinates)."""
    cx = np.interp(y, [1000, 1030, 1070, 1112], [783.0, 785.0, 791.0, 796.0])
    hw = np.interp(y, [1004, 1016, 1034, 1056, 1078, 1096, 1110, 1118], [26, 36, 40, 35, 26, 16, 8, 2])
    return cx, hw


def tuft(B, C, layer):
    H, W = B.shape[:2]
    Y, X = np.mgrid[:H, :W]
    # 1. clothed fringe: take only the wisps (alpha-unmixed from the clothed band) and the clothed tan edge above the band
    from paint import nc_fill
    gar = layer[..., 3] > 0
    box = (X >= 736) & (X <= 836) & (Y >= 994) & (Y <= 1040)
    nonG = box & ~cv2.dilate(gar.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    R_, G_ = C[..., 0], C[..., 1]
    hair = nonG & (G_ / np.maximum(R_, 1) > 0.87) & (R_ > 205)
    hd = cv2.dilate(hair.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    bgC = nc_fill(C, hd, valid=nonG & ~hd, scales=(1.5, 3, 5, 8, 12))
    gtop = np.float32(225.0)
    al = np.clip((G_ - bgC[..., 1]) / np.maximum(gtop - bgC[..., 1], 8), 0, 1) * hd
    Hcol = np.clip((C - (1 - al[..., None]) * bgC) / np.maximum(al, 0.35)[..., None], 0, 255)
    tanC = nonG & (bgC[..., 1] / np.maximum(bgC[..., 0], 1) < 0.72)
    ta = cv2.GaussianBlur(tanC.astype(np.float32), (0, 0), 0.7) * box
    ta = np.maximum(ta, tanC)[..., None]
    B = B * (1 - ta) + bgC * ta
    B = B * (1 - al[..., None]) + Hcol * al[..., None]

    rng = np.random.default_rng(1307)
    bx0, by0, bx1, by1 = 720, 985, 870, 1135
    A_edge = np.zeros((by1 - by0, bx1 - bx0), np.float32)
    A_core = np.zeros_like(A_edge)
    core_col = np.zeros((by1 - by0, bx1 - bx0, 3), np.float32)

    def add(pts, wmax, tint, root=0.15, tip=0.65):
        e = cover(pts, taper_w(wmax + 0.9, root, tip), (bx0, by0, bx1, by1))
        c = cover(pts, taper_w(wmax, root, tip), (bx0, by0, bx1, by1))
        np.maximum(A_edge, e * 0.55, out=A_edge)
        col = CORE_A * (1 - tint) + CORE_B * tint
        upd = c > A_core
        core_col[upd] = col
        np.maximum(A_core, c, out=A_core)

    # waistband top per column (first garment row below the band)
    ygar = np.full(W, 1040)
    for x in range(736, 837):
        g = np.nonzero(gar[1000:1045, x])[0]
        if len(g): ygar[x] = 1000 + g[0]

    # 2a. roots of the fringe wisps: short strands that rise from under the waistband line into the visible fringe
    for x_top, y_top in [(752, 1024), (758, 1016), (764, 1014), (770, 1013), (777, 1015), (784, 1012), (790, 1014),
                         (797, 1020), (803, 1023), (809, 1025), (815, 1027), (762, 1029), (794, 1028), (775, 1027)]:
        xb = 0.6 * x_top + 0.4 * 786 + rng.normal(0, 1.2)
        yb = 1050 + rng.normal(0, 2)
        mid = (0.5 * (x_top + xb) + rng.normal(0, 1.0), 0.5 * (y_top + yb))
        add([(xb, yb), mid, (x_top, y_top + 8)], rng.uniform(1.2, 1.7), rng.uniform(0.5, 1.0), root=0.1, tip=0.35)

    # 2b. main tuft: soft locks of fine wavy strands following one flow (down and toward the centre line);
    #     roots dense in the middle and sparse at the edges
    locks = []
    tries = 0
    while len(locks) < 46 and tries < 5000:
        tries += 1
        y = rng.uniform(1026, 1100)
        cx, hw = envelope(y)
        x = cx + rng.uniform(-1, 1) * hw * 0.92
        r = abs(x - cx) / max(hw, 1)
        if rng.random() < (1 - r ** 2) ** 1.3:
            locks.append((x, y))
    locks.sort(key=lambda p: p[1])
    for x, y in locks:
        cx, hw = envelope(y)
        r = (x - cx) / max(hw, 1)
        L = rng.uniform(16, 26) * (1.0 - 0.3 * abs(r)) * (0.8 if y > 1085 else 1.0)
        ang0 = -0.62 * r + rng.normal(0, 0.08)          # lean toward the centre line
        bend = rng.normal(0, 0.18)                      # whole lock curls a little
        ns = rng.integers(4, 7)
        for k in range(ns):
            ox = rng.normal(0, 1.8); oy = rng.normal(0, 1.5)
            ang = ang0 + rng.normal(0, 0.07)
            Lk = L * rng.uniform(0.75, 1.05)
            pts = []
            for f in (0.0, 0.33, 0.66, 1.0):
                a_ = ang + bend * f
                pts.append((x + ox * (1 - 0.6 * f) + np.sin(a_) * Lk * f, y + oy * (1 - 0.6 * f) + np.cos(a_) * Lk * f))
            tx, ty = pts[-1]
            tcx, thw = envelope(min(ty, 1118))
            if ty > 1121 or abs(tx - tcx) > thw + 5:
                continue
            add(pts, rng.uniform(0.9, 1.45), rng.uniform(0.0, 0.6), root=0.25, tip=0.6)
    # a few stray single hairs at the edge so the outline stays soft
    for _ in range(10):
        y = rng.uniform(1034, 1090); cx, hw = envelope(y)
        sgn = rng.choice([-1, 1]); x = cx + sgn * hw * rng.uniform(0.85, 1.05)
        ang = -0.55 * sgn + rng.normal(0, 0.15); Lk = rng.uniform(9, 15)
        add([(x, y), (x + np.sin(ang) * Lk * 0.5 + rng.normal(0, 0.8), y + np.cos(ang) * Lk * 0.5), (x + np.sin(ang + 0.2 * sgn) * Lk, y + np.cos(ang + 0.2 * sgn) * Lk)],
            rng.uniform(0.8, 1.1), 0.2, root=0.2, tip=0.6)

    # 3. very soft cream haze under the strands in the dense middle so it reads as one tuft (never a block)
    yy, xx = np.mgrid[by0:by1, bx0:bx1]
    cx, hw = envelope(yy.astype(np.float32))
    r = np.abs(xx - cx) / np.maximum(hw, 1)
    haze = np.clip(1 - r, 0, 1) ** 1.5 * (yy > 1010) * (yy < 1112)
    haze = cv2.GaussianBlur(haze.astype(np.float32), (0, 0), 5) * 0.32
    # keep the region above the waistband as in the clothed image
    above = yy < (ygar[xx] - 4)
    haze *= np.clip((yy - (ygar[xx] - 6)) / 8.0, 0, 1)
    A_edge[above] = 0
    A_core[above] = 0
    sub = B[by0:by1, bx0:bx1]
    sub = sub * (1 - haze[..., None]) + CORE_A * haze[..., None]
    sub = sub * (1 - A_edge[..., None]) + EDGE * A_edge[..., None]
    sub = sub * (1 - A_core[..., None]) + core_col * A_core[..., None]
    B = B.copy(); B[by0:by1, bx0:bx1] = sub
    return B


if __name__ == '__main__':
    B = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)
    C = np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype(np.float32)
    layer = np.asarray(Image.open(os.path.join(ROOT, 'work', 'layer12.png')))
    B = tuft(B, C, layer)
    Image.fromarray(np.clip(B, 0, 255).astype(np.uint8)).save(sys.argv[3])
