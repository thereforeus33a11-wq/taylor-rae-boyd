"""His mouth: pixel / vector repaint of the lips on the closed-fly front.

Writes only under scratchpad/mouth/ (or /dev/shm/mouth_*). Nothing else is touched.
Coordinates are image x, y (1664 x 2496). "His left" = image right.
"""
import os
import numpy as np
import cv2
from PIL import Image
from scipy.interpolate import PchipInterpolator
from scipy import ndimage as ndi

SCR = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
BASE = SCR + '/fly_closed/final/clothed_front.png'
MOUTH = SCR + '/mouth2'
ROI = (796, 440, 896, 492)           # work box (x0, y0, x1, y1); the change mask sits well inside it
CHORD = lambda x: 459.3 - 0.105 * (np.asarray(x, float) - 841.0)

# base corners (plan section 1)
CR0 = (820.0, 461.5)
CL0 = (862.0, 458.5)
BITES0 = {'R': (823.2, 471.8), 'L': (856.8, 469.0)}


def _ok_path(p):
    rp = os.path.realpath(os.path.abspath(p))
    if not (rp.startswith(os.path.realpath(MOUTH) + '/') or rp.startswith('/dev/shm/mouth2_')):
        raise PermissionError('refusing to write outside mouth2/: ' + rp)
    return rp


def save(img, path, **kw):
    Image.fromarray(img).save(_ok_path(path), **kw)


def load_base():
    return np.asarray(Image.open(BASE).convert('RGB')).copy()


# ------------------------------------------------------------------ measurement of the base lips
def measure(a):
    """Per column: upper-lip top U0, lip line L0 (darkest-line centre), lower-lip bottom D0.
    Lip pixels: R-G >= 58 (skin is 33-40, lips 65-86)."""
    f = a.astype(np.float64)
    rg = f[..., 0] - f[..., 1]
    lum = 0.299 * f[..., 0] + 0.587 * f[..., 1] + 0.114 * f[..., 2]
    xs = np.arange(821, 862)
    U, D, Lc = [], [], []
    thr = 58.0
    for x in xs:
        col = rg[444:470, x]
        idx = np.where(col >= thr)[0]
        # the line pixels (dark core) have low R-G? no: core #330000 has R-G 51; treat the span between first and last lip px
        i0, i1 = idx.min(), idx.max()
        # sub-pixel crossing
        def cross(ia, ib):
            va, vb = col[ia], col[ib]
            return ia + (thr - va) / (vb - va) if vb != va else ia
        u = 444 + (cross(i0 - 1, i0) if i0 > 0 else i0)
        d = 444 + (cross(i1, i1 + 1) if i1 + 1 < len(col) else i1)
        U.append(u); D.append(d)
        # line: luminance-weighted centre of darkness between 455 and 462
        seg = lum[453:464, x]
        i = int(np.argmin(seg)); i = min(max(i, 1), len(seg) - 2)
        a_, b_, c_ = seg[i - 1], seg[i], seg[i + 1]
        den = a_ - 2 * b_ + c_
        Lc.append(453 + i + (0.5 * (a_ - c_) / den if den > 1e-6 else 0.0))
    U, D, Lc = np.array(U), np.array(D), np.array(Lc)
    # smooth line (stroke gaps make it noisy in the middle); force the corners
    xs_f = np.concatenate([[CR0[0]], xs, [CL0[0]]])
    Lf = np.concatenate([[CR0[1]], ndi.gaussian_filter1d(ndi.median_filter(Lc, 5, mode="nearest"), 1.5, mode="nearest"), [CL0[1]]])
    Uf = np.concatenate([[CR0[1]], ndi.gaussian_filter1d(U, 0.8, mode='nearest'), [CL0[1]]])
    Df = np.concatenate([[CR0[1]], ndi.gaussian_filter1d(D, 0.8, mode='nearest'), [CL0[1]]])
    return dict(xs=xs_f, U=Uf, L=Lf, D=Df, raw=dict(xs=xs, U=U, D=D, L=Lc))


