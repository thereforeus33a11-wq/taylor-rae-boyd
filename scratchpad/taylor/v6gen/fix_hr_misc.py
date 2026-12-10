"""Her-right view: erase the back-pocket ticks, tidy the navel piercing, trim the spiky tuft."""
import sys, numpy as np
from PIL import Image, ImageDraw
src, dst, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
rng = np.random.default_rng(seed)
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32); out = a.copy()
bg = np.array([202, 202, 202], np.float32); INK = np.array([16, 10, 10], np.float32)
# 1. back-pocket ticks: vertical interpolation across the two short lines
import cv2
y0_, y1_, x0_, x1_ = 1035, 1051, 664, 708
reg = a[y0_:y1_, x0_:x1_]; Lr = reg.mean(-1)
loc = cv2.medianBlur(np.clip(reg, 0, 255).astype(np.uint8), 9).astype(np.float32).mean(-1)
mk = ((Lr < loc - 12) | (Lr > loc + 14)).astype(np.uint8)
yy, xx = np.mgrid[y0_:y1_, x0_:x1_]
# keep the long diagonal seam that runs from the corner (705,1041) down-left
dl = np.abs((xx - 705) * (1065 - 1041) - (yy - 1041) * (690 - 705)) / np.hypot(1065 - 1041, 690 - 705)
mk[(dl < 2.2) & (yy > 1043)] = 0
mk = cv2.dilate(mk, np.ones((3, 3), np.uint8))
big = np.clip(a, 0, 255).astype(np.uint8)
M = np.zeros(big.shape[:2], np.uint8); M[y0_:y1_, x0_:x1_] = mk
fill = cv2.inpaint(big, M, 4, cv2.INPAINT_TELEA).astype(np.float32)
out[M > 0] = fill[M > 0]
# smudge where the ticks met the rim light: copy along the rim direction from both sides
dv = np.array([-0.6, 0.8]); dv /= np.linalg.norm(dv)
src_ = out.copy()
for y in range(1033, 1051):
    for x in range(664, 686):
        if a[y, x].mean() < 60: continue
        p1 = (int(round(x + dv[0] * 13)), int(round(y + dv[1] * 13))); p2 = (int(round(x - dv[0] * 13)), int(round(y - dv[1] * 13)))
        out[y, x] = 0.5 * (src_[p1[1], p1[0]] + src_[p2[1], p2[0]])
# 2. navel piercing: rebuild contour, then a small ball above and a flush gem below
CN = np.array([[874, 991.0], [877, 990.5], [890, 989.6], [905, 990.6], [921, 993.4], [924, 993.5]], float)
cn = lambda y: np.interp(y, CN[:, 0], CN[:, 1])
for y in range(876, 922):
    c = cn(y)
    for x in range(978, 1004):
        if x > c + 1:
            out[y, x] = bg
        elif x < c - 1:
            # skin: interpolate between the rows above and below at the same offset from the contour
            d = c - x
            xa = int(round(cn(874) - d)); xb = int(round(cn(924) - d))
            t = (y - 874) / 50
            out[y, x] = a[874, xa] * (1 - t) + a[924, xb] * t
S = 4
def layer(box):
    X0, Y0, X1, Y1 = box
    im = Image.new('RGBA', ((X1 - X0) * S, (Y1 - Y0) * S), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im), (lambda x, y: ((x - X0) * S, (y - Y0) * S))
def comp(im, box):
    X0, Y0, X1, Y1 = box
    l = np.asarray(im.resize((X1 - X0, Y1 - Y0), Image.LANCZOS)).astype(np.float32); al = l[..., 3:4] / 255
    out[Y0:Y1, X0:X1] = out[Y0:Y1, X0:X1] * (1 - al) + l[..., :3] * al
box = (970, 865, 1010, 935); im, d, P = layer(box)
d.line([P(cn(y) + 0.6, y) for y in np.arange(872, 927, 0.5)], fill=(16, 10, 10, 255), width=int(2.4 * S), joint='curve')
def disc(cx, cy, r, fill, rim, rw):
    X, Y = P(cx, cy)
    d.ellipse([X - r * S, Y - r * S, X + r * S, Y + r * S], fill=rim)
    d.ellipse([X - (r - rw) * S, Y - (r - rw) * S, X + (r - rw) * S, Y + (r - rw) * S], fill=fill)
