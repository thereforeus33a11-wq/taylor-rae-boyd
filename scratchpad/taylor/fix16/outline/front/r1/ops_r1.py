B = ["--band", "full", "--band-width", "6.5", "--band-color", "176,185,197"]
L = ["--smooth", "80"]
INK = ["--ink-color", "14,10,10"]


def R(n, k, a, **kw):
    a = [v for v in a]
    if "--ink-color" in a:
        i = a.index("--ink-color")
        a = a[:i] + a[i + 2:]
    a = a + INK
    d = {"n": n, "t": "reink", "k": k, "a": a, "resid": 7}
    d.update(kw)
    return d

import numpy as _np
from scipy import ndimage as _ndi


def rowclean_op(name, kind, rows, xr, bg_side=-1, band_rgb=(176, 185, 197), flatten=False, aa=2):
    """Rows where two line pieces overlap: clear stray ink on the background side of the main line core and
    flatten over-light band pixels on the skin side to the band colour."""
    def f(ctx, k):
        img = ctx.img[k].copy()
        bgm = ctx.bgm[k]
        Lw = _np.array([0.2126, 0.7152, 0.0722])
        for y in range(rows[0], rows[1]):
            L = img[y, xr[0]:xr[1]] @ Lw
            core = _np.nonzero(L < 40)[0]
            if not len(core):
                continue
            runs = _np.split(core, _np.nonzero(_np.diff(core) > 1)[0] + 1)
            main = max(runs, key=len)
            if bg_side < 0:
                edge = xr[0] + main[0] - aa
                for x in range(xr[0], edge):
                    img[y, x] = bgm[y, x]
                for x in range(xr[0] + main[-1] + 2, min(xr[1], xr[0] + main[-1] + 9)):
                    if img[y, x] @ Lw > 192:
                        img[y, x] = band_rgb
            else:
                edge = xr[0] + main[-1] + 3
                for x in range(edge, xr[1]):
                    img[y, x] = bgm[y, x]
                if flatten:
                    for x in range(max(xr[0], xr[0] + main[0] - 9), xr[0] + main[0] - 1):
                        if img[y, x] @ Lw > 192:
                            img[y, x] = band_rgb
        return img
    return {"n": name, "t": "paint", "k": kind, "f": f}


LEGS = [
  R("Lout", "bare", ["--box", "540", "1290", "660", "2335", "--pick", "576,1800", "--smooth", "110"] + B),
  R("Lin", "bare", ["--box", "680", "1290", "800", "2300", "--pick", "731,1800", "--width-ramp", "60"] + L + B),
  R("Rin", "bare", ["--box", "800", "1290", "930", "2270", "--pick", "871,1800", "--width-ramp", "60"] + L + B),
  R("Rout", "bare", ["--box", "960", "1290", "1080", "2335", "--pick", "1031,1800"] + L + B),
  {"n": "RkneeStrokeKeep", "t": "restore", "k": "bare", "mask_f": lambda ctx, k: knee_stroke_mask(ctx, k)},
]
WAIST = [
  # round 1: each torso side is ONE guided trace from below the chest box down the waist, past the hair-wedge tip
  # and down the hip into the leg chain (no op end between the armpit and the hip)
  R("LtorsoB", "bare", ["--trace", __import__("guides").LTORSO, "--trace-out=-1,0", "--trace-ctx", "14", "--smooth", "130",
                        "--width-target", "3.8"] + B),
  R("RtorsoB", "bare", ["--trace", __import__("guides").RTORSO, "--trace-out=1,0", "--trace-ctx", "14", "--smooth", "90",
                        "--width-target", "3.8"] + B),
]
BA = ["--band", "full", "--band-width", "5.0", "--band-color", "176,185,197"]
from guides import LOUT_ARM, ROUT_ARM, LIN_ARM, RIN_ARM


def junc_op(name, kind, poly, d=1.0, garment_only=False):
    """Junction keep: where another stroke (hair strand, wedge outline) meets a re-inked line, put the v14 pixels back
    on the outer side of the new line (changed pixels at least d px from the new ink core, or darker in v14), so the
    other stroke runs into the new line as before instead of being cut by the re-ink's fill."""
    def f(ctx, k):
        from drive import poly_mask
        img = ctx.img[k]
        base = ctx.base[k]
        m = poly_mask(img.shape, [tuple(p) for p in poly])
        Lw = _np.array([0.299, 0.587, 0.114])
        Ln, Lb = img @ Lw, base @ Lw
        core = Ln < 100
        dist = _ndi.distance_transform_edt(~core)
        chg = (img != base).any(-1)
        take = m & chg & ((dist >= d) | (Lb <= Ln))
        if garment_only:  # only pixels the base draws in a garment colour (bluish lining/denim)
            take &= (base[..., 2] - base[..., 0]) > 10
        out = img.copy()
        out[take] = base[take]
        return out
    return {"n": name, "t": "paint", "k": kind, "f": f}



def strand_end_op(name, kind, poly, y0, y1, sigma=4.0, dark=14.0):
    """Hair strands inside a fill that stop square at a patch seam: their darkness fades out between y0 and y1 (a
    tapered end) and the fill below y0 is replaced by a smooth (masked Gaussian) fill, so the seam goes too."""
    def f(ctx, k):
        from drive import poly_mask
        img = ctx.img[k].astype(_np.float64)
        m = poly_mask(img.shape, [tuple(p) for p in poly])
        Lw = _np.array([0.299, 0.587, 0.114])
        Lm = img @ Lw
        big = _ndi.binary_dilation(m, iterations=8)
        med = _np.median(Lm[m])
        fillpx = big & (Lm > med - dark)
        wsum = _ndi.gaussian_filter(fillpx.astype(float), sigma)
        F = _np.stack([_ndi.gaussian_filter(img[..., c] * fillpx, sigma) for c in range(3)], -1) / _np.maximum(wsum, 1e-6)[..., None]
        yy = _np.arange(img.shape[0])[:, None] * _np.ones((1, img.shape[1]))
        t = _np.clip((yy - y0) / max(1.0, y1 - y0), 0, 1)
        a = 1 - t * t * (3 - 2 * t)
        out = img.copy()
        out[m] = F[m] + (img[m] - F[m]) * a[m][:, None]
        return out
    return {"n": name, "t": "paint", "k": kind, "f": f}