# ------------------------------------------------------------------ geometry of an option
class Geo:
    """Lip geometry in terms of u (0 = his right corner, 1 = his left corner).
    line: list of (x, y) points for the new lip line (first = his right corner, last = his left corner).
    tU, tD: functions u -> thickness scale of the upper / lower lip (1 = base)."""

    def __init__(self, line, sU=None, sD=None, dU=None, dD=None, gap=None):
        p = np.array(line, float)
        self.gap = gap or (lambda x: np.zeros_like(np.asarray(x, float)))
        self.cr = tuple(p[0]); self.cl = tuple(p[-1])
        self.line = PchipInterpolator(p[:, 0], p[:, 1])
        self.sU = sU or (lambda u: np.ones_like(u))
        self.sD = sD or (lambda u: np.ones_like(u))
        self.dU = dU or (lambda u: np.zeros_like(u))   # extra px added to upper thickness
        self.dD = dD or (lambda u: np.zeros_like(u))


def base_geo(m):
    xs = m['xs']
    return dict(L=PchipInterpolator(xs, m['L']), tU=PchipInterpolator(xs, m['L'] - m['U']),
                tD=PchipInterpolator(xs, m['D'] - m['L']))


def build_map(m, g, roi=ROI, m_up=4.5, m_dn=9.0, tail=9.0):
    """Backward map (new pixel -> base pixel) for the mouth zone."""
    x0, y0, x1, y1 = roi
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float64)
    bg = base_geo(m)
    xR1, xL1 = g.cr[0], g.cl[0]
    xR0, xL0 = CR0[0], CL0[0]
    u = (xx - xR1) / (xL1 - xR1)
    uc = np.clip(u, 0, 1)
    xb = xR0 + uc * (xL0 - xR0)               # base column for the clipped u
    # new curves
    xn = xR1 + uc * (xL1 - xR1)
    L1 = g.line(xn)
    tU0 = np.clip(bg['tU'](xb), 0, None); tD0 = np.clip(bg['tD'](xb), 0, None)
    tU1 = tU0 * g.sU(uc) + g.dU(uc)
    tD1 = tD0 * g.sD(uc) + g.dD(uc)
    G1 = g.gap(xx) * (u >= 0) * (u <= 1)
    Lb1 = L1 + G1
    U1 = L1 - tU1; D1 = Lb1 + tD1
    L0 = bg['L'](xb); U0 = L0 - tU0; D0 = L0 + tD0
    # vertical piecewise-linear map
    mu = np.maximum(m_up, (U0 - U1) + 2.5)
    mu = np.minimum(mu, np.maximum(U1 - 446.0, 2.0))      # never reach above y 446 (septum ring clearance)
    md = np.maximum(m_dn, (D1 - D0) + 3.0, )
    md = np.maximum(md, (D0 - D1) + 4.0)
    yb = np.where(
        yy < U1 - mu, yy,
        np.where(yy < U1, (U1 - mu) + (yy - (U1 - mu)) / mu * (U0 - (U1 - mu)),
                 np.where(yy < L1, U0 + (yy - U1) / np.maximum(L1 - U1, 1e-6) * (L0 - U0),
                          np.where(yy < Lb1, L0 + 1.6,          # opening: lower-lip top colour (painted over)
                          np.where(yy < D1, L0 + (yy - Lb1) / np.maximum(D1 - Lb1, 1e-6) * (D0 - L0),
                                   np.where(yy < D1 + md, D0 + (yy - D1) / md * ((D1 + md) - D0), yy))))))
    wv = np.where(yy < U1 - mu, 0, np.where(yy < U1, (yy - (U1 - mu)) / mu,
                  np.where(yy <= D1, 1, np.where(yy < D1 + md, 1 - (yy - D1) / md, 0))))
    # beyond the corners the whole offset fades out over `tail` px
    past = np.where(u < 0, -u * (xL1 - xR1), np.where(u > 1, (u - 1) * (xL1 - xR1), 0))
    wx = np.where(past > 0, 0.5 * (1 + np.cos(np.pi * np.clip(past / tail, 0, 1))), 1.0)
    # x displacement: inside, from the u map; outside, the corner's offset
    dxc = np.where(u < 0, xR0 - xR1, np.where(u > 1, xL0 - xL1, xb - xx))
    dx = dxc * wv * wx
    dy = (yb - yy) * wx
    return (xx + dx).astype(np.float32), (yy + dy).astype(np.float32), dict(U1=U1, L1=L1, Lb1=Lb1, D1=D1, wv=wv, wx=wx)


