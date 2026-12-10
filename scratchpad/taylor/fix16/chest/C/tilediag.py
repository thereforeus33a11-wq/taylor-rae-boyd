import sys, numpy as np, cv2
sys.path.insert(0, '../tools')
import qgate_chest as q
from scipy import ndimage as ndi
from geomC import *
cand = load(sys.argv[1]); ref = load(sys.argv[2]); M = allowed(); region = ndi.binary_dilation(M, iterations=3)
Yc, Yr = q.luma(cand), q.luma(ref)
Lc = cv2.Laplacian(Yc, cv2.CV_64F, ksize=1); Lr = cv2.Laplacian(Yr, cv2.CV_64F, ksize=1)
x0, y0, x1, y1 = q.bbox(region, 0); T = 12
rows = []
for ty in range(y0, y1 - T + 1, T):
    for tx in range(x0, x1 - T + 1, T):
        if not region[ty:ty + T, tx:tx + T].all(): continue
        vr = Lr[ty:ty + T, tx:tx + T].var()
        if vr < 20: continue
        mc = cand[ty:ty + T, tx:tx + T].reshape(-1, 3).mean(0); mr = ref[ty:ty + T, tx:tx + T].reshape(-1, 3).mean(0)
        if np.abs(mc - mr).max() > 6: continue
        kc = (Yc[ty:ty + T, tx:tx + T] < 140).sum(); kr = (Yr[ty:ty + T, tx:tx + T] < 140).sum()
        if kr > 4 and not (0.5 * kr <= kc <= 1.6 * kr): continue
        vc = Lc[ty:ty + T, tx:tx + T].var()
        same = np.abs(cand[ty:ty + T, tx:tx + T] - ref[ty:ty + T, tx:tx + T]).max() == 0
        rows.append((tx, ty, vr, vc, vc / vr, same))
rows.sort(key=lambda r: (r[3] - r[2]))
tot_r = sum(r[2] for r in rows); tot_c = sum(r[3] for r in rows)
print('matched', len(rows), 'ratio %.3f' % (tot_c / tot_r), 'identical tiles', sum(r[5] for r in rows))
for r in rows[:15]: print('tile (%d,%d) ref %.0f cand %.0f ratio %.2f same %s' % r)
