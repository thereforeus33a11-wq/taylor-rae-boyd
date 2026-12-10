"""s3_features.py - brows (thin, arched, notched on her LEFT = image-right brow), nose and mouth as crisp strokes.

r1's soft brows, nose line, nostril tick and mouth line are erased first (Laplace fill from the skin around them;
hair is never used as a source and never repainted), then drawn as supersampled tapered strokes in v14's ink
(edge sigma 0.35 = v14's 10-90 % rise). The brow notch (DECISIONS V2) is a clean perpendicular slit, ~3 px wide,
at 0.64-0.68 of the brow length from the inner end.
Usage: s3_features.py BASE.png LABELS.png EYEALPHA.npy OUT.png
"""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dr

AXM = 1599.2           # mirror: x' = AXM - x  (axis 799.6)
L_HAIR, L_SKIN, L_BROW, L_MOUTH, L_NOSE, L_INK, L_SHADOW, L_RIM, L_FRK = 2, 3, 8, 9, 10, 11, 12, 13, 14

# her LEFT brow (image-right), inner -> outer
BROW_R = [(825.5, 240.5), (835.5, 234.2), (846, 230.2), (857, 228.2), (869, 228.4), (880.5, 230.6), (890.5, 233.8),
          (899, 237.6)]
BROW_W = [(0.0, 2.3), (0.06, 3.0), (0.2, 3.4), (0.5, 3.15), (0.72, 2.8), (0.9, 1.9), (1.0, 0.55)]
NOTCH = (0.635, 0.675)          # arc fractions of the slit (DECISIONS V2: 0.62-0.70)
NOSE = [(795.2, 316.5), (795.9, 326.5), (797.4, 336.8)]
NOSE_W = [(0.0, 0.4), (0.35, 1.3), (0.75, 1.65), (1.0, 0.9)]
NOSTRIL = [(802.8, 335.8), (805.8, 335.0), (808.6, 334.6)]
MOUTH = [(781.5, 363.6), (790.5, 362.7), (800.3, 362.75), (810, 362.7), (819, 363.6)]
MOUTH_W = [(0.0, 0.45), (0.1, 1.45), (0.3, 1.75), (0.5, 1.35), (0.7, 1.75), (0.9, 1.45), (1.0, 0.45)]


def mirror_pts(P):
    return [(AXM - x, y) for x, y in P]


def stroke(img, pts, wknots, notch=None, ss=6):
    C = dr.resample(dr.catmull(pts, step=0.25), 0.25)
    d = dr.arclen(C)
    u = d / d[-1]
    w = np.interp(u, [k[0] for k in wknots], [k[1] for k in wknots])
    a = dr.stroke_alpha(C, w, ss=ss)
    if notch is not None:
        # clean perpendicular slit: a band between two lines normal to the brow at the notch ends
        s0, s1 = notch[0] * d[-1], notch[1] * d[-1]
        i0, i1 = np.searchsorted(d, s0), np.searchsorted(d, s1)
        pm = 0.5 * (C[i0] + C[i1])
        t = C[min(i1 + 2, len(C) - 1)] - C[max(i0 - 2, 0)]
        t /= np.linalg.norm(t)
        n = np.array([-t[1], t[0]])
        half = 0.5 * (s1 - s0)
        L = 8.0
        poly = [pm - t * half - n * L, pm + t * half - n * L, pm + t * half + n * L, pm - t * half + n * L]
        cut = dr.poly_alpha(poly, ss=8, sigma=0.3)
        a = a * (1 - cut)
    return a


def run(base_p, lab_p, eyea_p, out_p, info_p=None):
    img = dr.load_rgb(base_p)
    lab = np.asarray(Image.open(lab_p))
    eyea = np.load(eyea_p) if eyea_p and os.path.exists(eyea_p) else np.zeros(lab.shape)
    hair = np.isin(lab, [L_HAIR, L_RIM])
    skinlike = np.isin(lab, [L_SKIN, L_SHADOW, L_FRK]) & (eyea < 0.05)
    Y = dr.luma(img)
    # ---- erase r1's brows (soft, heavy) where they are not under hair
    browbox = np.zeros(lab.shape, bool)
    browbox[212:256, 700:905] = True
    brow_old = (lab == L_BROW) & browbox
    # their anti-aliased fringe: darker than the smooth skin around it, next to the brow
    near = ndi.binary_dilation(brow_old, iterations=3)
    smooth = ndi.median_filter(Y, 9)
    fringe = near & (Y < smooth - 6) & ~hair
    hole = ndi.binary_dilation(brow_old | fringe, iterations=1) & ~hair & browbox & (eyea < 0.5)
    known = skinlike & ~hole
    img = dr.fill_from(img, hole, known)
    # ---- erase the soft nose line, nostril tick and mouth line
    nm = np.zeros(lab.shape, bool)
    nb = np.zeros(lab.shape, bool)
    nb[308:342, 788:812] = True
    nm |= ndi.binary_dilation((lab == L_NOSE) & nb, iterations=1)
    nm |= ndi.binary_dilation((lab == L_INK) & nb, iterations=1)
    Yn = dr.luma(img)
    sm = ndi.median_filter(Yn, 7)
    nm |= nb & (Yn < sm - 18)            # the dark line pixels (the soft shadow wedge is wider and kept)
    mb = np.zeros(lab.shape, bool)
    mb[356:370, 776:826] = True
    nm |= ndi.binary_dilation((lab == L_MOUTH) & mb, iterations=1)
    nm |= mb & (Yn < sm - 10)
    nm &= ~hair
    img = dr.fill_from(img, nm, np.isin(lab, [L_SKIN, L_SHADOW, L_FRK, L_NOSE]) & ~nm)
    # ---- draw
    a_brR = stroke(img, BROW_R, BROW_W, notch=NOTCH)
    a_brL = stroke(img, mirror_pts(BROW_R), BROW_W)
    a_nose = np.maximum(stroke(img, NOSE, NOSE_W), stroke(img, NOSTRIL, [(0, 0.5), (0.3, 1.25), (1.0, 0.4)]))
    a_mouth = stroke(img, MOUTH, MOUTH_W)
    ink = np.maximum.reduce([a_brR, a_brL, a_nose, a_mouth])
    dr.over(img, ink, dr.INK)
    dr.save_rgb(out_p, img)
    np.save(out_p.replace('.png', '_featalpha.npy'), ink.astype(np.float32))
    np.save(out_p.replace('.png', '_browalpha.npy'), np.maximum(a_brR, a_brL).astype(np.float32))
    C = dr.resample(dr.catmull(BROW_R, step=0.25), 0.25)
    d = dr.arclen(C)
    info = dict(brow_len=float(d[-1]), notch_px=[float(NOTCH[0] * d[-1]), float(NOTCH[1] * d[-1])],
                notch_xy=C[np.searchsorted(d, 0.655 * d[-1])].tolist())
    if info_p:
        json.dump(info, open(info_p, 'w'), indent=1)
    return img


if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[4].replace('.png', '_info.json'))
    print('ok')
