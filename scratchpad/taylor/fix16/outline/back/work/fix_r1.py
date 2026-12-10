"""fix_r1.py: fix-round-1 repairs for the back view (driver 'paint' ops; f(ctx, k) -> new float image)."""
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

import paint_back as pb
from common import is_bandlike, luma, chroma, bg_fill

INK = (14, 8, 9)
BAND_SH = (176, 185, 198)
BAND_LT = (197, 206, 217)


def P(s):
    return [tuple(map(float, p.split(","))) for p in s.split(";")]


def strap_mask(ctx, box):
    """Flip-flop straps / sole in clothed v14 inside box: maroon core (filled) + its outline ink (<= 2 px away), +1."""
    c = ctx.base["clothed"].astype(np.float32)
    R, G, B = c[..., 0], c[..., 1], c[..., 2]
    L = luma(c)
    x0, y0, x1, y1 = box
    b = np.zeros(L.shape, bool); b[y0:y1, x0:x1] = True
    mar = b & (R > 33) & (G < 0.5 * R) & (B > 1.25 * G + 1)
    core = ndi.binary_fill_holes(ndi.binary_closing(mar, iterations=1))
    ink = b & (L < 110) & ndi.binary_dilation(core, iterations=2)
    m = ndi.binary_dilation(core | ink, iterations=1)
    return m


FOOT_POLY = {
    "L": "622,2224;750,2224;750,2316;742,2324;742,2334;745,2340;748,2346;743,2352;743,2366;740,2372;740,2386;"
         "616,2386;614,2372;614,2364;615,2352;613,2346;616,2340;622,2332;626,2326;622,2318",
    "R": "905,2224;1030,2224;1030,2316;1022,2322;1027,2334;1035,2340;1038,2346;1035,2352;1037,2364;1036,2372;1036,2386;"
         "912,2386;912,2372;909,2366;909,2346;905,2340;911,2332;914,2324;905,2318",
}


STRAP_MARGIN = 3


def ankle_copy(ctx, k):
    """Clothed: the ankles and the heel skin inside the flip-flops are the bare re-ink (same line, same tapered band,
    same skin), up to the straps, which stay on top. Replaces the old d<6 ankle sync that left a seam at y ~2296."""
    img = ctx.img[k]
    if k != "clothed":
        return img
    out = img.copy()
    for side, box in (("L", (590, 2224, 770, 2400)), ("R", (880, 2224, 1075, 2400))):
        poly = pb.pmask(img.shape, FOOT_POLY[side])
        sm = strap_mask(ctx, box)
        m = poly & ~ndi.binary_dilation(sm, iterations=STRAP_MARGIN)
        out[m] = ctx.img["bare"][m]
    return out


def _ink_of(img, x0, y0, x1, y1):
    sub = img[y0:y1, x0:x1].reshape(-1, 3)
    L = luma(sub)
    d = sub[L <= np.percentile(L, 3)]
    return tuple(np.median(d, 0)) if len(d) else INK


def crotch_closure(ctx, k):
    """Bare: below the end of the buttock cleft the body closes with skin. The old stiff Y + diamond (v14) is filled
    from the surrounding skin; the cleft line is re-inked from its measured v14 centre line and tapers out at y ~1206;
    a soft, low-contrast multiply shade (no dark core, no lines) rounds the closure down into the apex of the gap."""
    img = ctx.img[k].astype(np.float32)
    base = ctx.base[k].astype(np.float32)
    H, W_ = img.shape[:2]
    L = luma(img)
    yy, xx = np.mgrid[0:H, 0:W_]
    ink = _ink_of(base, 820, 1150, 840, 1195)
    # 1. everything between the cleft end and the gap apex, between the fold lines, is rebuilt from the skin around it
    zone = pb.pmask(img.shape, "822,1182;836,1182;842,1196;850,1214;852,1226;840,1229;833,1229;829,1228.5;825,1229;"
                               "818,1229;806,1226;808,1214;816,1196")
    hole = zone & (yy < 1229)
    # keep the gap apex line (new, dark) out of the hole
    hole &= ~((L < 120) & (yy >= 1227))
    known = ndi.binary_dilation(hole, iterations=5) & ~hole & ~ndi.binary_dilation(L < 110, iterations=1)
    out = pb.fill_hole(img, hole, known, grain=True)
    # 2. cleft end: v14 centre line, tapered to nothing at y ~1207
    Lb = luma(base)
    cps = []
    for yv in (1140, 1150, 1160, 1170, 1180):
        row = Lb[yv, 818:842]
        j = int(np.argmin(row))
        if 0 < j < len(row) - 1:
            a_, b_, c_ = row[j - 1], row[j], row[j + 1]
            den = a_ - 2 * b_ + c_
            j = j + (0.5 * (a_ - c_) / den if den > 1e-6 else 0)
        cps.append((818 + j, yv))
    cps = np.array(cps, float)
    fit = np.polyfit(cps[:, 1], cps[:, 0], 1)
    ys = [1140.0, 1150.0, 1160.0, 1170.0, 1180.0, 1190.0, 1198.0, 1207.0]
    cpts = [(float(np.polyval(fit, y)), y) for y in ys]
    cz = pb.pmask(img.shape, "819,1142;840,1142;840,1210;819,1210")
    Lo = luma(out)
    old = cz & (Lo < 150)
    if old.any():
        kn = ndi.binary_dilation(old, iterations=4) & ~old & (Lo >= 150)
        out = pb.fill_hole(out, ndi.binary_dilation(old, iterations=1) & cz, kn, grain=True)
    out, _, _ = pb.stroke(out, cpts, [2.4, 2.4, 2.35, 2.25, 2.0, 1.5, 0.9, 0.3], ink)
    # 3. (r1 review: a shade here reads as a smudge -> none; the rounded apex + fold joins make the closure)
    return out
    cx, cy = 829.0, 1226.0
    r = np.hypot((xx - cx) / 13.0, (yy - cy) / 20.0)
    sh = np.clip(1 - r, 0, 1) ** 2.0 * (yy < 1229.5)
    mult = 1 - 0.07 * sh
    tint = np.stack([mult, mult * 0.99, mult * 0.985], -1)
    m3 = (sh > 0)[..., None] & (luma(out) > 110)[..., None]
    out = np.where(m3, out * tint, out)
    return out


