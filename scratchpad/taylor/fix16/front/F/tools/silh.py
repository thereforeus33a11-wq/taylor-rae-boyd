"""silh.py - outer hair silhouette per row: non-background extent and outer black-ink edge.
Usage: python silh.py img.png [rows...]"""
import sys
import numpy as np
from PIL import Image


def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(np.float64)


def luma(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def row_silh(a, y, x0=600, x1=1060):
    bg = np.abs(a[y, x0:x1] - 201.4).max(-1) > 7
    Y = luma(a[y, x0:x1])
    xs = np.nonzero(bg)[0]
    if len(xs) == 0:
        return None
    xl, xr = xs[0] + x0, xs[-1] + x0
    # outer ink: first pixel with luma < 90 scanning inward from each non-bg end, within 14 px
    il = ir = None
    for x in range(xl, min(xl + 16, x1)):
        if Y[x - x0] < 90:
            il = x
            break
    for x in range(xr, max(xr - 16, x0), -1):
        if Y[x - x0] < 90:
            ir = x
            break
    return dict(bgL=800 - xl, bgR=xr - 800, inkL=(800 - il) if il else None, inkR=(ir - 800) if ir else None)


def table(a, rows):
    return {y: row_silh(a, y) for y in rows}


if __name__ == '__main__':
    a = load(sys.argv[1])
    rows = [int(r) for r in sys.argv[2:]] or [100, 140, 180, 220, 250, 280, 310, 340, 370, 400, 430]
    for y in rows:
        r = row_silh(a, y)
        print(y, r, 'centre_ink', None if not r or r['inkL'] is None or r['inkR'] is None else 800 + (r['inkR'] - r['inkL']) / 2)