def remap(img, mx, my, roi=ROI):
    x0, y0, x1, y1 = roi
    f = img.astype(np.float32)
    out = cv2.remap(f, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return out


# ------------------------------------------------------------------ bites
def bite_alpha(cx, cy, size, r=4.6):
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float64)
    return yy, xx


def cut_bite(a, c, R=6, r=4.3):
    cx, cy = c
    X0, Y0 = int(round(cx)) - R, int(round(cy)) - R
    patch = a[Y0:Y0 + 2 * R + 1, X0:X0 + 2 * R + 1].astype(np.float32)
    yy, xx = np.mgrid[0:2 * R + 1, 0:2 * R + 1].astype(np.float64)
    d = np.hypot(xx + X0 - cx, yy + Y0 - cy)
    al = np.clip((r + 0.75 - d) / 1.5, 0, 1)
    return patch, al, (X0, Y0)


def remove_bites(a, rr=5.6):
    hole = np.zeros(a.shape[:2], np.uint8)
    for (x, y) in BITES0.values():
        cv2.circle(hole, (int(round(x * 4)), int(round(y * 4))), int(round(rr * 4)), 255, -1, lineType=cv2.LINE_8, shift=2)
    clean = cv2.inpaint(a, hole, 5, cv2.INPAINT_TELEA)
    # soften the inpaint fill a touch (skin there is a smooth gradient), only inside the hole
    sm = cv2.GaussianBlur(clean.astype(np.float32), (0, 0), 1.2)
    hm = cv2.GaussianBlur((hole > 0).astype(np.float32), (0, 0), 0.7)[..., None]
    out = clean.astype(np.float32) * (1 - hm) + sm * hm
    return np.clip(np.rint(out), 0, 255).astype(np.uint8), hole > 0


def paste_bite(img_f, patch, al, xy0, dxy):
    X0, Y0 = xy0[0] + dxy[0], xy0[1] + dxy[1]
    h, w = al.shape
    tgt = img_f[Y0:Y0 + h, X0:X0 + w]
    img_f[Y0:Y0 + h, X0:X0 + w] = tgt * (1 - al[..., None]) + patch * al[..., None]


# ------------------------------------------------------------------ strokes
def curve_pts(pts, n=400):
    p = np.array(pts, float)
    if len(p) == 2:
        t = np.linspace(0, 1, n)
        return p[0] + (p[1] - p[0]) * t[:, None]
    f = PchipInterpolator(p[:, 0], p[:, 1]) if np.all(np.diff(p[:, 0]) > 0) else None
    if f is not None:
        xs = np.linspace(p[0, 0], p[-1, 0], n)
        return np.stack([xs, f(xs)], 1)
    # parametric by chord length
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    fx = PchipInterpolator(s, p[:, 0]); fy = PchipInterpolator(s, p[:, 1])
    ss = np.linspace(0, s[-1], n)
    return np.stack([fx(ss), fy(ss)], 1)


