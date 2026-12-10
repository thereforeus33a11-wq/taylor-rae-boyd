# Find the vampire-bite studs (small round near-black blobs) in a composited face crop.
import numpy as np
from scipy import ndimage as ndi

def find(rgb, region, thr=75):
    """rgb: HxWx3 uint8 array (plate coords). region: (x0,y0,x1,y1). Returns list of (cx, cy, area, minlum, fill)."""
    x0, y0, x1, y1 = region
    a = rgb[y0:y1, x0:x1].astype(np.float32)
    lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    # dark AND not reddish (lip lines are maroon; studs are neutral near-black)
    sat = a.max(-1) - a.min(-1)
    m = (lum < thr) & (sat < 45)
    lab, n = ndi.label(m)
    out = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        area = len(xs)
        if area < 8 or area > 90: continue
        w = xs.max() - xs.min() + 1; h = ys.max() - ys.min() + 1
        if max(w, h) > 10 or min(w, h) < 3: continue
        fill = area / (w * h)
        out.append((round(xs.mean() + x0, 1), round(ys.mean() + y0, 1), area, int(lum[ys, xs].min()), round(fill, 2), (int(w), int(h))))
    return out

def strict(rgb, region=(70, 225, 175, 285)):
    """Only round stud-like blobs."""
    return [s for s in find(rgb, region) if 4 <= s[5][0] <= 7 and 4 <= s[5][1] <= 7 and abs(s[5][0] - s[5][1]) <= 1 and s[4] >= 0.55 and s[3] < 40]

def metrics(rgb, cx, cy):
    """glint = brightest lum within r<=2.2 of the centre; halo = mean lum in ring r 3.6..4.8 minus skin ring r 7..10."""
    a = rgb.astype(np.float32)
    lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    yy, xx = np.mgrid[0:lum.shape[0], 0:lum.shape[1]]
    d = np.hypot(xx - cx, yy - cy)
    core = lum[d <= 2.2]
    ring = lum[(d >= 3.6) & (d <= 4.8)]
    skin = lum[(d >= 7) & (d <= 10)]
    return dict(glint=int(core.max()), core=int(np.median(core)), halo=round(float(ring.mean() - np.median(skin)), 1))

def pair(rgb):
    s = strict(rgb)
    s = sorted(s, key=lambda t: t[0])
    return s