def _curve_y(pts, xq):
    P = np.asarray(pts, float)
    o = np.argsort(P[:, 0])
    return np.interp(xq, P[o, 0], P[o, 1])


# r1b: the extensions start ON the v14 fold centre line (measured) with its slope (-0.30 / +0.30 px/px), and arc
# smoothly (cubic Hermite) down into the teardrop apex; width matches v14's (~2.4 px) and tapers to 1.6
FOLD_L = [(794.0, 1235.63), (797.0, 1234.75), (800.0, 1233.98), (804.0, 1233.12), (808.0, 1232.83), (812.0, 1232.97), (816.0, 1233.38), (820.0, 1233.91), (823.0, 1234.3)]
FOLD_R = [(864.0, 1235.92), (861.0, 1235.2), (858.0, 1234.62), (854.0, 1233.71), (850.0, 1233.29), (846.0, 1233.27), (842.0, 1233.52), (838.0, 1233.94), (835.0, 1234.3)]


def fold_joins(ctx, k):
    """Bare: the gluteal folds (which carry the tan line here) run on to the new teardrop contour and tuck into it with
    a taper; the skin under each fold extension is the thigh's tan, above it the pale skin of the closure; the old arch
    crumbs above the apex are filled with the pale skin."""
    img = ctx.img[k].astype(np.float32)
    H, W_ = img.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W_]
    L = luma(img)
    out = img
    ink = _ink_of(ctx.base[k], 770, 1230, 800, 1245)
    for pts, xlo, xhi in ((FOLD_L, 799, 825), (FOLD_R, 833, 860)):
        fy = _curve_y(pts, xx.astype(float))
        box = (xx >= xlo) & (xx <= xhi) & (yy >= 1226) & (yy <= 1246)
        # skin-side region of the contour (not the gap, not its ink): luma > 120 and not background-grey
        bgl = (np.abs(img - np.array([203, 202, 202], np.float32)).max(-1) < 7)
        skin = box & (L > 120) & ~bgl
        below = skin & (yy > fy + 0.4)
        above = skin & (yy < fy - 0.4)
        # tan: known = clean tan skin around (not the contour's AA, not within 2 px of ink)
        nearink = ndi.binary_dilation(L < 70, iterations=2)
        tan_known = (ndi.binary_dilation(below, iterations=4) & ~below & (L > 116) & (L < 140) & ~bgl & ~nearink
                     & (img[..., 0] - img[..., 2] > 70))
        if below.any() and tan_known.any():
            out = pb.fill_hole(out, below, tan_known, grain=True)
        pale_known = (ndi.binary_dilation(above, iterations=4) & ~above & (luma(out) > 170) & ~bgl & (yy < fy - 1.0)
                      & ~nearink)
        if above.any() and pale_known.any():
            out = pb.fill_hole(out, above, pale_known, grain=True)
    # crumbs of the old arch above the apex
    crumb = (xx >= 820) & (xx <= 838) & (yy >= 1224) & (yy <= 1228) & (luma(out) < 165)
    if crumb.any():
        kn = ndi.binary_dilation(crumb, iterations=3) & ~crumb & (luma(out) >= 165) & (yy <= 1228)
        out = pb.fill_hole(out, crumb, kn, grain=True)
    for pts in (FOLD_L, FOLD_R):
        out, _, _ = pb.stroke(out, pts, [2.4, 2.4, 2.4, 2.35, 2.3, 2.2, 2.05, 1.85, 1.6], ink)
    return out


