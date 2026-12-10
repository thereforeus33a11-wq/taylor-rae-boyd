import numpy as np, json
from PIL import Image
from scipy.ndimage import map_coordinates
from mk import *

def lum(im):
    a = np.asarray(im).astype(float)
    return 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]

LB14, LB16 = lum(B14), lum(B16)

def resample(pts, step=1.5):
    pts = np.asarray(pts, float)
    seg = np.hypot(*np.diff(pts, axis=0).T)
    s = np.r_[0, np.cumsum(seg)]
    t = np.arange(0, s[-1], step)
    x = np.interp(t, s, pts[:, 0]); y = np.interp(t, s, pts[:, 1])
    return np.stack([x, y], 1), s[-1]

def profile(L, pts, half=7, search=3):
    P, length = resample(pts)
    d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    offs = np.arange(-half, half + 0.01, 0.25)
    out = []
    for p, nn in zip(P, n):
        xs = p[0] + offs * nn[0]; ys = p[1] + offs * nn[1]
        v = map_coordinates(L, [ys, xs], order=1)
        bg = np.median(np.r_[v[offs <= -half + 1.5], v[offs >= half - 1.5]])
        core = v[np.abs(offs) <= search].min()
        deficit = np.clip(bg - v, 0, None).sum() * 0.25 / max(bg, 1)
        out.append((bg, core, bg - core, deficit))
    return np.array(out), length

def report(name, L, pts, trim=0.15):
    o, length = profile(L, pts)
    n = len(o); a = int(n * trim); b = max(a + 1, int(n * (1 - trim)))
    mid = o[a:b]
    print(f'{name:28s} len {length:5.0f}  depth med {np.median(mid[:,2]):5.1f} max {o[:,2].max():5.1f}  deficit(px-equiv) med {np.median(mid[:,3]):.2f} max {o[:,3].max():.2f}')
    return o
