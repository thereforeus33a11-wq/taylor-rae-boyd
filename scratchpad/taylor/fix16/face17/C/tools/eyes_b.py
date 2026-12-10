"""(frozen copy of B2/tools/eyes.py for candidate C) eyes.py - transplant v14's crisp image-right eye into r1's eye positions (DECISIONS U1/V1), with the iris
re-centred so she looks straight at the viewer, and the image-left eye = mirror of the result about the face axis.

Steps (target frame = r1/s1 coordinates):
 1. similarity A (v14 right eye inner corner, outer corner, wing tip -> r1's), one Lanczos resample of v14's pixels
    clamped to the local 3x3 range (no ringing), labels nearest;
 2. the iris (+ ring + star) is lifted out and shifted by a whole-pixel offset so its centre lands on r1's iris centre
    (no second resample); the white under its old place is rebuilt by a harmonic fill from the white around it;
 3. liner anti-aliased pixels bordering the opening are un-composited over the old under-colour and re-composited
    over the new one (no teal or white fringe along the liner);
 4. the patch is pasted inside a soft hull that covers v14's and r1's eye, liner, wing, lashes and crease, never over
    hair; the patch lid skin is gain-matched to the base skin near the hull edge.
"""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cl as dr

AX = 799.6          # r1 face axis (iris midpoint)
SRC = np.array([[820, 273], [879, 256], [903, 246]], np.float32)        # v14 R eye: inner, outer, wing
DST = np.array([[828, 276.5], [883, 266], [905, 257]], np.float32)      # r1 R eye
IRIS_DST = np.array([853.6, 273.6])
L_WHITE, L_IRIS, L_LINER, L_INK, L_HAIR, L_RIM = 5, 6, 7, 11, 2, 13


def warp_patch(v14, l14, A, box):
    x0, y0, x1, y1 = box
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    Ai = cv2.invertAffineTransform(A)
    mx = (Ai[0, 0] * xx + Ai[0, 1] * yy + Ai[0, 2]).astype(np.float32)
    my = (Ai[1, 0] * xx + Ai[1, 1] * yy + Ai[1, 2]).astype(np.float32)
    out = np.zeros((y1 - y0, x1 - x0, 3), np.float32)
    for c in range(3):
        ch = v14[..., c].astype(np.float32)
        w = cv2.remap(ch, mx, my, cv2.INTER_LANCZOS4)
        lo = cv2.remap(cv2.erode(ch, np.ones((3, 3))), mx, my, cv2.INTER_NEAREST)
        hi = cv2.remap(cv2.dilate(ch, np.ones((3, 3))), mx, my, cv2.INTER_NEAREST)
        out[..., c] = np.clip(w, lo, hi)
    lab = cv2.remap(l14, mx, my, cv2.INTER_NEAREST)
    return out.astype(np.float64), lab


