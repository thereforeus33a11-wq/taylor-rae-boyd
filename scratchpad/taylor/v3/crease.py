"""Remove the knee crease line where it crosses over the band-aid (inside the band-aid only)."""
import sys, numpy as np, cv2
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
im = np.array(Image.open(src).convert("RGB"))
y0, y1, x0, x1 = 1700, 1860, 940, 1080
sub = im[y0:y1, x0:x1].astype(np.int32)
mx, mn = sub.max(2), sub.min(2)
# band-aid fill: the beige we painted (low-ish saturation, R>G>B, mid-light)
fill = (sub[..., 0] > 150) & (sub[..., 0] - sub[..., 2] > 30) & (sub[..., 0] - sub[..., 2] < 75) & (mx - mn < 80) & (sub[..., 1] > 120)
n, lab, st, _ = cv2.connectedComponentsWithStats(fill.astype(np.uint8), connectivity=8)
big = np.zeros_like(fill)
for i in range(1, n):
    x, y, w, h, a = st[i]
    if a > 100 and x > 15 and x + w < sub.shape[1] - 5:
        big |= lab == i
hull_pts = cv2.findNonZero(big.astype(np.uint8))
hull = cv2.convexHull(hull_pts)
hm = np.zeros(big.shape, np.uint8); cv2.fillPoly(hm, [hull], 1)
inner = cv2.erode(hm, np.ones((5, 5), np.uint8)).astype(bool)   # stay clear of the band-aid's own outline
# crease = dark pixels inside, outside the central pad box (the pad outline must stay)
yy, xx = np.mgrid[y0:y1, x0:x1]
crease = inner & (mx < 175) & ~((xx > 984) & (xx < 1034) & (yy > 1748) & (yy < 1810))
crease = cv2.dilate(crease.astype(np.uint8), np.ones((3, 3), np.uint8)) & inner.astype(np.uint8)
print("crease px", int(crease.sum()))
fixed = cv2.inpaint(np.ascontiguousarray(im[y0:y1, x0:x1]), crease, 3, cv2.INPAINT_TELEA)
out = im.copy(); out[y0:y1, x0:x1] = fixed
Image.fromarray(out).save(dst)
Image.fromarray(out).crop((900, 1680, 1110, 1880)).resize((630, 600), Image.LANCZOS).save(dst.replace(".png", "_knee.png"))
