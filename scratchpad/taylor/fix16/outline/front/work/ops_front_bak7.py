B = ["--band", "full", "--band-width", "6.5", "--band-color", "176,185,197"]
L = ["--smooth", "80"]
def R(n, k, a, **kw):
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
  R("Lwaist", "both", ["--box", "630", "700", "700", "882", "--pick", "655,800", "--smooth", "60"] + B, outdir="-1,0"),
  R("Rwaist", "both", ["--box", "920", "700", "980", "882", "--pick", "945,800", "--smooth", "60"] + B, outdir="1,0"),
  R("LgapB", "bare", ["--box", "540", "905", "680", "1345", "--pick", "627,920", "--smooth", "70"] + B),
  R("LgapC", "clothed", ["--box", "560", "905", "680", "972", "--pick", "627,920", "--smooth", "60"] + B),
  R("RgapB", "bare", ["--box", "940", "905", "1080", "1345", "--pick", "973,920", "--smooth", "70"] + B),
  R("RgapC", "clothed", ["--box", "940", "905", "1060", "962", "--pick", "973,920", "--smooth", "60"] + B),
]
BA = ["--band", "full", "--band-width", "5.0", "--band-color", "176,185,197"]
ARMS = [
  R("LarmOutTopB", "bare", ["--box", "545", "472", "598", "586", "--pick", "552,540", "--smooth", "90", "--ramp", "24"] + BA),
  R("RarmOutTopB", "bare", ["--box", "1002", "472", "1060", "532", "--pick", "1047,520", "--smooth", "60", "--width-ramp", "48"] + BA),
  R("LarmOutHair", "both", ["--box", "525", "645", "560", "812", "--pick", "543,700", "--smooth", "80"] + BA, outdir="-1,0"),
  R("RarmOutHair", "both", ["--box", "1040", "590", "1090", "812", "--pick", "1057,700", "--smooth", "80"] + BA, outdir="1,0"),
  R("LarmOutBgB", "bare", ["--box", "480", "860", "530", "1045", "--pick", "506,880", "--smooth", "80"] + BA),
  R("RarmOutBgB", "bare", ["--box", "1075", "968", "1125", "1045", "--pick", "1094,1000", "--smooth", "80", "--ramp", "30", "--band", "auto", "--band-width", "5.0", "--band-color", "176,185,197", "--band-soft", "14"]),
  R("LarmInTop", "both", ["--box", "600", "655", "650", "786", "--pick", "626,700", "--smooth", "60"] + BA, outdir="1,0"),
  R("RarmInTop", "both", ["--box", "950", "655", "1000", "786", "--pick", "974,700", "--smooth", "60"] + BA, outdir="-1,0"),
  R("LarmInBgB", "bare", ["--box", "540", "848", "615", "1100", "--pick", "588,920", "--smooth", "80"] + BA),
  rowclean_op("RarmEchoB", "bare", (1012, 1054), (1044, 1072), bg_side=-1),
  R("RarmInBgB", "bare", ["--box", "990", "848", "1080", "1100", "--pick", "1012,920", "--smooth", "80"] + BA),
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
  R("LwristInB", "bare", ["--box", "512", "1050", "575", "1152", "--pick", "536,1060", "--smooth", "50", "--width-target", "3.5", "--band", "auto", "--band-width", "5.0", "--band-color", "176,185,197", "--band-soft", "14"]),
  R("LwristOutB", "bare", ["--box", "440", "1030", "500", "1175", "--pick", "485,1060", "--smooth", "40", "--width-target", "3.4", "--ink-color", "7,6,6", "--band", "auto", "--band-width", "5.0", "--band-color", "176,185,197", "--band-soft", "14"]),
  R("RwristInB", "bare", ["--box", "1040", "1050", "1090", "1152", "--pick", "1065,1060", "--smooth", "50", "--width-target", "3.5", "--band", "auto", "--band-width", "5.0", "--band-color", "176,185,197", "--band-soft", "14"]),
  R("RwristOutB", "bare", ["--box", "1100", "1030", "1165", "1150", "--pick", "1119,1060", "--smooth", "40", "--width-ramp", "40", "--width-target", "3.4", "--ink-color", "7,6,6", "--band", "auto", "--band-width", "5.0", "--band-color", "176,185,197", "--band-soft", "14"]),
  {"n": "LthumbBlotch", "t": "clean", "k": "bare", "box": [514, 1188, 542, 1234], "thresh": 3.0},
  {"n": "RthumbBlotch", "t": "clean", "k": "bare", "box": [1062, 1184, 1090, 1230], "thresh": 3.0},
]
FT = ["--band", "off", "--width-target", "3.3", "--ink-color", "7,6,6"]
FEET = [
  R("LfootOutB", "bare", ["--box", "584", "2325", "630", "2382", "--pick", "597,2350", "--smooth", "20", "--width-ramp", "48", "--width-target", "4.0", "--band", "auto", "--band-width", "5.0", "--band-color", "176,185,197", "--band-soft", "14"]),
  R("RfootOutB", "bare", ["--box", "990", "2325", "1016", "2382", "--pick", "1006,2350", "--smooth", "20", "--width-ramp", "48", "--width-target", "4.0", "--band", "auto", "--band-width", "5.0", "--band-color", "176,185,197", "--band-soft", "14"]),
  {"n": "LtoeSepB", "t": "auto", "k": "bare", "box": [598, 2355, 732, 2412], "center": ["--smooth", "10", "--width-target", "2.0", "--ink-color", "7,6,6"], "min_center": 6, "pzone_all": True},
  {"n": "RtoeSepB", "t": "auto", "k": "bare", "box": [872, 2355, 1006, 2412], "center": ["--smooth", "10", "--width-target", "2.0", "--ink-color", "7,6,6"], "min_center": 6, "pzone_all": True},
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
  R("crotchB", "bare", ["--box", "755", "1163", "845", "1340", "--pick", "784,1240", "--smooth", "60", "--ink-color", "14,10,10", "--band", "auto", "--band-width", "6.5", "--band-color", "176,185,197", "--band-soft", "14"]),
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
             "LarmOutBgB", "RarmOutBgB", "Lwaist", "Rwaist", "LgapB", "RgapB"]
    # forearms: copy only down to y 1000; the clothed-own blends (CLOTHED) take it from there to the gloves
    ylim = {"LarmInBgB": 1000, "RarmInBgB": 1000, "LarmOutBgB": 1000, "RarmOutBgB": 1000}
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
    for nm in ("LthighC", "RthighC", "LoutAnkC", "LinAnkC", "RinAnkC", "RoutAnkC",
               "LarmOutBgC", "RarmOutBgC", "LarmInBgC", "RarmInBgC"):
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
  # forearms: bare is copied down to 1000 (syncOutline); these blend it into clothed's own lines above the gloves
  # the clothed v14 lines just above the glove cuffs carry an echo (second soft edge, light gap inside the band):
  # cleaned row by row before the blends
  rowclean_op("LarmOutCuffC", "clothed", (1020, 1041), (478, 505), bg_side=-1, aa=1),
  rowclean_op("LarmEchoC", "clothed", (1008, 1053), (520, 575), bg_side=1, flatten=True),
  rowclean_op("RarmEchoC", "clothed", (1012, 1050), (1044, 1072), bg_side=-1),
  R("LarmOutBgC", "clothed", ["--box", "480", "965", "530", "1018", "--pick", "492.3,995", "--smooth", "80"] + BA),
  R("RarmOutBgC", "clothed", ["--box", "1075", "965", "1125", "1017", "--pick", "1107.9,995", "--smooth", "80", "--band", "auto", "--band-width", "5.0", "--band-color", "176,185,197", "--band-soft", "14"]),
  R("LarmInBgC", "clothed", ["--box", "540", "965", "600", "1030", "--pick", "561,995", "--smooth", "80"] + BA),
  R("RarmInBgC", "clothed", ["--box", "1005", "965", "1068", "1028", "--pick", "1039,995", "--smooth", "80"] + BA),
]

