#!/usr/bin/env python3
"""draw.py - small vector drawing kit for the face17 B build (crisp AA fills and tapered brush strokes in v14's ink).
All coverage is supersampled (ss 4) with the calibrated edge sigma 0.35 (stroke.py), so new ink measures like v14's.
"""
import os, sys
import numpy as np
from scipy.interpolate import splprep, splev
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from f17lib import stroke_coverage, polygon_coverage, V14_INK

SIG = 0.35
INK = np.array(V14_INK, float)


def spline(pts, n=None, closed=False, s=0.0, step=0.25):
    """Smooth interpolating curve through control points (cubic B-spline, s=0 interpolates)."""
    P = np.asarray(pts, float)
    if closed:
        P = np.vstack([P, P[:1]])
    k = min(3, len(P) - 1)
    tck, u = splprep([P[:, 0], P[:, 1]], s=s, k=k, per=1 if closed else 0)
    L = np.sum(np.linalg.norm(np.diff(P, axis=0), axis=1))
    n = n or max(int(L / step), 8)
    x, y = splev(np.linspace(0, 1, n), tck)
    return np.stack([x, y], 1)


def arclen(C):
    return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])


def taper_w(C, wmax, t0=6.0, t1=6.0, wmin=0.5, prof=None):
    """Width profile: wmax in the middle, linear (eased) tapers of t0 px at the start and t1 px at the end."""
    s = arclen(C)
    L = s[-1]
    w = np.full(len(C), float(wmax))
    if prof is not None:   # prof: list of (frac, width) control points
        f = np.array([p[0] for p in prof]); v = np.array([p[1] for p in prof])
        w = np.interp(s / max(L, 1e-6), f, v)
    if t0 > 0:
        a = np.clip(s / t0, 0, 1); a = np.sin(a * np.pi / 2)
        w = wmin + (w - wmin) * a if t0 > 0 else w
    if t1 > 0:
        b = np.clip((L - s) / t1, 0, 1); b = np.sin(b * np.pi / 2)
        w = wmin + (w - wmin) * b
    return w


def stroke(shape, C, w, ss=4):
    cov, _ = stroke_coverage(C, w, shape, ss=ss, edge_sigma=SIG)
    return cov


def fill(shape, poly, ss=4, sigma=SIG):
    return polygon_coverage(poly, shape, ss=ss, edge_sigma=sigma)


def comp(img, cov, col):
    """Paint colour col (rgb or HxWx3) over img with coverage cov."""
    a = np.clip(cov, 0, 1)[..., None]
    col = np.asarray(col, float)
    return img * (1 - a) + col * a


def mult(img, cov, m):
    """Multiply img by m (rgb or HxWx3) with coverage cov."""
    a = np.clip(cov, 0, 1)[..., None]
    return img * (1 - a) + img * np.asarray(m, float) * a
