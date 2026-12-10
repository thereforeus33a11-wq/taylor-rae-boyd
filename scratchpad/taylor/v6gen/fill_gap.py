"""Fill thin tan strips between an ink outline and a pale band below it (column walk), then redraw the
ink's lower edge as a smooth antialiased curve.

python fill_gap.py src dst cfg.json
cfg = {"boxes": [{"box":[x0,y0,x1,y1], "maxgap": 13, "ink": 90, "pale": [r,g,b], "sigma": 1.5}]}
For each column: from the top edge of the pale band walk up through non-ink pixels to the ink; if the ink
is reached within maxgap px the walked pixels become the band colour. The ink/skin boundary b(x) (sub-pixel,
from the ink pixel's coverage) is smoothed along x and the edge pixels are recomposited from a 4x
supersampled polygon above b(x).
"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw

src, dst, cfgp = sys.argv[1:4]
cfg = json.load(open(cfgp))
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
H, W = a.shape[:2]
out = a.copy()
R, G, B = a[..., 0], a[..., 1], a[..., 2]
Y = 0.3 * R + 0.59 * G + 0.11 * B
gr = G / np.maximum(R, 1)
INK = np.array([16, 8, 6], np.float32)
pale = (gr > 0.79) & (R >= 225) & (B < R - 40)
SS = 4
for bx in cfg['boxes']:
    x0, y0, x1, y1 = bx['box']; mg = bx.get('maxgap', 13); ith = bx.get('ink', 90)
    pc = np.array(bx['pale'], np.float32)
    cols = {}
    for x in range(x0, x1):
        idx = np.nonzero(pale[y0:y1, x])[0]
        if not len(idx):
            continue
        py = y0 + idx[0]
        strip = []; y = py - 1
        while y >= y0 and Y[y, x] >= ith and len(strip) <= mg:
            strip.append(y); y -= 1
        if y < y0 or Y[y, x] >= ith or len(strip) > mg:
            continue
        Ys = 150.0
        al = float(np.clip((Ys - Y[y, x]) / (Ys - 12), 0, 1))
        cols[x] = (y, py, strip, y + al)
        for v in strip:
            out[v, x] = pc
    if not cols:
        continue
    xs = np.array(sorted(cols)); bs = np.array([cols[x][3] for x in xs])
    # smooth b along contiguous runs
    sig = bx.get('sigma', 1.5)
    bsm = bs.copy()
    runs = np.split(np.arange(len(xs)), np.nonzero(np.diff(xs) > 1)[0] + 1)
    for r in runs:
        if len(r) < 3:
            continue
        v = bs[r]
        k = int(3 * sig) + 1
        g = np.exp(-0.5 * (np.arange(-k, k + 1) / sig) ** 2); g /= g.sum()
        vp = np.concatenate([np.full(k, v[0]) + (v[0] - v[1:k + 1][::-1]) * 0 + (v[0] - v[min(k, len(v) - 1)]) * np.arange(k, 0, -1) / max(k, 1) * 0, v, np.full(k, v[-1])])
        # linear extrapolation at the ends keeps sloped lines straight
        d0 = (v[min(3, len(v) - 1)] - v[0]) / max(min(3, len(v) - 1), 1)
        d1 = (v[-1] - v[max(len(v) - 4, 0)]) / max(min(3, len(v) - 1), 1)
        vp[:k] = v[0] - d0 * np.arange(k, 0, -1)
        vp[-k:] = v[-1] + d1 * np.arange(1, k + 1)
        bsm[r] = np.convolve(vp, g, 'valid')
    # coverage of the region above b(x) at 4x, per run
    cx0, cx1 = xs.min() - 1, xs.max() + 2
    cy0 = int(np.floor(bsm.min())) - 3; cy1 = int(np.ceil(bsm.max())) + 3
    cw, chh = cx1 - cx0, cy1 - cy0
    im = Image.new('L', (cw * SS, chh * SS), 0)
    dr = ImageDraw.Draw(im)
    for r in runs:
        pts = [((xs[i] + 0.5 - cx0) * SS, (bsm[i] - cy0) * SS) for i in r]
        pts = [((xs[r[0]] - cx0) * SS, (bsm[r[0]] - cy0) * SS)] + pts + [((xs[r[-1]] + 1 - cx0) * SS, (bsm[r[-1]] - cy0) * SS)]
        poly = pts + [(pts[-1][0], -10), (pts[0][0], -10)]
        dr.polygon(poly, fill=255)
    cov = np.asarray(im).astype(np.float32).reshape(chh, SS, cw, SS).mean((1, 3)) / 255
    for i, x in enumerate(xs):
        y, py, strip, _ = cols[x]
        for v in range(y - 1, py + 1):
            if not (cy0 <= v < cy1):
                continue
            c = cov[v - cy0, x - cx0]
            if 0.02 < c < 0.98:
                out[v, x] = INK * c + pc * (1 - c)
            elif c >= 0.98 and v >= y:
                out[v, x] = np.minimum(out[v, x], INK + 20)
            elif c <= 0.02 and v <= y:
                out[v, x] = pc
    print('box', bx['box'], 'columns', len(xs))
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
