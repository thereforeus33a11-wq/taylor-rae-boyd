#!/usr/bin/env python3
"""build_field.py - landmark warp field for the front head (artist B).

Builds control-point pairs (v14 source point -> square-on target point) and fits
thin-plate splines both ways:
  backward map  target -> source  (used to render: out(t) = v14(src(t)))
  forward  map  source -> target  (used to re-place freckle dots and landmarks)

Control points (all in v14 image coordinates):
  EYE BAND (one rigid group): both eyes, both brows and the hair strands between
     them. Rotation +ROLL about the iris midpoint (801.0, 270.6), then a shift so
     the iris midpoint lands on x = 800. One group, so the lock strands that
     cross the inner corner of the image-left eye move with the eyes and do not
     bend there.
  R IRIS (sub-group): the image-right iris and the lid segments right above and
     below it get an extra small shift (IRIS_R_SHIFT) so the iris sits in the
     middle of its opening (gaze at the viewer). The corners do not move.
  NOSE (rigid): translation so the nose tip lands on the centre line.
  MOUTH (rigid): rotation to level it, translation to centre it.
  OUTLINE: each v14 outline point (skin-side edge) goes to the symmetric target
     outline at the same face-frame height (measure/target_outline.csv,
     half_target), with a +-3 px band along the normal moving the same way.
  ANCHORS (zero motion): the allowed-mask boundary, the outer hair silhouette
     (optional crown shift instead), the neck lines and the neck below y 430.
Writes work/field.npz with dense maps over the CROP and work/ctrl_points.json.
"""
import csv
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa

LM = jload(LM14)
ROLL = 4.99                       # deg, + = clockwise on screen (levels the eye line)
PIV = (801.0, 270.6)              # iris midpoint
EYE_SHIFT = (-1.0, 0.0)           # iris midpoint to x = 800
IRIS_R_SHIFT = (-2.0, 0.0)        # extra shift of the R iris inside its opening
NOSE_T = (10.5, -1.2)             # nose tip (789.5, 329.5) -> (800.0, 328.3)
MOUTH_C = (813.0, 355.65)         # mouth centre in v14
MOUTH_TC = (800.0, 356.4)         # target mouth centre
MOUTH_ROT = 6.70                  # deg, levels the mouth line
CROWN_SHIFT = float(os.environ.get('CROWN_SHIFT', '-20'))  # px at the skull top (- = left); centres the crown (x 820 -> 800)

# Group polygons in v14 coordinates.
EYE_POLY = [(693, 259), (698, 246), (704, 232), (716, 223), (760, 221), (790, 221), (812, 223),
            (850, 215), (892, 219), (904, 237), (903, 251), (893, 258), (884, 266), (878, 278),
            (866, 284), (840, 286), (820, 283), (805, 285), (790, 287), (770, 287), (755, 291),
            (732, 291), (722, 285), (716, 274), (704, 264)]
IRIS_R_BOX = (836, 251, 870, 281)          # x0, y0, x1, y1 (moves by IRIS_R_SHIFT)
IRIS_R_PIN = [(818, 274), (822, 270), (824, 278), (876, 257), (879, 262), (873, 266), (881, 252)]
NOSE_POLY = [(781, 301), (791, 299), (797, 310), (809, 316), (811, 327), (803, 335), (786, 337), (781, 322)]
NECK_TOP_DY = float(os.environ.get('NECK_TOP_DY', '4.0'))
LOCK_Y = (333, 364)               # v14 rows where the lock hides the L outline (plus margin)
MOUTH_POLY = [(787, 350), (805, 346), (839, 347), (840, 358), (825, 362), (789, 364)]


def rot(p, deg, c):
    a = math.radians(deg)
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a))


def T_eye(p):
    q = rot(p, ROLL, PIV)
    return (q[0] + EYE_SHIFT[0], q[1] + EYE_SHIFT[1])


def T_nose(p):
    return (p[0] + NOSE_T[0], p[1] + NOSE_T[1])


def T_mouth(p):
    q = rot(p, MOUTH_ROT, MOUTH_C)
    return (q[0] - MOUTH_C[0] + MOUTH_TC[0], q[1] - MOUTH_C[1] + MOUTH_TC[1])


