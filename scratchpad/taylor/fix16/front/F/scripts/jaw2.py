"""jaw2.py - F: symmetric V jaw, drawn as one fitted stroke (replaces B's jaw.py).

After the warp the face outline already follows the target curve (build_field.py,
JAW_MODE A: v14's own clean image-left jaw line, made symmetric). This step:
 1. MIRROR (x 801..852): everything outside the image-right jaw takes the exact pixels
    of its mirror on the image-left (x -> 1600 - x, whole pixels): neck skin, the neck
    line and its junction, the hair beside the neck. The old black wedge goes with it.
 2. CORNER FILL (x 849..892): between the new jaw line and the hair below the old
    wedge, the hair is moved up by a smooth vertical-only warp, per column, at 4x
    with a clamp to the local source range. Hair strands here run down, so a vertical
    stretch only lengthens them; it does not widen a line or smear across strands.
 3. STROKE: one fitted stroke along the target curve, from under the lock on the left,
    through the chin flat, up to the right cheek. Its cross profile is measured from
    v14: the image-left jaw (x 745-792, y 362-402, lilac rim on the skin side) and the
    image-right cheek outline (y 286-322). The right part blends cheek -> jaw along its
    arc, so the width tapers 1.6 -> 1.25 px and the rim fades in, with no sudden stop.
    Ink is composited over the real background with a 1 px edge ramp (anti-aliased).
 4. The lock is put back on top (its own warped pixels, matte from its colour).
Nothing is generated. All pixels are v14's own (moved) or the measured v14 profile.
"""
import math

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

from common import luma, AXIS, V14B, load
import build_field as BF
from stroke_A import measure_profile, densify

XM = 852            # mirror columns 801..XM (source 1600-x >= 748: clean, no lock)
FEATHER = 4
YM = 436
R_START_Y = float(__import__('os').environ.get('JAW_R_START', '316'))
L_START_Y = 351.0   # the left stroke starts under the lock
LOCK_SEED = (733, 352)


def skinish(a):
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    return (R - G >= 30) & (R - B >= 45) & (luma(a) >= 60)


def path_curve():
    """One polyline: left curve (from under the lock) -> chin -> right curve (up to R_START_Y)."""
    curves, _, _ = BF.target_curves()
    L = curves['face_L']
    L = L[L[:, 1] >= L_START_Y - 4]
    R = L.copy()
    R[:, 0] = 2 * AXIS - L[:, 0]
    Rfull = curves['face_R']
    Rtop = Rfull[(Rfull[:, 1] >= R_START_Y) & (Rfull[:, 1] < L[0, 1])]
    Rpart = np.vstack([Rtop, R])[::-1]            # from the chin up
    P = np.vstack([L[:-1], Rpart])
    # drop duplicate chin points
    keep = np.r_[True, np.hypot(*np.diff(P, axis=0).T) > 1e-6]
    P = P[keep]
    # light smoothing of the polyline (keeps the chin flat and the V)
    return densify(P, 0.2)


def curve_field(c, pts, face_sign=+1):
    """Signed distance (positive = face side), arc length, end flag for points (N, 2)."""
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    nrm = np.stack([t[:, 1], -t[:, 0]], 1) * face_sign
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    tree = cKDTree(c)
    _, idx = tree.query(pts)
    d = ((pts - c[idx]) * nrm[idx]).sum(1)
    end = (idx == 0) | (idx == len(c) - 1)
    return d, seg[idx], end, seg[-1]


def profiles():
    """Measured v14 profiles: jaw (L, y 362-402) and right cheek outline (y 286-322)."""
    a = load(V14B)
    FL = np.array(BF.LM['face_L']); FR = np.array(BF.LM['face_R'])
    cj, pj = measure_profile(a, FL[(FL[:, 1] >= 362) & (FL[:, 1] <= 402)], (745, 358, 795, 406), +1, -6, 6, 0.25)
    cc, pc = measure_profile(a, FR[(FR[:, 1] >= 286) & (FR[:, 1] <= 322)], (875, 282, 905, 326), -1, -6, 6, 0.25)
    return dict(jaw=(cj, pj, -1.25), cheek=(cc, pc, -1.75))


