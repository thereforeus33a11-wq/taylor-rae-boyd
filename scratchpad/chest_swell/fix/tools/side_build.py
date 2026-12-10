"""Soft chest swell for the side views, with the reviewer's lower-profile tuck.
Deterministic pixel work, no image model. Same per-row method as chest_swell/tools/swell_side.py
(the approved s2 build), generalised to both side views. The his-right view is mirrored into a
'front faces left' frame (x' = 1663 - x), processed exactly like his left, and mirrored back.

Per row (front faces left = smaller x):
  - interior band [e-d, xl] <- [e, xl]: smoothstep stretch with slope 1 at both ends, so the
    outline, rim light and edge halo move rigidly and the back of the band (sleeve, arm,
    shoulder, hair strand) is untouched (xl = the protected limit the flat build used);
  - halo strip of H px in front of the new edge <- the same strip in front of the old edge;
  - a CF px cross-fade to the untouched canon background; further out the background is the
    canon pixels themselves. The push is forward only (d >= 0), so the new edge only covers
    canon background and never exposes anything.
"""
import numpy as np, cv2
from PIL import Image
from scipy.ndimage import gaussian_filter1d

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
CAN = S + '/venice_help/turnaround/final/'
OLD = S + '/venice_help/turnaround/final_bust_pre8dec/'
BG = np.array([176, 175, 173], float)
F = 1663
H, CF = 6, 6
CFG = {
    'hisleft': dict(flip=False, Y0=590, Y1=850, Y_TOP=(598, 616), Y_BOT=(812, 836), scan=(560, 900),
                    chord=((768, 600), (662, 835)),
                    x_lim=[(580, 800), (600, 800), (640, 805), (660, 815), (700, 830), (760, 840), (800, 835), (862, 820)]),
    # his right, mirrored frame. x_lim = the flat build's his-right limit (chest_flat/sides/build_final.py),
    # chord = review_r2's his-right chord (890,575)-(985,812) mirrored.
    'hisright': dict(flip=True, Y0=560, Y1=830, Y_TOP=(573, 591), Y_BOT=(789, 813), scan=(F - 1150, F - 800),
                     chord=((F - 890, 575), (F - 985, 812)),
                     x_lim=[(550, F - 862), (600, F - 850), (640, F - 845), (700, F - 840), (760, F - 850), (800, F - 880), (852, F - 900)]),
}

def ss(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)

def silhouette(a, y0, y1, x0, x1, thr=30):
    c = np.full(y1 - y0, np.nan)
    for i, y in enumerate(range(y0, y1)):
        d = np.abs(a[y, x0:x1] - BG).max(1)
        idx = np.nonzero(d > thr)[0]
        if len(idx): c[i] = x0 + idx[0]
    return c

def subpix_edge(a, y, xi):
    l = a[y, xi - 3:xi + 4] @ [0.299, 0.587, 0.114]
    mid = (l[0] + l[-1]) / 2
    for k in range(len(l) - 1):
        if l[k] >= mid > l[k + 1]:
            return xi - 3 + k + (l[k] - mid) / (l[k] - l[k + 1])
    return float(xi)

_c = {}
def load(view):
    if view not in _c:
        cfg = CFG[view]
        a8 = np.asarray(Image.open(CAN + 'clothed_%s.png' % view).convert('RGB'))
        o8 = np.asarray(Image.open(OLD + 'clothed_%s.png' % view).convert('RGB'))
        if cfg['flip']: a8 = a8[:, ::-1].copy(); o8 = o8[:, ::-1].copy()
        a = a8.astype(np.float32); o = o8.astype(np.float32)
        x0, x1 = cfg['scan']
        cf = silhouette(a, cfg['Y0'], cfg['Y1'], x0, x1); co = silhouette(o, cfg['Y0'], cfg['Y1'], x0, x1)
        _c[view] = dict(a8=a8, a=a, cf=cf, co=co)
    return _c[view]

def ys_of(view):
    return np.arange(CFG[view]['Y0'], CFG[view]['Y1'])

def taper(view):
    cfg = CFG[view]; ys = ys_of(view)
    return ss((ys - cfg['Y_TOP'][0]) / (cfg['Y_TOP'][1] - cfg['Y_TOP'][0])) * ss((cfg['Y_BOT'][1] - ys) / (cfg['Y_BOT'][1] - cfg['Y_BOT'][0]))

