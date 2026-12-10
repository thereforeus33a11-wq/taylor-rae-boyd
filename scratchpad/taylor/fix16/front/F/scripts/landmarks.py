#!/usr/bin/env python3
"""landmarks.py - landmarks of B's result for straight.py (one json per image).

How each point is found (output frame):
 - irises: straight.py's own detector (cyan disc), plus a sub-pixel width
   (50 % crossings of the cyan level, widest row) recorded for the notes.
 - eye corners, liner wings, brows: v14's hand points moved by the rigid eye-band
   transform (rotate +4.99 deg about (801.0, 270.6), shift -1 px). The left eye's lid
   points also get the 3.5 % iris scale. eye_L.in stays an estimate (under the lock),
   as in v14. Eye top/bot: measured (straight.py find_eye) at the iris centre column.
 - nose: v14 hand points + the whole-pixel nose shift (10, -1).
 - mouth: v14 hand ends through the mouth transform (rotate 6.7 deg, centre to 800).
 - face_L / face_R: traced on the result. Steep part: along rows; the jaw bottom: down
   columns. Each point is the skin-side 50 % luma crossing into the outline ink. The
   search starts at the v14 hand point moved by the forward field. Rows where the lock
   lies on the outline keep the moved point and are listed as occluded.
 - chin: the column scan at x = 800.
 - neck, notch: unchanged from v14 (outside the head change).
Usage: python landmarks.py <image.png> <out.json>
"""
import math
import os
import sys

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa
import build_field as BF
import render as R

sys.path.insert(0, os.path.join(FRONT, 'tools'))
import straight as S  # noqa


def fwd(F, p):
    return tuple(np.asarray(p, float) + R.fwd_at(F, p))


def iris_scale_fwd(p):
    c, s, (r0, r1) = R.IRIS_L_C, R.IRIS_L_S, R.IRIS_L_R
    dx, dy = p[0] - c[0], p[1] - c[1]
    rr = math.hypot(dx, dy)
    # invert q = c + d / se(r): solve for r by bisection
    lo, hi = rr, rr * s + 1e-6
    for _ in range(60):
        m = 0.5 * (lo + hi)
        t = min(max((m - r0) / (r1 - r0), 0), 1)
        t = t * t * (3 - 2 * t)
        se = s + (1 - s) * t
        if m / se < rr:
            lo = m
        else:
            hi = m
    k = (0.5 * (lo + hi)) / max(rr, 1e-9)
    return (c[0] + dx * k, c[1] + dy * k)


def subpix_cross(prof, coords, thr):
    """first crossing of prof below thr walking from index 0; returns coordinate."""
    for i in range(1, len(prof)):
        if prof[i] < thr <= prof[i - 1]:
            f = (prof[i - 1] - thr) / (prof[i - 1] - prof[i])
            return coords[i - 1] + f * (coords[i] - coords[i - 1])
    return None


def trace_row(Y, y, x_guess, side, inside=6, outside=7):
    d = -1 if side == 'L' else 1
    xs = np.arange(x_guess - d * inside, x_guess + d * outside + d * 0.5, d * 0.25)
    prof = ndi.map_coordinates(Y, [np.full_like(xs, y), xs], order=1)
    skin = prof[:4].mean()
    ink = prof.min()
    if skin - ink < 60:
        return None
    return subpix_cross(prof, xs, 0.5 * (skin + ink))


def trace_col(Y, x, y_guess, above=6, below=7):
    ys = np.arange(y_guess - above, y_guess + below + 0.5, 0.25)
    prof = ndi.map_coordinates(Y, [ys, np.full_like(ys, x)], order=1)
    skin = prof[:4].mean()
    ink = prof.min()
    if skin - ink < 60:
        return None
    return subpix_cross(prof, ys, 0.5 * (skin + ink))