def _region(shape, poly=None, box=None):
    from drive import poly_mask
    if poly is not None:
        return poly_mask(shape, [tuple(p) for p in poly])
    m = _np.zeros(shape[:2], bool)
    x0, y0, x1, y1 = box
    m[y0:y1, x0:x1] = True
    return m


def inksmooth_op(name, kind, poly=None, box=None, sigma=0.7, ink=(14, 10, 10), grow=0.0, feather=3, line_a=0.3, win=7, core_a=0.8, taper_lo=0.55):
    """Ink-line clean-up for small shapes (fingers, toes): the line coverage (darkness relative to the local fill,
    against the standard ink) is upsampled 4x, smoothed (sigma px), re-thresholded at half coverage (shifted by
    `grow` px) and rendered back anti-aliased in the standard ink over the colours found beside the line (nearest
    pixel outside the line zone), so lumps, stair-steps and soft blotchy edges go while the line keeps its course
    and width. Only the line zone (line + 2 px) changes; changes fade out over `feather` px at the region border."""
    def f(ctx, k):
        from scipy.ndimage import zoom
        img = ctx.img[k].astype(_np.float64)
        H, W = img.shape[:2]
        reg = _region(img.shape, poly, box)
        ys, xs = _np.nonzero(reg)
        y0, y1 = max(0, ys.min() - 12), min(H, ys.max() + 13)
        x0, x1 = max(0, xs.min() - 12), min(W, xs.max() + 13)
        sub = img[y0:y1, x0:x1]
        L = sub @ _np.array([0.299, 0.587, 0.114])
        Li = float(_np.dot(ink, [0.299, 0.587, 0.114]))
        Lmax = _ndi.grey_dilation(L, size=(win, win))
        a = _np.clip((Lmax - L) / _np.maximum(Lmax - Li, 30.0), 0, 1)
        line = a > line_a
        lab, n = _ndi.label(line)
        sz = _ndi.sum(line, lab, range(1, n + 1))
        pk = _ndi.maximum(a, lab, range(1, n + 1))
        line = _np.isin(lab, 1 + _np.nonzero((sz >= 6) & (pk >= core_a))[0])
        # tapered ends and faint parts of a line keep their original pixels (peak darkness below full ink)
        peak = _ndi.grey_dilation(a, size=(3, 3))
        solid = _np.clip((peak - taper_lo) / (core_a - taper_lo), 0, 1)
        solid = solid * solid * (3 - 2 * solid)
        S = 4
        A = zoom(a * _ndi.binary_dilation(line, iterations=1), S, order=1)
        A = _ndi.gaussian_filter(A, sigma * S)
        thr = 0.5 - 0.2 * grow
        a2 = (A > thr).astype(float).reshape(a.shape[0], S, a.shape[1], S).mean((1, 3))
        zone = _ndi.binary_dilation(line, iterations=2)
        near = _ndi.binary_dilation(line, iterations=1)
        _, (iy, ix) = _ndi.distance_transform_edt(near, return_indices=True)
        fill = sub[iy, ix]
        out_sub = fill * (1 - a2[..., None]) + _np.array(ink, float) * a2[..., None]
        r = (reg[y0:y1, x0:x1] & zone).astype(float) * _ndi.grey_erosion(solid, size=(3, 3))
        if feather:
            r = r * _np.clip(_ndi.distance_transform_edt(reg[y0:y1, x0:x1]) / feather, 0, 1)
        res = sub * (1 - r[..., None]) + out_sub * r[..., None]
        out = img.copy()
        out[y0:y1, x0:x1] = res
        return out
    return {"n": name, "t": "paint", "k": kind, "f": f}


def skinsmooth_op(name, kind, poly=None, box=None, sigma=3.0, ink_l=110.0, feather=2):
    """Blotches and specks on a small skin area (thumb, toe): skin pixels are replaced by a masked Gaussian of the
    skin around them (ink lines excluded and kept), so the shading gradient stays and the mottling goes."""
    def f(ctx, k):
        img = ctx.img[k].astype(_np.float64)
        reg = _region(img.shape, poly, box)
        L = img @ _np.array([0.299, 0.587, 0.114])
        skin = L > ink_l
        inkn = _ndi.binary_dilation(~skin, iterations=2)
        use = skin & ~inkn & _ndi.binary_dilation(reg, iterations=int(3 * sigma))
        w = _ndi.gaussian_filter(use.astype(float), sigma)
        F = _np.stack([_ndi.gaussian_filter(img[..., c] * use, sigma) for c in range(3)], -1) / _np.maximum(w, 1e-6)[..., None]
        m = reg & skin & ~inkn & (w > 0.05)
        r = _np.clip(_ndi.distance_transform_edt(reg) / max(feather, 1), 0, 1) * m
        out = img * (1 - r[..., None]) + F * r[..., None]
        return out
    return {"n": name, "t": "paint", "k": kind, "f": f}


