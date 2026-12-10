#!/usr/bin/env python3
"""straight.py - is Taylor's front-view head square-on?

Usage:
  python straight.py <candidate.png> [--landmarks lm.json] [--json out.json]
                     [--overlay out.png] [--axis 800]

Finds facial landmarks automatically, or takes them from a hand-annotated
landmarks json (--landmarks; any key given there replaces the automatic
value). Automatic detection on anime art is a best effort: always look at the
--overlay picture and fix wrong points in a json. The irises and eye whites
are found reliably; brows, nose, jaw and neck are rougher, and anything
hidden by the hair lock needs a hand value.

Side names: L = IMAGE-left (her right side), R = IMAGE-right (her left side).
Coordinates are image pixels (x right, y down), floats allowed.

Landmarks json format (all keys optional; a file for one image):
{
  "image":  "path, for the record only",
  "axis_x": 800.0,                          figure axis (neck, notch, shoulders)
  "iris_L": {"c": [x, y], "w": 27.0, "h": 20.0},   centre, width, height of the
  "iris_R": {"c": [x, y], "w": 28.0, "h": 21.0},   bright iris disc (no dark ring)
  "eye_L":  {"out": [x, y], "in": [x, y],          opening corners (where the lids
             "top": [x, y], "bot": [x, y],         meet, not the liner wing), lid
             "wing": [x, y]},                      edges above/below the iris centre,
  "eye_R":  {...same keys...},                     and the liner wing tip
  "brow_L": {"out": [x, y], "in": [x, y]},         brow ends
  "brow_R": {"out": [x, y], "in": [x, y]},
  "nose":   {"tip": [x, y], "dash": [x, y]},       lowest point of the nose stroke,
                                                   centre of the small nostril dash
  "mouth":  {"L": [x, y], "R": [x, y]},            mouth line ends
  "chin":   [x, y],                                lowest point of the face outline
  "face_L": [[x, y], ...],     skin-side edge of the face outline, top to bottom,
  "face_R": [[x, y], ...],     from the cheek (eye level) down to the chin
  "neck_L": [[x, y], ...],     skin-side edge of the neck lines, top to bottom
  "neck_R": [[x, y], ...],
  "notch":  [x, y],            collarbone (sternal) notch
  "occluded": ["eye_L.in", ...],   optional: points that are estimates under hair
  "notes":  "free text"
}

Checks (goal from the front-face task; thresholds in GOAL below):
  eye line angle (iris centres)            |deg| <= 1.0
  iris width ratio (small / large)         >= 0.95
  eye opening width ratio                  >= 0.95
  eye opening height ratio                 >= 0.95
  cheek width ratio at eye-nose, nose, mouth heights (axis to outline) >= 0.95
  eye midpoint, nose tip, mouth centre, chin offset from the axis  |px| <= 2.5
  mouth line angle                         |deg| <= 2.0
  jaw mirror error (outline L mirrored about the axis vs R)  rms <= 2.0, max <= 3.5 px
  gaze: iris centre vs eye-opening centre, per eye  |offset| <= 5 % of eye width
  neck centre vs axis, notch vs axis       |px| <= 2.0
Face-frame lines (INFO): the same widths and offsets after de-rolling about the
eye midpoint, measured from the face's own midline. These separate a turn (yaw)
from a tilt (roll).
"""
import argparse
import json
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

AXIS_X = 800.0
NOTCH_V14 = [800.0, 483.0]
SEARCH = (640, 180, 960, 470)       # head search box

GOAL = dict(eye_line_deg=1.0, ratio=0.95, offset_px=2.5, mouth_deg=2.0,
            jaw_rms=2.0, jaw_max=3.5, gaze=0.05, neck_px=2.0)


# ------------------------------------------------------------- utilities
def load_rgb(path):
    return np.asarray(Image.open(path).convert('RGB')).astype(np.float64)


def luma(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def hsv(a):
    u8 = np.clip(a, 0, 255).astype(np.uint8)
    h = cv2.cvtColor(u8, cv2.COLOR_RGB2HSV_FULL).astype(np.float64)
    return h[..., 0] * 360 / 256, h[..., 1] / 255, h[..., 2] / 255


def skinish(a):
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    return (R - G >= 30) & (R - B >= 45) & (luma(a) >= 60)


def hairish(a):
    R, G = a[..., 0], a[..., 1]
    return (R - G < 32) & (luma(a) > 120)


def P(p):
    return None if p is None else [float(p[0]), float(p[1])]


def interp_x(poly, y):
    """x of a top-to-bottom polyline at height y (None outside its span)."""
    if not poly or len(poly) < 2:
        return None
    pts = sorted(poly, key=lambda p: p[1])
    ys = [p[1] for p in pts]
    if y < ys[0] - 1e-6 or y > ys[-1] + 1e-6:
        return None
    return float(np.interp(y, ys, [p[0] for p in pts]))


def rot(p, ang_deg, c):
    a = math.radians(ang_deg)
    x, y = p[0] - c[0], p[1] - c[1]
    return [c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a)]


