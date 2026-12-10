# her-left outline ops (run by drive_hl.py)
import numpy as np
import masks_hl as MK
import fix_hl as F
BAND = ["--band-color", "176,185,197"]
LIT = ["--band", "full", "--band-width", "3"] + BAND
SHD = ["--band", "full", "--band-width", "4.5"] + BAND
AUTOL = ["--band", "auto", "--band-width", "3"] + BAND
AUTOS = ["--band", "auto", "--band-width", "4.5"] + BAND


def band_taper(cx, cy, r0=3.0, r1=16.0):
    """band_f: the rim band fades to nothing near a line junction (x, y) (smooth linear taper between r0 and r1 px)"""
    def f(spec):
        Z = np.asarray(spec["curve"], float)
        d = np.hypot(Z[:, 0] - cx, Z[:, 1] - cy)
        return np.asarray(spec["b"], float) * np.clip((d - r0) / (r1 - r0), 0, 1)
    return f


def band_smooth(sig):
    """band_f: an abrupt end of an auto band becomes a smooth taper"""
    def f(spec):
        from scipy.ndimage import gaussian_filter1d
        b = np.asarray(spec["b"], float)
        return gaussian_filter1d(b, sig, mode="nearest")
    return f


def R(n, k, a, **kw):
    d = {"n": n, "t": "reink", "k": k, "a": a, "resid": 7}
    d.update(kw)
    return d


def P(n, k, f):
    return {"n": n, "t": "paint", "k": k, "f": f}


def C(n, k, box, **kw):
    d = {"n": n, "t": "clean", "k": k, "box": box}
    d.update(kw)
    return d


def PR(n, k, f):
    return {"n": n, "t": "protect", "k": k, "mask_f": f}


PROT = [PR("pierce", "both", MK.piercing), PR("tuft", "both", MK.tuft), PR("bandaid", "both", F.bandaid_prot)]
LEGS = [
  R("legF", "both", ["--box", "650", "1215", "870", "2040", "--pick", "690,1400", "--smooth", "80", "--width-target", "3.5"] + LIT),
  R("legB", "both", ["--box", "905", "1338", "1000", "2290", "--pick", "975,1850", "--smooth", "80", "--width-target", "4.1",
                     "--ss", "8"] + SHD, resid=10,
    pbox=[[950, 1286, 992, 1336]]),  # the gluteal fold corner (968,1298) stays v14: a real corner
]
NAVEL = "665.6,866;665.9,874;666.6,880;668.6,884.5;670.3,888;669.4,892;667.3,895.5;666.2,900;665.9,906"
FRONT = [
  R("bellyF", "both", ["--box", "645", "634", "690", "856", "--pick", "662,750", "--smooth", "40", "--width-target", "3.1",
                        "--corner", "669,641"] + LIT),
  R("bellyF2", "both", ["--box", "645", "914", "690", "1030", "--pick", "664,980", "--smooth", "40", "--width-target", "3.1"] + LIT),
  R("chestB", "bare", ["--box", "650", "452", "808", "563", "--pick", "720,520", "--smooth", "40", "--width-target", "3.2"] + LIT),
  # r1: nipple cap kept as v14 (the re-ink flattened it)
  # R("nippleB", "bare", ["--box", "652", "556", "684", "594", "--pick", "659,575", "--smooth", "14", "--width-target", "2.8",
  #                       "--band", "auto", "--band-width", "2.5"] + BAND),
  R("lowBreastB", "bare", ["--box", "655", "588", "700", "652", "--pick", "667,615", "--smooth", "30", "--width-target", "3.0",
                            "--corner", "669,641"] + LIT),   # r1: on v14's path (no push)
  R("monsB", "bare", ["--box", "650", "1030", "720", "1235", "--pick", "672,1100", "--smooth", "40", "--width-target", "3.3",
                       "--corner", "690,1172"] + LIT, outdir="-1,0",
    band_f=band_taper(689.5, 1171.5, 3.0, 16.0), flat_band_col=(176, 185, 197)),
]
BACK = [
  # clothed: the outline below the shorts' hem comes from the bare (buttBandSync); the shorts' cuff lines stay v14
  R("buttB", "bare", ["--box", "940", "1140", "1030", "1284", "--pick", "1015,1180", "--smooth", "50", "--width-target", "3.9"] + SHD, resid=9, outdir="1,0",
    pbox=[[950, 1286, 992, 1310]]),
  R("buttC", "clothed", ["--box", "940", "1180", "1030", "1284", "--pick", "1015,1200", "--smooth", "50", "--width-target", "3.9"] + SHD,
    resid=9, outdir="1,0", pbox=[[950, 1286, 992, 1310]]),
  R("buttTopB", "bare", ["--box", "937", "991", "1030", "1180", "--pick", "1012,1100", "--smooth", "50", "--width-target", "3.8"] + SHD, resid=9,
    outdir="1,0", band_f=band_taper(936.5, 991.5, 4.0, 18.0), flat_band_col=(176, 185, 197)),
  R("forearmB", "bare", ["--box", "925", "870", "960", "1003", "--pick", "945,950", "--smooth", "50", "--width-target", "3.8"] + SHD,
    band_f=band_taper(936.5, 991.5, 5.0, 22.0), flat_band_col=(176, 185, 197)),
  # clothed: the shorts' top edge meets the forearm here; the forearm line is re-inked down to that corner only
  R("forearmC", "clothed", ["--box", "925", "870", "960", "990", "--pick", "945,950", "--smooth", "50", "--width-target", "3.8"] + SHD,
    band_f=band_taper(935.0, 993.0, 2.0, 16.0), flat_band_col=(176, 185, 197)),
  R("waistGap", "both", ["--box", "838", "772", "875", "895", "--pick", "849,835", "--smooth", "30", "--width-target", "3.2",
                          "--corner", "861,781", "--corner", "862,886"] + AUTOL,
    pbox=[[860, 862, 867, 873], [859, 873, 867, 881]]),  # the gap's lower tip and the forearm line beside it stay v14
]