def poly_mask(poly, shape=(2528, 1696)):
    im = Image.new('L', (shape[1], shape[0]), 0)
    ImageDraw.Draw(im).polygon(poly, fill=1)
    return np.asarray(im) > 0


def grid_in(m, step):
    ys, xs = np.nonzero(m)
    sel = (ys % step == 0) & (xs % step == 0)
    return np.stack([xs[sel], ys[sel]], 1).astype(float)


def boundary_pts(m, step):
    cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    out = []
    for c in cs:
        c = c[:, 0, :].astype(float)
        out.extend(c[::step].tolist())
    return np.array(out)


def face_frame(p):
    a = math.radians(ROLL)
    x, y = p[0] - PIV[0], p[1] - PIV[1]
    return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))


# Near the eyes the outline keeps each side's own (de-rolled) half-width, so the rigid
# eye band and the outline below it do not pull the temple strands sideways; from
# face-frame v SYM_V[0] to SYM_V[1] it blends into the symmetric mean (MEASURE target).
SYM_V = tuple(float(v) for v in os.environ.get('SYM_V', '2,12').split(','))   # F: was (30, 52) in B


# F (1b): V jaw. Below the cheek the target is v14's own clean image-left jaw line in the
# image frame (as in A/scripts/s2_jaw.py outline_L()): a straight-ish V into a short blunt
# chin flat at y 405. It blends in from the symmetric cheek target over JAW_Y (smoothstep).
JAW_MODE = os.environ.get('JAW_MODE', 'A')
JAW_Y = tuple(float(v) for v in os.environ.get('JAW_Y', '305,352').split(','))


def hermite_x(p0, p1, m0, m1, n=60):
    y0, y1 = p0[1], p1[1]
    h = y1 - y0
    t = np.linspace(0, 1, n)
    x = ((2 * t**3 - 3 * t**2 + 1) * p0[0] + (t**3 - 2 * t**2 + t) * h * m0
         + (-2 * t**3 + 3 * t**2) * p1[0] + (t**3 - t**2) * h * m1)
    return np.stack([x, y0 + t * h], 1)


def outline_A():
    """v14's image-left outline (skin-side edge) in the image frame, cheek to chin centre."""
    FL = LM['face_L']
    top = [[712.2, 282.0], [712.8, 287.0]] + [p for p in FL if p[1] <= 336]
    hid = hermite_x([723.8, 336.0], [742.3, 360.0], 0.30, 1.0).tolist()[1:-1]
    jaw = [p for p in FL if 360 <= p[1] <= 399.5]
    chin = [[792.0, 401.0], [794.4, 402.9], [796.6, 404.4], [798.4, 405.2], [800.0, 405.4]]
    return np.array(top + hid + jaw + chin, float)


def half_A(y):
    c = outline_A()
    return AXIS - np.interp(y, c[:, 1], c[:, 0])


def target_curves():
    """Target outline polylines (image coords), top to chin."""
    rows = list(csv.DictReader(open(os.path.join(FRONT, 'measure', 'target_outline.csv'))))
    Y = np.array([float(r['y_target']) for r in rows])
    V = np.array([float(r['v']) for r in rows])
    H = np.array([float(r['half_target']) for r in rows])
    HL = np.array([float(r['half_L']) for r in rows])
    HR = np.array([float(r['half_R']) for r in rows])
    w = np.clip((V - SYM_V[0]) / (SYM_V[1] - SYM_V[0]), 0, 1)
    w = w * w * (3 - 2 * w)
    chin_y = PIV[1] + face_frame(LM['chin'])[1]
    curves = {}
    for side, sg, Hs in (('face_L', -1, HL), ('face_R', 1, HR)):
        hh = w * H + (1 - w) * Hs
        # above the csv's first row: de-rolled v14 outline, made symmetric (F, 1a)
        top = []
        for p in LM[side]:
            u, v = face_frame(p)
            if PIV[1] + v < Y[0] - 0.5:
                wt = np.clip((v - SYM_V[0]) / (SYM_V[1] - SYM_V[0]), 0, 1)
                wt = wt * wt * (3 - 2 * wt)
                top.append((AXIS + sg * (wt * H[0] + (1 - wt) * abs(u)), PIV[1] + v))
        top = sorted(top, key=lambda q: q[1])
        if JAW_MODE == 'A':
            yy = np.arange(Y[0], 400.01, 2.0)
            hc = np.interp(yy, Y, hh)
            wj = np.clip((yy - JAW_Y[0]) / (JAW_Y[1] - JAW_Y[0]), 0, 1)
            wj = wj * wj * (3 - 2 * wj)
            h = (1 - wj) * hc + wj * half_A(yy)
            body = [(AXIS + sg * hv, yv) for hv, yv in zip(h, yy)]
            body += [(AXIS + sg * float(half_A(401.0)), 401.0), (AXIS + sg * float(half_A(402.9)), 402.9)]
            pts = top + body + [(AXIS + sg * 3.4, 404.4), (AXIS + sg * 1.6, 405.2), (AXIS, 405.4)]
        else:
            pts = top + [(AXIS + sg * h, y) for h, y in zip(hh, Y)] + [(AXIS + sg * 4.0, chin_y), (AXIS, chin_y)]
        curves[side] = np.array(pts, float)
    return curves, Y, H


