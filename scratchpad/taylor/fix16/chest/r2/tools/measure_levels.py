#!/usr/bin/env python3
"""measure_levels.py - measure the new front chest levels (both halves) and compare them
with the side view (chest transform y_front = y_side + 5.187) and the target.
Writes B/crossview.json."""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BDIR = os.path.abspath(os.path.join(HERE, '..'))
CHEST = os.path.abspath(os.path.join(BDIR, '..'))
ROOT = os.path.abspath(os.path.join(CHEST, '..', '..'))
sys.path.insert(0, HERE)
T_CHEST = 5.187          # align.json transforms.front.chest: y_side = y_front - 5.187


def luma(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(float)


def cross(col, lv, i0, step):
    """first sub-pixel crossing of level lv walking from i0 in direction step."""
    i = i0
    while 0 < i < len(col) - 1:
        a, b = col[i], col[i + step]
        if (a - lv) * (b - lv) <= 0 and a != b:
            return i + step * (lv - a) / (b - a)
        i += step
    return np.nan


def measure(bare, clo, x_ap):
    Yb, Yc = luma(bare), luma(clo)
    out = {}
    # hem top / bottom at the apex column (clothed): red band + ink run, half-level crossings
    col, rgb = Yc[590:680, x_ap], clo[590:680, x_ap]   # below the logo
    band = (rgb[:, 0] - rgb[:, 1] > 90) | (col < 70)      # round 2: > 40 also caught the lower-pole tan
    idx = np.nonzero(band)[0]
    i0, i1 = idx[0], idx[np.nonzero(np.diff(idx) > 1)[0][0]] if np.any(np.diff(idx) > 1) else idx[-1]
    top = cross(col, (col[i0 - 3] + col[i0:i0 + 3].min()) / 2, i0 - 3, 1)
    j = i1 + 1
    bot = cross(col, (col[j + 2] + col[i1 - 2:i1 + 1].min()) / 2, i1 - 2, 1)
    out['hem_top'] = 590 + top + 0.5
    out['hem_bottom'] = 590 + bot + 0.5
    # bare tee-tan line at the apex column: R-G step (pale ~30 -> tan ~60), half level
    rg = bare[600:660, x_ap, 0] - bare[600:660, x_ap, 1]
    k = int(np.nonzero(rg > 48)[0][0])
    out['tan_line'] = 600 + cross(rg, (rg[k - 3] + rg[k + 2]) / 2, k - 3, 1) + 0.5
    # nipple: darkest areola/nipple centroid in a 15 px box (bare)
    sub = Yb[579 - 7:579 + 8, x_ap - 7:x_ap + 8]
    wgt = np.clip(sub.max() - sub, 0, None) ** 2
    yy, xx = np.mgrid[579 - 7:579 + 8, x_ap - 7:x_ap + 8]
    out['nipple'] = [float((wgt * (xx + 0.5)).sum() / wgt.sum()), float((wgt * (yy + 0.5)).sum() / wgt.sum())]
    # lowest fold = lowest ink centre (bare), searched within 75 px of the apex
    sgn = 1 if x_ap < 800 else -1
    xs = np.arange(x_ap - 55, x_ap + 70) if sgn > 0 else np.arange(x_ap - 70, x_ap + 56)
    lows = []
    for x in xs:
        c = Yb[620:680, x]
        ink = np.nonzero(c < 60)[0]
        if len(ink):
            seg = ink[-1]
            run = ink[ink >= seg - 5]
            w = np.clip(190 - c, 0, None)
            lo, hi = max(run[0] - 2, 0), min(run[-1] + 3, len(c))
            lows.append((620 + (w[lo:hi] * (np.arange(lo, hi) + 0.5)).sum() / w[lo:hi].sum(), x))
    lows = np.array(lows)
    i = int(np.argmax(lows[:, 0]))
    out['fold'] = float(lows[i, 0])
    out['fold_x'] = float(lows[i, 1] + 0.5)
    # width (as target.json shape.width = mound extent 654..786): lateral = outermost
    # lower-contour ink centre over y 580-620; medial = innermost ink end (pixel edges;
    # the mirror axis is the pixel-edge line x = 800.5, i.e. pixel i <-> 1600 - i)
    lats = []
    for y in range(580, 621):
        rr = np.arange(645, 672) if sgn > 0 else np.arange(1600 - 672, 1600 - 645 + 1)
        wv = np.clip(185 - Yb[y, rr], 0, None)
        if wv.sum() > 100:
            lats.append((wv * (rr + 0.5)).sum() / wv.sum())
    lat = float(min(lats)) if sgn > 0 else float(max(lats))
    reg = Yb[600:650, 740:800] if sgn > 0 else Yb[600:650, 801:861]
    ys, xs2 = np.nonzero(reg < 90)
    med = float((740 + xs2.max() + 1) if sgn > 0 else (801 + xs2.min()))
    out['lateral_ink_x'] = lat
    out['medial_ink_end_x'] = med
    out['width'] = abs(med - lat)
    return out


def main():
    bare = load(os.path.join(BDIR, 'bare_v16chest.png'))
    clo = load(os.path.join(BDIR, 'clothed_v16chest.png'))
    b14 = load(os.path.join(ROOT, 'fix14', 'front', 'bare_v14.png'))
    c14 = load(os.path.join(ROOT, 'fix14', 'front', 'clothed_v14.png'))
    prox = np.load(os.path.join(BDIR, 'work', 'proxy.npz'))
    # breast top from the proxy height along the apex column (side: steepest 526, inflection 534)
    X0, X1, Y0, Y1, SS = [float(v) for v in prox['grid']]
    B = prox['B']
    j = int((709.5 - X0) * SS)
    yy = Y0 + (np.arange(B.shape[0]) + 0.5) / SS
    up = yy < 579
    b = B[:, j]
    db = np.gradient(b, yy)
    d2 = np.gradient(db, yy)
    sel = np.nonzero(up & (yy > 505))[0]
    steep = float(yy[sel[np.argmax(db[sel])]])
    # inflection on the upper slope: d2 changes from + (rising concave-up) to - (dome),
    # take the zero crossing below the steepest point
    k = [i for i in sel if yy[i] > steep and d2[i] <= 0]
    infl = float(yy[k[0]]) if k else float('nan')
    first = float(yy[np.nonzero(b > 0.02 * b.max())[0][0]])
    top_info = dict(steepest=steep, inflection=infl, bump_start_2pct=first)
    res = {}
    res['new_left'] = measure(bare, clo, 709)
    res['new_right'] = measure(bare, clo, 891)
    res['v14_left'] = measure(b14, c14, 709)
    meta = json.load(open(os.path.join(BDIR, 'work', 'proxy_meta.json')))
    res['proxy'] = dict(apex=meta['apex'], R_UP=meta['R_UP'], H=meta['H'], breast_top=top_info,
                        breast_top_mid=(top_info['steepest'] + top_info['inflection']) / 2)
    side = dict(breast_top=530, nipple=576, apex=572, hem_top=600, hem_bottom=613, tan_line=629, fold=646)
    # mound width as target.json shape.width: lateral outer ink edge .. medial edge of the
    # proxy footprint (soft, no ink) on the mound-centre row y 593
    iy = int((593.5 - Y0) * SS)
    row = B[iy]
    xsS = X0 + (np.arange(B.shape[1]) + 0.5) / SS
    med_fp = float(xsS[np.nonzero(row > 1e-4 * B.max())[0].max()])      # footprint edge (B > 0)
    med_2 = float(xsS[np.nonzero(row > 0.02 * B.max())[0].max()])      # where B > 2 % of max
    tp = np.array(json.load(open(os.path.join(CHEST, 'measure', 'target.json')))['left']['lower_contour_ink']['points'])
    for k in ('new_left', 'v14_left'):
        res[k]['lateral_outer_edge_x'] = res[k]['lateral_ink_x'] - 1.45
    res['new_left']['medial_mound_edge_x'] = med_fp
    res['new_left']['mound_width'] = med_fp - res['new_left']['lateral_outer_edge_x']
    res['new_left']['medial_B2pct_x'] = med_2
    res['target_ink_medial_end_x'] = float(tp[:, 0].max())
    res['side_in_front_px'] = {k: v + T_CHEST for k, v in side.items()}
    res['side_px'] = side
    res['target'] = dict(breast_top=535, nipple=579, hem_top=605, hem_bottom=618, tan_line=627, fold=651, width=132)
    json.dump(res, open(os.path.join(BDIR, 'crossview.json'), 'w'), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
