"""Foreground mask + crown/sole detection against the flat grey background."""
from PIL import Image, ImageFilter
import numpy as np, sys, json

def fg_mask(path, thr=22):
    im = Image.open(path).convert('RGB')
    a = np.asarray(im).astype(np.int16)
    H, W, _ = a.shape
    # per-row background from side strips (inside any edge frame)
    side = np.concatenate([a[:, 25:140], a[:, W-140:W-25]], axis=1)
    bg = np.median(side, axis=1)  # H x 3
    # smooth bg vertically
    k = 41
    pad = np.pad(bg, ((k//2, k//2), (0, 0)), mode='edge')
    bgs = np.stack([np.convolve(pad[:, c], np.ones(k)/k, mode='valid') for c in range(3)], axis=1)
    d = np.abs(a - bgs[:, None, :]).max(axis=2)
    m = d > thr
    # clean small specks
    mi = Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))
    m = np.asarray(mi) > 127
    m[:, :20] = False; m[:, W-20:] = False; m[:8] = False; m[H-8:] = False
    return a, m

def crown_sole(m, minpx=6):
    rows = m.sum(axis=1)
    ys = np.where(rows >= minpx)[0]
    return int(ys[0]), int(ys[-1]), rows

if __name__ == '__main__':
    for p in sys.argv[1:]:
        a, m = fg_mask(p)
        c, s, rows = crown_sole(m)
        xs = np.where(m.any(axis=0))[0]
        print(json.dumps({'path': p.split('venice_help/')[-1], 'crown': c, 'sole': s, 'height': s-c,
                          'x0': int(xs[0]), 'x1': int(xs[-1])}))
