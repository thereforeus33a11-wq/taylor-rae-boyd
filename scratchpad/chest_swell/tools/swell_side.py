"""Chest swell, his-left view. Deterministic, no image model.

Starts from the approved flat canon and pushes the front of the tee FORWARD per row.
Target outline = flat outline + w * (old outline - flat outline)   (geometry interpolation),
smoothed, tapered to 0 at the tee top (y ~598) and at the hem (y ~836).

Per row (front faces left = smaller x):
  - interior band [e-d, xl] <- [e, xl]: smoothstep stretch with slope 1 at both ends, so the
    outline, rim light and edge halo move rigidly and the back of the band (sleeve, arm,
    shoulder, hair strand) is untouched (xl = the same protected limit the flat build used);
  - halo strip of H px in front of the new edge <- the same strip in front of the old edge (rigid);
  - a CF px cross-fade to the untouched canon background; further out the background is
    the canon pixels themselves (nothing is exposed: the swell only covers background).
"""
import numpy as np, cv2, sys
from PIL import Image
from scipy.ndimage import gaussian_filter1d

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
FLAT = S + '/venice_help/turnaround/final/clothed_hisleft.png'
OLD = S + '/venice_help/turnaround/final_bust_pre8dec/clothed_hisleft.png'
BG = np.array([176, 175, 173], float)
# protected back limit of the warp band (same polygon the flat build used, chest_flat/sides/build_final.py)
X_LIM = [(580, 800), (600, 800), (640, 805), (660, 815), (700, 830), (760, 840), (800, 835), (862, 820)]
Y0, Y1 = 590, 850          # rows looked at
Y_TOP = (598, 616)         # taper in (smoothstep 0 -> 1)
Y_BOT = (812, 836)         # taper out (smoothstep 1 -> 0)
H, CF = 6, 6

def silhouette(a, y0, y1, x0=560, x1=900, thr=30):
    c = np.full(y1 - y0, np.nan)
    for i, y in enumerate(range(y0, y1)):
        d = np.abs(a[y, x0:x1] - BG).max(1)
        idx = np.nonzero(d > thr)[0]
        if len(idx): c[i] = x0 + idx[0]
    return c

def subpix_edge(a, y, xi):
    """sub-pixel 50% crossing between background (~178) and tee (~20) around integer edge xi."""
    l = a[y, xi - 3:xi + 4] @ [0.299, 0.587, 0.114]
    mid = (l[0] + l[-1]) / 2
    for k in range(len(l) - 1):
        if l[k] >= mid > l[k + 1]:
            return xi - 3 + k + (l[k] - mid) / (l[k] - l[k + 1])
    return float(xi)

def ss(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)

_cache = {}
def load():
    if 'a' not in _cache:
        a8 = np.asarray(Image.open(FLAT).convert('RGB'))
        o8 = np.asarray(Image.open(OLD).convert('RGB'))
        a = a8.astype(np.float32); o = o8.astype(np.float32)
        cf = silhouette(a, Y0, Y1); co = silhouette(o, Y0, Y1)
        _cache.update(a8=a8, a=a, cf=cf, co=co)
    return _cache

def displacement(w):
    c = load(); ys = np.arange(Y0, Y1)
    gap = np.nan_to_num(c['cf'] - c['co'])          # >0: old is ahead
    gap = gaussian_filter1d(np.clip(gap, 0, None), 3.0)
    taper = ss((ys - Y_TOP[0]) / (Y_TOP[1] - Y_TOP[0])) * ss((Y_BOT[1] - ys) / (Y_BOT[1] - Y_BOT[0]))
    return ys, w * gap * taper

def build(w):
    c = load(); a = c['a']; Hh, Ww = a.shape[:2]
    ys, D = displacement(w)
    xl = np.interp(ys, *np.array(X_LIM, float).T)
    mapx = np.tile(np.arange(Ww, dtype=np.float32), (Hh, 1))
    mapy = np.tile(np.arange(Hh, dtype=np.float32)[:, None], (1, Ww))
    x = np.arange(Ww, dtype=np.float64)
    rows = []
    for i, y in enumerate(ys):
        d = float(D[i])
        if d < 0.02: continue
        e = subpix_edge(a, y, int(c['cf'][i]))
        Sx = xl[i] - e
        k = (Sx + d) / Sx
        assert k < 2.5, (y, Sx, d)
        src = x.copy()
        band = (x >= e - d) & (x <= xl[i])
        r = (x[band] - (e - d)) / (Sx + d)
        src[band] = e + Sx * (k * r + (1 - k) * (3 * r * r - 2 * r ** 3))
        halo = (x >= e - d - H - CF) & (x < e - d)
        src[halo] = x[halo] + d
        mapx[y] = src.astype(np.float32)
        rows.append((y, e, d))
    out = cv2.remap(a, mapx, mapy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    # cross-fade of the shifted halo strip into the untouched canon background
    for y, e, d in rows:
        x0 = e - d - H - CF
        xs = np.arange(int(np.floor(x0)) - 1, int(np.ceil(e - d - H)) + 1)
        al = np.clip((xs - x0) / CF, 0, 1)[:, None]
        out[y, xs] = al * out[y, xs] + (1 - al) * a[y, xs]
        # everything further in front: canon pixels exactly
        out[y, :xs[0]] = a[y, :xs[0]]
        # everything behind the band: canon pixels exactly
        xb = int(np.floor(xl[ys == y][0])) + 1
        out[y, xb:] = a[y, xb:]
    o8 = np.clip(np.round(out), 0, 255).astype(np.uint8)
    keep = np.ones(Hh, bool); keep[[r[0] for r in rows]] = False
    o8[keep] = c['a8'][keep]                       # untouched rows are canon bytes
    return o8, dict(ys=ys, D=D, rows=rows)

if __name__ == '__main__':
    w = float(sys.argv[1]); o8, info = build(w)
    Image.fromarray(o8).save(sys.argv[2])
    print('max push %.1f px' % info['D'].max())
