"""Stage 7: leg-opening tan line made a smooth curve (no echo of the pocket-lining tips), identical in both images."""
import numpy as np, cv2, sys
RP = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose2/'
sys.path.insert(0, RP)
from geom import *
from seg2 import ld
from build_util import *
SC = ld(RP + 'stage6_C.png'); SB = ld(RP + 'stage6_B.png')
def tanb(img, x, y0=1120, y1=1236):
    gr = img[y0:y1, x, 1] / np.maximum(img[y0:y1, x, 0], 1)
    k = np.nonzero(gr > 0.76)[0]
    return y0 + k.max() + 0.5 if len(k) else np.nan
def hem(x, b):
    for y in range(int(b), 1080, -1):
        p = SC[y, x]
        if not (p[0] - p[2] > 30 and p.mean() > 110): return y
    return 1080
from scipy.ndimage import median_filter
newb = {}
for xs, (xa, ya), (xb, yb) in (((578, 773), (575, 1166), (770, 1205)), ((828, 1033), (1035, 1151), (830, 1192))):
    X = np.arange(*xs)
    bo = np.array([tanb(SC, x) for x in X])
    ok = ~np.isnan(bo)
    bo = np.interp(X, X[ok], bo[ok])
    bo = median_filter(bo, 9, mode='nearest')
    t = np.abs(X - xa) / abs(xb - xa)
    cur = ya + (yb - ya) * t ** 1.6
    hm = np.array([hem(x, b) for x, b in zip(X, bo)])
    # smooth upper envelope of (curve, hem + 10): no corner where the lining tip pushes the line down
    from scipy.ndimage import gaussian_filter1d
    for _ in range(6):
        cur = np.maximum(cur, hm + 10)
        cur = gaussian_filter1d(cur, 9, mode='nearest')
    cur = np.maximum(cur, hm + 8)
    w = np.clip(np.minimum(X - X[0], X[-1] - X) / 12.0, 0, 1)
    tb = bo + (cur - bo) * w
    for x, b0, b1, h in zip(X, bo, tb, hm):
        newb[x] = (b0, b1, h)
M = 5
for img in (SC, SB):
    src = img.copy()
    for x, (b0, b1, h) in newb.items():
        lo = int(max(min(b0, b1) - 12, h + 2)); hi = int(max(b0, b1) + 12)
        for y in range(lo, hi + 1):
            pale = src[y, x] if y < b0 - M else src[int(b0 - M), x]
            tan = src[y, x] if y > b0 + M else src[int(b0 + M) + 1, x]
            t_ = np.clip((y - b1) / 3.0 + 0.5, 0, 1); t_ = t_ * t_ * (3 - 2 * t_)
            img[y, x] = pale * (1 - t_) + tan * t_
np.save(RP + 'gen/legtan.npy', np.array([(x, *v) for x, v in newb.items()]))
sv(SC, RP + 'stage7_C.png'); sv(SB, RP + 'stage7_B.png')
print('done', len(newb))
