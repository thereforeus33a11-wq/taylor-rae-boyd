"""fix2_hr.py: her-right repairs measured on the her-right images (paint ops for drive_hr.py).
Each f(ctx, k) returns a new float image. Strokes are fitted vector curves rendered supersampled (paint_hr)."""
import numpy as np
from scipy import ndimage as ndi

import paint_hr as pb
from common import luma, chroma, is_bandlike
from fix_hr import ink_of, remove_old, restroke, signed_side


def forearm_junction(ctx, k):
    """Butt (or shorts) contour meeting the forearm's back line: one continuous forearm line on top, the butt
    contour ends on it (T-junction); covers the stray dot and the 4 px step between the two re-inked runs."""
    img = ctx.img[k]
    ink = ink_of(ctx, k, 722, 960, 740, 990)
    pts = [(726.0, 962.0), (727.6, 972.0), (728.7, 982.0), (730.2, 992.0), (731.8, 1001.0), (733.2, 1010.0),
           (734.1, 1019.0), (734.8, 1027.0)]
    out, _, _ = pb.stroke(img, pts, [3.4, 3.5, 3.6, 3.7, 3.7, 3.6, 3.5, 3.4], ink)
    return out


def light_to_bg(ctx, k, img, box, thr=3.0):
    """pixels in box lighter than the background model by > thr with low chroma -> background (no ink touched)"""
    from common import bg_fill
    x0, y0, x1, y1 = box
    bgm = ctx.bgm[k]
    out = img.copy()
    sub = out[y0:y1, x0:x1]
    L = luma(sub)
    Lb = luma(bgm[y0:y1, x0:x1])
    m = (L > Lb + thr) & (chroma(sub) < 14)
    ys, xs = np.nonzero(m)
    if len(ys):
        sub[ys, xs] = bg_fill(bgm, ctx.noise[k], ys + y0, xs + x0, seed=3)
    out[y0:y1, x0:x1] = sub
    return out


def row_edge_fill(ctx, k, img, rows, x0, x1, ink, side="right"):
    """Per-row subpixel edge: for each (y, xr) the pixels x0..x1 right of xr (side='right') become ink with exact
    box coverage at the edge, pixels left of it background; a pixel already darker than the target keeps its value."""
    from common import bg_fill
    out = img.copy()
    ink = np.asarray(ink, np.float32)
    for y, xr in rows:
        xs = np.arange(x0, x1 + 1)
        cov = np.clip((xs + 0.5) - xr, 0, 1) if side == "right" else np.clip(xr - (xs - 0.5), 0, 1)
        bg = bg_fill(ctx.bgm[k], ctx.noise[k], np.full(len(xs), y), xs, seed=9).astype(np.float32)
        tgt = cov[:, None] * ink + (1 - cov[:, None]) * bg
        cur = out[y, x0:x1 + 1]
        keep = luma(cur) < luma(tgt)
        if side == "right":
            # stop at the existing line: pixels beyond its first dark pixel (right of xr) are left alone
            Lc = luma(cur)
            dd = (Lc < 60)
            dd2 = dd & np.concatenate([dd[1:], [False]])
            lt = np.nonzero((xs >= xr - 0.5) & ~dd)[0]
            st = lt[0] if len(lt) else len(xs)
            dk = np.nonzero((np.arange(len(xs)) > st) & dd2)[0]
            if len(dk):
                keep[dk[0]:] = True
        out[y, x0:x1 + 1] = np.where(keep[:, None], cur, tgt)
    return out


