"""Round 2 (wide mouth) helpers: explicit-curve warp of his own lips, mask, strokes.
Reuses the copied round-1 library (mouth2/tools/mouthlib.py). Writes only under mouth2/ or /dev/shm/mouth2_*."""
import os, json
import numpy as np, cv2
from scipy.interpolate import PchipInterpolator
from scipy import ndimage as ndi
import mouthlib as M

ROI = (790, 430, 906, 496)
PLAN = json.load(open(M.MOUTH + '/measure/plan_geometry.json'))['options']
CR0, CL0 = (820.0, 461.5), (862.0, 458.5)


def pch(pts):
    p = np.array(pts, float)
    f = PchipInterpolator(p[:, 0], p[:, 1])
    a, b = p[0, 0], p[-1, 0]
    return lambda x: f(np.clip(np.asarray(x, float), a, b))


class Curves:
    def __init__(self, g):
        self.g = g
        self.CR = tuple(map(float, g['CR'])); self.CL = tuple(map(float, g['CL']))
        self.line = pch(g['line'])
        self.U = pch(g['upper_top'])
        self.D = pch(g['lower_bot'])
        if 'lower_top' in g:
            lt = pch(g['lower_top']); xa = g['lower_top'][0][0]
            self.Lb = lambda x: np.where(np.asarray(x) >= xa, np.maximum(lt(x), self.line(x)), self.line(x))
        else:
            self.Lb = self.line


def base_curves(m):
    xs = m['xs']
    return pch(list(zip(xs, m['U']))), pch(list(zip(xs, m['L']))), pch(list(zip(xs, m['D'])))


def allowed_weight(shape):
    """1 where the edit may act, smoothly 0 at the clamps (ring, cheek edge, jaw outline)."""
    H, W = shape
    ok = np.ones((H, W), np.uint8)
    ok[:446, 822:854] = 0                 # 3 px under the septum ring
    ok[:441, :] = 0
    ok[:, :797] = 0                       # cheek-blush edge on his right
    ok[:, 896:] = 0
    ok[489:, :] = 0
    # jaw / chin outline + 4 px
    j = jaw_pixels_shape(shape)
    ok[ndi.binary_dilation(j, iterations=4)] = 0
    return ok.astype(bool)


_JAW = None


def jaw_pixels(base):
    global _JAW
    lum = base.astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
    j = np.zeros(lum.shape, bool)
    j[472:520, 750:930] = lum[472:520, 750:930] < 120
    for (bx, by) in M.BITES0.values():
        j[int(by) - 8:int(by) + 9, int(bx) - 8:int(bx) + 9] = False
    _JAW = j
    return j


def jaw_pixels_shape(shape):
    return _JAW


def build_map(m, C, roi=ROI, m_up=4.5, m_dn=7.0, r_u=2.5, r_d=3.5, tail=8.0):
    """Backward map (new pixel -> base pixel). Upper lip [U1, L1] <- [U0, L0]; lower lip [Lb1, D1] <- [L0 + k, D0];
    the pale rim above and the soft shadow below move 1:1 with the lip edge, then ease back to identity."""
    x0, y0, x1, y1 = roi
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float64)
    bU, bL, bD = base_curves(m)
    xR1, xL1 = C.CR[0], C.CL[0]
    xR0, xL0 = CR0[0], CL0[0]
    u = (xx - xR1) / (xL1 - xR1)
    uc = np.clip(u, 0, 1)
    xb = xR0 + uc * (xL0 - xR0)
    xn = xR1 + uc * (xL1 - xR1)
    L1 = C.line(xn); U1 = np.minimum(C.U(xn), L1); Lb1 = np.maximum(C.Lb(xn), L1); D1 = np.maximum(C.D(xn), Lb1)
    L0 = bL(xb); U0 = np.minimum(bU(xb), L0); D0 = np.maximum(bD(xb), L0)
    gap = Lb1 - L1
    k = np.clip(gap, 0, 1) * 1.6
    # upper margin
    ring = (xx >= 820) & (xx <= 856)
    cap = np.where(ring, np.maximum(U1 - 446.0, 1.0), 99.0)
    mu = np.minimum(np.maximum(m_up, np.abs(U0 - U1) + r_u + 2.0), cap)
    ru = np.minimum(r_u, 0.5 * mu)
    md = np.maximum(m_dn, np.abs(D0 - D1) + r_d + 3.0)
    rd = np.full_like(md, r_d)
    yb = np.select(
        [yy < U1 - mu, yy < U1 - ru, yy < U1, yy < L1, yy < Lb1, yy < D1, yy < D1 + rd, yy < D1 + md],
        [yy,
         (U1 - mu) + (yy - (U1 - mu)) / np.maximum(mu - ru, 1e-6) * ((U0 - ru) - (U1 - mu)),
         U0 + (yy - U1),
         U0 + (yy - U1) / np.maximum(L1 - U1, 1e-6) * (L0 - U0),
         L0 + 0.0 * yy,
         (L0 + k) + (yy - Lb1) / np.maximum(D1 - Lb1, 1e-6) * (D0 - (L0 + k)),
         D0 + (yy - D1),
         (D0 + rd) + (yy - (D1 + rd)) / np.maximum(md - rd, 1e-6) * ((D1 + md) - (D0 + rd))],
        yy)
    wv = np.select([yy < U1 - mu, yy < U1 - ru, yy <= D1 + rd, yy < D1 + md],
                   [0.0 * yy, (yy - (U1 - mu)) / np.maximum(mu - ru, 1e-6), 1.0 + 0 * yy, 1 - (yy - (D1 + rd)) / np.maximum(md - rd, 1e-6)], 0.0 * yy)
    wv = 0.5 - 0.5 * np.cos(np.pi * np.clip(wv, 0, 1))
    past = np.where(u < 0, -u * (xL1 - xR1), np.where(u > 1, (u - 1) * (xL1 - xR1), 0))
    wx = np.where(past > 0, 0.5 * (1 + np.cos(np.pi * np.clip(past / tail, 0, 1))), 1.0)
    dxc = np.where(u < 0, xR0 - xR1, np.where(u > 1, xL0 - xL1, xb - xx))
    dx = dxc * wv * wx
    dy = (yb - yy) * wx
    info = dict(U1=U1, L1=L1, Lb1=Lb1, D1=D1, wv=wv, wx=wx, yy=yy, xx=xx)
    return (xx + dx).astype(np.float32), (yy + dy).astype(np.float32), info


