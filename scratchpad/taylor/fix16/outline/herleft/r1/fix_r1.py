"""fix_r1.py: fix-round-1 repairs for the her-left view (driver 'paint' ops f(ctx, k) -> image).

Lines are re-inked from the v14 base with restroke.restroke (fitted centre, steady width, supersampled, the pixels
beside the line taken from beyond v14's line so no ghost is left)."""
import sys

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools")
sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/herleft/work")
from common import luma, chroma, poly_mask, parse_points  # noqa: E402
import paint_hl as pb  # noqa: E402
from restroke import restroke, smoothstep  # noqa: E402

BANDC = (176.0, 185.0, 197.0)
STROKES = []   # (name, kind, guide, params) for curves.json


def _rec(name, k, guide, **kw):
    STROKES.append({"name": name, "kind": k, "guide": [list(map(float, p)) for p in guide],
                    **{a: (b if isinstance(b, (int, float, str, list, tuple)) or b is None else str(b)) for a, b in kw.items()}})


def _rs(ctx, k, name, guide, src=None, **kw):
    _rec(name, k, guide, **{a: b for a, b in kw.items() if a not in ("path_src", "band", "protect")})
    s = ctx.base[k] if src is None else src
    out, _ = restroke(ctx.img[k], s, guide, protect=ctx.prot(k), **kw)
    return out


# ---------------------------------------------------------------- G: forearm front over the hip
FOREARM_F = [(861.0, 893), (861.7, 909), (862.6, 925), (864.1, 941), (865.3, 957), (866.1, 973), (866.2, 989), (866.2, 1005),
             (866.1, 1021), (865.9, 1037), (865.4, 1053), (864.7, 1069), (863.2, 1085), (861.1, 1101), (858.6, 1117),
             (854.0, 1133), (847.3, 1149), (840.3, 1165)]


def forearm_front(ctx, k):
    if k == "bare":
        return _rs(ctx, k, "forearmFront", FOREARM_F, R=6, width=3.4, smooth=10)
    # clothed: skin on both sides down to the shorts' top (y ~975); beside the shorts the navy is no line darkness
    img = ctx.img[k]
    ctx.img[k] = _rs(ctx, k, "forearmFrontC1", FOREARM_F[:6] + [(866.2, 981)], R=6, width=3.4, smooth=10)
    out = _rs(ctx, k, "forearmFrontC2", [(866.1, 972), (866.2, 989), (866.2, 1005), (866.1, 1021), (865.9, 1037), (865.6, 1050)],
              R=6, width=3.4, smooth=10, dark_hi=75.0)
    ctx.img[k] = img
    return out


# ---------------------------------------------------------------- I: arm back, one stroke, smooth elbow
ARM_BACK = [(946.3, 690), (948.0, 700), (949.2, 720), (949.6, 750), (950.6, 770), (952.4, 790), (953.6, 800), (953.0, 810),
            (951.5, 820), (950.7, 830), (950.5, 850), (948.8, 870), (947.0, 890), (944.8, 910), (941.9, 930), (939.0, 950),
            (935.7, 970), (933.4, 984)]


def arm_back(ctx, k):
    return _rs(ctx, k, "armBack", ARM_BACK, R=6, width=3.8, smooth=7)


# ---------------------------------------------------------------- B1: arm front, upper part (bare)
ARM_FRONT = [(826.0, 548), (829.1, 556), (832.0, 564), (833.4, 572), (834.4, 580), (835.2, 588), (835.9, 596), (836.2, 606),
             (836.6, 618), (837.5, 628), (838.5, 636), (839.5, 644), (840.9, 652), (842.8, 660), (845.0, 668), (847.3, 676),
             (849.7, 684), (851.7, 692), (853.7, 700), (855.7, 708), (857.5, 716), (858.7, 724), (860.3, 732), (861.6, 740), (863.1, 748), (864.4, 756)]


