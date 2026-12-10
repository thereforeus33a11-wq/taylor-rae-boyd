"""Her-left view: iris to the front's aqua, lower-back pale band, waist gloss to band colour."""
import sys, numpy as np
from PIL import Image
src, dst = sys.argv[1:3]
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32); out = a.copy()
R, G, B = a[..., 0], a[..., 1], a[..., 2]; L = a.mean(-1)
# 1. iris: (36,184,168) -> (16,220,201), white star untouched
y0, y1, x0, x1 = 262, 308, 736, 772
reg = a[y0:y1, x0:x1]
teal = np.clip(((reg[..., 1] - reg[..., 0]) - 40) / 60, 0, 1)[..., None]
k = np.array([16 / 36, 220 / 184, 201 / 168], np.float32)
out[y0:y1, x0:x1] = reg * (1 + (k - 1) * teal)
# 2. lower-back band above the rear waistband, behind the arm
skin = (R - B > 30) & (R > 110) & (L > 85) & (G / np.maximum(R, 1) < 0.86)
pts = []
for x in range(908, 952):
    for y in range(960, 1022):
        if L[y, x] < 70:
            if skin[y - 2, x]: pts.append((x, y))
            break
px = np.array(pts, float)
c = np.polyfit(px[:, 0], px[:, 1], 2)
K = np.array([1.10, 1.33, 1.35], np.float32)
H = 12.0
for x in range(int(px[:, 0].min()) - 2, int(px[:, 0].max()) + 3):
    yw = np.polyval(c, x)
    for y in range(int(yw - H - 3), int(yw) + 2):
        if not skin[y, x]: continue
        cov = np.clip((y - (yw - H)) / 1.5 + 0.5, 0, 1)
        out[y, x] = a[y, x] * (1 + (K - 1) * cov)
print('waistband fit x', px[:, 0].min(), px[:, 0].max())
# 3. wet-looking gloss on the front band -> band colour
y0, y1, x0, x1 = 978, 1014, 752, 804
reg = out[y0:y1, x0:x1]
band = np.array([240, 204, 177], np.float32)
w = np.clip((reg[..., 1] - 208) / 10, 0, 1)[..., None] * (reg[..., 0] > 225)[..., None]
out[y0:y1, x0:x1] = reg * (1 - w) + band * w
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