def toesep_op(name, kind, seps, ink=(14, 10, 10)):
    """Toe separators: the old blunt bars are erased (each row filled by interpolating the skin 4 px either side)
    and redrawn as one tapered, slightly bowed stroke from a fine tip down into the toe-bottom contour.
    seps: (x_top, y_top, x_bot, y_bot, w, bow)."""
    def f(ctx, k):
        import paint
        img = ctx.img[k].astype(_np.float64)
        out = img.copy()
        Lw = _np.array([0.299, 0.587, 0.114])
        H, W = img.shape[:2]
        yy, xx = _np.mgrid[0:H, 0:W]
        for (xt, yt, xb, yb, w, bow) in seps:
            t = _np.clip((yy - yt) / max(1.0, yb - yt), 0, 1)
            xc = xt + (xb - xt) * t
            band = (_np.abs(xx - xc) <= 3.5) & (yy >= yt - 5) & (yy <= yb - 4)
            m = band & ((out @ Lw) < 165)
            m = _ndi.binary_dilation(m, iterations=1) & (_np.abs(xx - xc) <= 4.5) & (yy >= yt - 6) & (yy <= yb - 3)
            if m.any():
                out = paint.fill_skin(out, m).astype(_np.float64)
        for (xt, yt, xb, yb, w, bow) in seps:
            mid = ((xt + xb) / 2 + bow, (yt + yb) / 2)
            cov = paint.stroke_cov(img.shape, [(xt, yt - 2), mid, (xb, yb)],
                                   paint.taper_profile(w, tip0=0.2, tip1=w + 0.5, L0=0.4, L1=0.12))
            out = paint.composite(out, cov, ink)
        return out
    return {"n": name, "t": "paint", "k": kind, "f": f}

AT = ["--trace-ctx", "14", "--smooth", "80"]
ARMS = [
  # round 1: each arm side is ONE guided trace (shoulder or armpit to wrist), so there is no op end on the arm; the
  # trace runs straight through the hair-lock and hair-wedge junctions, which are then given back their v14 pixels
  # outside the new line (junc_op)
  R("LarmOutB", "bare", ["--trace", LOUT_ARM, "--trace-out=-1,-0.3", "--width-target", "3.7",
                         "--width-at", "466,1170,2.3,50,60", "--corner", "451.5,1193", "--band-at", "451.5,1193,0,30,6", "--band-at", "585,445,0,40,115"] + AT + BA),
  R("RarmOutB", "bare", ["--trace", ROUT_ARM, "--trace-out=1,-0.3", "--width-target", "3.7",
                         "--width-at", "1134,1170,2.3,50,60", "--corner", "1149.5,1192", "--band-at", "1149.5,1192,0,30,6", "--band-at", "1015,445,0,40,115"] + AT + BA),
  R("LarmInB", "bare", ["--trace", LIN_ARM, "--trace-out=1,0.2", "--width-target", "3.5",
                        "--width-at", "535,1140,2.4,50,45", "--band-at", "639,568,0,30,20"] + AT + BA),
  R("RarmInB", "bare", ["--trace", RIN_ARM, "--trace-out=-1,0.2", "--width-target", "3.5",
                        "--width-at", "1065,1140,2.4,50,45", "--band-at", "961,568,0,30,20"] + AT + BA),
  junc_op("LarmLockJ", "bare", [(498, 745), (545, 745), (539.5, 770), (534, 790), (530, 800), (526, 810), (522, 820),
                                (519, 830), (516.5, 840), (498, 840)]),
  junc_op("LshLockJ", "bare", [(533, 578), (553, 578), (552.5, 594), (552, 642), (533, 642)]),
  junc_op("RarmLockJ2", "bare", [(1086, 835), (1110, 835), (1110, 878), (1092.5, 878), (1090.5, 860), (1087.5, 845)]),
  junc_op("RarmLockJ", "bare", [(1042.5, 525), (1075, 525), (1075, 592), (1046.5, 592), (1045.5, 570), (1044, 550), (1043, 535)]),
  # hair wedges between the inner arm and the torso: their fill, strands and outline keep v14 pixels beside both lines
  junc_op("LwedgeJ", "bare", [(643, 688), (643, 700), (646, 712), (648, 724), (651, 736), (653, 748), (655, 760),
                              (655, 772), (656, 784), (657, 796), (658, 808), (657, 820), (657, 832), (656, 844), (653, 856),
                              (651, 868), (647, 880), (644, 886), (639, 880), (630, 868), (624, 856), (620, 844), (610, 830), (609, 820), (609, 808), (610, 796), (611, 784), (613, 772), (615, 760), (616, 748), (618, 736), (620, 724), (622.5, 712), (624.5, 700), (626, 688)]),
  junc_op("RwedgeJ", "bare", [(957, 688), (957, 700), (954, 712), (952, 724), (949, 736), (947, 748), (945, 760),
                              (945, 772), (944, 784), (943, 796), (942, 808), (943, 820), (943, 832), (944, 844), (947, 856),
                              (949, 868), (953, 880), (956, 886), (960, 880), (969, 868), (975, 856), (979, 844), (990, 830), (991, 820), (991, 808), (990, 796), (989, 784), (987, 772), (985, 760), (984, 748), (982, 736), (980, 724), (978, 712), (976, 700), (974, 688)]),
  strand_end_op("LstrandEnd", "bare", [(612, 802), (633, 802), (633, 830), (622, 830), (619, 822), (613, 821)], 806, 821),
  strand_end_op("RstrandEnd", "bare", [(968, 802), (989, 802), (988, 821), (982, 822), (979, 830), (967, 830)], 806, 821),
]
import sys as _s
_s.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/front/work")
import numpy as _np
from scipy import ndimage as _ndi


def boost_op(name, kind, box, grow=0.6, smooth=1.0, prot_zones=()):
    def f(ctx, k):
        from inkboost import boost
        img = ctx.img[k]
        x0, y0, x1, y1 = box
        reg = _np.zeros(img.shape[:2], bool)
        reg[y0:y1, x0:x1] = True
        L = img @ _np.array([0.2126, 0.7152, 0.0722])
        bg = (_np.abs(img - ctx.bgm[k]).max(-1) < 6) & ((img.max(-1) - img.min(-1)) < 10)
        seeds = (L < 110) & _ndi.binary_dilation(bg, iterations=4)
        prot = _np.zeros(img.shape[:2], bool)
        for z in prot_zones:
            if z in ctx.zones[k]:
                prot |= _ndi.binary_dilation(ctx.zones[k][z], iterations=1)
        return boost(img, reg, grow=grow, smooth=smooth, seeds=seeds, protect=prot)
    return {"n": name, "t": "paint", "k": kind, "f": f}



