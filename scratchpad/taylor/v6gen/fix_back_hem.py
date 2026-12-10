"""Back view: shorten the cropped tee so its hem sits just under the sleeve bands, as in the front view."""
import sys, numpy as np, cv2
from PIL import Image
from collections import deque
import json
src, dst = sys.argv[1:3]
P = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
X0, X1, Y0, Y1 = P.get('box', [674, 998, 612, 785])
SEEDS = [tuple(s) for s in P.get('seeds', [(686, 700), (725, 720), (930, 735), (984, 700), (915, 740), (985, 730)])]
KEEP = P.get('keep', 655)
HB0, HB1 = P.get('hemrows', [738, 784])
SK0 = P.get('skin_from', 760)
NEWHEM = P.get('newhem', {'rows': [640, 656], 'strips': [[678, 694], [976, 994]]})
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32); out = a.copy()
R, G, B = a[..., 0], a[..., 1], a[..., 2]; L = a.mean(-1)
H, W = L.shape
shirt = (B > R - 3) & (L > 120)
dark = L < 75
# flood the visible shirt from seeds, bounded by ink
seen = np.zeros((H, W), bool); q = deque()
for s0 in SEEDS:
    found = None
    for r in range(0, 8):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                x_, y_ = s0[0] + dx, s0[1] + dy
                if shirt[y_, x_] and found is None: found = (x_, y_)
        if found: break
    print('seed', s0, '->', found)
    if found and not seen[found[1], found[0]]: q.append(found); seen[found[1], found[0]] = True
while q:
    x, y = q.popleft()
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nx, ny = x + dx, y + dy
        if X0 <= nx < X1 and Y0 <= ny < Y1 and not seen[ny, nx] and shirt[ny, nx]:
            seen[ny, nx] = True; q.append((nx, ny))
flood = seen.copy()
print('shirt px', int(flood.sum()))
# hem cloth below the shirt
redc = (R > G + 45) & (G < 95) & (R > 90)
span = cv2.dilate(flood.astype(np.uint8), np.ones((3, 15), np.uint8)).astype(bool)
hem = np.zeros_like(flood)
if P.get('hem_all'):
    redS = (G < 62) & (R > 90) & (R > 2.2 * G)
    hem[HB0 - 3:HB1 + 1] = redS[HB0 - 3:HB1 + 1]
else:
    hem[HB0 - 3:HB1 + 1] = redc[HB0 - 3:HB1 + 1] & cv2.dilate(span.astype(np.uint8), np.ones((40, 3), np.uint8)).astype(bool)[HB0 - 3:HB1 + 1]
hem[:, :X0] = False; hem[:, X1:] = False
# dark pixels of the hem outline: short vertical runs touching hem cloth or shirt
near = cv2.dilate((hem | flood).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
# hem ink: dark pixels in the hem rows that do not continue vertically like a hair outline
yA, yB = HB0 - 38, HB1 + 26
D = dark[yA:yB, X0 - 2:X1 + 2]
up = np.zeros(D.shape, np.int32); dn = np.zeros(D.shape, np.int32)
for i in range(D.shape[0]):
    prev = up[i - 1] if i else np.zeros(D.shape[1], np.int32)
    m3 = np.maximum(np.maximum(np.roll(prev, 1), prev), np.roll(prev, -1))
    up[i] = np.where(D[i], m3 + 1, 0)
for i in range(D.shape[0] - 1, -1, -1):
    nxt = dn[i + 1] if i < D.shape[0] - 1 else np.zeros(D.shape[1], np.int32)
    m3 = np.maximum(np.maximum(np.roll(nxt, 1), nxt), np.roll(nxt, -1))
    dn[i] = np.where(D[i], m3 + 1, 0)
vert = (up + dn - 1) >= 16
hemink = np.zeros_like(flood)
band = np.zeros_like(flood); band[HB0:HB1] = True
spanx = cv2.dilate((flood | hem).astype(np.uint8), np.ones((1, 13), np.uint8)).astype(bool)
spanx = cv2.dilate(spanx.astype(np.uint8), np.ones((60, 1), np.uint8)).astype(bool)
if P.get('hem_all'):
    spanx = cv2.dilate((flood | hem).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
cand = dark & band & spanx
cand[:, :X0] = False; cand[:, X1:] = False
V = np.zeros_like(flood); V[yA:yB, X0 - 2:X1 + 2] = vert
hemink = cand & ~V
# reddish hem shading left in the band
hem |= band & spanx & ((R > G + 30) & (G < (70 if P.get('hem_all') else 100))) & ~V
M = (flood & (np.arange(H)[:, None] >= KEEP)) | hem | hemink
M = M | (cv2.dilate(M.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & ~dark & ((B > R - 6) | redc | ((R > G + 30) & (L < 120))))
skin = (R - B > 50) & (G > 85) & (R > 120) & (G / np.maximum(R, 1) < 0.70)
ys, xs = np.nonzero(M)
colcache = {}
for x in np.unique(xs):
    y = SK0
    while y < SK0 + 80 and not (skin[y, x] and skin[min(H - 1, y + 2), x]): y += 1
    colcache[x] = a[min(H - 1, y + 3), x] if y < SK0 + 80 else None
for y, x in zip(ys, xs):
    c = colcache.get(x)
    if c is None:
        for d in range(1, 45):
            c = colcache.get(x - d) if colcache.get(x - d) is not None else colcache.get(x + d)
            if c is not None: break
    if c is not None: out[y, x] = c
# smooth the filled skin a little so the column copies do not streak
blur = cv2.GaussianBlur(out, (0, 0), 2.0)
Mf = M & ~dark
out[Mf] = blur[Mf]
# new hem just under the sleeve bands in the two side strips
r0, r1 = NEWHEM['rows']
for (xa, xb) in NEWHEM['strips']:
    for y in range(r0, r1):
        xs_ = [x for x in range(xa, xb) if not dark[y, x] and (shirt[y, x] or M[y, x])]
        for x in xs_:
            if y <= r0 + 1 or y >= r1 - 3: out[y, x] = (16, 10, 10)
            elif y >= r1 - 7: out[y, x] = (128, 24, 34)
            else: out[y, x] = (186, 38, 36)
# skin between the new hem and the old shirt fill (rows 654-656 of the strips)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
