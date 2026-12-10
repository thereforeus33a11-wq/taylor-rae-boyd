#!/usr/bin/env python3
"""s3c_brows.py - thin brows on r1's own brow path (DECISIONS V3) with the notch in her LEFT (image-right) brow (V2).
1. r1's thick brows are erased (label 8, dilated 2): each hole pixel takes the class (hair or skin) of the nearest
   labelled pixel, each class filled harmonically from its own boundary; the three lines the old brows covered (lock
   edge L009 -> L017, bang edges L013 -> L018 and L011 -> L019) are bridged across the hole with crisp strokes.
2. New brows: one symmetric centreline that hugs the top half of r1's brows (so the old brow is covered or erased
   only in thin slivers next to the new line), 3.0 px at most, blunt inner end, tapered outer end, drawn over the
   bangs (as r1 and the originals do). Notch: a 3 px slit at 0.68 of the image-right brow's length, slanted 12 deg.
"""
import os, sys, json
import numpy as np, cv2
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
from f17lib import luma
from draw import spline, taper_w, stroke, fill, comp, arclen
import s3_face as S3

AX = 800.0
BROW_INK = np.array([14., 7., 6.])
LINE_INK = np.array([22., 12., 10.])
SKIN = [3, 12, 14, 10, 9]
HAIR = [2, 13]
# symmetric centreline (dx from the axis, y): the top half of r1's brows (r1 peak 229.9-230.4 -> 229.0)
CL = [(24.0, 235.6), (31.0, 232.9), (40.0, 230.3), (50.0, 229.3), (60.0, 229.0), (70.0, 229.9), (80.0, 232.0),
      (89.5, 235.4)]
NOTCH_FRAC = 0.68


def line(J, lid):
    for l in J['lines']:
        if l['id'] == lid:
            return np.array(l['pts'], float), float(np.median(l['fwhm']))
    raise KeyError(lid)


def erase_old(img, lab, J):
    H, W = img.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    hole = ndi.binary_dilation((lab == 8) & (yy > 215) & (yy < 252), iterations=2)
    cls = np.zeros((H, W), np.int8)
    known = ~hole
    cls[known & np.isin(lab, SKIN)] = 1
    cls[known & np.isin(lab, HAIR)] = 2
    _, (iy, ix) = ndi.distance_transform_edt(cls == 0, return_indices=True)
    near = cls[iy, ix]
    out = img.copy()
    for k in (1, 2):
        part = hole & (near == k)
        if not part.any():
            continue
        valid = (cls == k)
        S = np.zeros_like(img); got = np.zeros((H, W), bool)
        for sg, th in ((1.5, 0.15), (3.0, 0.08), (6.0, 0.02), (16.0, 1e-6)):
            Sk, den = S3.norm_conv(img, valid, sg)
            use = (den > th) & ~got
            S[use] = Sk[use]; got |= use
        work = out.copy()
        bnd = ndi.binary_dilation(part, iterations=1) & ~part
        nc = bnd & ~valid
        work[nc] = S[nc]
        f = S3.harmonic_fill(work, part)
        out[part] = f[part]
    # bridges for the lines the old brows covered
    cov = np.zeros((H, W), np.float32)
    pairs = [('L009', True, 'L017', False), ('L013', False, 'L018', True), ('L011', False, 'L019', False)]
    for a, ra, b, rb in pairs:
        A, wa = line(J, a); B, wb = line(J, b)
        if ra:
            A = A[::-1]
        if rb:
            B = B[::-1]
        # A ends at the brow, B starts at the brow
        pts = np.vstack([A[-8::3], B[:8:3]])
        C = spline([tuple(p) for p in pts], step=0.1, s=len(pts) * 0.3)
        w = np.full(len(C), 0.5 * (wa + wb))
        c = stroke((H, W), C, w)
        cov = np.maximum(cov, c * ndi.binary_dilation(hole, iterations=1))
    out = comp(out, cov, LINE_INK)
    return out, hole


def brow_curve(sign):
    C = spline([(AX + sign * dx, y) for dx, y in CL], step=0.1)
    prof = [(0.0, 2.3), (0.06, 2.8), (0.3, 3.0), (0.6, 2.7), (0.85, 1.8), (1.0, 0.7)]
    w = taper_w(C, 3.0, t0=2.0, t1=9.0, wmin=0.6, prof=prof)
    return C, w


def draw(img):
    H, W = img.shape[:2]
    cov = np.zeros((H, W), np.float32)
    info = {}
    for sign in (-1, 1):
        C, w = brow_curve(sign)
        c = stroke((H, W), C, w)
        if sign > 0:
            s = arclen(C); L = s[-1]
            k = int(np.argmin(np.abs(s - NOTCH_FRAC * L)))
            T = C[min(k + 5, len(C) - 1)] - C[max(k - 5, 0)]
            T /= np.linalg.norm(T); N = np.array([-T[1], T[0]])
            ang = np.deg2rad(12)
            N2 = N * np.cos(ang) + T * np.sin(ang)
            T2 = np.array([N2[1], -N2[0]])
            p = C[k]
            hg, hl = 1.5, 4.0
            slit = np.array([p + T2 * hg + N2 * hl, p - T2 * hg + N2 * hl, p - T2 * hg - N2 * hl, p + T2 * hg - N2 * hl])
            c = c * (1 - fill((H, W), slit, sigma=0.3))
            info = dict(notch_centre=p.tolist(), notch_frac=NOTCH_FRAC, brow_len=float(L),
                        inner_arc=float(NOTCH_FRAC * L - hg), outer_seg=float((1 - NOTCH_FRAC) * L - hg))
        cov = np.maximum(cov, c)
    return comp(img, cov, BROW_INK), cov, info