JUNC = [
  P("underbust", "both", F.underbust_join),
  P("vline", "bare", F.vline_fix),
  # P("bandaidEnd", "both", F.bandaid_end),  (not needed: the band runs over the band-aid edge now)
]
ARMS = [
  R("armBack", "both", ["--box", "925", "612", "975", "805", "--pick", "955,700", "--smooth", "60", "--width-target", "3.8"] + SHD, outdir="1,0", resid=8),
  R("deltoidB", "bare", ["--box", "895", "455", "975", "650", "--pick", "956,540", "--smooth", "60", "--width-target", "3.6",
                          "--push", "956,556,-2.5,34"] + SHD, outdir="1,0", resid=8),
  R("armFrontU", "bare", ["--box", "828", "600", "862", "772", "--pick", "845,700", "--smooth", "50", "--width-target", "3.3", "--mode", "center"]
                          + LIT),
  R("armFrontL", "bare", ["--box", "850", "897", "875", "1052", "--pick", "863,960", "--smooth", "50", "--width-target", "3.3", "--mode", "center"]),
]
FING = "836,1212;862,1200;900,1196;935,1196;960,1222;962,1268;932,1302;880,1308;850,1270;834,1240"
HANDS = [
  R("handFrontB", "bare", ["--box", "835", "1050", "875", "1182", "--pick", "850,1120", "--smooth", "34", "--width-target", "3.2"] + AUTOL, outdir="-1,0"),
  R("handBackB", "bare", ["--box", "915", "985", "958", "1252", "--pick", "938,1150", "--smooth", "40", "--width-target", "3.5"] + AUTOS, outdir="1,0",
    pbox=[[934, 992, 952, 1014]]),
  R("gloveFront", "clothed", ["--box", "826", "1092", "870", "1216", "--pick", "846,1150", "--smooth", "40", "--width-target", "3.3"] + AUTOL, outdir="-1,0", resid=0),
  R("gloveBack", "clothed", ["--box", "925", "1078", "962", "1246", "--pick", "945,1150", "--smooth", "40", "--width-target", "3.6"] + AUTOS, outdir="1,0", resid=0),
  {"n": "fingersB", "t": "vec", "k": "bare", "poly": FING, "w": 2.7, "smooth": 2.0},
  {"n": "fingersC", "t": "vec", "k": "clothed", "poly": FING, "w": 2.7, "smooth": 2.0},
]