def _arc(c):
    return np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]


def _proj(c, p):
    """Arc-length coordinate of the closest point on polyline c to p."""
    d = _arc(c)
    best, bs = 1e9, 0.0
    for i in range(len(c) - 1):
        a, b = c[i], c[i + 1]
        ab = b - a
        L2 = ab @ ab
        t = np.clip(((p - a) @ ab) / max(L2, 1e-9), 0, 1)
        q = a + t * ab
        dist = np.hypot(*(p - q))
        if dist < best:
            best, bs = dist, d[i] + t * np.sqrt(L2)
    return bs


def _at(c, s):
    d = _arc(c)
    return np.array([np.interp(s, d, c[:, 0]), np.interp(s, d, c[:, 1])])


# Outline correspondence: near the eyes a v14 outline point goes to the target point at
# the same face-frame height (consistent with the rigid eye band, no shear there);
# lower down it goes to the closest target point (smallest move, no sliding along the
# jaw, so the neck below is not dragged sideways). Blend between y 305 and 340.
BLEND_Y = (305.0, 340.0)


def outline_pairs():
    curves, Y, H = target_curves()
    V = Y - PIV[1]
    src, dst = [], []
    for side, sg in (('face_L', -1), ('face_R', 1)):
        C = curves[side]
        pts = np.array(LM[side], float)
        d = _arc(pts)
        ss = np.arange(0, d[-1] - 1.0, 3.0)
        P = np.stack([np.interp(ss, d, pts[:, 0]), np.interp(ss, d, pts[:, 1])], 1)
        for i, p in enumerate(P):
            u, v = face_frame(p)
            if v < V[0] - 6:
                continue
            if side == 'face_L' and LOCK_Y[0] <= p[1] <= LOCK_Y[1]:
                continue          # hidden under the hair lock: let the spline interpolate
            h = float(np.interp(PIV[1] + v, C[:-2, 1], np.abs(C[:-2, 0] - AXIS)))
            t_ff = np.array([AXIS + sg * h, PIV[1] + v])
            s_ff = _proj(C, t_ff)
            s_np = _proj(C, p)
            w = np.clip((p[1] - BLEND_Y[0]) / (BLEND_Y[1] - BLEND_Y[0]), 0, 1)
            w = w * w * (3 - 2 * w)
            t = _at(C, (1 - w) * s_ff + w * s_np)
            j0, j1 = max(i - 1, 0), min(i + 1, len(P) - 1)
            tg = P[j1] - P[j0]
            tg = tg / (np.hypot(*tg) + 1e-9)
            n = np.array([tg[1], -tg[0]])
            if n[0] * sg < 0:
                n = -n
            dd = t - p
            for k in (-3.0, 0.0, 3.0):
                q = p + k * n
                src.append(q.tolist())
                dst.append((q + dd).tolist())
    return np.array(src), np.array(dst)


def silhouette_mask(path):
    a = load(path)
    return np.abs(a - 201.4).max(-1) > 7


