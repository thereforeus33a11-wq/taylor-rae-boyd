"""paint_back.py: small vector paint helpers for junction repairs on the back view (supersampled, anti-aliased).

stroke(img, pts, widths, color)       centred tapered ink stroke through control points (cubic spline)
ribbon(img, pts, d0, d1, color, side) one-sided strip between signed offsets d0..d1 (px) from the curve (band)
fill_hole(img, hole, known=None)      membrane fill + grain from the surrounding pixels (skin / hair repairs)
bg_hole(img, hole, bgm, noise)        background model fill
All functions return a new float32 image; nothing outside the painted coverage changes.
"""
import os
import sys

import numpy as np
from scipy import ndimage as ndi
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree

TOOLS = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools"
sys.path.insert(0, TOOLS)
import clean as cleanmod  # noqa: E402
from common import bg_fill, luma, poly_mask, parse_points  # noqa: E402


def dense_curve(pts, step=0.2, closed=False):
    P = np.asarray(pts, float)
    if len(P) == 2:
        L = np.hypot(*(P[1] - P[0]))
        n = max(2, int(L / step) + 1)
        t = np.linspace(0, 1, n)[:, None]
        return P[0] * (1 - t) + P[1] * t, np.linspace(0, 1, n)
    d = np.hypot(*np.diff(P, axis=0).T)
    s = np.concatenate([[0], np.cumsum(d)])
    cs = CubicSpline(s, P, bc_type="natural")
    sd = np.arange(0, s[-1] + 1e-9, step)
    Z = cs(sd)
    # parameter u in 0..len(pts)-1 (control point index, fractional) for width interpolation
    u = np.interp(sd, s, np.arange(len(P)))
    return Z, u


def _frame(Z):
    d = np.gradient(Z, axis=0)
    t = d / np.maximum(np.hypot(d[:, 0], d[:, 1])[:, None], 1e-9)
    n = np.column_stack([-t[:, 1], t[:, 0]])
    return t, n


def _coverage(shape, Z, lo, hi, ss=4, roi_pad=8, cap=False):
    """Fraction of each pixel whose supersamples lie at signed normal offset in [lo, hi] of the nearest sample."""
    H, W = shape[:2]
    reach = float(max(np.abs(lo).max(), np.abs(hi).max())) + roi_pad
    x0 = int(max(0, np.floor(Z[:, 0].min() - reach)))
    y0 = int(max(0, np.floor(Z[:, 1].min() - reach)))
    x1 = int(min(W, np.ceil(Z[:, 0].max() + reach) + 1))
    y1 = int(min(H, np.ceil(Z[:, 1].max() + reach) + 1))
    rw, rh = x1 - x0, y1 - y0
    gx = x0 - 0.5 + (np.arange(rw * ss) + 0.5) / ss
    gy = y0 - 0.5 + (np.arange(rh * ss) + 0.5) / ss
    GX, GY = np.meshgrid(gx, gy)
    G = np.column_stack([GX.ravel(), GY.ravel()])
    t, n = _frame(Z)
    dist, k = cKDTree(Z).query(G, distance_upper_bound=reach + 2)
    far = ~np.isfinite(dist)
    k = np.where(far, 0, k)
    rel = G - Z[k]
    d = (rel * n[k]).sum(1)
    lat = (rel * t[k]).sum(1)
    inside = ~far & (d >= lo[k]) & (d < hi[k])
    end = (k == 0) | (k == len(Z) - 1)
    if cap:
        r = 0.5 * (hi[k] - lo[k])
        mid = 0.5 * (hi[k] + lo[k])
        capin = end & (np.hypot(d - mid, lat) <= r)
        inside = (inside & (~end | (np.abs(lat) < 0.15))) | capin
    else:
        inside &= ~end | (np.abs(lat) < 0.15)
    cov = inside.reshape(rh * ss, rw * ss).reshape(rh, ss, rw, ss).mean((1, 3))
    return cov, (x0, y0, x1, y1)


def _composite(img, cov, roi, color):
    x0, y0, x1, y1 = roi
    out = img.astype(np.float32).copy()
    sub = out[y0:y1, x0:x1]
    col = np.asarray(color, np.float32)
    if col.ndim == 1:
        col = np.broadcast_to(col, sub.shape)
    a = cov[..., None].astype(np.float32)
    sub[:] = sub * (1 - a) + col * a
    out[y0:y1, x0:x1] = sub
    return out


def width_profile(u, widths):
    w = np.asarray(widths, float)
    if w.ndim == 0:
        return np.full(len(u), float(w))
    return np.interp(u, np.linspace(0, max(u.max(), 1e-9), len(w)), w)


def stroke(img, pts, widths, color, ss=4, cap=False, offset=0.0):
    """Centred stroke; widths: scalar, or a list sampled evenly along the stroke (first .. last)."""
    Z, u = dense_curve(pts)
    w = width_profile(u, widths)
    lo, hi = offset - w / 2, offset + w / 2
    cov, roi = _coverage(img.shape, Z, lo, hi, ss, cap=cap)
    return _composite(img, cov, roi, color), cov, roi


def ribbon(img, pts, d0, d1, color, ss=4):
    """Strip at signed offsets d0..d1 along the LEFT normal (n = (-ty, tx)); d0/d1 scalars or lists along the curve."""
    Z, u = dense_curve(pts)
    lo = width_profile(u, d0)
    hi = width_profile(u, d1)
    cov, roi = _coverage(img.shape, Z, np.minimum(lo, hi), np.maximum(lo, hi), ss)
    return _composite(img, cov, roi, color), cov, roi


def fill_hole(img, hole, known=None, grain=True):
    img = img.astype(np.float64)
    if known is None:
        known = ~hole
    out = cleanmod.membrane_fill(img, hole, known & ~hole)
    if grain:
        cl = ~ndi.binary_dilation(hole, iterations=2) & known
        try:
            g = cleanmod.grain_transfer(img, hole, cl)
            out = out + np.where(hole[..., None], g, 0)
        except Exception:  # noqa: BLE001
            pass
    res = img.copy()
    res[hole] = out[hole]
    return np.clip(res, 0, 255).astype(np.float32)


def bg_hole(img, hole, bgm, noise, seed=5):
    out = img.astype(np.float32).copy()
    ys, xs = np.nonzero(hole)
    out[ys, xs] = bg_fill(bgm, noise, ys, xs, seed=seed)
    return out


def pmask(shape, poly):
    return poly_mask(shape, parse_points(poly) if isinstance(poly, str) else np.asarray(poly, float))
