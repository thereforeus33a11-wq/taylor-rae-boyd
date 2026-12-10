"""fix_back.py: hand-placed junction / shape repairs for the back view, used as driver 'paint' ops.

Each public function f(ctx, k) returns a new float image for kind k ('bare' / 'clothed').
Strokes are fitted vector curves rendered supersampled (paint_back); old ink in a zone is removed with a
side-split membrane fill (each side of the new line filled from its own side) before the new line is drawn.
"""
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

import paint_back as pb
from common import is_bandlike, luma, chroma

INK = (14, 8, 9)
BAND_SH = (176, 185, 198)
BAND_LT = (197, 206, 217)


def signed_side(shape, pts, mask):
    """Signed normal distance of the mask pixels to the dense curve through pts (left normal positive)."""
    Z, _ = pb.dense_curve(pts)
    t, n = pb._frame(Z)
    ys, xs = np.nonzero(mask)
    P = np.column_stack([xs, ys]).astype(float)
    _, k = cKDTree(Z).query(P)
    d = ((P - Z[k]) * n[k]).sum(1)
    out = np.zeros(shape[:2])
    out[ys, xs] = d
    return out


def remove_old(img, zone, pts, dark=85, extra=None, ring=3, grain=False):
    """Fill old ink inside `zone` (core luma < dark plus its anti-aliased fringe) and `extra` pixels, each side of the
    new curve from its own side. Hole parts with no clean neighbour on their side are left as they are."""
    L = luma(img)
    core = zone & (L < dark)
    clean_ref = zone & ~ndi.binary_dilation(L < dark, iterations=2)
    Lref = np.median(L[clean_ref]) if clean_ref.any() else 180.0
    fringe = ndi.binary_dilation(core, iterations=1) & zone & (L < Lref - 18)
    hole = core | fringe
    if extra is not None:
        hole |= extra & zone
    if not hole.any():
        return img
    big = ndi.binary_dilation(zone, iterations=ring + 2)
    sd = signed_side(img.shape, pts, big)
    known = big & ~hole & ~ndi.binary_dilation(L < dark, iterations=1)
    out = img.astype(np.float32).copy()
    for s in (-1, 1):
        hs = hole & ((sd < 0) if s < 0 else (sd >= 0))
        ks = known & ((sd < 0) if s < 0 else (sd >= 0))
        if not (hs.any() and ks.any()):
            continue
        lab, n = ndi.label(hs, structure=np.ones((3, 3)))
        touch = ndi.binary_dilation(ks, structure=np.ones((3, 3)))
        okl = np.zeros(n + 1, bool)
        okl[np.unique(lab[touch & hs])] = True
        okl[0] = False
        hs = okl[lab]
        if hs.any():
            out = pb.fill_hole(out, hs, ks, grain=grain)
    return out


def restroke(img, pts, widths, zone_poly=None, zone=None, color=INK, dark=125, extra=None, cap=False):
    if zone is None:
        zone = pb.pmask(img.shape, zone_poly)
    out = remove_old(img, zone, pts, dark=dark, extra=extra)
    out, _, _ = pb.stroke(out, pts, widths, color, cap=cap)
    return out


def ink_of(ctx, k, x0, y0, x1, y1):
    sub = ctx.img[k][y0:y1, x0:x1].reshape(-1, 3)
    L = luma(sub)
    d = sub[L <= np.percentile(L, 3)]
    return tuple(np.median(d, 0)) if len(d) else INK


# ------------------------------------------------------------------ shoulder / hair junctions (bare)
def grad_ribbon(img, pts, d0, d1, colA, colB, xa, xb):
    """Band strip whose colour goes from colA (x <= xa) to colB (x >= xb)."""
    Z, u = pb.dense_curve(pts)
    lo = pb.width_profile(u, d0)
    hi = pb.width_profile(u, d1)
    cov, roi = pb._coverage(img.shape, Z, np.minimum(lo, hi), np.maximum(lo, hi), 4)
    x0, y0, x1, y1 = roi
    xs = np.arange(x0, x1, dtype=np.float32)
    t = np.clip((xs - xa) / float(xb - xa), 0, 1)
    t = t * t * (3 - 2 * t)
    col = (np.asarray(colA, np.float32)[None, :] * (1 - t[:, None]) + np.asarray(colB, np.float32)[None, :] * t[:, None])
    col = np.broadcast_to(col[None], (y1 - y0, x1 - x0, 3))
    return pb._composite(img, cov, roi, col)


