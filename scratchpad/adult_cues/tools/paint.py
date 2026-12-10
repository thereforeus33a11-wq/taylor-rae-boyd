"""Pixel painting helpers: anti-aliased strokes rendered at 4x and box-downsampled,
soft light/shadow strokes, colour sampling, and redness (blush) reduction that keeps detail."""
import numpy as np, cv2
from scipy.spatial import cKDTree
import canon as C


def spline(pts, step=0.25):
    """Catmull-Rom through control points; returns dense (N,2) samples about `step` px apart."""
    P = np.asarray(pts, np.float64)
    if len(P) == 2:
        n = max(2, int(np.hypot(*(P[1] - P[0])) / step) + 1)
        t = np.linspace(0, 1, n)[:, None]
        return P[0] * (1 - t) + P[1] * t
    Pe = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(Pe) - 2):
        p0, p1, p2, p3 = Pe[i - 1], Pe[i], Pe[i + 1], Pe[i + 2]
        L = np.hypot(*(p2 - p1))
        n = max(2, int(L / step))
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        t2, t3 = t * t, t * t * t
        seg = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)
        out.append(seg)
    out.append(P[-1][None])
    return np.vstack(out)


def taper_profile(n, w, taper=(0.25, 0.25), wmin=0.35):
    """Width along a stroke: ramps from wmin*w at the ends to w over the taper fractions."""
    t = np.linspace(0, 1, n)
    r = np.ones(n)
    a, b = taper
    if a > 0:
        r = np.minimum(r, wmin + (1 - wmin) * np.clip(t / a, 0, 1))
    if b > 0:
        r = np.minimum(r, wmin + (1 - wmin) * np.clip((1 - t) / b, 0, 1))
    return w * r


def stroke_alpha(pts, width, taper=(0.25, 0.25), wmin=0.35, ss=4, shape=(C.H, C.W), widths=None):
    """Coverage (0..1) of a variable-width stroke through control points, rendered at ss x ss
    supersampling and box-downsampled. Returns (alpha_roi, (x0,y0,x1,y1))."""
    S = spline(pts)
    wv = taper_profile(len(S), width, taper, wmin) if widths is None else np.interp(
        np.linspace(0, 1, len(S)), np.linspace(0, 1, len(widths)), widths)
    rad = wv / 2.0
    pad = int(np.ceil(rad.max())) + 2
    x0 = max(0, int(np.floor(S[:, 0].min())) - pad); x1 = min(shape[1], int(np.ceil(S[:, 0].max())) + pad + 1)
    y0 = max(0, int(np.floor(S[:, 1].min())) - pad); y1 = min(shape[0], int(np.ceil(S[:, 1].max())) + pad + 1)
    # sub-pixel centres (pixel (i,j) covers [j, j+1) x [i, i+1) in continuous coords)
    sx = x0 + (np.arange((x1 - x0) * ss) + 0.5) / ss
    sy = y0 + (np.arange((y1 - y0) * ss) + 0.5) / ss
    gx, gy = np.meshgrid(sx, sy)
    q = np.stack([gx.ravel(), gy.ravel()], 1)
    tree = cKDTree(S + 0.5)          # control points are given in pixel-centre coordinates
    k = min(6, len(S))
    d, idx = tree.query(q, k=k)
    if k == 1:
        d, idx = d[:, None], idx[:, None]
    cov = np.clip(rad[idx] - d + 0.5 / ss, 0, 1 / ss) * ss   # 0..1 per subsample (edge AA at sub-res)
    cov = cov.max(1).reshape(len(sy), len(sx))
    a = cov.reshape(y1 - y0, ss, x1 - x0, ss).mean((1, 3))
    return a.astype(np.float32), (x0, y0, x1, y1)


def full(alpha_roi, roi, shape=(C.H, C.W)):
    A = np.zeros(shape, np.float32)
    x0, y0, x1, y1 = roi
    A[y0:y1, x0:x1] = np.maximum(A[y0:y1, x0:x1], alpha_roi)
    return A


def stroke(pts, width, **kw):
    a, roi = stroke_alpha(pts, width, **kw)
    return full(a, roi)


def soft(A, sigma):
    return cv2.GaussianBlur(A.astype(np.float32), (0, 0), sigma) if sigma else A


def toward(img, A, color, opacity):
    """Blend each pixel toward `color` by A*opacity (A full-size float map)."""
    a = np.clip(A * opacity, 0, 1)[..., None]
    out = img.astype(np.float32) * (1 - a) + np.asarray(color, np.float32) * a
    return np.clip(np.rint(out), 0, 255).astype(np.uint8)


