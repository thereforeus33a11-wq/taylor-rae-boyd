"""Her-left view: trim the spiky tuft at the belly/waistband corner to a few fine wisps."""
import sys, numpy as np
from PIL import Image, ImageDraw
src, dst = sys.argv[1:3]
rng = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 else 5)
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32); out = a.copy()
bg = np.array([202, 202, 202], np.float32)
C = np.array([[1016, 666], [1030, 668], [1040, 670], [1048, 672], [1056, 674.5], [1064, 676], [1072, 676], [1078, 674.5],
              [1082, 671], [1086, 667.5], [1090, 664], [1094, 661], [1098, 659]], float)
cx = lambda y: np.interp(y, C[:, 0], C[:, 1])
for y in range(1036, 1099):
    c = cx(y); xi = int(np.floor(c))
    out[y, 630:xi] = bg
    f = c - xi
    out[y, xi] = bg * (1 - f) + a[y, xi] * f if f > 0 else out[y, xi]
S = 4; X0, Y0, X1, Y1 = 630, 1030, 700, 1100
def P(x, y): return ((x - X0) * S, (y - Y0) * S)
ink = Image.new('L', ((X1 - X0) * S, (Y1 - Y0) * S), 0); di = ImageDraw.Draw(ink)
yy = np.arange(1038, 1096, 0.5)
di.line([P(cx(y) + 1.6, y) for y in yy], fill=255, width=int(3.2 * S), joint='curve')
cre = Image.new('L', ink.size, 0); dc = ImageDraw.Draw(cre)
edg = Image.new('L', ink.size, 0); de = ImageDraw.Draw(edg)
strands = []
ANG = [62, 40, 22, 6, -8]
for k in range(5):
    y0 = 1054 + k * 5.0 + rng.normal(0, 1.0)
    x0 = cx(y0) + 4
    phi = np.deg2rad(ANG[k] + rng.normal(0, 6))     # up from the outward (-x) direction
    bend = np.deg2rad(rng.uniform(15, 40) * (1 if k < 3 else -0.6))
    Lh = 4 + rng.uniform(6, 12)                     # 4 px inside + up to ~12 px outside
    amp, lam, ph = rng.uniform(0.4, 0.9), rng.uniform(8, 12), rng.uniform(0, 6.3)
    pts = []; x, y, ang = x0, y0, phi; n = 24
    for i in range(n + 1):
        t = i / n
        off = amp * np.sin(2 * np.pi * t * Lh / lam + ph) * t
        pts.append((x + np.sin(ang) * off, y + np.cos(ang) * off, 1.35 * (1 - 0.8 * t)))
        x -= np.cos(ang) * Lh / n; y -= np.sin(ang) * Lh / n; ang += bend / n
    strands.append(pts)
def draw(pts, d, extra):
    for (xa, ya, wa), (xb, yb, wb) in zip(pts[:-1], pts[1:]):
        w = max(1, int(round((wa + extra) * S)))
        d.line([P(xa, ya), P(xb, yb)], fill=255, width=w)
        r = (wa + extra) * S / 2; X, Y = P(xb, yb); d.ellipse([X - r, Y - r, X + r, Y + r], fill=255)
for p in strands: draw(p, de, 0.9)
for p in strands: draw(p, dc, 0.0)
sz = (X1 - X0, Y1 - Y0)
I = np.asarray(ink.resize(sz, Image.LANCZOS)).astype(np.float32)[..., None] / 255
A = np.asarray(cre.resize(sz, Image.LANCZOS)).astype(np.float32)[..., None] / 255 * 0.95
E = np.asarray(edg.resize(sz, Image.LANCZOS)).astype(np.float32)[..., None] / 255 * 0.55
r = out[Y0:Y1, X0:X1]
r = r * (1 - I) + np.array([16, 10, 10], np.float32) * I
r = r * (1 - E) + np.array([196, 152, 108], np.float32) * E
r = r * (1 - A) + np.array([243, 229, 186], np.float32) * A
out[Y0:Y1, X0:X1] = r
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
