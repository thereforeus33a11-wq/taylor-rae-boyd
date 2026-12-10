"""Smooth the tan-line (lower edge of the pale leg-opening band) in the clothed image so it no longer zig-zags round the cuff tips."""
import numpy as np, cv2, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from masks import garment_masks, pale_bands
def gs(a, sig):
    r = int(3*sig); k = np.exp(-0.5*(np.arange(-r, r+1)/sig)**2); k /= k.sum()
    return np.convolve(np.pad(a, r, mode='edge'), k, 'valid')
TAN_TO_PALE = None
def smooth_legbands(C, M, sigma=20, minw=10, ranges=((578, 772), (818, 1022))):
    pb = pale_bands(C, M['shirt'] | M['shorts'])
    sh = M['shorts']; out = C.copy()
    H, W = C.shape[:2]
    for x0, x1 in ranges:
        xr = np.arange(x0, x1)
        e = np.array([np.nonzero(pb[1100:1235, x])[0].max() + 1100 if pb[1100:1235, x].any() else np.nan for x in xr], float)
        s = np.array([np.nonzero(sh[1050:1235, x])[0].max() + 1050 for x in xr], float)
        ok = ~np.isnan(e); e = np.interp(xr, xr[ok], e[ok])
        new = gs(e, sigma)
        new = np.maximum(new, s + minw)
        # taper changes to zero at the range ends (crotch and outer hip outline)
        w = np.ones(len(xr)); r = 12; w[:r] = np.linspace(0, 1, r); w[-r:] = np.linspace(1, 0, r)
        new = e + (new - e) * w
        for i, x in enumerate(xr):
            eo, en = e[i], new[i]
            eoi = int(round(eo))
            pal_ref = C[max(eoi-7, int(s[i])+2):eoi-2, x].mean(0) if eoi-2 > int(s[i])+2 else C[eoi-2, x]
            tan_ref = C[eoi+3:eoi+7, x].mean(0)
            lo = int(s[i]) + 1; hi = int(np.ceil(max(eo, en))) + 4
            for y in range(lo, hi):
                if sh[y, x]: continue
                a = np.clip(en - y + 0.5, 0, 1)
                pale_c = C[y, x] if y <= eoi - 3 else pal_ref
                tan_c = C[y, x] if y >= eoi + 3 else tan_ref
                out[y, x] = a * pale_c + (1 - a) * tan_c
    return out
