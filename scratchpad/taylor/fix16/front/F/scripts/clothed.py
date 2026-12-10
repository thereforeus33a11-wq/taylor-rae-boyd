"""clothed.py - F step 5: the clothed head is the finished bare head plus the visor layer.

clothed = bare_final everywhere, then
  1. the shadow band under the brim: bare * v14's own shadow multipliers (measured from
     v14's clothed/bare pixel pairs: hair 0.779/0.720/0.674, skin 0.817/0.723/0.657),
     a band whose depth below the brim is measured on the image-right half of the
     clothed render and mirrored, with a 1 px anti-aliased lower edge;
  2. the visor: its body (red, lavender, dark side panel, inner line) is the clothed
     render's image-right half and its mirror (whole pixels, x -> 1600 - x). Its black
     outline is a fitted band of the measured thickness around the body's smoothed
     contour, anti-aliased over 1 px, composited over the bare hair. So the L end is the
     exact mirror of the R end, corners are crisp, and no hair strand tip, highlight
     speck or old brim pixel survives outside it.
So clothed and bare are identical outside the visor and its shadow.
"""
import numpy as np
from scipy import ndimage as ndi

from common import luma, AXIS

VB = (640, 95, 962, 252)          # x0, y0, x1, y1 search box for the visor
MULT_HAIR = np.array([0.779, 0.720, 0.674])
MULT_SKIN = np.array([0.817, 0.723, 0.657])


def mirror_half(m):
    """Symmetric mask from the right half (x >= 800) of m."""
    out = np.zeros_like(m)
    H, W = m.shape
    xs = np.arange(W)
    R = m & (xs[None, :] >= 800)
    ys, xr = np.nonzero(R)
    out[ys, xr] = True
    xl = 1600 - xr
    ok = xl >= 0
    out[ys[ok], xl[ok]] = True
    return out


def mirror_img(img):
    """Image whose x < 800 half is the mirror of its x > 800 half."""
    res = img.copy()
    W = img.shape[1]
    xl = np.arange(0, 800)
    xr = 1600 - xl
    ok = xr < W
    res[:, xl[ok]] = img[:, xr[ok]]
    return res


def visor_core(c):
    x0, y0, x1, y1 = VB
    sub = c[y0:y1, x0:x1]
    R, G, B = sub[..., 0], sub[..., 1], sub[..., 2]
    Y = luma(sub)
    red = (R - G > 95) & (R > 120)
    near = ndi.binary_dilation(red, iterations=4)
    lav = (R > 140) & (B > G + 8) & (R - G > 30) & near
    darkred = (R > 60) & (R - G > 40) & (R - B > 20) & (Y < 110) & near
    body = red | lav | darkred
    lab, n = ndi.label(body)
    big = np.argmax(ndi.sum(body, lab, range(1, n + 1))) + 1
    m = ndi.binary_fill_holes(ndi.binary_closing(lab == big, iterations=2))
    full = np.zeros(c.shape[:2], bool)
    full[y0:y1, x0:x1] = m
    return full


def signed_dist(m, sigma=1.0):
    """Smooth signed distance to the boundary of m (negative inside), in px."""
    d = ndi.distance_transform_edt(~m) - ndi.distance_transform_edt(m)
    d = np.where(m, d + 0.5, d - 0.5)
    return ndi.gaussian_filter(d, sigma)


def outline_width(c, core, sd):
    """How far the dark outline reaches outside the visor body's contour (right half):
    the median outer 50 % crossing along the contour normal."""
    Y = luma(c)
    H, W = Y.shape
    ys, xs = np.nonzero((np.abs(sd) < 0.6) & (np.arange(W)[None, :] > 805))
    gy, gx = np.gradient(sd)
    outs = []
    t = np.arange(-2, 7, 0.25)
    for y, x in zip(ys[::5], xs[::5]):
        n = np.array([gx[y, x], gy[y, x]]); n /= np.hypot(*n) + 1e-9
        prof = ndi.map_coordinates(Y, [y + n[1] * t, x + n[0] * t], order=1)
        hi, lo = np.median(prof[-6:]), prof.min()
        if hi - lo < 60:
            continue
        dark = np.nonzero(prof < 0.5 * (lo + hi))[0]
        if len(dark):
            outs.append(t[dark[-1]] + 0.125)
    return float(np.median(outs)), len(outs)


def shadow_depth(c, bare, core, sd, w):
    """Per column (right half): how far below the visor's outline the brim shadow reaches."""
    Lc, Lb = luma(c), luma(bare)
    r = ndi.median_filter((Lc + 1) / (Lb + 1), size=5)
    H, W = r.shape
    depth = {}
    for x in range(800, VB[2]):
        col = np.nonzero(core[:, x])[0]
        if not len(col):
            continue
        bot = col.max()
        ys = np.arange(bot + 1, min(bot + 45, H))
        out = ys[sd[ys, x] > w + 0.5]
        if not len(out):
            continue
        sh = out[r[out, x] < 0.9]
        if not len(sh):
            depth[x] = (float(bot), 0.0)
            continue
        # contiguous shaded run from the outline down
        run = [sh[0]]
        for y in sh[1:]:
            if y - run[-1] <= 2:
                run.append(y)
            else:
                break
        start = out[0]
        if run[0] - start > 3:
            depth[x] = (float(bot), 0.0)
            continue
        depth[x] = (float(bot), float(run[-1] - start + 1))
    return depth