def crotch_copy(ctx, k):
    """Clothed: below the shorts, the crotch and the top of the thigh gap are the bare pixels (same silhouette, same
    lines and bands); the shorts (denim and their outline) stay on top."""
    img = ctx.img[k]
    if k != "clothed":
        return img
    sh0 = shorts_core(ctx)
    m = np.zeros(img.shape[:2], bool)
    m[1222:1336, 786:871] = True
    ring = ndi.binary_dilation(sh0, iterations=1) & ~sh0 & m
    out = img.copy()
    # the shorts themselves (denim + their own outline) are v14's, on top (an earlier re-ink may have touched the hem)
    out[m & sh0] = ctx.base["clothed"][m & sh0]
    m &= ~sh0
    out[m] = ctx.img["bare"][m]
    # the shorts outline's own anti-aliased edge, re-mixed over the new neighbour (was ink over background)
    v = ctx.base["clothed"].astype(np.float32)
    Lv = luma(v)
    ink = np.array(_ink_of(v, 800, 1226, 860, 1236), np.float32)
    Li = float(luma(ink[None])[0])
    a = np.clip((202.0 - Lv) / (202.0 - Li), 0, 1)
    okr = ring & (chroma(v) < 20)
    out[okr] = (a[..., None] * ink + (1 - a[..., None]) * ctx.img["bare"])[okr]
    # the hem's bottom edge across the crotch, column by column, from v14 (where the hem ran into the old gap's rounded
    # top corners the old corner hung 1-3 px below the hem: capped at the side level of the hem)
    bare = ctx.img["bare"]
    den = (v[..., 2] > v[..., 0] + 8) & (Lv < 160)
    for x in range(806, 851):
        y = 1228
        while Lv[y, x] < 110 or den[y, x]:
            y += 1
        e = y - 0.5 + float(np.clip((202.0 - Lv[y, x]) / (202.0 - Li), 0, 1))
        cap = 1235.7 if x <= 812 else (1235.8 if x >= 844 else 1e9)
        e = min(e, cap)
        for yy in range(1229, 1244):
            if den[yy, x]:
                continue
            cov = float(np.clip(e - (yy - 0.5), 0, 1))
            if cov >= 1:
                out[yy, x] = v[yy, x] if Lv[yy, x] < 110 else ink
            else:
                out[yy, x] = cov * ink + (1 - cov) * bare[yy, x]
    return out


def shorts_core(ctx):
    """Clothed v14 shorts: denim (large components, filled) + the outline ink within 3 px of it; not grown."""
    c = ctx.base["clothed"].astype(np.float32)
    R, B = c[..., 0], c[..., 2]
    L = luma(c)
    box = np.zeros(L.shape, bool); box[880:1262, 560:1100] = True
    den = box & (B > R + 8) & (L < 160)
    core = ndi.binary_fill_holes(ndi.binary_closing(den, iterations=2))
    lab, n = ndi.label(core)
    sz = ndi.sum(core, lab, np.arange(1, n + 1))
    ok = np.zeros(n + 1, bool); ok[1:] = sz >= 400
    core = ok[lab]
    ink = box & (L < 110) & ndi.binary_dilation(core, iterations=3)
    return core | ink


def ahoge_join(ctx, k):
    """Crown line under the ahoge: one continuous line (the re-inked crown line's own centre and width on both sides,
    joined across the ahoge base), the ahoge's strokes end on it; the smeared tails of the ahoge strokes below the
    line are filled with the hair/rim colour around them."""
    img = ctx.img[k].astype(np.float32)
    out = img.copy()
    L = luma(img)
    ys = np.arange(70, 86)

    def prof(x):
        w = np.clip((200 - L[70:86, x]) / 190, 0, 1)
        return float((w * ys).sum() / max(w.sum(), 1e-6)), float(w.sum())
    xs = list(range(816, 826)) + list(range(846, 856))
    cs = np.array([prof(x)[0] for x in xs]); ws = np.array([prof(x)[1] for x in xs])
    pc = np.polyfit(xs, cs, 2)
    wl, wr = ws[:10].mean(), ws[10:].mean()
    ink = np.array(_ink_of(img, 814, 74, 860, 84), np.float32)
    X0, X1 = 826, 847
    # 1. smeared stroke tails below the line
    hole = np.zeros(L.shape, bool)
    for x in range(X0 - 1, X1 + 1):
        c = float(np.polyval(pc, x)); w = wl + (wr - wl) * (x - 816) / 40.0
        y0 = int(np.ceil(c + w / 2 + 0.5))
        for y in range(y0, 85):
            if L[y, x] < 205:
                hole[y, x] = True
    if hole.any():
        known = np.zeros(L.shape, bool); known[79:88, 818:856] = True
        known &= (L >= 205) & ~hole
        out = pb.fill_hole(out, hole, known, grain=False)
    # 2. the line, rendered by vertical coverage, on top of the ahoge base
    for x in range(X0, X1 + 1):
        c = float(np.polyval(pc, x)); w = wl + (wr - wl) * (x - 816) / 40.0
        for y in range(int(np.floor(c - w / 2)) - 1, int(np.ceil(c + w / 2)) + 2):
            cov = max(0.0, min(y + 0.5, c + w / 2) - max(y - 0.5, c - w / 2))
            if cov <= 0:
                continue
            new = cov * ink + (1 - cov) * out[y, x]
            if luma(new[None])[0] < luma(out[y, x][None])[0]:
                out[y, x] = new
    return out


