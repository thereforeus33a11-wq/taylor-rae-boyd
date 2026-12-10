"""Measure the v14 front old lines per column: bare tan line, clothed hem top/bottom, old ink.
Writes work/old_lines.json."""
import json, os
import numpy as np
from scipy import ndimage as ndi
from geomC import *

b = v14('bare'); c = v14('clothed')
lb = b @ [.299, .587, .114]; lc = c @ [.299, .587, .114]
M = allowed()
xs = np.arange(641, 960)


def tanline(x):
    for y in range(592, 668):
        p = b[y, x]
        if lb[y, x] < 110:
            continue
        r = p[1] / max(p[0], 1)
        q = b[y + 2, x]; r2 = q[1] / max(q[0], 1)
        if r < 0.745 and r2 < 0.745 and lb[y + 2, x] > 110:
            return y
    return np.nan


def hemtop(x):
    y0 = 588
    for y in range(y0, 655):
        p = c[y, x]
        if lc[y, x] < 125 and lc[y - 2, x] > 200 and (p.max() - p.min()) < 200:
            return y
    return np.nan


def hembot(x, top):
    # last dark ink row of the band: scan from top+8 for the first strip-coloured pixel
    if np.isnan(top):
        return np.nan
    t = int(top)
    for y in range(t + 8, t + 24):
        p = c[y, x]
        if p[0] > 200 and p[1] > 165 and p[2] > 125 and (p@[.299,.587,.114]) > 175:
            return y - 1
    return np.nan


TL = np.array([tanline(x) for x in xs], float)
HT = np.array([hemtop(x) for x in xs], float)
HB = np.array([hembot(x, t) for x, t in zip(xs, HT)], float)


def fill(a):
    ok = ~np.isnan(a)
    return np.interp(xs, xs[ok], a[ok])


out = dict(xs=xs.tolist(), tan_raw=[None if np.isnan(v) else float(v) for v in TL],
           hemtop_raw=[None if np.isnan(v) else float(v) for v in HT],
           hembot_raw=[None if np.isnan(v) else float(v) for v in HB])
out['tan'] = ndi.median_filter(fill(TL), 7).tolist()
out['hemtop'] = ndi.median_filter(fill(HT), 7).tolist()
out['hembot'] = ndi.median_filter(fill(HB), 7).tolist()
os.makedirs(os.path.join(HERE, 'work'), exist_ok=True)
json.dump(out, open(os.path.join(HERE, 'work', 'old_lines.json'), 'w'))
for i in range(0, len(xs), 8):
    print(xs[i], 'tan', out['tan_raw'][i], '%.0f' % out['tan'][i], 'new %.1f' % tan_line(xs[i]),
          '| hem', out['hemtop_raw'][i], out['hembot_raw'][i], 'new %.1f/%.1f' % (hem_top(xs[i]), hem_bot(xs[i])))