# ------------------------------------------------------- auto detection
def find_irises(a):
    x0, y0, x1, y1 = SEARCH
    sub = a[y0:y1, x0:x1]
    H, S, V = hsv(sub)
    m = (H >= 150) & (H <= 205) & (S >= 0.45) & (V >= 0.45)
    lab, n = ndi.label(m)
    if n < 2:
        return {}
    sizes = ndi.sum(m, lab, range(1, n + 1))
    idx = [i + 1 for i in np.argsort(-sizes)[:2] if sizes[i] >= 60]
    out = []
    for i in idx:
        b = ndi.binary_fill_holes(ndi.binary_closing(lab == i, iterations=2))
        ys, xs = np.nonzero(b)
        rows = [xs[ys == r] for r in np.unique(ys)]
        w = max(r.max() - r.min() + 1 for r in rows)
        cols = [ys[xs == c] for c in np.unique(xs)]
        h = max(c.max() - c.min() + 1 for c in cols)
        cx = (xs.min() + xs.max()) / 2.0 + x0
        cy = ys.mean() + y0
        out.append(dict(c=[cx, cy], w=float(w), h=float(h), area=int(b.sum()),
                        mask_box=[int(xs.min() + x0), int(ys.min() + y0), int(xs.max() + x0), int(ys.max() + y0)]))
    out.sort(key=lambda d: d['c'][0])
    return dict(iris_L=out[0], iris_R=out[1]) if len(out) == 2 else {}


def find_eye(a, iris):
    cx, cy = iris['c']
    w = iris['w']
    bx0, bx1 = int(cx - 2.3 * w), int(cx + 2.3 * w)
    by0, by1 = int(cy - 0.9 * w), int(cy + 0.9 * w)
    sub = a[by0:by1, bx0:bx1]
    H, S, V = hsv(sub)
    sclera = (S <= 0.22) & (V >= 0.70)
    irisp = (H >= 150) & (H <= 205) & (S >= 0.30) & (V >= 0.15)
    star = (S <= 0.25) & (V >= 0.85)
    eye = sclera | irisp | star
    lab, n = ndi.label(eye)
    seed = lab[int(cy) - by0, int(cx) - bx0]
    if seed == 0:
        # seed on any iris pixel
        ys, xs = np.nonzero(irisp)
        if len(ys) == 0:
            return {}
        k = np.argmin((xs + bx0 - cx) ** 2 + (ys + by0 - cy) ** 2)
        seed = lab[ys[k], xs[k]]
    reg = lab == seed
    ys, xs = np.nonzero(reg)
    if len(xs) < 20:
        return {}
    xl, xr = xs.min(), xs.max()
    out = [float(xl + bx0), float(ys[xs == xl].mean() + by0)]
    inn = [float(xr + bx0), float(ys[xs == xr].mean() + by0)]
    col = int(round(cx)) - bx0
    cys = ys[xs == col] if (xs == col).any() else ys
    top = [float(cx), float(cys.min() + by0)]
    bot = [float(cx), float(cys.max() + by0 + 1)]
    return dict(left=out, right=inn, top=top, bot=bot, area=int(reg.sum()))


def find_mouth(a, eye_mid, iod):
    x0, x1 = int(eye_mid[0] - 0.45 * iod), int(eye_mid[0] + 0.45 * iod)
    y0, y1 = int(eye_mid[1] + 0.62 * iod), int(eye_mid[1] + 1.05 * iod)
    sub = a[y0:y1, x0:x1]
    Y = luma(sub)
    med = ndi.median_filter(Y, size=(9, 9))
    dark = ((med - Y) >= 22) & skinish(sub) | (Y < 70)
    hair = ndi.binary_dilation(hairish(sub), iterations=2)
    lab, n = ndi.label(dark, structure=np.ones((3, 3)))
    comps = []
    for i, sl in enumerate(ndi.find_objects(lab)):
        mm = lab[sl] == i + 1
        if (mm & hair[sl]).any():
            continue
        ys, xs = np.nonzero(mm)
        wid = xs.max() - xs.min() + 1
        hgt = ys.max() - ys.min() + 1
        if wid < 0.06 * iod or hgt > 0.6 * wid:
            continue
        comps.append([xs + sl[1].start, ys + sl[0].start])
    if not comps:
        return {}
    # seed = widest piece; merge pieces on the same line (a mouth line can
    # fade in the middle and split in two)
    comps.sort(key=lambda c: -(c[0].max() - c[0].min()))
    xs, ys = comps[0]
    if xs.max() - xs.min() + 1 < 0.12 * iod:
        return {}
    changed = True
    used = {0}
    while changed:
        changed = False
        for j, (xj, yj) in enumerate(comps):
            if j in used:
                continue
            gap = max(xj.min() - xs.max(), xs.min() - xj.max())
            if abs(yj.mean() - ys.mean()) <= 4 and gap <= 0.15 * iod:
                xs, ys = np.concatenate([xs, xj]), np.concatenate([ys, yj])
                used.add(j)
                changed = True
    L = [float(xs.min() + x0), float(ys[xs == xs.min()].mean() + y0)]
    R = [float(xs.max() + x0 + 1), float(ys[xs == xs.max()].mean() + y0)]
    return dict(L=L, R=R)