FEET = [
  # bare: down to the toes; clothed takes the bare's pixels where skin shows in both (footSync), so no own clothed op
  R("farAnkleB", "bare", ["--box", "688", "2150", "850", "2292", "--pick", "800,2215", "--smooth", "50", "--width-target", "3.4"] + AUTOL,
    band_f=band_smooth(6.0)),
  R("nearShinInstepB", "bare", ["--poly", "790,2080;866,2080;866,2335;741,2335;741,2300;790,2280", "--pick", "848,2150", "--smooth", "50", "--width-target", "3.5"] + AUTOL,
    outdir="-0.8,-0.6"),
  R("heel", "bare", ["--box", "930", "2200", "1006", "2336", "--pick", "998,2310", "--smooth", "40", "--width-target", "4.2"] + SHD),
  R("heelSoleB", "bare", ["--box", "800", "2300", "1006", "2394", "--pick", "960,2378", "--smooth", "40", "--width-target", "3.9"] + AUTOS),
  # toes kept as v14: re-inking them cut the toenails and the toe separations and left grey smudges along the soles
  # R("farToesB", "bare", ["--box", "640", "2268", "740", "2330", "--pick", "655,2300", "--smooth", "18", "--width-target", "3.0"] + AUTOL),
  # R("nearToesB", "bare", ["--box", "655", "2322", "810", "2396", "--pick", "700,2384", "--smooth", "18", "--width-target", "3.1"] + AUTOL),
  # toe separations kept as v14 (re-vectorising broke them into dots)
  # {"n": "toesB", "t": "vec", "k": "bare", "poly": "676,2340;700,2336;740,2340;792,2352;795,2380;740,2384;690,2380;676,2370", "w": 2.4, "smooth": 1.6},
  # {"n": "toesC", "t": "vec", "k": "clothed", "poly": "668,2340;700,2333;740,2338;772,2350;772,2380;740,2386;690,2384;668,2372", "w": 2.4, "smooth": 1.6},
]