def lock_single_line(ctx, k):
    """Left hair lock: where the lock's inner edge runs down along the hair's outline (y ~246-340) the two lines read
    as one doubled line with a 1-px lock sliver between them; the lock edge is merged into the outline: the sliver
    and the faint second line left of the outline's core become the loop's background, and the outline's left AA
    pixel is re-mixed against that background."""
    img = ctx.img[k].astype(np.float32)
    out = img.copy()
    L = luma(img)
    gap = np.array([202.0, 202.0, 202.0], np.float32)
    ink = np.array(_ink_of(img, 690, 250, 705, 320), np.float32)
    Li = float(luma(ink[None])[0])
    for y in range(246, 341):
        x = 706
        while x > 688 and L[y, x] >= 70:
            x -= 1
        if x <= 688:
            continue
        while x > 686 and L[y, x - 1] < 70:
            x -= 1
        xl = x  # left end of the outline core
        # the gap's background must be reached within 5 px to the left, else this row is not the doubled part
        xs = [xx for xx in range(xl - 2, xl - 7, -1) if np.abs(img[y, xx] - gap).max() < 8]
        if not xs:
            continue
        xg = xs[0]
        for xx in range(xg + 1, xl - 1):
            out[y, xx] = gap
        a = float(np.clip((202.0 - L[y, xl - 1]) / (202.0 - Li), 0, 0.6))
        out[y, xl - 1] = a * ink + (1 - a) * gap
    return out


def dot_clean(img, zone, thr=8.0, size=5):
    """Isolated dark dots inside zone (luma below the local median by > thr, not part of a line: the dark set is
    small) are replaced by the per-channel local median."""
    out = img.astype(np.float32).copy()
    L = luma(out)
    med = ndi.median_filter(L, size=size)
    cand = zone & (L < med - thr)
    lab, n = ndi.label(cand, structure=np.ones((3, 3)))
    if n == 0:
        return out
    sz = ndi.sum(cand, lab, np.arange(1, n + 1))
    ok = np.zeros(n + 1, bool); ok[1:] = sz <= 4
    m = ok[lab]
    if m.any():
        medc = np.stack([ndi.median_filter(out[..., c], size=size) for c in range(3)], -1)
        out[m] = medc[m]
    return out


def shoulder_dots(ctx, k):
    img = ctx.img[k]
    z = pb.pmask(img.shape, "975,438;1040,456;1040,472;975,452") | pb.pmask(img.shape, "640,452;714,438;714,448;640,470")
    return dot_clean(img, z, thr=7.0)


def restore_boxes(boxes):
    """Paint op factory: put the v14 pixels back inside the given boxes (x0, y0, x1, y1 inclusive)."""
    def f(ctx, k):
        out = ctx.img[k].astype(np.float32).copy()
        for (x0, y0, x1, y1) in boxes:
            out[y0:y1 + 1, x0:x1 + 1] = ctx.base[k][y0:y1 + 1, x0:x1 + 1]
        return out
    return f


def lh_inner_stroke(ctx, k):
    """Left hand: the finger-separation stroke that runs 2-6 px inside the re-inked outline (y 1256-1292) had been
    thinned to a 1-px aliased line by the outline re-ink; it is v14's again (only right of the new outline's core + 2)."""
    out = ctx.img[k].astype(np.float32).copy()
    L = luma(out)
    for y in range(1254, 1294):
        x = 412
        while x < 440 and L[y, x] >= 100:
            x += 1
        if x >= 440:
            continue
        while x < 445 and L[y, x + 1] < 100:
            x += 1
        x0, x1 = x + 2, min(x + 12, 450)
        out[y, x0:x1 + 1] = ctx.base[k][y, x0:x1 + 1]
    return out


