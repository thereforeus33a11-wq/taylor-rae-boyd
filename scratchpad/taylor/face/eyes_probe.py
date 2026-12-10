import sys, numpy as np, cv2
from PIL import Image
tags = sys.argv[1:]
EYES = {'L': (150, 235, 250, 300), 'R': (262, 225, 372, 292)}
rows = []
for t in tags:
    p = 'head600.png' if t == 'base' else f'aligned/{t}.png'
    a = np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    Y = 0.3 * R + 0.59 * G + 0.11 * B
    aqua = (G > 150) & (B > 130) & (R < 140) & (G - R > 60)
    white = (Y > 175) & (np.max(a, 2) - np.min(a, 2) < 45) & (B >= R - 6)
    vis = np.zeros(a.shape, np.uint8); vis[...] = (a * 0.35).astype(np.uint8)
    vis[aqua] = (0, 255, 255); vis[white] = (255, 255, 255)
    for k, (x0, y0, x1, y1) in EYES.items():
        m = aqua[y0:y1, x0:x1].astype(np.uint8)
        n, lab, st, cen = cv2.connectedComponentsWithStats(m)
        if n < 2:
            print(t, k, 'no iris'); continue
        i = 1 + np.argmax(st[1:, 4])
        ys, xs = np.where(lab == i)
        (cx, cy), r = cv2.minEnclosingCircle(np.c_[xs, ys].astype(np.float32))
        print(f'{t:14s} {k} aqua area {st[i,4]:4d} centroid ({cen[i][0]+x0:.1f},{cen[i][1]+y0:.1f}) encl ({cx+x0:.1f},{cy+y0:.1f}) r {r:.1f}  bbox x {xs.min()+x0}-{xs.max()+x0} y {ys.min()+y0}-{ys.max()+y0}')
    rows.append(vis[200:310, 130:390])
out = np.concatenate(rows, 0)
Image.fromarray(out).resize((out.shape[1] * 2, out.shape[0] * 2), Image.NEAREST).save('rig/_probe.png')
