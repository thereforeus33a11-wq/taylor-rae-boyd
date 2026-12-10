"""Remove drawn circles (sweat beads) from the white shirt by local fill.
python v5/beadfix.py src dst box [box ...]"""
import sys, numpy as np, cv2
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32); out = a.copy()
L = 0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2]
for b in sys.argv[3:]:
    x0, y0, x1, y1 = map(int, b.split(','))
    sub = L[y0:y1, x0:x1]
    m = (sub < 225).astype(np.uint8)
    m = cv2.dilate(m, np.ones((3, 3), np.uint8)).astype(bool)
    full = np.zeros(L.shape, bool); full[y0:y1, x0:x1] = m
    keep = np.zeros(L.shape, np.float32); keep[y0 - 8:y1 + 8, x0 - 8:x1 + 8] = 1
    keep *= ~full
    keep *= (L > 150)  # shirt white or lavender shade, not ink/red
    keep *= (np.abs(a[..., 0] - a[..., 1]) < 25)
    num = cv2.GaussianBlur(a * keep[..., None], (0, 0), 3); den = cv2.GaussianBlur(keep, (0, 0), 3)[..., None]
    fill = num / np.maximum(den, 1e-3)
    out[full] = fill[full]
    print(b, int(full.sum()))
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(sys.argv[2])