def shoulder_L(ctx, k):
    img = ctx.img[k]
    ink = ink_of(ctx, k, 600, 430, 700, 470)
    # starts on the arm line (measured centres x 633-648) so the join has no waist
    pts = [(633, 466.4), (636, 463.0), (640, 459.1), (644, 456.0), (648, 453.4), (656, 449.1), (664, 445.9), (674, 443.2),
           (686, 440.6), (698, 438.6), (708, 437.2), (712.5, 436.8)]
    zone = pb.pmask(img.shape, "642,452;662,439;712,430;722,431;722,442;712,442;700,445;680,449;662,454;645,465;637,464")
    # keep the hair-mass edge line (diagonal at x~708-716) and the lock line: protect them from removal
    # r1: only the hair-mass edge line itself (x ~713-717) is kept; the old shoulder line's AA left of it is removed
    keepz = pb.pmask(img.shape, "713,428;718,428;718,447;713,447")
    keepz |= pb.pmask(img.shape, "709.0,422;712.8,422;707.9,436.0;704.0,436.0")   # the lock's diagonal line
    keepz |= pb.pmask(img.shape, "672,428;684,428;680,440;673,441")
    L = luma(img)
    # r1: (no 'overshoot' removal: there is none in v14, and it cut the hair edge line at y 431-441)
    out = remove_old(img, zone & ~keepz, pts)
    # band: continues the arm's shadow band (SH) and lightens toward the top of the shoulder, tapering into the hair
    out = grad_ribbon(out, [(636, 463.0), (644, 456.0), (656, 449.1), (664, 445.9), (674, 443.2), (686, 440.6), (698, 438.6),
                            (706, 437.4)],
                      [1.6, 1.6, 1.6, 1.6, 1.5, 1.5, 1.4, 1.3], [10.0, 9.5, 8.6, 7.8, 6.6, 5.0, 3.0, 1.6],
                      BAND_SH, (200, 210, 221), 660, 690)
    out, _, _ = pb.stroke(out, pts, [3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.6, 3.4, 3.1, 2.8, 2.4, 2.1], ink)
    return out


