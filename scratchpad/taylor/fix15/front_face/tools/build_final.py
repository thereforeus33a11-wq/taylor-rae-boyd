"""Build the v15face outputs from the composites (run from fix15/front_face).
clothed: work/c4.png as is.
bare:    work/b4.png, then
  1. inside the head region (polygon interior, > 3.5 px from the boundary) every pixel outside the visor area is
     copied from the clothed result, so the two heads are pixel-identical except where the visor was;
  2. the faint shirt-seam ghost line on both shoulder tops beside the neck (rows 451-454, x 615-662 and 938-985)
     is removed by vertical interpolation between rows 450 and 455."""
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi

c = np.asarray(Image.open('work/c4.png').convert('RGB')).copy()
b = np.asarray(Image.open('work/b4.png').convert('RGB')).copy()
Hh, Ww = c.shape[:2]

RIGHT = [(800, 484), (808, 489), (815, 487), (835, 479.5), (855, 473.5), (860, 466), (866, 455), (872, 446),
         (880, 446), (890, 447.5), (900, 447.5), (912, 446.5), (925, 445), (935, 443), (948, 441.5), (955, 440),
         (970, 438.5), (985, 439), (1000, 441.5), (1015, 447), (1025, 455), (1033, 470), (1150, 470)]
LEFT = [(1600 - x, y) for x, y in RIGHT[1:]][::-1]
poly = [(450, 0)] + LEFT + RIGHT + [(1150, 0)]
S = 8
big = np.zeros((480 * S, 700 * S), np.uint8)
pts = np.array([[(x - 450) * S + S // 2, y * S + S // 2] for x, y in poly], np.int32)
cv2.fillPoly(big, [pts], 255)
cov = cv2.resize(big.astype(np.float32) / 255, (700, 480), interpolation=cv2.INTER_AREA)
Rin = np.zeros((Hh, Ww), bool); Rin[0:480, 450:1150] = cov > 0.5
dist = ndi.distance_transform_edt(Rin)

la = np.asarray(Image.open('work/s1_warp.png').convert('RGB')).astype(int)
lb = np.asarray(Image.open('work/s1b_warp.png').convert('RGB')).astype(int)
vis = cv2.dilate((np.abs(la - lb).max(2) > 0).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
copy = Rin & (dist > 3.5) & ~vis
b[copy] = c[copy]

bf = b.astype(np.float32)
for x0, x1 in ((615, 663), (938, 986)):
    top, bot = bf[450, x0:x1], bf[455, x0:x1]
    for y in range(451, 455):
        t = (y - 450) / 5.0
        interp = top * (1 - t) + bot * t
        cur = bf[y, x0:x1]
        dark = cur.mean(1) < interp.mean(1) - 4
        cur[dark] = interp[dark]
        bf[y, x0:x1] = cur
b = np.clip(np.round(bf), 0, 255).astype(np.uint8)
Image.fromarray(c).save('clothed_v15face.png')
Image.fromarray(b).save('bare_v15face.png')
d = np.abs(c.astype(int) - b.astype(int)).max(2)
hd = d[:436, 560:1045] > 0
ys, xs = np.where(hd)
print('clothed vs bare differences above the shoulders:', int(hd.sum()), 'px, bbox x', xs.min() + 560, xs.max() + 560, 'y', ys.min(), ys.max())