def flank_tan_tooth(ctx, k):
    """Right flank: the tan line runs straight on into the rim band (measured slope ~0.38 px/px from x 986-991);
    the soft tooth / notch it made at the band edge (x 992-997, y 940-947) is re-rendered (4x4 supersampled):
    tan above / pale below the tan line, band right of the band's measured inner edge (x = 991.5 + 0.5 (y - 934))."""
    out = ctx.img[k].astype(np.float32).copy()
    tan = np.array([228, 163, 138], np.float32)
    pale = np.array([246, 209, 182], np.float32)
    band = np.array([197, 206, 217], np.float32) if k == "bare" else np.array([200, 209, 219], np.float32)
    o = (np.arange(4) + 0.5) / 4 - 0.5
    for y in range(938, 953):
        for x in range(986, 1001):
            sx, sy = np.meshgrid(x + o, y + o)
            inb = sx > 991.5 + (0.5 if k == "bare" else 0.44) * (sy - 934)
            fb = float(inb.mean())
            if fb >= 1.0:
                continue
            tn = (~inb) & (sy < 944.3 + 0.38 * (sx - 986))
            ft = float(tn.mean())
            out[y, x] = fb * band + ft * tan + (1 - fb - ft) * pale
    return out


def soft_edges(box, sigma=1.0, ink_l=130.0, grad=6.0):
    """Paint op factory: anti-alias the hard, stair-stepped edges of a flat shading shape inside box (normalized
    gaussian that ignores ink pixels, applied only on edge pixels away from ink)."""
    def f(ctx, k):
        img = ctx.img[k].astype(np.float32)
        out = img.copy()
        x0, y0, x1, y1 = box
        sub = img[y0:y1, x0:x1]
        L = luma(sub)
        ok = (L >= ink_l) & ~ndi.binary_dilation(L < ink_l, iterations=2)
        w = ndi.gaussian_filter(ok.astype(np.float32), sigma)
        bl = np.stack([ndi.gaussian_filter(sub[..., c] * ok, sigma) for c in range(3)], -1) / np.maximum(w, 1e-6)[..., None]
        gx = ndi.sobel(L, 1); gy = ndi.sobel(L, 0)
        edge = (np.hypot(gx, gy) > grad * 4) & ok
        edge = ndi.binary_dilation(edge, iterations=1) & ok
        s2 = sub.copy()
        s2[edge] = bl[edge]
        out[y0:y1, x0:x1] = s2
        return out
    return f


def light_fit(box, seed, lmin=140.0, dot_max=6, keep_aa=True):
    """Paint op factory: the light shading patch (belt end cap) that contains seed is refilled with a smooth
    quadratic colour fit of its own pixels (streaks and smears gone); small dark specks fully inside the patch are
    filled too. Line pixels and the patch's anti-aliased rim are kept."""
    def f(ctx, k):
        out = ctx.img[k].astype(np.float32).copy()
        x0, y0, x1, y1 = box
        sub = out[y0:y1, x0:x1]
        L = luma(sub)
        lt = L > lmin
        lab, n = ndi.label(lt)
        sid = lab[seed[1] - y0, seed[0] - x0]
        if sid == 0:
            return out
        P = lab == sid
        # specks: small non-light components enclosed by the patch
        holes = ndi.binary_fill_holes(P) & ~P
        hl, hn = ndi.label(holes)
        if hn:
            hs = ndi.sum(holes, hl, np.arange(1, hn + 1))
            small = np.zeros(hn + 1, bool); small[1:] = hs <= dot_max
            P = P | small[hl]
        core = P & ~(ndi.binary_dilation(~P, iterations=1)) if keep_aa else P
        fitm = P & (L > lmin)
        yy, xx = np.nonzero(fitm)
        X = np.stack([np.ones_like(xx), xx, yy, xx * xx, xx * yy, yy * yy], 1).astype(np.float64)
        Yc = sub[fitm].astype(np.float64)
        coef, *_ = np.linalg.lstsq(X, Yc, rcond=None)
        yy2, xx2 = np.nonzero(P)
        X2 = np.stack([np.ones_like(xx2), xx2, yy2, xx2 * xx2, xx2 * yy2, yy2 * yy2], 1).astype(np.float64)
        fit = X2 @ coef
        new = sub.copy()
        new[yy2, xx2] = fit
        # rim pixels (touching non-patch): keep their own luma offset from the fit only where they were darker (AA)
        rim = P & ~core
        ry, rx = np.nonzero(rim)
        for (yv, xv) in zip(ry, rx):
            if L[yv, xv] < lmin + 25:
                new[yv, xv] = sub[yv, xv]
        out[y0:y1, x0:x1] = new
        return out
    return f