def find_nose(a, eye_mid, iod, mouth_y):
    x0, x1 = int(eye_mid[0] - 0.25 * iod), int(eye_mid[0] + 0.25 * iod)
    y0, y1 = int(eye_mid[1] + 0.28 * iod), int(mouth_y - 0.12 * iod)
    if y1 <= y0 + 3:
        return {}
    sub = a[y0:y1, x0:x1]
    Y = luma(sub)
    dark = Y < 120
    hair = ndi.binary_dilation(hairish(sub), iterations=2)
    lab, n = ndi.label(dark, structure=np.ones((3, 3)))
    comps = []
    for i, sl in enumerate(ndi.find_objects(lab)):
        mm = lab[sl] == i + 1
        if mm.sum() < 4 or (mm & hair[sl]).any():
            continue
        ys, xs = np.nonzero(mm)
        comps.append((mm.sum(), xs + sl[1].start + x0, ys + sl[0].start + y0))
    if not comps:
        return {}
    comps.sort(key=lambda c: -c[0])
    _, xs, ys = comps[0]
    k = np.argmax(ys)
    out = dict(tip=[float(xs[k]), float(ys[k])])
    for _, xs2, ys2 in comps[1:]:
        if (xs2.max() - xs2.min()) >= 2 * (ys2.max() - ys2.min()):
            out['dash'] = [float(xs2.mean()), float(ys2.mean())]
            break
    return out


def find_brow(a, iris):
    cx, cy = iris['c']
    w = iris['w']
    x0, x1 = int(cx - 1.6 * w), int(cx + 1.6 * w)
    y0, y1 = int(cy - 2.0 * w), int(cy - 0.55 * w)
    sub = a[y0:y1, x0:x1]
    dark = luma(sub) < 55
    thick = ndi.binary_opening(dark, structure=np.ones((3, 3)))
    lab, n = ndi.label(thick)
    if n == 0:
        return {}
    best = None
    for i, sl in enumerate(ndi.find_objects(lab)):
        wid = sl[1].stop - sl[1].start
        if best is None or wid > best[0]:
            best = (wid, i + 1)
    reg = lab == best[1]
    ys, xs = np.nonzero(reg)
    l = [float(xs.min() + x0), float(ys[xs == xs.min()].mean() + y0)]
    r = [float(xs.max() + x0 + 1), float(ys[xs == xs.max()].mean() + y0)]
    return dict(left=l, right=r)


def robust_poly(pts, deg=2, thr=3.0, it=4):
    if len(pts) < deg + 3:
        return pts, []
    P_ = np.array(pts)
    keep = np.ones(len(P_), bool)
    for _ in range(it):
        c = np.polyfit(P_[keep, 1], P_[keep, 0], deg)
        r = np.abs(np.polyval(c, P_[:, 1]) - P_[:, 0])
        nk = r <= thr
        if nk.sum() < deg + 3 or (nk == keep).all():
            keep = nk if nk.sum() >= deg + 3 else keep
            break
        keep = nk
    return [list(map(float, p)) for p in P_[keep]], [list(map(float, p)) for p in P_[~keep]]


def find_face_outline(a, eye_mid, iod, mouth_y, x_c, chin_y=None):
    sk = skinish(a)
    y_top = int(eye_mid[1] + 0.12 * iod)
    y_bot = int(chin_y) if chin_y else int(mouth_y + 0.75 * iod)
    left, right = [], []
    for y in range(y_top, y_bot):
        row = sk[y]
        # walk outward from just outside the nose/mouth zone; below the
        # mouth, start on the centre line (the face is narrow there)
        start_off = int(0.22 * iod) if y < mouth_y + 4 else 0
        for side, sgn, lst in (('L', -1, left), ('R', 1, right)):
            x = int(x_c + sgn * start_off)
            if not row[x]:
                continue
            while 0 < x < a.shape[1] - 1 and row[x + sgn]:
                x += sgn
            if abs(x - x_c) > 1.2 * iod:
                continue
            lst.append([float(x + (0.5 if sgn > 0 else -0.5)), float(y)])
    lk, lo = robust_poly(left)
    rk, ro = robust_poly(right)
    return lk, rk, lo + ro


def find_chin(a, x_c, iod, mouth_y):
    sk = skinish(a)
    best = None
    for x in range(int(x_c - 0.3 * iod), int(x_c + 0.3 * iod) + 1):
        y = int(mouth_y + 5)
        if not sk[y, x]:
            continue
        while y < a.shape[0] - 1 and sk[y + 1, x]:
            y += 1
        if y - mouth_y > 1.2 * iod:
            continue
        if best is None or y > best[1]:
            best = (x, y)
    if best is None:
        return None
    # centre of the run of columns that reach the lowest row (within 1 px)
    return [float(best[0]), float(best[1] + 0.5)]