JUNC2 = [
  R("farShin", "both", ["--box", "790", "2080", "842", "2160", "--pick", "826,2110", "--smooth", "60", "--width-target", "3.4"] + LIT),
  P("deltoidFront", "bare", F.deltoid_front),
]
CL = [
  # R("shirtChest", "clothed", ["--box", "655", "453", "800", "598", "--pick", "720,525", "--smooth", "40", "--width-target", "3.0",
#                                "--band", "off"], resid=0),
  # R("underboobC", "clothed", ["--box", "645", "606", "700", "652", "--pick", "660,628", "--smooth", "25", "--width-target", "3.0",
#                                "--corner", "669,641"] + AUTOL),
  # {"n": "hemFront", "t": "vec", "k": "clothed", "poly": "646,590;700,598;700,628;646,624", "w": 3.0, "smooth": 2.0},
  {"n": "hemArm", "t": "vec", "k": "clothed", "poly": "826,630;858,630;858,676;826,676", "w": 3.2, "smooth": 2.0},
  {"n": "sleeveHemF", "t": "vec", "k": "clothed", "poly": "826,578;856,578;856,616;826,616", "w": 3.2, "smooth": 2.0},
  # R("shortsFront", "clothed", ["--box", "655", "1056", "716", "1212", "--pick", "668,1130", "--smooth", "34", "--width-target", "3.3",
#                                 "--push", "664,1068,-3,12", "--band", "off"], resid=0),
  # {"n": "liningEdges", "t": "vec", "k": "clothed", "poly": "696,1106;764,1106;764,1210;696,1210", "w": 2.8, "smooth": 2.0},
  {"n": "gloveCuff", "t": "vec", "k": "clothed", "poly": "926,1050;952,1050;952,1084;926,1084", "w": 3.2, "smooth": 2.0},
  {"n": "gloveCuffF", "t": "vec", "k": "clothed", "poly": "846,1090;876,1090;876,1125;846,1125", "w": 3.2, "smooth": 2.0},
  {"n": "thumbC", "t": "vec", "k": "clothed", "poly": "830,1196;872,1196;872,1270;830,1270", "w": 2.7, "smooth": 2.0},
  {"n": "thumbB", "t": "vec", "k": "bare", "poly": "830,1164;860,1164;860,1262;830,1262", "w": 2.7, "smooth": 2.0},
  # P("hemBack", "clothed", F.shorts_hem_back),  (its zone erased the shorts' cuff fold line; v14 hem kept)
]
HAIR_OFF = [
  R("hairOut", "both", ["--box", "1000", "455", "1122", "872", "--pick", "1109,700", "--smooth", "60", "--width-target", "2.6",
                         "--band", "auto"], resid=0),
  P("hairTips", "both", F.hair_tips),
]
HAIR = []  # v14 hair outline kept: re-ink/sharpen made it worse (cuts, halos)
def _shared(ctx):
    """Where skin shows in both (v14 bare and clothed within 6 levels, 4 px away from any clothing) the clothed takes
    the bare's re-inked pixels, so both silhouettes and rim bands match exactly."""
    from scipy import ndimage as ndi
    bb, bc = ctx.base["bare"].astype(int), ctx.base["clothed"].astype(int)
    near = np.abs(bb - bc).max(-1) <= 6
    near = ndi.binary_erosion(near, iterations=4)
    chg = (ctx.img["bare"] != ctx.base["bare"]).any(-1) | (ctx.img["clothed"] != ctx.base["clothed"]).any(-1)
    out = near & chg & (ctx.img["bare"] != ctx.img["clothed"]).any(-1)
    out[1028:1075, 650:700] = False   # belly above the shorts' waistband: soft blend (_waist_blend)
    out[1138:1182, 1004:1032] = False  # buttock outline just below the shorts' hem: soft blend (_butt_band_blend)
    out[2288:2351, 946:972] = False    # heel above the sandal: soft blend (_heel_blend)
    out &= ~_heel_zone(ctx)            # heel/sandal junction stays v14
    return out
def _waist_blend(ctx, k):
    """Belly just above the shorts' waistband (y 1028-1075): the clothed takes the bare's re-inked line where skin
    shows in both, fading back to the v14 clothed line over y 1034-1046 so the waistband junction stays v14."""
    from scipy import ndimage as ndi
    bb, bc = ctx.base["bare"].astype(int), ctx.base["clothed"].astype(int)
    near = ndi.binary_erosion(np.abs(bb - bc).max(-1) <= 6, iterations=4)
    H, W = near.shape
    yy, xx = np.mgrid[0:H, 0:W]
    box = (yy >= 1028) & (yy < 1075) & (xx >= 650) & (xx < 700)
    w = (near & box).astype(np.float32) * np.clip((1046.0 - yy) / 12.0, 0, 1)
    img = ctx.img[k].astype(np.float32)
    bare = ctx.img["bare"].astype(np.float32)
    return img + w[..., None] * (bare - img)
def _vblend(x0, y0, x1, y1, yfull, yzero, tol=40, er=1):
    """Clothed takes the bare's re-inked pixels in a box where skin shows in both (v14 within tol levels), fully
    above yfull and fading back to its own pixels by yzero (a clothing junction below stays the clothed's own)."""
    def f(ctx, k):
        from scipy import ndimage as ndi
        bb, bc = ctx.base["bare"].astype(int), ctx.base["clothed"].astype(int)
        m = np.abs(bb - bc).max(-1) < tol
        if er > 0:   # (iterations=0 would erode until nothing changes)
            m = ndi.binary_erosion(m, iterations=er)
        H, W = m.shape
        yy, xx = np.mgrid[0:H, 0:W]
        box = (yy >= y0) & (yy < y1) & (xx >= x0) & (xx < x1)
        w = (m & box).astype(np.float32) * np.clip((yzero - yy) / float(yzero - yfull), 0, 1)
        img = ctx.img[k].astype(np.float32)
        bare = ctx.img["bare"].astype(np.float32)
        return img + w[..., None] * (bare - img)
    return f
