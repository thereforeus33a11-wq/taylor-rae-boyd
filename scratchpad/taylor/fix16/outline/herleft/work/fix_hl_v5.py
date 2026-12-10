"""fix_hl.py: hand-placed junction / shape repairs for the her-left view, used as driver 'paint' ops.

Each public function f(ctx, k) returns a new float image for kind k ('bare' / 'clothed').
Strokes are fitted vector curves rendered supersampled (paint_back); old ink in a zone is removed with a
side-split membrane fill (each side of the new line filled from its own side) before the new line is drawn.
"""
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

import paint_hl as pb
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


# ================================================================== her-left specific paint ops
from scipy.ndimage import binary_dilation as _bd  # noqa: E402


def underbust_join(ctx, k):
    img = ctx.img[k]
    ink = ink_of(ctx, k, 680, 638, 720, 648)
    pts = [(690.0, 643.4), (685.0, 642.8), (680.0, 642.0), (676.5, 641.5), (674.0, 641.2)]
    return restroke(img, pts, [2.1, 2.0, 1.9, 1.7, 1.5], zone_poly="673,637;692,639;692,647;673,645", color=ink)


def vline_fix(ctx, k):
    img = ctx.img[k]
    ink = ink_of(ctx, k, 695, 1095, 712, 1125)
    pts = [(701.2, 1124), (699.6, 1134), (697.9, 1144), (696.0, 1154), (694.2, 1163), (692.6, 1170), (691.3, 1175.5)]
    return restroke(img, pts, [2.8, 2.7, 2.5, 2.2, 1.9, 1.5, 1.1],
                    zone_poly="697,1122;706,1122;702,1146;699,1160;697,1167;694.5,1167;693,1160;695,1144", color=ink)


def bandaid_prot(ctx, k):
    """band-aid pixels right of the old outline's inner edge (+1 px)"""
    img = ctx.base[k]
    m = pb.pmask(img.shape, "812,1611;840,1628;838,1652;798,1714;780,1714;770,1690;772,1668;790,1640")
    L = luma(img)
    H, W = L.shape
    out = np.zeros_like(m)
    for y in range(1605, 1716):
        row = L[y, 755:800]
        d = np.nonzero(row < 90)[0]
        if len(d) == 0:
            continue
        # outline outer edge + new ink (3.5) + rim band (3) + band ramp (2) + 0.5: the rim band runs on over the
        # band-aid's edge so it keeps one steady width along the knee
        xi = 755 + d[0] + 9
        out[y, xi:] = m[y, xi:]
    return out


def bandaid_end(ctx, k):
    """fill the strip between the new (thinner) outline and the protected band-aid with band-aid colour; carry the
    band-aid's top and bottom edges to the outline"""
    img = ctx.img[k]
    prot = bandaid_prot(ctx, k)
    L = luma(img)
    hole = np.zeros(L.shape, bool)
    for y in range(1673, 1712):
        row = L[y, 755:800]
        d = np.nonzero(row < 90)[0]
        if len(d) == 0:
            continue
        run_end = d[0]
        while run_end + 1 < len(row) and row[run_end + 1] < 90:
            run_end += 1
        xa = 755 + run_end + 1
        pr = np.nonzero(prot[y, xa:xa + 12])[0]
        if len(pr) == 0:
            continue
        xb = xa + pr[0]
        hole[y, xa:xb] = True
    known = prot & ~_bd(L < 120, iterations=1) & _bd(hole, iterations=3)
    out = img.astype(np.float32)
    if hole.any() and known.any():
        out = pb.fill_hole(out, hole, known, grain=False)
    ink = ink_of(ctx, k, 790, 1640, 830, 1700)
    return out


def knot_farleg(ctx, k):
    return ctx.img[k]


def shin_join(ctx, k):
    img = ctx.img[k]
    ink = ink_of(ctx, k, 835, 2000, 850, 2040)
    out, _, _ = pb.stroke(img, [(838.3, 2042), (839.6, 2047), (841.2, 2052), (842.4, 2057), (843.0, 2062), (843.1, 2068)],
                          [2.6, 2.8, 3.0, 3.2, 3.3, 3.3], ink)
    return out


