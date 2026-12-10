"""Paint the untanned sole skin where it wraps up from the flip-flop.
python solepaint.py src dst mode x0 y0 x1 y1 Hh He [soft]
mode: heelR (side view, heel at image-right), heelL (heel at image-left), back (one heel seen from behind)
Hh: band height in px at the heel back (side) or heel centre (back); He: band height along the outer edge (side) or at the heel sides (back)."""
import sys, numpy as np
from PIL import Image
src, dst, mode = sys.argv[1:4]; x0, y0, x1, y1 = map(int, sys.argv[4:8]); Hh, He = map(float, sys.argv[8:10])
soft = float(sys.argv[10]) if len(sys.argv) > 10 else 0.0
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32); out = a.copy()
R, G, B = a[..., 0], a[..., 1], a[..., 2]; L = 0.3 * R + 0.59 * G + 0.11 * B; gr = G / np.maximum(R, 1)
skin = (R - B > 30) & (R > 110) & (L > 85) & (gr < 0.86)
dark = (L < 75) | ((R > B) & (B > G) & (L < 110))          # ink or plum flip-flop
K = np.array([230 / 219, 183 / 148, 150 / 117], np.float32)  # sole / lit tan measured in e0ecdde0; multiplicative keeps shading
cols = {}
for x in range(x0, x1 + 1):
    col = skin[y0:y1 + 1, x]
    ys = np.where(col)[0]
    if not len(ys): continue
    yb = y0 + ys.max()
    # the skin must sit on the flip-flop / sole ink just below
    if not dark[yb + 1:yb + 5, x].any(): continue
    cols[x] = yb
if not cols: sys.exit('no columns')
xs = np.array(sorted(cols)); ybs = np.array([cols[x] for x in xs], float)
# smooth the bottom edge a little (keep it under the real edge)
k = np.ones(5) / 5; ybs_s = np.minimum(ybs, np.convolve(np.pad(ybs, 2, mode='edge'), k, 'valid') + 1)
xa, xb = xs.min(), xs.max()
if mode in ('heelR', 'heelL'):
    u = (xb - xs) / max(1, xb - xa) if mode == 'heelR' else (xs - xa) / max(1, xb - xa)
    h = Hh * np.clip(1 - u / 0.38, 0, 1) ** 1.7 + He * (1 - 0.6 * u)
    h = np.maximum(h, He * (1 - 0.6 * u))
else:
    c = (xa + xb) / 2; hw = (xb - xa) / 2
    t = np.clip(np.abs(xs - c) / hw, 0, 1)
    h = He + (Hh - He) * (1 - t ** 2) ** 0.6
sft = np.maximum(2.5, soft * h if soft > 0 else 0.5 * h)
n = 0
for x, yb, hh, s in zip(xs, ybs_s, h, sft):
    for y in range(int(yb), int(yb - hh - s) - 2, -1):
        if y < y0: break
        if not skin[y, x]: continue
        dist = yb - y            # px above the bottom edge
        cov = np.clip((hh + s / 2 - dist) / s, 0, 1)
        if cov <= 0: continue
        out[y, x] = a[y, x] * (1 + (K - 1) * cov); n += 1
    # anti-aliased pixel between the skin and the flip-flop ink
    yy = int(cols[x]) + 1
    if 60 < L[yy, x] < 150 and R[yy, x] > B[yy, x] + 15:
        out[yy, x] = a[yy, x] * (1 + (K - 1) * np.clip((L[yy, x] - 50) / 120, 0, 1))
print(mode, 'cols', len(xs), 'x', xa, xb, 'px', n)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
