#!/usr/bin/env python3
"""band.py - the clothed hem band renderer for the fix16 chest final.

Grafted from artist C (C/build_base.py lines 299-364): each column is rebuilt from v14's
own band profile at 8x8 supersampling: shirt | bright line | top ink | red interior
(v14's profile, resampled between the inks) | bottom ink | skin. Changes against C:
 - the interior profile is the median over +-8 columns (C: +-3);
 - below the bottom ink the caller's skin pixels are used (the new bare), not v14's
   per-column strip samples (those made C's dotted bottom edge);
 - ink widths, colours and edge offsets are calibrated so that rendering v14's own hem
   curves reproduces v14's band (see calibrate() and work/band_calib.json).
"""
import json
import os

import numpy as np

SS = 8
HI = np.array([252.0, 249.0, 249.0])        # #FCF9F9, v14's bright line above the top ink

# calibrated on v14 (python band.py calibrate); overwritten by work/band_calib.json if present
CAL = dict(top_off=0.0, hl_w=1.3, ti_w=1.7, bot_off=0.0, bi_w=2.9,
           top_ink=[40.0, 5.0, 4.0], bot_ink=[28.0, 7.0, 4.0])


def luma(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def load_cal(path):
    if os.path.exists(path):
        CAL.update(json.load(open(path)))
    return CAL


def interior_profiles(c14, top14, bot14, xs, half=8, n=11, seam=None):
    """v14 red interior profile per column: rows strictly between the inks, resampled to n
    samples, median over +-half columns. top14/bot14: v14 outer edges per column (arrays
    indexed like xs)."""
    raw = {}
    Y = luma(c14)
    for j, x in enumerate(xs):
        t_, b_ = top14[j], bot14[j]
        col = c14[int(np.floor(t_)) - 1:int(np.ceil(b_)) + 2, x]
        yy = np.arange(int(np.floor(t_)) - 1, int(np.ceil(b_)) + 2)
        lc = Y[yy, x]
        # interior = red, not ink, not AA: R-G > 100 and luma > 80, between the edges
        if seam is not None and x < seam[1]:
            # round 2, side seam: the band there is partly maroon (armpit shadow); keep it
            sel = (col[:, 0] - col[:, 1] > 50) & (lc > 38) & (yy > t_ + 1.2) & (yy < b_ - 2.2)
        else:
            sel = (col[:, 0] - col[:, 1] > 100) & (lc > 80) & (yy > t_ + 1.2) & (yy < b_ - 2.2)
        if sel.sum() < 4:
            raw[x] = None
            continue
        seg = col[sel]
        u_ = np.linspace(0, 1, len(seg))
        uu = np.linspace(0, 1, n)
        raw[x] = np.stack([np.interp(uu, u_, seg[:, k]) for k in range(3)], -1)
    out = {}
    for x in xs:
        hh = half
        if seam is not None:
            # round 2: per column (+-1) at the seam, +-half from seam[1] on
            t = np.clip((x - seam[0]) / (seam[1] - seam[0]), 0, 1)
            hh = int(round(1 + (half - 1) * t * t * (3 - 2 * t)))
        pr = [raw[x + d] for d in range(-hh, hh + 1) if raw.get(x + d) is not None]
        out[x] = np.median(np.array(pr), 0) if pr else None
    return out


def render_columns(xs, top_fn, bot_fn, shirt, skin, prof_for, y0, y1, cal=None, x_off=0, hlw_fn=None, hi_fn=None,
                   slope_comp=False):
    """Render the band for columns xs (image x of the array columns = xs - x_off).
    top_fn / bot_fn: sub-pixel outer edges as functions of x (pixel x spans [x, x+1]).
    shirt / skin: full-height colour arrays (H, W, 3) giving the layer above the band and
    below it. prof_for(x): interior profile (n, 3). Rows y0..y1-1 are rendered.
    Returns an array (y1 - y0, len(xs), 3)."""
    cal = cal or CAL
    ti, bi = np.array(cal['top_ink'], float), np.array(cal['bot_ink'], float)
    rows = np.arange(y0, y1)
    fy = (rows[:, None] + (np.arange(SS)[None, :] + 0.5) / SS).ravel()      # (R*SS,)
    out = np.zeros((len(rows), len(xs), 3))
    for j, x in enumerate(xs):
        prof = prof_for(x)
        n = len(prof)
        acc = np.zeros((len(rows) * SS, 3))
        xc = x - x_off
        sh = np.repeat(shirt[y0:y1, xc], SS, 0)
        sk = np.repeat(skin[y0:y1, xc], SS, 0)
        hlw = cal['hl_w'] if hlw_fn is None else float(hlw_fn(x))
        hic = HI if hi_fn is None else np.asarray(hi_fn(x), float)
        for sx in range(SS):
            xf = x + (sx + 0.5) / SS
            e0 = float(top_fn(xf)) + cal['top_off']
            e1 = float(bot_fn(xf)) + cal['bot_off']
            kt = kb = 1.0
            if slope_comp:
                # round 2: ink and bright-line widths are perpendicular to the band, so a slanted
                # stretch (the shoulder of the arch) keeps v14's ink weight
                st = (float(top_fn(xf + 0.5)) - float(top_fn(xf - 0.5)))
                sb = (float(bot_fn(xf + 0.5)) - float(bot_fn(xf - 0.5)))
                kt, kb = np.sqrt(1 + st * st), np.sqrt(1 + sb * sb)
            a0, a1 = e0 + cal['ti_w'] * kt, e1 - cal['bi_w'] * kb
            u = np.clip((fy - a0) / max(a1 - a0, 1e-3), 0, 1) * (n - 1)
            i0 = np.clip(np.floor(u).astype(int), 0, n - 2)
            f = (u - i0)[:, None]
            red = prof[i0] * (1 - f) + prof[i0 + 1] * f
            c = np.where((fy < e0 - hlw * kt)[:, None], sh,
                np.where((fy < e0)[:, None], hic,
                np.where((fy < a0)[:, None], ti,
                np.where((fy < a1)[:, None], red,
                np.where((fy < e1)[:, None], bi, sk)))))
            acc += c
        acc /= SS
        out[:, j] = acc.reshape(len(rows), SS, 3).mean(1)
    return out


def calibrate():
    """Fit the band parameters so that rendering v14's own measured hem curves over
    x 690-790 reproduces v14's band pixels (least squares over the band rows)."""
    import sys
    from PIL import Image
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    from curves import Curves, ROOT
    C = Curves()
    c14 = np.asarray(Image.open(os.path.join(ROOT, 'fix14', 'front', 'clothed_v14.png')).convert('RGB')).astype(float)
    xs = np.arange(690, 791)
    top14 = np.interp(xs + 0.5, C.xv, C.v14['top'])
    bot14 = np.interp(xs + 0.5, C.xv, C.v14['bot'])
    xp = np.arange(670, 811)
    profs = interior_profiles(c14, np.interp(xp + 0.5, C.xv, C.v14['top']), np.interp(xp + 0.5, C.xv, C.v14['bot']), xp)
    tf = lambda x: np.interp(x, C.xv, C.v14['top'])
    bf = lambda x: np.interp(x, C.xv, C.v14['bot'])
    # target rows per column: from top-3 to bot+2. Clean layers (so v14's own inks cannot
    # show through): shirt = v14 above top-2.5, then the column's clean-shirt median; skin =
    # v14 below bot+2.5, above it the column's strip median.
    y0, y1 = 588, 625
    shirt = c14.copy()
    skin = c14.copy()
    for j, x in enumerate(xs):
        t0 = int(np.floor(top14[j] - 2.5))
        shirt[t0:t0 + 30, x] = np.median(c14[t0 - 5:t0, x], 0)
        b0 = int(np.ceil(bot14[j] + 2.5))
        skin[b0 - 30:b0, x] = np.median(c14[b0:b0 + 4, x], 0)
    tgt = c14[y0:y1, xs[0]:xs[-1] + 1]
    valid = np.zeros(tgt.shape[:2], bool)
    for j, x in enumerate(xs):
        valid[int(top14[j]) - 2 - y0:int(np.ceil(bot14[j])) + 1 - y0, j] = True
    best = None
    def darkest(x, ya, yb):
        seg = c14[ya:yb, x]
        return seg[int(np.argmin(luma(seg)))]
    ink_t = np.median(np.stack([darkest(x, int(top14[j]) - 1, int(top14[j]) + 3) for j, x in enumerate(xs)]), 0)
    ink_b = np.median(np.stack([darkest(x, int(bot14[j]) - 3, int(bot14[j]) + 1) for j, x in enumerate(xs)]), 0)
    for top_off in np.arange(-1.0, 1.01, 0.1):
        for ti_w in np.arange(1.2, 2.41, 0.1):
            cal = dict(CAL, top_off=float(top_off), ti_w=float(ti_w), top_ink=ink_t.tolist(), bot_ink=ink_b.tolist())
            r = render_columns(xs, tf, bf, shirt, skin, lambda x: profs[x], y0, y1, cal, x_off=0)
            # top part only: rows above the band middle
            mid = ((top14 + bot14) / 2)[None, :] - np.arange(y0, y1)[:, None] > 0
            e = (np.abs(luma(r) - luma(tgt)) * (valid & mid)).sum()
            if best is None or e < best[0]:
                best = (e, top_off, ti_w)
    _, top_off, ti_w = best
    best2 = None
    for hl_w in np.arange(0.3, 2.01, 0.1):
        cal = dict(CAL, top_off=float(top_off), ti_w=float(ti_w), hl_w=float(hl_w), top_ink=ink_t.tolist(), bot_ink=ink_b.tolist())
        r = render_columns(xs, tf, bf, shirt, skin, lambda x: profs[x], y0, y1, cal, x_off=0)
        mid = ((top14 + bot14) / 2)[None, :] - np.arange(y0, y1)[:, None] > 0
        e = (np.abs(luma(r) - luma(tgt)) * (valid & mid)).sum()
        if best2 is None or e < best2[0]:
            best2 = (e, hl_w)
    hl_w = best2[1]
    best3 = None
    for bot_off in np.arange(-1.4, 0.61, 0.1):
        for bi_w in np.arange(1.8, 3.81, 0.1):
            cal = dict(CAL, top_off=float(top_off), ti_w=float(ti_w), hl_w=float(hl_w), bot_off=float(bot_off), bi_w=float(bi_w),
                       top_ink=ink_t.tolist(), bot_ink=ink_b.tolist())
            r = render_columns(xs, tf, bf, shirt, skin, lambda x: profs[x], y0, y1, cal, x_off=0)
            mid = ((top14 + bot14) / 2)[None, :] - np.arange(y0, y1)[:, None] <= 0
            e = (np.abs(luma(r) - luma(tgt)) * (valid & mid)).sum()
            if best3 is None or e < best3[0]:
                best3 = (e, bot_off, bi_w)
    cal = dict(top_off=round(float(top_off), 2), ti_w=round(float(ti_w), 2), hl_w=round(float(hl_w), 2),
               bot_off=round(float(best3[1]), 2), bi_w=round(float(best3[2]), 2),
               top_ink=[round(float(v), 1) for v in ink_t], bot_ink=[round(float(v), 1) for v in ink_b])
    r = render_columns(xs, tf, bf, shirt, skin, lambda x: profs[x], y0, y1, dict(CAL, **cal), x_off=0)
    err = np.abs(luma(r) - luma(tgt))[valid]
    cal['fit_mean_abs_luma'] = round(float(err.mean()), 2)
    out = os.path.join(here, '..', 'work', 'band_calib.json')
    json.dump(cal, open(out, 'w'), indent=1)
    print(json.dumps(cal, indent=1))
    from PIL import Image as I
    a = np.concatenate([tgt, r], 0).clip(0, 255).astype(np.uint8)
    I.fromarray(a).resize((a.shape[1] * 6, a.shape[0] * 6), I.NEAREST).save(os.path.join(here, '..', 'work', 'band_calib_6x.png'))


if __name__ == '__main__':
    calibrate()
