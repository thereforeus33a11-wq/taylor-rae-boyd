import sys, os
sys.path.insert(0, 'tools')
import numpy as np, cv2
from f17lib import *
import qgate
r1 = load_rgb(V15[('r1','bare')])
v14 = load_rgb(V14['bare'])
def remap(img, r=4, lo=0.12, hi=0.80, gamma=1.0):
    c, Y, F = ink_coverage(img, r=r, ink_level=12.0)
    # fill colour estimate: grey closing per channel
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1))
    fill = np.stack([cv2.morphologyEx(img[...,i].astype(np.float32), cv2.MORPH_CLOSE, k) for i in range(3)], -1).astype(float)
    c2 = np.clip((c - lo) / (hi - lo), 0, 1) ** gamma
    ink = np.array(V14_INK)
    out = fill * (1 - c2[..., None]) + ink * c2[..., None]
    sel = (c > 0.06)[..., None]
    return np.where(sel, out, img), c
for box in [(682, 207, 919, 433), (560, 0, 1042, 490)]:
    for nm, im in [('v14', v14), ('r1', r1)]:
        w, l, n = qgate.ink_edges(im, box=box, exclude_wedge=False)
        print(box, nm, 'med %.3f p75 %.3f ink %.1f n %d' % (np.median(w), np.percentile(w, 75), np.median(l), len(w)))
    for prm in [(0.12, 0.8), (0.15, 0.7), (0.2, 0.75)]:
        out, c = remap(r1, lo=prm[0], hi=prm[1])
        w, l, n = qgate.ink_edges(out, box=box, exclude_wedge=False)
        print(box, 'remap', prm, 'med %.3f p75 %.3f ink %.1f n %d' % (np.median(w), np.percentile(w, 75), np.median(l), len(w)))
        save_rgb('A/work/remap_test_%s_%s.png' % prm, out)
