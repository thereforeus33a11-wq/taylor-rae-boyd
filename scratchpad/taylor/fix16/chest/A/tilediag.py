"""list the gate's matched b1 tiles with their Laplacian ratio (worst first). python tilediag.py cand ref"""
import sys, os
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import qgate_chest as Q
cand = Q.load_rgb(sys.argv[1]); ref = Q.load_rgb(sys.argv[2])
mask = np.asarray(Image.open(Q.DEF_MASK).convert('L')) > 127
region = Q.region_from_mask(mask)
Yc, Yr = Q.luma(cand), Q.luma(ref)
Lc = cv2.Laplacian(Yc, cv2.CV_64F, ksize=1); Lr = cv2.Laplacian(Yr, cv2.CV_64F, ksize=1)
x0, y0, x1, y1 = Q.bbox(region, 0); T = 12; rows = []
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
        rows.append((vc - vr, tx, ty, vr, vc, int(np.abs(cand[ty:ty+T,tx:tx+T]-ref[ty:ty+T,tx:tx+T]).max(-1).astype(bool).sum())))
rows.sort()
print('matched', len(rows), 'sum ratio %.3f' % (sum(r[4] for r in rows) / sum(r[3] for r in rows)))
for r in rows[:14]:
    print('tile x%d y%d  ref %.0f cand %.0f  (delta %.0f) changed px %d' % (r[1], r[2], r[3], r[4], r[0], r[5]))
