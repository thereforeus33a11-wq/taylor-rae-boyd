"""s2_eyes.py - paste the transplanted v14 eye (right) and its mirror (left) into the palette-matched base.

alpha = soft hull around the eye features (v14's and r1's old ones: opening, liner, wing, lashes, crease), never on
hair except for the liner/wing ink itself (ink coverage), never on the lock. Patch lid skin is gain-matched to the
base skin near the hull edge.
Usage: s2_eyes.py BASE.png BASE_LABELS.png OUT.png [kind]
"""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dr
import eyes

L_HAIR, L_SKIN, L_WHITE, L_IRIS, L_LINER, L_BROW, L_INK, L_SHADOW, L_RIM, L_FRK = 2, 3, 5, 6, 7, 8, 11, 12, 13, 14


def lock_mask(lab):
    """The hair lock (and any hair) over the face near the left eye: hair/rim labels in the box, plus ink touching them."""
    m = np.isin(lab, [L_HAIR, L_RIM])
    box = np.zeros_like(m)
    box[200:330, 735:835] = True
    lock = m & box
    ink = (lab == L_INK) & box
    lock |= ink & ndi.binary_dilation(lock, iterations=2)
    return lock


def paste_eye(base, blab, patch, plab, box, side, info_out):
    x0, y0, x1, y1 = box
    sl = (slice(y0, y1), slice(x0, x1))
    B = base[sl]
    bl = blab[sl]
    P = patch
    Yp = dr.luma(P)
    feat_p = np.isin(plab, [L_WHITE, L_IRIS, L_LINER])
    near_p = ndi.binary_dilation(feat_p, iterations=9)
    ink_p = (Yp < 120) & near_p & ~np.isin(plab, [L_HAIR, L_RIM])
    Fv = feat_p | ink_p
    feat_b = np.isin(bl, [L_WHITE, L_IRIS, L_LINER])
    near_b = ndi.binary_dilation(feat_b, iterations=9)
    Fr = feat_b | (np.isin(bl, [L_INK]) & near_b)
    # keep the main components only
    U = Fv | Fr
    lb, n = ndi.label(U, np.ones((3, 3)))
    if n:
        sz = ndi.sum(U, lb, range(1, n + 1))
        U = np.isin(lb, np.nonzero(sz >= 25)[0] + 1)
    Uup = U.copy()
    for k in range(1, 9):                       # up to r1's soft crease above the lid
        Uup[:-k] |= U[k:]
    hull = ndi.binary_fill_holes(ndi.binary_dilation(Uup, iterations=3))
    a = ndi.gaussian_filter(hull.astype(np.float64), 1.0)
    a = np.clip((a - 0.15) / 0.7, 0, 1)
    # hair: base hair keeps its pixels except where the patch has liner ink (wing over hair)
    hair_b = np.isin(bl, [L_HAIR, L_RIM])
    hair_p = np.isin(plab, [L_HAIR, L_RIM])
    hairzone = hair_b | hair_p
    # ink coverage of the patch over a hair-coloured fill (for the wing tip over hair)
    Fl = ndi.grey_closing(Yp, size=(7, 7))
    cov = np.clip((Fl - Yp) / np.maximum(Fl - 10, 30), 0, 1)
    dark = (Yp < 110) | np.isin(plab, [L_LINER])
    lbd, nd = ndi.label(dark, np.ones((3, 3)))
    keep_ids = np.unique(lbd[(plab == L_LINER) & dark])
    keep_ids = keep_ids[keep_ids > 0]
    liner_comp = np.isin(lbd, keep_ids)
    cov = np.where(ndi.binary_dilation(liner_comp, iterations=1), cov, 0)
    a = np.where(hairzone & ~np.isin(plab, [L_WHITE, L_IRIS]), np.minimum(a, cov), a)
    # gain-match patch skin to base skin around the hull edge
    skin_both = np.isin(bl, [L_SKIN, L_SHADOW, L_FRK]) & np.isin(plab, [L_SKIN, L_SHADOW, L_FRK]) & (Yp > 100) & (dr.luma(B) > 100)
    ring = skin_both & (a > 0.02) & ~ndi.binary_erosion(hull, iterations=4)
    g = np.ones_like(P)
    if ring.sum() > 20:
        rv = ring.astype(np.float64)
        den = ndi.gaussian_filter(rv, 6)
        for c in range(3):
            nb = ndi.gaussian_filter(B[..., c] * rv, 6)
            ns = ndi.gaussian_filter(P[..., c] * rv, 6)
            g[..., c] = np.where(den > 1e-3, np.clip(nb / np.maximum(ns, 1e-3), 0.8, 1.25), 1.0)
        info_out['gain_' + side] = [float(np.median(g[..., c][ring])) for c in range(3)]
    skinp = np.isin(plab, [L_SKIN, L_SHADOW, L_FRK])
    Pg = np.where(skinp[..., None], np.clip(P * g, 0, 255), P)
    out = base.copy()
    out[sl] = B * (1 - a[..., None]) + Pg * a[..., None]
    return out, a


def run(base_p, lab_p, out_p, kind='clothed'):
    base = dr.load_rgb(base_p)
    blab = np.asarray(Image.open(lab_p))
    v14 = dr.load_rgb(dr.V14[kind])
    l14 = np.asarray(Image.open(os.path.join(dr.F17, 'maps', 'v14_%s_labels.png' % kind)))
    P, plab, _, info = eyes.build_right_eye_warp(v14, l14)
    box = tuple(info['box'])
    lock = lock_mask(blab)
    out, aR = paste_eye(base, blab, P, plab, box, 'R', info)
    Pm, boxm = eyes.mirror_patch(P, box)
    plm, _ = eyes.mirror_patch(plab, box)
    out2, aL = paste_eye(out, blab, Pm, plm, boxm, 'L', info)
    # the lock stays on top: restore base pixels under the lock (soft)
    lk = ndi.gaussian_filter(lock.astype(np.float64), 0.5)
    lk = np.clip(lk * 1.6, 0, 1)[..., None]
    out2 = out2 * (1 - lk) + out * lk if False else out2 * (1 - lk) + base * lk
    aimg = np.zeros(base.shape[:2])
    x0, y0, x1, y1 = box
    aimg[y0:y1, x0:x1] = np.maximum(aimg[y0:y1, x0:x1], aR)
    x0, y0, x1, y1 = boxm
    aimg[y0:y1, x0:x1] = np.maximum(aimg[y0:y1, x0:x1], aL)
    aimg *= (1 - lk[..., 0])
    dr.save_rgb(out_p, out2)
    np.save(out_p.replace('.png', '_alpha.npy'), aimg.astype(np.float32))
    info['boxL'] = list(boxm)
    json.dump(info, open(out_p.replace('.png', '_info.json'), 'w'), indent=1)
    return out2


if __name__ == '__main__':
    kind = sys.argv[4] if len(sys.argv) > 4 else 'clothed'
    run(sys.argv[1], sys.argv[2], sys.argv[3], kind)
    print('ok')
