"""dr.py - drawing helpers for candidate B (v17face): splines, tapered strokes, filled shapes, compositing.

All coordinates are image pixels of the 1696x2528 front images (pixel centres at integers).
Strokes use f17lib.stroke_coverage (supersampled union of discs + Gaussian edge spread calibrated to v14's ink).
"""
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
F17 = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(F17, 'tools'))
from f17lib import (V14, V15, ALLOWED, load_rgb, save_rgb, luma, stroke_coverage, polygon_coverage,  # noqa
                    ink_coverage, rgb2lab, lab2rgb)

INK = np.array([6.0, 4.0, 4.0])
EDGE_SIGMA = 0.35
H, W = 2528, 1696


def catmull(P, n_per=None, step=0.5, closed=False):
    """Centripetal-ish Catmull-Rom through control points P (k,2) -> dense polyline (~step px apart)."""
    P = np.asarray(P, float)
    if closed:
        Q = np.vstack([P[-1], P, P[0], P[1]])
    else:
        Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
        seg = np.linalg.norm(p2 - p1)
        m = max(int(math.ceil(seg / step)), 2)
        t = np.linspace(0, 1, m, endpoint=False)[:, None]
        t2, t3 = t * t, t * t * t
        pts = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)
        out.append(pts)
    if not closed:
        out.append(P[-1][None])
    return np.vstack(out)


def arclen(C):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    return d


def resample(C, step=0.25):
    d = arclen(C)
    if d[-1] < 1e-6:
        return C.copy()
    s = np.arange(0, d[-1] + 1e-9, step)
    return np.stack([np.interp(s, d, C[:, 0]), np.interp(s, d, C[:, 1])], 1)


def taper_profile(C, wmax, t0=0.25, t1=0.25, wmin=0.35, shape=1.0, wmid=None):
    """Brush width along C: wmin at the ends rising to wmax over fractions t0 (start) and t1 (end) of the length.
    wmid: optional list of (fraction, width) knots replacing the flat middle."""
    d = arclen(C)
    L = max(d[-1], 1e-6)
    u = d / L
    w = np.full(len(C), float(wmax))
    if wmid is not None:
        fr = [k[0] for k in wmid]
        ww = [k[1] for k in wmid]
        w = np.interp(u, fr, ww)
    if t0 > 0:
        a = np.clip(u / t0, 0, 1) ** shape
        a = 0.5 - 0.5 * np.cos(np.pi * a)
        w = wmin + (w - wmin) * np.where(u < t0, a, 1)
    if t1 > 0:
        b = np.clip((1 - u) / t1, 0, 1) ** shape
        b = 0.5 - 0.5 * np.cos(np.pi * b)
        w = wmin + (w - wmin) * np.where(u > 1 - t1, b, 1)
    return w


def stroke_alpha(C, w, ss=4, sigma=EDGE_SIGMA):
    C = resample(np.asarray(C, float), 0.25)
    w = np.asarray(w, float)
    if np.ndim(w) == 0:
        w = np.full(len(C), float(w))
    elif len(w) != len(C):
        # w was given on the original sampling: interpolate by arc fraction
        w = np.interp(np.linspace(0, 1, len(C)), np.linspace(0, 1, len(w)), w)
    a, _ = stroke_coverage(C, w, (H, W), ss=ss, edge_sigma=sigma)
    return a


def poly_alpha(poly, ss=4, sigma=EDGE_SIGMA):
    return polygon_coverage(np.asarray(poly, float), (H, W), ss=ss, edge_sigma=sigma)


def over(img, alpha, color):
    """Composite a flat colour (3,) or a colour image (H,W,3) with alpha (H,W) over img (in place, returns img)."""
    a = np.clip(alpha, 0, 1)[..., None]
    col = np.asarray(color, float)
    img[:] = img * (1 - a) + col * a
    return img


def band_poly(C_top, C_bot):
    """Closed polygon from a top curve (left->right) and a bottom curve (left->right)."""
    return np.vstack([C_top, C_bot[::-1]])