disc(992.2, 884.5, 3.0, (16, 10, 10, 255), (16, 10, 10, 255), 0)
disc(992.2, 884.5, 2.2, (214, 218, 226, 255), (214, 218, 226, 255), 0)
d.ellipse([P(991.0, 883.0)[0] - 2, P(991.0, 883.0)[1] - 2, P(991.0, 883.0)[0] + 2, P(991.0, 883.0)[1] + 2], fill=(255, 255, 255, 255))
disc(991.6, 906.0, 3.4, (16, 10, 10, 255), (16, 10, 10, 255), 0)
disc(991.6, 906.0, 2.7, (190, 196, 206, 255), (190, 196, 206, 255), 0)
disc(991.6, 906.0, 1.7, (205, 28, 42, 255), (205, 28, 42, 255), 0)
comp(im, box)
# 3. tuft: erase the spikes outside the lower-belly contour, keep a few fine wisps
CT = np.array([[1030, 985.0], [1042, 982.5], [1050, 981.0], [1056, 980.5], [1066, 980.6], [1076, 981.6], [1082, 982.6]], float)
ct = lambda y: np.interp(y, CT[:, 0], CT[:, 1])
for y in range(1034, 1083):
    c = ct(y); xi = int(np.ceil(c)) + 1
    out[y, xi:1020] = bg
for y in range(1082, 1090):     # above the waistband top edge that runs out to the front corner
    xw = 982.6 + (y - 1082) * 15 / 6
    out[y, int(np.ceil(xw)) + 2:1020] = bg if y < 1088 else out[y, int(np.ceil(xw)) + 2:1020]
box = (950, 1025, 1030, 1095); im, d, P = layer(box)
d.line([P(ct(y) - 0.4, y) for y in np.arange(1036, 1083, 0.5)], fill=(16, 10, 10, 255), width=int(2.6 * S), joint='curve')
comp(im, box)
cre = Image.new('L', ((box[2] - box[0]) * S, (box[3] - box[1]) * S), 0); dc = ImageDraw.Draw(cre)
edg = Image.new('L', cre.size, 0); de = ImageDraw.Draw(edg)
ANG = [62, 40, 22, 6, -8]
strands = []
for k in range(5):
    y0 = 1058 + k * 5.0 + rng.normal(0, 1.0); x0 = ct(y0) - 4
    phi = np.deg2rad(ANG[k] + rng.normal(0, 6)); bend = np.deg2rad(rng.uniform(15, 40) * (1 if k < 3 else -0.6))
    Lh = 4 + rng.uniform(6, 12); amp, lam, ph = rng.uniform(0.4, 0.9), rng.uniform(8, 12), rng.uniform(0, 6.3)
    pts = []; x, y, ang = x0, y0, phi; n = 24
    for i in range(n + 1):
        t = i / n; off = amp * np.sin(2 * np.pi * t * Lh / lam + ph) * t
        pts.append((x - np.sin(ang) * off, y + np.cos(ang) * off, 1.35 * (1 - 0.8 * t)))
        x += np.cos(ang) * Lh / n; y -= np.sin(ang) * Lh / n; ang += bend / n
    strands.append(pts)
def draw(pts, dd, extra):
    for (xa, ya, wa), (xb, yb, wb) in zip(pts[:-1], pts[1:]):
        w = max(1, int(round((wa + extra) * S))); dd.line([P(xa, ya), P(xb, yb)], fill=255, width=w)
        r = (wa + extra) * S / 2; X, Y = P(xb, yb); dd.ellipse([X - r, Y - r, X + r, Y + r], fill=255)
for p in strands: draw(p, de, 0.9)
for p in strands: draw(p, dc, 0.0)
sz = (box[2] - box[0], box[3] - box[1])
A = np.asarray(cre.resize(sz, Image.LANCZOS)).astype(np.float32)[..., None] / 255 * 0.95
E = np.asarray(edg.resize(sz, Image.LANCZOS)).astype(np.float32)[..., None] / 255 * 0.55
r = out[box[1]:box[3], box[0]:box[2]]
r = r * (1 - E) + np.array([196, 152, 108], np.float32) * E
r = r * (1 - A) + np.array([243, 229, 186], np.float32) * A
out[box[1]:box[3], box[0]:box[2]] = r
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