def compose(bare, crender, info=None):
    info = {} if info is None else info
    core0 = visor_core(crender)
    core = mirror_half(core0)
    sd = signed_dist(core, 1.0)
    w, nw = outline_width(crender, core, sd)
    w = float(np.clip(w, 1.6, 3.0))
    info['outline_width'] = round(w, 2); info['outline_samples'] = nw
    alpha = np.clip(w + 0.5 - sd, 0, 1)
    vis = alpha > 0
    # ink colour: darkest third of the outline band in the right half
    band = (sd > 0.5) & (sd < w - 0.5) & (np.arange(bare.shape[1])[None, :] > 805)
    px = crender[band]
    ink = px[np.argsort(luma(px))[:max(10, len(px) // 3)]].mean(0)
    info['ink'] = [round(float(v), 1) for v in ink]
    body = mirror_img(crender)
    body[:, 800:] = crender[:, 800:]
    # ---- shadow band (computed on the right half, mirrored)
    dep = shadow_depth(crender, bare, core, sd, w)
    xs = np.array(sorted(dep))
    raw = np.array([dep[x][1] for x in xs])
    # the measured depth is noisy where clothed-render strands sit beside bare strands;
    # fit an even curve a + b u^2 (u = x - 800) to the clear columns, so the band is smooth
    ok = raw > 4
    u = xs[ok] - AXIS
    A_ = np.stack([np.ones(ok.sum()), u ** 2], 1)
    coef = np.linalg.lstsq(A_, raw[ok], rcond=None)[0]
    for _ in range(2):
        resid = raw[ok] - A_ @ coef
        k = np.abs(resid) < 2.5 * np.std(resid) + 1e-6
        coef = np.linalg.lstsq(A_[k], raw[ok][k], rcond=None)[0]
    dd = np.clip(coef[0] + coef[1] * (xs - AXIS) ** 2, 6, 26)
    info['shadow_fit'] = [round(float(coef[0]), 2), float(coef[1])]
    info['shadow_depth'] = {int(x): round(float(v), 1) for x, v in zip(xs[::10], dd[::10])}
    H, W = bare.shape[:2]
    S = np.zeros((H, W))
    # sub-pixel start of the band: where the signed distance below the visor body crosses the
    # outline's inner half (w - 0.5), per column; smoothed along x so the band's lower edge has
    # no 1 px stair-steps (it was an integer row per column before).
    ystart = {}
    for x in xs:
        col = np.nonzero(core[:, x])[0]
        if not len(col):
            continue
        ys = np.arange(col.max(), min(col.max() + 60, H))
        v = sd[ys, x] - (w - 0.5)
        k = np.nonzero((v[:-1] <= 0) & (v[1:] > 0))[0]
        if not len(k):
            continue
        k = k[0]
        ystart[int(x)] = ys[k] + (-v[k]) / (v[k + 1] - v[k])
    xk = np.array(sorted(ystart)); yk = ndi.gaussian_filter1d(np.array([ystart[x] for x in xk]), 1.5)
    ystart = dict(zip(xk.tolist(), yk.tolist()))
    for x, dv in zip(xs, dd):
        if dv <= 0.5 or int(x) not in ystart:
            continue
        y0 = ystart[int(x)]
        yy = np.arange(int(np.floor(y0)), int(np.ceil(y0 + dv)) + 2)
        a = np.clip(y0 + dv + 0.5 - yy, 0, 1) * np.clip(yy - y0 + 0.5, 0, 1)
        for xx in (x, 1600 - x):
            S[yy, xx] = np.maximum(S[yy, xx], a)
    # smooth the band's ends: no holes, no lobes
    Sm = S > 0.5
    Sm = ndi.binary_closing(Sm, iterations=2)
    Sm = ndi.binary_opening(Sm, structure=np.ones((5, 5)))
    S = np.where(Sm, np.where(S > 0, S, 1.0), np.where(ndi.binary_dilation(Sm, iterations=1), S, 0.0))
    R, G, B = bare[..., 0], bare[..., 1], bare[..., 2]
    wsk = np.clip(((R - G) - 25) / 20.0, 0, 1) * np.clip(((R - B) - 40) / 20.0, 0, 1)
    mult = MULT_HAIR[None, None, :] * (1 - wsk[..., None]) + MULT_SKIN[None, None, :] * wsk[..., None]
    out = bare * (1 - S[..., None]) + bare * mult * S[..., None]
    info['shadow_px'] = int((S > 0.5).sum())
    # ---- visor on top
    col = np.where((sd < -0.5)[..., None], body, ink[None, None, :])
    out = out * (1 - alpha[..., None]) + col * alpha[..., None]
    info['visor_px'] = int((alpha > 0.5).sum())
    ys, xs_ = np.nonzero(core)
    info['visor_span'] = [int(xs_.min()), int(xs_.max()), int(ys.min()), int(ys.max())]
    return out, dict(info, alpha=alpha, shadow=S)
