"""Artist A: measure the front chest levels with the measure step's conventions (tools/measure_chest.py)
for v14 and for A's candidates, convert the side levels to front px with the chest transform, and run
the agreement / keep checks. Writes A/work/levels.json and prints a table.

Conventions (same as measure_chest.py):
- hem top / bottom at x 708 (892 mirrored): last red run in rows 580-670, extended over ink (L < 90).
- tan line = first row under the hem with 90 <= L < 194 and R - G > 50 (clothed from hem bottom + 1,
  bare from hem bottom - 6).
- fold = lowest skeleton point of the bare outline ink (L < 90) in the chest box, x >= 660.
- breast top (soft, no ink): row in A where the column luminance equals v14's at the v14 top (545),
  median over x 700-740 (the dome warp carries the v14 soft top to its new row).
"""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
import geomA as G  # noqa: E402

MEAS = os.path.join(ROOT, 'fix16', 'chest', 'measure')
ALIGN = json.load(open(os.path.join(MEAS, 'align.json')))
M = json.load(open(os.path.join(MEAS, 'measurements.json')))
TGT = json.load(open(os.path.join(MEAS, 'target.json')))
CH = ALIGN['transforms']['front']['chest']


def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(np.int32)


def lum(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def hem_col(c, b, x):
    Lc, Lb = lum(c), lum(b)
    red = (c[..., 0] > 140) & (c[..., 1] < 95) & (c[..., 2] < 95)
    r = np.where(red[580:670, x])[0]
    runs = [q for q in np.split(r, np.where(np.diff(r) > 2)[0] + 1) if len(q) >= 5]
    run = runs[-1]
    top, bot = run[0] + 580, run[-1] + 580
    while Lc[top - 1, x] < 90:
        top -= 1
    while Lc[bot + 1, x] < 90:
        bot += 1

    def tan_from(img, L, y):
        while y < 700:
            if 90 <= L[y, x] < 194 and img[y, x, 0] - img[y, x, 1] > 50:
                return int(y)
            y += 1
        return None
    return dict(x=x, hem_top=int(top), hem_bottom=int(bot), clothed_tan_from=tan_from(c, Lc, bot + 1),
                bare_tan_from=tan_from(b, Lb, bot - 6))


def outline(b, right=False):
    L = lum(b)
    ink = L < 90
    m = np.zeros_like(ink)
    if right:
        m[540:665, 800:959] = True
    else:
        m[540:665, 641:800] = True
    sk = skeletonize(ink & m)
    yy, xx = np.nonzero(sk)
    if right:
        xx = 1600 - xx
    lower, lateral = {}, {}
    for x, y in zip(xx.tolist(), yy.tolist()):
        if x >= 660:
            lower[x] = max(lower.get(x, 0), y)
        if y < 625 and x < 672:
            lateral[y] = min(lateral.get(y, 9999), x)
    lo = max(lower.items(), key=lambda kv: (kv[1], -abs(kv[0] - 718)))
    lows = [x for x, y in lower.items() if y == lo[1]]
    return dict(lowest_y=int(lo[1]), lowest_x_range=[int(min(lows)), int(max(lows))],
                medial_end_x=int(max(lower)), lateral_min_x=int(min(lateral.values())),
                width=int(max(lower) - min(lateral.values())))


def fold_centroid(b, x0=700, x1=736, right=False):
    """subpixel ink centre (darkness-weighted) of the fold under the apex, mean over columns."""
    L = lum(b)
    ys = []
    for x in range(x0, x1 + 1):
        xc = 1600 - x if right else x
        col = L[630:668, xc]
        w = np.clip(120 - col, 0, None)
        if w.sum() > 0:
            ys.append(float((np.arange(630, 668) * w).sum() / w.sum()))
    return round(float(np.mean(ys)), 2), round(float(np.max(ys)), 2)


def soft_top(b14, bA, right=False):
    L14, LA = lum(b14).astype(float), lum(bA).astype(float)
    L14 = ndi.gaussian_filter(L14, 1.0)
    LA = ndi.gaussian_filter(LA, 1.0)
    out = []
    for x in range(700, 741):
        xc = 1600 - x if right else x
        v = L14[545, xc]
        col = LA[515:575, xc]
        # nearest crossing of v to row 540
        d = col - v
        cr = [515 + i + d[i] / (d[i] - d[i + 1]) for i in range(len(d) - 1) if d[i] == 0 or d[i] * d[i + 1] < 0]
        if cr:
            out.append(min(cr, key=lambda y: abs(y - 540)))
    return round(float(np.median(out)), 1), len(out)


def agreement(c, b, hem_bottom_fn, label):
    """clothed vs bare on visible skin: rows from hem bottom + 2 to 676, inside the allowed mask."""
    mask = np.asarray(Image.open(os.path.join(MEAS, 'allowed_mask.png')).convert('L')) > 127
    diffs = []
    for x in range(641, 960):
        y0 = int(np.ceil(float(hem_bottom_fn(x)))) + 2
        for y in range(y0, 677):
            if mask[y, x]:
                diffs.append(np.abs(c[y, x] - b[y, x]).max())
    d = np.array(diffs)
    return dict(view=label, px=int(d.size), max=int(d.max()), mean=round(float(d.mean()), 2),
                over8=int((d > 8).sum()), over20=int((d > 20).sum()))


def changed(a, b, box):
    x0, y0, x1, y1 = box
    return int((np.abs(a[y0:y1 + 1, x0:x1 + 1] - b[y0:y1 + 1, x0:x1 + 1]).max(-1) > 0).sum())


def main():
    b14 = load(os.path.join(ROOT, 'fix14', 'front', 'bare_v14.png'))
    c14 = load(os.path.join(ROOT, 'fix14', 'front', 'clothed_v14.png'))
    bA = load(os.path.join(HERE, 'bare_v16chest.png'))
    cA = load(os.path.join(HERE, 'clothed_v16chest.png'))
    s, t = CH['s'], CH['t']
    side = {k: v['side'] for k, v in M['levels_side_to_front'].items()}
    side_tan = 629      # MEASURE.md: bare tan line at the front about 629 (side px)
    side_f = {k: round((v - t) / s, 1) for k, v in side.items()}
    side_f['bare_tan_line'] = round((side_tan - t) / s, 1)
    res = dict(chest_transform=dict(s=s, t=t), side_side_px=dict(side, bare_tan_line=side_tan), side_in_front_px=side_f,
               target=TGT['levels'])
    for name, (c, b) in dict(v14=(c14, b14), A=(cA, bA)).items():
        r = {}
        for lab, x in (('left', 708), ('right', 892)):
            r['hem_' + lab] = hem_col(c, b, x)
        r['outline_left'] = outline(b)
        r['outline_right'] = outline(b, right=True)
        r['fold_centroid_left'] = fold_centroid(b)
        r['fold_centroid_right'] = fold_centroid(b, right=True)
        r['soft_top_left'] = soft_top(b14, b)
        r['soft_top_right'] = soft_top(b14, b, right=True)
        res[name] = r
    res['agreement'] = [agreement(c14, b14, G.e14b, 'v14'), agreement(cA, bA, G.e16b, 'A')]
    res['keep'] = dict(
        areola_left_changed_px_bare=changed(b14, bA, (690, 560, 728, 598)),
        areola_right_changed_px_bare=changed(b14, bA, (872, 560, 910, 598)),
        areola_left_changed_px_clothed=changed(c14, cA, (690, 560, 728, 598)),
        areola_right_changed_px_clothed=changed(c14, cA, (872, 560, 910, 598)),
        logo_box_changed_px_clothed=changed(c14, cA, (845, 540, 913, 587)),
        above_y505_changed_px=changed(b14, bA, (0, 0, 1695, 504)) + changed(c14, cA, (0, 0, 1695, 504)),
        total_changed_bare=changed(b14, bA, (0, 0, 1695, 2527)),
        total_changed_clothed=changed(c14, cA, (0, 0, 1695, 2527)))
    # left/right symmetry of the bare change (mirror x' = 1600 - x)
    d = np.abs(bA[495:690, 641:800] - bA[495:690, 801:960][:, ::-1]).max(-1)
    d14 = np.abs(b14[495:690, 641:800] - b14[495:690, 801:960][:, ::-1]).max(-1)
    res['symmetry_bare'] = dict(A_px_over8=int((d > 8).sum()), v14_px_over8=int((d14 > 8).sum()))
    os.makedirs(os.path.join(HERE, 'work'), exist_ok=True)
    json.dump(res, open(os.path.join(HERE, 'work', 'levels.json'), 'w'), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