# ---- F (1c): hair silhouette targets -------------------------------------------------
SIL_MODE = os.environ.get('SIL_MODE', 'targets')
SIL_BAND = tuple(float(v) for v in os.environ.get('SIL_BAND', '-4,0,4,8').split(','))
# outer-ink half-widths from x 800 (PICK.md step 1c table)
# The PICK table asked L 133/142/146/150 at y 180/220/250/280. v14's image-left hair band
# beside the eye is only 13-17 px wide at y 220-250, so 142/146 would stretch it 2x
# (measured: car_log ratio 1.9-2.1). Capped where the band can take it (ratio <= ~1.35).
SIL_TL = ([100, 140, 180, 220, 250, 280, 310, 340, 370],
          [77, 120, 133, 138.5, 141, 147, 155, 159, 162])
SIL_TR = ([100, 140, 180, 220, 250, 280, 310, 340, 370, 400, 430],
          [75, 121, 138, 149.6, 158.2, 166.8, 175.4, 183.9, 192.4, 201, 209])
SIL_SCALE_R = float(os.environ.get('SIL_SCALE_R', '1.0'))   # 1 = full table pull-in
SIL_SCALE_L = float(os.environ.get('SIL_SCALE_L', '1.0'))


def v14_ink_halfwidths():
    """Per-row outer-ink half-widths of v14's hair silhouette (smoothed), rows 60..445."""
    a = load(V14B)
    Y = luma(a)
    rows = np.arange(60, 446)
    hl, hr = [], []
    for y in rows:
        bg = np.abs(a[y, 600:1060] - 201.4).max(-1) > 7
        xs = np.nonzero(bg)[0]
        l = r = np.nan
        if len(xs):
            xl, xr = xs[0] + 600, xs[-1] + 600
            for x in range(xl, xl + 16):
                if Y[y, x] < 90:
                    l = 800 - x; break
            for x in range(xr, xr - 16, -1):
                if Y[y, x] < 90:
                    r = x - 800; break
        hl.append(l); hr.append(r)
    hl, hr = np.array(hl, float), np.array(hr, float)
    for h in (hl, hr):
        ok = ~np.isnan(h)
        h[~ok] = np.interp(rows[~ok], rows[ok], h[ok])
        h[:] = ndi.median_filter(h, 5, mode='nearest')
        h[:] = ndi.gaussian_filter1d(h, 1.5, mode='nearest')
    return rows, hl, hr


def sil_shift_tables():
    from scipy.interpolate import PchipInterpolator
    rows, hl, hr = v14_ink_halfwidths()
    TL = PchipInterpolator(*SIL_TL)(np.clip(rows, 100, 370))
    TR = PchipInterpolator(*SIL_TR)(np.clip(rows, 100, 430))
    dL = -(TL - hl) * SIL_SCALE_L          # x displacement of the L outline
    dR = (TR - hr) * SIL_SCALE_R
    # crown (y < 100): the B shift of -20 px; fade the L shift out below y 370, the R below 430
    dL = np.where(rows < 100, -20.0, dL)
    dR = np.where(rows < 100, -20.0, dR)
    fL = np.clip((385 - rows) / 15.0, 0, 1)
    fR = np.clip((440 - rows) / 10.0, 0, 1)
    dL = dL * np.where(rows > 370, fL, 1.0)
    dR = dR * np.where(rows > 430, fR, 1.0)
    dL = ndi.gaussian_filter1d(dL, 2.0, mode='nearest')
    dR = ndi.gaussian_filter1d(dR, 2.0, mode='nearest')
    return rows, dL, dR


def sil_shift(p, T):
    rows, dL, dR = T
    y = float(np.clip(p[1], rows[0], rows[-1]))
    if p[1] < 100:
        return -20.0
    return float(np.interp(y, rows, dL if p[0] < AXIS else dR))


def contour_normals(m, P, r=3):
    """Unit inward normals (into the mask m) at contour points P, from the distance field gradient."""
    d = ndi.distance_transform_edt(m) - ndi.distance_transform_edt(~m)
    d = ndi.gaussian_filter(d, 1.5)
    gy, gx = np.gradient(d)
    out = []
    for x, y in P:
        g = np.array([gx[int(y), int(x)], gy[int(y), int(x)]])
        n = g / (np.hypot(*g) + 1e-9)
        out.append(n)
    return np.array(out)


