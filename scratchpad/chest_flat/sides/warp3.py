"""v2: per-row horizontal liquify of the front of the torso (front-faces-left frame).
Target outline: straight line from P0 (top of pec, on the current outline) to the
hem front pulled back by `pull` px, plus a soft pec bump of `b` px.
Rows y_c..y_end (hem rows with skin behind): the front hem tooth is shifted
rigidly by the same amount and composited over the plate (no skin is moved)."""
import numpy as np, cv2
from scipy.ndimage import gaussian_filter1d
from warp import silhouette, interp_poly, BG

def is_skin(px):
    px = px.astype(float)
    return (px[..., 0] - px[..., 2] > 20) & (px.sum(-1) / 3 > 60)

def run2(cfg, a):
    H_, W_ = a.shape[:2]
    y0 = cfg['y_p0'] - 12
    y_c, y_end = cfg['y_c'], cfg['y_end']
    ys = np.arange(y0, y_end)
    c = silhouette(a, y0, y_end, cfg['scan_x0'], cfg['scan_x1'])
    cs = gaussian_filter1d(c, 2.0)
    yp0 = cfg['y_p0']; xp0 = float(cs[yp0 - y0])
    yH, xH = cfg['H']; xH2 = xH + cfg['pull']
    line = xp0 + (xH2 - xp0) * (ys - yp0) / (yH - yp0)
    u = np.clip((ys - yp0) / (cfg['y_pe'] - yp0), 0, 1)
    bump = cfg['b'] * np.sin(np.pi * u) ** cfg.get('bexp', 1.0)
    t = line - bump
    # below yH keep the line's offset constant relative to the hem
    D = np.clip(t - cs, 0, None)
    D[ys < yp0] = 0
    D[ys >= yH] = 0
    Ds = gaussian_filter1d(D, cfg.get('smooth', 3.0))
    Ds[ys < yp0 - 6] = 0
    # taper to exactly 0 at y_c
    tw = np.clip((y_c - ys) / cfg.get('taper', 10.0), 0, 1)
    Ds = Ds * tw * tw * (3 - 2 * tw)
    xl = interp_poly(cfg['x_lim'], ys)
    mapx = np.tile(np.arange(W_, dtype=np.float32), (H_, 1))
    mapy = np.tile(np.arange(H_, dtype=np.float32)[:, None], (1, W_))
    x = np.arange(W_, dtype=np.float64)
    for i, y in enumerate(ys):
        if y >= y_c: break
        d = Ds[i]
        if d < 0.05: continue
        e = cs[i]; Sx = xl[i] - e; O = Sx - d
        assert O > 5, (y, Sx, d)
        k = O / Sx
        src = x.copy()
        front = x < e + d
        src[front] = x[front] - d
        band = (~front) & (x <= xl[i])
        r = (x[band] - (e + d)) / O
        src[band] = e + Sx * (k * r + (1 - k) * (3 * r * r - 2 * r ** 3))
        mapx[y] = src.astype(np.float32)
    out = cv2.remap(a.astype(np.float32), mapx, mapy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    out = np.clip(out, 0, 255)
    if not cfg.get('tooth', False):
        return out, dict(ys=ys, c=c, cs=cs, t=t, D=Ds, xl=xl, line=line, dt=0, xs=np.array([]))
    dt = int(round(Ds[ys == y_c - 1][0]))
    xs_list = []
    for y in range(y_c, y_end):
        i = y - y0
        e = int(np.floor(c[i])) if not np.isnan(c[i]) else None
        if e is None: xs_list.append(None); continue
        row = a[y]
        sk = is_skin(row[e:e + 90])
        xs = e + (int(np.argmax(sk)) if sk.any() else 90)
        xs_list.append(xs)
        new = a[y].copy()
        zone = np.arange(e - 6, xs)
        # plate: bg copied from 30 px further front
        new[e - 6:xs] = a[y, e - 36:xs - 30]
        nonbg = np.abs(a[y, zone] - BG).max(1) > 4
        for xx, nb in zip(zone, nonbg):
            if nb and xx + dt < W_:
                new[xx + dt] = a[y, xx]
        out[y] = new
    info = dict(ys=ys, c=c, cs=cs, t=t, D=Ds, xl=xl, line=line, dt=dt,
                xs=np.array([v if v is not None else -1 for v in xs_list]))
    return out, info