def find_neck(a, x_c, y_from, y_to):
    Y = luma(a)
    L, R = [], []
    for y in range(int(y_from), int(y_to)):
        for sgn, lst in ((-1, L), (1, R)):
            x = int(x_c)
            steps = 0
            while steps < 65 and Y[y, x + sgn] >= 70:
                x += sgn
                steps += 1
            if 15 < steps < 65:
                lst.append([float(x + 0.5 * sgn), float(y)])
    Lk, _ = robust_poly(L, deg=1, thr=2.0)
    Rk, _ = robust_poly(R, deg=1, thr=2.0)
    return Lk, Rk


def auto_landmarks(a, axis_x=AXIS_X):
    lm = {'_src': {}}
    ir = find_irises(a)
    if not ir:
        return lm
    for k in ('iris_L', 'iris_R'):
        lm[k] = dict(c=ir[k]['c'], w=ir[k]['w'], h=ir[k]['h'], area=ir[k]['area'])
        lm['_src'][k] = 'auto'
    for side in ('L', 'R'):
        e = find_eye(a, ir['iris_' + side])
        if e:
            if side == 'L':
                lm['eye_L'] = dict(out=e['left'], **{'in': e['right']}, top=e['top'], bot=e['bot'])
            else:
                lm['eye_R'] = dict(out=e['right'], **{'in': e['left']}, top=e['top'], bot=e['bot'])
            lm['_src']['eye_' + side] = 'auto'
        b = find_brow(a, ir['iris_' + side])
        if b:
            lm['brow_' + side] = (dict(out=b['left'], **{'in': b['right']}) if side == 'L'
                                  else dict(out=b['right'], **{'in': b['left']}))
            lm['_src']['brow_' + side] = 'auto (rough)'
    cL, cR = ir['iris_L']['c'], ir['iris_R']['c']
    eye_mid = [(cL[0] + cR[0]) / 2, (cL[1] + cR[1]) / 2]
    iod = math.hypot(cR[0] - cL[0], cR[1] - cL[1])
    mo = find_mouth(a, eye_mid, iod)
    if mo:
        lm['mouth'] = mo
        lm['_src']['mouth'] = 'auto'
    mouth_y = (mo['L'][1] + mo['R'][1]) / 2 if mo else eye_mid[1] + 0.82 * iod
    no = find_nose(a, eye_mid, iod, mouth_y)
    if no:
        lm['nose'] = no
        lm['_src']['nose'] = 'auto (rough)'
    x_c = (mo['L'][0] + mo['R'][0]) / 2 if mo else eye_mid[0]
    ch = find_chin(a, x_c, iod, mouth_y)
    if ch:
        lm['chin'] = ch
        lm['_src']['chin'] = 'auto'
    fl, fr, rej = find_face_outline(a, eye_mid, iod, mouth_y, x_c, ch[1] if ch else None)
    if fl:
        lm['face_L'] = fl
        lm['_src']['face_L'] = 'auto (rough; hair can hide it)'
    if fr:
        lm['face_R'] = fr
        lm['_src']['face_R'] = 'auto (rough; hair can hide it)'
    lm['_rejected_outline'] = rej
    y_from = (ch[1] + 0.25 * iod) if ch else mouth_y + 0.9 * iod
    nl, nr = find_neck(a, axis_x, y_from, NOTCH_V14[1] - 0.25 * iod)
    if nl:
        lm['neck_L'] = nl
        lm['_src']['neck_L'] = 'auto (rough)'
    if nr:
        lm['neck_R'] = nr
        lm['_src']['neck_R'] = 'auto (rough)'
    lm['notch'] = list(NOTCH_V14)
    lm['_src']['notch'] = 'v14 default (not detected)'
    return lm


def merge(auto, hand):
    lm = dict(auto)
    src = dict(auto.get('_src', {}))
    for k, v in hand.items():
        if k in ('image', 'notes', 'occluded') or k.startswith('_'):
            lm[k] = v
            continue
        if isinstance(v, dict) and isinstance(lm.get(k), dict):
            d = dict(lm[k])
            d.update(v)
            lm[k] = d
        else:
            lm[k] = v
        src[k] = 'json'
    lm['_src'] = src
    return lm


