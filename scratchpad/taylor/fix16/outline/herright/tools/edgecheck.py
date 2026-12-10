#!/usr/bin/env python3
"""Find silhouette stretches whose outermost figure pixels are light (halo / band outside the line / missing ink).
python3 edgecheck.py IMAGE NAME OUTDIR
"""
import sys, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

img = np.array(Image.open(sys.argv[1]).convert("RGB")).astype(float)
name, out = sys.argv[2], sys.argv[3]
H, W, _ = img.shape
# background model: smooth estimate from border-connected flat region
lum = img @ np.array([0.2126, 0.7152, 0.0722])
dev = np.abs(img - np.array([202, 202, 203])).max(2)
bgc = dev <= 4
lab, n = ndi.label(bgc)
border = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
bg = np.isin(lab, list(border))
fig = ~bg
fig[:453] = False
# outermost figure pixels: figure pixels 4-adjacent to bg
er = ndi.binary_erosion(fig, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]))
rim = fig & ~er
rim[:455] = False
# for each rim pixel: is there ink (lum<70) within 2 px?
ink = lum < 70
near_ink = ndi.binary_dilation(ink, iterations=2)
light = rim & (lum > 150) & ~near_ink
# second ring: pixel 1 further in also light & no ink -> stronger
lab2, n2 = ndi.label(ndi.binary_dilation(light, iterations=2))
res = []
for i, sl in enumerate(ndi.find_objects(lab2)):
    m = (lab2[sl] == i + 1) & light[sl]
    cnt = int(m.sum())
    if cnt < 4:
        continue
    ys, xs = np.where(m)
    res.append(dict(box=[int(sl[1].start), int(sl[0].start), int(sl[1].stop), int(sl[0].stop)], n=cnt,
                    rgb=[int(v) for v in img[sl][m].mean(0)]))
res.sort(key=lambda r: r["box"][1])
for r in res:
    print(r)
json.dump(res, open(f"{out}/{name}_edgecheck.json", "w"))
# outer fringe: background-side pixels 1-3 px outside the figure with deviation 2..4 -> faint halo
