"""s5_visor.py - the new visor (clothed only): a tall wide band worn high, as 7570699c draws it (DECISIONS V1).

Shape (measured on 7570699c, de-rolled, scaled by IOD 108/140 about the face axis x=800): red band from y 137 (top,
axis) to 205 (bottom, axis); the top arches down to ~190 at +-104 px, the bottom dips to ~221 at +-104 px; rounded
ends at +-110 px. Cel fills in v14's visor palette: maroon shade zone over the left ~30 % (slanted edge, as
7570699c / 682ff3a1), a narrower maroon end on the right, a pink sheen strip at the far left end, the crease line
of the brim ~36 % up from the bottom; crisp v14-ink outline (vector, supersampled).
The old (r1) visor is removed first where the new band does not cover it (Laplace fill from the hair around it).
Usage: s5_visor.py BASE.png S1LABELS.png OUT.png
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dr

AX = 800.0
# half-profile (dx >= 0): (dx, top, bottom)
PROF = [(0, 137.6), (23, 140.4), (46, 148.0), (69, 157.6), (81, 164.0), (93, 173.5), (101, 183.0)]
PROFB = [(0, 205.0), (23, 205.7), (46, 208.8), (69, 212.6), (81, 216.2), (93, 219.3), (101, 220.6)]
TIP = (111.0, 205.0)

RED = np.array([201.0, 47.0, 44.0])
RED_HI = np.array([212.0, 60.0, 55.0])
MAROON = np.array([118.0, 26.0, 46.0])
MAROON_R = np.array([138.0, 28.0, 44.0])
SHEEN = np.array([176.0, 96.0, 112.0])
CREASE = np.array([60.0, 10.0, 16.0])


def outline_pts():
    top = [(AX - dx, y) for dx, y in PROF[::-1]] + [(AX + dx, y) for dx, y in PROF[1:]]
    bot = [(AX + dx, y) for dx, y in PROFB[::-1]] + [(AX - dx, y) for dx, y in PROFB[1:]]
    # rounded ends: tip points between top and bottom
    endR = [(AX + 106.5, 191.0), (AX + TIP[0], TIP[1]), (AX + 106.0, 216.5)]
    endL = [(AX - 106.0, 216.5), (AX - TIP[0], TIP[1]), (AX - 106.5, 191.0)]
    P = top + endR + bot + endL
    return np.array(P, float)


def visor_poly():
    P = outline_pts()
    return dr.resample(dr.catmull(P, step=0.25, closed=True), 0.3)


def curve_top():
    return dr.resample(dr.catmull([(AX - dx, y) for dx, y in PROF[::-1]] + [(AX + dx, y) for dx, y in PROF[1:]], step=0.25), 0.3)


def curve_bot():
    return dr.resample(dr.catmull([(AX - dx, y) for dx, y in PROFB[::-1]] + [(AX + dx, y) for dx, y in PROFB[1:]], step=0.25), 0.3)


def run(base_p, lab_p, out_p):
    img = dr.load_rgb(base_p)
    lab = np.asarray(Image.open(lab_p))
    H, W = lab.shape
    poly = visor_poly()
    a_in = dr.poly_alpha(poly, ss=6, sigma=0.3)            # interior coverage
    # ---- remove the old visor where the new one does not cover it
    old = lab == 4
    old = ndi.binary_dilation(old, iterations=3)
    Y = dr.luma(img)
    R_, G_, B_ = img[..., 0], img[..., 1], img[..., 2]
    reddish = (R_ - G_ > 45) & (R_ - B_ > 25)
    darkline = (Y < 110)
    zone = np.zeros_like(old)
    zone[110:240, 640:960] = True
    old_all = (old | (ndi.binary_dilation(old, iterations=2) & darkline) | (reddish & zone)) & zone
    newcov = a_in > 0.995          # everything not fully covered by the new band is cleared (no old-ink remnants)
    hole = old_all & ~newcov
    hair = np.isin(lab, [2, 13])
    known = (hair | (lab == 1)) & ~old_all & zone
    known &= ~(reddish)
    img = dr.fill_from(img, hole, known | ~zone & False)
    # ---- fills
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    col = np.zeros((H, W, 3)) + RED
    # gentle light from the upper right: slightly lighter upper-right band
    t_hi = np.clip(((xx - 790) / 90.0), 0, 1) * np.clip((185 - yy) / 40.0, 0, 1)
    col = col * (1 - 0.35 * t_hi[..., None]) + RED_HI * (0.35 * t_hi[..., None])
    # left maroon zone, slanted boundary: x = 748 at y 140 -> 738 at y 222, crisp cel edge (1 px AA)
    xb = 748 + (yy - 140) * (738 - 748) / (222 - 140)
    m_left = np.clip(xb - xx + 0.5, 0, 1)
    col = col * (1 - m_left[..., None]) + MAROON * m_left[..., None]
    # right maroon end: x = 897 at top -> 903 at bottom
    xr = 896 + (yy - 170) * (903 - 896) / (222 - 170)
    m_right = np.clip(xx - xr + 0.5, 0, 1)
    col = col * (1 - m_right[..., None]) + MAROON_R * m_right[..., None]
    # pink sheen strip just inside the left end (2.5 px band following the end curve)
    from scipy.spatial import cKDTree
    tree = cKDTree(poly)
    reg = (a_in > 0) & (xx < 712)
    d, _ = tree.query(np.stack([xx[reg], yy[reg]], 1))
    dist_in = np.zeros((H, W))
    dist_in[reg] = d
    sh = np.clip(dist_in - 1.6 + 0.5, 0, 1) * np.clip(4.6 - dist_in + 0.5, 0, 1) * np.clip((704 - xx) / 8.0, 0, 1)
    sh[~reg] = 0
    col = col * (1 - sh[..., None]) + SHEEN * sh[..., None]
    dr.over(img, a_in, col)
    # ---- crease of the brim: ~36 % up from the bottom, fading out near the ends
    T = curve_top()
    B = curve_bot()
    xs = np.linspace(AX - 101, AX + 101, 300)
    tt = np.interp(xs, T[:, 0], T[:, 1])
    bb = np.interp(xs, B[:, 0], B[:, 1])
    cy = bb - 0.36 * (bb - tt)
    C = np.stack([xs, cy], 1)
    u = np.linspace(0, 1, len(C))
    wc = np.interp(u, [0, 0.05, 0.3, 0.7, 0.95, 1.0], [0.4, 1.3, 1.6, 1.6, 1.3, 0.4])
    a_cr = dr.stroke_alpha(C, wc, ss=6) * a_in
    dr.over(img, a_cr, CREASE)
    # ---- outline: heavier along the bottom (shadow side), lighter at the top
    P = poly
    n = len(P)
    wo = np.full(n, 2.3)
    wo[P[:, 1] > np.interp(P[:, 0], T[:, 0], T[:, 1]) + 20] = 2.9
    wo = ndi.gaussian_filter1d(wo, 25, mode='wrap')
    a_out = dr.stroke_alpha(np.vstack([P, P[:1]]), np.r_[wo, wo[:1]], ss=6)
    dr.over(img, a_out, dr.INK)
    dr.save_rgb(out_p, img)
    np.save(out_p.replace('.png', '_visoralpha.npy'), np.maximum(a_in, a_out).astype(np.float32))
    np.save(out_p.replace('.png', '_hole.npy'), hole)
    return img


if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2], sys.argv[3])
    print('ok')