def arm_front(ctx, k):
    """bare: the stroke follows the current (re-inked) line, so it joins the deltoid stroke above; beside it the v14
    pixels from beyond v14's line (the old line's light edge had left beads and a dotted ghost). The arm-side rim
    band is laid by the band pass (r1band: the torso side of this line is marked so the line counts as the arm's
    outline)."""
    w = lambda f: 2.0 + 1.3 * smoothstep((548 + f * 208 - 548.0) / 40.0)
    return _rs(ctx, k, "armFront", ARM_FRONT, R=6, width=w, smooth=8, path_src=ctx.img[k], ends=(True, True))


# ---------------------------------------------------------------- old band material -> skin
def residue_fill(poly, protect_ink=True, extra=None):
    """Inside poly: old rim-band material (band-like blue-grey, whitish, lavender: bluer than the skin around it and
    not darker) becomes skin by a membrane fill from the clean skin around it (ink and its AA are kept)."""
    from common import is_bandlike
    def f(ctx, k):
        img = ctx.img[k].astype(np.float32)
        m = pb.pmask(img.shape, poly)
        L = luma(img)
        C = chroma(img)
        BG = img[..., 2] - img[..., 1]
        skin = m & (img[..., 0] - img[..., 2] > 40) & (L > 100)
        ref = np.median(BG[skin]) if skin.any() else -25.0
        Lref = np.median(L[skin]) if skin.any() else 150.0
        hole = m & ((is_bandlike(img) | ((L > 200) & (C < 46)) | (BG > ref + 8)) & (L > Lref - 12))
        if extra is not None:
            hole |= m & extra(ctx, k, img)
        ink = ndi.binary_dilation(L < 110, iterations=1)
        hole &= ~ink
        hole &= ~ctx.prot(k)
        if not hole.any():
            return img
        known = ndi.binary_dilation(m, iterations=3) & ~hole & ~ink
        return pb.fill_hole(img, hole, known, grain=False)
    return f


apex_residue = residue_fill("846,738;862,740;867,772;862,778;850,790;842,790")


# ---------------------------------------------------------------- generic T-junction / corner rebuild
def rebuild(img, base_bg, zone, lines, regions, ink=(14.0, 8.0, 9.0), dark=110, protect=None, grain=False):
    """Rebuild a small junction: inside `zone`, the old ink is removed region by region (each region filled from its
    own clean pixels, or with the background model), then the given lines are stroked.
    lines: list of (pts, widths) (widths scalar or list along the line).
    regions: list of (mask, mode) with mode 'fill' (membrane fill of old ink from the region's clean pixels) or
    'bg' (the whole region inside the zone becomes background)."""
    from common import background_model, bg_fill
    out = img.astype(np.float32).copy()
    L = luma(out)
    inkm = ndi.binary_dilation(L < dark, iterations=1)
    for (m, mode) in regions:
        r = m & zone
        if protect is not None:
            r &= ~protect
        if mode == "bg":
            bgm, _, noise = background_model(base_bg)
            ys, xs = np.nonzero(r)
            if len(ys):
                out[ys, xs] = bg_fill(bgm, noise, ys, xs, seed=7)
        else:
            hole = r & inkm
            known = ndi.binary_dilation(r, iterations=3) & m & ~inkm & ~(zone & ~r)
            if hole.any() and known.any():
                out = pb.fill_hole(out, hole, known, grain=grain)
    for (pts, widths) in lines:
        out, _, _ = pb.stroke(out, pts, widths, ink)
    return out


def side_of(shape, pts, ext=6.0):
    """signed distance to the polyline through pts (extended `ext` px straight at both ends): left normal positive"""
    P = np.asarray(pts, float)
    d0 = P[0] - P[1]; d0 /= np.hypot(*d0)
    d1 = P[-1] - P[-2]; d1 /= np.hypot(*d1)
    P = np.vstack([P[0] + d0 * ext, P, P[-1] + d1 * ext])
    from fix_hl import signed_side
    return signed_side(shape, P, np.ones(shape[:2], bool))


# ---------------------------------------------------------------- H: forearm over the buttock top (T-junction)
H_F = [(937.5, 958.0), (936.5, 966.0), (935.4, 972.0), (934.4, 978.0), (933.4, 984.0), (932.5, 990.0), (931.6, 996.0),
       (931.0, 1002.0), (930.4, 1007.0), (929.7, 1012.0), (929.0, 1017.0)]
