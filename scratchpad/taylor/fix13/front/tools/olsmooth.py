"""Outline smoothing by local warp.
smooth_line(img, box, axis, sigma, falloff, pick, ref=None, fix_ends=True)
 img: float32 HxWx3 (modified copy returned)
 box: (x0,y0,x1,y1) region containing ONE dark outline running along `axis` ('v' = mostly vertical, 'h' = horizontal)
 pick: 'first'/'last'/'center' - which dark run to follow in each scanline (from low coordinate side)
 Finds the line centre per scanline, smooths it (Gaussian sigma), and warps a band around the line so the
 line follows the smooth path. Displacement fades to 0 at the box ends (fix_ends) and away from the line (falloff px)."""
import numpy as np, cv2

def gaussian_filter1d(a, sigma, mode='nearest'):
    r=int(3*sigma+1); k=np.exp(-0.5*(np.arange(-r,r+1)/sigma)**2); k/=k.sum()
    p=np.pad(a,r,mode='edge'); return np.convolve(p,k,mode='valid')

def centers(gray, axis, pick, thr=90):
    g = gray if axis == 'v' else gray.T
    n = g.shape[0]; cs = np.full(n, np.nan); ws = np.zeros(n)
    for i in range(n):
        row = g[i] < thr
        if not row.any(): continue
        idx = np.nonzero(row)[0]
        runs = np.split(idx, np.nonzero(np.diff(idx) > 1)[0] + 1)
        runs = [r for r in runs if len(r) >= 2]
        if not runs: continue
        r = runs[0] if pick == 'first' else runs[-1] if pick == 'last' else max(runs, key=len)
        cs[i] = r.mean(); ws[i] = len(r)
    return cs, ws

def smooth_line(img, box, axis='v', sigma=6.0, falloff=14, pick='first', fix_ends=True, thr=90, maxd=8, ramp=None):
    x0, y0, x1, y1 = box
    sub = img[y0:y1, x0:x1]
    gray = cv2.cvtColor(sub.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(float)
    cs, ws = centers(gray, axis, pick, thr)
    ok = ~np.isnan(cs)
    if ok.sum() < 5: return img, None
    ii = np.arange(len(cs)); csf = np.interp(ii, ii[ok], cs[ok])
    sm = gaussian_filter1d(csf, sigma, mode='nearest')
    d = sm - csf
    d = np.clip(d, -maxd, maxd)
    if fix_ends:
        L = len(d); r = ramp or max(4, int(2 * sigma))
        w = np.ones(L); w[:r] = np.linspace(0, 1, r); w[-r:] = np.minimum(w[-r:], np.linspace(1, 0, r)); d = d * w
    # displacement field over the box
    if axis == 'v':
        X = np.arange(x1 - x0)[None, :].astype(float); C = csf[:, None]
        wgt = np.clip(1 - np.abs(X - C) / falloff, 0, 1) ** 1.0
        dx = d[:, None] * wgt
        mapx = (np.arange(x1 - x0)[None, :] - dx).astype(np.float32) + x0
        mapy = (np.arange(y1 - y0)[:, None] + 0 * dx).astype(np.float32) + y0
    else:
        Y = np.arange(y1 - y0)[:, None].astype(float); C = csf[None, :]
        wgt = np.clip(1 - np.abs(Y - C) / falloff, 0, 1)
        dy = d[None, :] * wgt
        mapy = (np.arange(y1 - y0)[:, None] - dy).astype(np.float32) + y0
        mapx = (np.arange(x1 - x0)[None, :] + 0 * dy).astype(np.float32) + x0
    out = img.copy()
    out[y0:y1, x0:x1] = cv2.remap(img, mapx, mapy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return out, (csf, sm)