HW = ["--smooth", "40", "--band", "off", "--width-target", "3.4", "--ink-color", "7,6,6"]
HANDS = [
  # round 1: the wrists are part of the arm traces; finger and thumb outlines get the ink clean-up (crisp, even,
  # standard ink, tapered ends kept); the thumbs' mottled blotches and specks are smoothed out
  inksmooth_op("LhandInkB", "bare", box=(452, 1170, 548, 1312), grow=-0.15),
  inksmooth_op("RhandInkB", "bare", box=(1050, 1170, 1152, 1312), grow=-0.15),
  inksmooth_op("LhandInkC", "clothed", box=(452, 1268, 548, 1312), grow=-0.15),
  inksmooth_op("RhandInkC", "clothed", box=(1050, 1266, 1152, 1312), grow=-0.15),
  inksmooth_op("LthumbInkC", "clothed", box=(508, 1172, 546, 1236), grow=-0.15),
  inksmooth_op("RthumbInkC", "clothed", box=(1056, 1172, 1094, 1236), grow=-0.15),
  skinsmooth_op("LthumbC", "clothed", poly=[(516, 1182), (536, 1182), (538, 1205), (534, 1226), (524, 1228), (517, 1212)], sigma=3),
  skinsmooth_op("RthumbC", "clothed", poly=[(1066, 1182), (1087, 1182), (1090, 1200), (1087, 1224), (1077, 1230), (1066, 1215)], sigma=3),
  skinsmooth_op("LthumbB", "bare", poly=[(516, 1178), (536, 1178), (538, 1205), (534, 1226), (524, 1228), (517, 1212)], sigma=3),
  skinsmooth_op("RthumbB", "bare", poly=[(1066, 1178), (1087, 1178), (1090, 1200), (1087, 1224), (1077, 1230), (1066, 1215)], sigma=3),
]
FT = ["--band", "off", "--width-target", "3.3", "--ink-color", "7,6,6"]
FT = ["--trace-out=0,1", "--trace-ctx", "14", "--smooth", "30", "--width-target", "3.6"] + B
FEET = [
  # round 1: each bare foot is ONE trace from the outer ankle round the toes to the inner ankle (overlapping the leg
  # chains); toe bottoms are smoothed per toe between real corners at the toe notches, the line thins to about
  # 2.8 px and the rim band fades out before the toes; then the toe separators are redrawn as tapered strokes
  R("LfootB", "bare", ["--trace", __import__("guides").LFOOT, "--corner", "614.5,2391.5", "--corner", "634.5,2393.5",
                       "--corner", "654.5,2395.5", "--corner", "679,2395.5", "--width-at", "660,2395,2.8,30,48",
                       "--band-at", "660,2392,0,35,62"] + FT),
  R("RfootB", "bare", ["--trace", __import__("guides").RFOOT, "--corner", "917.5,2394.5", "--corner", "941.5,2395",
                       "--corner", "963,2393.5", "--corner", "983,2390.5", "--width-at", "940,2394,2.8,30,48",
                       "--band-at", "940,2392,0,35,62"] + FT),
  toesep_op("LtoeSepB", "bare", [(614.5, 2369, 614.5, 2390, 1.7, -0.6), (635, 2366, 634.5, 2392, 1.8, -0.6),
                                 (655, 2366, 654.5, 2394, 1.8, -0.6), (680.5, 2362, 679, 2394, 2.0, 0.7)]),
  toesep_op("RtoeSepB", "bare", [(918.5, 2362, 917.5, 2393, 2.0, -0.7), (942, 2363, 941.5, 2393, 1.8, 0.6),
                                 (963.5, 2366, 963, 2392, 1.8, 0.6), (983.5, 2363, 983, 2389, 1.7, 0.6)]),
  {"n": "LfeetSpeckB", "t": "clean", "k": "bare", "mode": "bg", "box": [570, 2330, 760, 2450], "bg_tol": 3.5, "max_chroma": 40, "ink_clear": 6},
  {"n": "RfeetSpeckB", "t": "clean", "k": "bare", "mode": "bg", "box": [850, 2330, 1030, 2450], "bg_tol": 3.5, "max_chroma": 40, "ink_clear": 6},
]



def cleft_mask(ctx, k):
    """The defs job's vulva cleft stroke above the crotch apex: keep it as v14."""
    base = ctx.base[k]
    L = base @ _np.array([0.2126, 0.7152, 0.0722])
    m = _np.zeros(L.shape, bool)
    m[1120:1172, 786:812] = True
    zone = ctx.zones[k].get("crotchB", _np.zeros_like(m))
    return _ndi.binary_dilation((L < 150) & m, iterations=1) & m & ~zone


CROTCH = [
  R("crotchB", "bare", ["--box", "755", "1163", "845", "1340", "--pick", "784,1240", "--smooth", "60", "--band", "full", "--band-width", "6.5", "--band-color", "176,185,197", "--band-at", "797,1176,0,34,14"]),
  {"n": "cleftKeep", "t": "restore", "k": "bare", "mask_f": cleft_mask},
]


