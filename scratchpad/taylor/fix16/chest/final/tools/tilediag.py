#!/usr/bin/env python3
"""tilediag.py cand ref - list qgate b1 structured tiles: matched or why not."""
import sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
import qgate_chest as Q
cand, ref = Q.load_rgb(sys.argv[1]), Q.load_rgb(sys.argv[2])
mask = np.asarray(Image.open(Q.DEF_MASK).convert('L')) > 127
region = Q.region_from_mask(mask, 3)
import cv2
Yc, Yr = Q.luma(cand), Q.luma(ref)
Lr = cv2.Laplacian(Yr, cv2.CV_64F, ksize=1); Lc = cv2.Laplacian(Yc, cv2.CV_64F, ksize=1)
x0, y0, x1, y1 = Q.bbox(region, 0)
T = 12
for ty in range(y0, y1 - T + 1, T):
    for tx in range(x0, x1 - T + 1, T):
        if not region[ty:ty + T, tx:tx + T].all():
            continue
        vr = Lr[ty:ty + T, tx:tx + T].var()
        if vr < 20:
            continue
        mc = cand[ty:ty + T, tx:tx + T].reshape(-1, 3).mean(0); mr = ref[ty:ty + T, tx:tx + T].reshape(-1, 3).mean(0)
        dm = np.abs(mc - mr).max()
        kc = (Yc[ty:ty + T, tx:tx + T] < 140).sum(); kr = (Yr[ty:ty + T, tx:tx + T] < 140).sum()
        okk = not (kr > 4 and not (0.5 * kr <= kc <= 1.6 * kr))
        st = 'MATCH' if (dm <= 6 and okk) else 'no'
        if tx < 802 or '--all' in sys.argv:
            print('%4d %4d %-5s dmean %5.1f dark %3d/%3d lapvar r %.0f c %.0f' % (tx, ty, st, dm, kc, kr, vr, Lc[ty:ty + T, tx:tx + T].var()))
