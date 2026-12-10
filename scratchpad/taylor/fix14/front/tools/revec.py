"""vector re-ink: turn a soft/noisy ink-alpha map into crisp anti-aliased ink by smoothing the contours of the
non-ink regions at 4x (each region = one fill: background or skin), then area-averaging back to 1x.
Small light specks inside ink become ink; small ink specks inside a fill disappear."""
import numpy as np, cv2

SS = 4


def _smooth_closed(pts, sig):
    n = len(pts)
    if n < 5 or sig <= 0: return pts.astype(np.float64)
    r = int(3 * sig) + 1
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sig) ** 2); k /= k.sum()
    P = pts.astype(np.float64)
    out = np.empty_like(P)
    for d in range(2):
        v = np.concatenate([P[-r:, d], P[:, d], P[:r, d]]) if n > r else np.tile(P[:, d], 3)[n - r:2 * n + r]
        out[:, d] = np.convolve(v, k, 'valid')[:n]
    return out


def revec(A, cls, sig=1.0, min_region=3.0, min_hole=2.5, ss=SS, report=False):
    """A: ink alpha (H,W) 0..1. cls: (H,W) int class map for the fills (e.g. 0 = background, 1 = skin), used by
    majority vote per region. sig: contour smoothing in 1x px. min_region / min_hole: in 1x px^2.
    Returns (ink alpha (H,W), coverage per class [nc,(H,W)], info)."""
    H, W = A.shape
    U = cv2.resize(A.astype(np.float32), (W * ss, H * ss), interpolation=cv2.INTER_LINEAR)
    non = (U < 0.5)
    clsU = cv2.resize(cls.astype(np.uint8), (W * ss, H * ss), interpolation=cv2.INTER_NEAREST)
    nc = int(cls.max()) + 1
    cov = [np.zeros((H * ss, W * ss), np.uint8) for _ in range(nc)]
    info = []
    for c in range(nc):
        mk = (non & (clsU == c)).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(mk, connectivity=4)
        for i in range(1, n):
            x, y, w, h, area = st[i]
            if area < min_region * ss * ss: continue
            x0, y0, x1, y1 = max(x - 2, 0), max(y - 2, 0), min(x + w + 2, W * ss), min(y + h + 2, H * ss)
            m = (lab[y0:y1, x0:x1] == i).astype(np.uint8)
            cs, hier = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
            canvas = np.zeros_like(m)
            for j, ct in enumerate(cs):
                if hier[0][j][3] >= 0: continue
                sp = _smooth_closed(ct[:, 0, :].astype(np.float64), sig * ss)
                cv2.fillPoly(canvas, [np.round(sp * 16).astype(np.int32)], 1, lineType=cv2.LINE_8, shift=4)
            for j, ct in enumerate(cs):
                if hier[0][j][3] < 0 or cv2.contourArea(ct) < min_hole * ss * ss: continue
                hm = np.zeros_like(m); cv2.drawContours(hm, cs, j, 1, -1)
                hm &= (1 - m)
                hc, _ = cv2.findContours(hm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
                for h_ in hc:
                    if len(h_) < 3: continue
                    sp = _smooth_closed(h_[:, 0, :].astype(np.float64), sig * ss)
                    cv2.fillPoly(canvas, [np.round(sp * 16).astype(np.int32)], 0, lineType=cv2.LINE_8, shift=4)
            sub = cov[c][y0:y1, x0:x1]
            np.maximum(sub, canvas, out=sub)
    covs = [cv.astype(np.float32).reshape(H, ss, W, ss).mean((1, 3)) for cv in cov]
    tot = np.clip(sum(covs), 0, 1)
    # where two fills overlap after smoothing, normalise
    s = np.maximum(sum(covs), 1e-6)
    covs = [cv * np.where(s > 1, 1 / s, 1) for cv in covs]
    ink = 1 - np.clip(sum(covs), 0, 1)
    return ink, covs, info