def side_edge_L(ctx, k):
    """Clothed left shorts side: the edge between the light side highlight and the denim (y 1010-1058) was
    stair-stepped; it is re-rendered as a straight 4x4-supersampled edge along the fitted boundary, both colours
    taken from v14 a few px away on each side of it."""
    out = ctx.img[k].astype(np.float32).copy()
    v = ctx.base[k].astype(np.float32)
    L = luma(v)
    ys, xs = [], []
    for y in range(1012, 1057):
        row = L[y, 605:640]
        # rightmost light pixel followed by denim
        j = None
        for x in range(len(row) - 2, 0, -1):
            if row[x] > 125 and row[x + 1] <= 125 and row[x + 2] < 110:
                j = x
                break
        if j is None:
            continue
        a, b = row[j], row[j + 1]
        xs.append(605 + j + 0.5 + (a - 125) / max(a - b, 1e-3))
        ys.append(y + 0.5)
    ys = np.array(ys); xs = np.array(xs)
    if len(ys) < 10:
        return out
    c = np.polyfit(ys, xs, 2)
    S = 4
    for y in range(1012, 1057):
        xb_row = np.polyval(c, y + 0.5)
        for x in range(int(xb_row) - 3, int(xb_row) + 4):
            if L[y, x] < 45:
                continue
            sy = y + (np.arange(S) + 0.5) / S
            sx = x + (np.arange(S) + 0.5) / S
            xb = np.polyval(c, sy)
            cov_d = ((sx[None, :] > xb[:, None])).mean()   # denim share
            colA = v[y, int(np.floor(xb_row)) - 3]
            colB = v[y, int(np.ceil(xb_row)) + 3]
            out[y, x] = colA * (1 - cov_d) + colB * cov_d
    return out


def cuff_aa(ctx, k):
    """Clothed glove cuffs: where the copied bare forearm line runs into the cuff opening, its anti-aliased rim
    pixels were mixed with bare's background; they are re-mixed with the cuff interior that is there in clothed."""
    out = ctx.img[k].astype(np.float32).copy()
    bare = ctx.img["bare"].astype(np.float32)
    v = ctx.base[k].astype(np.float32)
    fm = np.zeros(out.shape[:2], bool)
    for (x0, y0, x1, y1) in ((400, 1030, 575, 1120), (1085, 1030, 1265, 1120)):
        fm[y0:y1, x0:x1] = True
    red = (v[..., 1] < 0.5 * v[..., 0]) & (v[..., 2] < 0.6 * v[..., 0]) & (v[..., 0] > 35) & fm
    near = ndi.binary_dilation(red, iterations=8)
    Lb = luma(bare)
    bgb = np.abs(bare - 202).max(-1) < 6
    bgc = np.abs(out - 202).max(-1) < 6
    aa = fm & near & ndi.binary_dilation(bgb, iterations=1) & ~bgb & (Lb > 12) & (Lb < 195) & ~bgc
    aa &= ~(bare[..., 2] > bare[..., 0] + 4)   # not band pixels
    aa &= (np.abs(out - bare).max(-1) < 0.5)   # only pixels the arm copy brought over
    ink = np.array([18.0, 14.0, 16.0])
    cov = np.clip((202.0 - Lb) / (202.0 - 15.0), 0, 1)
    ys, xs = np.nonzero(aa)
    for y, x in zip(ys, xs):
        # the clothed colour behind: v14 there unless v14 is bg (then keep as is)
        behind = v[y, x]
        if np.abs(behind - 202).max() < 6:
            continue
        if luma(behind[None])[0] > 120:
            # v14 had skin / band there: use the darkest clothed neighbour that is not bare's line (cuff interior)
            continue
        out[y, x] = cov[y, x] * ink + (1 - cov[y, x]) * behind
    return out


def streak_smooth(y0, y1, x1, slope, sigma=1.6, half=4, lmin_edge=60.0):
    """Paint op factory: the dotted highlight beside a near-vertical internal stroke (rows y0..y1, from just right of
    the outline core to x1) is smoothed ALONG the stroke direction (x = x_c + slope * dy), so the dots join into
    a continuous line while the stroke stays sharp across."""
    from scipy.ndimage import map_coordinates
    def f(ctx, k):
        out = ctx.img[k].astype(np.float32).copy()
        L = luma(out)
        t = np.arange(-half, half + 1, dtype=np.float32)
        wts = np.exp(-0.5 * (t / sigma) ** 2); wts /= wts.sum()
        src = out.copy()
        for y in range(y0, y1 + 1):
            # start 2 px right of the outline core end in this row
            x = 396
            while x < x1 and L[y, x] >= lmin_edge:
                x += 1
            while x < x1 and L[y, x] < lmin_edge:
                x += 1
            xs0 = x + 1
            for xx in range(xs0, x1 + 1):
                py = y + t
                px = xx + slope * t
                ok = (py >= y0 - 1) & (py <= y1 + 1)
                vals = np.stack([map_coordinates(src[..., c], [py, px], order=1) for c in range(3)], 1)
                ww = wts * ok
                out[y, xx] = (vals * ww[:, None]).sum(0) / max(ww.sum(), 1e-6)
        return out
    return f


