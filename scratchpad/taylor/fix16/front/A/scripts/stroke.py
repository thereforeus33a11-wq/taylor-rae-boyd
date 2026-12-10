"""Fitted strokes matched to an original stroke profile.

A curve is a dense polyline of the skin-side edge of an outline. For every
pixel near it we get the signed distance d (positive = face side) and the arc
position s. A profile P(d) (RGB) is measured from original pixels next to a
visible part of the same outline, then swept along the new curve. Because d
is continuous, the result is anti-aliased the same way as the original.
"""
import numpy as np


def hermite(p0, p1, m0, m1, n=200):
    """Cubic Hermite x(y) between p0 and p1 (points [x, y], y increasing),
    with end slopes m0, m1 = dx/dy. Returns dense [[x, y], ...]."""
    y0, y1 = p0[1], p1[1]
    h = y1 - y0
    t = np.linspace(0, 1, n)
    h00 = 2 * t**3 - 3 * t**2 + 1
    h10 = t**3 - 2 * t**2 + t
    h01 = -2 * t**3 + 3 * t**2
    h11 = t**3 - t**2
    x = h00 * p0[0] + h10 * h * m0 + h01 * p1[0] + h11 * h * m1
    y = y0 + t * h
    return np.stack([x, y], 1)


def densify(pts, step=0.25):
    pts = np.asarray(pts, float)
    out = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        L = np.linalg.norm(b - a)
        k = max(int(np.ceil(L / step)), 1)
        for i in range(1, k + 1):
            out.append(a + (b - a) * i / k)
    return np.array(out)


def field(curve, box, face_sign=+1):
    """Signed distance d and arc length s for pixels in box (x0, y0, x1, y1).
    Normal = (t_y, -t_x) * face_sign; positive d is on that side."""
    c = densify(curve, 0.2)
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    nrm = np.stack([t[:, 1], -t[:, 0]], 1) * face_sign
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    x0, y0, x1, y1 = box
    yy, xx = np.mgrid[y0:y1, x0:x1]
    P = np.stack([xx.ravel() + 0.0, yy.ravel() + 0.0], 1)
    # nearest curve point (brute force in chunks)
    best = np.full(len(P), 1e9)
    idx = np.zeros(len(P), int)
    for i in range(0, len(c), 400):
        cc = c[i:i + 400]
        d2 = ((P[:, None, :] - cc[None]) ** 2).sum(-1)
        j = d2.argmin(1)
        v = d2[np.arange(len(P)), j]
        better = v < best
        best[better] = v[better]
        idx[better] = j[better] + i
    d = ((P - c[idx]) * nrm[idx]).sum(1)
    s = seg[idx]
    # beyond the curve ends the nearest point is an end point: mark it
    end = (idx == 0) | (idx == len(c) - 1)
    H, W = y1 - y0, x1 - x0
    return d.reshape(H, W), s.reshape(H, W), end.reshape(H, W), seg[-1]


def measure_profile(img, curve, box, face_sign=+1, dmin=-6, dmax=6, bin_w=0.25, mask=None):
    """Average colour as a function of signed distance d, from original pixels
    in box near the curve. Returns (centres, rgb[n, 3])."""
    d, s, end, L = field(curve, box, face_sign)
    x0, y0, x1, y1 = box
    sub = img[y0:y1, x0:x1]
    ok = ~end & (d >= dmin) & (d <= dmax)
    if mask is not None:
        ok &= mask[y0:y1, x0:x1]
    bins = np.arange(dmin, dmax + bin_w, bin_w)
    cen = (bins[:-1] + bins[1:]) / 2
    k = np.digitize(d[ok], bins) - 1
    col = sub[ok]
    prof = np.zeros((len(cen), 3))
    good = np.zeros(len(cen), bool)
    for i in range(len(cen)):
        sel = k == i
        if sel.sum() >= 2:
            # per-bin median of luma picks a real pixel colour; outliers from
            # stair-stepped (aliased) lines do not leak into the profile
            Yc = col[sel] @ np.array([0.299, 0.587, 0.114])
            j = np.argsort(Yc)[len(Yc) // 2]
            lo = max(0, len(Yc) // 2 - 1)
            hi = min(len(Yc), len(Yc) // 2 + 2)
            idx = np.argsort(Yc)[lo:hi]
            prof[i] = col[sel][idx].mean(0)
            good[i] = True
    for c in range(3):
        prof[:, c] = np.interp(cen, cen[good], prof[good, c])
    return cen, prof


def render(img, curve, box, cen, prof, face_sign=+1, dlo=-5.0, dhi=5.0, soft=1.5,
           end_fade=0.0, extra_alpha=None):
    """Sweep profile along curve inside box. Blends to the existing image at
    |d| beyond dlo/dhi over `soft` px, and over `end_fade` px of arc at both
    ends. Returns new image and the alpha used."""
    d, s, end, L = field(curve, box, face_sign)
    x0, y0, x1, y1 = box
    col = np.stack([np.interp(d, cen, prof[:, c]) for c in range(3)], -1)
    a = np.clip(np.minimum((d - dlo) / soft + 1, (dhi - d) / soft + 1), 0, 1)
    a[end] = 0
    if end_fade > 0:
        a *= np.clip(np.minimum(s, L - s) / end_fade, 0, 1)
    if extra_alpha is not None:
        a *= extra_alpha[y0:y1, x0:x1]
    out = img.copy()
    sub = out[y0:y1, x0:x1]
    out[y0:y1, x0:x1] = sub * (1 - a[..., None]) + col * a[..., None]
    A = np.zeros(img.shape[:2], np.float32)
    A[y0:y1, x0:x1] = a
    return out, A
