"""Side-profile measurement, same method as chest_flat/review_r2/prof.py:
front contour = first non-background run (>=4 px) from the left in each row;
chord his-left = (768,600) -> (662,835) as in review_r2.md."""
import numpy as np
from PIL import Image
CHORD = {'hisleft': ((768, 600), (662, 835))}
def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(float)
def contour(a, y0=540, y1=880, xr=(560, 900)):
    l = a @ [0.299, 0.587, 0.114]
    out = {}
    for y in range(y0, y1):
        row = l[y, xr[0]:xr[1]]
        r, g, b = a[y, xr[0]:xr[1], 0], a[y, xr[0]:xr[1], 1], a[y, xr[0]:xr[1], 2]
        bg = (row > 140) & (np.abs(r - b) < 14) & (np.abs(r - g) < 14)
        nb = ~bg
        idx = np.nonzero(nb)[0]
        for i in idx:
            if nb[i:i + 4].all(): out[y] = xr[0] + i; break
    return out
def profile(a, view='hisleft'):
    (xA, yA), (xB, yB) = CHORD[view]
    c = contour(a)
    ys = np.arange(yA, yB + 1)
    cx = np.array([c.get(int(y), np.nan) for y in ys], float)
    chord = xA + (xB - xA) * (ys - yA) / (yB - yA)
    th = np.arctan2(abs(xB - xA), (yB - yA))
    horiz = chord - cx                      # +: ahead of chord
    perp = horiz * np.cos(th)
    return ys, cx, horiz, perp, np.degrees(th)
def stats(a, view='hisleft'):
    ys, cx, horiz, perp, ang = profile(a, view)
    i = int(np.nanargmax(perp))
    d2 = np.abs(np.diff(cx, 2))
    return dict(bow_perp=float(perp[i]), at_y=int(ys[i]), bow_horiz=float(horiz[i]),
                inward_min=float(np.nanmin(perp)), max_d2=float(np.nanmax(d2)),
                every15=[round(float(v), 1) for v in perp[::15]], chord_deg=ang)
if __name__ == '__main__':
    import sys, json
    for p in sys.argv[1:]:
        print(p.split('/')[-2:], json.dumps(stats(load(p))))
