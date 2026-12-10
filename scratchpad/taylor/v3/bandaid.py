"""Recolour the grey band-aid to the muted greyish beige from the spec, keeping its shading and outlines."""
import sys, numpy as np, cv2
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
im = np.array(Image.open(src).convert("RGB")).astype(np.float32)
y0, y1, x0, x1 = 1700, 1860, 940, 1080
sub = im[y0:y1, x0:x1]
mx, mn = sub.max(2), sub.min(2)
grey = ((mx - mn) < 38) & (mx > 95)
n, lab, st, cen = cv2.connectedComponentsWithStats(grey.astype(np.uint8), connectivity=4)
keep = np.zeros_like(grey)
for i in range(1, n):
    x, y, w, h, a = st[i]
    touches = x == 0 or y == 0 or x + w == sub.shape[1] or y + h == sub.shape[0]
    if not touches and a > 15:
        keep |= lab == i
        print("component", i, "bbox", x + x0, y + y0, w, h, "area", a)
# include the antialiased fringe between the band-aid and its own outline
keep = cv2.dilate(keep.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ((mx - mn) < 60) & (mx > 70)
lum = sub.mean(2)
lo, hi = np.percentile(lum[keep], [3, 97])
t = np.clip((lum - lo) / (hi - lo), 0, 1)[..., None]
shade, light = np.array([174, 137, 115.]), np.array([211, 184, 162.])
col = shade + (light - shade) * t
# keep the original lightness structure: blend toward the new colour by saturation only
a = keep[..., None].astype(np.float32)
a = cv2.GaussianBlur(a[..., 0], (3, 3), 0.6)[..., None]
sub2 = sub * (1 - a) + col * a
out = im.copy(); out[y0:y1, x0:x1] = sub2
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).crop((900, 1680, 1110, 1880)).resize((630, 600), Image.LANCZOS).save(dst.replace(".png", "_knee.png"))