def multiply(img, A, factor):
    """Darken: pixel * (1 - A*(1-factor)). factor 0.75 = 25% darker at full coverage."""
    m = 1 - np.clip(A, 0, 1) * (1 - factor)
    out = img.astype(np.float32) * m[..., None]
    return np.clip(np.rint(out), 0, 255).astype(np.uint8)


def tint_multiply(img, A, color, opacity):
    """Multiply blend with a colour (like a shadow layer in multiply mode)."""
    col = np.asarray(color, np.float32) / 255.0
    a = np.clip(A * opacity, 0, 1)[..., None]
    f = img.astype(np.float32)
    out = f * (1 - a) + f * col * a
    return np.clip(np.rint(out), 0, 255).astype(np.uint8)


def screen(img, A, color, opacity):
    col = np.asarray(color, np.float32)
    f = img.astype(np.float32)
    scr = 255 - (255 - f) * (255 - col) / 255.0
    a = np.clip(A * opacity, 0, 1)[..., None]
    out = f * (1 - a) + scr * a
    return np.clip(np.rint(out), 0, 255).astype(np.uint8)


def sample(img, pts, r=1, mask=None, stat='median'):
    vals = []
    for (x, y) in pts:
        x, y = int(round(x)), int(round(y))
        p = img[y - r:y + r + 1, x - r:x + r + 1].reshape(-1, 3)
        if mask is not None:
            mm = mask[y - r:y + r + 1, x - r:x + r + 1].ravel()
            p = p[mm] if mm.any() else p
        vals.append(p)
    v = np.concatenate(vals).astype(np.float32)
    return np.median(v, 0) if stat == 'median' else v.mean(0)


def masked_blur(img, mask, sigma, roi):
    """Normalised-convolution blur of img over mask within roi; returns float field for roi."""
    x0, y0, x1, y1 = roi
    pad = int(3 * sigma) + 2
    X0, Y0, X1, Y1 = max(0, x0 - pad), max(0, y0 - pad), min(C.W, x1 + pad), min(C.H, y1 + pad)
    f = img[Y0:Y1, X0:X1].astype(np.float32)
    m = mask[Y0:Y1, X0:X1].astype(np.float32)
    num = cv2.GaussianBlur(f * m[..., None], (0, 0), sigma)
    den = cv2.GaussianBlur(m, (0, 0), sigma)[..., None]
    fld = num / np.maximum(den, 1e-4)
    return fld[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0], den[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0, 0]


def reduce_redness(img, roi, apply_mask, sense_mask, base, frac, sigma=6, rg_lo=44, rg_hi=58):
    """Remove `frac` of the smooth (blurred) colour offset from `base` where the smoothed field is
    redder than the base (smoothed R-G ramps in from rg_lo to rg_hi). High-frequency detail
    (freckles, moles, lines) shifts with the skin, so it keeps its contrast."""
    x0, y0, x1, y1 = roi
    S, den = masked_blur(img, sense_mask, sigma, roi)
    rg = S[..., 0] - S[..., 1]
    gate = np.clip((rg - rg_lo) / float(rg_hi - rg_lo), 0, 1)
    gate = gate * gate * (3 - 2 * gate)
    gate *= np.clip(den / 0.2, 0, 1)
    off = (S - np.asarray(base, np.float32)) * gate[..., None]
    am = apply_mask[y0:y1, x0:x1].astype(np.float32)
    out = img.copy()
    sub = img[y0:y1, x0:x1].astype(np.float32) - frac * off * am[..., None]
    out[y0:y1, x0:x1] = np.clip(np.rint(sub), 0, 255).astype(np.uint8)
    return out, gate


# Warm multiply colours derived from the canon's own skin lines (line/skin ratio about 0.91/0.84/0.84):
LINE = (0.86, 0.70, 0.69)     # about 24% darker at full coverage, same warm hue as the canon lines
SHADOW = (0.80, 0.64, 0.62)   # for soft shadows (used at 0.2-0.5 opacity)


def warm_line(img, A, strength=1.0, col=LINE):
    """Darken with a warm line colour. strength 1 = full LINE colour at full coverage."""
    c = np.asarray(col, np.float32)
    a = np.clip(A * strength, 0, 1)[..., None]
    f = img.astype(np.float32)
    out = f * (1 - a + a * c)
    return np.clip(np.rint(out), 0, 255).astype(np.uint8)


def warm_shadow(img, A, opacity):
    return warm_line(img, A, opacity, SHADOW)