def waist_tips(ctx, k):
    """arm-waist gap: lighter-than-background specks at the slit's top are cleared (the bottom point keeps its v14
    drawing: the waistGap re-ink stops at y 860 and blends back into it)"""
    img = ctx.img[k].astype(np.float32).copy()
    base = ctx.base[k].astype(np.float32)
    # skin-coloured pixels the re-ink's corner join left on the slit's background side go back to v14 first
    sub, bsub = img[778:788, 794:802], base[778:788, 794:802]
    m = (chroma(sub) > 18) & (chroma(bsub) < 12) & (luma(sub) > 60)
    sub[m] = bsub[m]
    # the grey fringe in the slit's top point (v14's soft junction): background beyond the lines' own anti-aliasing
    from common import bg_fill
    x0, y0, x1, y1 = 795, 775, 803, 786
    sub = img[y0:y1, x0:x1]
    Ls = luma(sub)
    dk = ndi.distance_transform_edt(~(luma(img[y0 - 3:y1 + 3, x0 - 3:x1 + 3]) < 60))[3:-3, 3:-3]
    fr = (dk > 1.01) & (chroma(sub) < 14) & (Ls > 60)
    ys, xs = np.nonzero(fr)
    if len(ys):
        sub[ys, xs] = bg_fill(ctx.bgm[k], ctx.noise[k], ys + y0, xs + x0, seed=4)
    # the arm-side line's soft grey edge column just below the apex (x 796, rows 780-783) -> background
    for y in range(780, 784):
        if luma(img[y:y + 1, 796:797])[0, 0] > 110:
            img[y, 796] = bg_fill(ctx.bgm[k], ctx.noise[k], np.array([y]), np.array([796]), seed=6)[0]
    return light_to_bg(ctx, k, img, (793, 772, 806, 792))


def underbust_corner(ctx, k):
    """bare: the breast and belly outlines stop 4 px short of the underbust corner (two light gaps around the fold
    line): one continuous outline through the corner"""
    img = ctx.img[k]
    ink = ink_of(ctx, k, 984, 646, 992, 662)
    pts = [(991.4, 627.0), (990.1, 632.5), (988.9, 637.0), (987.7, 641.0), (986.9, 645.0), (986.7, 649.0),
           (987.0, 653.0), (987.8, 658.0)]
    out, _, _ = pb.stroke(img, pts, [3.0, 3.0, 3.1, 3.2, 3.2, 3.1, 3.0, 3.0], ink)
    return out


def vline_mons(ctx, k):
    """bare: one continuous V-line (groin crease) from the hip down to the crotch, merging into the thigh contour
    in a tapered junction (the old line had a 3 px cut and a 3.5 px sideways jump at y 1121); the light wedge
    between the mons contour and the V-line closes in a clean point."""
    img = ctx.img[k]
    ink = ink_of(ctx, k, 950, 1095, 972, 1175)
    # starts thin on the v14 line's faint upper run (no blunt start), the end stays inside the thigh contour
    pts = [(954.4, 1080.0), (954.5, 1087.0), (954.9, 1094.0), (955.7, 1100.0), (957.6, 1110.0), (959.8, 1120.0),
           (962.2, 1130.0), (964.5, 1140.0), (966.7, 1150.0), (968.6, 1160.0), (969.9, 1168.0), (970.3, 1176.0),
           (970.1, 1183.0)]
    wid = [1.1, 1.7, 2.0, 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.8, 3.1, 3.3, 3.0]
    # the zone stops short of the re-inked mons contour (its outer edge stays the monsB fitted curve)
    zone = pb.pmask(img.shape, "951,1086;958,1086;959,1094;962,1112;967,1126;970,1142;973.5,1152;972.5,1159;970.8,1165;"
                               "969.6,1168;966.5,1168;964,1160;960,1142;956,1124;952,1106")
    out = remove_old(img, zone, pts, dark=110)
    out, _, _ = pb.stroke(out, pts, wid, ink)
    return out


def tuft_restore(ctx, k):
    """bare: put back the v14 pubic-tuft wisps next to the mons contour that the band re-ink covered (spec E: soft
    cream wisps at the mons contour). Only wisp pixels, never over the new ink."""
    img = ctx.img[k]
    base = ctx.base[k]
    R, G, B = base[..., 0], base[..., 1], base[..., 2]
    Lb = luma(base)
    Lm = ndi.median_filter(Lb, size=7)
    zone = pb.pmask(img.shape, "958,1015;1000,1015;995,1060;988,1100;981,1140;976,1166;968,1166;960,1100")
    wisp = zone & (R > 200) & (G > 172) & (B > 110) & (R - B > 20) & (R - B < 110) & (Lb > Lm + 3)
    wisp = ndi.binary_opening(wisp, structure=np.ones((1, 1))) if False else wisp
    Lc = luma(img)
    near_ink = ndi.binary_dilation(Lc < 110, iterations=1)
    wisp &= ~near_ink
    # the wisps stop at the rim band's inner edge (the band stays one even strip along the contour)
    bandz = is_bandlike(img.astype(np.float32)) & ndi.binary_dilation(Lc < 110, iterations=6)
    wisp &= ~ndi.binary_dilation(bandz, iterations=1)
    out = img.copy()
    out[wisp] = base[wisp]
    return out


