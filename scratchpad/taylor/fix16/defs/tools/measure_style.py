#!/usr/bin/env python3
"""measure_style.py - measure v14's interior line style and soft form shading.

Usage:
  python measure_style.py                 # all 8 v14 bases -> style.json, STYLE.md, style_check/
  python measure_style.py --base X.png    # one image, print the numbers

Interior lines = dark thin lines inside the skin (outline, rim band, hair,
clothes and the protect masks excluded; skin mask eroded 4 px so the outline's
anti-aliasing never counts). Detection: line darkness D = grey closing (9 px
ellipse) - luma > 25; skeleton components >= 12 px long and <= 4 px mean
width (rejects freckle dots). Each skeleton pixel: Hessian normal, sub-pixel
centre, a luma cross-section (bilinear, 0.1 px steps, +-7 px), see
deflib.measure_profiles for the metrics.
"""
import argparse
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deflib as dl  # noqa: E402

DTHR = 25.0


def measure_image(path, view=None, kind=None, want_paths=True):
    rgb = dl.load_rgb(path)
    gv, gk = dl.guess_view_kind(path)
    view, kind = view or gv, kind or gk
    a = rgb.astype(np.float64)
    fm = dl.figure_masks(rgb)
    pm = dl.protect_masks(rgb.shape, view)
    L, D = fm['L'], fm['D']
    reg = dl.interior_region(fm, pm)
    m, pts, cand = dl.measure_region(rgb, reg, L=L, D=D, dthr=DTHR)
    ink = dl.ink_estimate(m)
    inkL = ink['L'] if ink else 60.0
    res = dict(view=view, kind=kind, path=path, n_points=int(len(pts)))
    res['ink'] = ink
    res['all'] = dl.line_stats(m, inkL)
    yy = pts[:, 1]
    nofeet = yy < 2250
    res['ref'] = dl.line_stats(m, inkL, nofeet)      # gate reference: feet excluded (softer, D)
    res['feet'] = dl.line_stats(m, inkL, ~nofeet)
    res['edge_by_fwhm'] = dl.edge_by_fwhm(m, nofeet)
    xi, yi = pts[:, 0], pts[:, 1]
    tanpt = fm['tan'][yi, xi]
    res['on_tan'] = dl.line_stats(m, inkL, tanpt)
    res['on_pale'] = dl.line_stats(m, inkL, ~tanpt)
    res['ink_on_tan'] = dl.ink_estimate(m, tanpt)
    res['ink_on_pale'] = dl.ink_estimate(m, ~tanpt)
    # core colour of the darkest decile on tan vs pale, with the skin under it
    for nm, sel in (('tan', tanpt), ('pale', ~tanpt)):
        ok = m['ok'] & sel
        if ok.sum() > 10:
            thr = np.percentile(m['Lc'][ok], 10)
            pick = ok & (m['Lc'] <= thr)
            res[f'dark10_core_{nm}'] = [round(float(v), 1) for v in np.median(m['core_rgb'][pick], 0)]
            res[f'dark10_skin_{nm}'] = [round(float(v), 1) for v in np.median(m['skin_rgb'][pick], 0)]
    bands = {}
    for name, y0, y1 in dl.BANDS:
        sel = (yi >= y0) & (yi < y1)
        st = dl.line_stats(m, inkL, sel)
        if st.get('n', 0) >= 15:
            ie = dl.ink_estimate(m, sel)
            st['ink_rgb'] = [round(v, 1) for v in ie['rgb']] if ie else None
            bands[name] = st
    res['bands'] = bands
    if want_paths:
        res['taper'], res['lines'] = taper_analysis(cand, m, pts, D, L, inkL, fm)
    res['shading'] = shading_analysis(rgb, fm, pm)
    res['shading_local'] = {nm: local_shading(rgb, fm, pm, c) for nm, c in
                            (('tan', fm['tan']), ('pale', fm['skin'] & ~fm['tan']))}
    res['outline'] = outline_analysis(rgb, fm)
    return res, dict(m=m, pts=pts, cand=cand, fm=fm, pm=pm, reg=reg, rgb=rgb)


