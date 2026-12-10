#!/usr/bin/env python3
"""s3b_eyes.py - eye transplant, second version (replaces S3.eye_transplant).
v14's right eye is moved as a whole patch (eye + a few px of its own lid skin) by the ECC affine of
registration_r1.json: one Lanczos resample of v14's pixels, clamped to the 3x3 source range (no ringing, no
re-compositing, so the liner keeps v14's own anti-aliasing). The patch alpha is the eye's feature mask dilated 3 px
and feathered, so its edge lies in smooth lid skin, never across a line; the patch skin is gain-matched to the base
skin around it. The left eye is the mirror of the right one about x = 800. r1's old eyes, lid highlights and creases
are erased first (harmonic fill by class). The central lock stays on top.
"""
import os, sys, json
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
from f17lib import load_rgb, luma
import s3_face as S3

AX = 800.0


def warp_v14_eye(v14, l14, A, H, W):
    """v14 patch around its right eye, warped into the target frame (Lanczos, clamped), and its labels (nearest)."""
    yy, xx = np.mgrid[0:H, 0:W]
    Ai = cv2.invertAffineTransform(A)
    mapx = (Ai[0, 0] * xx + Ai[0, 1] * yy + Ai[0, 2]).astype(np.float32)
    mapy = (Ai[1, 0] * xx + Ai[1, 1] * yy + Ai[1, 2]).astype(np.float32)
    out = np.zeros((H, W, 3)); lab = np.zeros((H, W), np.uint8)
    x0, x1, y0, y1 = 790, 935, 220, 310
    sl = (slice(y0, y1), slice(x0, x1))
    mx, my = mapx[sl], mapy[sl]
    for c in range(3):
        ch = v14[..., c].astype(np.float32)
        w = cv2.remap(ch, mx, my, cv2.INTER_LANCZOS4)
        lo = cv2.remap(ndi.minimum_filter(ch, 3), mx, my, cv2.INTER_NEAREST)
        hi = cv2.remap(ndi.maximum_filter(ch, 3), mx, my, cv2.INTER_NEAREST)
        out[sl + (c,)] = np.clip(w, lo, hi)
    lab[sl] = cv2.remap(l14, mx, my, cv2.INTER_NEAREST)
    # source box (v14 coords) -> which target pixels come from inside it
    inb = np.zeros((H, W), bool)
    sx, sy = mapx[sl], mapy[sl]
    inb[sl] = (sx >= 814) & (sx <= 908) & (sy >= 238) & (sy <= 292)
    return out, lab, inb


def eye_features(warped, wlab, inb):
    """Eye pixels of the warped patch: white, iris, liner, lashes and the crease line (dark ink) inside the box,
    not v14's hair."""
    Y = luma(warped)
    eye = np.isin(wlab, [5, 6, 7]) & inb
    ink = (np.isin(wlab, [11, 7]) | (Y < 95)) & inb & ~np.isin(wlab, [2, 13])
    # keep ink connected to the eye or within 9 px of it (crease, lashes); drop far-off strokes
    near = ndi.binary_dilation(eye, iterations=9)
    F = eye | (ink & near)
    # the crease: dark-ish line above the eye (luma well below the lid skin)
    cre = (Y < 150) & inb & near & ~np.isin(wlab, [2, 13])
    F |= cre
    lb, n = ndi.label(F, np.ones((3, 3)))
    if n:
        sz = ndi.sum(np.ones(F.shape), lb, np.arange(1, n + 1))
        F &= ~np.isin(lb, np.nonzero(sz < 12)[0] + 1)
    return F


def mirror(a):
    W = a.shape[1]
    xs = np.arange(W)
    xm = np.rint(2 * AX - xs).astype(int)
    ok = (xm >= 0) & (xm < W)
    out = np.zeros_like(a)
    out[:, xs[ok]] = a[:, xm[ok]]
    return out