def ink_holes(boxes, ink_l=45.0, need=3):
    """Paint op factory: single lighter pixels inside an ink line (>= need of their 4 neighbours are ink) are
    filled with the mean of those ink neighbours."""
    def f(ctx, k):
        out = ctx.img[k].astype(np.float32).copy()
        for _ in range(2):
            L = luma(out)
            for (x0, y0, x1, y1) in boxes:
                for y in range(y0, y1 + 1):
                    for x in range(x0, x1 + 1):
                        if L[y, x] < ink_l:
                            continue
                        nb = [(y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)]
                        dk = [p for p in nb if L[p] < ink_l]
                        if len(dk) >= need:
                            out[y, x] = np.mean([out[p] for p in dk], 0)
        return out
    return f


def two_tone(box, sig_shape=1.2, sig_col=3.0, sig_aa=0.6, ink_l=95.0, lthr=None, keep_frk=True):
    """Paint op factory: a ragged band / skin boundary with crumbs (skin specks in the band, band specks in the
    skin) inside box is redrawn: the band-or-skin map is smoothed, both colours are the local averages of their
    own pixels, and the new boundary is anti-aliased. Ink and freckles are kept."""
    def f(ctx, k):
        out = ctx.img[k].astype(np.float32).copy()
        x0, y0, x1, y1 = box
        sub = out[y0:y1, x0:x1].copy()
        L = luma(sub)
        ink = L < ink_l
        inkd = ndi.binary_dilation(ink, iterations=1)
        band = ((sub[..., 2] > sub[..., 0] - 5) if lthr is None else (L > lthr)) & ~ink
        skin = ~band & ~ink
        def nconv(mask, s):
            w = ndi.gaussian_filter(mask.astype(np.float32), s)
            c = np.stack([ndi.gaussian_filter(sub[..., i] * mask, s) for i in range(3)], -1)
            return c / np.maximum(w, 1e-6)[..., None], w
        skin_c, _ = nconv(skin, sig_col)
        frk = skin & (luma(sub) < luma(skin_c) - 12) if keep_frk else np.zeros_like(skin)
        skin2 = skin & ~frk
        skin_c, ws = nconv(skin2, sig_col)
        band_c, wb = nconv(band, sig_col)
        m = ndi.gaussian_filter(band.astype(np.float32), sig_shape) / np.maximum(
            ndi.gaussian_filter((~ink).astype(np.float32), sig_shape), 1e-6)
        mb = (m > 0.5).astype(np.float32)
        al = ndi.gaussian_filter(mb, sig_aa)
        new = al[..., None] * band_c + (1 - al[..., None]) * skin_c
        sel = ~inkd & ~frk & (ws > 0.02) & (wb > 0.02)
        # feather into the untouched surroundings over 3 px at the box edges
        hh, ww_ = sel.shape
        yy, xx = np.mgrid[0:hh, 0:ww_]
        fe = np.clip(np.minimum.reduce([yy, xx, hh - 1 - yy, ww_ - 1 - xx]) / 3.0, 0, 1)[..., None]
        blend = np.where(sel[..., None], fe * new + (1 - fe) * sub, sub)
        out[y0:y1, x0:x1] = blend
        return out
    return f


def dir_smooth(poly, dvec, sigma=1.8, half=5, ink_l=90.0):
    """Paint op factory: non-ink pixels inside poly are smoothed along direction dvec (dashed highlight rows become
    continuous); ink pixels are neither changed nor sampled."""
    from scipy.ndimage import map_coordinates
    def f(ctx, k):
        out = ctx.img[k].astype(np.float32).copy()
        src = out.copy()
        L = luma(src)
        okm = (L >= ink_l).astype(np.float32)
        z = pb.pmask(out.shape, poly) & (L >= ink_l)
        d = np.asarray(dvec, float); d /= np.linalg.norm(d)
        t = np.arange(-half, half + 1, dtype=np.float32)
        wts = np.exp(-0.5 * (t / sigma) ** 2)
        ys, xs = np.nonzero(z)
        for y, x in zip(ys, xs):
            px = x + d[0] * t; py = y + d[1] * t
            okv = map_coordinates(okm, [py, px], order=0)
            ww = wts * (okv > 0.5)
            vals = np.stack([map_coordinates(src[..., c], [py, px], order=1) for c in range(3)], 1)
            out[y, x] = (vals * ww[:, None]).sum(0) / max(ww.sum(), 1e-6)
        return out
    return f