H_B = {"bare": [(932.6, 992.6), (936.0, 994.4), (940.0, 997.9), (944.0, 1001.5), (948.0, 1005.2), (952.0, 1009.2)],
       "clothed": [(932.8, 993.4), (936.0, 995.6), (940.0, 998.3), (944.0, 1001.6), (948.0, 1005.5), (952.0, 1009.3)]}


def junction_h(ctx, k):
    img = ctx.img[k]
    sh = img.shape
    zone = pb.pmask(sh, "925,962;941,962;951,1000;951,1013;925,1013")
    sF = side_of(sh, H_F)         # F runs downwards: left normal points +x ... sign checked below
    Bp = H_B[k]
    sB = side_of(sh, Bp)
    # orientation: a point clearly left of F (forearm skin) and one clearly below B (buttock)
    fl = np.sign(sF[975, 926])
    bb = np.sign(sB[1010, 945])
    left = (sF * fl) > 0
    below = (sB * bb) > 0
    wB = 3.8 if k == "bare" else 4.4
    lines = [(H_F, 3.7), (Bp, [1.0, 2.6, wB, wB, wB, wB])]
    regions = [(left, "fill"), (~left & ~below, "bg"), (~left & below, "fill")]
    _rec("junctionH_F", k, H_F, width=3.7)
    _rec("junctionH_B", k, Bp, width=[1.0, 2.6, wB])
    return rebuild(img, ctx.base[k], zone, lines, regions, protect=ctx.prot(k), dark=110 if k == "bare" else 60)


# ---------------------------------------------------------------- D: underbust crease, one tapered stroke (post band)
CREASE = [(676.6, 641.2), (681.0, 641.5), (687.0, 642.6), (693.0, 643.9), (699.0, 645.1), (705.0, 646.0), (711.0, 646.5)]


def crease(ctx, k):
    img = ctx.img[k]
    sh = img.shape
    zone = pb.pmask(sh, "679,636.5;712,640.5;712,651;679,647")
    s = side_of(sh, CREASE)
    up = s * np.sign(s[634, 695]) > 0
    _rec("underbustCrease", k, CREASE, width=[1.9, 1.9, 1.8, 1.7, 1.6])
    return rebuild(img, ctx.base[k], zone, [(CREASE, [1.9, 1.9, 1.8, 1.7, 1.6])], [(up, "fill"), (~up, "fill")],
                   ink=(44.0, 14.0, 10.0), dark=125, protect=ctx.prot(k))


# ---------------------------------------------------------------- J: mons tan-line blotch and the tuft wisps (post band)
def _supercov(shape, box, f, ss=4):
    """coverage of the predicate f(X, Y) (subpixel coords) over the pixels of box (x0, y0, x1, y1)"""
    x0, y0, x1, y1 = box
    cov = np.zeros((y1 - y0, x1 - x0))
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(float)
    for a in range(ss):
        for b in range(ss):
            cov += f(xx + (b + 0.5) / ss - 0.5, yy + (a + 0.5) / ss - 0.5)
    return cov / (ss * ss)


def tan_blotch(ctx, k):
    """The tan line meets the front outline above the mons (x 670-692, y 1016-1046): the band pass refilled old
    band material there with colours from across the tan line (a muddy red blotch). Each side of the tan line is
    filled from its own clean skin and the tan line is re-drawn as a crisp anti-aliased edge."""
    from common import is_bandlike
    img = ctx.img[k].astype(np.float32)
    sh = img.shape
    A, Bp = np.array([678.0, 1037.5]), np.array([703.0, 1017.0])
    d = (Bp - A) / np.hypot(*(Bp - A))
    nrm = np.array([-d[1], d[0]])          # points down-right (pale side)
    zone = pb.pmask(sh, "671,1015;694,1015;688,1047;670,1047")
    L = luma(img)
    keepm = ndi.binary_dilation(L < 110, iterations=1) | is_bandlike(img) | ctx.prot(k)
    yy, xx = np.mgrid[0:sh[0], 0:sh[1]].astype(float)
    sd = (xx - A[0]) * nrm[0] + (yy - A[1]) * nrm[1]
    ring = ndi.binary_dilation(zone, iterations=4) & ~zone & ~keepm
    hole = zone & ~keepm
    out = img.copy()
    fills = {}
    for side in (-1, 1):
        kn = ring & ((sd * side) > 1.5)
        fills[side] = pb.fill_hole(img, hole, kn, grain=False)
    x0, y0, x1, y1 = 666, 1010, 698, 1052
    cov = _supercov(sh, (x0, y0, x1, y1), lambda X, Y: ((X - A[0]) * nrm[0] + (Y - A[1]) * nrm[1]) < 0)   # tan side
    sub = cov[..., None] * fills[-1][y0:y1, x0:x1] + (1 - cov[..., None]) * fills[1][y0:y1, x0:x1]
    h = hole[y0:y1, x0:x1]
    o = out[y0:y1, x0:x1]
    o[h] = sub[h]
    return out


