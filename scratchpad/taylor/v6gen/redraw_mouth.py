"""Clear a box to flat skin and redraw the end of the closed mouth line as a thin tapered ink stroke.
python redraw_mouth.py src dst x0 y0 x1 y1 'x,y,w;x,y,w;...'  (polyline points with stroke width, drawn 4x supersampled)"""
import sys, numpy as np
from PIL import Image, ImageDraw
src, dst = sys.argv[1:3]; x0, y0, x1, y1 = map(int, sys.argv[3:7])
pts = [tuple(map(float, p.split(','))) for p in sys.argv[7].split(';')]
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
f = a[y0 - 6:y1 + 6, x0 - 6:x1 + 6]
R, G, B = f[..., 0], f[..., 1], f[..., 2]
skin = (R - B > 60) & (G / np.maximum(R, 1) < 0.76) & (0.3 * R + 0.59 * G + 0.11 * B > 140)
ref = np.median(f[skin], 0)
out = a.copy()
reg = np.zeros(a.shape[:2], bool); reg[y0:y1, x0:x1] = True
Rr, Gg, Bb = a[..., 0], a[..., 1], a[..., 2]
nonskin = ~((Rr - Bb > 60) & (Gg / np.maximum(Rr, 1) < 0.76) & (0.3 * Rr + 0.59 * Gg + 0.11 * Bb > 140))
full = len(sys.argv) > 8 and sys.argv[8] == "full"
out[reg if full else (reg & nonskin)] = ref
S = 4
W, H = x1 - x0 + 12, y1 - y0 + 12
m = Image.new('L', (W * S, H * S), 0); d = ImageDraw.Draw(m)
for (xa, ya, wa), (xb, yb, wb) in zip(pts, pts[1:]):
    for t in np.linspace(0, 1, 24):
        x = xa + (xb - xa) * t; y = ya + (yb - ya) * t; w = wa + (wb - wa) * t
        r = w * S / 2
        cx, cy = (x - x0 + 6) * S, (y - y0 + 6) * S
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
cov = np.asarray(m.resize((W, H), Image.LANCZOS)).astype(np.float32)[..., None] / 255
INK = np.array([38, 14, 12], np.float32)
sl = (slice(y0 - 6, y1 + 6), slice(x0 - 6, x1 + 6))
out[sl] = out[sl] * (1 - cov) + INK * cov
print('ref', ref.astype(int))
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