def outline(Y, F, lm, side):
    pts14 = lm['face_' + side]
    occl = []
    out = []
    # steep part along rows (v14 hand points down to the jaw corner region)
    split_y = 378 if side == 'L' else 376
    for p in pts14:
        if p[1] > split_y:
            continue
        q = fwd(F, p)
        y = round(q[1] * 2) / 2
        hidden = side == 'L' and BF.LOCK_Y[0] - 4 <= p[1] <= BF.LOCK_Y[1] - 4
        x = None if hidden else trace_row(Y, y, q[0], side)
        if x is None or abs(x - q[0]) > 4:
            out.append([round(q[0], 1), y])
            occl.append('face_%s y %.1f' % (side, y))
        else:
            out.append([round(float(x), 2), y])
    # jaw bottom down columns, from the last row point to the axis
    x_last = out[-1][0]
    xs = np.arange(math.ceil(x_last) + 1, 800, 1.0) if side == 'L' else np.arange(math.floor(x_last) - 1, 800, -1.0)
    chin = trace_col(Y, 800.0, 405.0)
    for x in xs:
        # guess: straight line from the last row point to the chin
        t = (x - x_last) / (800.0 - x_last)
        yg = out[-1][1] + t * ((chin or 405.2) - out[-1][1])
        y = trace_col(Y, float(x), yg, above=7, below=7)
        if y is not None:
            out.append([float(x), round(float(y), 2)])
    out.append([800.0, round(float(chin), 2)])
    # keep y monotonic (straight.py sorts by y)
    mono = []
    for p in out:
        if not mono or p[1] > mono[-1][1]:
            mono.append(p)
    return mono, occl, chin


def iris_subpix(a, c):
    H, Sa, V = S.hsv(a)
    cy = np.where((H >= 140) & (H <= 215), Sa * V, 0)
    best = (0, None)
    for y in range(int(round(c[1])) - 6, int(round(c[1])) + 7):
        xa = int(c[0]) - 22
        row = cy[y, xa:xa + 45]
        half = np.percentile(row, 85) * .5
        l = 0
        while row[l] < half:
            l += 1
        xl = xa + l - 1 + (half - row[l - 1]) / (row[l] - row[l - 1])
        r = len(row) - 1
        while row[r] < half:
            r -= 1
        xr = xa + r + (row[r] - half) / (row[r] - row[r + 1])
        if xr - xl > best[0]:
            best = (xr - xl, (xl + xr) / 2)
    return round(float(best[0]), 2), round(float(best[1]), 2)


def main(img_path, out_path):
    a = load(img_path)
    Y = luma(a)
    lm = jload(LM14)
    B, F = R.field()
    res = dict(image=os.path.relpath(img_path, ROOT), axis_x=800.0)
    ir = S.find_irises(a)
    sub = {}
    for k in ('iris_L', 'iris_R'):
        d = ir[k]
        w, cx = iris_subpix(a, d['c'])
        sub[k] = dict(w_subpix=w, cx_subpix=cx)
        res[k] = dict(c=[round(cx, 2), round(float(d['c'][1]), 2)], w=float(d['w']), h=float(d['h']))
    for side in ('L', 'R'):
        e14 = lm['eye_' + side]
        e = {}
        for k in ('out', 'in', 'wing'):
            q = BF.T_eye(e14[k])
            if k == 'wing':      # F step 4: the wing-tip warp
                q = (q[0], q[1] + float(R.wing_dy(np.array(q[0]), np.array(q[1]))))
            e[k] = [round(q[0], 2), round(q[1], 2)]
        fe = S.find_eye(a, ir['iris_' + side])
        e['top'] = [round(fe['top'][0], 2), round(fe['top'][1], 2)]
        e['bot'] = [round(fe['bot'][0], 2), round(fe['bot'][1], 2)]
        res['eye_' + side] = e
        b14 = lm['brow_' + side]
        res['brow_' + side] = {k: [round(v, 2) for v in BF.T_eye(b14[k])] for k in ('out', 'in')}
    n14 = lm['nose']
    res['nose'] = {k: [n14[k][0] + R.NOSE_OFF[0], n14[k][1] + R.NOSE_OFF[1]] for k in ('tip', 'dash')}
    m14 = lm['mouth']
    res['mouth'] = {k: [round(v, 2) for v in BF.T_mouth(m14[k])] for k in ('L', 'R')}
    occl = ['eye_L.in']
    for side in ('L', 'R'):
        pts, oc, chin = outline(Y, F, lm, side)
        res['face_' + side] = pts
        occl += oc
    res['chin'] = [800.0, round(float(chin), 2)]
    res['neck_L'] = lm['neck_L']
    res['neck_R'] = lm['neck_R']
    res['notch'] = lm['notch']
    res['occluded'] = occl
    res['iris_subpixel'] = sub
    res['notes'] = ('Made by B/scripts/landmarks.py. Eye corners, wings and brows: v14 hand points through the rigid '
                    'eye-band transform. Eye top/bot and irises: measured. Nose and mouth: v14 hand points through '
                    'the nose shift and mouth transform used to render them. Face outlines and chin: traced on this '
                    'image (skin-side 50 % crossing); occluded rows keep the field-moved v14 point.')
    jsave(res, out_path)
    print('wrote', out_path)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