def hair_tip_trim(ctx, k):
    """The faint tail of the hair strand tip over the background just above the chest line (x 871-876, y 479-482)
    reads as a gap next to the line: fade it out sooner (herleft's fix, run on herright pixels, x' = 1663 - x)."""
    img = ctx.img[k].astype(np.float32).copy()
    bgm = ctx.bgm[k]
    L = luma(img)
    for y in range(478, 484):
        for x in range(870, 878):
            if L[y, x] > 90:
                w = float(np.clip((877 - x) / 2.0, 0, 1))
                img[y, x] = (1 - w) * img[y, x] + w * bgm[y, x]
    return img


def wedge_fill(ctx, k):
    """Near-background light pixels left in the small skin wedge where the buttock line meets the forearm line (old
    wide v14 band beyond the new tapered band) are refilled with the neighbouring skin."""
    img = ctx.img[k].astype(np.float32)
    bgm = ctx.bgm[k]
    W = pb.pmask(img.shape, "731,994;722,996;710,1006;699,1017;699,1026;731,1026")
    L = luma(img)
    C = img.max(-1) - img.min(-1)
    near = (np.abs(img - bgm).max(-1) < 14) & (C < 14) & (L > 150)
    lab, n = ndi.label(near[960:1040, 664:764])
    real = np.zeros_like(near)
    if lab[992 - 960, 691 - 664] > 0:
        real[960:1040, 664:764] = lab == lab[992 - 960, 691 - 664]
    bglike = W & near & ~ndi.binary_dilation(real, iterations=2)
    if not bglike.any():
        return img
    hole = ndi.binary_dilation(bglike, iterations=1) & W & (L > 150) & (C < 24)
    known = ndi.binary_dilation(W, iterations=6) & ~hole & (L > 120) & (C > 24)
    return pb.fill_hole(img.copy(), hole, known, grain=False)


# ------------------------------------------------------------------ far / near shin crossing (both)
FLAT = np.array([176, 185, 197], np.float32)


def _runs(Lrow, x0, thr=85.0):
    """dark runs (L < thr) in a luma row starting at x0: list of (left edge, right edge) with subpixel iso crossings"""
    out = []
    n = len(Lrow)
    x = 0
    while x < n:
        if Lrow[x] < thr:
            s = x
            while x < n and Lrow[x] < thr:
                x += 1
            e = x - 1
            xl = s - 0.5 if s == 0 else (s - 1) + (Lrow[s - 1] - thr) / max(Lrow[s - 1] - Lrow[s], 1e-3)
            xr = e + 0.5 if e == n - 1 else e + (Lrow[e] - thr) / max(Lrow[e] - Lrow[e + 1], 1e-3) * -1 + 1
            # right crossing between e (dark) and e+1 (light)
            if e < n - 1:
                xr = e + (thr - Lrow[e]) / max(Lrow[e + 1] - Lrow[e], 1e-3)
            out.append((x0 + xl, x0 + xr))
        else:
            x += 1
    return out


def _poly(ys, v, deg):
    ys = np.asarray(ys, float); v = np.asarray(v, float)
    m = ys.mean()
    c = np.polyfit(ys - m, v, deg)
    return lambda y: np.polyval(c, np.asarray(y, float) - m)


def _fit(ys, v, s):
    from scipy.interpolate import UnivariateSpline
    ys = np.asarray(ys, float)
    v = np.asarray(v, float)
    return UnivariateSpline(ys, v, k=3, s=s * len(ys))


