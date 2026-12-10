#!/usr/bin/env python3
"""validate_qgate_chest.py - build the validation set and run qgate_chest on it.

Expected: v14 vs itself PASS; a 1 px Gaussian blur inside the mask FAIL (a, b);
a change outside the mask FAIL (d); a +12 luma lift inside the mask FAIL (e);
a crisp supersampled redraw of the target ink path PASS; the same stroke blurred
1 px FAIL (a, b); the old underside line inpainted and the crisp
stroke drawn on the clothed front PASS; a feathered multiply shadow on the lower pole PASS.
Writes measure/validate/*.png and measure/validate/summary.json.
Usage: python validate_qgate_chest.py
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import qgate_chest as Q  # noqa: E402

V = os.path.join(HERE, '..', 'measure', 'validate')
MASK = np.asarray(Image.open(Q.DEF_MASK).convert('L')) > 127
TARGET = json.load(open(os.path.join(HERE, '..', 'measure', 'target.json')))


def save(a, name):
    p = os.path.join(V, name)
    Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8)).save(p)
    return p


def blur_in_mask(a, sigma):
    b = np.stack([ndi.gaussian_filter(a[..., k], sigma) for k in range(3)], -1)
    o = a.copy()
    o[MASK] = b[MASK]
    return o


DIST = ndi.distance_transform_edt(MASK)


def below_hem():
    """Pixels below the target hem band's bottom edge (where the clothed reveal shows skin)."""
    he = np.array(TARGET['hem']['bottom_edge'], float)
    yy, xx = np.mgrid[0:MASK.shape[0], 0:MASK.shape[1]]
    yb = np.interp(xx, he[:, 0], he[:, 1])
    return yy > yb + 1


def stroke_layer(soft=0.0):
    """Supersampled (4x) tapered ink along both target lower contours -> alpha in [0,1].
    Samples closer than 4 px to the mask edge are dropped (a real redraw joins the
    existing junction ink outside the mask; this synthetic one just ends, tapered)."""
    S = 4
    x0, y0, x1, y1 = 600, 500, 1000, 700
    im = Image.new('L', ((x1 - x0) * S, (y1 - y0) * S), 0)
    d = ImageDraw.Draw(im)
    for side in ('left', 'right'):
        pts = TARGET[side]['lower_contour_ink']['points']
        wid = TARGET['left']['lower_contour_ink']['core_width_px']
        for (x, y), w in zip(pts, wid):
            pass
        # dense resample along the polyline with interpolated width
        P = np.array(pts, float)
        Wd = np.array(wid, float)
        seg = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        started = None
        for s in np.arange(0, seg[-1], 0.25):
            x = np.interp(s, seg, P[:, 0])
            y = np.interp(s, seg, P[:, 1])
            if DIST[int(round(y)), int(round(x))] < 4:
                continue
            if started is None:
                started = s
            w = np.interp(s, seg, Wd) * 0.85 * min(1.0, 0.3 + (s - started) / 8.0)
            cx, cy, r = (x - x0) * S, (y - y0) * S, w * S / 2
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    a = np.asarray(im.resize((x1 - x0, y1 - y0), Image.BOX)).astype(np.float64) / 255.0
    if soft:
        a = ndi.gaussian_filter(a, soft)
    full = np.zeros(MASK.shape)
    full[y0:y1, x0:x1] = a
    return full


def erase_old_underside(a):
    """Inpaint v14's underside ink (below the hem, x 655-945, y <= 662) - a synthetic 'remove the
    old line' step so the redraw test is not a doubled line."""
    import cv2
    Y = a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114
    zone = np.zeros(MASK.shape, bool)
    zone[600:663, 655:946] = True
    zone &= below_hem() & ndi.binary_erosion(MASK, iterations=4)
    red = (a[..., 0] > 140) & (a[..., 1] < 95) & (a[..., 2] < 95)
    zone &= ~ndi.binary_dilation(red, iterations=4)          # never touch the hem band
    old = ndi.binary_dilation((Y < 140) & zone, iterations=1) & MASK
    u8 = np.clip(a, 0, 255).astype(np.uint8)
    out = cv2.inpaint(np.ascontiguousarray(u8), old.astype(np.uint8), 3, cv2.INPAINT_TELEA).astype(np.float64)
    return out