def taper_analysis(cand, m, pts, D, L, inkL, fm):
    from skimage.morphology import skeletonize
    sk = skeletonize(cand)
    paths = dl.trace_paths(sk)
    lut = {(int(x), int(y)): i for i, (x, y) in enumerate(pts)}
    skinL = (m['bgl'] + m['bgr']) / 2
    cov = m['area'] / np.maximum(skinL - inkL, 10)
    bins = [0, 2, 4, 6, 8, 12, 16, 24, 32, 48]
    curves = []
    taper80 = []
    exts = []
    upeaks = []
    lines = []
    for p in paths:
        path = p['path']
        if len(path) < 20:
            continue
        st = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
        total = st[-1]
        w = np.full(len(path), np.nan)
        ews = []
        cores = []
        for j, (x, y) in enumerate(path):
            i = lut.get((int(x), int(y)))
            if i is not None and m['ok'][i]:
                w[j] = cov[i]
                ews += [m['ewl'][i], m['ewr'][i]]
                cores.append(m['core_rgb'][i])
        if np.isfinite(w).sum() < 8:
            continue
        ws = ndi.median_filter(np.nan_to_num(w, nan=0.0), size=5)
        peak = np.nanpercentile(w, 90)
        upeaks.append(float(st[np.nanargmax(np.where(np.isfinite(w), ws, -1))] / max(total, 1)))
        x0, y0 = path.min(0)
        x1, y1 = path.max(0)
        lines.append(dict(bbox=[int(x0), int(y0), int(x1), int(y1)], length=round(float(total), 1),
                          peak_cov_w=round(float(peak), 2),
                          edge_w=round(float(np.median(ews)), 3) if ews else None,
                          core_rgb_dark=[round(float(v)) for v in np.percentile(np.array(cores), 10, axis=0)]
                          if cores else None,
                          on_tan=bool(fm['tan'][int(path[len(path) // 2][1]), int(path[len(path) // 2][0])])))
        for end, dg in ((0, p['d0']), (1, p['d1'])):
            if dg != 1:
                continue
            pp = path if end == 0 else path[::-1]
            ss = st if end == 0 else (total - st)[::-1]
            ww = w if end == 0 else w[::-1]
            # faint tip beyond the skeleton end, along the end tangent
            k = min(5, len(pp) - 1)
            tvec = pp[0] - pp[k]
            nt = np.linalg.norm(tvec)
            if nt < 1e-6:
                continue
            tvec /= nt
            ext = 0.0
            for e in np.arange(0.25, 15.01, 0.25):
                q = pp[0] + e * tvec
                dv = ndi.map_coordinates(D, [[q[1]], [q[0]]], order=1)[0]
                if dv < 6:
                    break
                ext = e
            exts.append(ext)
            d = ss + ext
            prof = []
            for b0, b1 in zip(bins[:-1], bins[1:]):
                sel = (d >= b0) & (d < b1) & np.isfinite(ww)
                prof.append(float(np.median(ww[sel]) / peak) if sel.sum() else np.nan)
            curves.append(prof)
            wn = ndi.median_filter(np.nan_to_num(ww, nan=0.0), size=5) / peak
            hit = np.nonzero(wn >= 0.8)[0]
            if len(hit):
                taper80.append(float(d[hit[0]]))
    lines.sort(key=lambda r: -r['length'])
    C = np.array(curves) if curves else np.zeros((0, len(bins) - 1))
    taper = dict(
        n_ends=int(len(curves)),
        bins_px=[f'{b0}-{b1}' for b0, b1 in zip(bins[:-1], bins[1:])],
        width_vs_dist_from_tip=[None if np.all(np.isnan(C[:, j])) else round(float(np.nanmedian(C[:, j])), 2)
                                for j in range(C.shape[1])] if len(C) else [],
        dist_to_80pct_peak_median=round(float(np.median(taper80)), 1) if taper80 else None,
        dist_to_80pct_peak_p25_p75=[round(float(np.percentile(taper80, 25)), 1),
                                    round(float(np.percentile(taper80, 75)), 1)] if taper80 else None,
        faint_tip_px_median=round(float(np.median(exts)), 2) if exts else None,
        peak_position_median=round(float(np.median(upeaks)), 2) if upeaks else None,
        peak_position_iqr=[round(float(np.percentile(upeaks, 25)), 2), round(float(np.percentile(upeaks, 75)), 2)]
        if upeaks else None,
        n_lines=len(lines),
    )
    return taper, lines[:14]


def shading_analysis(rgb, fm, pm):
    """Soft form shading per band and skin class (tan / pale).

    Pixels: skin eroded 3 px, no lines (D <= 6, 2 px clear), not protected.
    lit = mean RGB of pixels between the 80th and 90th luma percentile,
    mid = 25-35th, core = 3-8th. ratio = shade / lit per channel (the
    multiply factor), strength = 1 - luma ratio. Also the multiply colour
    normalised to strength 0.5 (M50: apply at strength s = depth / 0.5).
    """
    a = rgb.astype(np.float64)
    L, D = fm['L'], fm['D']
    reg = cv2.erode(fm['skin'].astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    lines = cv2.dilate((D > 6).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    reg &= ~lines
    for mm in pm.values():
        reg &= ~mm
    out = {}
    # transition width of the form shading (10-90 %, px): on line-free skin
    Lf = cv2.morphologyEx(L.astype(np.float32), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    Ls = cv2.GaussianBlur(Lf, (0, 0), 1.5)
    gx = cv2.Sobel(Ls, cv2.CV_32F, 1, 0, ksize=3) / 8
    gy = cv2.Sobel(Ls, cv2.CV_32F, 0, 1, ksize=3) / 8
    g = np.hypot(gx, gy)
    k = np.ones((31, 31), np.uint8)
    rng = cv2.dilate(Ls, k) - cv2.erode(Ls, k)
    tw = 0.8 * rng / np.maximum(g, 1e-3)
    for cls_name, cls in (('tan', fm['tan']), ('pale', fm['skin'] & ~fm['tan'])):
        sub = {}
        for name, y0, y1 in [('all', 0, rgb.shape[0])] + list(dl.BANDS):
            sel = reg & cls
            sel[:y0] = False
            sel[y1:] = False
            # keep away from the tan line (class boundary)
            if sel.sum() < 2000:
                continue
            Ls_ = L[sel]
            cols = a[sel]
            pc = np.percentile(Ls_, [3, 8, 25, 35, 80, 90, 99])

            def mean_between(lo, hi):
                s = (Ls_ >= lo) & (Ls_ <= hi)
                return cols[s].mean(0)
            lit = mean_between(pc[4], pc[5])
            mid = mean_between(pc[2], pc[3])
            core = mean_between(pc[0], pc[1])
            r_mid = mid / lit
            r_core = core / lit
            lr = lambda c: float(dl.luma(c) / dl.luma(lit))
            s_mid, s_core = 1 - lr(mid), 1 - lr(core)
            # multiply colour normalised to luma strength 0.5 (from the core ratio)
            k50 = 0.5 / max(s_core, 1e-3)
            M50 = 255 * (1 - k50 * (1 - r_core))
            g_sel = sel & (g > np.percentile(g[sel], 80)) & (rng > 12)
            sub[name] = dict(
                n=int(sel.sum()),
                lit_rgb=[round(float(v), 1) for v in lit],
                mid_rgb=[round(float(v), 1) for v in mid],
                core_rgb=[round(float(v), 1) for v in core],
                ratio_mid=[round(float(v), 3) for v in r_mid],
                ratio_core=[round(float(v), 3) for v in r_core],
                strength_mid=round(s_mid, 3), strength_core=round(s_core, 3),
                multiply_color_at_strength_1=[round(float(v)) for v in np.clip(255 * r_core, 0, 255)],
                multiply_color_M50=[round(float(v)) for v in np.clip(M50, 0, 255)],
                transition_w_median=round(float(np.median(tw[g_sel])), 1) if g_sel.sum() > 50 else None,
                highlight_rgb_p99=[round(float(v), 1) for v in cols[Ls_ >= pc[6]].mean(0)],
            )
        out[cls_name] = sub
    return out


def local_shading(rgb, fm, pm, cls, win=121, q_lit=0.85, ds=4):
    """Shading relative to the LOCAL lit skin of the same class.

    On a 1/ds downsample: the local lit luma = the q_lit quantile of same-class
    skin luma in a win x win (full-res px) window (histogram method); the lit
    colour = mean RGB of same-class pixels at or above the local 75th
    percentile. Per pixel: depth d = 1 - L/L_lit, ratio_c = C/lit_c.
    Returns depth percentiles, the per-channel drop per unit luma drop
    (k_c, least squares through 0 for 0.03 < d < 0.45), and multiply colours.
    """
    a = rgb.astype(np.float32)
    L = fm['L'].astype(np.float32)
    D = fm['D']
    reg = cv2.erode(fm['skin'].astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    reg &= ~(cv2.dilate((D > 6).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)
    for mm in pm.values():
        reg &= ~mm
    sel = reg & cls
    H, W = L.shape
    h, w = H // ds, W // ds
    sf = sel[:h * ds, :w * ds].astype(np.float32)
    S = sf.reshape(h, ds, w, ds).mean((1, 3))
    m = (S >= 0.5)
    den = np.maximum(S * ds * ds, 1)
    Ld = (L[:h * ds, :w * ds] * sf).reshape(h, ds, w, ds).sum((1, 3)) / den
    Cd = (a[:h * ds, :w * ds] * sf[..., None]).reshape(h, ds, w, ds, 3).sum((1, 3)) / den[..., None]
    k = max(3, win // ds) | 1
    mf = m.astype(np.float32)
    cnt = cv2.boxFilter(mf, -1, (k, k), normalize=False, borderType=cv2.BORDER_CONSTANT)
    levels = np.arange(60, 256, 2, dtype=np.float32)
    cum = np.stack([cv2.boxFilter(((Ld <= lv) & m).astype(np.float32), -1, (k, k), normalize=False,
                                  borderType=cv2.BORDER_CONSTANT) for lv in levels], 0)
    def quant(qv):
        idx = np.argmax(cum >= qv * np.maximum(cnt, 1)[None], axis=0)
        return levels[idx]
    Llit = quant(q_lit)
    L75 = quant(0.75)
    up = (Ld >= L75) & m
    upf = up.astype(np.float32)
    nup = cv2.boxFilter(upf, -1, (k, k), normalize=False, borderType=cv2.BORDER_CONSTANT)
    lit = np.stack([cv2.boxFilter(Cd[..., c] * upf, -1, (k, k), normalize=False, borderType=cv2.BORDER_CONSTANT)
                    for c in range(3)], -1) / np.maximum(nup, 1)[..., None]
    ok = m & (cnt > 0.25 * k * k) & (nup > 10)
    if ok.sum() < 200:
        return None
    d = 1 - Ld[ok] / np.maximum(Llit[ok], 1)
    r = Cd[ok] / np.maximum(lit[ok], 1)
    band = (d > 0.03) & (d < 0.45)
    kc = [(float(np.sum(d[band] * (1 - r[band, c])) / max(np.sum(d[band] ** 2), 1e-9))) for c in range(3)]
    dsh = d[d > 0.03]
    d50 = float(np.median(dsh)) if len(dsh) else 0.0
    d95 = float(np.percentile(d, 97)) if len(d) else 0.0
    M1 = [float(np.clip(255 * (1 - kc[c] * d95), 0, 255)) for c in range(3)]
    return dict(
        n=int(ok.sum() * ds * ds),
        lit_rgb=[round(float(v), 1) for v in np.median(lit[ok], 0)],
        frac_shaded=round(float((d > 0.03).mean()), 3),
        depth_p50_shaded=round(d50, 3), depth_p90=round(float(np.percentile(d, 90)), 3),
        depth_p97=round(d95, 3),
        drop_per_luma=[round(v, 3) for v in kc],
        multiply_color=[round(v) for v in M1],
        strength_typical=round(d50 / max(d95, 1e-3), 2),
    )


def outline_analysis(rgb, fm):
    """The black silhouette outline (context only): core colour and peak width."""
    L = fm['L']
    reg = fm['outline'] & ~fm['bg']
    core = reg & (L < 50)
    dist = ndi.distance_transform_edt(L < 110)
    from skimage.morphology import skeletonize
    sk = skeletonize(core)
    w = 2 * dist[sk]
    cols = rgb[core]
    return dict(core_rgb_median=[round(float(v), 1) for v in np.median(cols, 0)] if len(cols) else None,
                width_at_L110_median=round(float(np.median(w)), 2) if len(w) else None,
                width_p90=round(float(np.percentile(w, 90)), 2) if len(w) else None)


def check_image(dbg, out):
    """Overlay of the measured line points (green ok, red rejected) at 1/2."""
    rgb = dbg['rgb']
    v = rgb.copy()
    v[~dbg['reg']] = (v[~dbg['reg']] * 0.5).astype(np.uint8)
    m = dbg['m']
    pts = dbg['pts']
    v[pts[:, 1], pts[:, 0]] = np.where(m['ok'][:, None], [0, 255, 0], [255, 0, 0])
    im = Image.fromarray(v)
    im.save(out)


def fmt_rgb(c):
    return '(' + ', '.join(f'{v:.0f}' for v in c) + ')' if c is not None else '-'


def write_md(allres, path):
    L = []
    L.append('# v14 interior line and form-shading style (measured)\n')
    L.append('Measured by `measure_style.py` on the eight v14 bases (fix14/<view>/{clothed,bare}_v14.png). '
             'Machine-readable copy: `style.json` (defline.py and gate.py read it).\n')
    # ---- quick reference (generated)
    L.append('## Quick reference for the view artists\n')
    L.append('| image | dark ink RGB | ink on pale skin | gate ref edge w median / p75 (px) | FWHM median | taper: 80 % of peak at (px) | defline default taper_px | shade M tan (s=1) | typical strength | shade transition (px) |')
    L.append('|---|---|---|---|---|---|---|---|---|---|')
    for r in allres:
        t = r.get('taper') or {}
        sl = (r.get('shading_local') or {}).get('tan') or {}
        g = r['shading'].get('tan', {}).get('all', {})
        ip = r.get('ink_on_pale')
        d80 = t.get('dist_to_80pct_peak_median')
        L.append(f"| {r['view']} {r['kind']} | {fmt_rgb(r['ink']['rgb'])} | {fmt_rgb(ip['rgb']) if ip else '-'} | "
                 f"{r['ref']['edge_w_median']:.2f} / {r['ref']['edge_w_p75']:.2f} | {r['ref']['fwhm_median']:.2f} | "
                 f"{d80} | {round(d80 / 0.71, 1) if d80 else '-'} | {fmt_rgb(sl.get('multiply_color'))} | "
                 f"{sl.get('strength_typical', '-')} | {g.get('transition_w_median', '-')} |")
    L.append('')
    L.append('Reading it:')
    L.append('- **Ink is a normal (opaque) colour, not a multiply.** The dark interior lines have the same near-black '
             'red-brown core on tan and on pale skin (back and profiles: pale-skin cores stay dark). The one '
             'exception is the front hip V / groin crease, a separate lighter brown line '
             f"{fmt_rgb(next(r for r in allres if r['view'] == 'front' and r['kind'] == 'bare')['ink_on_pale']['rgb'])} "
             'on the pale skin (defline: "color" set to it; gate.py accepts it as the crease ink). defline\'s default '
             'colour is each view\'s dark ink.')
    L.append('- **Widths.** v14 interior lines are thin: FWHM median 1.7-2.1 px; per line the peak coverage width runs '
             'from about 1.1-1.3 px (thigh, hip V, creases) through 1.6-2.2 px (knee lines, collar lines) to 2.4-2.8 px '
             '(back buttock cleft and gluteal folds); the profiles\' buttock contour lines reach 3.2-3.8 px. '
             'defline\'s default peak is 2.0 px; set "width" per line.')
    L.append('- **Ends.** Both ends taper over most of a short line; on long lines the width reaches 80 % of the peak '
             'about 13-23 px from the visible tip (front longest, profiles shortest), with a faint 2-5 px tip. The '
             'widest point sits near the middle (median 0.5-0.7 of the length). defline\'s default profile reproduces '
             'this: start/end 0.15 px, pow 0.65 ease over taper_px (column above), capped at half the length.')
    L.append('- **Crispness.** A perfectly anti-aliased edge measures 0.8-1.6 px here depending on sub-pixel phase and '
             'line width (crisp defline strokes: 0.86 px at 1 px wide, 1.15 at 1.5 px, 1.42 at 2-2.5 px; a 0.5 px '
             'Gaussian blur adds 0.1-0.25, 0.7 px adds 0.35-0.5). So gate.py compares like with like: the new lines\' '
             'median against v14\'s lines of the same FWHM class (+0.15 px), and the p75 against this image\'s p75 '
             '(+0.15 px).')
    L.append('- **Form shading.** A warm multiply: per unit of luma drop red falls ~0.78, green ~1.18, blue ~1.40. '
             'Multiply colour M ~ (204, 178, 162) at strength 1.0 = v14\'s deepest tan form shadow (luma -26 %); '
             'ordinary soft shading is strength ~0.2-0.3. Pale skin in v14 is shaded less (deepest -13 to -19 %), but '
             'DECISIONS C wants the same form on pale skin: use the same M with clip "skin" so a shadow crosses the '
             'tan line continuously (the multiply keeps the tone step). Shading edges are soft: 10-90 % transition '
             '~12-19 px (front, profiles) and ~26-36 px (back) -> feather ~8-12 px and ~15-20 px.')
    L.append('')
    L.append('## How it is measured\n')
    L.append('- Interior lines: dark thin lines inside the skin. Skin mask (masks.py) eroded 4 px, so the black '
             'outline, its anti-aliasing and the blue-grey rim band never count; hair, clothes, the head/neck and the '
             'front chest box are excluded. Line darkness D = grey closing (9 px ellipse) - luma; D > 25; skeleton '
             'components >= 12 px long with mean width <= 4 px (freckle dots rejected).')
    L.append('- At each skeleton pixel: Hessian normal, sub-pixel centre, a luma cross-section (bilinear, 0.1 px '
             'steps, +-7 px). Valid when both sides rise >= 20 levels to a clean skin plateau (no second line within '
             '0.8 px).')
    L.append('- **edge width** = 10-90 % rise distance from the core to the skin on each side (px). **FWHM** = width at '
             'half depth (px). **coverage width** = darkness area / (skin luma - ink luma): the stroke width a fully '
             'inked line would need to make that much darkness (px). **ink** = core colour of the darkest 15 % of the '
             'profiles with FWHM >= 1.6 px (the core pixel fully covered).')
    L.append('- Note: thin lines have no plateau, so FWHM and edge width depend on line width; a perfectly '
             'box-filtered edge measures 0.8-1.6 px depending on sub-pixel phase. Compare like with like '
             '(gate.py measures new strokes with the same code).\n')

    L.append('## Summary per image (all interior lines)\n')
    L.append('| image | profiles | ink RGB (full coverage) | ink luma | edge w median / p75 (px) | FWHM median / p90 | coverage w median / p90 | core luma median | depth median |')
    L.append('|---|---|---|---|---|---|---|---|---|')
    for r in allres:
        a = r['all']
        L.append(f"| {r['view']} {r['kind']} | {a.get('n', 0)} | {fmt_rgb(r['ink']['rgb']) if r['ink'] else '-'} | "
                 f"{r['ink']['L']:.0f} | {a.get('edge_w_median', float('nan')):.3f} / {a.get('edge_w_p75', float('nan')):.3f} | "
                 f"{a.get('fwhm_median', float('nan')):.2f} / {a.get('fwhm_p90', float('nan')):.2f} | "
                 f"{a.get('cov_w_median', float('nan')):.2f} / {a.get('cov_w_p90', float('nan')):.2f} | "
                 f"{a.get('core_L_median', float('nan')):.0f} | {a.get('depth_median', float('nan')):.0f} |")
    L.append('')
    L.append('### Gate reference (feet band y >= 2250 excluded: the regenerated feet are softer than the rest, D)\n')
    L.append('| image | profiles | edge w median / p75 | FWHM median / p90 | coverage w median / p90 | feet edge w median (n) |')
    L.append('|---|---|---|---|---|---|')
    for r in allres:
        a, f = r['ref'], r.get('feet', {})
        L.append(f"| {r['view']} {r['kind']} | {a.get('n', 0)} | {a['edge_w_median']:.3f} / {a['edge_w_p75']:.3f} | "
                 f"{a['fwhm_median']:.2f} / {a['fwhm_p90']:.2f} | {a['cov_w_median']:.2f} / {a['cov_w_p90']:.2f} | "
                 f"{f.get('edge_w_median', float('nan')):.3f} ({f.get('n', 0)}) |")
    L.append('')
    L.append('## Ink on tan vs pale skin (normal or multiply?)\n')
    L.append('| image | ink on tan | ink on pale | darkest-10 % core on tan (skin under it) | darkest-10 % core on pale (skin under it) | edge w tan / pale |')
    L.append('|---|---|---|---|---|---|')
    for r in allres:
        it, ip = r.get('ink_on_tan'), r.get('ink_on_pale')
        L.append(f"| {r['view']} {r['kind']} | {fmt_rgb(it['rgb']) if it else '-'} | {fmt_rgb(ip['rgb']) if ip else '-'} | "
                 f"{fmt_rgb(r.get('dark10_core_tan'))} ({fmt_rgb(r.get('dark10_skin_tan'))}) | "
                 f"{fmt_rgb(r.get('dark10_core_pale'))} ({fmt_rgb(r.get('dark10_skin_pale'))}) | "
                 f"{r['on_tan'].get('edge_w_median', float('nan')):.3f} / {r['on_pale'].get('edge_w_median', float('nan')):.3f} |")
    L.append('')
    L.append('## Taper (how the ends thin out)\n')
    L.append('Width along the line from the visible tip, as a fraction of the line\'s peak coverage width (median over '
             'all free line ends). "faint tip" = how far past the measurable end the line stays visible (D > 6). '
             '"peak position" = where along the line the widest point sits (0 = one end, 0.5 = middle).\n')
    hdr = None
    for r in allres:
        t = r.get('taper', {})
        if not t or not t.get('bins_px'):
            continue
        if hdr is None:
            hdr = '| image | ends | ' + ' | '.join(t['bins_px']) + ' | dist to 80 % (median, IQR) | faint tip | peak pos (IQR) |'
            L.append(hdr)
            L.append('|' + '---|' * (len(t['bins_px']) + 5))
        L.append(f"| {r['view']} {r['kind']} | {t['n_ends']} | " + ' | '.join('-' if v is None else f'{v:.2f}' for v in t['width_vs_dist_from_tip'])
                 + f" | {t['dist_to_80pct_peak_median']} {t['dist_to_80pct_peak_p25_p75']} | {t['faint_tip_px_median']} | "
                 f"{t['peak_position_median']} {t['peak_position_iqr']} |")
    L.append('')
    L.append('## Per view and band\n')
    for r in allres:
        L.append(f"### {r['view']} {r['kind']}\n")
        L.append('| band (y range) | profiles | ink RGB | edge w median / p75 | FWHM median | coverage w median / p90 | core luma median |')
        L.append('|---|---|---|---|---|---|---|')
        rng = {n: (a, b) for n, a, b in dl.BANDS}
        for name, st in r['bands'].items():
            L.append(f"| {name} {rng[name][0]}-{rng[name][1]} | {st['n']} | {fmt_rgb(st.get('ink_rgb'))} | "
                     f"{st['edge_w_median']:.3f} / {st['edge_w_p75']:.3f} | {st['fwhm_median']:.2f} | "
                     f"{st['cov_w_median']:.2f} / {st['cov_w_p90']:.2f} | {st['core_L_median']:.0f} |")
        L.append('')
        if r.get('lines'):
            L.append('Longest measured lines (bbox x0,y0,x1,y1; length px; peak coverage width; edge width; '
                     'core RGB 10th pct; on tan):\n')
            for ln in r['lines'][:10]:
                L.append(f"- {ln['bbox']} len {ln['length']}, peak w {ln['peak_cov_w']}, edge {ln['edge_w']}, "
                         f"core {fmt_rgb(ln['core_rgb_dark'])}, {'tan' if ln['on_tan'] else 'pale'}")
            L.append('')
    L.append('## Soft form shading, LOCAL (use these for shade items)\n')
    L.append('Relative to the local lit skin of the same class (tan or pale): local lit luma = 85th percentile of '
             'same-class skin in a 121 px window; depth d = 1 - L / L_lit. "drop per luma" = how much each channel '
             'falls per unit of luma drop (k_R, k_G, k_B; > 1 means that channel falls faster: a warm, reddish '
             'shadow). multiply colour M = 255 * (1 - k * d97): with defline\'s multiply shade at strength 1.0 it '
             'gives v14\'s deepest form shadow (d97); "typical strength" = median shaded depth / d97 (use about '
             'this strength for ordinary soft form shading). transition = 10-90 % width of shading edges (px), '
             'a guide for the feather radius (feather ~ transition / 1.7).\n')
    L.append('| image | class | lit RGB | shaded frac | d median (shaded) | d90 | d97 | drop per luma (R,G,B) | multiply colour M (s=1) | typical strength | transition px |')
    L.append('|---|---|---|---|---|---|---|---|---|---|---|')
    for r in allres:
        for cls in ('tan', 'pale'):
            s_ = (r.get('shading_local') or {}).get(cls)
            g_ = r['shading'].get(cls, {}).get('all', {})
            if not s_:
                continue
            L.append(f"| {r['view']} {r['kind']} | {cls} | {fmt_rgb(s_['lit_rgb'])} | {s_['frac_shaded']:.2f} | "
                     f"{s_['depth_p50_shaded']:.3f} | {s_['depth_p90']:.3f} | {s_['depth_p97']:.3f} | "
                     f"({', '.join(f'{v:.2f}' for v in s_['drop_per_luma'])}) | {fmt_rgb(s_['multiply_color'])} | "
                     f"{s_['strength_typical']:.2f} | {g_.get('transition_w_median')} |")
    L.append('')
    L.append('## Soft form shading, GLOBAL percentiles (context)\n')
    L.append('Per skin class, line-free skin (eroded 3 px, lines cleared 2 px, protect masks out). lit = mean RGB at '
             'the 80-90th luma percentile, mid = 25-35th, core = 3-8th. ratio = shade / lit per channel = the multiply '
             'factor. strength = 1 - luma ratio. "M at s=1" = multiply colour that gives the core shadow at strength 1. '
             '"M50" = multiply colour scaled so strength 1.0 darkens luma by 50 % (apply with strength = wanted luma '
             'drop / 0.5). transition = typical 10-90 % width of shading edges (px).\n')
    L.append('| image | class | lit RGB | mid ratio (strength) | core ratio (strength) | M at s=1 | M50 | transition px | highlight p99 |')
    L.append('|---|---|---|---|---|---|---|---|---|')
    for r in allres:
        for cls in ('tan', 'pale'):
            s = r['shading'].get(cls, {}).get('all')
            if not s:
                continue
            L.append(f"| {r['view']} {r['kind']} | {cls} | {fmt_rgb(s['lit_rgb'])} | "
                     f"({', '.join(f'{v:.2f}' for v in s['ratio_mid'])}) ({s['strength_mid']:.2f}) | "
                     f"({', '.join(f'{v:.2f}' for v in s['ratio_core'])}) ({s['strength_core']:.2f}) | "
                     f"{fmt_rgb(s['multiply_color_at_strength_1'])} | {fmt_rgb(s['multiply_color_M50'])} | "
                     f"{s['transition_w_median']} | {fmt_rgb(s['highlight_rgb_p99'])} |")
    L.append('')
    L.append('Per band (bare images), core ratio and strength:\n')
    L.append('| image | class | band | lit RGB | core ratio | strength core | mid strength | transition |')
    L.append('|---|---|---|---|---|---|---|---|')
    for r in allres:
        if r['kind'] != 'bare':
            continue
        for cls in ('tan', 'pale'):
            for name, s in r['shading'].get(cls, {}).items():
                if name == 'all':
                    continue
                L.append(f"| {r['view']} | {cls} | {name} | {fmt_rgb(s['lit_rgb'])} | "
                         f"({', '.join(f'{v:.2f}' for v in s['ratio_core'])}) | {s['strength_core']:.2f} | "
                         f"{s['strength_mid']:.2f} | {s['transition_w_median']} |")
    L.append('')
    L.append('## Outline (context, not an interior line)\n')
    L.append('| image | outline core RGB | outline width at luma<110 median / p90 |')
    L.append('|---|---|---|')
    for r in allres:
        o = r['outline']
        L.append(f"| {r['view']} {r['kind']} | {fmt_rgb(o['core_rgb_median'])} | {o['width_at_L110_median']} / {o['width_p90']} |")
    L.append('')
    with open(path, 'w') as f:
        f.write('\n'.join(L) + '\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--base')
    ap.add_argument('--out-json', default=dl.STYLE_JSON)
    ap.add_argument('--out-md', default=os.path.join(dl.HERE, 'STYLE.md'))
    ap.add_argument('--check-dir', default=os.path.join(dl.HERE, 'style_check'))
    a = ap.parse_args()
    if a.base:
        r, dbg = measure_image(a.base)
        print(json.dumps({k: v for k, v in r.items() if k not in ('lines',)}, indent=1, default=float))
        return
    os.makedirs(a.check_dir, exist_ok=True)
    allres = []
    for v in dl.VIEWS:
        for k in dl.KINDS:
            r, dbg = measure_image(dl.base_path(v, k), v, k)
            allres.append(r)
            check_image(dbg, os.path.join(a.check_dir, f'{v}_{k}_points.png'))
            print(f"{v} {k}: n={r['all'].get('n')} ink={fmt_rgb(r['ink']['rgb'])} "
                  f"edge={r['all'].get('edge_w_median'):.3f}/{r['all'].get('edge_w_p75'):.3f} "
                  f"fwhm={r['all'].get('fwhm_median'):.2f} cov={r['all'].get('cov_w_median'):.2f}")
    # global reference (pooled medians of the per-image gate references, feet excluded)
    ref = dict(
        ink_rgb=[round(float(np.median([r['ink']['rgb'][c] for r in allres])), 1) for c in range(3)],
        edge_w_median=round(float(np.median([r['ref']['edge_w_median'] for r in allres])), 3),
        edge_w_p75=round(float(np.median([r['ref']['edge_w_p75'] for r in allres])), 3),
        fwhm_median=round(float(np.median([r['ref']['fwhm_median'] for r in allres])), 2),
        cov_w_median=round(float(np.median([r['ref']['cov_w_median'] for r in allres])), 2),
        cov_w_p90=round(float(np.median([r['ref']['cov_w_p90'] for r in allres])), 2),
    )
    # pooled like-for-like edge reference per FWHM bin (from every image's profiles)
    pooled = []
    for b in range(len(dl.EDGE_BINS) - 1):
        num = sum((r['edge_by_fwhm'][b][0] or 0) * r['edge_by_fwhm'][b][1] for r in allres)
        den = sum(r['edge_by_fwhm'][b][1] for r in allres if r['edge_by_fwhm'][b][0] is not None)
        pooled.append([round(num / den, 3) if den else None, int(den)])
    ref['edge_bins_fwhm'] = dl.EDGE_BINS
    ref['edge_by_fwhm_pooled'] = pooled
    fb = next(r for r in allres if r['view'] == 'front' and r['kind'] == 'bare')
    ref['ink_crease_rgb'] = [round(v, 1) for v in fb['ink_on_pale']['rgb']]
    defaults = {}
    for r in allres:
        t = r.get('taper') or {}
        d80 = t.get('dist_to_80pct_peak_median') or 18.0
        sl = r.get('shading_local') or {}
        defaults[f"{r['view']}_{r['kind']}"] = dict(
            ink_rgb=[round(v, 1) for v in r['ink']['rgb']],
            # pow 0.65 ease reaches 80 % of the peak at 0.71 of the taper length
            taper_px=round(d80 / 0.71, 1), taper_shape='pow', taper_power=0.65,
            peak_w=round(float(r['ref'].get('cov_w_p90', 2.0)), 2),
            shade_tan=(sl.get('tan') or {}).get('multiply_color'),
            shade_pale=(sl.get('pale') or {}).get('multiply_color'),
        )
    data = dict(reference=ref, defaults=defaults, images={f"{r['view']}_{r['kind']}": r for r in allres})
    with open(a.out_json, 'w') as f:
        json.dump(data, f, indent=1, default=float)
    write_md(allres, a.out_md)
    print('reference', ref)
    print('wrote', a.out_json, a.out_md)


if __name__ == '__main__':
    main()
