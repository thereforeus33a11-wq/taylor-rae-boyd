"""Her-right view: hide the visor strap behind the ear under the hair (fill along the hair flow)."""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw
src, dst = sys.argv[1:3]
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32); out = a.copy()
R, G, B = a[..., 0], a[..., 1], a[..., 2]; L = a.mean(-1)
x0, y0, x1, y1 = 672, 165, 849, 276
red = ((R > G + 45) & (R > B + 25)).astype(np.uint8)
red[:, :x0] = 0; red[:, x1:] = 0; red[:y0] = 0; red[y1:] = 0
near = cv2.dilate(red, np.ones((9, 9), np.uint8)).astype(bool)
inkb = (L < 95) & near
m = cv2.dilate((red.astype(bool) | inkb).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
m[:, :x0] = False; m[:, x1:] = False; m[:y0] = False; m[y1:] = False
# back outline of the hair across the strap
OL = np.array([[214, 689.5], [220, 688.2], [226, 686.2], [240, 685.0], [252, 684.0], [264, 683.2], [272, 681.5]], float)
ol = lambda y: np.interp(y, OL[:, 0], OL[:, 1])
bg = np.array([202, 202, 202], np.float32)
H, W = L.shape
ys, xs = np.nonzero(m)
for y, x in zip(ys, xs):
    if x < ol(y):
        out[y, x] = bg; continue
    dist_ol = x - ol(y)
    t = np.clip((dist_ol - 4) / 30, 0, 1)
    v = np.array([-0.08 * (1 - t) - 0.36 * t, 1.0]); v /= np.linalg.norm(v)
    def walk(sgn):
        for k in range(1, 90):
            qx = x + sgn * v[0] * k; qy = y + sgn * v[1] * k
            xi, yi = int(round(qx)), int(round(qy))
            if not (0 <= xi < W and 0 <= yi < H): return None
            if not m[yi, xi] and xi >= ol(yi) + 1:
                # skip 2 px so we don't sample the antialiased strap edge
                xi2, yi2 = int(round(qx + sgn * v[0] * 3)), int(round(qy + sgn * v[1] * 3))
                return k + 3, a[yi2, xi2]
        return None
    up, dn = walk(-1), walk(1)
    if up and dn:
        (k1, c1), (k2, c2) = up, dn
        out[y, x] = (c1 * k2 + c2 * k1) / (k1 + k2)
    elif up: out[y, x] = up[1]
    elif dn: out[y, x] = dn[1]
# blend away seams along the filled strip's top and bottom edges
mu = m.astype(np.uint8)
edge = cv2.dilate(mu, np.ones((5, 5), np.uint8)).astype(bool) & ~cv2.erode(mu, np.ones((5, 5), np.uint8)).astype(bool)
yy_, xx_ = np.nonzero(edge)
keep = np.array([x >= ol(y) + 4 for y, x in zip(yy_, xx_)], bool)
o8 = np.clip(out, 0, 255).astype(np.uint8)
med = cv2.medianBlur(o8, 5).astype(np.float32)
out[yy_[keep], xx_[keep]] = med[yy_[keep], xx_[keep]]
# redraw the back outline over the filled span
S = 4; X0, Y0, X1, Y1 = 660, 200, 720, 285
ink = Image.new('L', ((X1 - X0) * S, (Y1 - Y0) * S), 0); d = ImageDraw.Draw(ink)
yy = np.arange(219, 270, 0.5)
d.line([((ol(y) + 0.9 - X0) * S, (y - Y0) * S) for y in yy], fill=255, width=int(1.9 * S), joint='curve')
I = np.asarray(ink.resize((X1 - X0, Y1 - Y0), Image.LANCZOS)).astype(np.float32)[..., None] / 255
out[Y0:Y1, X0:X1] = out[Y0:Y1, X0:X1] * (1 - I) + np.array([16, 10, 10], np.float32) * I
print('filled', int(m.sum()))
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