def streak_op(name, kind, ring=9, ratio=0.45, dl=14, exclude=(), rows=None):
    """Desaturated light leftovers (old band edge highlights, white specks) in the skin next to the new bands."""
    def f(ctx, k):
        import cv2
        img = ctx.img[k]
        H, W = img.shape[:2]
        zone = _np.zeros((H, W), bool)
        for z in ctx.zones[k].values():
            zone |= z
        near = _ndi.binary_dilation(zone, iterations=ring) & ~zone
        if rows is not None:
            near[:rows[0]] = False
            near[rows[1]:] = False
        for (x0, y0, x1, y1) in exclude:
            near[y0:y1, x0:x1] = False
        f32 = img.astype(_np.float32)
        L = f32 @ _np.array([0.2126, 0.7152, 0.0722], _np.float32)
        rb = f32[..., 0] - f32[..., 2]
        skin = (rb > 40) & (L > 90) & (L < 235) & ~zone
        sk = skin.astype(_np.float32)
        box = lambda a: cv2.boxFilter(a, -1, (13, 13), normalize=False)
        n = box(sk)
        Lm = box(L * sk) / _np.maximum(n, 1)
        RBm = box(rb * sk) / _np.maximum(n, 1)
        cand = near & (n > 60) & (L > Lm + dl) & (rb < ratio * RBm)
        # thin light ridges (1-3 px wide) in skin: old band-edge highlights left behind
        Lz = _np.where(zone, L, L)
        top = L - _ndi.grey_opening(L, size=(5, 5))
        nonz = (~zone).astype(_np.float32)
        frac = box(sk) / _np.maximum(box(nonz), 1)
        cand |= near & (top > 18) & (rb > 25) & (frac > 0.8) & (n > 60)
        cand = _ndi.binary_dilation(cand, iterations=1) & ~zone & near
        cand &= ~ctx.prot(k)
        # never inpaint right next to ink: the fill would drag line colour into the skin (smudges)
        cand &= ~_ndi.binary_dilation(L < 90, iterations=2)
        if not cand.any():
            return img
        u8 = _np.clip(_np.rint(img), 0, 255).astype(_np.uint8)
        out = cv2.inpaint(u8, cand.astype(_np.uint8), 3, cv2.INPAINT_TELEA).astype(_np.float32)
        res = img.copy()
        res[cand] = out[cand]
        return res
    return {"n": name, "t": "paint", "k": kind, "f": f}


def hextend_op(name, kind, box, xref, side=+1):
    """Rows in a box: skin between a moved band edge and xref takes the clothed-v14 colour at xref (row by row)."""
    def f(ctx, k):
        img = ctx.img[k].copy()
        base = ctx.base[k]
        x0, y0, x1, y1 = box
        for y in range(y0, y1):
            ref = base[y, xref - 1:xref + 2].mean(0)
            if ref[0] - ref[2] < 40:
                continue
            xs = range(xref - 1, x0 - 1, -1) if side > 0 else range(xref + 1, x1)
            for x in xs:
                p = img[y, x]
                if (p[2] - p[0]) > 0 or (p @ _np.array([0.2126, 0.7152, 0.0722])) < 90:
                    break
                img[y, x] = ref
        return img
    return {"n": name, "t": "paint", "k": kind, "f": f}


def knee_stroke_mask(ctx, k):
    """The defs job's stroke parallel to the right inner knee (and the band-aid corner it touches): keep it as v14."""
    base = ctx.base[k]
    L = base @ _np.array([0.2126, 0.7152, 0.0722])
    m = _np.zeros(L.shape, bool)
    m[1604:1768, 852:905] = True
    dark = (L < 95) & m
    zone = ctx.zones[k].get("Rin", _np.zeros_like(m))
    far = ~_ndi.binary_dilation(zone, iterations=3)
    lab, n = _ndi.label(dark & far)
    keep = _np.zeros_like(m)
    for i in range(1, n + 1):
        c = lab == i
        if c.sum() >= 15:
            keep |= c
    return _ndi.binary_dilation(keep, iterations=1) & far & m


def strap_tops(ctx):
    c = ctx.base["clothed"]
    L = c @ _np.array([0.2126, 0.7152, 0.0722])
    strap = (c[..., 2] - c[..., 1] > 6) & (c[..., 0] - c[..., 1] > 12) & (L < 130)
    H, W = L.shape
    top = _np.full(W, 2300, int)
    for x in range(540, 1081):
        ys = _np.nonzero(strap[2260:2460, x])[0]
        if len(ys):
            top[x] = ys.min() + 2260
    return _ndi.minimum_filter1d(top, 9)


def thigh_sync_mask(ctx):
    """Outline strips of the thighs below the shorts: copy the bare re-ink where skin shows in clothed."""
    b, c = ctx.base["bare"], ctx.base["clothed"]
    H, W = b.shape[:2]
    cc = c.astype(int)
    Lc = c @ _np.array([0.2126, 0.7152, 0.0722])
    garm = ((cc[..., 2] - cc[..., 0]) >= 24) & (Lc > 50)
    garm[1245:] = False
    garm = _ndi.binary_opening(garm, structure=_np.ones((5, 5), bool))
    lab, n = _ndi.label(garm)
    sz = _ndi.sum(garm, lab, range(1, n + 1))
    garm = _np.isin(lab, 1 + _np.nonzero(sz >= 300)[0])
    glove = ((cc[..., 0] - cc[..., 1]) > 50) & (cc[..., 1] < 90)
    gink = (_np.abs(b.astype(int) - cc).max(-1) > 40) & (Lc < 90)
    gink[1245:] = False
    shorts = (_ndi.binary_dilation(garm, iterations=6) | _ndi.binary_dilation(glove, iterations=5)
              | _ndi.binary_dilation(gink, iterations=3))
    zone = _np.zeros((H, W), bool)
    for nm in ("LgapB", "RgapB"):
        if nm in ctx.zones["bare"]:
            zone |= ctx.zones["bare"][nm]
    zone = _ndi.binary_dilation(zone, iterations=3)
    bn = ctx.img["bare"]
    bgl = (_np.abs(bn - ctx.bgm["bare"]).max(-1) < 8)
    m = _np.zeros((H, W), bool)
    m[1100:1312, 540:620] = True
    m[1090:1312, 1010:1057] = True
    m &= zone | bgl
    g = _np.zeros((H, W), bool)
    g[1150:1312, 755:845] = True
    m |= g
    return m & ~shorts



