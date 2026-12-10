"""s8_ink.py - re-ink r1's soft lines (face contour, jaw, neck lines, the big lock's edges, hair strands, hair outline)
as crisp strokes, edge-limited: each line pixel's ink coverage c = (L - Y) / (L - Yink) against the local light
background L is pushed through a steeper curve around 0.5 (keeps the centre line, drops the soft fringe), and the
pixel is rebuilt as background colour + v14 ink. Only pixels next to a true ink core (3x3 min luma < 90) count as
line pixels, so cel shading and hair shadow are untouched. Protected: new vector work (bangs, visor, brows, nose,
mouth, chin shadow), the transplanted eyes and the freckles.
Usage: s8_ink.py IN.png OUT.png PROTECT.npy [GAIN]
"""
import os
import sys

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dr

YINK = 12.0


def run(inp, out, prot_p, gain=1.7, box=(600, 60, 1045, 480)):
    img = dr.load_rgb(inp)
    prot = np.load(prot_p) > 0.02
    x0, y0, x1, y1 = box
    sub = img[y0:y1, x0:x1].copy()
    Y = dr.luma(sub)
    # edge-limited sharpening of the ink lines: unsharp mask per channel, clamped to the 3x3 min/max of the
    # original (no halos, no new colours), only on pixels next to a true ink core
    core = ndi.grey_erosion(Y, size=(3, 3)) < 90
    L = ndi.grey_dilation(Y, size=(5, 5))
    line = core & ((L - Y) > 18)
    line &= ~prot[y0:y1, x0:x1]
    line = ndi.binary_opening(line | ~line, iterations=0) & line if False else line
    wgt = ndi.gaussian_filter(line.astype(np.float64), 0.6)
    wgt = np.maximum(wgt, line)
    res = sub.copy()
    for ch in range(3):
        v = sub[..., ch]
        bl = ndi.gaussian_filter(v, 0.9)
        sh = v + gain * (v - bl)
        lo = ndi.grey_erosion(v, size=(3, 3))
        hi = ndi.grey_dilation(v, size=(3, 3))
        sh = np.clip(sh, lo, hi)
        res[..., ch] = v * (1 - wgt) + sh * wgt
    sub = res
    img[y0:y1, x0:x1] = sub
    dr.save_rgb(out, img)
    return int(line.sum())


if __name__ == '__main__':
    g = float(sys.argv[4]) if len(sys.argv) > 4 else 1.7
    print('line px', run(sys.argv[1], sys.argv[2], sys.argv[3], g))