def deltoid_front(ctx, k):
    img = ctx.img[k]
    ink = ink_of(ctx, k, 826, 560, 842, 600)
    pts = [(842.0, 478.5), (836.5, 484.0), (830.0, 492.0), (824.8, 503.0), (821.6, 516.0), (821.0, 529.0), (822.8, 541.0),
           (826.2, 553.0), (829.8, 565.0), (832.8, 578.0), (834.7, 591.0), (835.1, 600.0), (835.5, 609.0)]
    # the stroke ends inside the re-inked upper-arm line (armFrontU, centre x 834.7 at y 600-610); the zone stops at
    # y 604 so that line is not erased below the stroke's end
    zone = pb.pmask(img.shape, "846,474;850,481;832,496;828,516;828,538;841,596;841,604;832,604;817,540;816,505;826,486;838,474")
    keep = pb.pmask(img.shape, "800,476;862,462;864,470;800,488")  # the shoulder top line
    L = luma(img)
    smear = zone & (L > 150) & (chroma(img) < 0.75 * np.median(chroma(img)[zone]))
    out = remove_old(img, zone & ~keep, pts, extra=None)
    out, _, _ = pb.stroke(out, pts, [1.5, 1.8, 2.0, 1.9, 1.6, 1.4, 1.5, 2.0, 2.5, 2.9, 3.2, 3.35, 3.4], ink)
    return out


def shorts_hem_back(ctx, k):
    img = ctx.img[k]
    ink = ink_of(ctx, k, 980, 1120, 1000, 1140)
    pts = [(996.0, 1138.0), (999.2, 1142.0), (1002.3, 1146.0), (1005.6, 1149.6), (1009.0, 1153.0), (1012.4, 1156.2), (1015.6, 1159.0)]
    return restroke(img, pts, [2.6, 2.6, 2.5, 2.4, 2.2, 1.9, 1.6],
                    zone_poly="996,1134;1003,1124;1013,1132;1016,1156;1013,1160;1004,1152;997,1143", color=ink)


def sharpen_region(img, poly, amount=0.9, sigma=1.1, thr=6.0):
    img = img.astype(np.float32)
    m = pb.pmask(img.shape, poly)
    bl = np.stack([ndi.gaussian_filter(img[..., c], sigma) for c in range(3)], -1)
    hp = img - bl
    mag = np.abs(hp).max(-1)
    w = np.clip((mag - thr) / thr, 0, 1)[..., None] * amount
    out = img + hp * w
    out = np.clip(out, 0, 255)
    res = img.copy()
    res[m] = out[m]
    return res


def hair_tips(ctx, k):
    img = ctx.img[k]
    out = sharpen_region(img, "946,800;1012,800;1012,906;946,906", amount=1.1, sigma=1.2, thr=4.0)
    out = sharpen_region(out, "1026,780;1098,780;1098,870;1026,870", amount=1.0, sigma=1.2, thr=4.0)
    out = sharpen_region(out, "990,552;1016,552;1016,656;990,656", amount=0.9, sigma=1.2, thr=4.0)
    out = sharpen_region(out, "778,470;806,470;806,496;778,496", amount=0.9, sigma=1.0, thr=4.0)
    return out


def hair_tip_trim(ctx, k):
    """The faint tail of the hair strand tip that hangs over the background just above the chest line (x 787-792,
    y 479-482) reads as a gap next to the line: fade it out 4 px sooner."""
    img = ctx.img[k].astype(np.float32).copy()
    bgm = ctx.bgm[k]
    L = luma(img)
    for y in range(478, 484):
        for x in range(786, 794):
            if L[y, x] > 90:
                w = float(np.clip((x - 786) / 2.0, 0, 1))
                img[y, x] = (1 - w) * img[y, x] + w * bgm[y, x]
    return img


def chest_pocket(ctx, k):
    """Two light grey anti-alias pixels in the pocket where the hair strand meets the chest line (805-806, 477) read
    as rim band outside the line: make them the junction's ink anti-alias."""
    img = ctx.img[k].astype(np.float32).copy()
    ink = np.array([20, 11, 14], np.float32)
    for (x, y, f) in [(805, 477, 0.55), (806, 477, 0.35)]:
        if luma(img[y:y + 1, x:x + 1])[0, 0] > 120:
            img[y, x] = f * ink + (1 - f) * img[y, x]
    return img


def wedge_fill(ctx, k):
    """Near-background light pixels left in the small skin wedge where the buttock line meets the forearm line (old
    wide v14 band beyond the new tapered band) are refilled with the neighbouring skin."""
    img = ctx.img[k].astype(np.float32)
    bgm = ctx.bgm[k]
    W = pb.pmask(img.shape, "932,994;941,996;953,1006;964,1017;964,1026;932,1026")
    L = luma(img)
    C = img.max(-1) - img.min(-1)
    near = (np.abs(img - bgm).max(-1) < 14) & (C < 14) & (L > 150)
    # the real background is the near-bg component that reaches (972, 992); only islands inside the figure are holes
    lab, n = ndi.label(near[960:1040, 900:1000])
    real = np.zeros_like(near)
    if lab[992 - 960, 972 - 900] > 0:
        real[960:1040, 900:1000] = lab == lab[992 - 960, 972 - 900]
    bglike = W & near & ~ndi.binary_dilation(real, iterations=2)
    if not bglike.any():
        return img
    hole = ndi.binary_dilation(bglike, iterations=1) & W & (L > 150) & (C < 24)
    known = ndi.binary_dilation(W, iterations=6) & ~hole & (L > 120) & (C > 24)
    return pb.fill_hole(img.copy(), hole, known, grain=False)


