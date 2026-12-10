"""septum_fill.py: the skin under the septum ring, drawn as his own nose: the pink underside of the nose (the redder
area the ring hangs from, still visible above the ring and inside it) is completed as one rounded shape (convex hull of
its visible pixels from 6 px above the ring down to the ring's lowest row, opened with a 4 px disc), filled with a
quadratic colour fit on its own pixels, with a soft edge (Gaussian, sigma 1.2) into the skin around it, which is a
quadratic fit on the skin next to the ring (both fits drop their worst 20 % and fit again). Pixels of the ring's edge
just outside the domain (within 3 px: luma under 150, or 12+ levels off their 5x5 median) join the domain.

shape(img, D) -> (w, D2, stats): the nose weight map (1 = nose, 0 = skin) and the grown domain, from one picture
fill(img, D, w, exclude) -> (rgb, field, stats): D filled with w * nose fit + (1 - w) * skin fit, the fits taken on this
picture's own pixels (not those in `exclude`); `field` is that fit over the whole window"""
import numpy as np, cv2

K = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def qfit(img, m, H, W, drop=0.2):
    ys, xs = np.nonzero(m)
    A = np.stack([np.ones_like(xs), xs, ys, xs * xs, xs * ys, ys * ys], 1).astype(np.float64)
    yy, xx = np.mgrid[0:H, 0:W]
    G = np.stack([np.ones_like(xx), xx, yy, xx * xx, xx * yy, yy * yy], -1).astype(np.float64)
    out = np.zeros((H, W, 3))
    keep = np.ones(len(ys), bool)
    for it in range(2):
        res = np.zeros(len(ys))
        coefs = []
        for c in range(3):
            coef, *_ = np.linalg.lstsq(A[keep], img[ys[keep], xs[keep], c], rcond=None)
            coefs.append(coef)
            res += np.abs(A @ coef - img[ys, xs, c])
        if it == 0:
            keep = res <= np.quantile(res, 1 - drop)
    for c in range(3):
        out[..., c] = G @ coefs[c]
        lo, hi = np.percentile(img[ys[keep], xs[keep], c], [2, 98])
        out[..., c] = np.clip(out[..., c], lo, hi)
    return out


def grow(img, D):
    lum = img.mean(2)
    med = cv2.medianBlur(np.clip(img, 0, 255).astype(np.uint8), 5).mean(2)
    return D | ((cv2.dilate(D.astype(np.uint8), K(3)) > 0) & ((lum < 150) | (np.abs(lum - med) > 12)))


def shape(img, D, red_thr=60, near=8, sigma=1.2, round_r=4):
    H, W = D.shape
    D = grow(img, D)
    ring = (cv2.dilate(D.astype(np.uint8), K(near)) > 0) & ~D
    red = img[..., 0] - img[..., 2]
    ys, xs = np.nonzero(D)
    top, bot = ys.min(), ys.max()
    rows = np.zeros_like(D); rows[max(0, top - 6):bot + 1] = True
    nose = ring & (red > red_thr) & rows
    n, lab = cv2.connectedComponents(nose.astype(np.uint8), connectivity=8)
    touch = set(np.unique(lab[(cv2.dilate(D.astype(np.uint8), K(1)) > 0) & (lab > 0)]))
    keep = np.isin(lab, list(touch)) & (lab > 0)
    hull = np.zeros((H, W), np.uint8)
    pts = np.stack(np.nonzero(keep)[::-1], 1).astype(np.int32)
    if len(pts) >= 3:
        cv2.fillConvexPoly(hull, cv2.convexHull(pts), 1)
        hull = cv2.morphologyEx(hull, cv2.MORPH_OPEN, K(round_r))   # a rounded end, not a point
        hull = np.where(D, hull, keep | (hull > 0)).astype(np.uint8)
    w = cv2.GaussianBlur(hull.astype(np.float64), (0, 0), sigma)
    return w, D, dict(nose_px=int(keep.sum()), hull_px=int(hull.sum()))


def fill(img, D, w, near=8, exclude=None):
    H, W = D.shape
    ring = (cv2.dilate(D.astype(np.uint8), K(near)) > 0) & ~D
    if exclude is not None:
        ring &= ~exclude
    nose_px = ring & (w > 0.5)
    skin_px = ring & (w < 0.05)
    sf = qfit(img, skin_px, H, W)
    nf = qfit(img, nose_px, H, W) if nose_px.sum() >= 12 else sf
    new = w[..., None] * nf + (1 - w[..., None]) * sf
    out = img.copy()
    out[D] = np.clip(new[D], 0, 255)
    return out, new, dict(nose_fit_px=int(nose_px.sum()), skin_fit_px=int(skin_px.sum()))
