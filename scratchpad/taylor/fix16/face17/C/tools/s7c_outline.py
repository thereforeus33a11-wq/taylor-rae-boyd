"""s7c_outline.py KIND SRC DST - mend the outer hair outline where its weight dips (measured: left y 175-178,
right y 167-170, left y 292-296; the dome trim + level-set re-ink left the line ~1.1 px there, reading as a corner).
Re-strokes the line along its own measured centre (quadratic fit) at the line's median weight, tapered into it."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cl
kind, src, dst = sys.argv[1:4]
img = cl.load_rgb(src)
Y = cl.luma(img).astype(float)
SPANS = [('L', 160, 194), ('R', 152, 186), ('L', 282, 306)]


def centre(y, side):
    row = Y[y, 600:760] if side == 'L' else Y[y, 840:1010][::-1]
    cov = np.clip((200 - row) / 190.0, 0, 1)
    i = np.nonzero(cov > 0.5)[0]
    if not len(i):
        return np.nan
    s = e = i[0]
    while s > 0 and cov[s - 1] > 0.15:
        s -= 1
    while e < len(row) and cov[e] > 0.15:
        e += 1
    c = (np.arange(s, e) * cov[s:e]).sum() / cov[s:e].sum()
    return 600 + c if side == 'L' else 1009 - c


for side, y0, y1 in SPANS:
    ys = np.arange(y0, y1 + 1)
    xs = np.array([centre(y, side) for y in ys])
    ok = np.isfinite(xs)
    p = np.polyfit(ys[ok], xs[ok], 2)
    P = np.stack([np.polyval(p, ys), ys], 1).astype(float)
    C = cl.resample(P, 0.25)
    w = cl.taper_profile(C, 2.7, t0=0.3, t1=0.3, wmin=1.0)
    a = cl.stroke_alpha(C, w)
    img = cl.over(img, a, cl.INK)
    print(kind, side, y0, y1, 'max fit dev', round(float(np.nanmax(np.abs(xs - np.polyval(p, ys)))), 2))
cl.save_rgb(dst, img)