def build_right_eye(v14, l14, scale_adj=1.0, iris_c=(858.5, 270.5), r_iris=13.6):
    A, _ = cv2.estimateAffinePartial2D(SRC, DST)
    if scale_adj != 1.0:
        c = DST.mean(0)
        S = np.array([[scale_adj, 0, (1 - scale_adj) * c[0]], [0, scale_adj, (1 - scale_adj) * c[1]]])
        A = S @ np.vstack([A, [0, 0, 1]])
    box = (800, 225, 925, 300)
    P, lab = warp_patch(v14, l14, A, box)
    x0, y0 = box[:2]
    H2, W2 = P.shape[:2]
    Y = dr.luma(P)
    yy, xx = np.mgrid[0:H2, 0:W2]
    # liner = near-black, neutral; the iris ring is dark TEAL (G >> R), so colour separates them
    liner = (Y < 75) & ((P[..., 1] - P[..., 0]) < 22)
    cx, cy = iris_c[0] - x0, iris_c[1] - y0
    dist = np.hypot(xx - cx, yy - cy)
    disc_old = dist <= r_iris + 1.0
    white = lab == L_WHITE
    R_, G_, B_ = P[..., 0], P[..., 1], P[..., 2]
    skin_col = ((R_ - B_) > 35) & ((R_ - G_) > 12)
    O = (white | (lab == L_IRIS) | (disc_old & ~liner & ~skin_col))
    O = ndi.binary_fill_holes(O) & ~liner
    lb, n = ndi.label(O)
    if n > 1:
        sz = ndi.sum(O, lb, range(1, n + 1))
        O = lb == (np.argmax(sz) + 1)
    # lower lid: per column, the first liner (or skin) row below the iris centre; the opening stops above it
    # (in v14 the iris bottom ring merges with the lower lid line, so the moved iris is cut by the lid there)
    teal = ((P[..., 1] - P[..., 0]) > 40) & (Y < 150)
    lowlid = np.full(W2, H2, int)
    cyi = int(round(cy))
    for x in range(W2):
        col = liner[cyi:, x] | skin_col[cyi:, x]
        k = np.nonzero(col)[0]
        if len(k):
            lowlid[x] = cyi + k[0]
    below = yy >= lowlid[None, :]
    # old iris-ring pixels sitting in the lid-line rows become lid line (colour of the nearest liner pixel)
    ringlid = teal & (yy >= lowlid[None, :] - 1) & (dist > r_iris - 2.5) & (yy > cy)
    O = O & ~below & ~ringlid
    if ringlid.any():
        _, (ly, lx) = ndi.distance_transform_edt(~liner, return_indices=True)
        P = P.copy()
        P[ringlid] = P[ly[ringlid], lx[ringlid]]
    dx = int(np.rint(IRIS_DST[0] - iris_c[0]))
    dy = 0
    info = dict(A=A.tolist(), iris_c_warped=list(iris_c), shift=[dx, dy])
    # --- white base over the whole opening: harmonic fill of the old iris disc from the white around it
    hole = (dist <= r_iris + 2.0) & O
    known = O & ~hole
    sub = P.copy()
    kn = known.astype(np.float64)
    for c in range(3):
        num = ndi.gaussian_filter(sub[..., c] * kn, 3)
        den = ndi.gaussian_filter(kn, 3)
        sub[..., c] = np.where(hole, np.where(den > 1e-4, num / np.maximum(den, 1e-4), 235), sub[..., c])
    k4 = np.array([[0, .25, 0], [.25, 0, .25], [0, .25, 0]])
    Of = O.astype(np.float64)
    den = ndi.convolve(Of, k4, mode='constant')
    for _ in range(500):
        for c in range(3):
            num = ndi.convolve(sub[..., c] * Of, k4, mode='constant')
            sm = np.where(den > 1e-6, num / np.maximum(den, 1e-6), sub[..., c])
            sub[..., c] = np.where(hole, sm, sub[..., c])
    Wb = sub
    # --- iris layer: every non-liner pixel of the old disc, moved by a whole-pixel offset (no resample)
    src = disc_old & ~liner & O
    Is = np.zeros_like(P)
    Ims = np.zeros((H2, W2), bool)
    ys, xs = np.nonzero(src)
    ty, tx = ys + dy, xs + dx
    ok = (ty >= 0) & (ty < H2) & (tx >= 0) & (tx < W2)
    Is[ty[ok], tx[ok]] = P[ys[ok], xs[ok]]
    Ims[ty[ok], tx[ok]] = True
    dnew = np.hypot(xx - (cx + dx), yy - (cy + dy))
    disc_new = dnew <= r_iris + 1.0
    need = disc_new & O & ~Ims
    if need.any():
        _, (iy, ix) = ndi.distance_transform_edt(~Ims, return_indices=True)
        Is[need] = Is[iy[need], ix[need]]
        Ims |= need
    # soft disc edge: the outer 1 px of the old disc carried white AA; blend by radial coverage
    cov = np.clip(r_iris + 0.5 - dnew, 0, 1)
    N = Wb * (1 - cov[..., None]) + Is * cov[..., None]
    N = np.where((disc_new & O)[..., None], N, Wb)
    info['need_px'] = int(need.sum())
    # --- liner AA re-composite in the band around the opening
    band = ndi.binary_dilation(O, iterations=2) & ~O
    _, (oy, ox) = ndi.distance_transform_edt(~O, return_indices=True)
    under_old = P[oy, ox]
    under_new = N[oy, ox]
    ink = np.array([8.0, 6.0, 6.0])
    Yp, Yo = dr.luma(P), dr.luma(under_old)
    a = np.clip((Yo - Yp) / np.maximum(Yo - dr.luma(ink[None, None]), 20), 0, 1)
    rec = ink * a[..., None] + under_new * (1 - a[..., None])
    out = P.copy()
    out[O] = N[O]
    out[band] = rec[band]
    info['box'] = box
    return out, lab, O, info