def pocket_clean(boxes, max_bg=15, max_lt=4):
    """Paint op factory: small background-grey pockets (<= max_bg px, not connected to the open background) and
    small light/white dots (<= max_lt px) inside dark strap regions are filled with the median of their ring."""
    def f(ctx, k):
        out = ctx.img[k].astype(np.float32).copy()
        for (x0, y0, x1, y1) in boxes:
            sub = out[y0:y1, x0:x1]
            L = luma(sub)
            bgp = np.abs(sub - 202).max(-1) < 10
            lab, n = ndi.label(bgp, structure=np.ones((3, 3)))
            fixm = np.zeros(L.shape, bool)
            if n:
                sz = ndi.sum(bgp, lab, np.arange(1, n + 1))
                small = np.zeros(n + 1, bool); small[1:] = sz <= max_bg
                fixm |= small[lab]
            med = ndi.median_filter(L, size=5)
            lt = (L > med + 40) & (L > 150) & ~bgp
            lab2, n2 = ndi.label(lt, structure=np.ones((3, 3)))
            if n2:
                sz2 = ndi.sum(lt, lab2, np.arange(1, n2 + 1))
                small2 = np.zeros(n2 + 1, bool); small2[1:] = sz2 <= max_lt
                fixm |= small2[lab2]
            if not fixm.any():
                continue
            lab3, n3 = ndi.label(fixm, structure=np.ones((3, 3)))
            for j in range(1, n3 + 1):
                cm = lab3 == j
                ring = ndi.binary_dilation(cm, iterations=1) & ~cm & ~fixm & ~bgp
                if ring.sum() < 2:
                    continue
                sub[cm] = np.median(sub[ring], 0)
            out[y0:y1, x0:x1] = sub
        return out
    return f


def strap_side_skin(poly, box):
    """Paint op factory (clothed): beside a flip-flop strap, bare's lobe crease / old band fragments that the strap
    only half covers are filled with the skin around them (the strap and its own outline stay)."""
    def f(ctx, k):
        img = ctx.img[k].astype(np.float32)
        z = pb.pmask(img.shape, poly)
        sm = strap_mask(ctx, box)
        L = luma(img)
        R, G, B = img[..., 0], img[..., 1], img[..., 2]
        skin = (R > B + 30) & (L > 85)
        bgp = np.abs(img - 202).max(-1) < 8
        outl = ndi.binary_dilation(bgp, iterations=5) & (L < 150)
        hole = z & ~sm & ((L < 85) | (B > R - 10)) & ~bgp & ~outl
        hole = ndi.binary_dilation(hole, iterations=1) & z & ~sm & ~bgp & ~outl
        known = ndi.binary_dilation(hole, iterations=4) & ~hole & skin & ~sm
        return pb.fill_hole(img, hole, known, grain=True)
    return f


def edge_patch(pts, width=2.6, side=1, ink=(10.0, 6.0, 7.0), bgc=(203.0, 202.0, 202.0), S=4):
    """Paint op factory: a notched / stepped piece of outline whose OUTER edge is x = f(y) (pts: (x, y) list, y
    increasing; side=+1: background to the right) is redrawn as an anti-aliased ink band of `width` px inside the
    edge; background outside; deeper pixels untouched unless they are background-grey (then ink)."""
    P = np.asarray(pts, float)
    def f(ctx, k):
        out = ctx.img[k].astype(np.float32).copy()
        y0, y1 = int(np.floor(P[0, 1])), int(np.ceil(P[-1, 1]))
        ink_ = np.asarray(ink, np.float32); bg_ = np.asarray(bgc, np.float32)
        for y in range(y0, y1):
            exr = np.interp(y + 0.5, P[:, 1], P[:, 0])
            for x in range(int(exr) - int(width) - 3, int(exr) + 3):
                sy = y + (np.arange(S) + 0.5) / S
                sx = x + (np.arange(S) + 0.5) / S
                ex = np.interp(sy, P[:, 1], P[:, 0])[:, None]
                d = (sx[None, :] - ex) * side          # > 0: outside (background)
                f_bg = (d > 0).mean()
                f_ink = ((d <= 0) & (d > -width)).mean()
                f_in = 1 - f_bg - f_ink
                cur = out[y, x]
                inner = cur if np.abs(cur - 202).max() >= 8 else ink_
                out[y, x] = f_bg * bg_ + f_ink * ink_ + f_in * inner
        return out
    return f
