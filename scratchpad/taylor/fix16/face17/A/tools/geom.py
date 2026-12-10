"""geom.py - vector helpers for the face17 candidate A build (crisp supersampled strokes and fills).

All coordinates are image pixels (x right, y down, pixel centres at integers), as in f17lib.
Rendering: polygons and variable-width strokes are rasterised at ss x ss sub-pixels, box-filtered, then given the
small Gaussian edge spread (EDGE_SIGMA) that matches v14's measured ink edge (stroke.py calibration, 10-90 % rise
1.42 / 1.58 px against v14 1.46 / 1.59).
"""
import math
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from f17lib import V14_INK, polygon_coverage, stroke_coverage  # noqa: E402

EDGE_SIGMA = 0.35
INK = np.array(V14_INK, float)
SS = 4


# ------------------------------------------------------------------ curves
def catmull(P, n_per=24, closed=False, alpha=0.5):
    """Centripetal Catmull-Rom through points P (k,2). Returns a dense polyline."""
    P = np.asarray(P, float)
    if len(P) < 2:
        return P
    if closed:
        Q = np.vstack([P[-1], P, P[0], P[1]])
    else:
        Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]

        def tj(ti, a, b):
            return ti + max(np.linalg.norm(b - a), 1e-6) ** alpha
        t0 = 0.0
        t1 = tj(t0, p0, p1)
        t2 = tj(t1, p1, p2)
        t3 = tj(t2, p2, p3)
        t = np.linspace(t1, t2, n_per, endpoint=False)[:, None]
        A1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1
        A2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
        A3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
        B1 = (t2 - t) / (t2 - t0) * A1 + (t - t0) / (t2 - t0) * A2
        B2 = (t3 - t) / (t3 - t1) * A2 + (t - t1) / (t3 - t1) * A3
        C = (t2 - t) / (t2 - t1) * B1 + (t - t1) / (t2 - t1) * B2
        out.append(C)
    if not closed:
        out.append(P[-1:])
    return np.vstack(out)


def resample(P, step=0.25):
    P = np.asarray(P, float)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    if s[-1] <= 0:
        return P[:1], np.zeros(1)
    n = max(int(math.ceil(s[-1] / step)) + 1, 2)
    ss = np.linspace(0, s[-1], n)
    return np.stack([np.interp(ss, s, P[:, 0]), np.interp(ss, s, P[:, 1])], 1), ss


def arclen(P):
    P = np.asarray(P, float)
    return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])


def normals(P):
    T = np.gradient(np.asarray(P, float), axis=0)
    T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    return np.stack([-T[:, 1], T[:, 0]], 1)


def profile(s, total, knots):
    """Width profile from knots [(t in 0..1, w), ...] interpolated (smoothstep) along arc length s / total."""
    t = np.asarray(s) / max(total, 1e-9)
    kt = np.array([k[0] for k in knots], float)
    kw = np.array([k[1] for k in knots], float)
    return np.interp(t, kt, kw)


# ------------------------------------------------------------------ shapes
def lock_polygon(spine, w_knots, offset_knots=None, step=0.5):
    """A hair lock as a polygon around a spine (dense polyline) with half-width profile w(t)/2, optionally
    offset sideways (offset_knots [(t, px)]). Returns (poly, left_edge, right_edge, spine_dense)."""
    C, s = resample(spine, step)
    L = s[-1]
    w = profile(s, L, w_knots)
    off = profile(s, L, offset_knots) if offset_knots else np.zeros_like(w)
    N = normals(C)
    left = C + N * (off + w / 2)[:, None]
    right = C + N * (off - w / 2)[:, None]
    poly = np.vstack([left, right[::-1]])
    return poly, left, right, C


def fill_cov(poly, shape, edge_sigma=EDGE_SIGMA, ss=SS):
    return polygon_coverage(poly, shape, ss=ss, edge_sigma=edge_sigma)


def stroke_cov(C, w, shape, edge_sigma=EDGE_SIGMA, ss=SS):
    C, s = resample(C, 0.1)
    w = np.asarray(w, float)
    if w.ndim == 0 or len(w) != len(C):
        # w given as knots or scalar
        pass
    cov, _ = stroke_coverage(C, w, shape, ss=ss, edge_sigma=edge_sigma)
    return cov


def stroke(C, knots, shape, edge_sigma=EDGE_SIGMA, ss=SS, step=0.1):
    """Variable-width stroke along polyline C with width knots [(t, w)] (t = 0..1 of arc length)."""
    D, s = resample(C, step)
    w = profile(s, s[-1], knots)
    cov, _ = stroke_coverage(D, w, shape, ss=ss, edge_sigma=edge_sigma)
    return cov


def over(img, col, a):
    """Composite colour col (3,) or (H,W,3) with alpha a (H,W) over img."""
    a = np.clip(a, 0, 1)[..., None]
    col = np.asarray(col, float)
    return img * (1 - a) + col * a


def crop_box(cov, pad=0):
    ys, xs = np.nonzero(cov > 1e-4)
    if len(ys) == 0:
        return None
    return xs.min() - pad, ys.min() - pad, xs.max() + 1 + pad, ys.max() + 1 + pad