SS = 8
SOFT = 0.0


def sstroke(img, pts, widths, color, ss=8, soft=None):
    """centred stroke; coverage optionally blurred by `soft` px (gaussian) so a near-axis edge reads evenly"""
    soft = SOFT if soft is None else soft
    Z, u = pb.dense_curve(pts)
    w = pb.width_profile(u, widths)
    cov, roi = pb._coverage(img.shape, Z, -w / 2, w / 2, ss)
    if soft > 0:
        cov = ndi.gaussian_filter(cov, soft)
    return pb._composite(img, cov, roi, color), cov, roi


def _band_paint(img, pts, d0, d1, cols):
    """ribbon along the LEFT normal at offsets d0..d1 (lists along the curve), per-pixel colour image `cols`"""
    Z, u = pb.dense_curve(pts)
    lo = pb.width_profile(u, d0)
    hi = pb.width_profile(u, d1)
    cov, roi = pb._coverage(img.shape, Z, np.minimum(lo, hi), np.maximum(lo, hi), SS)
    x0, y0, x1, y1 = roi
    return pb._composite(img, cov, roi, cols[y0:y1, x0:x1]), cov, roi


def _yblend(a, b, H, y0, y1, y2, y3):
    """b inside rows y1..y2, a outside y0..y3, smoothstep ramps between"""
    y = np.arange(H, dtype=float)
    up = np.clip((y - y0) / max(y1 - y0, 1), 0, 1)
    dn = np.clip((y3 - y) / max(y3 - y2, 1), 0, 1)
    t = np.minimum(up, dn)
    t = t * t * (3 - 2 * t)
    return a * (1 - t[:, None, None]) + b * t[:, None, None]