def shoulder_R(ctx, k):
    img = ctx.img[k]
    ink = ink_of(ctx, k, 990, 430, 1060, 480)
    # right to left: from the arm line (measured centres x 1029-1041) over the shoulder to the hair mass edge
    # r1: ends ON the hair-mass edge line (centre x ~970.5), no overshoot into the hair
    pts = [(1041, 463.5), (1037, 459.8), (1033, 457.03), (1026, 452.9), (1018, 448.7), (1010, 445.4), (1000, 442.6), (990, 440.5),
           (980, 438.8), (974, 438.0), (970.5, 437.6)]
    zone = pb.pmask(img.shape, "968,433;1000,437;1020,443;1038,453;1036,464;1020,456;996,455;980,446;968,444")
    keepz = pb.pmask(img.shape, "962,428;970,428;972,446;964,446")      # hair mass edge line
    keepz |= pb.pmask(img.shape, "985,418;995,418;1001,440;993,440")    # strand edge above the shoulder
    L = luma(img)
    B = is_bandlike(img)
    specks = pb.pmask(img.shape, "980,443;1010,447;1010,457;980,451") & (B | (L > 215))
    out = remove_old(img, zone & ~keepz, pts, extra=specks)
    # lit band continuing the arm's band and tapering in toward the hair (skin side = negative offsets here)
    out, _, _ = pb.ribbon(out, [(1037, 459.8), (1026, 452.9), (1018, 448.7), (1010, 445.4), (1000, 442.6), (990, 440.5),
                                (980, 438.8), (972, 437.8)],
                          [-1.6, -1.6, -1.5, -1.5, -1.4, -1.3, -1.2, -1.1], [-7.6, -7.4, -7.2, -7.0, -6.0, -4.4, -2.8, -1.4],
                          BAND_LT)
    out, _, _ = pb.stroke(out, pts, [2.9, 3.1, 3.3, 3.5, 3.4, 3.3, 3.1, 2.8, 2.5, 2.2, 2.0], ink)
    # r1: the strand edge above the shoulder runs down onto the shoulder line (no gap, no hook): background on its
    # right restored, then one tapered stroke from the v14 line (measured centres) into the shoulder line
    bgm = ctx.bgm[k]
    sp = [(997.3, 428.0), (998.5, 432.0), (999.7, 436.0), (1000.8, 440.0), (1001.6, 442.4)]
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    xc = np.interp(yy.astype(float), [p[1] for p in sp], [p[0] for p in sp])
    right = (yy >= 433) & (yy <= 441) & (xx >= xc + 1.0) & (xx <= 1008) & (yy < 440.5 + (xx - 990) * 0.21 - 1.6)
    out = out.copy()
    out[right] = bgm[right]
    out, _, _ = pb.stroke(out, sp, [2.3, 2.3, 2.4, 2.5, 2.6], ink)
    return out


# ------------------------------------------------------------------ feet (bare)
def _foot_stroke(img, ink, xs, poly):
    zone = pb.pmask(img.shape, poly)
    pts = [(xs[0], 2387.0), (xs[1], 2368.0), (xs[2], 2349.0)]
    out = remove_old(img, zone, pts)
    out, _, _ = pb.stroke(out, pts, [2.3, 1.5, 0.6], ink)
    return out


def foot_strokes(ctx, k):
    img = ctx.img[k]
    ink = ink_of(ctx, k, 640, 2390, 720, 2410)
    out = _foot_stroke(img, ink, (724.6, 724.3, 723.9), "717,2334;732,2334;732,2381;727,2384;717,2384")
    out = _foot_stroke(out, ink, (928.4, 928.7, 929.1), "921,2334;936,2334;936,2384;926,2384;921,2381")
    return out


def achilles_soften(ctx, k):
    """Soften the hard vertical edge of the shade stripe down her right Achilles / heel (x ~950)."""
    img = ctx.img[k].astype(np.float32)
    zone = pb.pmask(img.shape, "943,2140;957,2140;958,2392;942,2392")
    L = luma(img)
    ok = zone & (L > 125)
    bl = np.stack([ndi.gaussian_filter(img[..., c], (0.6, 3.2)) for c in range(3)], -1)
    # weight: full in the middle of the zone, fading to 0 at its sides
    yy, xx = np.nonzero(zone)
    w = np.zeros(img.shape[:2], np.float32)
    w[yy, xx] = np.clip(1 - np.abs(xx - 950.0) / 7.0, 0, 1)
    w = np.where(ok, w, 0)[..., None]
    return img * (1 - w) + bl * w