def _arm_notch(ctx, k):
    """Clothed: where the shorts' top edge meets the forearm line (x 933-946, y 986-998) v14 had a concave notch in
    the outline and a solid ink knot below it. The clothed takes the bare's junction there: the same smooth outline
    web and the same thin crotch between the hand line and the edge line, with the shorts' light blue in place of the
    bare's skin (each light/ink mix re-mixed as shorts-blue/ink)."""
    import sys
    from scipy import ndimage as ndi
    sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools")
    from common import luma
    img = ctx.img[k].astype(np.float32).copy()
    bare = ctx.img["bare"].astype(np.float32)
    bgm = ctx.bgm["bare"]
    H, W = img.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    box = (yy >= 986) & (yy < 999) & (xx >= 934) & (xx < 946)
    Lb = luma(bare)
    bgl = (np.abs(bare - bgm).max(-1) < 10)
    nearbg = ndi.binary_dilation(bgl, iterations=2)
    S = np.array([0x66, 0x75, 0x90], np.float32)   # shorts mid blue (the light 7586a5 would read as a rim band)
    K = np.array([0x14, 0x0b, 0x0e], np.float32)
    Cb = bare.max(-1) - bare.min(-1)
    cp = box & (bgl | ((Lb <= 100) & (Cb < 30)) | nearbg)   # ink (and its grey AA) and the outer edge
    img[cp] = bare[cp]
    mx = box & ~cp
    a = np.clip((Lb - 13.0) / (150.0 - 13.0), 0, 1)[..., None]
    # the crotch gets the shorts' mid blue; further along under the edge line the shorts' darker blue (as v14 has
    # a thin light strip there, not a rim band)
    D = np.array([0x57, 0x5e, 0x71], np.float32)
    T = np.where((xx <= 936)[..., None], S, D)
    img[mx] = (a * T + (1 - a) * K)[mx]
    # the shorts' light strip right under the edge line, near the junction, takes the mid blue too (it would read as
    # a rim band starting abruptly at the junction)
    from common import is_bandlike
    box2 = (yy >= 996) & (yy < 1006) & (xx >= 933) & (xx < 947)
    C = img.max(-1) - img.min(-1)
    lt = box2 & (luma(img) > 118) & (C > 20) & (img[..., 2] > img[..., 0] + 20)   # the light blue strip, not background
    img[lt] = S
    return img
def _thigh_blend(ctx, k):
    """Front thigh just below the shorts' leg opening (x 676-716, y 1199-1262): skin shows in both, so the clothed
    takes the bare's re-inked outline and rim band (v14 clothed had a wide white band there), fading in over
    y 1198-1201 right under the hem line's end."""
    from scipy import ndimage as ndi
    bb, bc = ctx.base["bare"].astype(int), ctx.base["clothed"].astype(int)
    import sys
    sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools")
    from common import is_bandlike
    # same content, or the v14 clothed's own (white) rim band below the hem line's tip
    m = ndi.binary_erosion(np.abs(bb - bc).max(-1) < 40, iterations=1) | is_bandlike(ctx.base["clothed"].astype(np.float32))
    H, W = m.shape
    yy, xx = np.mgrid[0:H, 0:W]
    box = (yy >= 1199) & (yy < 1262) & (xx >= 676) & (xx < 716)
    w = (m & box).astype(np.float32) * np.clip((yy - 1198.0) / 3.0, 0, 1)
    img = ctx.img[k].astype(np.float32)
    bare = ctx.img["bare"].astype(np.float32)
    return img + w[..., None] * (bare - img)