def render_stroke(out, c, prof, box, w_cheek_fn, alpha_fn, ss=1):
    """Paint the stroke. For each pixel: d (face side +). Outer side: ink alpha ramps over
    1 px around the profile's outer ink edge and is composited over the existing pixel.
    Face side (d >= -0.5): the profile colour, blended back to the existing skin by d 3..4.5."""
    x0, y0, x1, y1 = box
    yy, xx = np.mgrid[y0:y1, x0:x1]
    P = np.stack([xx.ravel(), yy.ravel()], 1).astype(np.float64)
    d, s, end, Ltot = curve_field(c, P, +1)
    wc = w_cheek_fn(s)                       # 1 = cheek profile, 0 = jaw profile
    al = alpha_fn(s) * (~end)
    cj, pj, ej = prof['jaw']; cc, pc, ec = prof['cheek']
    eo = wc * ec + (1 - wc) * ej             # outer ink edge (50 %)
    ink = 0.5 * (pj[(cj > -1.1) & (cj < -0.5)].mean(0) + pc[(cc > -1.4) & (cc < -0.6)].mean(0))
    colj = np.stack([np.interp(d, cj, pj[:, k]) for k in range(3)], -1)
    colc = np.stack([np.interp(d, cc, pc[:, k]) for k in range(3)], -1)
    col = colj * (1 - wc[:, None]) + colc * wc[:, None]
    sub = out[y0:y1, x0:x1].reshape(-1, 3)
    a_out = np.clip((d - (eo - 0.5)) / 1.0, 0, 1)            # outer edge ramp
    res = sub.copy()
    outer = d < -0.5
    res[outer] = sub[outer] * (1 - a_out[outer, None]) + ink * a_out[outer, None]
    inner = ~outer
    b = np.clip((4.5 - d) / 1.5, 0, 1)                         # back to the skin by d 4.5
    res[inner] = sub[inner] * (1 - b[inner, None]) + col[inner] * b[inner, None]
    res = sub * (1 - al[:, None]) + res * al[:, None]
    out = out.copy()
    out[y0:y1, x0:x1] = res.reshape(y1 - y0, x1 - x0, 3)
    A = np.zeros(out.shape[:2]); A[y0:y1, x0:x1] = (al * ((d > eo - 1.0) & (d < 4.5))).reshape(y1 - y0, x1 - x0)
    return out, A


def lock_matte(img):
    """The hair lock where it crosses the image-left jaw: light hair flood-filled from a seed,
    plus its black edge lines (2 px), never skin."""
    x0, y0, x1, y1 = 712, 326, 752, 376
    sub = img[y0:y1, x0:x1]
    Y = luma(sub)
    R, G, B = sub[..., 0], sub[..., 1], sub[..., 2]
    light = (Y > 175) & ((R - B) < 75)
    lab, n = ndi.label(light)
    sl = lab[LOCK_SEED[1] - y0, LOCK_SEED[0] - x0]
    m = lab == sl if sl else np.zeros_like(light)
    m = ndi.binary_closing(m, iterations=1)
    edge = ndi.binary_dilation(m, iterations=3) & (Y < 120)
    m = m | edge
    m = m | (ndi.binary_dilation(m, iterations=1) & ~skinish(sub))
    full = np.zeros(img.shape[:2], bool)
    full[y0:y1, x0:x1] = m
    return full


def corner_fill(out, c, info):
    """Vertical-only warp of the hair below the old wedge up to the new jaw line, x 849..892."""
    Y = luma(out)
    H, W = Y.shape
    # face-side distance of every pixel in the region, from the path
    x0, y0, x1, y1 = 846, 300, 896, 440
    yy, xx = np.mgrid[y0:y1, x0:x1]
    d, s, end, _ = curve_field(c, np.stack([xx.ravel(), yy.ravel()], 1).astype(float), +1)
    D = np.full((H, W), 99.0); D[y0:y1, x0:x1] = d.reshape(y1 - y0, x1 - x0)
    sub = out[y0:y1, x0:x1]
    dark = luma(sub) < 80
    wedge = ndi.binary_opening(dark, structure=np.ones((5, 5)))
    wedge = ndi.binary_dilation(wedge, iterations=2)
    skin_out = skinish(sub) & (D[y0:y1, x0:x1] < -0.5)
    skin_out = ndi.binary_dilation(skin_out, iterations=1)
    junk = (wedge | skin_out) & (D[y0:y1, x0:x1] < 1.0)
    cols = np.arange(845, 886)
    t = np.full(len(cols), np.nan); b = np.full(len(cols), np.nan)
    for i, x in enumerate(cols):
        colD = D[:, x]
        rows = np.nonzero((colD < -0.75) & (np.arange(H) >= R_START_Y + 8) & (np.arange(H) < 420))[0]
        if not len(rows):
            continue
        t[i] = rows[0]
        j = np.nonzero(junk[:, x - x0])[0] + y0
        j = j[(j >= t[i] - 2) & (j < 420)]
        b[i] = (j.max() + 1) if len(j) else t[i]
    ok = ~np.isnan(t)
    b = ndi.maximum_filter1d(np.where(ok, b, -1), 5)
    b = ndi.gaussian_filter1d(b.astype(float), 1.5)
    b = np.where(ok, np.maximum(b, t), np.nan)
    A = 426.0
    res = out.copy()
    sc = 4
    used = []
    for i, x in enumerate(cols):
        if not ok[i] or b[i] - t[i] < 0.5:
            continue
        ti, bi = t[i], b[i]
        ya, yb = int(math.floor(ti)), int(A)
        src = out[ya - 6:yb + 8, x].astype(np.float32)
        up = cv2.resize(src[:, None, :], (1, src.shape[0] * sc), interpolation=cv2.INTER_LANCZOS4)[:, 0, :]
        ys = np.arange(ya, yb, dtype=np.float64)
        sr = (bi + 1.0) + (ys - ti) * ((A - (bi + 1.0)) / (A - ti))
        s4 = ((sr - (ya - 6)) + 0.5) * sc - 0.5
        vals = np.stack([np.interp(s4, np.arange(up.shape[0]), up[:, k]) for k in range(3)], -1)
        r0 = np.clip(np.floor(sr - (ya - 6)).astype(int), 0, src.shape[0] - 2)
        vals = np.clip(vals, np.minimum(src[r0], src[r0 + 1]), np.maximum(src[r0], src[r0 + 1]))
        sel = ys >= ti - 1
        tgt = res[ya:yb, x]
        tgt[sel] = vals[sel]
        res[ya:yb, x] = tgt
        used.append([int(x), round(float(ti), 1), round(float(bi), 1)])
    info['corner_cols'] = used[::4]
    return res


