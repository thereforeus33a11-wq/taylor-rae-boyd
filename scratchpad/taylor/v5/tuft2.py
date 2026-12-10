"""Replace the pubic tuft with finer, tapered, wavy pale hairs fanning from the waistband; keep the continuous strip under it.
python v5/tuft2.py src dst ywfile cx hw Lmax N seed"""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw
src, dst, ywf = sys.argv[1:4]; cx, hw, Lmax = map(float, sys.argv[4:7]); N, seed = int(sys.argv[7]), int(sys.argv[8])
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32); out = a.copy()
X, yw = np.load(ywf)
R, G, B = a[..., 0], a[..., 1], a[..., 2]; L = 0.3 * R + 0.59 * G + 0.11 * B; gr = G / np.maximum(R, 1)
x0, x1, y0 = int(cx - hw - 14), int(cx + hw + 14), 960
D = np.array([16, 44, 38], np.float32)
skinlike = (R - B > 25) & (R > 110) & (L > 80)
# skin bottom edge per column (row of last skin/hair pixel above the waistband ink)
ys = {}
for x in range(x0, x1 + 1):
    y = int(np.interp(x, X, yw)) + 6; k = 0
    while k < 25 and not skinlike[y, x]: y -= 1; k += 1
    ys[x] = y
hair = (gr > 0.80) & (R > 150)
hole = np.zeros(L.shape, bool)
for x in range(x0, x1 + 1): hole[y0:ys[x] + 1, x] = hair[y0:ys[x] + 1, x]
hole = cv2.dilate(hole.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2).astype(bool)
for x in range(x0, x1 + 1): hole[ys[x] + 1:, x] = False; hole[:y0, x] = False
hole[:, :x0] = False; hole[:, x1 + 1:] = False
# fill: interpolate along rows that follow the waistband curve (v = height above the skin bottom edge)
known = skinlike & ~hole & (L > 120)
for v in range(0, 80):
    xs_ = np.arange(x0 - 25, x1 + 26)
    yy_ = np.array([ys.get(x, ys[x0] if x < x0 else ys[x1]) - v for x in xs_])
    kn = known[yy_, xs_]; hl = hole[yy_, xs_]
    if not hl.any() or kn.sum() < 2: continue
    for c in range(3):
        vals = a[yy_, xs_, c]
        out[yy_[hl], xs_[hl], c] = np.interp(xs_[hl], xs_[kn], vals[kn])
# light smoothing inside the hole only
bl = cv2.GaussianBlur(out, (0, 0), 1.2)
out[hole] = bl[hole]
# --- hairs ---
rng = np.random.default_rng(seed); S = 4
bw, bh = x1 - x0 + 1, max(ys.values()) + 3 - y0
cre = Image.new('L', (bw * S, bh * S), 0); edg = Image.new('L', (bw * S, bh * S), 0)
dc, de = ImageDraw.Draw(cre), ImageDraw.Draw(edg)
def strand(xb, u, length, wid):
    ybs = np.interp(xb, X, yw); ybs = ys[int(round(xb))] + 1.5
    th = np.deg2rad(u * 78 * rng.uniform(0.85, 1.1) + rng.normal(0, 7))
    bend = np.deg2rad(u * rng.uniform(20, 45) + rng.normal(0, 12))
    amp, lam, ph = rng.uniform(0.7, 1.6), rng.uniform(10, 17), rng.uniform(0, 6.3)
    n = max(6, int(length * 1.5)); pts = []; x, y = xb, ybs; ang = th
    for i in range(n + 1):
        t = i / n
        nx, ny = np.cos(ang), np.sin(ang)  # normal to direction (dir = (sin, -cos))
        off = amp * np.sin(2 * np.pi * t * length / lam + ph) * t
        pts.append((x + nx * off, y + ny * off, wid * (1 - 0.8 * t)))
        x += np.sin(ang) * length / n; y -= np.cos(ang) * length / n; ang += bend / n
    return pts
def draw(pts, d, extra, col=255):
    for (xa, ya, wa), (xb_, yb_, wb) in zip(pts[:-1], pts[1:]):
        wpx = max(1, int(round((wa + extra) * S)))
        d.line([((xa - x0) * S, (ya - y0) * S), ((xb_ - x0) * S, (yb_ - y0) * S)], fill=col, width=wpx)
        r = (wa + extra) * S / 2; d.ellipse([((xb_ - x0) * S - r, (yb_ - y0) * S - r), ((xb_ - x0) * S + r, (yb_ - y0) * S + r)], fill=col)
allp = []
for i in range(N):
    v = rng.uniform(-1, 1); u = np.sign(v) * abs(v) ** 1.15
    length = (0.38 + 0.62 * (1 - abs(u) ** 1.6)) * Lmax * rng.uniform(0.6, 1.05)
    allp.append(strand(cx + hw * 0.55 * u + rng.normal(0, 2), u, length, rng.uniform(1.4, 2.0)))
for i in range(N // 2):  # short dense base hairs
    v = rng.uniform(-1, 1); u = np.sign(v) * abs(v) ** 1.1
    allp.append(strand(cx + hw * 0.6 * u + rng.normal(0, 2), u, Lmax * rng.uniform(0.15, 0.35), rng.uniform(0.9, 1.3)))
if N > 0:
  for p in allp: draw(p, de, 0.9)
  for p in allp: draw(p, dc, 0.0)
A = np.asarray(cre.resize((bw, bh), Image.LANCZOS)).astype(np.float32)[..., None] / 255 * 0.95
E = np.asarray(edg.resize((bw, bh), Image.LANCZOS)).astype(np.float32)[..., None] / 255 * 0.35
# only above the skin bottom edge (hairs go behind the waistband ink)
vis = np.zeros((bh, bw, 1), np.float32)
for x in range(x0, x1 + 1): vis[:ys[x] - y0 + 1, x - x0] = 1
A *= vis; E *= vis
cream = np.array([243, 229, 186], np.float32); edge = np.array([196, 152, 108], np.float32)
r2 = out[y0:y0 + bh, x0:x1 + 1]
r2 = r2 * (1 - E) + edge * E
r2 = r2 * (1 - A) + cream * A
out[y0:y0 + bh, x0:x1 + 1] = r2
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
print('hole', int(hole.sum()), 'box', x0, x1, y0, max(ys.values()))
