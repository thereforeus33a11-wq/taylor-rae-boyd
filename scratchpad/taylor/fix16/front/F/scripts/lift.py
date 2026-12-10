"""lift.py - lift the small marks off v14's skin so they can be moved without resampling.

Lifted: freckle dots (face), the nose marks (stroke, nostril dash, highlight), the mouth line.
Each lifted mark is stored as a delta layer: delta = v14 - skin, where `skin` is the
local skin colour under it (filled from the surrounding skin by normalised Gaussian
averaging). v14_clean = v14 with the marks replaced by that skin.
Nothing is generated: the marks are v14's own pixels, and the fill is a local average.
"""
import cv2
import numpy as np
from scipy import ndimage as ndi

from common import luma
from build_field import poly_mask, NOSE_POLY, MOUTH_POLY

# Face skin region where freckles are searched (v14 coordinates).
FRECKLE_POLY = [(700, 280), (760, 284), (800, 283), (850, 283), (892, 276), (898, 300), (897, 345),
                (860, 352), (800, 345), (760, 352), (715, 350), (705, 320)]


def skinish(a):
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    return (R - G >= 30) & (R - B >= 45) & (luma(a) >= 60)


def fill_skin(img, hole, valid, sigmas=(1.5, 2.5, 4.0, 7.0)):
    """Replace `hole` pixels by the Gaussian-weighted mean of nearby `valid` pixels."""
    out = img.copy()
    todo = hole.copy()
    w0 = (valid & ~hole).astype(np.float64)
    for s in sigmas:
        den = cv2.GaussianBlur(w0, (0, 0), s)
        ok = todo & (den > 0.15)
        if ok.any():
            for k in range(3):
                num = cv2.GaussianBlur(img[..., k] * w0, (0, 0), s)
                out[..., k][ok] = (num / np.maximum(den, 1e-9))[ok]
        todo &= ~ok
        if not todo.any():
            break
    return out


def detect_dots(a, region, min_diff=7.0, max_area=60, max_dim=12):
    """Small darker reddish spots on skin inside `region`. Returns label image and list."""
    u8 = np.clip(a, 0, 255).astype(np.uint8)
    bg = np.stack([cv2.medianBlur(np.ascontiguousarray(u8[..., k]), 11) for k in range(3)], -1).astype(np.float64)
    Y, bY = luma(a), luma(bg)
    diff = bY - Y
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    sk_bg = skinish(bg)
    reddish = (R - G >= 18) & (R > B)
    cand = region & (diff >= min_diff) & sk_bg & reddish & (Y >= 40)
    lab, n = ndi.label(cand, structure=np.ones((3, 3)))
    keep = np.zeros(n + 1, bool)
    near_ink = ndi.binary_dilation(Y < 75, iterations=2)
    dots = []
    for i, sl in enumerate(ndi.find_objects(lab)):
        m = lab[sl] == i + 1
        area = int(m.sum())
        hgt, wid = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if area > max_area or max(hgt, wid) > max_dim:
            continue
        yy, xx = np.nonzero(m)
        if near_ink[sl][m].any():
            continue                       # part of an ink line's soft edge, not a dot
        if area >= 4:
            ev = np.linalg.eigvalsh(np.cov(np.stack([xx, yy]).astype(float)) + 1e-3 * np.eye(2))
            if np.sqrt(ev[1] / ev[0]) > 3.5:
                continue
        keep[i + 1] = True
        dots.append(dict(id=i + 1, x=float(xx.mean() + sl[1].start), y=float(yy.mean() + sl[0].start), area=area,
                         contrast=float(diff[sl][m].mean())))
    lab = np.where(keep[lab], lab, 0)
    return lab, dots


def mark_mask(a, poly, thr=6.0, grow=1):
    """Pixels inside poly that differ from the local skin (darker or lighter)."""
    pm = poly_mask(poly)
    sk = skinish(a)
    # local skin estimate from skin pixels around, excluding strongly different ones
    Y = luma(a)
    u8 = np.clip(a, 0, 255).astype(np.uint8)
    bg = np.stack([cv2.medianBlur(np.ascontiguousarray(u8[..., k]), 15) for k in range(3)], -1).astype(np.float64)
    d = np.abs(Y - luma(bg))
    cd = np.abs(a - bg).max(-1)
    m = pm & ((d >= thr) | (cd >= thr * 1.5))
    m = ndi.binary_dilation(m, iterations=grow) & pm
    return m


def lift_all(a):
    """Return v14_clean, layers dict {'dots': (lab, dots), 'nose': mask, 'mouth': mask}."""
    region = poly_mask(FRECKLE_POLY)
    lab, dots = detect_dots(a, region)
    dotm = ndi.binary_dilation(lab > 0, iterations=1) & region
    nose = mark_mask(a, NOSE_POLY, thr=5.0)
    mouth = mark_mask(a, MOUTH_POLY, thr=5.0)
    hole = dotm | nose | mouth
    valid = skinish(a) & ~ndi.binary_dilation(luma(a) < 90, iterations=1)
    clean = fill_skin(a, hole, valid)
    # grown labels so each dot carries its 1-px soft rim
    glab = lab.copy()
    for _ in range(1):
        g = ndi.grey_dilation(glab, size=(3, 3))
        glab = np.where((glab == 0) & dotm, g, glab)
    return clean, dict(dot_lab=glab, dots=dots, nose=nose, mouth=mouth, hole=hole)