def build(step_group=4, smooth=0.0):
    src, dst, tag = [], [], []

    def add(S, D, t):
        for s, d in zip(S, D):
            src.append(list(s)); dst.append(list(d)); tag.append(t)

    # eye band
    em = poly_mask(EYE_POLY)
    P = np.vstack([grid_in(em, step_group), boundary_pts(em, 3)])
    ib = IRIS_R_BOX
    inbox = (P[:, 0] >= ib[0]) & (P[:, 0] <= ib[2]) & (P[:, 1] >= ib[1]) & (P[:, 1] <= ib[3])
    # keep a free ring of 3 px around the iris box (lets the white stretch)
    ring = (P[:, 0] >= ib[0] - 6) & (P[:, 0] <= ib[2] + 6) & (P[:, 1] >= ib[1] - 4) & (P[:, 1] <= ib[3] + 4) & ~inbox
    D = np.array([T_eye(p) for p in P])
    D[inbox] += np.array(IRIS_R_SHIFT)
    keep = ~ring
    add(P[keep], D[keep], 'eye')
    pins = np.array(IRIS_R_PIN, float)
    add(pins, [T_eye(p) for p in pins], 'eye_pin')
    # nose and mouth are NOT warped: they are lifted as layers and pasted (render.py).
    # Their skin is filled first, so here they need no control points.
    if os.environ.get('NM_GROUPS') == '1':
      nm = poly_mask(NOSE_POLY)
      P = np.vstack([grid_in(nm, 3), boundary_pts(nm, 2)])
      add(P, [T_nose(p) for p in P], 'nose')
      mm = poly_mask(MOUTH_POLY)
      P = np.vstack([grid_in(mm, 3), boundary_pts(mm, 2)])
      add(P, [T_mouth(p) for p in P], 'mouth')
    # outline
    S, D = outline_pairs()
    add(S, D, 'outline')
    # anchors: allowed-mask boundary
    M = mask()
    P = boundary_pts(M, 6)
    add(P, P, 'mask_edge')
    # neck (lines and the neck below the jaw)
    P = [(x, y) for y in range(408, 486, 6) for x in (756.5, 843.5)]
    P += [(x, y) for y in range(436, 486, 8) for x in range(764, 840, 10)]
    P = np.array(P, float)
    add(P, P, 'neck')
    # top of the L neck line, just under the jaw: x fixed (stays vertical), y follows the jaw
    P = np.array([(756.5, y) for y in range(384, 408, 4)], float)
    D = P.copy(); D[:, 1] += NECK_TOP_DY * (408 - P[:, 1]) / 24.0
    add(P, D, 'neck')
    # outer hair silhouette (clothed and bare are the same silhouette)
    sil = silhouette_mask(V14B) & M
    sil = ndi.binary_opening(sil, iterations=2)
    lab, n = ndi.label(sil)
    if n:
        big = np.argmax(ndi.sum(sil, lab, range(1, n + 1))) + 1
        sil = lab == big
    P = boundary_pts(sil, 6)
    P = P[(P[:, 1] < 436)]
    # drop points that touch the mask edge region (already anchored)
    edge = ndi.binary_dilation(~M, iterations=4)
    P = P[~edge[P[:, 1].astype(int), P[:, 0].astype(int)]]
    if SIL_MODE == 'targets':
        # F (1c): separate L / R silhouette targets (outer-ink half-widths from x 800),
        # horizontal moves only. Each point also gets two band points along its inward
        # normal (+4, +8 px) and one outside (-4 px) that move the same way, so the outline
        # ink and its pale rim are translated, not stretched; the hair inside takes the change.
        Ts = sil_shift_tables()
        nrm = contour_normals(sil, P)
        for p, n in zip(P, nrm):
            dx = sil_shift(p, Ts)
            for k in SIL_BAND:
                q = p + k * n
                if not M[int(round(q[1])), int(round(q[0]))]:
                    continue
                add([q], [q + np.array([dx, 0.0])], 'silhouette')
    elif CROWN_SHIFT:
        # skull crown shift: full at y <= 120, fading to 0 at y 330
        w = np.clip((330 - P[:, 1]) / (330 - 120), 0, 1)
        w = w * w * (3 - 2 * w)
        Dp = P.copy()
        Dp[:, 0] += CROWN_SHIFT * w
        add(P, Dp, 'silhouette')
    else:
        add(P, P, 'silhouette')
    src = np.array(src); dst = np.array(dst)
    # remove near-duplicate sources (keep first)
    keep = []
    seen_s, seen_d = set(), set()
    for i in range(len(src)):
        ks = tuple(np.round(src[i] * 1.0).astype(int))
        kd = tuple(np.round(dst[i] * 1.0).astype(int))
        if ks in seen_s or kd in seen_d:
            continue
        seen_s.add(ks); seen_d.add(kd); keep.append(i)
    idx = np.array(keep)
    src, dst = src[idx], dst[idx]
    tag = [tag[i] for i in idx]
    return src, dst, tag