def chin_clean(out, c, info):
    """Left of the axis under the chin, v14 still has the start of its chin flat and the
    wedge tip (x 795-800, y 405-411). Outside the new line (d < -1.5) those pixels take
    the neck skin of the same column a little lower (v14's own plain neck skin)."""
    res = out.copy()
    x0, y0, x1, y1 = 786, 400, 801, 416
    yy, xx = np.mgrid[y0:y1, x0:x1]
    d, s, end, _ = curve_field(c, np.stack([xx.ravel(), yy.ravel()], 1).astype(float), +1)
    d = d.reshape(yy.shape)
    n = 0
    for j, x in enumerate(range(x0, x1)):
        ref = np.median(out[417:423, x], axis=0)
        for i, y in enumerate(range(y0, y1)):
            if d[i, j] < -1.5 and np.abs(out[y, x] - ref).max() > 6:
                w = np.clip((-1.5 - d[i, j]) / 1.0, 0, 1)
                res[y, x] = out[y, x] * (1 - w) + ref * w
                n += 1
    info['chin_clean_px'] = n
    return res


def mirror_right(out, c):
    """x 801..XM: pixels outside the face (d < 2) take their left mirror; feathered."""
    res = out.copy()
    x0, y0, x1, y1 = 801, 330, XM + 1, YM + 1
    yy, xx = np.mgrid[y0:y1, x0:x1]
    d, s, end, _ = curve_field(c, np.stack([xx.ravel(), yy.ravel()], 1).astype(float), +1)
    d = d.reshape(yy.shape)
    w = np.clip((2.0 - d) / 1.5, 0, 1)                       # outside the face, 2 px into it
    w *= np.clip((YM - yy) / 6.0, 0, 1)
    src = out[y0:y1, (1600 - xx[0])]
    res[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - w[..., None]) + src * w[..., None]
    return res


def rebuild(out, a, kind):
    info = {}
    c = path_curve()
    prof = profiles()
    lock = lock_matte(out)
    lock_px = out[lock].copy()
    out = chin_clean(out, c, info)
    Mi = mirror_right(out, c)
    S = corner_fill(out, c, info)
    # combine: mirror up to x 848, ramp to the corner fill over x 849..852, fill beyond
    xs = np.arange(out.shape[1])
    wS = np.clip((xs - (XM - FEATHER)) / float(FEATHER), 0, 1)[None, :, None]
    out = Mi * (1 - wS) + S * wS
    out[:, :801] = Mi[:, :801]
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    Ltot = seg[-1]
    # arc position of the chin (x = 800) and of the right start
    ichin = int(np.argmin(np.abs(c[:, 0] - AXIS) + np.abs(c[:, 1] - 405.4)))
    s_chin = seg[ichin]
    BLEND = 46.0                              # arc length over which the right part goes cheek -> jaw

    def w_cheek(s):
        w = np.clip((s - (Ltot - BLEND)) / BLEND, 0, 1)
        return w * w * (3 - 2 * w)

    def alpha(s):
        a0 = np.clip(s / 4.0, 0, 1)                          # fade in under the lock
        a1 = np.clip((Ltot - s) / 6.0, 0, 1)                 # fade into the existing right cheek ink
        return a0 * a1

    out, A = render_stroke(out, c, prof, (700, 300, 900, 416), w_cheek, alpha)
    # lock back on top
    out[lock] = lock_px
    info['path_len'] = round(float(Ltot), 1)
    info['chin_arc'] = round(float(s_chin), 1)
    info['lock_px'] = int(lock.sum())
    info['path'] = [[round(float(p[0]), 1), round(float(p[1]), 1)] for p in c[::60]]
    return out, info