def wisps(box):
    """Put back the v14 tuft wisps (cream strands, lighter than the skin around them) in box that the line re-ink /
    band pass covered, on skin and on the background beside the line; never over the new line's ink."""
    def f(ctx, k):
        base = ctx.base[k].astype(np.float32)
        img = ctx.img[k].astype(np.float32)
        R, G, B = base[..., 0], base[..., 1], base[..., 2]
        Lb = luma(base)
        Lm = ndi.median_filter(Lb, size=9)
        bgpx = (np.abs(base - np.array([202.0, 201.0, 202.0])).max(-1) < 5)
        bgnear = ndi.binary_dilation(bgpx, iterations=2)
        m = (R > 200) & (G > 175) & (B > 115) & (R - B > 22) & (R - B < 100) & (G - B > 10) & ((Lb > Lm + 3) | bgnear)
        x0, y0, x1, y1 = box
        bx = np.zeros(m.shape, bool)
        bx[y0:y1, x0:x1] = True
        m &= bx
        # strands only (drop single specks)
        lab, n = ndi.label(m, structure=np.ones((3, 3)))
        sz = ndi.sum(m, lab, np.arange(n + 1))
        m = (sz >= 3)[lab] & m
        aa = ndi.binary_dilation(m, iterations=1) & ~m & bx & (Lb > luma(img) + 2)
        cur_ink = ndi.binary_dilation(luma(img) < 110, iterations=0) if False else (luma(img) < 120)
        out = img.copy()
        core = m & ~cur_ink & ~ctx.prot(k)
        out[core] = base[core]
        a2 = aa & ~cur_ink & ~ctx.prot(k)
        out[a2] = 0.5 * base[a2] + 0.5 * img[a2]
        return out
    return f


mons_wisps = wisps((646, 1015, 708, 1176))
belly_wisps = wisps((646, 1015, 690, 1066))


def freckles(box):
    """Put back v14 freckles (v14 luma more than 12 below its 9 px median, on skin) that the band pass / clean-ups
    erased beside the outline, where the pixel is skin now (not band); a freckle mostly under the band stays off."""
    def f(ctx, k):
        from common import is_bandlike
        base = ctx.base[k].astype(np.float32)
        img = ctx.img[k].astype(np.float32)
        Lb = luma(base)
        Lm = ndi.median_filter(Lb, size=9)
        x0, y0, x1, y1 = box
        bx = np.zeros(Lb.shape, bool)
        bx[y0:y1, x0:x1] = True
        skin_b = (base[..., 0] - base[..., 2] > 35) & (Lb > 90)
        fr = bx & skin_b & (Lb < Lm - 12) & (Lb > 60)
        soft = bx & ndi.binary_dilation(fr, iterations=1) & (Lb < Lm - 4)
        cur = img
        BG = cur[..., 2] - cur[..., 1]
        okpix = (cur[..., 0] - cur[..., 2] > 35) & ~is_bandlike(cur) & (luma(cur) > 90)
        lab, n = ndi.label(soft, structure=np.ones((3, 3)))
        out = img.copy()
        for i in range(1, n + 1):
            c = lab == i
            if okpix[c].mean() < 0.7:
                continue
            c &= okpix & ~ctx.prot(k)
            out[c] = base[c]
        return out
    return f