def main():
    os.makedirs(V, exist_ok=True)
    bare = Q.load_rgb(Q.REF_BARE)
    clo = Q.load_rgb(Q.REF_CLOTHED)
    ink = np.array([20.0, 11.0, 14.0])
    cases = [('v14 clothed (self)', Q.REF_CLOTHED, Q.REF_CLOTHED, 'PASS'),
             ('v14 bare (self)', Q.REF_BARE, Q.REF_BARE, 'PASS')]
    cases.append(('clothed, 1 px blur in mask', save(blur_in_mask(clo, 1.0), 'clothed_blur1_inmask.png'), Q.REF_CLOTHED, 'FAIL a,b'))
    cases.append(('bare, 1 px blur in mask', save(blur_in_mask(bare, 1.0), 'bare_blur1_inmask.png'), Q.REF_BARE, 'FAIL a,b'))
    cases.append(('bare, 0.6 px blur in mask', save(blur_in_mask(bare, 0.6), 'bare_blur06_inmask.png'), Q.REF_BARE, 'FAIL (sensitivity)'))
    o = bare.copy()
    o[466:472, 796:804] += 25          # neck, outside the mask
    cases.append(('bare, 48 px changed at the neck', save(o, 'bare_outside_neck.png'), Q.REF_BARE, 'FAIL d'))
    o = bare.copy()
    o[MASK] = np.clip(o[MASK] + 12, 0, 255)
    cases.append(('bare, +12 lift in mask (hard edge)', save(o, 'bare_lift12_seam.png'), Q.REF_BARE, 'FAIL e'))
    a = stroke_layer() * MASK
    o = bare * (1 - a[..., None]) + ink * a[..., None]
    cases.append(('bare + crisp target stroke (4x SS)', save(o, 'bare_stroke_crisp.png'), Q.REF_BARE, 'PASS'))
    e0 = erase_old_underside(bare)
    a2 = stroke_layer() * MASK
    o = e0 * (1 - a2[..., None]) + ink * a2[..., None]
    cases.append(('bare: old line removed + crisp stroke', save(o, 'bare_redraw_crisp.png'), Q.REF_BARE, 'PASS'))
    a = stroke_layer(1.0) * MASK
    o = e0 * (1 - a[..., None]) + ink * a[..., None]
    cases.append(('bare: old line removed + 1 px soft stroke', save(o, 'bare_redraw_soft.png'), Q.REF_BARE, 'FAIL a,b'))
    a = stroke_layer() * MASK * below_hem()
    o = clo * (1 - a[..., None]) + ink * a[..., None]
    cases.append(('clothed + crisp stroke below hem (doubled)', save(o, 'clothed_stroke_doubled.png'), Q.REF_CLOTHED, 'info'))
    e0 = erase_old_underside(clo)
    o = e0 * (1 - a[..., None]) + ink * a[..., None]
    cases.append(('clothed: old line removed + crisp stroke', save(o, 'clothed_stroke_crisp.png'), Q.REF_CLOTHED, 'PASS'))
    # feathered multiply shadow on the lower pole (what the shading change will do)
    yy, xx = np.mgrid[0:MASK.shape[0], 0:MASK.shape[1]]
    sh = np.zeros(MASK.shape)
    for cx in (720.0, 880.0):
        e = ((xx - cx) / 62.0) ** 2 + ((yy - 640.0) / 16.0) ** 2
        sh = np.maximum(sh, np.clip(1.2 - e, 0, 1))
    sh = ndi.gaussian_filter(sh, 2.0)
    inner = ndi.binary_erosion(MASK, iterations=8)
    sh *= ndi.gaussian_filter(inner.astype(float), 3.0)
    o = bare * (1 - 0.16 * sh[..., None])
    cases.append(('bare, feathered lower-pole shadow x0.84', save(o, 'bare_shadow_feather.png'), Q.REF_BARE, 'PASS'))
    out = []
    print('%-42s %-6s %-18s | a1 med  a2 p75  a3 ink | b1 tile (n)   b.i shp%% | c sat%%  | d out | e run/win' % ('case', 'got', 'expected'))
    for name, p, ref, exp in cases:
        res = Q.run(p, ref, Q.DEF_MASK, quiet=True)
        ch = {c['key']: c for c in res['checks'] if c['result'] != 'INFO'}
        mc, mr = res['cand_measure'], res['ref_measure']
        f = lambda k: 'P' if ch[k]['result'] == 'PASS' else 'F'  # noqa: E731
        line = '%-42s %-6s %-18s | %s%5.3f %s%5.3f %s%5.1f | %s%5.3f (%3d)  %5.1f | %s%+5.2f | %s%4d | %s%s' % (
            name, res['verdict'], exp, f('a1'), mc['edge_width_median'], f('a2'), mc['edge_width_p75'],
            f('a3'), mc['ink_level_median'], f('b1'), res['tiles']['ratio'], res['tiles']['matched'],
            100 * mc['sharp_ratio'] / mr['sharp_ratio'], f('c'), ch['c']['cand'], f('d'),
            res['outside_mask']['outside'], f('e'), ch['e']['cand'])
        print(line)
        out.append(dict(case=name, path=p, expected=exp, verdict=res['verdict'],
                        checks=res['checks']))
    print('reference values: bare a1 %.3f a2 %.3f a3 %.1f; clothed see summary.json' % (
        Q.run(Q.REF_BARE, Q.REF_BARE, Q.DEF_MASK, quiet=True)['ref_measure']['edge_width_median'],
        Q.run(Q.REF_BARE, Q.REF_BARE, Q.DEF_MASK, quiet=True)['ref_measure']['edge_width_p75'],
        Q.run(Q.REF_BARE, Q.REF_BARE, Q.DEF_MASK, quiet=True)['ref_measure']['ink_level_median']))
    with open(os.path.join(V, 'summary.json'), 'w') as fh:
        json.dump(out, fh, indent=1, default=float)


if __name__ == '__main__':
    main()