def shin_seam(ctx, k):
    """Near shin line (internal below the crossing) and far shin silhouette line between the knee re-ink (ends y 2040)
    and the shin / instep re-inks (start y 2080): one continuous fitted line each, with one even rim band (no band
    gap / blocky band start, no 1 px step at the seams). The crossing itself (y 2048-2062) keeps its v14 drawing.
    Both ends cross-fade into the neighbouring re-inks (same fitted geometry there, so no double edge)."""
    img = ctx.img[k].astype(np.float32)
    L = luma(img)
    H, W = L.shape
    ink = np.array(ink_of(ctx, "bare" if "bare" in ctx.img else k, 812, 2040, 840, 2120), np.float32)  # one ink for both kinds
    # ---- measure
    nY, nC, nW, fY, fC, fW, fE, fEY = [], [], [], [], [], [], [], []
    for y in range(2026, 2136):
        r = _runs(L[y, 806:850], 806)
        if not r:
            continue
        xl, xr = r[0]
        if 2 < xr - xl < 7:
            nY.append(y); nC.append(0.5 * (xl + xr)); nW.append(xr - xl)
        if y >= 2064 and len(r) > 1:
            xl2, xr2 = r[1]
            if 2 < xr2 - xl2 < 7 and xl2 - xr < 14:
                fY.append(y); fC.append(0.5 * (xl2 + xr2)); fW.append(xr2 - xl2); fE.append(xr2); fEY.append(y)
        elif 2049 <= y < 2064 and len(r) == 1 and xr - xl >= 4.5:
            fE.append(xr); fEY.append(y)  # merged crossing: its right edge is the far line's outer edge
    sN = _poly(nY, nC, 3)
    wN, wF = _poly(nY, nW, 1), _poly(fY, fW, 1)
    eF = _poly(fEY, fE, 3)
    hN = lambda y: float(np.clip(wN(y), 3.0, 4.2) / 2)
    hF = lambda y: float(np.clip(wF(y), 3.0, 4.2) / 2)
    sF = lambda y: eF(y) - np.clip(wF(y), 3.0, 4.2) / 2
    hN = lambda y: float(np.clip(wN(y), 3.0, 4.2) / 2)
    hF = lambda y: float(np.clip(wF(y), 3.0, 4.2) / 2)
    yy = np.mgrid[0:H, 0:W][0]
    # ================= near line pass (paint 2034..2130, blended in over 2038-2050 and out over 2110-2124)
    out = img.copy()
    ya, yb = 2034, 2130
    hole = np.zeros((H, W), bool); known = np.zeros((H, W), bool)
    for y in range(ya, yb + 1):
        c, h = float(sN(y)), hN(y)
        x = np.arange(int(c - h - 12), int(c + 1))
        d = (c - h) - x
        hole[y, x[(d > -1.2) & (d < 6.5)]] = True
        known[y, x[(d >= 7.0) & (d < 11.5)]] = True
    out = pb.fill_hole(out, hole, known, grain=False)
    ptsN = [(float(sN(y)), float(y)) for y in np.arange(ya - 3, yb + 3.1, 3.0)]
    hw = [hN(y) for _, y in ptsN]
    vtop = img[2036:2044, 806:822].reshape(-1, 3)
    vtop = vtop[(luma(vtop) > 175) & (chroma(vtop) < 22)]
    ctop = np.median(vtop, 0) if len(vtop) > 4 else FLAT
    t = np.clip((yy - 2044) / 14.0, 0, 1)[..., None]
    cols = (1 - t) * ctop + t * FLAT
    out, _, _ = _band_paint(out, ptsN, [h - 0.4 for h in hw], [h + 3.0 for h in hw], cols)
    out, _, _ = sstroke(out, ptsN, [2 * h for h in hw], ink)
    res = _yblend(img, out, H, 2038, 2050, 2110, 2124)
    # ================= far line pass (paint 2062..2130, blended in over 2064-2072 and out over 2110-2124)
    L2 = luma(res)
    out = res.copy()
    ya2, yb2 = 2052, 2130
    holeI = np.zeros((H, W), bool); knownI = np.zeros((H, W), bool); holeO = np.zeros((H, W), bool)
    for y in range(ya2, yb2 + 1):
        c, h = float(sF(y)), hF(y)
        cn, hn = float(sN(y)), hN(y)
        x = np.arange(int(cn), int(c + h + 5))
        din = (c - h) - x
        holeI[y, x[(din > -1.0) & (din < 5.0) & (x > cn + hn + 0.5)]] = True
        knownI[y, x[(din >= 5.5) & (x > cn + hn + 1.5)]] = True
        holeO[y, x[(x >= c) & (x <= c + h + 3.0)]] = True
    out = pb.fill_hole(out, holeI, knownI, grain=False)
    out = pb.bg_hole(out, holeO, ctx.bgm[k], ctx.noise[k])
    ptsF = [(float(sF(y)), float(y)) for y in np.arange(ya2 - 2, yb2 + 3.1, 3.0)]
    # just below the crossing the far line starts a little fuller (as the merged line above it is ~4 px) and eases
    # to its own weight by y 2092, so the weight does not drop by a whole pixel across the crossing
    hwF = [hF(y) + 0.25 * float(np.clip((2092.0 - y) / 28.0, 0, 1)) for _, y in ptsF]
    yF = np.array([p[1] for p in ptsF])
    bw = np.full(len(yF), 3.0)  # the rim band follows the silhouette: continuous from the crossing down
    out, _, _ = _band_paint(out, ptsF, [h - 0.4 for h in hwF], [h + b for h, b in zip(hwF, bw)],
                            np.broadcast_to(FLAT, out.shape))
    out, _, _ = sstroke(out, ptsF, [2 * h for h in hwF], ink)
    out, _, _ = sstroke(out, ptsN, [2 * h for h in hw], ink)  # the near line stays on top of the far band
    return _yblend(res, out, H, 2050, 2057, 2110, 2124)


def hand_join(ctx, k):
    """The hand-back line grows out of the forearm line's inner side as one continuous stroke (the separate forearm /
    hand re-inks left a cut at y 1000 and an old ink knot at x 729-732, y 993-999). The forearm's outer edge (the
    silhouette, x <= 728) and the buttock line (T junction) are not touched. (herleft's hand_join, mirrored.)"""
    import fix_hr as F
    img = ctx.img[k]
    ink = F.ink_of(ctx, k, 727, 1004, 737, 1016)
    pts = [(733.0, 1015.0), (732.95, 1009.0), (732.5, 1003.0), (731.6, 997.5), (730.3, 992.0), (729.1, 987.0),
           (728.4, 982.0)]
    return F.restroke(img, pts, [3.35, 3.35, 3.4, 3.45, 3.55, 3.65, 3.7],
                      zone_poly="737,984;728.4,984;728.4,998;729.4,1001;729.6,1013;737,1013", color=ink)


