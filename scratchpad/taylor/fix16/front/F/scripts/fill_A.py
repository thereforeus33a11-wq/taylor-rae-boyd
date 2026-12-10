"""Hole fills that only reuse surrounding original pixels.

dirfill: for each hole pixel, march both ways along a direction until known
pixels are met and interpolate between those two original pixels. The
direction is chosen per pixel among candidates near a preferred angle, as the
one whose two end colours agree best (so a hair strand line or an outline
that crosses the hole is carried straight through it). Good for hair.
"""
import numpy as np
from scipy import ndimage as ndi


def _sample(img, x, y):
    return np.stack([ndi.map_coordinates(img[..., c], [y, x], order=1, mode='nearest')
                     for c in range(img.shape[2])], -1)


def dirfill(img, hole, pref_deg=None, spread=60, step_deg=5, rmax=40, smooth=0):
    """pref_deg: preferred direction (deg, 0 = +x, 90 = +y) as a scalar or a
    function (x, y) -> deg; candidates are pref +- spread. None = all."""
    out = img.copy()
    H, W = hole.shape
    known = ~hole
    ys, xs = np.nonzero(hole)
    if len(ys) == 0:
        return out
    if pref_deg is None:
        cands = np.arange(0, 180, step_deg)
        base = np.zeros(len(ys))
    else:
        cands = np.arange(-spread, spread + 1e-6, step_deg)
        base = pref_deg(xs, ys) if callable(pref_deg) else np.full(len(ys), float(pref_deg))
    best_cost = np.full(len(ys), np.inf)
    best_col = np.zeros((len(ys), img.shape[2]))
    kn = known.astype(np.float32)
    for c in cands:
        ang = np.deg2rad(base + c)
        ux, uy = np.cos(ang), np.sin(ang)
        res = []
        for sgn in (1, -1):
            d = np.full(len(ys), np.nan)
            for r in np.arange(1, rmax + 1, 1.0):
                px = xs + sgn * ux * r
                py = ys + sgn * uy * r
                inside = (px >= 0) & (px < W - 1) & (py >= 0) & (py < H - 1)
                k = np.zeros(len(ys))
                k[inside] = ndi.map_coordinates(kn, [py[inside], px[inside]], order=0)
                hit = np.isnan(d) & (k > 0.5)
                d[hit] = r
                if not np.isnan(d).any():
                    break
            d = np.where(np.isnan(d), rmax, d)
            col = _sample(img, xs + sgn * ux * (d + 0.5), ys + sgn * uy * (d + 0.5))
            res.append((d, col))
        (d1, c1), (d2, c2) = res
        cost = np.abs(c1 - c2).sum(1) + 1.5 * (d1 + d2) + 0.15 * np.abs(c) * 3
        val = (c1 * d2[:, None] + c2 * d1[:, None]) / (d1 + d2)[:, None]
        better = cost < best_cost
        best_cost[better] = cost[better]
        best_col[better] = val[better]
    out[ys, xs] = best_col
    return out


def harmonic(img, hole, iters=300):
    out = img.copy()
    h = hole.astype(bool)
    if not h.any():
        return out
    ys, xs = np.nonzero(h)
    y0, y1 = max(ys.min() - 2, 0), min(ys.max() + 3, img.shape[0])
    x0, x1 = max(xs.min() - 2, 0), min(xs.max() + 3, img.shape[1])
    sub = out[y0:y1, x0:x1].copy()
    hh = h[y0:y1, x0:x1]
    import cv2
    w = (~hh).astype(np.float32)
    for c in range(sub.shape[2]):
        num = cv2.GaussianBlur(sub[..., c] * w, (0, 0), 3)
        den = cv2.GaussianBlur(w, (0, 0), 3)
        sub[..., c] = np.where(hh, num / np.maximum(den, 1e-4), sub[..., c])
    k = np.array([[0, .25, 0], [.25, 0, .25], [0, .25, 0]], np.float32)
    for _ in range(iters):
        for c in range(sub.shape[2]):
            f = cv2.filter2D(sub[..., c], -1, k, borderType=cv2.BORDER_REPLICATE)
            sub[..., c] = np.where(hh, f, sub[..., c])
    out[y0:y1, x0:x1] = sub
    return out


def laplace(img, hole, known):
    """Exact harmonic fill: solve the Laplace equation on `hole` with Dirichlet
    values from `known` neighbours; neighbours that are neither hole nor known
    are left out of the stencil (zero-flux). Smooth skin from surrounding skin."""
    import scipy.sparse as sp
    import scipy.sparse.linalg as spl
    out = img.copy()
    hole = hole.astype(bool)
    if not hole.any():
        return out
    H, W = hole.shape
    idx = -np.ones((H, W), np.int64)
    ys, xs = np.nonzero(hole)
    idx[ys, xs] = np.arange(len(ys))
    n = len(ys)
    rows, cols, vals = [], [], []
    rhs = np.zeros((n, img.shape[2]))
    diag = np.zeros(n)
    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        ny, nx = ys + dy, xs + dx
        ok = (ny >= 0) & (ny < H) & (nx >= 0) & (nx < W)
        ny_, nx_ = np.clip(ny, 0, H - 1), np.clip(nx, 0, W - 1)
        isu = ok & hole[ny_, nx_]
        isk = ok & ~hole[ny_, nx_] & known[ny_, nx_]
        diag += isu | isk
        r = np.nonzero(isu)[0]
        rows += r.tolist(); cols += idx[ny_[r], nx_[r]].tolist(); vals += [-1.0] * len(r)
        k = np.nonzero(isk)[0]
        rhs[k] += img[ny_[k], nx_[k]]
    diag = np.maximum(diag, 1e-6)
    A = sp.csr_matrix((vals + diag.tolist(), (rows + list(range(n)), cols + list(range(n)))), shape=(n, n))
    for c in range(img.shape[2]):
        out[ys, xs, c] = spl.spsolve(A, rhs[:, c])
    return out


def orientation_field(img, known, sigma1=2.0, sigma2=6.0):
    """Line orientation (deg, 0 = +x, 90 = +y) from the structure tensor of
    the known pixels, extended into unknown areas by normalised smoothing."""
    import cv2
    Y = img[..., 0] * 0.299 + img[..., 1] * 0.587 + img[..., 2] * 0.114
    gx = cv2.Sobel(Y, cv2.CV_64F, 1, 0, ksize=3)
    gy = cv2.Sobel(Y, cv2.CV_64F, 0, 1, ksize=3)
    w = known.astype(np.float64)
    out = []
    for comp in (gx * gx, gy * gy, gx * gy):
        num = cv2.GaussianBlur(comp * w, (0, 0), sigma1)
        den = cv2.GaussianBlur(w, (0, 0), sigma1)
        v1 = num / np.maximum(den, 1e-6)
        num2 = cv2.GaussianBlur(comp * w, (0, 0), sigma2)
        den2 = cv2.GaussianBlur(w, (0, 0), sigma2)
        v2 = num2 / np.maximum(den2, 1e-6)
        out.append(np.where(den > 0.3, v1, v2))
    jxx, jyy, jxy = out
    th_grad = 0.5 * np.arctan2(2 * jxy, jxx - jyy)
    return (np.rad2deg(th_grad) + 90.0) % 180.0
