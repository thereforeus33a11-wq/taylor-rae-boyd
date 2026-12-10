"""Add edge-on strap segments running down the side of each foot into the sole.
python v5/strapdown.py src dst 'side,xstart,y0,y1;...'  side L = outline on image-left side of a foot, R = image-right side"""
import sys, numpy as np
from PIL import Image, ImageDraw
a = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32); out = a.copy()
L = a @ np.array([0.3, 0.59, 0.11], np.float32)
# plum sample from straps
tabs = a[2318:2350, 600:720].reshape(-1, 3); tl = tabs @ [0.3, 0.59, 0.11]
m = (tl > 45) & (tl < 85) & (tabs[:, 0] > tabs[:, 1] + 20) & (tabs[:, 2] > tabs[:, 1])
plum = np.median(tabs[m], 0); print('plum', plum, m.sum())
ink = np.array([20, 10, 12], np.float32)
S = 4; W = 6.0; IW = 2.0
for spec in sys.argv[3].split(';'):
    side, xs, y0, y1 = spec.split(','); xs, y0, y1 = int(xs), int(y0), int(y1); d = 1 if side == 'L' else -1
    ys = np.arange(y0, y1 + 1); xo = []
    for y in ys:
        x = xs
        while L[y, x] >= 70: x += d
        xo.append(x - d * 0.5)
    xo = np.convolve(np.pad(np.array(xo, float), 3, mode='edge'), np.ones(7) / 7, 'valid')
    taper = np.clip((ys - y0) / 6.0, 0.35, 1.0)  # narrow at the bend
    outer = xo - d * W * taper
    bx0, by0 = int(min(outer.min(), xo.min())) - 6, y0 - 6; bw, bh = int(abs(xo - outer).max() + 40), y1 - y0 + 14
    fill = Image.new('L', (bw * S, bh * S), 0); lin = Image.new('L', (bw * S, bh * S), 0)
    pin = [((x - bx0) * S, (y - by0 + 0.5) * S) for x, y in zip(xo, ys)]
    pout = [((x - bx0) * S, (y - by0 + 0.5) * S) for x, y in zip(outer, ys)]
    ImageDraw.Draw(fill).polygon(pin + pout[::-1], fill=255)
    dl = ImageDraw.Draw(lin); dl.line(pout, fill=255, width=int(IW * S), joint='curve')
    dl.line([pout[0], pin[0]], fill=255, width=int(1.6 * S))  # top crease
    f = np.asarray(fill.resize((bw, bh), Image.LANCZOS)).astype(np.float32)[..., None] / 255
    li = np.asarray(lin.resize((bw, bh), Image.LANCZOS)).astype(np.float32)[..., None] / 255
    reg = out[by0:by0 + bh, bx0:bx0 + bw]
    keep = (L[by0:by0 + bh, bx0:bx0 + bw] < 90)[..., None]  # do not paint over existing ink/plum
    shade = plum * (0.92 + 0.08 * np.linspace(0, 1, bh)[:, None, None])
    new = reg * (1 - f) + shade * f
    new = new * (1 - li) + ink * li
    out[by0:by0 + bh, bx0:bx0 + bw] = np.where(keep, reg, new)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(sys.argv[2])
