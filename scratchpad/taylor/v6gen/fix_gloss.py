"""Remove wet-look gloss patches from tan-line bands, keeping the freckles (dry skin rule).
python fix_gloss.py src dst 'x0,y0,x1,y1;x0,y0,x1,y1'
Gloss = pinkish-white patch (high B/R) inside the pale band; each pixel is relit by band/base so spots keep
their contrast."""
import sys, cv2, numpy as np
from PIL import Image
src, dst, boxes = sys.argv[1:4]
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
out = a.copy()
base = cv2.medianBlur(a.astype(np.uint8), 11).astype(np.float32)
br = base[..., 2] / np.maximum(base[..., 0], 1)
Yb = 0.3 * base[..., 0] + 0.59 * base[..., 1] + 0.11 * base[..., 2]
for bx in boxes.split(';'):
    x0, y0, x1, y1 = map(int, bx.split(','))
    sl = (slice(y0, y1), slice(x0, x1))
    band = (br[sl] < 0.72) & (Yb[sl] > 175)
    col = np.median(base[sl][band], 0)
    skin = (a[sl][..., 0] - a[sl][..., 2] > 25) & (base[sl][..., 0] - base[sl][..., 2] > 35)
    m = np.clip((br[sl] - 0.71) / 0.05, 0, 1) * (Yb[sl] > 175)
    m = cv2.dilate(m, np.ones((5, 5), np.uint8)) * skin
    m = cv2.GaussianBlur(m, (0, 0), 1.0)[..., None]
    # freckle-free colour: where a pixel is no darker than its base it becomes the band colour; spots keep their ratio
    ratio = np.minimum(a[sl] / np.maximum(base[sl], 1), 1.0)
    relit = col * ratio
    out[sl] = a[sl] * (1 - m) + relit * m
    print(bx, 'band', col.astype(int), 'gloss px', int((m > 0.5).sum()))
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