# ------------------------------------------------------------------ crotch closure (bare)
def crotch_closure(ctx, k):
    """Replace the stiff Y + darker diamond under the cleft by a small soft rounded closure: the cleft tapers out,
    two short thin tapered soft shading strokes curve down into the corners, soft multiply shading between them."""
    img = ctx.img[k].astype(np.float32)
    H, W_ = img.shape[:2]
    L = luma(img)
    ink = ink_of(ctx, k, 820, 1150, 840, 1195)
    # 1. remove the lower cleft + Y arms + diamond (zone above the gap arch, below y 1188)
    zone = pb.pmask(img.shape, "823,1186;835,1186;850,1226;846,1229;812,1229;808,1226")
    arch = ndi.binary_dilation(L < 85, iterations=0)
    hole = zone.copy()
    # keep a 1 px margin above the arch line: only remove pixels at least 2 px above the arch ink
    yy, xx = np.mgrid[0:H, 0:W_]
    archline = (L < 85) & (yy >= 1227) & (yy <= 1236)
    hole &= ~ndi.binary_dilation(archline, iterations=2)
    for tp in ("808,1219;817,1219;817,1227;808,1227", "841,1219;850,1219;850,1227;841,1227"):
        hole |= pb.pmask(img.shape, tp) & (L < 160) & (yy <= 1227)
    known = ndi.binary_dilation(hole, iterations=6) & ~hole & ~ndi.binary_dilation(L < 90, iterations=1)
    out = pb.fill_hole(img, hole, known, grain=True)
    # 2. soft multiply shading of the closure (darker toward the bottom centre, round falloff)
    cx, cy = 829.0, 1229.0
    r = np.hypot((xx - cx) / 17.0, (yy - cy) / 24.0)
    sh = np.clip(1 - r, 0, 1) ** 1.6 * (yy < 1230)
    mult = 1 - 0.16 * sh
    tint = np.stack([mult, mult * 0.985, mult * 0.975], -1)
    out = out * np.where((sh > 0)[..., None], tint, 1.0)
    # 3. cleft end: re-ink the last part of the cleft (measured centre line) with a taper ending at y ~1206
    Lo = luma(img)
    cps = []
    for yv in (1150, 1158, 1166, 1174):
        row = Lo[yv, 820:840]
        j = int(np.argmin(row))
        if 0 < j < len(row) - 1:
            a_, b_, c_ = row[j - 1], row[j], row[j + 1]
            den = a_ - 2 * b_ + c_
            j = j + (0.5 * (a_ - c_) / den if den > 1e-6 else 0)
        cps.append((820 + j, yv))
    cps = np.array(cps, float)
    slope = np.polyfit(cps[:, 1], cps[:, 0], 1)
    cpts = [tuple(cps[0]), tuple(cps[1]), tuple(cps[2]), tuple(cps[3])] + \
           [(float(np.polyval(slope, yv)), yv) for yv in (1184, 1194)] + [(float(np.polyval(slope, 1204)), 1204.0)]
    cz = pb.pmask(img.shape, "821,1160;838,1160;838,1192;821,1192")
    out = remove_old(out, cz, cpts)
    out, _, _ = pb.stroke(out, cpts, [2.4, 2.4, 2.3, 2.2, 1.7, 1.0, 0.4], ink)
    # 4. two thin tapered soft shading strokes bowing outward into the corners (semi-transparent warm brown)
    brown = np.array([138.0, 80.0, 64.0])
    for pts in ([(828.4, 1199), (823.6, 1206.5), (818.4, 1213.8), (813.9, 1221.2), (810.8, 1229.0)],
                [(830.6, 1199), (835.4, 1206.5), (840.6, 1213.8), (845.1, 1221.2), (848.2, 1229.0)]):
        o2, cov, roi = pb.stroke(out, pts, [0.4, 1.4, 2.0, 2.1, 1.7], brown)
        x0, y0, x1, y1 = roi
        a = (0.62 * cov)[..., None]
        sub = out[y0:y1, x0:x1]
        out[y0:y1, x0:x1] = sub * (1 - a) + brown * a
    return out


# ------------------------------------------------------------------ background repairs
def gap_fill(ctx, k):
    """Background enclosed by the separated left hair lock: exact background up to the lines' own AA edge;
    blue-grey specks inside removed."""
    img = ctx.img[k]
    L = luma(img)
    C = chroma(img)
    region = pb.pmask(img.shape, "668,228;706,228;706,362;668,362")
    cand = region & (L > 150) & (C < 26)
    lab, n = ndi.label(cand)
    seed = lab[300, 686]
    if seed == 0:
        return img
    comp = lab == seed
    comp = ndi.binary_fill_holes(comp) & region
    # keep the 1 px anti-aliased edge of each line: only pixels not adjacent to clearly dark ink
    nearink = ndi.binary_dilation(L < 110, iterations=1)
    hole = comp & ~nearink
    return pb.bg_hole(img, hole, ctx.bgm[k], ctx.noise[k], seed=21)