freckles_b = freckles((984, 1086, 1018, 1220))
freckles_c = freckles((990, 1150, 1018, 1220))


def streak(x, y0, y1, thr=1.5, dx=2):
    """M: a 1-px vertical ghost streak at column x (rows y0..y1-1) -> mean of the pixels dx to either side"""
    def f(ctx, k):
        img = ctx.img[k].astype(np.float32)
        out = img.copy()
        for y in range(y0, y1):
            m = 0.5 * (img[y, x - dx] + img[y, x + dx])
            if abs(float(luma(img[y, x][None, None])[0, 0] - luma(m[None, None])[0, 0])) > thr:
                out[y, x] = m
        return out
    return f


thigh_streak = [streak(700, 1250, 1284), streak(701, 1284, 1294)]


# ---------------------------------------------------------------- N: band-aid's left end reaches the outline
def _outline_edges(img, y0, y1, xa=755, xb=800, thr=125):
    L = luma(img.astype(np.float32))
    xs = np.full(y1 - y0, np.nan)
    ws = np.full(y1 - y0, np.nan)
    for i, y in enumerate(range(y0, y1)):
        row = L[y, xa:xb]
        d = np.nonzero(row < thr)[0]
        if not len(d):
            continue
        a = d[0]
        b = a
        while b + 1 < len(row) and row[b + 1] < thr:
            b += 1
        xs[i], ws[i] = xa + a, b - a + 1
    wm = np.nanmedian(ws)
    return xs, xs + wm - 1


def bandaid_region(img, y0=1640, y1=1720):
    """the band-aid's left end beside the outline: right of the line's inner edge, below its upper border (the
    line through v14's (787.6, 1650)-(773.3, 1674)) and above its lower border ((797, 1686)-(785, 1706))"""
    sh = img.shape
    xs, xr = _outline_edges(img, y0, y1)
    R = np.zeros(sh[:2], bool)
    for i, y in enumerate(range(y0, y1)):
        if not np.isfinite(xr[i]):
            continue
        xu = 787.6 - 0.596 * (y - 1650)
        xl = 797.0 - 0.6 * (y - 1686)
        for x in range(int(xr[i]) + 1, 806):
            if x > xu - 0.5 and x < xl + 0.5:
                R[y, x] = True
    return R, xr


def bandaid_restore(ctx, k):
    """v14's band-aid end, each row shifted so the band-aid material (and both borders) meets the new line"""
    from restroke import bilinear
    img = ctx.img[k].astype(np.float32)
    base = ctx.base[k].astype(np.float32)
    y0, y1 = 1640, 1720
    R, xr = bandaid_region(img, y0, y1)
    _, xr14 = _outline_edges(base, y0, y1)
    dl = ndi.median_filter(np.nan_to_num(xr14 - xr), size=7, mode="nearest")
    dl = ndi.gaussian_filter1d(dl, 2.0)
    out = img.copy()
    ys, xs_ = np.nonzero(R)
    i = ys - y0
    dx = xs_ - xr[i]
    w = np.clip((12.0 - dx) / 4.0, 0, 1)
    src = bilinear(base, xs_ + dl[i] * w, ys.astype(float))
    out[ys, xs_] = src
    return out


