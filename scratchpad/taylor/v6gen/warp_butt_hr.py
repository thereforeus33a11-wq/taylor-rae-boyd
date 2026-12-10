"""Her-right view: pull the buttock in so the side profile matches her-left (lean build).
python warp_butt_hr.py src dst D
Row-wise horizontal remap: the back outline (image-left) moves right by d(y) (raised cosine, peak D at y 1150,
zero at 950 and 1300); the shift fades to 0 over 200 px into the body (never reaching the glove at x>=815)."""
import sys, cv2, numpy as np
from PIL import Image
src, dst, D = sys.argv[1], sys.argv[2], float(sys.argv[3])
a = np.asarray(Image.open(src).convert('RGB'))
H, W = a.shape[:2]
bg = np.median(a[5:40, 5:40].reshape(-1, 3), 0)
m = np.abs(a.astype(int) - bg).sum(2) > 45
mx = np.tile(np.arange(W, dtype=np.float32), (H, 1)); my = np.tile(np.arange(H, dtype=np.float32)[:, None], (1, W))
for y in range(950, 1300):
    t = (y - 1150) / (200 if y < 1150 else 150)
    d = D * 0.5 * (1 + np.cos(np.pi * t))
    xs = np.where(m[y, 400:1000])[0]
    if not len(xs):
        continue
    xo = xs.min() + 400
    xi = min(xo + 200, 815)
    x = np.arange(W, dtype=np.float32)
    g = np.clip((xi - x) / max(xi - xo, 1), 0, 1)
    mx[y] = x - d * g
out = cv2.remap(a, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
Image.fromarray(out).save(dst)