def global_sync_mask(ctx):
    """Everywhere the two v14 bases are identical (8 px away from any difference): clothed takes the bare result."""
    b, c = ctx.base["bare"], ctx.base["clothed"]
    diff = (b != c).any(-1)
    same = ~_ndi.binary_dilation(diff, iterations=20)
    return same & ~ctx.protect["bare"] & ~ctx.protect["clothed"]


def outline_sync_mask(ctx):
    """Arms and torso: the outline (line, band, anti-aliasing and the background beside it) of the bare result goes
    into clothed wherever clothed shows skin there too, even where the two bases' skin colouring differs."""
    b, c = ctx.base["bare"], ctx.base["clothed"]
    cc = c.astype(int)
    Lc = c @ _np.array([0.2126, 0.7152, 0.0722])
    garm = ((cc[..., 2] - cc[..., 0]) >= 24) & (Lc > 50)
    garm = _ndi.binary_opening(garm, structure=_np.ones((5, 5), bool))
    red = ((cc[..., 0] - cc[..., 1]) > 50) & (cc[..., 1] < 90)
    red = _ndi.binary_opening(red, structure=_np.ones((3, 3), bool))
    bad = _ndi.binary_dilation(garm | red, iterations=20)
    names = ["LarmOutHair", "RarmOutHair", "LarmInTop", "RarmInTop", "LarmInBgB", "RarmInBgB",
             "Lwaist", "Rwaist", "LgapB", "RgapB"]
    ylim = {}
    H, W = b.shape[:2]
    zone = _np.zeros((H, W), bool)
    for nm in names:
        if nm in ctx.zones["bare"]:
            z = ctx.zones["bare"][nm].copy()
            if nm in ylim:
                z[ylim[nm]:] = False
            zone |= z
    bn = ctx.img["bare"]
    bgl = (_np.abs(bn - ctx.bgm["bare"]).max(-1) < 8)
    m = _ndi.binary_dilation(zone, iterations=2) | (_ndi.binary_dilation(zone, iterations=7) & bgl)
    return m & ~bad & ~ctx.protect["bare"] & ~ctx.protect["clothed"]


def ankle_sync_mask(ctx):
    """Ankles: the bare outline (line, band, the background beside it) goes into clothed down to y 2265, even
    where the two bases' lines differ by up to 1.7 px; clothed's own lines are kept only in the last 40 px above
    the sandal straps, where the CLOTHED ankle ops blend the two."""
    b = ctx.base["bare"]
    H, W = b.shape[:2]
    zone = _np.zeros((H, W), bool)
    for nm in ("Lout", "Lin", "Rin", "Rout"):
        if nm in ctx.zones["bare"]:
            zone |= ctx.zones["bare"][nm]
    rows = _np.zeros((H, W), bool)
    rows[2120:2265] = True
    zone &= rows
    bn = ctx.img["bare"]
    bgl = (_np.abs(bn - ctx.bgm["bare"]).max(-1) < 8)
    m = _ndi.binary_dilation(zone, iterations=2) | (_ndi.binary_dilation(zone, iterations=7) & bgl)
    return m & rows & ~ctx.protect["bare"] & ~ctx.protect["clothed"]


def global_sync_mask2(ctx):
    """Second exact sync after the clothed-only re-inks: leaves those re-inks (and their ramps) alone."""
    m = global_sync_mask(ctx)
    for nm in ("LthighC", "RthighC", "LoutAnkC", "LinAnkC", "RinAnkC", "RoutAnkC"):
        z = ctx.zones["clothed"].get(nm)
        if z is not None:
            m &= ~_ndi.binary_dilation(z, iterations=3)
    return m


def tight_sync_mask(ctx):
    """Strips next to the hands and below the crotch tab: bases identical up to 3 px from any difference."""
    b, c = ctx.base["bare"], ctx.base["clothed"]
    diff = (b != c).any(-1)
    same = ~_ndi.binary_dilation(diff, iterations=3)
    H, W = diff.shape
    m = _np.zeros((H, W), bool)
    m[1240:1420, 553:600] = True
    m[1240:1420, 1025:1058] = True
    m &= same
    # crotch: below the shorts' hem the clothed skin and crotch lines take the bare result, the hem itself
    # (navy fill plus its outline, 7 px) stays clothed
    cc = c.astype(int)
    Lc = c @ _np.array([0.2126, 0.7152, 0.0722])
    navy = ((cc[..., 2] - cc[..., 0]) >= 24) & (Lc > 50) & (Lc < 120)
    navy = _ndi.binary_opening(navy, structure=_np.ones((3, 3), bool))
    shorts = _ndi.binary_dilation(navy, iterations=7)
    cr = _np.zeros((H, W), bool)
    cr[1222:1420, 752:848] = True
    # near the hem corners only the skin-side band is taken (the lines there already match to within 1 px), so the
    # hem corners and the gap-side edge stay untouched
    cr[1185:1222, 752:777] = True
    cr[1185:1219, 815:848] = True
    cr[1219:1222, 816:848] = True
    m |= cr & ~shorts
    return m & ~ctx.protect["bare"] & ~ctx.protect["clothed"]

def leg_sync_mask(ctx):
    H, W = ctx.base["bare"].shape[:2]
    m = thigh_sync_mask(ctx)
    m[1290:1312, 556:1047] = True
    top = strap_tops(ctx)
    yy = _np.arange(H)[:, None]
    col = _np.zeros((H, W), bool)
    col[:, 540:1081] = True
    m |= col & (yy >= 1312) & (yy < top[None, :] - 7)
    return m


CLEAN = [
  {"n": "LforearmSpeck", "t": "clean", "k": "both", "mode": "bg", "box": [549, 1030, 568, 1050], "bg_tol": 3.0, "max_chroma": 40, "ink_clear": 1},
  {"n": "LshortsSpeckC", "t": "clean", "k": "clothed", "mode": "bg", "box": [596, 962, 612, 980], "bg_tol": 3.0, "max_chroma": 40, "ink_clear": 1},
  {"n": "hipSmear", "t": "clean", "k": "both", "box": [708, 948, 756, 1000], "thresh": 2.5, "fix": "chroma", "min_area": 3},
  {"n": "hipPatch", "t": "clean", "k": "both", "box": [712, 982, 750, 1008], "thresh": 2.5, "min_area": 3},
]


