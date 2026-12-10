"""a2.py - shared helpers for candidate A run 2 (face17/A/run2).

All geometry is in full-image pixel coordinates (x right, y down, pixel centres at integers), the r1 (v15face)
frame. Rendering happens on the head crop CROP = (OX, OY, OX+CW, OY+CH) to keep it fast.
"""
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.abspath(os.path.join(HERE, '..'))
F17 = os.path.abspath(os.path.join(RUN, '..', '..'))
sys.path.insert(0, os.path.join(F17, 'tools'))
from f17lib import (V14, V15, load_rgb, save_rgb, luma, ink_coverage, polygon_coverage,  # noqa: E402,F401
                    stroke_coverage)

OX, OY, CW, CH = 560, 0, 482, 490
SH = (CH, CW)
AX = 799.5
EDGE_SIGMA = 0.35          # v14's ink edge (stroke.py calibration)
INK = np.array([6.0, 4.0, 4.0])
YY, XX = np.mgrid[0:CH, 0:CW].astype(np.float64)
YY += OY
XX += OX

# ---------------------------------------------------------------- palette (v14 / palette-transferred r1)
HAIR = np.array([238., 216., 180.])
HAIR_MID = np.array([214., 190., 158.])
HAIR_SH = np.array([183., 152., 123.])
HAIR_SH2 = np.array([160., 132., 110.])
HAIR_HL = np.array([252., 249., 241.])
SHEEN = np.array([247., 241., 228.])
STRAND = np.array([96., 74., 60.])
RIM_R = np.array([226., 249., 251.])
RIM_R2 = np.array([196., 214., 222.])
RIM_L = np.array([189., 198., 206.])
V_RED = np.array([203., 52., 49.])
V_RED_HL = np.array([222., 78., 70.])
V_SH = np.array([150., 31., 42.])
V_END = np.array([122., 30., 47.])
V_END_EDGE = np.array([176., 92., 104.])
V_END_R = np.array([140., 33., 47.])
SKIN_SH_MUL = np.array([0.84, 0.75, 0.70])
HAIR_SH_MUL = np.array([0.80, 0.74, 0.70])


def crop(a):
    return a[OY:OY + CH, OX:OX + CW]


def P(pts):
    return np.asarray(pts, float) - [OX, OY]


# ---------------------------------------------------------------- curves
def catmull(Pts, n_per=24, closed=False, alpha=0.5):
    Pts = np.asarray(Pts, float)
    if len(Pts) < 2:
        return Pts
    if closed:
        Q = np.vstack([Pts[-1], Pts, Pts[0], Pts[1]])
    else:
        Q = np.vstack([2 * Pts[0] - Pts[1], Pts, 2 * Pts[-1] - Pts[-2]])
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
        out.append(Pts[-1:])
    return np.vstack(out)


def resample(Pts, step=0.25):
    Pts = np.asarray(Pts, float)
    seg = np.linalg.norm(np.diff(Pts, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    if s[-1] <= 0:
        return Pts[:1], np.zeros(1)
    n = max(int(math.ceil(s[-1] / step)) + 1, 2)
    ss = np.linspace(0, s[-1], n)
    return np.stack([np.interp(ss, s, Pts[:, 0]), np.interp(ss, s, Pts[:, 1])], 1), ss


def normals(Pts):
    T = np.gradient(np.asarray(Pts, float), axis=0)
    T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    return np.stack([-T[:, 1], T[:, 0]], 1)


def profile(s, total, knots):
    t = np.asarray(s) / max(total, 1e-9)
    kt = np.array([k[0] for k in knots], float)
    kw = np.array([k[1] for k in knots], float)
    return np.interp(t, kt, kw)


def sub(C, t0, t1):
    """Sub-curve of a dense polyline between arc-length fractions t0..t1."""
    D, s = resample(C, 0.25)
    L = s[-1]
    sel = (s >= t0 * L) & (s <= t1 * L)
    return D[sel]


def offset(C, d):
    """Offset a dense polyline sideways by d (scalar or per-point) along its left normal (x right, y down: the
    normal (-ty, tx) points to the right of the travel direction)."""
    D = np.asarray(C, float)
    N = normals(D)
    d = np.broadcast_to(np.asarray(d, float), (len(D),))
    return D + N * d[:, None]


# ---------------------------------------------------------------- rendering on the crop
def fillc(poly, sigma=EDGE_SIGMA, ss=4):
    return polygon_coverage(P(poly), SH, ss=ss, edge_sigma=sigma)


def strokec(C, knots, sigma=EDGE_SIGMA, ss=4, step=0.1):
    """Variable-width stroke along polyline C (full coords) with width knots [(t, w)] over arc length."""
    D, s = resample(np.asarray(C, float), step)
    if len(D) < 2:
        return np.zeros(SH, np.float32)
    w = profile(s, s[-1], knots)
    cov, _ = stroke_coverage(D - [OX, OY], w, SH, ss=ss, edge_sigma=sigma)
    return cov


def over(img, col, a):
    a = np.clip(a, 0, 1)[..., None]
    return img * (1 - a) + np.asarray(col, float) * a


def mul(img, m, a):
    a = np.clip(a, 0, 1)[..., None]
    return img * (1 - a + a * np.asarray(m, float))


def lock_poly(spine, wk, n_per=16):
    """Polygon of a lock around a spine (control points) with width knots [(t, w)]. Returns poly, left, right."""
    C = catmull(spine, n_per=n_per)
    D, s = resample(C, 0.5)
    w = profile(s, s[-1], wk)
    N = normals(D)
    left = D + N * (w / 2)[:, None]
    right = D - N * (w / 2)[:, None]
    return np.vstack([left, right[::-1]]), left, right, D


def norm_fill(img, known, unknown, sigmas=(2, 4, 8, 16, 32)):
    """Fill unknown pixels from known ones by normalised Gaussian convolution, fine to coarse."""
    out = img.copy()
    todo = unknown.copy()
    for s in sigmas:
        k = known.astype(np.float32)
        num = np.stack([cv2.GaussianBlur((img[..., c] * k).astype(np.float32), (0, 0), s) for c in range(3)], -1)
        den = cv2.GaussianBlur(k, (0, 0), s)
        ok = todo & (den > 0.02)
        out[ok] = num[ok] / den[ok][:, None]
        todo &= ~ok
        if not todo.any():
            break
    return out


def poly_mask(poly, ss=1):
    m = np.zeros(SH, np.uint8)
    cv2.fillPoly(m, [np.rint(P(poly) * 4).astype(np.int32)], 1, lineType=cv2.LINE_8, shift=2)
    return m > 0


def save_crop_png(path, img, box=None, scale=1):
    a = np.clip(img, 0, 255).astype(np.uint8)
    if box is not None:
        x0, y0, x1, y1 = box
        a = a[y0 - OY:y1 - OY, x0 - OX:x1 - OX]
    im = Image.fromarray(a)
    if scale != 1:
        im = im.resize((im.width * scale, im.height * scale), Image.LANCZOS if scale < 1 else Image.NEAREST)
    im.save(path)