class TPS:
    """Plain 2-D thin-plate spline (r^2 log r kernel, affine part), exact fit."""

    def __init__(self, c, v, smooth=0.0):
        self.c = np.asarray(c, float)
        n = len(self.c)
        K = self._k(self.c, self.c) + smooth * np.eye(n)
        P = np.hstack([np.ones((n, 1)), self.c])
        A = np.zeros((n + 3, n + 3))
        A[:n, :n] = K; A[:n, n:] = P; A[n:, :n] = P.T
        b = np.zeros((n + 3, v.shape[1])); b[:n] = v
        sol = np.linalg.solve(A, b)
        self.w, self.a = sol[:n], sol[n:]

    @staticmethod
    def _k(a, b):
        d2 = ((a[:, None, :] - b[None, :, :]) ** 2).sum(-1)
        with np.errstate(divide='ignore', invalid='ignore'):
            k = 0.5 * d2 * np.log(d2)
        k[d2 == 0] = 0
        return k

    def __call__(self, g, chunk=4000):
        g = np.asarray(g, float)
        out = np.empty((len(g), self.w.shape[1]))
        for i in range(0, len(g), chunk):
            q = g[i:i + chunk]
            out[i:i + chunk] = self._k(q, self.c) @ self.w + self.a[0] + q @ self.a[1:]
        return out


def eval_grid(f, stride=2):
    """Evaluate a smooth 2-D field on the CROP grid at `stride`, cubic-upsample to 1 px."""
    x0, y0, x1, y1 = CROP
    xs = np.arange(x0, x1 + stride, stride)
    ys = np.arange(y0, y1 + stride, stride)
    gx, gy = np.meshgrid(xs, ys)
    v = f(np.stack([gx.ravel(), gy.ravel()], 1)).reshape(len(ys), len(xs), -1)
    out = np.empty((y1 - y0, x1 - x0, v.shape[2]))
    for k in range(v.shape[2]):
        # map 1-px grid onto the coarse grid with cubic interpolation
        fx = (np.arange(x0, x1) - x0) / stride
        fy = (np.arange(y0, y1) - y0) / stride
        X, Y = np.meshgrid(fx, fy)
        out[..., k] = ndi.map_coordinates(v[..., k], [Y, X], order=3, mode='nearest')
    return out


def fit_eval(src, dst, smooth=0.0):
    bw = TPS(dst, src - dst, smooth)      # backward: target -> source displacement
    fw = TPS(src, dst - src, smooth)      # forward:  source -> target displacement
    return eval_grid(bw), eval_grid(fw), bw, fw


def rigid_bounds():
    """Per output row: the min / max x of the rigid face band (eye band, face outline),
    smoothed over rows, used as the inner end of the hair-band redistribution."""
    rows = np.arange(0, CROP[3])
    poly = [T_eye(p) for p in EYE_POLY]
    em = poly_mask(poly)
    curves, _, _ = target_curves()
    cL, cR = curves['face_L'], curves['face_R']
    hardL = np.full(len(rows), 745.0)
    hardR = np.full(len(rows), 855.0)
    for y in rows:
        xs = np.nonzero(em[y])[0]
        if len(xs):
            hardL[y] = xs.min() - 2
            hardR[y] = xs.max() + 2
        if cL[0, 1] <= y <= 345:
            hardL[y] = min(hardL[y], np.interp(y, cL[:, 1], cL[:, 0]) - 5)
            hardR[y] = max(hardR[y], np.interp(y, cR[:, 1], cR[:, 0]) + 5)
    sL = ndi.gaussian_filter1d(ndi.minimum_filter1d(hardL, 21), 3.0)
    sR = ndi.gaussian_filter1d(ndi.maximum_filter1d(hardR, 21), 3.0)
    return np.minimum(sL, hardL), np.maximum(sR, hardR)