def bg_specks(ctx, k):
    """Isolated specks / wisps on the background (listed in the census)."""
    img = ctx.img[k]
    out = img
    bgm = ctx.bgm[k]
    dev = np.abs(img - bgm).max(-1)
    for poly in ("427,1277;436,1277;436,1286;427,1286",):    # speck beside her left fingers     # speck beside her left fingers
        m = pb.pmask(img.shape, poly) & (dev > 3.0)
        # do not touch real lines: only pixels not 4-connected to a long dark stroke
        lab, n = ndi.label(m, structure=np.ones((3, 3)))
        for j in range(1, n + 1):
            comp = lab == j
            if comp.sum() <= 40:
                out = pb.bg_hole(out, comp, bgm, ctx.noise[k], seed=31)
    return out


def new_dark_specks(ctx, k):
    """Tiny isolated dark specks that earlier ops left in places that were light in v14: put the v14 pixels back."""
    img = ctx.img[k]
    base = ctx.base[k]
    Lc, Lb = luma(img), luma(base)
    lab, n = ndi.label(Lc < 100, structure=np.ones((3, 3)))
    if n == 0:
        return img
    sizes = ndi.sum(np.ones_like(Lc), lab, np.arange(1, n + 1))
    out = img.copy()
    for j in np.nonzero(sizes <= 30)[0] + 1:
        m = lab == j
        if not ctx.chg[k][m].any() or (Lb[m] > 140).mean() < 0.5:
            continue
        m = ndi.binary_dilation(m, iterations=1) & (Lb > 120)
        out[m] = base[m]
    return out


# ------------------------------------------------------------------ feet: interior restore + medial heel line (bare)
def restore_interior(ctx, k, img, poly, inkdark=100, extra_hole=None, known_max_luma=None):
    """Inside `poly` (kept clear of the current lines), put back the v14 interior pixels and fill what was v14 ink
    (or is new interior) by membrane interpolation from them; the current lines and their AA are never touched."""
    base = ctx.base[k]
    Lc, Lb = luma(img), luma(base)
    S = pb.pmask(img.shape, poly) & ~ndi.binary_dilation(Lc < inkdark, iterations=1)
    bgdev = np.abs(img - ctx.bgm[k]).max(-1)
    S &= bgdev > 6
    base_int = ~ndi.binary_dilation(Lb < inkdark, iterations=1) & (np.abs(base - ctx.bgm[k]).max(-1) > 6)
    out = img.astype(np.float32).copy()
    rest = S & base_int
    out[rest] = base[rest]
    hole = S & ~base_int
    if extra_hole is not None:
        hole |= extra_hole
    if hole.any():
        ring = ndi.binary_dilation(S, iterations=2) & ~S & ~ndi.binary_dilation(Lc < inkdark, iterations=1) & (bgdev > 6)
        known = (rest | ring) & ~hole
        if known_max_luma is not None:
            known &= luma(out) < known_max_luma
        out = pb.fill_hole(out, hole, known, grain=False)
    return out


FOOT_L_JUNC = [(714, 2400), (717.5, 2396), (721, 2392), (723.8, 2388), (726.8, 2385.5), (730, 2383.3), (733.5, 2381.0),
               (737, 2378.5), (740.5, 2376), (743, 2373), (745, 2370)]
FOOT_R_JUNC = [(938.5, 2400), (935.5, 2396), (932.5, 2392), (930, 2388), (927.2, 2385.5), (924, 2383.3), (920.5, 2381),
               (917, 2378.6), (913.5, 2376), (911, 2373), (909.5, 2370)]


def _shift(pts, dy):
    return [(x, y + dy) for x, y in pts]