def _skin_sync(x0, y0, x1, y1, tol=40, er=2):
    """Feet: where skin shows in both (v14 bare and clothed within tol levels, er px away from straps/footbed) the
    clothed takes the bare's re-inked outline and rim band, so both match exactly (v14 clothed bands were lighter)."""
    def f(ctx):
        from scipy import ndimage as ndi
        bb, bc = ctx.base["bare"].astype(int), ctx.base["clothed"].astype(int)
        m = ndi.binary_erosion(np.abs(bb - bc).max(-1) < tol, iterations=er)
        box = np.zeros(m.shape, bool)
        box[y0:y1, x0:x1] = True
        return m & box & (ctx.img["bare"] != ctx.img["clothed"]).any(-1)
    return f
_HEEL = {}
def _heel_zone(ctx):
    """Pixels within the gate's 4 px (L1) reach of the v14 clothed edge samples at the heel/sandal junction and
    18 px of edge above it (rows >= 2331): left unchanged, the junction (a real corner the gate cannot model) keeps
    every window that holds it uncounted, whatever the window offsets."""
    if "zone" in _HEEL:
        return _HEEL["zone"]
    from scipy import ndimage as ndi
    import sys
    sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools")
    from common import background_model, resample_polyline
    from silhouette import edge_chains
    base = ctx.base["clothed"]
    H, W = base.shape[:2]
    bgm, _, _ = background_model(base)
    best = None
    for c in edge_chains(base, {"bg_model": bgm}, roi=(900, 2280, 1040, 2390)):
        d = np.hypot(*(c["pts"] - [964.5, 2345.0]).T).min()
        if best is None or d < best[0]:
            best = (d, c)
    P, _ = resample_polyline(best[1]["pts"], 0.5, closed=best[1]["closed"])
    sel = (P[:, 1] >= 2331.0) & (P[:, 1] <= 2353.0) & (P[:, 0] >= 955) & (P[:, 0] <= 975)
    S = np.zeros((H, W), bool)
    S[np.rint(P[sel, 1]).astype(int), np.rint(P[sel, 0]).astype(int)] = True
    _HEEL["zone"] = ndi.binary_dilation(S, iterations=4)
    return _HEEL["zone"]
def _heel_blend(ctx, k):
    """Clothed heel above the sandal (x 946-972, y 2288-2349): v14's clothed line sat up to ~1 px outside the bare's
    and kept a blocky whitish strip inside it (x 958-961, y 2318-2348). The clothed takes the bare's re-inked heel:
    everything inside the bare line's centre (inner half of the line, rim band, skin, the whitish strip) exactly,
    the outer half fully down to y 2304 and easing (smoothstep) onto v14's outer edge by y 2328; the junction zone
    (_heel_zone) stays v14."""
    zone = _heel_zone(ctx)
    bare = ctx.img["bare"]
    Lb = bare.astype(np.float32) @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    H, W = Lb.shape
    yy, xx = np.mgrid[0:H, 0:W]
    xc = np.full(H, -1.0)
    for y in range(2288, 2350):
        xs = np.nonzero(Lb[y, 945:976] < 60)[0]
        if len(xs):
            xc[y] = 945 + 0.5 * (xs.min() + xs.max())
    t = np.clip((2328.0 - yy) / 24.0, 0, 1)
    wl = t * t * (3 - 2 * t)
    box = (yy >= 2288) & (yy <= 2349) & (xx >= 946) & (xx < 972)
    w = np.where(xx < xc[yy], 1.0, wl) * (box & ~zone)
    img = ctx.img[k].astype(np.float32)
    return img + w[..., None].astype(np.float32) * (bare.astype(np.float32) - img)


def _foot_blend(ctx, k):
    """Clothed feet: the bare's re-inked far-ankle and near-instep outline where skin shows in both (exact copy),
    fading back to the v14 clothed line over x 744-756 on the far ankle so the strap junction (x < 744) stays v14."""
    m = _skin_sync(680, 2140, 880, 2320)(ctx).astype(np.float32)
    H, W = m.shape
    yy, xx = np.mgrid[0:H, 0:W]
    fa = (yy > 2236) & (yy < 2290) & (xx < 790)          # far ankle, near the strap
    ramp = np.clip((xx - 744.0) / 12.0, 0, 1)
    w = np.where(fa, m * ramp, m)
    img = ctx.img[k].astype(np.float32)
    bare = ctx.img["bare"].astype(np.float32)
    return img + w[..., None] * (bare - img)
