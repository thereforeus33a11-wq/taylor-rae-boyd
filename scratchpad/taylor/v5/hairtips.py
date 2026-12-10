"""Redraw hair tips inside a gap between two contours as locks of varied length.
python v5/hairtips.py src dst y0 y1 xscanL xscanR 'pts' khaki
pts: boundary polyline spec 'x,y;cx,cy>x,y;...' each segment either straight (x,y) or quadratic (cx,cy>x,y)."""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw
src, dst = sys.argv[1], sys.argv[2]; y0, y1, xsL, xsR = map(int, sys.argv[3:7]); spec = sys.argv[7]
khaki = np.array(list(map(float, sys.argv[8].split(','))), np.float32)
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32); out = a.copy()
L = 0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2]
# gap per row between the two contour inks
gap = np.zeros(L.shape, bool)
for y in range(y0, y1 + 1):
    x = xsL
    while L[y, x] >= 70: x += 1
    while L[y, x] < 70: x += 1
    xl = x
    x = xsR
    while L[y, x] >= 70: x -= 1
    while L[y, x] < 70: x -= 1
    xr = x
    gap[y, xl:xr + 1] = True
# boundary polyline with quadratic segments
segs = spec.split(';'); P = [tuple(map(float, segs[0].split(',')))]; tips = []
for s in segs[1:]:
    tip = s.endswith('!'); s = s.rstrip('!')
    if '>' in s:
        c, e = s.split('>'); c = tuple(map(float, c.split(','))); e = tuple(map(float, e.split(',')))
        p0 = P[-1]
        for t in np.linspace(0, 1, 24)[1:]:
            P.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * e[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * e[1]))
    else:
        e = tuple(map(float, s.split(','))); P.append(e)
    if tip: tips.append(P[-1])
P = np.array(P)
S = 4
H, W = L.shape
# hair mask: polygon = boundary + far top corners
poly = [tuple(p * S) for p in P] + [(P[-1][0] * S + 400, P[-1][1] * S), (P[-1][0] * S + 400, (y0 - 50) * S), (P[0][0] * S - 400, (y0 - 50) * S), (P[0][0] * S - 400, P[0][1] * S)]
bx0, by0 = int(P[:, 0].min()) - 120, y0 - 60; bw, bh = int(P[:, 0].max()) - bx0 + 240, y1 - by0 + 20
mk = Image.new('L', (bw * S, bh * S), 0); d = ImageDraw.Draw(mk)
d.polygon([(x - bx0 * S, y - by0 * S) for x, y in poly], fill=255)
ink = Image.new('L', (bw * S, bh * S), 0); di = ImageDraw.Draw(ink)
for i in range(len(P) - 1):
    m = (P[i] + P[i + 1]) / 2
    dt = min(np.hypot(*(m - np.array(t))) for t in tips) if tips else 99
    w = 1.0 + (2.7 - 1.0) * np.clip(dt / 12, 0, 1)
    di.line([((P[i][0] - bx0) * S, (P[i][1] - by0) * S), ((P[i + 1][0] - bx0) * S, (P[i + 1][1] - by0) * S)], fill=255, width=max(1, int(round(w * S))))
    r = w * S / 2; di.ellipse([((P[i + 1][0] - bx0) * S - r, (P[i + 1][1] - by0) * S - r), ((P[i + 1][0] - bx0) * S + r, (P[i + 1][1] - by0) * S + r)], fill=255)
hm = np.asarray(mk.resize((bw, bh), Image.LANCZOS)).astype(np.float32) / 255
im_ = np.asarray(ink.resize((bw, bh), Image.LANCZOS)).astype(np.float32) / 255
HM = np.zeros(L.shape, np.float32); IM = np.zeros(L.shape, np.float32)
HM[by0:by0 + bh, bx0:bx0 + bw] = hm; IM[by0:by0 + bh, bx0:bx0 + bw] = im_
rng = np.random.default_rng(3)
bg = 202 + rng.normal(0, 0.9, L.shape)
g = gap.copy(); g[:y0] = False
inkc = np.array([22, 12, 8], np.float32)
base = bg[..., None] * (1 - HM[..., None]) + khaki * HM[..., None]
comp = base * (1 - IM[..., None]) + inkc * IM[..., None]
out[g] = comp[g]
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
print('gap px', int(g.sum()))
