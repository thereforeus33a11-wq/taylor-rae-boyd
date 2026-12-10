"""s7d_neck.py KIND SRC DST - slimmer neck (V5) + mouth clean-up (N1).

Neck: r1's neck edges sit at x~754 / ~848 (94 px = 0.87 IOD). Each edge is moved in by DN px under the jaw, flaring
back out to the old edge at the mask edge (y 446) so the neck widens into the shoulders and meets v14's neck base.
The strip between old and new edge is filled with the hair beside it (mirrored about a line 2.5 px outside the old
edge, so the old edge ink is not copied); hair outside the strip is not moved, so no strand is bent. The new edge is
re-inked as one tapered stroke at the old edge's weight. Jaw / chin-shadow ink inside the strip is kept.
Mouth: r1's pink lower-lip highlight under the one-line mouth (366-368, 795-802) is filled from the skin around."""
import os, sys
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cl
kind, src, dst = sys.argv[1:4]
DN = float(os.environ.get('DN', '8'))
img = cl.load_rgb(src).astype(np.float64)
Y0 = cl.luma(img)
out = img.copy()


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


Y_TOP, Y_BOT = 388, 446
ys = np.arange(Y_TOP, Y_BOT + 1)
d = DN * (1 - smooth((ys - 426) / 20.0))
edge_pts = {}
for side in (-1, 1):
    lo, hi = (748, 761) if side < 0 else (840, 853)
    xe = np.array([lo + np.argmin(Y0[y, lo:hi]) for y in ys], float)
    xe = ndi.median_filter(xe, 7, mode='nearest')
    p = np.polyfit(ys, xe, 1)
    xe = np.polyval(p, ys)                                   # the old edge is a straight line here
    xn = xe - side * d                                       # new edge (inward)
    pts = []
    for i, y in enumerate(ys):
        if side < 0:
            xa, xb = int(np.floor(xe[i] - 2)), int(np.ceil(xn[i] + 1))
            axis = xe[i] - 3.5
        else:
            xa, xb = int(np.floor(xn[i] - 1)), int(np.ceil(xe[i] + 2))
            axis = xe[i] + 3.5
        for x in range(xa, xb + 1):
            if Y0[y, x] > 168:                               # face skin above the jaw line: never covered
                continue
            # jaw / chin-shadow ink: kept only above the jaw ink's lower boundary (measured: left (753,390)->(764,398),
            # right (846,390)->(834,398)); the old vertical edge below it is replaced
            above_jaw = (y - 390) <= ((x - 753) * 8 / 11 if side < 0 else (846 - x) * 8 / 12)
            if Y0[y, x] < 95 and above_jaw:
                continue
            if (side < 0 and x <= xn[i]) or (side > 0 and x >= xn[i]):
                sx = 2 * axis - x                            # mirrored hair (source >= 3 px outside old edge)
                x0 = int(np.floor(sx)); f = sx - x0
                out[y, x] = img[y, x0] * (1 - f) + img[y, x0 + 1] * f
        pts.append([xn[i], y])
    edge_pts[side] = np.array(pts)

# re-ink the new edges: start under the jaw ink, end at the hair-bottom line
for side, P in edge_pts.items():
    C = cl.resample(cl.catmull(P[3:], step=0.5), 0.25)
    w = cl.taper_profile(C, 1.7, t0=0.12, t1=0.05, wmin=0.9)
    a = cl.stroke_alpha(C, w)
    out = cl.over(out, a, cl.INK)

# mouth: pink lower-lip highlight below the mouth line
Y = cl.luma(out)
box = np.zeros(Y.shape, bool)
box[365:371, 790:811] = True
hole = ndi.binary_dilation(box & (Y > 178), iterations=1) & box
if hole.any():
    out = cl.fill_from(out, hole, ~hole & (Y > 150), iters=400, pad=4)
print(kind, 'neck DN', DN, 'edges', {s: (round(P[0, 0], 1), round(P[-1, 0], 1)) for s, P in edge_pts.items()},
      'mouth px', int(hole.sum()))
cl.save_rgb(dst, np.clip(np.round(out), 0, 255).astype(np.uint8))