def _butt_band(ctx):
    """Below the shorts' back hem the buttock skin shows in both: the clothed takes the bare's re-inked outline and
    rim band there (v14 clothed had a wider, whiter band) so both match exactly."""
    import paint_hl as pb
    poly = pb.pmask(ctx.img["bare"].shape, "993,1143;1015,1163;1032,1163;1032,1332;985,1332;985,1150")
    bb, bc = ctx.base["bare"].astype(int), ctx.base["clothed"].astype(int)
    skin = np.abs(bb - bc).max(-1) < 40
    return poly & skin & (ctx.img["bare"] != ctx.img["clothed"]).any(-1)
def _butt_band_blend(ctx, k):
    """As _butt_band, but near the outline (x >= 1006) the bare's band and line fade in over y 1168-1180, so the
    shorts' hem tips and cuff (y < 1160) keep their v14 surroundings."""
    m = _butt_band(ctx).astype(np.float32)
    H, W = m.shape
    yy, xx = np.mgrid[0:H, 0:W]
    ramp = np.where(xx >= 1006, np.clip((yy - 1168.0) / 12.0, 0, 1), 1.0)
    w = m * ramp
    img = ctx.img[k].astype(np.float32)
    bare = ctx.img["bare"].astype(np.float32)
    return img + w[..., None] * (bare - img)
CLEAN = [
  P("hairTipTrim", "both", F.hair_tip_trim),
  P("handJoin", "bare", F.hand_join),
  P("waistVtip", "both", F.waist_vtip),
  P("vtipFleck", "both", F.neutral_fleck(856, 869, 862, 877)),   # brown AA speck at the gap's apex (858, 873)
  P("bandaidEdge", "both", F.bandaid_edge),
  P("wedgeFill", "bare", F.wedge_fill),
  P("farToeTop", "bare", F.far_toe_top),
  P("thighStreak", "bare", F.streak_fix(766, 1596, 1610)),
  P("kneeCrease", "both", F.restore_dark("920,1683.5;925.5,1686.5;929.5,1691.5;931.6,1696;934.6,1700;936.4,1702.6;935,1704.6;"
                                          "931,1702;928,1698;925,1693.5;922,1689;919,1686")),  # knee-back crease, lower half
  P("foldFleck", "both", F.bg_fleck(976, 1322, 979, 1329)),  # v14 grey fleck just outside the line below the gluteal fold
  # C("specksC1", "clothed", [833, 479, 849, 495], mode="bg"),
  C("blotchHair", "both", [956, 578, 994, 618]),
  # C("buttMudB", "bare", [936, 993, 966, 1034]),  (widened the band into the skin)
  C("crotchTint", "bare", [694, 1160, 716, 1200]),
  C("buttStrip", "bare", [996, 1138, 1017, 1222]),
  C("handGhost", "bare", [906, 1078, 934, 1212]),
  P("buttBandSync", "clothed", _butt_band_blend),
  # just below the shorts' back hem (y 1151-1182) the clothed keeps v14's band geometry for the hem tips; its whitish
  # colour takes the blue-grey band colour (no edge moves)
  P("hemBand", "clothed", F.band_recolor(1004, 1151, 1018, 1183, W=(217.0, 213.0, 213.0))),
  P("footSync", "clothed", _foot_blend),
  # clothed far-ankle line above the strap (x 728-762): v14's whitish rim band, kept for the strap junction, takes the
  # blue-grey band colour (no edge moves); this also removes the light fleck where it met the synced band (x 750-760)
  P("strapBand", "clothed", F.band_recolor(728, 2296, 768, 2328)),
  {"n": "heelSync", "t": "copy", "k": "clothed", "src": "bare", "box": [920, 2150, 1010, 2288], "mask_f": _skin_sync(920, 2150, 1010, 2288)},
  # clothed heel above the sandal: the bare's re-inked heel; the heel/sandal corner stays v14 (see _heel_blend)
  P("heelBlend", "clothed", _heel_blend),
  P("waistBlend", "clothed", _waist_blend),
  P("thighBlend", "clothed", _thigh_blend),
  P("forearmBlend", "clothed", _vblend(924, 940, 952, 996, 991.0, 994.0, tol=256, er=0)),
  P("armNotch", "clothed", _arm_notch),
  P("handJoinC", "clothed", F.hand_join),
  P("armFrontC", "clothed", F.arm_front_c),
  {"n": "syncShared", "t": "copy", "k": "clothed", "src": "bare", "box": [0, 0, 1664, 2496], "mask_f": _shared},
]
STAGES = [("prot", PROT), ("legs", LEGS), ("front", FRONT), ("back", BACK), ("junc", JUNC), ("arms", ARMS), ("hands", HANDS),
          ("feet", FEET), ("junc2", JUNC2), ("cl", CL), ("hair", HAIR), ("clean", CLEAN)]