def mirror_patch(patch, box, ax=AX):
    """Mirror a patch about x = ax. Returns the patch and its box in the image frame."""
    x0, y0, x1, y1 = box
    # mirrored pixel x' = 2*ax - x. Keep whole-pixel mapping: ax*2 must be an integer for an exact mirror.
    s = int(round(2 * ax))
    nx0, nx1 = s - (x1 - 1), s - x0 + 1
    return patch[:, ::-1], (nx0, y0, nx1, y1)


def _cos_ramp(t):
    t = np.clip(t, 0, 1)
    return 0.5 - 0.5 * np.cos(np.pi * t)


def build_right_eye_warp(v14, l14, scale=1.0, sy=1.10, iris_v14=(852.9, 263.8), r_iris=15.5, inner_w=9.0, outer_w=12.0,
                         y_full=(248, 290), y_fade=(238, 299)):
    """v14 right eye -> r1's eye frame by a similarity (rotation 4.07 deg as fitted on inner corner, outer corner and
    wing; scale `scale` x v14 size; eye-corner midpoint onto r1's), plus a smooth horizontal shift field that moves
    the iris (rigidly) and the lid lines right above / below it onto r1's iris centre; the shift fades to zero before
    the eye corners and the wing. One Lanczos resample (clamped to the local 3x3 range: no ringing)."""
    th = np.radians(4.0711)
    R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]]) * scale
    R = np.array([[1.0, 0.0], [0.0, sy]]) @ R           # a little taller (r1's opening is rounder than v14's)
    cs = SRC[:2].mean(0).astype(np.float64)
    cd = DST[:2].mean(0).astype(np.float64)
    t = cd - R @ cs
    A = np.hstack([R, t[:, None]])
    box = (795, 222, 930, 302)
    x0, y0, x1, y1 = box
    ic = A @ np.array([iris_v14[0], iris_v14[1], 1.0])
    shift = IRIS_DST[0] - ic[0]                              # < 0: content moves left
    cxn = ic[0] + shift
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float64)
    wx = np.where(xx < cxn - r_iris, _cos_ramp((xx - (cxn - r_iris - inner_w)) / inner_w),
                  np.where(xx > cxn + r_iris, _cos_ramp(((cxn + r_iris + outer_w) - xx) / outer_w), 1.0))
    wy = np.where(yy < y_full[0], _cos_ramp((yy - y_fade[0]) / (y_full[0] - y_fade[0])),
                  np.where(yy > y_full[1], _cos_ramp((y_fade[1] - yy) / (y_fade[1] - y_full[1])), 1.0))
    w = wx * wy
    xs = xx - shift * w
    Ai = cv2.invertAffineTransform(A)
    mx = (Ai[0, 0] * xs + Ai[0, 1] * yy + Ai[0, 2]).astype(np.float32)
    my = (Ai[1, 0] * xs + Ai[1, 1] * yy + Ai[1, 2]).astype(np.float32)
    out = np.zeros((y1 - y0, x1 - x0, 3), np.float32)
    for c in range(3):
        ch = v14[..., c].astype(np.float32)
        wv = cv2.remap(ch, mx, my, cv2.INTER_LANCZOS4)
        lo = cv2.remap(cv2.erode(ch, np.ones((3, 3))), mx, my, cv2.INTER_NEAREST)
        hi = cv2.remap(cv2.dilate(ch, np.ones((3, 3))), mx, my, cv2.INTER_NEAREST)
        out[..., c] = np.clip(wv, lo, hi)
    lab = cv2.remap(l14, mx, my, cv2.INTER_NEAREST)
    info = dict(A=A.tolist(), shift=float(shift), iris_after_sim=ic.tolist(), box=box, scale=scale)
    return out.astype(np.float64), lab, None, info