CAR_ROWS_L = tuple(int(v) for v in os.environ.get('CAR_ROWS_L', '160,325').split(','))
CAR_ROWS_R = tuple(int(v) for v in os.environ.get('CAR_ROWS_R', '150,350').split(','))


def apply_car(B, F, log):
    import car
    rows, hl, hr = v14_ink_halfwidths()
    x0, y0, x1, y1 = CROP
    src = load(V14B)[y0:y1, x0:x1]
    flat = car.flatness(src)
    bL, bR = rigid_bounds()
    oL = lambda ys: AXIS - float(np.interp(ys, rows, hl))
    oR = lambda ys: AXIS + float(np.interp(ys, rows, hr))
    car.redistribute(B, flat, CAR_ROWS_L, 'L', oL, lambda y: bL[y], log=log)
    car.redistribute(B, flat, CAR_ROWS_R, 'R', oR, lambda y: bR[y], log=log)
    F = car.invert(B, F)
    return B, F


def main():
    src, dst, tag = build()
    print('control points:', len(src), {t: tag.count(t) for t in sorted(set(tag))})
    B, F, bw, fw = fit_eval(src, dst)
    M = mask()
    x0, y0, x1, y1 = CROP
    Mc = M[y0:y1, x0:x1]
    B[~Mc] = 0
    F[~Mc] = 0
    carlog = []
    if SIL_MODE == 'targets' and os.environ.get('CAR') == '1':   # off by default: per-row re-spacing made strands wavy (look/t1_Rhair3.png)
        B, F = apply_car(B, F, carlog)
        B[~Mc] = 0
        F[~Mc] = 0
    jsave(carlog, os.path.join(WORK, 'car_log.json'))
    np.savez_compressed(os.path.join(WORK, 'field.npz'), back=B, fwd=F, crop=np.array(CROP))
    jsave(dict(src=src.tolist(), dst=dst.tolist(), tag=tag, roll=ROLL, piv=PIV, eye_shift=EYE_SHIFT,
               iris_r_shift=IRIS_R_SHIFT, nose_t=NOSE_T, mouth_c=MOUTH_C, mouth_tc=MOUTH_TC,
               mouth_rot=MOUTH_ROT, crown_shift=CROWN_SHIFT), os.path.join(WORK, 'ctrl_points.json'))
    mag = np.hypot(B[..., 0], B[..., 1])
    print('backward |d| max %.2f px, mean in mask %.2f' % (mag.max(), mag[Mc].mean()))
    # picture of the field
    sc = 2
    im = Image.open(V14C).convert('RGB').crop(CROP).resize(((x1 - x0) * sc, (y1 - y0) * sc), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    for yy in range(0, y1 - y0, 10):
        for xx in range(0, x1 - x0, 10):
            if not Mc[yy, xx]:
                continue
            fx, fy = F[yy, xx]
            d.line([(xx * sc, yy * sc), ((xx + fx * 2) * sc, (yy + fy * 2) * sc)], fill=(0, 0, 255), width=1)
            d.point((xx * sc, yy * sc), fill=(255, 0, 0))
    col = dict(eye=(0, 200, 0), eye_pin=(255, 0, 255), nose=(255, 128, 0), mouth=(255, 0, 0), outline=(0, 255, 255),
               mask_edge=(128, 128, 128), neck=(0, 0, 0), silhouette=(255, 255, 0))
    for s, t_, g in zip(src, dst, tag):
        if g in ('eye',) and (int(s[0]) % 8 or int(s[1]) % 8):
            continue
        d.ellipse([(s[0] - x0) * sc - 1, (s[1] - y0) * sc - 1, (s[0] - x0) * sc + 1, (s[1] - y0) * sc + 1], fill=col[g])
    im.save(os.path.join(WORK, 'field_vectors.png'))


if __name__ == '__main__':
    main()
