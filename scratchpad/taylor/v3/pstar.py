"""Profile eye: smooth the iris (remove speckle/blob highlight), then paint a white concave four-point star.
python pstar.py src dst cx cy left right up down"""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw
src, dst = sys.argv[1], sys.argv[2]
cx, cy = float(sys.argv[3]), float(sys.argv[4]); L_, R_, U_, D_ = map(float, sys.argv[5:9])
im = np.array(Image.open(src).convert("RGB")).astype(np.float32)
H, W = im.shape[:2]
x0, y0 = int(cx) - 30, int(cy) - 30
sub = im[y0:y0 + 61, x0:x0 + 61]
aqua = (sub[..., 1] > 110) & (sub[..., 2] > 100) & (sub[..., 1] > sub[..., 0] + 35)
n, lab, st, _ = cv2.connectedComponentsWithStats(aqua.astype(np.uint8))
iris = lab == (1 + np.argmax(st[1:, 4]))
# close + fill holes so the white highlight inside counts as iris
iris = cv2.morphologyEx(iris.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
ff = iris.copy(); cv2.floodFill(ff, np.zeros((63, 63), np.uint8), (0, 0), 1); iris = (iris | (1 - ff)).astype(bool)
iris_core = cv2.erode(iris.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
# smooth colour field from the aqua pixels only (normalized convolution), then use it inside the iris core
w = (aqua & iris_core).astype(np.float32)
num = cv2.GaussianBlur(sub * w[..., None], (0, 0), 3.0); den = cv2.GaussianBlur(w, (0, 0), 3.0)[..., None]
smooth = num / np.maximum(den, 1e-3)
sub2 = sub.copy(); sub2[iris_core] = smooth[iris_core]
# star (8x supersampled), clipped to the iris
SS = 8; big = Image.new("L", (61 * SS, 61 * SS), 0)
tips = [(-L_, 0), (0, -U_), (R_, 0), (0, D_)]; pts = []
for i in range(4):
    p0 = np.array(tips[i]); p1 = np.array(tips[(i + 1) % 4]); c = (p0 + p1) * 0.14
    for t in np.linspace(0, 1, 40, endpoint=False):
        q = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * c + t ** 2 * p1
        pts.append(((q[0] + cx - x0) * SS, (q[1] + cy - y0) * SS))
ImageDraw.Draw(big).polygon(pts, fill=255)
a = np.array(big.resize((61, 61), Image.LANCZOS)).astype(np.float32) / 255
mask = cv2.GaussianBlur(iris.astype(np.float32), (3, 3), 0.7)
a *= mask
glow = cv2.GaussianBlur(a, (0, 0), 1.8) * mask
sub2 = sub2 * (1 - 0.5 * glow[..., None]) + np.array([170, 255, 248.]) * 0.5 * glow[..., None]
sub2 = sub2 * (1 - a[..., None]) + 255 * a[..., None]
im[y0:y0 + 61, x0:x0 + 61] = sub2
Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(dst)
Image.fromarray(np.clip(im[y0:y0 + 61, x0:x0 + 61], 0, 255).astype(np.uint8)).resize((366, 366), Image.LANCZOS).save(dst.replace(".png", "_eye.png"))
