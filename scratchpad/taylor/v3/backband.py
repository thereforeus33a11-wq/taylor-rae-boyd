"""Remove the red visor band painted across the back of the hair: per-column vertical interpolation
between the hair just above and just below it (the strands run vertically, so strand lines carry through)."""
import sys, numpy as np, cv2
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
im = np.array(Image.open(src).convert("RGB")).astype(np.float32)
x0, x1, y0, y1 = 730, 1010, 250, 390
sub = im[y0:y1, x0:x1]
R, G, B = sub[..., 0], sub[..., 1], sub[..., 2]
red = (R > 110) & (R > G + 50) & (R > B + 40)
n, lab, st, _ = cv2.connectedComponentsWithStats(red.astype(np.uint8))
k = 1 + np.argmax(st[1:, 4]); band = lab == k
x, y, w, h, a = st[k]; print("band bbox", x + x0, y + y0, w, h, "area", a)
# include the band's dark outline and antialiasing: dilate, then keep pixels that are not hair-coloured
grow = cv2.dilate(band.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
hair = (R > 205) & (G > 180) & (B > 140) & (R - B < 80)
mask = band | (grow & ~hair)
mask = cv2.dilate(mask.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & grow
out = im.copy()
ys = np.arange(sub.shape[0])
for cx in range(sub.shape[1]):
    col = mask[:, cx]
    if not col.any(): continue
    idx = np.where(col)[0]
    top, bot = idx.min() - 1, idx.max() + 1
    if top < 0 or bot >= sub.shape[0]: continue
    # average 2 px above / below for stability
    a_ = sub[max(0, top - 1):top + 1, cx].mean(0); b_ = sub[bot:bot + 2, cx].mean(0)
    for yy in range(top + 1, bot):
        t = (yy - top) / (bot - top)
        out[y0 + yy, x0 + cx] = a_ * (1 - t) + b_ * t
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).crop((600, 150, 1150, 500)).resize((1100, 700), Image.LANCZOS).save(dst.replace(".png", "_head.png"))