def transplant(img, lab, lock, reg_path, v14_path, v14_lab_path, dil=3, feather=1.1):
    H, W = img.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    A = np.array(json.load(open(reg_path))['features']['eye_R']['ecc']['A'], float)
    v14 = load_rgb(v14_path)
    l14 = np.asarray(Image.open(v14_lab_path))
    warped, wlab, inb = warp_v14_eye(v14, l14, A, H, W)
    F = eye_features(warped, wlab, inb)
    core = ndi.binary_dilation(F, iterations=dil) & inb
    core = ndi.binary_fill_holes(core)
    alpha = np.clip(ndi.gaussian_filter(core.astype(np.float32), feather) * 1.25, 0, 1)
    alpha[~ndi.binary_dilation(core, iterations=2)] = 0
    # the patch must not carry v14 hair
    alpha *= ~ndi.binary_dilation(np.isin(wlab, [2, 13]) & inb, iterations=1)
    layR, aR = warped, alpha
    layL, aL = mirror(warped), mirror(alpha)
    wlabL = mirror(wlab)
    FR, FL = F, mirror(F)

    # 1. erase r1's old eyes: eye labels + their ink + lid highlights/creases near them, dilated
    old = np.zeros((H, W), bool)
    for sgn in (-1, 1):
        box = (np.abs(xx - (AX + sgn * 54)) < 46) & (yy > 238) & (yy < 300)
        e = np.isin(lab, [5, 6, 7]) & box
        e = ndi.binary_dilation(e, iterations=3)
        Yl = luma(img)
        # crease band above the eye: anything darker or lighter than smooth skin
        band = ndi.binary_dilation(e, structure=np.array([[0, 1, 0], [0, 1, 0], [0, 0, 0]], bool), iterations=8) & box
        sk = ndi.median_filter(Yl, 9)
        dev = np.abs(Yl - sk) > 14
        old |= e | (band & dev & ~np.isin(lab, [2, 13]))
    old = ndi.binary_dilation(old, iterations=1)
    hole = old & ~lock
    out = S3.fill_split(img, lab, hole, yy) if hole.any() else img.copy()

    # 2. gain-match the patch skin to the base skin around it (smooth multiplicative field per channel)
    def matched(lay, a, wl):
        ring = (a > 0.02) & np.isin(wl, [3, 12, 14, 10]) & (luma(lay) > 110) & ~lock
        g = np.ones((H, W, 3))
        if ring.sum() > 50:
            rv = ring.astype(np.float64)
            den = ndi.gaussian_filter(rv, 7)
            for c in range(3):
                num_b = ndi.gaussian_filter(out[..., c] * rv, 7)
                num_s = ndi.gaussian_filter(lay[..., c] * rv, 7)
                gc = np.where(den > 1e-3, num_b / np.maximum(num_s, 1e-3), 1.0)
                g[..., c] = np.clip(gc, 0.7, 1.4)
        skinish = np.isin(wl, [3, 12, 14, 10])[..., None]
        return np.where(skinish, np.clip(lay * g, 0, 255), lay)
    for lay, a, wl in ((layR, aR, wlab), (layL, aL, wlabL)):
        lm = matched(lay, a, wl)
        aa = (a * ~lock)[..., None]
        out = out * (1 - aa) + lm * aa
    newm = (aR > 0.05) | (aL > 0.05)
    return out, dict(newmask=newm, A=A.tolist(), feat_px=int(F.sum()))


def hull_mask(m, H, W):
    out = np.zeros((H, W), np.uint8)
    pts = np.stack(np.nonzero(m)[::-1], 1).astype(np.int32)
    if len(pts) >= 3:
        cv2.fillConvexPoly(out, cv2.convexHull(pts), 1)
    return out > 0


