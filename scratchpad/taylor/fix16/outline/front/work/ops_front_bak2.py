B = ["--band", "full", "--band-width", "6.5", "--band-color", "176,185,197"]
L = ["--smooth", "80"]
def R(n, k, a, **kw):
    d = {"n": n, "t": "reink", "k": k, "a": a, "resid": 7}
    d.update(kw)
    return d

import numpy as _np
from scipy import ndimage as _ndi


def rowclean_op(name, kind, rows, xr, bg_side=-1, band_rgb=(176, 185, 197)):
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
                edge = xr[0] + main[0] - 2
                for x in range(xr[0], edge):
                    img[y, x] = bgm[y, x]
                for x in range(xr[0] + main[-1] + 2, min(xr[1], xr[0] + main[-1] + 9)):
                    if img[y, x] @ Lw > 192:
                        img[y, x] = band_rgb
            else:
                edge = xr[0] + main[-1] + 3
                for x in range(edge, xr[1]):
                    img[y, x] = bgm[y, x]
        return img
    return {"n": name, "t": "paint", "k": kind, "f": f}


LEGS = [
  R("Lout", "bare", ["--box", "540", "1290", "660", "2335", "--pick", "576,1800"] + L + B),
  R("Lin", "bare", ["--box", "680", "1290", "800", "2330", "--pick", "731,1800"] + L + B),
  R("Rin", "bare", ["--box", "800", "1290", "930", "2330", "--pick", "871,1800"] + L + B),
  R("Rout", "bare", ["--box", "960", "1290", "1080", "2335", "--pick", "1031,1800"] + L + B),
  {"n": "RkneeStrokeKeep", "t": "restore", "k": "bare", "mask_f": lambda ctx, k: knee_stroke_mask(ctx, k)},
]
WAIST = [
  R("Lwaist", "both", ["--box", "630", "700", "700", "882", "--pick", "655,800", "--smooth", "60"] + B, outdir="-1,0"),
  R("Rwaist", "both", ["--box", "920", "700", "980", "882", "--pick", "945,800", "--smooth", "60"] + B, outdir="1,0"),
  R("Lgap", "both", ["--box", "560", "875", "680", "992", "--pick", "627,920", "--smooth", "60"] + B),
  R("Rgap", "both", ["--box", "940", "875", "1060", "992", "--pick", "973,920", "--smooth", "60"] + B),
  R("LhipB", "bare", ["--box", "540", "996", "640", "1345", "--pick", "584,1050", "--smooth", "70"] + B),
  R("RhipB", "bare", ["--box", "990", "996", "1080", "1345", "--pick", "1024,1050", "--smooth", "70"] + B),
]
BA = ["--band", "full", "--band-width", "5.0", "--band-color", "176,185,197"]
ARMS = [
  R("LarmOutTopB", "bare", ["--box", "545", "415", "626", "586", "--pick", "552,540", "--smooth", "60"] + BA),
  R("LarmOutTopC", "clothed", ["--box", "545", "415", "626", "586", "--pick", "552,540", "--smooth", "60", "--band", "off"]),
  R("RarmOutTopB", "bare", ["--box", "974", "415", "1060", "586", "--pick", "1047,520", "--smooth", "60"] + BA),
  R("RarmOutTopC", "clothed", ["--box", "974", "415", "1060", "586", "--pick", "1047,520", "--smooth", "60", "--band", "off"]),
  R("LarmOutHair", "both", ["--box", "525", "590", "560", "835", "--pick", "543,700", "--smooth", "80"] + BA, outdir="-1,0"),
  R("RarmOutHair", "both", ["--box", "1040", "590", "1090", "835", "--pick", "1057,700", "--smooth", "80"] + BA, outdir="1,0"),
  R("LarmOutBg", "both", ["--box", "480", "825", "530", "1045", "--pick", "506,880", "--smooth", "80"] + BA),
  R("RarmOutBg", "both", ["--box", "1075", "825", "1125", "1045", "--pick", "1094,880", "--smooth", "80"] + BA),
  R("LarmInTop", "both", ["--box", "600", "655", "650", "786", "--pick", "626,700", "--smooth", "60"] + BA, outdir="1,0"),
  R("RarmInTop", "both", ["--box", "950", "655", "1000", "786", "--pick", "974,700", "--smooth", "60"] + BA, outdir="-1,0"),
  R("LarmInBgB", "bare", ["--box", "540", "848", "615", "1100", "--pick", "588,920", "--smooth", "80"] + BA),
  R("LarmInBgC", "clothed", ["--box", "540", "848", "615", "1045", "--pick", "588,920", "--smooth", "80"] + BA),
  rowclean_op("RarmEchoB", "bare", (1012, 1054), (1044, 1072), bg_side=-1),
  R("RarmInBgB", "bare", ["--box", "990", "848", "1080", "1100", "--pick", "1012,920", "--smooth", "80"] + BA),
  R("RarmInBgC", "clothed", ["--box", "990", "848", "1065", "1045", "--pick", "1012,920", "--smooth", "80"] + BA),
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
  R("LwristInB", "bare", ["--box", "512", "1050", "575", "1168", "--pick", "536,1060", "--smooth", "50", "--band", "auto", "--band-width", "5.0", "--band-color", "176,185,197", "--band-soft", "14"]),
  R("LwristOutB", "bare", ["--box", "440", "1040", "500", "1212", "--pick", "485,1060"] + HW),
  R("RwristInB", "bare", ["--box", "1040", "1050", "1090", "1168", "--pick", "1065,1060", "--smooth", "50", "--band", "auto", "--band-width", "5.0", "--band-color", "176,185,197", "--band-soft", "14"]),
  R("RwristOutB", "bare", ["--box", "1100", "1040", "1165", "1212", "--pick", "1119,1060"] + HW),
  boost_op("LhandBoost", "bare", (440, 1150, 552, 1310), prot_zones=("LwristInB", "LwristOutB")),
  boost_op("RhandBoost", "bare", (1048, 1150, 1165, 1310), prot_zones=("RwristInB", "RwristOutB")),
  {"n": "LthumbBlotch", "t": "clean", "k": "bare", "box": [514, 1188, 542, 1234], "thresh": 3.0},
  {"n": "RthumbBlotch", "t": "clean", "k": "bare", "box": [1062, 1184, 1090, 1230], "thresh": 3.0},
]
FT = ["--band", "off", "--width-target", "3.3", "--ink-color", "7,6,6"]
FEET = [
  R("LfootOutB", "bare", ["--box", "584", "2325", "630", "2390", "--pick", "597,2350", "--smooth", "20", "--band", "off"]),
  R("LfootInB", "bare", ["--box", "696", "2325", "740", "2390", "--pick", "716,2350", "--smooth", "20", "--band", "off"]),
  R("RfootInB", "bare", ["--box", "858", "2325", "905", "2390", "--pick", "879,2350", "--smooth", "20", "--band", "off"]),
  R("RfootOutB", "bare", ["--box", "990", "2325", "1016", "2390", "--pick", "1006,2350", "--smooth", "20", "--band", "off"]),
  R("LtoesB", "bare", ["--box", "586", "2368", "738", "2425", "--pick", "668,2400.5", "--smooth", "12", "--corner", "634,2393", "--corner", "654,2395", "--corner", "681,2394", "--corner", "614,2391"] + FT, resid=0),
  R("RtoesB", "bare", ["--box", "862", "2368", "1012", "2425", "--pick", "890,2401.5", "--smooth", "12", "--corner", "911,2393", "--corner", "940,2394", "--corner", "960,2393", "--corner", "977,2392"] + FT, resid=0),
  {"n": "LtoeSepB", "t": "auto", "k": "bare", "box": [598, 2355, 732, 2412], "center": ["--smooth", "10", "--width-target", "2.0", "--ink-color", "7,6,6"], "min_center": 6, "pzone_all": True},
  {"n": "RtoeSepB", "t": "auto", "k": "bare", "box": [872, 2355, 1006, 2412], "center": ["--smooth", "10", "--width-target", "2.0", "--ink-color", "7,6,6"], "min_center": 6, "pzone_all": True},
  {"n": "LfeetSpeckB", "t": "clean", "k": "bare", "mode": "bg", "box": [570, 2330, 760, 2450], "bg_tol": 3.5, "max_chroma": 40, "ink_clear": 1},
  {"n": "RfeetSpeckB", "t": "clean", "k": "bare", "mode": "bg", "box": [850, 2330, 1030, 2450], "bg_tol": 3.5, "max_chroma": 40, "ink_clear": 1},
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
  R("crotchB", "bare", ["--box", "755", "1163", "845", "1340", "--pick", "784,1240", "--smooth", "60", "--ink-color", "14,10,10", "--band", "auto", "--band-width", "6.5", "--band-color", "176,185,197"]),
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
    for nm in ("LhipB", "RhipB"):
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
    same = ~_ndi.binary_dilation(diff, iterations=8)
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
    bad = _ndi.binary_dilation(garm | red, iterations=6)
    names = ["LarmOutHair", "RarmOutHair", "LarmOutBg", "RarmOutBg", "LarmInTop", "RarmInTop", "LarmInBgB", "RarmInBgB",
             "Lwaist", "Rwaist", "Lgap", "Rgap"]
    H, W = b.shape[:2]
    zone = _np.zeros((H, W), bool)
    for nm in names:
        if nm in ctx.zones["bare"]:
            zone |= ctx.zones["bare"][nm]
    bn = ctx.img["bare"]
    bgl = (_np.abs(bn - ctx.bgm["bare"]).max(-1) < 8)
    m = _ndi.binary_dilation(zone, iterations=2) | (_ndi.binary_dilation(zone, iterations=7) & bgl)
    return m & ~bad & ~ctx.protect["bare"] & ~ctx.protect["clothed"]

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
  {"n": "hipSmear", "t": "clean", "k": "both", "box": [708, 948, 756, 1000], "thresh": 2.5, "fix": "chroma", "min_area": 3},
  {"n": "hipPatch", "t": "clean", "k": "both", "box": [712, 982, 750, 1008], "thresh": 2.5, "min_area": 3},
]

