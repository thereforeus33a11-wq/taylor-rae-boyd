#!/usr/bin/env python3
"""s5_hair.py - DECISIONS V point 2: break the smooth helmet into layered pointed locks (vector strokes and fills in
v14's hair colours, v14's ink, crisp AA): side locks that flare a little and end in points over the outer edge of each
curtain, lock-separation strokes with a cel shadow wedge, loose flyaway strands, thin strands crossing the inner ends
of the brows (brows partly behind the bangs), white streak highlights along the new locks.
Usage as a module: add_hair(img, lab) -> img
"""
import os, sys
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import spline, taper_w, stroke, fill, comp, mult, INK, arclen

HAIR = np.array([237., 214., 178.])
HAIR_SH = np.array([0.86, 0.83, 0.80])     # cel shadow multiplier inside the hair (v14 tone ratio light -> mid)
RIM = np.array([232., 246., 250.])
SHINE = np.array([252., 250., 244.])


def offset(C, d):
    T = np.gradient(C, axis=0)
    T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    N = np.stack([-T[:, 1], T[:, 0]], 1)
    return C + N * np.asarray(d, float)[:, None]


def flap(shape, outer_pts, inner_pts):
    """A lock lying over a curtain's outer edge: outer edge (top -> tip) and inner edge (tip -> top)."""
    O = spline(outer_pts, step=0.1)
    I = spline(inner_pts, step=0.1)
    poly = np.vstack([O, I[1:]])
    return O, I, fill(shape, poly)


def add_hair(img, lab, bg=None):
    H, W = img.shape[:2]
    out = img.copy()
    ink = np.zeros((H, W), np.float32)
    # ---- 1. flared side locks over the outer edge of each curtain (pointed tips), with the rim light along them
    flaps = [
        # right: leaves the outline at y 268, flares out to a point at (986, 400)
        ([(960.5, 262.0), (966.5, 300.0), (973.5, 345.0), (981.0, 380.0), (987.0, 401.0)],
         [(987.0, 401.0), (975.0, 378.0), (962.0, 336.0), (953.0, 296.0), (949.0, 262.0)], +1),
        # left: leaves the outline at y 290, flares out to a point at (610, 405)
        ([(642.5, 286.0), (637.5, 322.0), (629.0, 360.0), (618.5, 390.0), (610.0, 406.0)],
         [(610.0, 406.0), (625.5, 384.0), (638.0, 350.0), (648.0, 318.0), (652.5, 286.0)], -1),
    ]
    for opts, ipts, sgn in flaps:
        O, I, cov = flap((H, W), opts, ipts)
        out = comp(out, cov, HAIR)
        # rim light: a thin band just inside the outer edge (as the rest of the silhouette)
        Rb = offset(O, np.full(len(O), -sgn * 3.2))
        out = comp(out, stroke((H, W), Rb, taper_w(Rb, 3.4, t0=10, t1=14, wmin=0.3)) * cov, RIM)
        # cel shadow along the inner edge (the curtain under the lock is in its shadow)
        Ish = offset(I, np.full(len(I), -sgn * 4.0))
        shc = stroke((H, W), Ish, taper_w(Ish, 6.0, t0=16, t1=20, wmin=0.3)) * (1 - cov)
        out = mult(out, shc * np.isin(lab, [2, 13, 11, 0]), HAIR_SH)
        ink = np.maximum(ink, stroke((H, W), O, taper_w(O, 2.6, t0=0, t1=10, wmin=0.5)))
        ink = np.maximum(ink, stroke((H, W), I, taper_w(I, 1.7, t0=8, t1=12, wmin=0.4)))
        # shine streak inside the lock
        Sm = offset(O[int(len(O) * 0.15):int(len(O) * 0.7)], np.full(int(len(O) * 0.7) - int(len(O) * 0.15), -sgn * 6.5))
        out = comp(out, stroke((H, W), Sm, taper_w(Sm, 1.6, t0=8, t1=10, wmin=0.2)), SHINE)
    # ---- 2. lock-separation strokes inside the curtains (tapered both ends) with a cel shadow wedge on one side
    seps = [
        ([(906.0, 270.0), (918.0, 318.0), (931.0, 372.0), (943.0, 428.0)], 1.6, +1),
        ([(931.0, 222.0), (941.0, 272.0), (947.0, 322.0), (951.0, 372.0)], 1.4, +1),
        ([(885.0, 300.0), (893.0, 340.0), (899.0, 380.0)], 1.2, +1),
        ([(668.0, 236.0), (661.0, 270.0), (657.0, 305.0)], 1.3, -1),
        ([(700.0, 360.0), (708.0, 395.0), (716.0, 430.0)], 1.3, -1),
    ]
    for pts, wmax, sgn in seps:
        C = spline(pts, step=0.1)
        w = taper_w(C, wmax, t0=14, t1=22, wmin=0.3)
        ink = np.maximum(ink, stroke((H, W), C, w))
        Cs = offset(C, np.full(len(C), sgn * 2.8))
        sh = stroke((H, W), Cs, taper_w(Cs, 4.0, t0=18, t1=26, wmin=0.2))
        out = mult(out, sh * np.isin(lab, [2, 13]), HAIR_SH)
    # ---- 3. loose flyaway strands (thin, tapered, partly outside the silhouette)
    strands = [
        [(955.0, 205.0), (968.0, 238.0), (978.0, 276.0), (983.0, 305.0)],
        [(652.0, 196.0), (639.0, 226.0), (628.0, 262.0), (623.0, 290.0)],
        [(967.0, 330.0), (979.0, 352.0), (990.0, 368.0)],
    ]
    for pts in strands:
        C = spline(pts, step=0.1)
        ink = np.maximum(ink, stroke((H, W), C, taper_w(C, 1.1, t0=10, t1=14, wmin=0.25)))
    # ---- 4. thin strands from under the brim crossing the inner ends of the brows
    cross = [
        [(783.0, 217.0), (777.0, 231.0), (770.5, 245.0), (766.0, 252.0)],
        [(853.0, 217.0), (849.0, 231.0), (845.0, 243.0), (842.5, 250.0)],
    ]
    for pts in cross:
        C = spline(pts, step=0.1)
        ink = np.maximum(ink, stroke((H, W), C, taper_w(C, 1.25, t0=0, t1=12, wmin=0.25)))
    out = comp(out, ink, INK)
    return out


def cap_shine(img, lab):
    """Clothed only: a broken white streak on the small crown cap above the visor (7570699c)."""
    H, W = img.shape[:2]
    out = img.copy()
    segs = [[(741.0, 121.0), (760.0, 115.5), (779.0, 112.5)], [(788.0, 111.5), (803.0, 110.8), (818.0, 111.5)],
            [(827.0, 112.6), (845.0, 115.0), (861.0, 119.5)]]
    cov = np.zeros((H, W), np.float32)
    for pts in segs:
        C = spline(pts, step=0.1)
        cov = np.maximum(cov, stroke((H, W), C, taper_w(C, 2.4, t0=7, t1=7, wmin=0.3)))
    hair = np.isin(lab, [2, 13])
    return comp(out, cov * hair, SHINE)


if __name__ == '__main__':
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
    from f17lib import load_rgb, save_rgb
    from PIL import Image
    src, labp, dst = sys.argv[1:4]
    img = load_rgb(src)
    lab = np.asarray(Image.open(labp))
    save_rgb(dst, add_hair(img, lab))