SYNC = [
  streak_op("streaksB", "bare", exclude=[(864, 1600, 945, 1705), (760, 1090, 840, 1172)]),
  {"n": "syncAll", "t": "copy", "src": "bare", "k": "clothed", "box": [0, 0, 1608, 2700], "mask_f": global_sync_mask},
  {"n": "syncOutline", "t": "copy", "recomp": True, "src": "bare", "k": "clothed", "box": [0, 0, 1608, 1100], "mask_f": outline_sync_mask},
  {"n": "syncTight", "t": "copy", "recomp": True, "src": "bare", "k": "clothed", "box": [0, 0, 1608, 2700], "mask_f": tight_sync_mask},
  {"n": "syncAnkle", "t": "copy", "recomp": True, "src": "bare", "k": "clothed", "box": [540, 2120, 1090, 2265], "mask_f": ankle_sync_mask},
] + CLOTHED + [
  {"n": "syncAll2", "t": "copy", "src": "bare", "k": "clothed", "box": [0, 0, 1608, 2700], "mask_f": global_sync_mask2},
  streak_op("streaksC", "clothed", rows=(400, 990)),
]
STAGES = [("legs", LEGS), ("waist", WAIST), ("arms", ARMS), ("hands", HANDS), ("feet", FEET), ("crotch", CROTCH), ("clean", CLEAN), ("sync", SYNC)]