def underbust_corner2(ctx, k):
    """The breast outline (ends y 637) and the belly outline (starts y 646) met the underbust fold only through grey
    (two light breaks at y 638-640 and 643-645). One fitted stroke runs through the corner along both lines' own
    centres, composited darker-only and only over y 634-650 (ramped), so the lines it joins keep their width."""
    img = ctx.img[k].astype(np.float32)
    ink = np.array(ink_of(ctx, "bare" if "bare" in ctx.img else k, 984, 646, 992, 662), np.float32)
    pts = [(992.6, 625.0), (991.5, 628.0), (990.0, 632.0), (988.75, 636.0), (987.6, 639.5), (986.8, 642.5), (986.6, 646.0),
           (986.7, 649.0), (987.1, 652.0), (987.7, 655.0)]
    st, _, _ = sstroke(img.copy(), pts, [3.0, 3.0, 3.0, 3.0, 3.05, 3.1, 3.1, 3.1, 3.1, 3.1], ink)
    H = img.shape[0]
    y = np.arange(H, dtype=float)
    t = np.minimum(np.clip((y - 633.0) / 4.0, 0, 1), np.clip((650.0 - y) / 4.0, 0, 1))
    t = (t * t * (3 - 2 * t))[:, None]
    Ls, Li = luma(st), luma(img)
    wgt = t * (Ls < Li)
    wgt[:, :978] = 0
    wgt[:, 996:] = 0
    return img + wgt[..., None] * (st - img)


def nipple_join(ctx, k):
    """Bare: where the nipple's top contour joins the chest line (x 990-995, y 569-572) the two re-inks overlapped
    one pixel off, leaving an ink nub on the inner side with a light pixel beside it inside the line (a notch) and a
    short thin spot just below. Local anti-alias nudges so the inner edge steps evenly (row 570: 990.5, 571: 993.5,
    572: 995.6) and the line keeps one width through the join."""
    img = ctx.img[k].astype(np.float32).copy()
    ink = np.array([20.0, 11.0, 14.0], np.float32)
    for x, y, a, sk in [(993, 571, 0.5, (206, 136, 115)), (994, 571, 1.0, (206, 136, 115)),
                        (990, 569, 0.75, (206, 144, 121)), (995, 572, 0.25, (194, 128, 108))]:
        img[y, x] = np.array(sk, np.float32) * (1 - a) + ink * a
    return img


def apex_nudge(ctx, k):
    """Waist slit's top apex (x 797-806, y 778-783): a left-over patch of the v14 white rim band floated in the skin
    beside the apex (the new band tapers to nothing there), the torso line swelled to ~3.6 px right at the apex, and
    its gap-side edge had a small S-kink (bulge at y 781, dent at y 783). Patch to the local skin; local anti-alias
    nudges so the line keeps one width and the gap-side edge runs as one smooth curve into the apex."""
    img = ctx.img[k].astype(np.float32).copy()
    ink = np.array([20.0, 11.0, 14.0], np.float32)
    bg = np.array([200.0, 200.0, 201.0], np.float32)
    for y, xs in [(779, [805, 806]), (780, [803, 804, 805, 806])]:
        sk = img[y, 808:811].mean(0)
        for x in xs:
            img[y, x] = sk
    sk = np.array([170.0, 115.0, 100.0], np.float32)   # the skin beside the apex (luma ~130)
    for x, y, a in [(801, 778, 0.05), (801, 779, 0.4), (801, 780, 0.6), (802, 781, 0.75)]:
        img[y, x] = sk * (1 - a) + ink * a
    for x, y, a in [(798, 781, 0.25), (800, 783, 0.5)]:
        img[y, x] = bg * (1 - a) + ink * a
    return img