SYNC = [
  streak_op("streaksB", "bare", exclude=[(864, 1600, 945, 1705), (760, 1090, 840, 1172)]),
  {"n": "syncAll", "t": "copy", "src": "bare", "k": "clothed", "box": [0, 0, 1608, 2700], "mask_f": global_sync_mask},
  {"n": "syncOutline", "t": "copy", "src": "bare", "k": "clothed", "box": [0, 0, 1608, 1100], "mask_f": outline_sync_mask},
  {"n": "syncLegs", "t": "copy", "src": "bare", "k": "clothed", "box": [540, 1090, 1081, 2460], "mask_f": leg_sync_mask},
  streak_op("streaksC", "clothed", rows=(400, 990)),
  R("LthighTopC", "clothed", ["--box", "548", "1146", "576", "1215", "--pick", "555.5,1190", "--smooth", "40"] + B, resid=7),
  {"n": "LstrapOutC", "t": "auto", "k": "clothed", "box": [586, 2308, 616, 2350], "edge": ["--smooth", "8", "--band", "off"]},
  {"n": "RstrapOutC", "t": "auto", "k": "clothed", "box": [994, 2308, 1022, 2350], "edge": ["--smooth", "8", "--band", "off"]},
  {"n": "RstrapInC", "t": "auto", "k": "clothed", "box": [872, 2308, 906, 2354], "edge": ["--smooth", "8", "--band", "off"]},
]
STAGES = [("legs", LEGS), ("waist", WAIST), ("arms", ARMS), ("hands", HANDS), ("feet", FEET), ("crotch", CROTCH), ("clean", CLEAN), ("sync", SYNC)]