# --------------------------------------------------------------- metrics
def compute(lm, axis_x):
    res = dict(checks=[], info={})
    chk = res['checks']
    occ = set(lm.get('occluded', []))

    def add(name, value, ok, rule, info=False, uses=()):
        hid = [u for u in uses if u in occ]
        if hid:
            rule = rule + '  [uses hidden-point estimate: %s]' % ', '.join(hid)
        chk.append(dict(name=name, value=value, rule=rule,
                        result='INFO' if info else ('PASS' if ok else 'FAIL') if ok is not None else 'N/A'))

    iL, iR = lm.get('iris_L'), lm.get('iris_R')
    if not (iL and iR):
        add('irises', None, None, 'not found')
        return res
    cL, cR = iL['c'], iR['c']
    eye_mid = [(cL[0] + cR[0]) / 2, (cL[1] + cR[1]) / 2]
    iod = math.hypot(cR[0] - cL[0], cR[1] - cL[1])
    roll = math.degrees(math.atan2(cR[1] - cL[1], cR[0] - cL[0]))
    res['info'].update(eye_mid=eye_mid, iod=iod, roll_deg=roll, axis_x=axis_x)
    add('eye line angle (iris centres), deg', round(roll, 2), abs(roll) <= GOAL['eye_line_deg'],
        '|a| <= %.1f (+ = image-right eye lower)' % GOAL['eye_line_deg'])
    add('iris centre height difference R-L, px', round(cR[1] - cL[1], 2), True,
        '%.1f %% of IOD %.1f' % (100 * (cR[1] - cL[1]) / iod, iod), info=True)
    rw = min(iL['w'], iR['w']) / max(iL['w'], iR['w'])
    add('iris width ratio (small/large)', round(rw, 3), rw >= GOAL['ratio'],
        '>= %.2f (L %.1f, R %.1f px)' % (GOAL['ratio'], iL['w'], iR['w']))
    if iL.get('h') and iR.get('h'):
        rh = min(iL['h'], iR['h']) / max(iL['h'], iR['h'])
        add('iris height ratio (small/large)', round(rh, 3), True,
            'L %.1f, R %.1f px' % (iL['h'], iR['h']), info=True)
    if iL.get('area') and iR.get('area'):
        add('iris area ratio (auto)', round(min(iL['area'], iR['area']) / max(iL['area'], iR['area']), 3),
            True, 'L %d, R %d px' % (iL['area'], iR['area']), info=True)
    add('eye midpoint offset from axis, px', round(eye_mid[0] - axis_x, 2),
        abs(eye_mid[0] - axis_x) <= GOAL['offset_px'], '|d| <= %.1f' % GOAL['offset_px'])

    eL, eR = lm.get('eye_L'), lm.get('eye_R')
    gaze = {}
    if eL and eR and all(k in eL and k in eR for k in ('out', 'in')):
        wL = math.hypot(eL['in'][0] - eL['out'][0], eL['in'][1] - eL['out'][1])
        wR = math.hypot(eR['in'][0] - eR['out'][0], eR['in'][1] - eR['out'][1])
        r = min(wL, wR) / max(wL, wR)
        add('eye opening width ratio', round(r, 3), r >= GOAL['ratio'],
            '>= %.2f (L %.1f, R %.1f px)' % (GOAL['ratio'], wL, wR), uses=('eye_L.in', 'eye_R.in'))
        oL = math.degrees(math.atan2(eR['out'][1] - eL['out'][1], eR['out'][0] - eL['out'][0]))
        nL = math.degrees(math.atan2(eR['in'][1] - eL['in'][1], eR['in'][0] - eL['in'][0]))
        add('outer-corner line angle, deg', round(oL, 2), True, 'cross-check of the eye line', info=True)
        add('inner-corner line angle, deg', round(nL, 2), True, 'cross-check of the eye line', info=True)
        for s, e, w, ir in (('L', eL, wL, iL), ('R', eR, wR, iR)):
            mid = (e['in'][0] + e['out'][0]) / 2
            g = (ir['c'][0] - mid) / w
            gaze[s] = g
            add('gaze %s: iris centre - opening centre (x), share of eye width' % s, round(g, 3),
                abs(g) <= GOAL['gaze'], '|g| <= %.2f (%+.1f px; + = toward image-right)' % (GOAL['gaze'], ir['c'][0] - mid),
                uses=('eye_%s.in' % s,))
        # outer-corner method: does not need the inner corners (the lock can
        # hide the image-left one). Distances iris centre -> outer corner,
        # measured along the eye line. Equal when the gaze is straight.
        u = ((cR[0] - cL[0]) / iod, (cR[1] - cL[1]) / iod)
        dL = (cL[0] - eL['out'][0]) * u[0] + (cL[1] - eL['out'][1]) * u[1]
        dR = (eR['out'][0] - cR[0]) * u[0] + (eR['out'][1] - cR[1]) * u[1]
        sh = (dL - dR) / 2
        add('gaze, outer-corner method: (dL - dR)/2, px', round(sh, 2), abs(sh) <= GOAL['gaze'] * (wL + wR) / 2,
            '|s| <= %.1f (5 %% of eye width); dL %.1f, dR %.1f; + = irises toward image-right' % (
                GOAL['gaze'] * (wL + wR) / 2, dL, dR))
        if all(k in eL and k in eR for k in ('top', 'bot')):
            hL = abs(eL['bot'][1] - eL['top'][1])
            hR = abs(eR['bot'][1] - eR['top'][1])
            r = min(hL, hR) / max(hL, hR)
            add('eye opening height ratio', round(r, 3), r >= GOAL['ratio'],
                '>= %.2f (L %.1f, R %.1f px)' % (GOAL['ratio'], hL, hR))
        if 'wing' in eL and 'wing' in eR:
            wa = math.degrees(math.atan2(eR['wing'][1] - eL['wing'][1], eR['wing'][0] - eL['wing'][0]))
            add('liner wing-tip line angle, deg', round(wa, 2), True,
                'wing tips L %.1f, R %.1f px from axis' % (axis_x - eL['wing'][0], eR['wing'][0] - axis_x), info=True)
    bL, bR = lm.get('brow_L'), lm.get('brow_R')
    if bL and bR and 'out' in bL and 'out' in bR:
        ba = math.degrees(math.atan2(bR['out'][1] - bL['out'][1], bR['out'][0] - bL['out'][0]))
        add('brow outer-end line angle, deg', round(ba, 2), True,
            'outer ends L %.1f, R %.1f px from axis' % (axis_x - bL['out'][0], bR['out'][0] - axis_x), info=True)
        if 'in' in bL and 'in' in bR:
            add('brow inner ends from axis, px', [round(axis_x - bL['in'][0], 1), round(bR['in'][0] - axis_x, 1)],
                True, 'L, R', info=True)

    no = lm.get('nose') or {}
    if 'tip' in no:
        d = no['tip'][0] - axis_x
        add('nose tip offset from axis, px', round(d, 2), abs(d) <= GOAL['offset_px'], '|d| <= %.1f' % GOAL['offset_px'])
        if 'dash' in no:
            add('nostril dash centre offset from axis, px', round(no['dash'][0] - axis_x, 2), True,
                'nose mid (tip+dash)/2: %+.1f' % ((no['tip'][0] + no['dash'][0]) / 2 - axis_x), info=True)
    mo = lm.get('mouth') or {}
    mouth_y = None
    if 'L' in mo and 'R' in mo:
        mc = (mo['L'][0] + mo['R'][0]) / 2
        mouth_y = (mo['L'][1] + mo['R'][1]) / 2
        d = mc - axis_x
        add('mouth centre offset from axis, px', round(d, 2), abs(d) <= GOAL['offset_px'], '|d| <= %.1f' % GOAL['offset_px'])
        ma = math.degrees(math.atan2(mo['R'][1] - mo['L'][1], mo['R'][0] - mo['L'][0]))
        add('mouth line angle, deg', round(ma, 2), abs(ma) <= GOAL['mouth_deg'], '|a| <= %.1f' % GOAL['mouth_deg'])
        add('mouth ends from axis, px', [round(axis_x - mo['L'][0], 1), round(mo['R'][0] - axis_x, 1)], True,
            'L, R; width %.1f' % (mo['R'][0] - mo['L'][0]), info=True)
    ch = lm.get('chin')
    if ch:
        d = ch[0] - axis_x
        add('chin offset from axis, px', round(d, 2), abs(d) <= GOAL['offset_px'], '|d| <= %.1f' % GOAL['offset_px'])
    # face midline tilt (eye midpoint -> chin, or -> mouth)
    tgt = ch or ([(mo['L'][0] + mo['R'][0]) / 2, mouth_y] if mouth_y else None)
    if tgt:
        tilt = math.degrees(math.atan2(tgt[0] - eye_mid[0], tgt[1] - eye_mid[1]))
        add('face midline tilt (eye midpoint to %s), deg' % ('chin' if ch else 'mouth'), round(tilt, 2), True,
            '+ = lower face toward image-right', info=True)

    fL, fR = lm.get('face_L'), lm.get('face_R')
    if fL and fR:
        heights = []
        if no.get('tip'):
            heights.append(('eye-nose mid', (eye_mid[1] + no['tip'][1]) / 2))
            heights.append(('nose tip', no['tip'][1]))
        if mouth_y:
            heights.append(('mouth', mouth_y))
        worst = None
        for nm, y in heights:
            xl, xr = interp_x(fL, y), interp_x(fR, y)
            if xl is None or xr is None:
                add('cheek width ratio at %s (y %.0f)' % (nm, y), None, None, 'outline not annotated at this height')
                continue
            a_, b_ = axis_x - xl, xr - axis_x
            r = min(a_, b_) / max(a_, b_)
            worst = r if worst is None else min(worst, r)
            hidden = [k for k in occ if k.startswith('face_L') or k.startswith('face_R')]
            hid_here = []
            for k in hidden:      # e.g. "face_L rows 337-359"
                try:
                    r0, r1 = map(float, k.split('rows')[1].split('-'))
                    if r0 <= y <= r1:
                        hid_here.append(k)
                except Exception:
                    pass
            add('cheek width ratio at %s (y %.0f)' % (nm, y), round(r, 3), r >= GOAL['ratio'],
                '>= %.2f (axis to outline L %.1f, R %.1f px)' % (GOAL['ratio'], a_, b_), uses=hid_here)
        # jaw mirror error, from the mouth down to just above the chin
        if mouth_y and ch:
            ys = np.linspace(mouth_y, ch[1] - 3, 6)
            errs = []
            for y in ys:
                xl, xr = interp_x(fL, y), interp_x(fR, y)
                if xl is None or xr is None:
                    continue
                errs.append(xl + xr - 2 * axis_x)
            if errs:
                e = np.array(errs)
                rms = float(np.sqrt((e ** 2).mean()))
                mx = float(np.abs(e).max())
                add('jaw mirror error rms (mouth to chin, %d heights), px' % len(e), round(rms, 2),
                    rms <= GOAL['jaw_rms'], '<= %.1f' % GOAL['jaw_rms'])
                add('jaw mirror error max, px', round(mx, 2), mx <= GOAL['jaw_max'],
                    '<= %.1f (signed: %s; + = R side wider)' % (GOAL['jaw_max'], ', '.join('%+.1f' % v for v in e)))
    nL, nR = lm.get('neck_L'), lm.get('neck_R')
    if nL and nR:
        ys = [p[1] for p in nL] + [p[1] for p in nR]
        y0, y1 = max(min(p[1] for p in nL), min(p[1] for p in nR)), min(max(p[1] for p in nL), max(p[1] for p in nR))
        if y1 > y0:
            cs = [(interp_x(nL, y) + interp_x(nR, y)) / 2 for y in np.linspace(y0, y1, 5)]
            d = float(np.mean(cs)) - axis_x
            add('neck centre offset from axis, px', round(d, 2), abs(d) <= GOAL['neck_px'],
                '|d| <= %.1f (top %.1f, bottom %.1f)' % (GOAL['neck_px'], cs[0] - axis_x, cs[-1] - axis_x))
            wtop = interp_x(nR, y0) - interp_x(nL, y0)
            add('neck width at y %.0f, px' % y0, round(wtop, 1), True, 'context', info=True)
    nt = lm.get('notch')
    if nt:
        d = nt[0] - axis_x
        add('collarbone notch offset from axis, px', round(d, 2), abs(d) <= GOAL['neck_px'],
            '|d| <= %.1f (%s)' % (GOAL['neck_px'], lm.get('_src', {}).get('notch', '')))

    # face frame (de-rolled about the eye midpoint): yaw cues
    ff = {}
    mid = eye_mid

    def fr(p):
        return rot(p, -roll, mid)
    if no.get('tip'):
        ff['nose_tip_from_face_midline'] = fr(no['tip'])[0] - mid[0]
    if 'L' in mo:
        ff['mouth_centre_from_face_midline'] = (fr(mo['L'])[0] + fr(mo['R'])[0]) / 2 - mid[0]
    if ch:
        ff['chin_from_face_midline'] = fr(ch)[0] - mid[0]
    if fL and fR and no.get('tip'):
        fLr = [fr(p) for p in fL]
        fRr = [fr(p) for p in fR]
        for nm, y in (('nose tip', fr(no['tip'])[1]), ('mouth', fr(mo['L'])[1] / 2 + fr(mo['R'])[1] / 2 if 'L' in mo else None)):
            if y is None:
                continue
            xl, xr = interp_x(fLr, y), interp_x(fRr, y)
            if xl is not None and xr is not None:
                ff['cheek_L_R_at_%s' % nm.replace(' ', '_')] = [mid[0] - xl, xr - mid[0]]
    if bL and bR and 'in' in bL and 'in' in bR:
        ff['brow_inner_end_from_midline_L_R'] = [mid[0] - fr(bL['in'])[0], fr(bR['in'])[0] - mid[0]]
        ff['brow_outer_end_from_midline_L_R'] = [mid[0] - fr(bL['out'])[0], fr(bR['out'])[0] - mid[0]]
    if eL and eR and 'out' in eL and 'out' in eR:
        ff['eye_outer_corner_from_midline_L_R'] = [mid[0] - fr(eL['out'])[0], fr(eR['out'])[0] - mid[0]]
        ff['eye_inner_corner_from_midline_L_R'] = [mid[0] - fr(eL['in'])[0], fr(eR['in'])[0] - mid[0]]
    for k, v in ff.items():
        vv = [round(float(x), 1) for x in v] if isinstance(v, list) else round(float(v), 2)
        add('face frame: %s' % k.replace('_', ' '), vv, True, 'de-rolled by %.2f deg about the eye midpoint' % roll, info=True)
    res['face_frame'] = ff
    gated = [c for c in chk if c['result'] in ('PASS', 'FAIL')]
    res['verdict'] = 'PASS' if gated and all(c['result'] == 'PASS' for c in gated) else 'FAIL'
    return res