# ---------------------------------------------------------------- r1: one global rim band (P2) over every skin contour
import r1band


def _band(ctx, k):
    return r1band.run(ctx, k, bandaid=F.bandaid_prot(ctx, k))


import fix_r1 as FX
R1FIX = [
  P("forearmFront", "both", FX.forearm_front),   # G: one steady stroke from v14 (no fringe / bulge / smudge / step)
  P("armBack", "both", FX.arm_back),             # I: one stroke y 690-984 with a smooth elbow
  P("armFront", "bare", FX.arm_front),           # B1: no ghost / beads beside the arm's front line
  P("apexResidue", "both", FX.apex_residue),     # E: v14's lavender glow in the waist gap's top V -> skin
  P("farShin", "both", FX.far_shin),             # O: far shin line below the V: smudges / old band tint beside it
  P("junctionH", "both", FX.junction_h),         # H: forearm over the buttock top: straight T, tucked buttock line, bg corner
  {"n": "syncShared2", "t": "copy", "k": "clothed", "src": "bare", "box": [0, 0, 1664, 2496], "mask_f": _shared},
]
BANDST = [P("bandpass", "both", _band)]
POST = [
  P("crease", "both", FX.crease),                # D: underbust crease as one tapered stroke over the band
  P("tanBlotch", "both", FX.tan_blotch),         # J: crisp tan line where it meets the front outline above the mons
  P("monsWisps", "bare", FX.mons_wisps),         # J: v14 tuft wisps back over / beside the line
  P("bellyWisps", "clothed", FX.belly_wisps),    # J: v14 wisps above the shorts' waistband
  P("frecklesB", "bare", FX.freckles_b),         # K: v14 freckles beside the buttock outline
  P("frecklesC", "clothed", FX.freckles_c),
  P("thighStreak1", "both", FX.thigh_streak[0]),  # M: ghost streak on the thigh top
  P("thighStreak2", "both", FX.thigh_streak[1]),
  P("bandaidEnd", "both", FX.bandaid_restore),    # N: the band-aid's end (both borders) meets the outline again
  P("specks", "both", FX.specks),                 # lone specks in the band at junctions
  P("shinDot", "both", FX.fix_pixels([(841, 2080)])),   # O: dark dot on the far leg beside the near shin line
  P("junctionPxB", "bare", FX.junction_px_b),     # H: stray pixels at the forearm/buttock T
  P("junctionPxC", "clothed", FX.junction_px_c),
  P("junctionAA", "both", F.neutral_fleck(933, 984, 938, 991)),   # H: warm AA flecks on the forearm line's bg side
  P("apexAA", "both", F.neutral_fleck(860, 776, 872, 790)),       # E: warm AA flecks in the waist gap's top V
]
STAGES += [("r1fix", R1FIX), ("band", BANDST), ("post", POST)]