def poly_mask(C, shape, grow=6):
    H, W = shape
    xs = np.arange(int(C.CR[0]), int(np.ceil(C.CL[0])) + 1, 0.5)
    top = np.stack([xs, C.U(xs)], 1)
    bot = np.stack([xs[::-1], C.D(xs[::-1])], 1)
    poly = np.concatenate([top, bot])
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.round(poly * 4).astype(np.int32)], 255, lineType=cv2.LINE_8, shift=2)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * grow + 1, 2 * grow + 1))
    return cv2.dilate(m, k) > 0


def disc(shape, c, r):
    m = np.zeros(shape, np.uint8)
    cv2.circle(m, (int(round(c[0] * 4)), int(round(c[1] * 4))), int(round(r * 4)), 255, -1, shift=2)
    return m > 0


def stroke(f, pts, wprof, col, aprof, roi=ROI, mode='darken', n=500):
    """Stroke along a curve. wprof / aprof: [(t, value), ...] over t = 0..1 of arc length (width px, alpha)."""
    c = M.curve_pts(pts, n)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))])
    t = s / s[-1]
    wp = np.array(wprof, float); ap = np.array(aprof, float)
    wid = np.interp(t, wp[:, 0], wp[:, 1]); alp = np.interp(t, ap[:, 0], ap[:, 1])
    x0, y0, x1, y1 = roi
    H, Wd = y1 - y0, x1 - x0
    ss = 4
    o = (np.arange(ss) + 0.5) / ss - 0.5
    yy, xx = np.mgrid[0:H * ss, 0:Wd * ss].astype(np.float64)
    px = x0 + (xx // ss) + o[(xx % ss).astype(int)]
    py = y0 + (yy // ss) + o[(yy % ss).astype(int)]
    A = np.zeros(px.shape)
    sel = (px >= c[:, 0].min() - 3) & (px <= c[:, 0].max() + 3) & (py >= c[:, 1].min() - 3) & (py <= c[:, 1].max() + 3)
    P = np.stack([px[sel], py[sel]], 1)
    best = np.zeros(len(P))
    for (sx, sy), w, a in zip(c, wid, alp):
        d = np.hypot(P[:, 0] - sx, P[:, 1] - sy)
        best = np.maximum(best, a * (d <= w / 2))
    A[sel] = best
    A = A.reshape(H, ss, Wd, ss).mean(axis=(1, 3))
    M.blend(f, roi, A, col, mode)
    return A


def line_pts(C, xa, xb, dy=0.0, n=60):
    xs = np.linspace(xa, xb, n)
    return list(zip(xs, C.line(xs) + dy))


def remove_line(img, m):
    """Lift the old dark lip-line strokes out of the source (darken-only pixels replaced by the vertical
    interpolation of the lip colours 2.5 px above / below), so the new line is painted fresh."""
    f = img.astype(np.float32).copy()
    lum = f @ np.array([0.299, 0.587, 0.114], np.float32)
    bL = pch(list(zip(m['xs'], m['L'])))
    for x in range(818, 866):
        L = float(bL(x)); ra = int(np.floor(L - 2.5)); rb = int(np.ceil(L + 2.5))
        for y in range(ra + 1, rb):
            t = (y - ra) / (rb - ra)
            c = f[ra, x] * (1 - t) + f[rb, x] * t
            cl = float(c @ np.array([0.299, 0.587, 0.114]))
            if lum[y, x] < cl - 6:
                f[y, x] = c
    return np.clip(np.rint(f), 0, 255).astype(np.uint8)


def poly_alpha(pts, roi=ROI, ss=8):
    x0, y0, x1, y1 = roi
    H, Wd = y1 - y0, x1 - x0
    m = np.zeros((H * ss, Wd * ss), np.uint8)
    p = (np.array(pts, float) - [x0 - 0.5, y0 - 0.5]) * ss
    cv2.fillPoly(m, [np.round(p * 16).astype(np.int32)], 255, lineType=cv2.LINE_8, shift=4)
    return (m > 0).reshape(H, ss, Wd, ss).mean(axis=(1, 3))


def xramp(xa, xb, fa, fb, roi=ROI):
    """per-column weight: 0 before xa, ramps to 1 over fa px, 1 .. ramps down to 0 at xb over fb px"""
    X = np.arange(roi[0], roi[2]).astype(float)
    return (np.clip((X - xa) / max(fa, 1e-3), 0, 1) * np.clip((xb - X) / max(fb, 1e-3), 0, 1))[None, :]