def despeckle(box, tol=26.0):
    """Lone specks inside the rim band (or in skin beside it): a pixel that is not ink and differs from at least 6
    of its 8 neighbours by more than tol, while those neighbours agree with each other, takes their median."""
    def f(ctx, k):
        img = ctx.img[k].astype(np.float32)
        out = img.copy()
        x0, y0, x1, y1 = box
        L = luma(img)
        for y in range(y0, y1):
            for x in range(x0, x1):
                if L[y, x] < 90 or ctx.prot(k)[y, x]:
                    continue
                nb = np.array([img[y + dy, x + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx])
                Ln = nb @ np.array([0.2126, 0.7152, 0.0722])
                okn = nb[Ln > 90]
                if len(okn) < 6:
                    continue
                med = np.median(okn, 0)
                dev = np.abs(okn - med).max(1)
                if (dev < tol).sum() < 6:
                    continue
                if np.abs(img[y, x] - med).max() > tol:
                    out[y, x] = med
        return out
    return f


SPECKS = {"both": [(826, 2040, 848, 2100), (928, 988, 942, 1006), (768, 1650, 790, 1722), (856, 770, 874, 792)]}


def specks(ctx, k):
    img = ctx.img[k]
    for b in SPECKS.get("both", []) + SPECKS.get(k, []):
        ctx.img[k] = despeckle(b)(ctx, k)
    out = ctx.img[k]
    ctx.img[k] = img
    return out


def band_fill(poly, warm=40.0):
    """Skin slivers left between a rim band and a line in a narrow crotch: warm pixels in poly become the band colour
    (mixed with ink at their luma where they touch ink)"""
    def f(ctx, k):
        img = ctx.img[k].astype(np.float32)
        m = pb.pmask(img.shape, poly) & ~ctx.prot(k)
        L = luma(img)
        w = m & (img[..., 0] - img[..., 2] > warm)
        ink = np.array([20.0, 11.0, 14.0]); B = np.array(BANDC)
        Li, Lb = 12.6, float(luma(B[None, None])[0, 0])
        t = np.clip((L - Li) / (Lb - Li), 0, 1)
        new = ink + t[..., None] * (B - ink)
        out = img.copy()
        out[w] = new[w]
        return out
    return f


shin_v_crotch = band_fill("836.5,2052;841.5,2054;842.5,2074;838.5,2074")


def fix_pixels(pts, kinds=("bare", "clothed")):
    """single stray pixels: the median of their non-ink 8-neighbours"""
    def f(ctx, k):
        img = ctx.img[k].astype(np.float32)
        if k not in kinds:
            return img
        out = img.copy()
        L = luma(img)
        for (x, y) in pts:
            nb = [img[y + dy, x + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy or dx) and L[y + dy, x + dx] > 80]
            if len(nb) >= 2:
                out[y, x] = np.median(np.array(nb), 0)
        return out
    return f


junction_px_c = fix_pixels([(934, 998), (934, 1000)], kinds=("clothed",))
junction_px_b = fix_pixels([(934, 995), (934, 996)], kinds=("bare",))
junction_fleck = None


def _neutral(x0, y0, x1, y1):
    import fix_hl as F
    return F.neutral_fleck(x0, y0, x1, y1)


# ---------------------------------------------------------------- O: far shin line below the V (smudges beside it)
FAR_SHIN = [(837.5, 2056), (835.9, 2062), (834.1, 2068), (833.5, 2074), (833.0, 2080), (832.0, 2086), (831.0, 2092),
            (830.5, 2098), (830.0, 2104), (829.1, 2110), (829.0, 2116), (828.0, 2122)]


def far_shin(ctx, k):
    return _rs(ctx, k, "farShinLine", FAR_SHIN, src=ctx.img[k], R=5, width=None, smooth=6, path_src=ctx.img[k],
               ends=(False, True), w_end=(2.2, None), dark_hi=150.0)


# ---------------------------------------------------------------- P: feet
def corr_zone(shape, pts, half, cap=0.0):
    """pixels within `half` px of the dense path through pts (not beyond its ends, unless cap > 0)"""
    from scipy.spatial import cKDTree
    Z, _ = pb.dense_curve(np.asarray(pts, float), step=0.25)
    t, n = pb._frame(Z)
    x0 = int(max(0, Z[:, 0].min() - half - 2)); x1 = int(min(shape[1], Z[:, 0].max() + half + 3))
    y0 = int(max(0, Z[:, 1].min() - half - 2)); y1 = int(min(shape[0], Z[:, 1].max() + half + 3))
    yy, xx = np.mgrid[y0:y1, x0:x1]
    P = np.column_stack([xx.ravel(), yy.ravel()]).astype(float)
    d, k = cKDTree(Z).query(P)
    lat = ((P - Z[k]) * t[k]).sum(1)
    ok = (d <= half) & ~(((k == 0) & (lat < -cap)) | ((k == len(Z) - 1) & (lat > cap)))
    m = np.zeros(shape[:2], bool)
    m[yy.ravel()[ok], xx.ravel()[ok]] = True
    return m


def smooth_pts(pts, sig=2.0):
    P = np.asarray(pts, float)
    S = np.column_stack([ndi.gaussian_filter1d(P[:, 0], sig, mode="nearest"), ndi.gaussian_filter1d(P[:, 1], sig, mode="nearest")])
    w = np.clip(np.minimum(np.arange(len(P)), np.arange(len(P))[::-1]) / 3.0, 0, 1)[:, None]
    return [tuple(p) for p in (P * (1 - w) + S * w)]


SOLE_B = smooth_pts([(668, 2358.5), (672, 2362), (676, 2364.3), (680, 2366.4), (684, 2368), (688, 2369.9), (692, 2370.7),
                     (696, 2371.4), (700, 2372.3), (704, 2373), (708, 2374.6), (712, 2375.6), (716, 2375.8), (720, 2376.2),
                     (724, 2377), (728, 2378), (732, 2378.6), (736, 2379), (740, 2379), (744, 2378.5), (748, 2378),
                     (752, 2377.5), (756, 2377.5), (760, 2377.7), (764, 2377.8), (768, 2377.7), (772, 2377.8), (776, 2377.5),
                     (780, 2377.3), (784, 2376.9), (788, 2376.5), (792, 2375.8), (796, 2375.4), (800, 2374.5), (804, 2373.5),
                     (808, 2372.6), (812, 2372.1)], 2.5)
SEPS = [([(677.5, 2358.5), (682, 2354), (688, 2350.5), (694, 2346.5), (699.5, 2342.8)], [0.9, 1.6, 1.7, 1.4, 0.6]),
        ([(689.5, 2365.5), (694, 2360.6), (700, 2356), (706, 2351), (712, 2348), (718, 2345.5), (723.5, 2342.8)],
         [0.9, 1.6, 1.7, 1.7, 1.6, 1.2, 0.6]),
        ([(705.5, 2367.2), (710, 2364), (716, 2359.5), (722, 2355), (728, 2352), (735, 2348.6)], [0.9, 1.6, 1.7, 1.6, 1.2, 0.6]),
        ([(727, 2369.3), (732, 2364.5), (738, 2360.5), (744, 2358), (749.5, 2355.6)], [0.9, 1.6, 1.6, 1.2, 0.6])]
TOE_DOTS = [(700, 2370), (717, 2373), (735, 2376), (722, 2370), (723, 2370), (722, 2371), (723, 2371), (735, 2368),
            (736, 2368), (737, 2368), (735, 2369), (736, 2369), (737, 2369), (735, 2370), (736, 2370), (737, 2370)]


def toes_bare(ctx, k):
    img = ctx.img[k].astype(np.float32)
    sh = img.shape
    # sole / toe-pad outline: one steady stroke (outside -> background, old ink inside -> skin)
    zone = corr_zone(sh, SOLE_B, 3.6)
    s = side_of(sh, SOLE_B)
    outside = s * np.sign(s[2395, 740]) > 0
    _rec("nearSole", k, SOLE_B, width=3.5)
    out = rebuild(img, ctx.base[k], zone, [(SOLE_B, 3.5)], [(outside, "bg"), (~outside, "fill")], protect=ctx.prot(k))
    # toe separations: centred strokes, tapered at both ends, in v14's dark brown
    sep_ink = (40.0, 14.0, 10.0)
    for i, (pts, ws) in enumerate(SEPS):
        z = corr_zone(sh, pts, 2.2)
        s2 = side_of(sh, pts)
        a = s2 > 0
        _rec(f"toeSeparation{i + 1}", k, pts, width=ws)
        out = rebuild(out, ctx.base[k], z, [(pts, ws)], [(a, "fill"), (~a, "fill")], ink=sep_ink, dark=150, protect=ctx.prot(k))
    # stray dark dots by the sole
    out = fix_pixels(TOE_DOTS)(type("C", (), {"img": {k: out}, "prot": ctx.prot})(), k)
    return out