def instep_nudge(ctx, k):
    """Bare far-foot instep (x 944-945, y 2273): where the far-ankle rim band ends, one band pixel cut into the line's
    inner edge (a 1 px notch) with a grey dot beside it. Both become the line's own ink / anti-alias."""
    img = ctx.img[k].astype(np.float32).copy()
    ink = np.array([20.0, 11.0, 14.0], np.float32)
    band = np.array([176.0, 185.0, 197.0], np.float32)
    for x, y, a in [(944, 2273, 0.3), (945, 2273, 0.85)]:
        img[y, x] = band * (1 - a) + ink * a
    return img


def arm_side_restore(ctx, k):
    """Waist slit, arm side (x 783-797, y 778-858): the arm-side re-ink (waistGapL) also wiped what lies just inside
    the arm line: the arm's thin diagonal fold line (x 785 -> 792, y 780-820, merging into the contour) and its light
    rim strip beside the contour, leaving a dull grey smear. Those are real drawing: the v14 pixels come back left
    of the re-inked line (the line itself and its gap side keep the re-ink)."""
    img = ctx.img[k].astype(np.float32).copy()
    base = ctx.base[k].astype(np.float32)
    L = luma(img)
    Lb = luma(base)
    for y in range(778, 859):
        row = L[y, 784:801]
        core = np.nonzero(row < 60)[0]
        if not len(core):
            continue
        xl = 784 + int(core[0])
        img[y, 783:xl - 1] = base[y, 783:xl - 1]
        x = xl - 1
        if abs(Lb[y, x] - L[y, x]) < 60:
            img[y, x] = base[y, x]
    return img


STRIP = False
NAIL_GAP = 2


def toe_interior_restore(ctx, k):
    """Bare toes (far toe x 925-1016, y 2276-2322; near toes x 880-1012, y 2326-2396): the toe re-inks' residue fill
    also wiped what lies inside the toe outline: the toenails, the toes' light underside strip and parts of the toe
    separations, leaving dull smears and dark blotches along the inside of the line. The v14 interior comes back
    everywhere inside the toe except on the re-inked outline (core + 2 px) and where v14's own old outline ran; the
    v14 light underside strip comes back right up to the re-inked line."""
    img = ctx.img[k].astype(np.float32).copy()
    base = ctx.base[k].astype(np.float32)
    L, Lb = luma(img), luma(base)
    bg_new = (np.abs(img - ctx.bgm[k]).max(-1) < 8) & (chroma(img) < 10)
    bg_old = (np.abs(base - ctx.bgm[k]).max(-1) < 8) & (chroma(base) < 10)
    near_new = ndi.binary_dilation(bg_new, iterations=7)
    newline = ndi.binary_dilation((L < 80) & near_new, iterations=4)
    near_old = ndi.binary_dilation(bg_old, iterations=3)
    oldline = ndi.binary_dilation((Lb < 120) & near_old, iterations=1)
    inside = ndi.binary_erosion(~bg_new, iterations=2)
    R = np.zeros(L.shape, bool)
    R[2276:2322, 925:1016] = True
    R[2326:2396, 880:1012] = True
    m = R & inside & ~newline & ~oldline & ~bg_old
    # the toenail strokes themselves (v14 ink inside the toe) come back closer to the outline (2 px from its core)
    core = (L < 80) & near_new
    nails = R & inside & (Lb < 125) & ~oldline & ~bg_old & ~ndi.binary_dilation(core, iterations=NAIL_GAP)
    nails = ndi.binary_dilation(nails, iterations=1) & R & inside & ~oldline & ~ndi.binary_dilation(core, iterations=NAIL_GAP)
    m |= nails
    # the toes' light underside strip (v14 rim light) right above the re-inked line comes back too, up to the line's
    # own anti-alias, so the line's inner edge is the clean fitted one instead of a blotchy residue fill
    strip = R & is_bandlike(base) & (L >= 95) & ~bg_new & (Lb > L)
    if STRIP:
        m |= strip
    img[m] = base[m]
    return img
