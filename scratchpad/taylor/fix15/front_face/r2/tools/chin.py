"""Thin the under-chin black V by about a third (shared by clothed and bare).
Per column between the neck side lines, the black run under the jaw line (jaw ink at its top) keeps its top edge; its
bottom edge moves up to top + F * thickness (F = 0.62 at the chin, easing to 0.55 near the neck lines so the arms taper).
The freed pixels get the neck skin colour sampled just below the old V in that column (smoothed along x); the new bottom
edge is anti-aliased by its sub-pixel coverage, with the edge curve smoothed along x."""
import numpy as np
from scipy import ndimage as ndi

def apply(a, x0=758, x1=843, F_mid=0.62, F_end=0.55):
    a = a.astype(np.float32)
    out = a.copy()
    lum = a @ np.array([0.299, 0.587, 0.114])
    xs = np.arange(x0, x1)
    top = np.zeros(len(xs)); bot = np.zeros(len(xs)); skin = np.zeros((len(xs), 3))
    for i, x in enumerate(xs):
        col = lum[370:445, x]
        ys = np.where(col < 70)[0]
        if len(ys) == 0: top[i] = bot[i] = np.nan; continue
        y0 = ys[0]
        y = y0
        while y + 1 < len(col) and col[y + 1] < 70: y += 1
        # sub-pixel bottom: the AA pixel below
        yb = y + 1
        cov = 0.0
        if yb < len(col):
            s_ref = np.median(a[370 + yb + 3:370 + yb + 7, x], 0)
            ls = s_ref @ np.array([0.299, 0.587, 0.114])
            cov = np.clip((ls - col[yb]) / max(ls - 25, 1), 0, 1)
        top[i] = 370 + y0
        bot[i] = 370 + yb + cov          # bottom edge (exclusive, fractional)
        skin[i] = np.median(a[370 + yb + 3:370 + yb + 8, x], 0)
    ok = ~np.isnan(top)
    top_s = ndi.median_filter(np.where(ok, top, np.nanmedian(top)), 3)
    bot_s = ndi.uniform_filter1d(ndi.median_filter(np.where(ok, bot, np.nanmedian(bot)), 3), 3)
    skin_s = np.stack([ndi.uniform_filter1d(ndi.median_filter(skin[:, c], 5), 5) for c in range(3)], 1)
    t = np.abs(xs - 800) / (800 - x0)
    F = F_mid + (F_end - F_mid) * np.clip(t, 0, 1) ** 2
    nb = top_s + (bot_s - top_s) * F
    nb = ndi.uniform_filter1d(nb, 5)
    stats = []
    for i, x in enumerate(xs):
        if not ok[i]: continue
        y_new, y_old = nb[i], bot[i]
        for y in range(int(np.floor(y_new)), int(np.ceil(y_old)) + 1):
            # coverage of the black run in this pixel after the edit
            c_new = np.clip(y_new - y, 0, 1)
            if y < y_new - 1: continue
            px = a[y, x]
            if y >= y_old: break
            # old pixel was black (or AA); new = c_new * ink + (1 - c_new) * skin
            ink = np.array([22., 12., 11.])
            out[y, x] = ink * c_new + skin_s[i] * (1 - c_new)
        stats.append((x, top[i], bot[i], nb[i]))
    st = np.array(stats)
    return out, dict(thick_before_mid=float(np.interp(800, st[:, 0], st[:, 2] - st[:, 1])),
                     thick_after_mid=float(np.interp(800, st[:, 0], st[:, 3] - st[:, 1])))