# --------------------------------------------------------------- overlay
def overlay(img_path, lm, axis_x, out, box=(640, 170, 970, 500), sc=3):
    im = Image.open(img_path).convert('RGB').crop(box)
    im = im.resize((im.width * sc, im.height * sc), Image.NEAREST)
    d = ImageDraw.Draw(im)
    x0, y0 = box[0], box[1]

    def T(p):
        return ((p[0] - x0) * sc, (p[1] - y0) * sc)

    def dot(p, col, r=3):
        if p is None:
            return
        x, y = T(p)
        d.ellipse([x - r, y - r, x + r, y + r], outline=col, width=2)

    d.line([T((axis_x, box[1])), T((axis_x, box[3]))], fill=(255, 0, 255), width=1)
    for k, col in (('iris_L', (255, 255, 0)), ('iris_R', (255, 255, 0))):
        if k in lm:
            c = lm[k]['c']
            w = lm[k]['w']
            x, y = T(c)
            r = w / 2 * sc
            d.ellipse([x - r, y - r, x + r, y + r], outline=col, width=1)
            dot(c, col, 2)
    if 'iris_L' in lm and 'iris_R' in lm:
        d.line([T(lm['iris_L']['c']), T(lm['iris_R']['c'])], fill=(255, 255, 0), width=1)
    for k in ('eye_L', 'eye_R'):
        for kk, col in (('out', (0, 255, 0)), ('in', (0, 200, 255)), ('top', (255, 128, 0)),
                        ('bot', (255, 128, 0)), ('wing', (0, 255, 0))):
            if k in lm and kk in lm[k]:
                dot(lm[k][kk], col)
    for k in ('brow_L', 'brow_R'):
        for kk in ('out', 'in'):
            if k in lm and kk in lm[k]:
                dot(lm[k][kk], (255, 0, 0))
    no = lm.get('nose', {})
    dot(no.get('tip'), (255, 0, 0), 4)
    dot(no.get('dash'), (255, 120, 120), 3)
    mo = lm.get('mouth', {})
    dot(mo.get('L'), (0, 255, 255), 4)
    dot(mo.get('R'), (0, 255, 255), 4)
    dot(lm.get('chin'), (255, 0, 0), 5)
    dot(lm.get('notch'), (255, 0, 0), 5)
    for k, col in (('face_L', (0, 255, 0)), ('face_R', (0, 255, 0)), ('neck_L', (0, 160, 255)), ('neck_R', (0, 160, 255))):
        pl = lm.get(k)
        if pl and len(pl) > 1:
            d.line([T(p) for p in sorted(pl, key=lambda p: p[1])], fill=col, width=2)
    fL = lm.get('face_L')
    if fL:   # image-left outline mirrored about the axis, dashed magenta
        mp = [(2 * axis_x - p[0], p[1]) for p in sorted(fL, key=lambda p: p[1])]
        for i in range(0, len(mp) - 1, 2):
            d.line([T(mp[i]), T(mp[i + 1])], fill=(255, 0, 255), width=2)
    for p in lm.get('_rejected_outline', []):
        dot(p, (128, 128, 128), 1)
    im.save(out)