def medial_redo(ctx, k):
    img = ctx.img[k]
    ink = ink_of(ctx, k, 640, 2390, 720, 2410)
    # left foot: interior between the old heel stroke and the medial lobe, down to the junction line's centre
    jl = _shift(FOOT_L_JUNC[2:10], 0.6)[::-1]
    polyL = [(716, 2336), (731, 2336), (735, 2340), (738, 2346), (740, 2352), (741, 2360), (741, 2368), (740, 2372)] + jl + \
        [(716, 2392.5)]
    # old junction line left above the new one (it sat ~1-2 px higher): band between the new centre and 4.5 px above
    J = pb.pmask(img.shape, _shift(FOOT_L_JUNC[3:10], -4.5) + _shift(FOOT_L_JUNC[3:10], 0.6)[::-1])
    J &= luma(img) < 175
    out = restore_interior(ctx, k, img, polyL, extra_hole=J)
    jr = _shift(FOOT_R_JUNC[2:10], 0.6)[::-1]
    polyR = [(921, 2336), (936, 2336), (936, 2392.5)] + jr[::-1][::-1][:0] + _shift(FOOT_R_JUNC[2:10], 0.6) + \
        [(915, 2374), (913.5, 2371), (912.5, 2366), (912.5, 2358), (913, 2352), (914, 2348), (916, 2344), (918, 2340), (920, 2338)]
    out = restore_interior(ctx, k, out, polyR)
    # the silhouette through the junction: one smooth full-weight line from the heel into the medial lobe
    out, _, _ = pb.stroke(out, FOOT_L_JUNC, 3.25, ink)
    out, _, _ = pb.stroke(out, FOOT_R_JUNC, 3.25, ink)
    # medial heel line: leaves the junction along the heel line and tapers up (v14 centre line, measured)
    sl = [(725.4, 2387.6), (726.9, 2382), (727.1, 2376), (726.7, 2370), (726.0, 2364), (725.2, 2358), (724.2, 2352), (723.2, 2347),
          (722.2, 2342)]
    out, _, _ = pb.stroke(out, sl, [3.0, 2.6, 2.3, 2.1, 1.9, 1.6, 1.25, 0.9, 0.45], ink)
    sr = [(927.6, 2387.6), (925.4, 2382), (924.2, 2376), (924.1, 2370), (924.3, 2364), (924.5, 2360), (924.9, 2356), (925.4, 2352),
          (926.0, 2348), (927.0, 2342)]
    out, _, _ = pb.stroke(out, sr, [3.0, 2.6, 2.3, 2.15, 2.0, 1.8, 1.6, 1.3, 0.95, 0.45], ink)
    return out


def lateral_seam(ctx, k):
    """Left foot lateral lobe: the pale stripe gets its rounded v14 end back; no seam where the old line was."""
    img = ctx.img[k]
    poly = [(615, 2354), (636, 2354), (636, 2382.5), (630, 2382.5), (617, 2382.2), (614, 2381), (612, 2379), (610, 2376), (609, 2370),
            (610, 2362), (612, 2358)]
    return restore_interior(ctx, k, img, poly, known_max_luma=165)


def restore_v14_inside(ctx, k, opname, poly, keep_dil=2):
    """Put the v14 interior (shading, internal lines) back inside `poly`, away from the new line of op `opname`;
    old outline ink left inside (if the line moved out) is filled from its neighbours instead."""
    img = ctx.img[k]
    base = ctx.base[k]
    zone = ctx.zones[k].get(opname)
    if zone is None:
        return img
    keep = ndi.binary_dilation(zone, iterations=keep_dil) if keep_dil > 0 else zone
    S = pb.pmask(img.shape, poly) & ~keep & (np.abs(img - ctx.bgm[k]).max(-1) > 6)
    old_line = ndi.binary_dilation(zone, iterations=6) & (luma(base) < 120)
    old_line = ndi.binary_dilation(old_line, iterations=1) & S
    out = img.astype(np.float32).copy()
    rest = S & ~old_line
    out[rest] = base[rest]
    if old_line.any():
        out = pb.fill_hole(out, old_line, rest, grain=False)
    return out