def stroke_alpha(shape_roi, samples, widths, ss=4):
    """Anti-aliased coverage of a variable-width stroke (round caps) in the ROI, supersampled ss x ss."""
    x0, y0, x1, y1 = shape_roi
    H, W = y1 - y0, x1 - x0
    o = (np.arange(ss) + 0.5) / ss - 0.5
    yy, xx = np.mgrid[0:H * ss, 0:W * ss].astype(np.float64)
    px = x0 + (xx // ss) + o[(xx % ss).astype(int)] + 0.5 - 0.5
    py = y0 + (yy // ss) + o[(yy % ss).astype(int)]
    # pixel centres at integer coords (image pixel (x, y) covers x-0.5..x+0.5)
    cov = np.zeros(px.shape, bool)
    bx0, bx1 = samples[:, 0].min() - 3, samples[:, 0].max() + 3
    by0, by1 = samples[:, 1].min() - 3, samples[:, 1].max() + 3
    sel = (px >= bx0) & (px <= bx1) & (py >= by0) & (py <= by1)
    P = np.stack([px[sel], py[sel]], 1)
    best = np.full(len(P), 1e9)
    for (sx, sy), w in zip(samples, widths):
        d = np.hypot(P[:, 0] - sx, P[:, 1] - sy) - w / 2
        best = np.minimum(best, d)
    c = np.zeros(px.shape); c[sel] = (best <= 0)
    return c.reshape(H, ss, W, ss).mean(axis=(1, 3))


def blend(img_f, roi, A, col, mode='over'):
    x0, y0, x1, y1 = roi
    sub = img_f[y0:y1, x0:x1]
    c = np.asarray(col, np.float32)
    a = A[..., None].astype(np.float32)
    if mode == 'over':
        sub[:] = sub * (1 - a) + c * a
    elif mode == 'darken':
        sub[:] = np.minimum(sub, sub * (1 - a) + c * a)
    elif mode == 'mult':
        sub[:] = sub * (1 - a + a * c / 255.0)
    return img_f


def hexc(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ------------------------------------------------------------------ option build
def line_stroke(img_f, g, xa, xb, w0, w1, col, a0, a1, dy=0.0, roi=ROI, fade_in=3.0):
    """Paint along the new lip line between xa and xb; width and alpha taper linearly from (w0, a0) at xa to
    (w1, a1) at xb; alpha ramps in over fade_in px from xa so it joins the warped stroke without a step."""
    xs = np.linspace(xa, xb, 300)
    pts = np.stack([xs, g.line(xs) + dy], 1)
    t = (xs - xa) / (xb - xa)
    wid = w0 + (w1 - w0) * t
    A = stroke_alpha(roi, pts, wid)
    # per-pixel alpha profile by x
    x0, y0, x1, y1 = roi
    X = np.arange(x0, x1)[None, :].astype(float)
    tt = np.clip((X - xa) / (xb - xa), 0, 1)
    prof = (a0 + (a1 - a0) * tt) * np.clip((X - xa + 0.5) / max(fade_in, 1e-3), 0, 1)
    blend(img_f, roi, A * prof, col, 'darken')
    return A * prof


def curve_stroke(img_f, pts, width, col, alpha, roi=ROI, mode='over', taper=0.35):
    c = curve_pts(pts, 300)
    n = len(c)
    t = np.linspace(0, 1, n)
    wid = width * np.minimum(1, np.minimum(t / taper, (1 - t) / taper) * 0.6 + 0.4) if taper else np.full(n, width)
    A = stroke_alpha(roi, c, wid)
    blend(img_f, roi, A * alpha, col, mode)
    return A * alpha


def dim_highlight(img_f, info, fill, k, rows=(0.5, 4.0), xr=None, roi=ROI):
    """Pull lower-lip pixels lighter than `fill` toward it by factor k (k=0.6 keeps 60% of the excess)."""
    x0, y0, x1, y1 = roi
    sub = img_f[y0:y1, x0:x1]
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(float)
    L1, D1 = info['L1'], info['D1']
    Lb = info['Lb1']
    band = (yy >= Lb + rows[0]) & (yy <= np.minimum(Lb + rows[1], D1 - 0.5))
    if xr is not None:
        band &= (xx >= xr[0]) & (xx <= xr[1])
    c = np.asarray(fill, np.float32)
    lum = sub @ np.array([0.299, 0.587, 0.114], np.float32)
    cl = float(c @ np.array([0.299, 0.587, 0.114]))
    sel = band & (lum > cl)
    w = sel.astype(np.float32)[..., None]
    sub[:] = sub * (1 - w) + (c + (sub - c) * k) * w


def band_alpha(ytop, ybot, xa, xb, roi=ROI, xfade=1.0):
    """Coverage of the band ytop(x) <= y <= ybot(x) for xa <= x <= xb (pixel-row overlap, soft x ends)."""
    x0, y0, x1, y1 = roi
    X = np.arange(x0, x1).astype(float)
    Y = np.arange(y0, y1).astype(float)[:, None]
    t = ytop(X)[None, :]; b = ybot(X)[None, :]
    cov = np.clip(np.minimum(Y + 0.5, b) - np.maximum(Y - 0.5, t), 0, 1)
    wx = np.clip((X - xa + 0.5) / xfade, 0, 1) * np.clip((xb - X + 0.5) / xfade, 0, 1)
    return cov * wx[None, :]


# ------------------------------------------------------------------ nose blush (M2 only)
NOSE_BOX = (786, 366, 900, 447)


def lower_nose_blush(a, frac=0.6, c=(842.0, 412.0), r=(24.0, 25.0), fall=18.0, sigma=3.5):
    """One smooth field: the blurred redness of freckle-free skin above plain skin is pulled down by `frac`,
    weighted by a soft ellipse on the nose. Freckles shift with the skin under them (no halos). The septum ring
    (with a 2 px margin) is left alone; white / grey pixels get a weight that fades with their saturation."""
    x0, y0, x1, y1 = NOSE_BOX
    f = a.astype(np.float32)
    sub = f[y0:y1, x0:x1]
    R, G, B = sub[..., 0], sub[..., 1], sub[..., 2]
    lum = 0.299 * R + 0.587 * G + 0.114 * B
    rg = R - G
    skin = (R > 150) & (rg > 8) & (lum > 120)
    spots = lum < cv2.GaussianBlur(lum, (0, 0), 3) - 6
    sense = skin & ~ndi.binary_dilation(spots, iterations=1)
    w = sense.astype(np.float32)
    num = cv2.GaussianBlur(sub * w[..., None], (0, 0), sigma)
    den = cv2.GaussianBlur(w, (0, 0), sigma)
    S = num / np.maximum(den, 1e-3)[..., None]
    plain = np.median(f[474:488, 828:856].reshape(-1, 3), axis=0)    # chin skin under the mouth, no flush
    off = S - plain[None, None, :]
    gate = np.clip((S[..., 0] - S[..., 1] - plain[0] + plain[1]) / 6.0, 0, 1)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    d = np.sqrt(((xx - c[0]) / r[0]) ** 2 + ((yy - c[1]) / r[1]) ** 2)
    rad = np.maximum(d - 1.0, 0) * min(r) / fall
    ell = np.where(d <= 1, 1.0, 0.5 + 0.5 * np.cos(np.pi * np.clip(rad, 0, 1)))
    # how much each pixel takes the shift: skin and freckles fully; white/grey (stud, ring) fade out
    sat = np.clip((rg - 6.0) / 12.0, 0, 1)
    ring = np.zeros(rg.shape, bool); ring[424 - y0:446 - y0, 822 - x0:862 - x0] = True
    ringpx = ring & ((lum < 150) | (np.abs(R - B) < 20))
    keep = ringpx
    wk = np.minimum(cv2.GaussianBlur((~keep).astype(np.float32), (0, 0), 0.5), (~keep).astype(np.float32))
    edge = np.minimum.reduce([xx - x0, x1 - 1 - xx, yy - y0, y1 - 1 - yy]).astype(np.float32)
    ramp = 0.5 - 0.5 * np.cos(np.pi * np.clip(edge / 10.0, 0, 1))      # 0 at the box edge, no seam
    W = frac * ell * gate * sat * wk * np.clip(den / 0.2, 0, 1) * ramp
    sub2 = sub - off * W[..., None]
    out = f.copy(); out[y0:y1, x0:x1] = sub2
    return np.clip(np.rint(out), 0, 255).astype(np.uint8), dict(plain=plain.tolist(), frac=frac, centre=c, radii=r, fall=fall)