def strap_wedge(ctx, k):
    """Clothed far foot: the v14 white band wedge between the foot outline and the sandal strap's top outline
    (x 710-744, y 2262-2281) becomes a 3 px blue-grey rim band along the foot outline down to the strap junction,
    then far-foot skin, keeping the ink lines and their anti-aliasing (each white/ink mix is re-mixed as
    target/ink, where target is the band or skin colour)."""
    img = ctx.img[k].astype(np.float32).copy()
    bare = ctx.img["bare"].astype(np.float32)
    bgm = ctx.bgm[k]
    Z = pb.pmask(img.shape, "710,2262;744,2262;744,2281;710,2281")
    L = luma(img)
    C = img.max(-1) - img.min(-1)
    bglike = (np.abs(img - bgm).max(-1) < 10) & (C < 10)
    diff = (img != bare).any(-1)
    light = Z & (L > 150) & (C < 35) & ~bglike & diff
    if not light.any():
        return img
    ring = ndi.binary_dilation(light, iterations=2) & Z & (C < 35) & ~bglike & diff
    # the foot outline's ink (rows above the strap's top line)
    yy = np.arange(img.shape[0])[:, None] + np.zeros((1, img.shape[1]))
    outl = Z & (L < 100) & (yy <= 2275)
    sub = (slice(2250, 2295), slice(700, 755))
    dist = ndi.distance_transform_edt(~outl[sub])
    skin_m = np.zeros_like(Z)
    skin_m[2266:2278, 736:751] = True
    skin_m &= (C > 40) & (L > 100) & (L < 170)
    skin = np.median(img[skin_m], axis=0)
    band = np.array(BAND_SH, np.float32)
    K = np.array([14, 8, 9], np.float32)
    LK = float(K @ np.array([0.2126, 0.7152, 0.0722]))
    LW = 226.0
    a = np.clip((L - LK) / (LW - LK), 0, 1)
    ys, xs = np.nonzero(ring)
    for y, x in zip(ys, xs):
        wb = float(np.clip(4.0 - dist[y - 2250, x - 700], 0, 1))
        t = wb * band + (1 - wb) * skin
        img[y, x] = a[y, x] * t + (1 - a[y, x]) * K
    return img


def hand_join(ctx, k):
    """Bare: the hand-back line grows out of the forearm line's inner side as one continuous stroke (v14 did this;
    the separate forearm / hand re-inks left a cut at y 1000 and an old ink knot at x 931-934, y 993-999). The
    forearm's outer edge (the silhouette, x >= 935) and the buttock line (T junction) are not touched."""
    img = ctx.img[k]
    ink = ink_of(ctx, k, 926, 1004, 936, 1016)
    pts = [(930.0, 1015.0), (930.05, 1009.0), (930.5, 1003.0), (931.4, 997.5), (932.7, 992.0), (933.9, 987.0),
           (934.6, 982.0)]
    return restroke(img, pts, [3.35, 3.35, 3.4, 3.45, 3.55, 3.65, 3.7],
                    zone_poly="926,984;934.6,984;934.6,998;933.6,1001;933.4,1013;926,1013", color=ink)


def waist_vtip(ctx, k):
    """The waist gap's last 1-3 px (y 871-880) narrows to a hairline. Pure background there reads as a bright
    crack between two lines; give the narrowing sliver the faint grey of a converging anti-aliased tip instead
    (blend toward ink, stronger toward the apex). Only light sliver pixels change, and only darker."""
    img = ctx.img[k]
    out = img.copy()
    ink = np.array(ink_of(ctx, k, 853, 864, 864, 884), float)
    zone = pb.pmask(img.shape, "857.6,869.5;861.6,869.5;861.6,881;859.6,881;857.6,876")
    ys, xs = np.nonzero(zone)
    a = np.clip(0.045 + 0.035 * (ys - 871.0), 0.0, 0.30)
    a[ys < 871] = 0.0
    c = out[ys, xs].astype(float)
    L = luma(c)
    new = c * (1 - a[:, None]) + ink * a[:, None]
    m = (L > 140) & (a > 0)
    out[ys[m], xs[m]] = np.clip(np.round(new[m]), 0, 255).astype(out.dtype)
    return out
