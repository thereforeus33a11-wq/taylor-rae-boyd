"""Image-left outer hair edge: remove the near-doubled stroke (shared by clothed and bare).
From y ~284 to ~334 a thin lock runs along the silhouette: silhouette ink | white + cream lock (3-4 px) | the lock's inner
ink line | a blue-grey band | khaki hair. The two ink lines 3-6 px apart read as a doubled outline. Per row, the inner ink
line (second dark run 2-12 px inside the silhouette run, with its AA) and the blue-grey band right after it are replaced by
the lock's cream, so one silhouette stroke remains, the lock reads as a light strip with a cel edge onto the khaki hair.
The replacement fades in over y 284-292 and out over 326-334, so the inner line tapers out like a strand line."""
import numpy as np

def apply(a, y0=284, y1=335, x_start=615):
    a = a.astype(np.float32); out = a.copy()
    L = a @ np.array([0.299, 0.587, 0.114])
    n = 0
    for y in range(y0, y1):
        w = min(1.0, (y - y0 + 1) / 8.0, (y1 - y) / 8.0)
        row = L[y]
        x = x_start
        while x < 700 and row[x] >= 110: x += 1
        if x >= 700: continue
        while x < 700 and row[x] < 110: x += 1
        s1 = x
        g = x
        while g < s1 + 13 and row[g] >= 110: g += 1
        if g >= s1 + 13 or g - s1 < 2: continue
        lock = a[y, s1:g]
        creamy = lock[(lock[:, 0] - lock[:, 2] > 30) & (lock[:, 0] > 200)]
        if len(creamy) == 0: continue
        cream = np.median(creamy, 0)
        e0 = g - 1 if (row[g - 1] < (cream @ np.array([0.299, 0.587, 0.114])) - 25) else g
        e1 = g
        while e1 < g + 6 and row[e1] < 110: e1 += 1
        # AA after the ink and the blue-grey band
        while e1 < g + 12 and (a[y, e1, 0] - a[y, e1, 2] < 32 or row[e1] < 130):
            e1 += 1
        out[y, e0:e1] = a[y, e0:e1] * (1 - w) + cream * w
        # stray blue-grey AA pixels just past the replaced span -> mean of their non-bluish row neighbours
        for xx in range(e1, e1 + 4):
            p = out[y, xx]
            if p[0] - p[2] < 32 and 110 < p @ np.array([0.299, 0.587, 0.114]) < 205:
                lft = out[y, xx - 1]; rgt = out[y, xx + 1]
                if rgt[0] - rgt[2] < 32: rgt = out[y, xx + 2]
                out[y, xx] = p * (1 - w) + (lft + rgt) / 2 * w
        n += 1
    return out, dict(rows=n)