def transplant3(img, lab, lock, reg_path, v14_path, v14_lab_path, up=9, feather=1.4):
    """Whole-patch transplant: the warped v14 right eye (and its mirror) replaces everything inside a soft hull that
    covers both v14's and r1's eye, liner, wing and lid up to the crease, so r1's old eye needs no erasing and the
    patch edge runs through lid skin only. Patch skin is gain-matched to the base only near the patch edge."""
    H, W = img.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    A = np.array(json.load(open(reg_path))['features']['eye_R']['ecc']['A'], float)
    v14 = load_rgb(v14_path)
    l14 = np.asarray(Image.open(v14_lab_path))
    warped, wlab, inb = warp_v14_eye(v14, l14, A, H, W)
    Yb, Yw = luma(img), luma(warped)
    hairb = np.isin(lab, [2, 13])
    hairw = np.isin(wlab, [2, 13]) & inb
    info = {}
    lays, alphas = [], []
    for sgn in (1, -1):
        boxR = (np.abs(xx - (AX + sgn * 54)) < 50) & (yy > 238) & (yy < 296)
        FR1 = (np.isin(lab, [5, 6, 7]) | (Yb < 90)) & boxR & ~hairb & ~lock
        FR1 = ndi.binary_opening(FR1, iterations=1) | (np.isin(lab, [5, 6]) & boxR)
        if sgn > 0:
            lay, wl, hw, ib = warped, wlab, hairw, inb
        else:
            lay, wl, hw, ib = mirror(warped), mirror(wlab), mirror(hairw), mirror(inb)
        FV = (np.isin(wl, [5, 6, 7]) | (luma(lay) < 90)) & ib & ~np.isin(wl, [2, 13])
        FV = ndi.binary_opening(FV, iterations=1) | (np.isin(wl, [5, 6]) & ib)
        # keep only the eye's own big component(s) (drop strands, freckles)
        U = FR1 | FV
        lb, n = ndi.label(U, np.ones((3, 3)))
        if n:
            sz = ndi.sum(np.ones((H, W)), lb, np.arange(1, n + 1))
            U = np.isin(lb, np.nonzero(sz >= 0.15 * sz.max())[0] + 1)
        Uup = U.copy()
        for k in range(1, up + 1):
            Uup[:-k] |= U[k:]
        hull = hull_mask(Uup, H, W)
        hull = ndi.binary_dilation(hull, iterations=2)
        a = np.clip(ndi.gaussian_filter(hull.astype(np.float32), feather), 0, 1)
        hairsoft = ndi.gaussian_filter((ndi.binary_dilation(hairb | hw, iterations=1)).astype(np.float32), 0.8)
        locksoft = ndi.gaussian_filter(lock.astype(np.float32), 0.6)
        a = a * (1 - np.clip(hairsoft, 0, 1)) * (1 - np.clip(locksoft, 0, 1))
        # gain-match near the patch edge only (ring = where the hull alpha is not 1)
        ring = (a > 0.02) & ~ndi.binary_erosion(hull, iterations=5) & np.isin(wl, [3, 12, 14, 10]) & \
               np.isin(lab, [3, 12, 14, 10]) & (Yw > 100) & (Yb > 100)
        g = np.ones((H, W, 3))
        if ring.sum() > 30:
            rv = ring.astype(np.float64)
            den = ndi.gaussian_filter(rv, 6)
            for c in range(3):
                nb = ndi.gaussian_filter(img[..., c] * rv, 6)
                ns = ndi.gaussian_filter(lay[..., c] * rv, 6)
                g[..., c] = np.where(den > 1e-3, np.clip(nb / np.maximum(ns, 1e-3), 0.75, 1.3), 1.0)
            info['gain_%+d' % sgn] = [float(np.median(g[..., c][ring])) for c in range(3)]
        dIn = ndi.distance_transform_edt(hull)
        wgt = np.clip(1 - (dIn - 2) / 7.0, 0, 1)
        feat = ndi.binary_dilation(FV, iterations=1)
        wgt[feat] = 0
        wgt = ndi.gaussian_filter(wgt, 1.0)
        geff = 1 + (g - 1) * wgt[..., None]
        lays.append(np.clip(lay * geff, 0, 255)); alphas.append(a)
    out = img.copy()
    for lay, a in zip(lays, alphas):
        out = out * (1 - a[..., None]) + lay * a[..., None]
    newm = (alphas[0] > 0.05) | (alphas[1] > 0.05)
    info.update(newmask=newm, A=A.tolist())
    return out, info