CLOTHED = [
  R("LthighC", "clothed", ["--box", "540", "1160", "600", "1300", "--pick", "555.5,1250", "--smooth", "70"] + B),
  R("RthighC", "clothed", ["--box", "1025", "1140", "1062", "1300", "--pick", "1054.6,1250", "--smooth", "70"] + B),
  # ankles: bare is copied down to 2265 (syncAnkle); these only blend it into clothed's own lines at the straps
  R("LoutAnkC", "clothed", ["--box", "560", "2236", "660", "2304", "--pick", "605.4,2270", "--smooth", "80"] + B),
  R("LinAnkC", "clothed", ["--box", "680", "2236", "760", "2303", "--pick", "699.3,2270", "--smooth", "80"] + B),
  R("RinAnkC", "clothed", ["--box", "850", "2236", "930", "2305", "--pick", "908.4,2270", "--smooth", "80"] + B),
  R("RoutAnkC", "clothed", ["--box", "960", "2236", "1080", "2300", "--pick", "1002.6,2270", "--smooth", "80"] + B),
]

def ankle_sync2_mask(ctx):
    H, W = ctx.base["bare"].shape[:2]
    changed = (ctx.img["bare"] != ctx.base["bare"]).any(-1)
    zone = _ndi.binary_dilation(changed, iterations=6)
    top = strap_tops(ctx)
    yy = _np.arange(H)[:, None]
    m = zone & (yy >= 2225) & (yy < top[None, :] - 1)
    cols = _np.zeros(W, bool)
    for a_, b_ in ((578, 622), (676, 720), (880, 926), (975, 1022)):  # the four ankle sides only
        cols[a_:b_] = True
    m &= cols[None, :]
    return m & ~ctx.protect["bare"] & ~ctx.protect["clothed"]


def general_sync_mask(ctx):
    """Round 1: clothed takes the bare result wherever bare changed (line, band, the background and skin beside it,
    3 px) and in the strips where skin shows in both (thighs below the cuffs, forearms above the gloves, the crotch
    below the hem, the ankles above the straps), except within 3 px of anything the clothed base draws differently
    (garments, their outlines, straps): bare and clothed silhouettes are then identical wherever skin shows in both."""
    b, c = ctx.base["bare"].astype(int), ctx.base["clothed"].astype(int)
    H, W = b.shape[:2]
    garm = _np.abs(c - b).max(-1) > 40
    # the white shirt over pale skin can differ by less than 40: low-chroma light clothed pixels over chromatic bare
    chc = c.max(-1) - c.min(-1)
    chb = b.max(-1) - b.min(-1)
    Lc = c @ _np.array([0.299, 0.587, 0.114])
    garm |= (chc < 22) & (chb > 30) & (Lc > 140)
    garm = _ndi.binary_opening(garm, structure=_np.ones((2, 2), bool)) | (_ndi.binary_dilation(garm, iterations=1) & garm)
    lab, n = _ndi.label(garm)
    sz = _ndi.sum(garm, lab, range(1, n + 1))
    garm = _np.isin(lab, 1 + _np.nonzero(sz >= 20)[0])
    gz = _ndi.binary_dilation(garm, iterations=2)
    changed = (ctx.img["bare"] != ctx.base["bare"]).any(-1)
    m = _ndi.binary_dilation(changed, iterations=3)
    for (x0, y0, x1, y1) in [(750, 1190, 850, 1300), (575, 935, 630, 1008), (970, 935, 1030, 1008)]:
        m[y0:y1, x0:x1] = True
    return m & ~gz & ~ctx.protect["bare"] & ~ctx.protect["clothed"]


def band_fade_op(name, kind, box, top_f, L=8.0, sigma=4.0, direction=1):
    """Rim bands that start or end bluntly at a garment edge: within box, on the skin side of the edge row
    top_f(ctx, x) (below it for direction +1, above it for -1), the pixels fade from the local skin colour (masked
    Gaussian of pure skin) back to themselves over L px, so the band tapers in from under the garment."""
    def f(ctx, k):
        img = ctx.img[k].astype(_np.float64)
        x0, y0, x1, y1 = box
        H, W = img.shape[:2]
        reg = _np.zeros((H, W), bool)
        reg[y0:y1, x0:x1] = True
        L_ = img @ _np.array([0.299, 0.587, 0.114])
        skin = (img[..., 0] - img[..., 2] > 35) & (L_ > 90)
        use = skin & _ndi.binary_dilation(reg, iterations=12)
        w = _ndi.gaussian_filter(use.astype(float), sigma)
        S = _np.stack([_ndi.gaussian_filter(img[..., c] * use, sigma) for c in range(3)], -1) / _np.maximum(w, 1e-6)[..., None]
        yy, xx = _np.mgrid[0:H, 0:W]
        top = _np.array([top_f(ctx, x) if x0 <= x < x1 else -1e9 * direction for x in range(W)], float)
        t = _np.clip(direction * (yy - top[None, :]) / L, 0, 1)
        t = t * t * (3 - 2 * t)
        bgl = _np.abs(img - ctx.bgm[k]).max(-1) < 10
        m = reg & (L_ > 110) & (w > 0.05) & ~bgl & (direction * (yy - top[None, :]) >= 0)
        out = img.copy()
        out[m] = S[m] * (1 - t[m][:, None]) + img[m] * t[m][:, None]
        return out
    return {"n": name, "t": "paint", "k": kind, "f": f}


def strap_edge(pad=3):
    """Per column: the top of the sandal straps in clothed v14 (minus pad px for their outline)."""
    cache = {}
    def f(ctx, x):
        if "top" not in cache:
            cache["top"] = strap_tops(ctx)
        t = cache["top"][x]
        return t - pad if t < 2300 or True else -1e9
    return f


