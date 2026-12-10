import json, os, sys
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, '.')
exec(open('../work/probe.py').read().split('item, on, x0')[0])
item, on = sys.argv[1], [sys.argv[2]]
box = tuple(map(int, sys.argv[3:7])); x0, y0, x1, y1 = box
o, _ = compose([item], on, box=box)
dev = np.abs(o - L.bg).max(2); isbg = dev <= 3
foot = (L.rgba(item))[y0:y1, x0:x1, 3] > 0
n, lab, st, _ = cv2.connectedComponentsWithStats(isbg.astype(np.uint8), 4)
border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
pk = np.zeros(isbg.shape, bool)
for i in range(1, n):
    if i not in border and (foot & (lab == i)).any(): pk |= lab == i
ys, xs = np.nonzero(pk); len(xs) and print('pockets bbox', xs.min()+x0, ys.min()+y0, xs.max()+x0, ys.max()+y0)
img = np.clip(o, 0, 255).astype(np.uint8).copy()
mk = img.copy(); mk[pk] = (0, 255, 0)
s = int(sys.argv[7])
both = np.concatenate([img, np.full((y1-y0, 3, 3), 30, np.uint8), mk], 1)
Image.fromarray(both).resize((both.shape[1]*s, both.shape[0]*s), Image.NEAREST).save(sys.argv[8])
