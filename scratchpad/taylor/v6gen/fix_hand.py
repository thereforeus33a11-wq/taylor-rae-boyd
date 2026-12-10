"""Remove the far hand that pokes out in front of the near thigh in the her-left view, then redraw the body outline."""
import sys, numpy as np
from PIL import Image, ImageDraw
src, dst = sys.argv[1:3]
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
R, G, B = a[..., 0], a[..., 1], a[..., 2]; L = a.mean(2)
red = (R > G + 40) & (R > B + 25) & (R < 200)
cut = {}
for y in range(1136, 1226):
    xs = [x for x in range(640, 700) if red[y, x]]
    if xs:
        x = max(xs) + 1
        while L[y, x] >= 70 and x < 700: x += 1   # first ink pixel after the glove
        cut[y] = x
    else:
        x = 660
        while L[y, x] >= 70: x += 1
        cut[y] = x
for y in range(1226, 1340):
    x = 693
    if L[y, x] >= 90:
        cand = [q for q in range(688, 699) if L[y, q] < 90]
        x = min(cand, key=lambda q: abs(q - 693))
    while L[y, x - 1] < 90 and x > 686: x -= 1
    cut[y] = x
ys = np.array(sorted(cut)); cs = np.array([cut[y] for y in ys], float)
# smooth: median 7 then mean 9
seg = (ys >= 1226).astype(int)
med = np.array([np.median(cs[max(0, i - 4):i + 5][seg[max(0, i - 4):i + 5] == seg[i]]) for i in range(len(cs))])
sm = np.array([med[max(0, i - 7):i + 8][seg[max(0, i - 7):i + 8] == seg[i]].mean() for i in range(len(cs))])
# the shorts edge above the cuff tip is one smooth curve: fit it, keep the glove's leftovers under the stroke
up = ys < 1226
anc_y = np.arange(1112, 1136)
anc_x = []
for y in anc_y:
    x = 650
    while L[y, x] >= 70: x += 1
    anc_x.append(x)
fy = np.concatenate([anc_y, ys[up]]); fx = np.concatenate([np.array(anc_x, float), cs[up]])
wts = np.concatenate([np.full(len(anc_y), 3.0), np.ones(up.sum())])
q = np.polyval(np.polyfit(fy, fx, 2, w=wts), ys[up])
sm[up] = q
gaps = {int(y): (float(qq), float(c)) for y, qq, c in zip(ys[up], q, cs[up])}
# ease the step from the cuff tip to the thigh line over 10 rows
k = np.argmax(seg); a0, a1 = sm[k - 1], sm[k]
for t in range(-5, 5):
    if 0 <= k + t < len(sm): sm[k + t] = a0 + (a1 - a0) * (t + 5) / 10
print('cut', [(int(y), round(c, 1)) for y, c in zip(ys[::8], sm[::8])])
out = a.copy()
bgrow = {y: np.median(a[y, 600:630], axis=0) for y in range(1120, 1350)}
for y, c in zip(ys, sm):
    if y < 1139: continue
    x1 = int(np.floor(c))
    out[y, 630:x1] = bgrow[y]
    out[y, x1] = bgrow[y] * (1 - (c - x1)) + a[y, x1] * (c - x1)
# glove leftovers between the new stroke and the real shorts edge take the shorts colour next to them
for y, (qq, c) in gaps.items():
    xr = int(round(c))
    while L[y, xr] < 70 and xr < 705: xr += 1
    for x in range(int(qq + 3.3), xr):
        out[y, x] = a[y, xr + 1]
# outline stroke at 4x
S = 4; x0, y0, x1, y1 = 620, 1120, 720, 1350
m = Image.new('L', ((x1 - x0) * S, (y1 - y0) * S), 0); d = ImageDraw.Draw(m)
pts = [((c + 1.5 - x0) * S, (y - y0) * S) for y, c in zip(ys, sm) if y >= 1133]
d.line(pts, fill=255, width=int(3.3 * S), joint='curve')
halo = Image.new('L', m.size, 0); dh = ImageDraw.Draw(halo)
dh.line([(p[0] - 2.6 * S, p[1]) for p in pts], fill=255, width=int(1.4 * S), joint='curve')
m = np.asarray(m.resize((x1 - x0, y1 - y0), Image.LANCZOS)).astype(np.float32)[..., None] / 255
hm = np.asarray(halo.resize((x1 - x0, y1 - y0), Image.LANCZOS)).astype(np.float32)[..., None] / 255
reg = out[y0:y1, x0:x1]
reg = reg * (1 - 0.45 * hm * (1 - m)) + np.array([226, 225, 225], np.float32) * 0.45 * hm * (1 - m)
reg = reg * (1 - m) + np.array([16, 10, 10], np.float32) * m
out[y0:y1, x0:x1] = reg
# antialiased stroke pixels that still carry glove red: desaturate them
o = out[1130:1345, 630:700]
r = (o[..., 0] > o[..., 1] + 30) & (o[..., 0] > o[..., 2] + 20)
o[r] = o[r].mean(-1, keepdims=True) * 0.9
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
