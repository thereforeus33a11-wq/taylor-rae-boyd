import numpy as np, sys
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
lum = (im * [0.3, 0.59, 0.11]).sum(-1)
out = im.copy()
rec = {}
for y in range(1370, 2420):
    row = lum[y]; runs = []
    x = 1250
    while x > 700 and len(runs) < 2:
        if row[x] < 95:
            x1 = x
            while x > 700 and row[x - 1] < 95: x -= 1
            runs.append((x, x1))
        x -= 1
    if len(runs) < 2: continue
    (o0, o1), (i0, i1) = runs
    g0, g1 = i1 + 1, o0 - 1
    if not (3 <= g1 - g0 + 1 <= 30): continue
    strip = im[y, g0:g1 + 1]
    skin = ((strip[:, 0] > 120) & (strip[:, 0] > strip[:, 1]) & (strip[:, 1] > strip[:, 2])).mean()
    if skin < 0.6: continue
    rec[y] = (i1, o1)
ys = np.array(sorted(rec)); print('rows', len(ys), ys.min(), ys.max())
# keep the longest run of consecutive rows with smooth edges
segs = []; cur = [ys[0]]
for a, b in zip(ys[:-1], ys[1:]):
    if b - a <= 2 and abs(rec[b][0] - rec[a][0]) <= 4: cur.append(b)
    else: segs.append(cur); cur = [b]
segs.append(cur)
seg = max(segs, key=len); print('segment', seg[0], seg[-1], len(seg), 'others', [(s[0], s[-1]) for s in segs if s is not seg and len(s) > 5])
Y = np.array(seg); I1 = np.array([rec[y][0] for y in seg], float); O1 = np.array([rec[y][1] for y in seg], float)
I1s = np.convolve(np.pad(I1, 3, mode='edge'), np.ones(7) / 7, 'valid')
for y in range(Y[0], Y[-1] + 1):
    i1 = np.interp(y, Y, I1s); o1 = np.interp(y, Y, O1)
    bg = np.median(im[y, 1150:1240], axis=0)
    xe = int(np.ceil(o1)) + 3
    for x in range(int(np.floor(i1)), xe + 1):
        w = np.clip(x - i1, 0, 1)  # partial cover at the contour
        out[y, x] = im[y, x] * (1 - w) + bg * w if x <= i1 + 1 else bg
# taper the ends over 12 rows so the cut joins the untouched rows smoothly
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
