"""Iris centres: saturated aqua/teal blobs inside the face box. Read-only."""
import sys, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/g1/tools')
from crop import P
def iris(key, box):
    im = cv2.imread(P[key])  # BGR
    x0, y0, x1, y1 = box
    sub = im[y0:y1, x0:x1]
    hsv = cv2.cvtColor(sub, cv2.COLOR_BGR2HSV)
    H, S, V = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
    m = ((H >= 75) & (H <= 95) & (S > 110) & (V > 90)).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8)
    res = []
    for i in range(1, n):
        if st[i, 4] < 40: continue
        ys, xs = np.nonzero(lab == i)
        res.append((st[i, 4], xs.mean()+x0, ys.mean()+y0, xs.min()+x0, xs.max()+x0, ys.min()+y0, ys.max()+y0))
    res.sort(key=lambda r: -r[0])
    return res
for key, box in [('af7', (680, 200, 920, 320)), ('fb', (680, 220, 920, 320)), ('fc', (680, 220, 920, 320))]:
    print(key)
    for r in iris(key, box)[:4]:
        print('  area %d  centre (%.1f, %.1f)  x %d-%d  y %d-%d' % r)