def interp_D(view, w):
    """the s-level geometry: flat + w * (old - flat), gap smoothed sigma 3, tapered (same as swell_side.displacement)."""
    c = load(view)
    gap = np.nan_to_num(c['cf'] - c['co'])
    gap = gaussian_filter1d(np.clip(gap, 0, None), 3.0)
    return w * gap * taper(view)

def build(view, D):
    """D: forward push per row (px) for rows ys_of(view). Returns uint8 image in the ORIGINAL frame."""
    cfg = CFG[view]; c = load(view); a = c['a']; Hh, Ww = a.shape[:2]
    ys = ys_of(view)
    xl = np.interp(ys, *np.array(cfg['x_lim'], float).T)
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
        rows.append((y, e, d, xl[i]))
    out = cv2.remap(a, mapx, mapy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    for y, e, d, xli in rows:
        x0 = e - d - H - CF
        xs = np.arange(int(np.floor(x0)) - 1, int(np.ceil(e - d - H)) + 1)
        al = np.clip((xs - x0) / CF, 0, 1)[:, None]
        out[y, xs] = al * out[y, xs] + (1 - al) * a[y, xs]
        out[y, :xs[0]] = a[y, :xs[0]]                 # further in front: canon pixels exactly
        xb = int(np.floor(xli)) + 1
        out[y, xb:] = a[y, xb:]                        # behind the band: canon pixels exactly
    o8 = np.clip(np.round(out), 0, 255).astype(np.uint8)
    keep = np.ones(Hh, bool); keep[[r[0] for r in rows]] = False
    o8[keep] = c['a8'][keep]
    if cfg['flip']: o8 = o8[:, ::-1].copy()
    return o8

# ---------------- measurement (same method as review_r2/prof.py and chest_swell/tools/meas_side.py)
CHORD_ORIG = {'hisleft': ((768, 600), (662, 835)), 'hisright': ((890, 575), (985, 812))}

def contour(a, view, y0, y1):
    """front contour per row: first non-background run of >= 4 px scanning from the background side."""
    l = a @ [0.299, 0.587, 0.114]
    xr = (560, 900) if view == 'hisleft' else (800, 1120)
    out = {}
    for y in range(y0, y1):
        row = l[y, xr[0]:xr[1]]
        r, g, b = a[y, xr[0]:xr[1], 0], a[y, xr[0]:xr[1], 1], a[y, xr[0]:xr[1], 2]
        nb = ~((row > 140) & (np.abs(r - b) < 14) & (np.abs(r - g) < 14))
        idx = np.nonzero(nb)[0]
        if view == 'hisleft':
            for i in idx:
                if nb[i:i + 4].all(): out[y] = xr[0] + i; break
        else:
            for i in idx[::-1]:
                if i >= 3 and nb[i - 3:i + 1].all(): out[y] = xr[0] + i; break
    return out

def profile(a, view):
    """a: float image, original frame. Returns ys, cx, horiz, perp (+ = ahead of chord), lean_deg."""
    (xA, yA), (xB, yB) = CHORD_ORIG[view]
    c = contour(a, view, yA, yB + 1)
    ys = np.arange(yA, yB + 1)
    cx = np.array([c.get(int(y), np.nan) for y in ys], float)
    chord = xA + (xB - xA) * (ys - yA) / (yB - yA)
    th = np.arctan2(abs(xB - xA), (yB - yA))
    horiz = (chord - cx) if view == 'hisleft' else (cx - chord)
    perp = horiz * np.cos(th)
    return ys, cx, horiz, perp, float(np.degrees(th))

def stats(a, view):
    ys, cx, horiz, perp, ang = profile(a, view)
    i = int(np.nanargmax(perp))
    sel = (ys >= ys[0] + 6) & (ys <= ys[-1] - 5)
    d2 = np.abs(np.diff(cx, 2)); d2b = d2[sel[1:-1]]
    lean = float(np.degrees(np.arctan2(abs(cx[0] - cx[-1]), ys[-1] - ys[0])))
    top = perp.max(); near = ys[perp >= top - 0.5]
    return dict(bow_perp=round(float(perp[i]), 2), at_y=int(ys[i]), fullest_rows=[int(near.min()), int(near.max())],
                bow_horiz=round(float(horiz[i]), 2), inward_min=round(float(np.nanmin(perp)), 2),
                max_d2_inner=float(np.nanmax(d2b)), max_d2_all=float(np.nanmax(d2)), lean_deg=round(lean, 2),
                chord_deg=round(ang, 2), every15=[round(float(v), 1) for v in perp[::15]])
