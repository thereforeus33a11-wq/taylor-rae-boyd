"""Round-1 painting helpers: supersampled tapered vector strokes, smooth skin / background fills."""
import sys
import numpy as np
from scipy import ndimage as ndi
from scipy.interpolate import splprep, splev
TOOLS = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools"
sys.path.insert(0, TOOLS)
import clean as cleanmod  # noqa: E402
from common import bg_fill  # noqa: E402

LUMA = np.array([0.2126, 0.7152, 0.0722])
INK = (14.0, 10.0, 10.0)


def smooth_path(pts, step=0.25, s=None, k=3):
    P = np.asarray(pts, float)
    if len(P) == 2:
        L = np.hypot(*(P[1] - P[0]))
        t = np.linspace(0, 1, max(2, int(L / step)))[:, None]
        return P[0] + (P[1] - P[0]) * t
    k = min(k, len(P) - 1)
    tck, u = splprep([P[:, 0], P[:, 1]], s=0 if s is None else s, k=k)
    L = np.sum(np.hypot(*np.diff(P, axis=0).T))
    uu = np.linspace(0, 1, max(4, int(L / step)))
    x, y = splev(uu, tck)
    return np.column_stack([x, y])


def stroke_cov(shape, pts, widths, ss=4, pad=4):
    """Coverage (0..1) of a stroke along a smooth path; widths: callable(s_frac)->width or array per path sample."""
    from scipy.spatial import cKDTree
    Z = smooth_path(pts)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Z, axis=0).T))])
    u = s / max(s[-1], 1e-6)
    w = widths(u) if callable(widths) else np.interp(u, np.linspace(0, 1, len(widths)), widths)
    H, W = shape[:2]
    x0 = int(max(0, np.floor(Z[:, 0].min() - w.max() - pad))); x1 = int(min(W, np.ceil(Z[:, 0].max() + w.max() + pad)))
    y0 = int(max(0, np.floor(Z[:, 1].min() - w.max() - pad))); y1 = int(min(H, np.ceil(Z[:, 1].max() + w.max() + pad)))
    gx = x0 - 0.5 + (np.arange((x1 - x0) * ss) + 0.5) / ss
    gy = y0 - 0.5 + (np.arange((y1 - y0) * ss) + 0.5) / ss
    GX, GY = np.meshgrid(gx, gy)
    G = np.column_stack([GX.ravel(), GY.ravel()])
    d, k = cKDTree(Z).query(G)
    inside = d <= 0.5 * w[k]
    cov = inside.reshape(y1 - y0, ss, x1 - x0, ss).mean((1, 3))
    out = np.zeros((H, W))
    out[y0:y1, x0:x1] = cov
    return out


def taper_profile(w_body, tip0=0.5, tip1=0.5, L0=0.25, L1=0.25, w_end=None):
    """Width profile: tip0 -> w_body over the first L0 of the length, w_body (-> w_end) ..., -> tip1 over the last L1."""
    def f(u):
        we = w_body if w_end is None else w_end
        base = w_body + (we - w_body) * u
        a = np.clip(u / max(L0, 1e-6), 0, 1) if L0 > 0 else np.ones_like(u)
        b = np.clip((1 - u) / max(L1, 1e-6), 0, 1) if L1 > 0 else np.ones_like(u)
        sa = a * a * (3 - 2 * a); sb = b * b * (3 - 2 * b)
        w = base.copy()
        w = np.where(u < L0, tip0 + (base - tip0) * sa, w)
        w = np.where(u > 1 - L1, tip1 + (base - tip1) * sb, w)
        return w
    return f


def composite(img, cov, color, protect=None):
    out = img.astype(np.float64).copy()
    c = np.asarray(color, float)
    if c.ndim == 1:
        c = c[None, None]
    out = out * (1 - cov[..., None]) + c * cov[..., None]
    if protect is not None:
        out[protect] = img[protect]
    return out


def fill_skin(img, mask, known=None, grain=True):
    """Membrane fill of mask from surrounding non-ink, non-mask pixels, plus transferred grain."""
    sub = img.astype(np.float64)
    L = sub @ LUMA
    if known is None:
        known = ~mask & (L > 70)
    filled = cleanmod.membrane_fill(sub, mask, known)
    out = sub.copy()
    if grain:
        clean_ = ~ndi.binary_dilation(mask, iterations=2) & known
        g = cleanmod.grain_transfer(sub, mask, clean_)
        out[mask] = np.clip(filled + g, 0, 255)[mask]
    else:
        out[mask] = filled[mask]
    return np.rint(out)


def fill_bg(img, mask, bgm, noise, seed=3):
    out = img.astype(np.float64).copy()
    ys, xs = np.nonzero(mask)
    out[ys, xs] = bg_fill(bgm, noise, ys, xs, seed=seed)
    return np.rint(out)