def offset(C, d):
    """Offset a polyline by d px along its left normal (y down: left normal of (dx,dy) is (dy,-dx))."""
    C = np.asarray(C, float)
    t = np.gradient(C, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    n = np.stack([t[:, 1], -t[:, 0]], 1)
    return C + n * np.asarray(d, float).reshape(-1, 1)


def harmonic_fill(img, hole, iters=400, known=None):
    """Fill hole pixels (bool) by iterated 4-neighbour averaging from the surrounding known pixels (Laplace)."""
    out = img.copy()
    if not hole.any():
        return out
    ys, xs = np.nonzero(hole)
    y0, y1 = max(ys.min() - 3, 0), min(ys.max() + 4, img.shape[0])
    x0, x1 = max(xs.min() - 3, 0), min(xs.max() + 4, img.shape[1])
    sub = out[y0:y1, x0:x1].astype(np.float64)
    hm = hole[y0:y1, x0:x1]
    # init with a blurred-known estimate
    kn = (~hm).astype(np.float64) if known is None else (known[y0:y1, x0:x1] & ~hm).astype(np.float64)
    for c in range(sub.shape[2]):
        num = ndi.gaussian_filter(sub[..., c] * kn, 4)
        den = ndi.gaussian_filter(kn, 4)
        est = np.where(den > 1e-4, num / np.maximum(den, 1e-4), sub[..., c])
        sub[..., c] = np.where(hm, est, sub[..., c])
    k = np.array([[0, .25, 0], [.25, 0, .25], [0, .25, 0]])
    for _ in range(iters):
        for c in range(sub.shape[2]):
            sm = ndi.convolve(sub[..., c], k, mode='nearest')
            sub[..., c] = np.where(hm, sm, sub[..., c])
    out[y0:y1, x0:x1] = sub
    return out


def save_crop(path, img, box, scale=3):
    x0, y0, x1, y1 = box
    c = np.clip(np.rint(img[y0:y1, x0:x1]), 0, 255).astype(np.uint8)
    Image.fromarray(c).resize(((x1 - x0) * scale, (y1 - y0) * scale), Image.LANCZOS if scale < 2 else Image.NEAREST).save(path)


def fill_from(img, hole, known, iters=600, pad=6):
    """Laplace fill of `hole` using only `known` pixels as boundary (others are ignored, not averaged in)."""
    out = img.copy()
    if not hole.any():
        return out
    ys, xs = np.nonzero(hole)
    y0, y1 = max(ys.min() - pad, 0), min(ys.max() + pad + 1, img.shape[0])
    x0, x1 = max(xs.min() - pad, 0), min(xs.max() + pad + 1, img.shape[1])
    sub = out[y0:y1, x0:x1].astype(np.float64)
    hm = hole[y0:y1, x0:x1]
    kn = known[y0:y1, x0:x1] & ~hm
    valid = (hm | kn).astype(np.float64)
    k4 = np.array([[0, 1.0, 0], [1.0, 0, 1.0], [0, 1.0, 0]])
    # init: normalised gaussian of the known pixels
    for c in range(sub.shape[2]):
        num = ndi.gaussian_filter(sub[..., c] * kn, 3)
        den = ndi.gaussian_filter(kn.astype(np.float64), 3)
        est = np.where(den > 1e-5, num / np.maximum(den, 1e-5), np.nan)
        if np.isnan(est[hm]).any():
            num = ndi.gaussian_filter(sub[..., c] * kn, 10)
            den = ndi.gaussian_filter(kn.astype(np.float64), 10)
            est2 = num / np.maximum(den, 1e-6)
            est = np.where(np.isnan(est), est2, est)
        sub[..., c] = np.where(hm, est, sub[..., c])
    den = ndi.convolve(valid, k4, mode='constant')
    for _ in range(iters):
        for c in range(sub.shape[2]):
            num = ndi.convolve(sub[..., c] * valid, k4, mode='constant')
            sm = np.where(den > 0, num / np.maximum(den, 1e-9), sub[..., c])
            sub[..., c] = np.where(hm, sm, sub[..., c])
    out[y0:y1, x0:x1] = sub
    return out
