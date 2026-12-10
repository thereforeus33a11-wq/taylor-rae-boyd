"""Measure v14 front geometry needed by artist A (subpixel). Read-only on fix14.
Writes A/work/geom14.json."""
import json, os
import numpy as np
from PIL import Image
from scipy.interpolate import UnivariateSpline

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
F14 = os.path.join(ROOT, 'fix14', 'front')
C = np.asarray(Image.open(os.path.join(F14, 'clothed_v14.png')).convert('RGB')).astype(float)
Bm = np.asarray(Image.open(os.path.join(F14, 'bare_v14.png')).convert('RGB')).astype(float)
lum = lambda a: a[..., 0] * .299 + a[..., 1] * .587 + a[..., 2] * .114
LC, LB = lum(C), lum(Bm)
red = (C[..., 0] > 100) & (C[..., 1] < 90) & (C[..., 2] < 90) & (C[..., 0] - C[..., 1] > 50)
Q = lambda a: (a[..., 0] - a[..., 2]) / np.maximum(a[..., 0], 1)
QC, QB = Q(C), Q(Bm)


def cross(prof, y0, thr, rising):
    """first subpixel crossing of thr in prof (array starting at row y0)."""
    for i in range(len(prof) - 1):
        a, b = prof[i], prof[i + 1]
        if (not rising and a >= thr > b) or (rising and a < thr <= b):
            return y0 + i + (a - thr) / (a - b)
    return None


rows = {}
for x in range(641, 801):
    col = red[585:665, x]
    ys = np.where(col)[0]
    if not len(ys):
        continue
    runs = np.split(ys, np.where(np.diff(ys) > 1)[0] + 1)
    run = max(runs, key=len)
    if len(run) < 5:
        continue
    r0, r1 = run[0] + 585, run[-1] + 585
    # top edge: going up from r0 find light shirt; the crossing of 128 (light above, dark below)
    y = r0
    while LC[y, x] < 128 and y > 560:
        y -= 1
    et = cross(LC[y:y + 6, x], y, 128, rising=False)
    y = r1
    while LC[y, x] < 128 and y < 690:
        y += 1
    eb = cross(LC[y - 4:y + 2, x], y - 4, 128, rising=True)
    # strip->tan in clothed: Q rises through 0.36 below eb
    tc = cross(QC[int(eb) + 1:int(eb) + 30, x], int(eb) + 1, 0.36, rising=True)
    tb = cross(QB[int(eb) - 8:int(eb) + 30, x], int(eb) - 8, 0.36, rising=True)
    rows[x] = dict(top=et, bot=eb, tan_c=tc, tan_b=tb)

xs = np.array(sorted(rows))
def fit(key, lo, hi, s=6.0, maxdev=1.5):
    X = np.array([x for x in xs if lo <= x <= hi and rows[x][key] is not None], float)
    Y = np.array([rows[int(x)][key] for x in X], float)
    keep = np.ones(len(X), bool)
    for _ in range(3):
        sp = UnivariateSpline(X[keep], Y[keep], s=s * keep.sum() / 50.0, k=3)
        dev = np.abs(Y - sp(X))
        keep = dev < max(maxdev, np.percentile(dev, 70) * 2.5)
    return sp, X, Y, keep

out = {}
for key, lo, hi in [('top', 641, 800), ('bot', 641, 800), ('tan_c', 660, 800), ('tan_b', 690, 800)]:
    sp, X, Y, keep = fit(key, lo, hi)
    xx = np.arange(lo, hi + 1)
    out[key] = dict(x=[int(v) for v in xx], y=[round(float(v), 3) for v in sp(xx)],
                    raw=[[int(a), round(float(b), 2), bool(k)] for a, b, k in zip(X, Y, keep)])
    print(key, 'kept %d/%d' % (keep.sum(), len(keep)), ' '.join('%d:%.1f' % (x, sp(x)) for x in range(lo, hi + 1, 10)))

# bare lateral contour ink centreline x(y) for y 560..640 (dark-weighted centroid, x 645..700)
lat = []
for y in range(560, 641):
    lo = 645
    r = LB[y, lo:705]
    w = np.clip((150 - r) / 130, 0, 1)
    # first ink run only (the breast contour), skip the torso contour (x<645)
    idx = np.where(w > 0.05)[0]
    if not len(idx):
        continue
    runs = np.split(idx, np.where(np.diff(idx) > 1)[0] + 1)
    run = runs[0]
    ww = w[run]
    lat.append([y, round(float(lo + (ww * run).sum() / ww.sum()), 3), round(float(ww.sum()), 3)])
out['lateral_ink_bare'] = lat
# bare bottom contour per column (y centroid in 615..662)
bot = []
for x in range(660, 790):
    r = LB[612:662, x]
    w = np.clip((150 - r) / 130, 0, 1)
    if w.sum() < 0.3:
        continue
    bot.append([x, round(float((w * np.arange(612, 662)).sum() / w.sum()), 3), round(float(w.sum()), 3)])
out['bottom_ink_bare'] = bot
os.makedirs(os.path.join(HERE, 'work'), exist_ok=True)
json.dump(out, open(os.path.join(HERE, 'work', 'geom14.json'), 'w'), indent=0)
print('lateral', lat[::6])