def sleeve_L_restore(ctx, k):
    return restore_v14_inside(ctx, k, "LsleeveC", "596,470;620,448;660,440;672,438;672,482;596,560", keep_dil=0)


# ------------------------------------------------------------------ band end tapers (near-vertical lines, per row)
def _smooth01(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def taper_band(img, x_lo, x_hi, sdir, y_full, y_zero, w0=None):
    """Narrow the rim band smoothly from its width at y_full to 0 at y_zero (rows between them). The band is on the
    skin side `sdir` (+1: to the right of the line) of a near-vertical line found inside x_lo..x_hi."""
    L = luma(img)
    bl = (img[..., 2] - img[..., 0]) > 5
    H, W = L.shape
    ylo, yhi = min(y_full, y_zero), max(y_full, y_zero)
    rows = {}
    for y in range(ylo, yhi + 1):
        xs = range(x_lo, x_hi) if sdir > 0 else range(x_hi, x_lo, -1)
        seen, xe = False, None
        for x in xs:
            if L[y, x] < 100:
                seen = True
            elif seen and L[y, x] > 110:
                xe = x
                break
        if xe is None:
            continue
        n = 0
        while 0 <= xe + sdir * n < W and bl[y, xe + sdir * n] and n < 16:
            n += 1
        rows[y] = (xe, n)
    if not rows:
        return img
    if w0 is None:
        w0 = rows.get(y_full, (0, 0))[1]
    hole = np.zeros((H, W), bool)
    alpha = np.zeros((H, W), np.float32)
    for y, (xe, n) in rows.items():
        t = (y - y_zero) / float(y_full - y_zero)          # 1 at y_full, 0 at y_zero
        wd = min(float(n), w0 * _smooth01(t))
        k0 = int(np.floor(wd))
        # the old band's own anti-aliased inner edge (1-2 px, neither band nor skin) goes too
        nn = n
        while nn < n + 2 and 0 <= xe + sdir * nn < W and (img[y, xe + sdir * nn, 2] - img[y, xe + sdir * nn, 0]) > -40:
            nn += 1
        for j in range(k0, nn):
            x = xe + sdir * j
            hole[y, x] = True
            alpha[y, x] = (wd - k0) if j == k0 else 0.0       # band coverage kept in the boundary pixel
    if not hole.any():
        return img
    skinlike = (img[..., 2] - img[..., 0]) < -40
    known = ndi.binary_dilation(hole, iterations=5) & ~hole & skinlike & ~ndi.binary_dilation(L < 100, iterations=2)
    filled = pb.fill_hole(img, hole, known, grain=False)
    a = alpha[..., None]
    out = img.astype(np.float32).copy()
    out[hole] = (img * a + filled * (1 - a))[hole]
    return out


def band_tapers(ctx, k):
    img = ctx.img[k]
    out = img
    # r1: the ankle bands are now tapered in width by the foot re-inks themselves (band_taper_y)
    # inner thighs under the crotch: band starts with a point instead of a blunt diagonal (shared pixels in clothed)
    # r1: the inner-thigh band starts are now width tapers rendered by the gap re-ink (band_taper_y)
    return out


def tiny_fixes(ctx, k):
    img = ctx.img[k]
    out = img.astype(np.float32).copy()
    # nape strand tip: 1 px grey AA crumb left detached from the tip (reads as a gap in the contour)
    hole = np.zeros(img.shape[:2], bool)
    hole[846, 686:688] = True
    out = pb.bg_hole(out, hole, ctx.bgm[k], ctx.noise[k], seed=41)
    if k == "bare":
        # right shoulder band: freckle-brown crumbs left by the old band removal
        z = pb.pmask(img.shape, "1002,450;1009,450;1009,456;1002,456")
        h = z & (out[..., 1] < 195)
        if h.any():
            known = ndi.binary_dilation(z, iterations=3) & ~h & (out[..., 1] >= 200)
            out = pb.fill_hole(out, h, known, grain=False)
    return out
