"""Column probes for RULES_V15 (copied and extended from research/audit/tools/landmarks.py; read-only on the inputs).

usage: python3 probe.py <image> <x0,x1,...> <y0> <y1> [mode]
mode: pale (default) prints pale runs (G/R > 0.75 on skin) per column;
      tan prints tan runs; ink prints dark runs (lum < 70); all prints a compact class string.
Also prints crown and sole rows of the image (foreground = non-grey).
"""
import sys
import numpy as np
from PIL import Image


def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(float)


def classes(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    skin = (r > 150) & (r > g) & (g > b) & (r - b > 40)
    gr = g / np.maximum(r, 1)
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    pale = skin & (gr > 0.75)
    tan = skin & (gr < 0.745)
    ink = lum < 70
    fg = (np.abs(r - g) > 12) | (r < 120)
    return pale, tan, ink, fg


def crown_sole(fg):
    w = fg.sum(1)
    return int(np.where(w > 60)[0][0]), int(np.where(w > 3)[0].max())


def runs(col, y0, minlen=3):
    out, start = [], None
    for i, v in enumerate(col):
        if v and start is None:
            start = i
        if not v and start is not None:
            if i - start >= minlen:
                out.append((y0 + start, y0 + i - 1))
            start = None
    if start is not None:
        out.append((y0 + start, y0 + len(col) - 1))
    return out


if __name__ == '__main__':
    a = load(sys.argv[1])
    xs = [int(v) for v in sys.argv[2].split(',')]
    y0, y1 = int(sys.argv[3]), int(sys.argv[4])
    mode = sys.argv[5] if len(sys.argv) > 5 else 'pale'
    pale, tan, ink, fg = classes(a)
    crown, sole = crown_sole(fg)
    print(f'{sys.argv[1].split("/")[-1]} size {a.shape[1]}x{a.shape[0]} crown {crown} sole {sole}')
    m = dict(pale=pale, tan=tan, ink=ink)
    for x in xs:
        if mode == 'all':
            s = ''
            for y in range(y0, y1):
                s += 'K' if ink[y, x] else ('P' if pale[y, x] else ('T' if tan[y, x] else '.'))
            print(f'x {x} y{y0}: {s}')
        else:
            rr = runs(m[mode][y0:y1, x], y0, 3 if mode == 'ink' else 4)
            print(f'x {x}: ' + ', '.join(f'{p}-{q} (h {sole - q}..{sole - p})' for p, q in rr))
