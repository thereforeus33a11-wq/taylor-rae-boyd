"""Flatten the chest in the side views by a per-row horizontal liquify of the
front of the torso. Works in a 'front faces left' frame (his-right view is
mirrored in and out). Deterministic; touches only rows yA..yStop and columns
in front of x_lim(y)."""
import numpy as np, cv2, json, sys
from PIL import Image
from scipy.ndimage import gaussian_filter1d

BG = np.array([176, 175, 173], float)

def silhouette(a, y0, y1, x0, x1, thr=30):
    c = np.full(y1 - y0, np.nan)
    for i, y in enumerate(range(y0, y1)):
        d = np.abs(a[y, x0:x1] - BG).max(1)
        idx = np.nonzero(d > thr)[0]
        if len(idx): c[i] = x0 + idx[0]
    return c

def interp_poly(pts, ys):
    pts = np.array(pts, float)
    return np.interp(ys, pts[:, 0], pts[:, 1])

def run(cfg, a_in):
    """a_in: float image in front-faces-left frame. returns out, info"""
    H_, W_ = a_in.shape[:2]
    yA, xA = cfg['A']; yH, xH = cfg['H']
    y0, y1 = yA, cfg['y_stop']
    ys = np.arange(y0, y1)
    c = silhouette(a_in, y0, y1, cfg['scan_x0'], cfg['scan_x1'])
    cs = gaussian_filter1d(c, 2.0)
    mL = (xH - xA) / (yH - yA)           # dx/dy of L (negative: forward goes -x)
    L = xA + mL * (ys - yA)
    S, yp, ex = cfg['S'], cfg['yp'], cfg['exp']
    v = np.clip((ys - yp) / (yH - yp), 0, 1)
    sw = S * (1 - v ** ex)
    t = L - sw                            # target outline (ahead = smaller x)
    D = np.clip(t - cs, 0, None)
    # fade in at top, fade out at bottom
    fi0, fi1 = cfg['fade_in']; fo0, fo1 = cfg['fade_out']
    w = np.ones_like(D)
    w *= np.clip((ys - fi0) / (fi1 - fi0), 0, 1)
    w *= np.clip((fo1 - ys) / (fo1 - fo0), 0, 1)
    w = w * w * (3 - 2 * w)
    D = gaussian_filter1d(D * w, cfg.get('smooth', 3.0))
    xl = interp_poly(cfg['x_lim'], ys)
    mapx = np.tile(np.arange(W_, dtype=np.float32), (H_, 1))
    mapy = np.tile(np.arange(H_, dtype=np.float32)[:, None], (1, W_))
    for i, y in enumerate(ys):
        d = D[i]
        if d < 0.05: continue
        e = cs[i]
        Sx = xl[i] - e; O = Sx - d
        assert O > 5, (y, Sx, d)
        k = O / Sx
        x = np.arange(W_, dtype=np.float64)
        src = x.copy()
        front = x < e + d
        src[front] = x[front] - d
        band = (~front) & (x <= xl[i])
        r = (x[band] - (e + d)) / O
        g = k * r + (1 - k) * (3 * r * r - 2 * r ** 3)
        src[band] = e + Sx * g
        mapx[y] = src.astype(np.float32)
    out = cv2.remap(a_in.astype(np.float32), mapx, mapy, cv2.INTER_CUBIC,
                    borderMode=cv2.BORDER_REFLECT)
    out = np.clip(out, 0, 255)
    info = dict(ys=ys, c=c, cs=cs, L=L, t=t, D=D, xl=xl)
    return out, info

def flip(a): return a[:, ::-1].copy()
