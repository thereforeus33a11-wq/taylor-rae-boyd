import numpy as np, cv2

def nc_fill(img, mask, valid=None, scales=(1.5, 3, 5, 8, 12, 18, 26)):
    """fill img[mask] from surrounding valid pixels by multiscale normalized convolution (smallest scale that has support)."""
    out = img.copy().astype(np.float32)
    v = (~mask) if valid is None else (valid & ~mask)
    v = v.astype(np.float32)
    filled = ~mask.copy()
    for s in scales:
        num = cv2.GaussianBlur(out * v[..., None], (0, 0), s)
        den = cv2.GaussianBlur(v, (0, 0), s)
        est = num / np.maximum(den, 1e-6)[..., None]
        take = (~filled) & (den > 0.15)
        out[take] = est[take]; filled |= take
    return out

def line_mask(img, box, drop=14, sigma=4, maxL=200):
    """pixels in box that are darker than their local smooth background by > drop (thin dark strokes)."""
    x0, y0, x1, y1 = box
    L = img[..., :3].mean(2)
    sub = L[y0:y1, x0:x1].astype(np.float32)
    bg = cv2.medianBlur(np.clip(sub, 0, 255).astype(np.uint8), 2 * int(sigma * 1.5) + 1).astype(np.float32)
    m = np.zeros(L.shape, bool)
    m[y0:y1, x0:x1] = (sub < bg - drop) & (sub < maxL)
    return m

def erase(img, mask, grow=1, valid=None, feather=0.8):
    m = cv2.dilate(mask.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * grow + 1, 2 * grow + 1))).astype(bool) if grow else mask
    f = nc_fill(img, m, valid)
    a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), feather)[..., None] if feather else m[..., None].astype(np.float32)
    a = np.maximum(a, m[..., None])
    return img * (1 - a) + f * a

def catmull(pts, n=40):
    P = np.array(pts, float)
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-2])
    return np.array(out)

def stroke(img, pts, wmax, color, taper=(0.35, 0.35), wmin=0.3, opacity=1.0, profile=None):
    """tapered brush stroke along Catmull-Rom spline through pts. taper: fraction of length over which each end tapers."""
    C = catmull(pts)
    seg = np.diff(C, axis=0); sl = np.hypot(seg[:, 0], seg[:, 1]); cum = np.concatenate([[0], np.cumsum(sl)]); Ltot = cum[-1]
    t = cum / Ltot
    if profile is None:
        a, b = taper
        w = np.ones_like(t)
        if a > 0: w = np.minimum(w, np.clip(t / a, 0, 1) ** 0.8)
        if b > 0: w = np.minimum(w, np.clip((1 - t) / b, 0, 1) ** 0.8)
        w = wmin + (wmax - wmin) * w
    else:
        w = profile(t) * wmax
    x0 = int(np.floor(C[:, 0].min() - wmax - 2)); x1 = int(np.ceil(C[:, 0].max() + wmax + 3))
    y0 = int(np.floor(C[:, 1].min() - wmax - 2)); y1 = int(np.ceil(C[:, 1].max() + wmax + 3))
    ss = 4
    xs = (np.arange((x1 - x0) * ss) + 0.5) / ss + x0; ys = (np.arange((y1 - y0) * ss) + 0.5) / ss + y0
    X, Y = np.meshgrid(xs, ys)
    cov = np.zeros(X.shape, np.float32)
    for i in range(len(C) - 1):
        p, q = C[i], C[i + 1]; d = q - p; L2 = max(d @ d, 1e-9)
        u = np.clip(((X - p[0]) * d[0] + (Y - p[1]) * d[1]) / L2, 0, 1)
        px = p[0] + u * d[0]; py = p[1] + u * d[1]
        dist = np.hypot(X - px, Y - py)
        ww = w[i] + (w[i + 1] - w[i]) * u
        cov = np.maximum(cov, (dist <= ww / 2).astype(np.float32))
    a = cov.reshape(y1 - y0, ss, x1 - x0, ss).mean((1, 3)) * opacity
    out = img.copy()
    H, W = img.shape[:2]
    yy0, xx0 = max(y0, 0), max(x0, 0); yy1, xx1 = min(y1, H), min(x1, W)
    a = a[yy0 - y0:yy1 - y0, xx0 - x0:xx1 - x0][..., None]
    out[yy0:yy1, xx0:xx1] = out[yy0:yy1, xx0:xx1] * (1 - a) + np.array(color, np.float32) * a
    return out