# ------------------------------------------------------------------ main
def run(path, lm_path=None, axis_x=None, quiet=False, overlay_path=None):
    a = load_rgb(path)
    hand = {}
    if lm_path:
        with open(lm_path) as f:
            hand = json.load(f)
    ax = axis_x if axis_x is not None else float(hand.get('axis_x', AXIS_X))
    lm = merge(auto_landmarks(a, ax), hand)
    res = compute(lm, ax)
    res['image'] = os.path.abspath(path)
    res['landmarks_json'] = os.path.abspath(lm_path) if lm_path else None
    res['landmarks'] = {k: v for k, v in lm.items() if not k.startswith('_')}
    res['landmark_source'] = lm.get('_src', {})
    if overlay_path:
        overlay(path, lm, ax, overlay_path)
    if not quiet:
        print('straight  image: %s' % path)
        print('          landmarks: %s' % (lm_path or 'automatic only'))
        print('          axis x = %.1f' % ax)
        for c in res['checks']:
            print('  [%s] %-66s %-14s %s' % (c['result'], c['name'], c['value'], c['rule']))
        print('  landmark sources: ' + ', '.join('%s=%s' % kv for kv in sorted(res['landmark_source'].items())))
        print('VERDICT: %s' % res.get('verdict', 'FAIL'))
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('candidate')
    ap.add_argument('--landmarks', default=None, help='hand-annotated landmarks json (overrides auto)')
    ap.add_argument('--json', default=None)
    ap.add_argument('--overlay', default=None, help='write a 3x picture of the landmarks here')
    ap.add_argument('--axis', type=float, default=None, help='figure axis x (default 800 or the json axis_x)')
    ap.add_argument('--quiet', action='store_true')
    a = ap.parse_args()
    res = run(a.candidate, a.landmarks, a.axis, a.quiet, a.overlay)
    if a.json:
        with open(a.json, 'w') as f:
            json.dump(res, f, indent=1, default=float)
    sys.exit(0 if res.get('verdict') == 'PASS' else 1)


if __name__ == '__main__':
    main()