def red_edge(y0, y1, last=True, pad=3):
    """Per column: the last (or first) row of red garment (sleeve hem, glove) in clothed v14 between y0 and y1, plus
    (minus) pad px for its outline; columns without red give no edge."""
    def f(ctx, x):
        c = ctx.base["clothed"][y0:y1, x].astype(int)
        red = ((c[:, 0] - c[:, 1]) > 50) & (c[:, 1] < 110)
        ys = _np.nonzero(red)[0]
        if not len(ys):
            return 1e9 if last else -1e9  # +1 fades below `last` edges, -1 above `first` edges: no pixel qualifies
        return y0 + ys.max() + pad if last else y0 + ys.min() - pad
    return f


def hem_bottom(ctx, x):
    """Last row of the clothed shorts' hem (navy fill or its dark outline) above the crotch strips, per column."""
    c = ctx.base["clothed"].astype(int)
    col = c[1175:1225, x]
    L = col @ _np.array([0.299, 0.587, 0.114])
    navy = ((col[:, 2] - col[:, 0]) >= 24) | (L < 100)
    ys = _np.nonzero(navy)[0]
    return 1175 + (ys.max() + 1 if len(ys) else 0)


SLV = ["--trace-ctx", "14", "--smooth", "80", "--width-target", "3.7", "--band", "off"]
SYNC = [
  # hair strands over the midriff, the left hand and the right inner ankle end are left alone
  streak_op("streaksB", "bare", exclude=[(864, 1600, 945, 1705), (760, 1090, 840, 1172), (590, 620, 1010, 920),
                                         (440, 1160, 475, 1200), (895, 2255, 935, 2300)]),
  # clothed: the shirt's shoulder and sleeve edge (the same line as bare's shoulder) is traced on clothed itself,
  # band off, past the sleeve hem; then everything bare and clothed share is copied from bare
  R("LslvC", "clothed", ["--trace", ";".join(p for p in __import__("guides").LOUT_ARM.split(";") if float(p.split(",")[1]) <= 640),
                         "--trace-out=-1,-0.3"] + SLV),
  R("RslvC", "clothed", ["--trace", ";".join(p for p in __import__("guides").ROUT_ARM.split(";") if float(p.split(",")[1]) <= 700),
                         "--trace-out=1,-0.3"] + SLV),
  # the sleeve's inside keeps its own v14 pixels (white shirt and its shading) beyond the new line's core
  junc_op("LslvInC", "clothed", [tuple(float(v) for v in p.split(",")) for p in __import__("guides").LOUT_ARM.split(";")
                                 if 445 <= float(p.split(",")[1]) <= 585 and float(p.split(",")[0]) < 645] + [(615, 585), (615, 446)]),
  junc_op("RslvInC", "clothed", [tuple(float(v) for v in p.split(",")) for p in __import__("guides").ROUT_ARM.split(";")
                                 if 446 <= float(p.split(",")[1]) <= 650 and float(p.split(",")[0]) > 955] + [(990, 650), (990, 446)]),
  {"n": "syncGeneral", "t": "copy", "recomp": True, "src": "bare", "k": "clothed", "box": [0, 0, 1608, 2700], "mask_f": general_sync_mask},
  band_fade_op("crotchFadeC", "clothed", (752, 1185, 848, 1235), hem_bottom, L=9.0),
  # thighs below the shorts' leg cuffs: clothed's own line there (it bends under the cuff and differs from bare's
  # hip line down to about y 1170) is traced, the 9-10 px old band goes; it runs into the synced bare line below
  R("LthighC", "clothed", ["--trace", "563,1137;562,1140;560,1150;559.5,1160;558.5,1170;557.5,1180;556.5,1190;556.5,1200;556.5,1210;556.5,1220;556.5,1230;556.5,1240;557.5,1250;557.5,1260;558.5,1270;559.5,1280",
                           "--trace-out=-1,0", "--trace-ctx", "4", "--smooth", "80"] + B),
  R("RthighC", "clothed", ["--trace", "1040,1118;1041.5,1125;1044,1140;1046,1150;1048,1162;1050,1175;1052,1190;1053,1205;1053,1225;1051.5,1250;1049,1275",
                           "--trace-out=1,0", "--trace-ctx", "4", "--smooth", "80"] + B),
  junc_op("LcuffLiningC", "clothed", [(564, 1124), (598, 1124), (598, 1160), (564, 1160)], garment_only=True),
  junc_op("RcuffLiningC", "clothed", [(1000, 1105), (1040, 1105), (1040, 1150), (1000, 1150)], garment_only=True),
  # ankles: bare's outline (line, band, background beside it) goes into clothed right down to the sandal straps'
  # outline, so the line runs on under the strap with no seam above it
  {"n": "syncAnkle2", "t": "copy", "recomp": True, "src": "bare", "k": "clothed", "box": [575, 2225, 1025, 2345], "mask_f": ankle_sync2_mask},
  # rim bands taper in below the sleeve hems and out above the glove cuffs
  band_fade_op("LslvFadeC", "clothed", (548, 560, 575, 610), red_edge(540, 600, True), L=10.0),
  band_fade_op("RslvFadeC", "clothed", (1030, 560, 1062, 660), red_edge(540, 660, True), L=10.0),
  band_fade_op("LglvFadeC", "clothed", (478, 1000, 565, 1062), red_edge(1030, 1080, False), L=10.0, direction=-1),
  band_fade_op("RglvFadeC", "clothed", (1035, 1000, 1125, 1062), red_edge(1030, 1080, False), L=10.0, direction=-1),
]
STAGES = [("legs", LEGS), ("waist", WAIST), ("arms", ARMS), ("hands", HANDS), ("feet", FEET), ("crotch", CROTCH), ("clean", CLEAN), ("sync", SYNC)]
