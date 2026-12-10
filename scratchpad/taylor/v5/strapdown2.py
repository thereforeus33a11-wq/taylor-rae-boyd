"""Strap segments running down the side of each foot, inside the silhouette, from the tab to the sole.
python v5/strapdown2.py src dst 'side,xstart,y0,y1,W;...'  side L/R = which image side of the foot the outline is on"""
import sys, numpy as np
from PIL import Image, ImageDraw
a = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32); out = a.copy()
L = a @ np.array([0.3, 0.59, 0.11], np.float32)
tabs = a[2318:2350, 600:720].reshape(-1, 3); tl = tabs @ [0.3, 0.59, 0.11]
m = (tl > 45) & (tl < 85) & (tabs[:, 0] > tabs[:, 1] + 20) & (tabs[:, 2] > tabs[:, 1])
plum = np.median(tabs[m], 0)
ink = np.array([20, 10, 12], np.float32); S = 4
for spec in sys.argv[3].split(';'):
    side, xs, y0, y1, W = spec.split(','); xs, y0, y1, W = int(xs), int(y0), int(y1), float(W); d = 1 if side == 'L' else -1
    ys = np.arange(y0, y1 + 1); xi = []
    for y in ys:
        x = xs
        while L[y, x] >= 70: x += d
        while L[y, x] < 70: x += d
        xi.append(x - d * 0.5)
    xi = np.array(xi, float)
    k = 5; p = np.polyfit(ys[k:], xi[k:], 2); xi[:k] = np.polyval(p, ys[:k])  # tab rows: extrapolate
    xi = np.convolve(np.pad(xi, 3, mode='edge'), np.ones(7) / 7, 'valid')
    inner = xi + d * W * np.linspace(1.0, 0.75, len(ys))
    bx0 = int(min(xi.min(), inner.min())) - 8; by0 = y0 - 8; bw = int(abs(inner - xi).max()) + 30; bh = y1 - y0 + 18
    fill = Image.new('L', (bw * S, bh * S), 0); lin = Image.new('L', (bw * S, bh * S), 0)
    P = lambda xx: [((x - bx0) * S, (y - by0 + 0.5) * S) for x, y in zip(xx, ys)]
    po, pi = P(xi - d * 1.0), P(inner)
    ImageDraw.Draw(fill).polygon(po + pi[::-1] , fill=255)
    ImageDraw.Draw(lin).line(pi, fill=255, width=int(2.2 * S), joint='curve')
    f = np.asarray(fill.resize((bw, bh), Image.LANCZOS)).astype(np.float32)[..., None] / 255
    li = np.asarray(lin.resize((bw, bh), Image.LANCZOS)).astype(np.float32)[..., None] / 255
    reg = out[by0:by0 + bh, bx0:bx0 + bw]; Lr = L[by0:by0 + bh, bx0:bx0 + bw]
    rows = np.arange(by0, by0 + bh)[:, None, None]
    keep = (Lr < 70)[..., None] & ~(rows < y0 + 4)  # merge through the tab's bottom ink line, keep other ink
    shade = plum * (1.0 - 0.10 * np.clip((rows - y0) / max(1, y1 - y0), 0, 1))
    new = reg * (1 - f) + shade * f
    new = new * (1 - li) + ink * li
    out[by0:by0 + bh, bx0:bx0 + bw] = np.where(keep, reg, new)
    print(side, xs, 'xi', xi[0].round(1), xi[-1].round(1))
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(sys.argv[2])
