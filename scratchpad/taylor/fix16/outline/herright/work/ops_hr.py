# her-right outline ops (run by drive_hr.py)
import numpy as np
import masks_hr as MK
import fix_hr as F
import fix2_hr as F2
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


FLAT = (176, 185, 197)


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


PROT = [PR("pierce", "both", MK.piercing), PR("tuft", "both", MK.tuft)]
LEGS = [
  R("legF", "both", ["--box", "793", "1215", "1013", "2040", "--pick", "973,1400", "--smooth", "80", "--width-target", "3.5"] + LIT),
  R("legB", "both", ["--box", "663", "1290", "758", "2290", "--pick", "688,1850", "--smooth", "80", "--width-target", "4.1"] + SHD, resid=10),
]
NAVEL = "997.1,906;996.8,900;995.7,895.5;993.6,892;992.7,888;994.4,884.5;996.4,880;997.1,874;997.4,866"
FRONT = [
  R("bellyF", "both", ["--box", "973", "634", "1018", "856", "--pick", "1001,750", "--smooth", "40", "--width-target", "3.1",
                        "--corner", "994,641"] + LIT),
  R("bellyF2", "both", ["--box", "973", "914", "1018", "1030", "--pick", "999,980", "--smooth", "40", "--width-target", "3.1"] + LIT),
  # the rim band fades out gradually toward the nipple (no band on the areola), so line width reads evenly
  # one even line weight from the chest into the nipple (no swell / seam steps); the rim band fades out before the areola
  R("chestB", "bare", ["--box", "871", "452", "1013", "563", "--pick", "943,520", "--smooth", "40", "--width-target", "3.2",
                       "--curve-weight", "0", "--width-smooth", "120"] + LIT,
    flat_band_col=FLAT, band_f=band_taper(992.0, 567.0, 6.0, 30.0)),
  R("nippleB", "bare", ["--box", "988", "563", "1011", "594", "--pick", "1004,575", "--smooth", "14", "--width-target", "3.1",
                         "--curve-weight", "0", "--width-smooth", "120", "--band", "off"]),
  R("lowBreastB", "bare", ["--box", "963", "588", "1008", "652", "--pick", "996,615", "--smooth", "30", "--width-target", "3.0",
                            "--corner", "994,641", "--push", "995,616,1.6,22"] + LIT),
  R("monsB", "bare", ["--box", "943", "1030", "1013", "1235", "--pick", "991,1100", "--smooth", "40", "--width-target", "3.3",
                       "--corner", "973,1172"] + LIT, outdir="1,0",
    band_f=band_taper(973.5, 1171.5, 3.0, 16.0), flat_band_col=FLAT),
]
BACK = [
  # clothed: the outline below the shorts' hem comes from the bare (buttBandSync); the shorts' cuff lines stay v14
  R("buttB", "bare", ["--box", "633", "1140", "723", "1310", "--pick", "648,1180", "--smooth", "50", "--width-target", "3.9"] + SHD, resid=9, outdir="-1,0"),
  R("buttC", "clothed", ["--box", "633", "1180", "723", "1310", "--pick", "648,1200", "--smooth", "50", "--width-target", "3.9"] + SHD,
    resid=9, outdir="-1,0"),
  R("buttTopB", "bare", ["--box", "633", "991", "726", "1180", "--pick", "651,1100", "--smooth", "50", "--width-target", "3.8"] + SHD, resid=9,
    outdir="-1,0", band_f=band_taper(726.5, 991.5, 4.0, 18.0), flat_band_col=FLAT),
  R("forearmB", "bare", ["--box", "703", "870", "738", "1003", "--pick", "718,950", "--smooth", "50", "--width-target", "3.8"] + SHD,
    band_f=band_taper(726.5, 991.5, 5.0, 22.0), flat_band_col=FLAT),
  # clothed: the shorts' top edge meets the forearm here; the forearm line is re-inked down to that corner only
  R("forearmC", "clothed", ["--box", "703", "870", "738", "990", "--pick", "718,950", "--smooth", "50", "--width-target", "3.8"] + SHD,
    band_f=band_taper(728.0, 993.0, 2.0, 16.0), flat_band_col=FLAT),
  # the slit's bottom point (y > 860) keeps its clean v14 drawing; the re-ink blends back into it above
  R("waistGap", "both", ["--box", "788", "772", "825", "860", "--pick", "814,835", "--smooth", "30", "--width-target", "3.2",
                          "--width-min", "3.0", "--corner", "802,781"] + AUTOL, band_f=band_taper(798.5, 777.5, 3.0, 12.0)),
  # the slit's arm-side contour (soft, blurred v14 edge with a grey fringe at the top) re-inked too, down to y 858
  R("waistGapL", "both", ["--box", "788", "772", "803", "858", "--pick", "796,820", "--smooth", "30", "--width-target", "3.2",
                           "--corner", "797,777"] + AUTOL),
]

JUNC = [
  P("underbust", "both", F.underbust_join),
  # P("vline", "bare", F.vline_fix),  (superseded by vlineMons in fix2)
  # P("bandaidEnd", "both", F.bandaid_end),  (not needed: the band runs over the band-aid edge now)
]
ARMS = [
  R("armBack", "both", ["--box", "688", "612", "738", "805", "--pick", "708,700", "--smooth", "60", "--width-target", "3.8"] + SHD, outdir="-1,0", resid=8),
  R("deltoidB", "bare", ["--box", "688", "455", "768", "650", "--pick", "707,540", "--smooth", "60", "--width-target", "3.6",
                          "--push", "707,556,-2.5,34"] + SHD, outdir="-1,0", resid=8),
  R("armFrontU", "bare", ["--box", "801", "600", "835", "772", "--pick", "818,700", "--smooth", "50", "--width-target", "3.3", "--mode", "center"]),
  R("armFrontL", "bare", ["--box", "788", "897", "813", "1052", "--pick", "800,960", "--smooth", "50", "--width-target", "3.3", "--mode", "center"]),
]
FING = "829,1240;813,1270;783,1308;731,1302;701,1268;703,1222;728,1196;763,1196;801,1200;827,1212"
HANDS = [
  R("handFrontB", "bare", ["--box", "788", "1050", "828", "1182", "--pick", "813,1120", "--smooth", "34", "--width-target", "3.2"] + AUTOL, outdir="1,0"),
  R("handBackB", "bare", ["--box", "705", "985", "748", "1252", "--pick", "725,1150", "--smooth", "40", "--width-target", "3.5"] + AUTOS, outdir="-1,0",
    pbox=[[711, 992, 729, 1014]]),
  R("gloveFront", "clothed", ["--box", "793", "1092", "837", "1216", "--pick", "817,1150", "--smooth", "40", "--width-target", "3.3"] + AUTOL, outdir="1,0", resid=0),
  R("gloveBack", "clothed", ["--box", "701", "1078", "738", "1246", "--pick", "718,1150", "--smooth", "40", "--width-target", "3.6"] + AUTOS, outdir="-1,0", resid=0),
  {"n": "fingersB", "t": "vec", "k": "bare", "poly": FING, "w": 2.7, "smooth": 2.0},
  {"n": "fingersC", "t": "vec", "k": "clothed", "poly": FING, "w": 2.7, "smooth": 2.0},
]

FEET = [
  # bare: down to the toes; the clothed takes the bare's pixels where skin shows in both (footSync), so no own clothed op
  R("farAnkleB", "bare", ["--box", "813", "2150", "975", "2292", "--pick", "863,2215", "--smooth", "50", "--width-target", "3.4"] + AUTOL,
    band_f=band_smooth(6.0)),
  R("nearShinInstepB", "bare", ["--poly", "873,2280;922,2300;922,2335;797,2335;797,2080;873,2080", "--pick", "815,2150", "--smooth", "50", "--width-target", "3.5"] + AUTOL,
    outdir="0.8,-0.6"),
  # (clothed takes the bare by syncShared/footSync, as herleft) R("nearShinInstepC", "clothed", ["--box", "797", "2080", "868", "2284", "--pick", "815,2150", "--smooth", "50", "--width-target", "3.5"] + AUTOL,
  # (clothed takes the bare by syncShared/footSync, as herleft) outdir="0.8,-0.6"),
  R("heel", "bare", ["--box", "657", "2200", "733", "2336", "--pick", "665,2310", "--smooth", "40", "--width-target", "4.2"] + SHD),
  R("heelSoleB", "bare", ["--box", "657", "2300", "863", "2394", "--pick", "703,2378", "--smooth", "40", "--width-target", "3.9"] + AUTOS),
  R("farToesB", "bare", ["--box", "923", "2268", "1023", "2330", "--pick", "1008,2300", "--smooth", "18", "--width-target", "3.0"] + AUTOL),
  R("nearToesB", "bare", ["--box", "853", "2322", "1008", "2396", "--pick", "963,2384", "--smooth", "18", "--width-target", "3.1"] + AUTOL),
  # toe separations kept as v14 (re-vectorising broke them into dots)
  # {"n": "toesB", "t": "vec", "k": "bare", "poly": "987,2370;973,2380;923,2384;868,2380;871,2352;923,2340;963,2336;987,2340", "w": 2.4, "smooth": 1.6},
  # {"n": "toesC", "t": "vec", "k": "clothed", "poly": "995,2372;973,2384;923,2386;891,2380;891,2350;923,2338;963,2333;995,2340", "w": 2.4, "smooth": 1.6},
]

JUNC2 = [
  R("farShin", "both", ["--box", "821", "2080", "873", "2160", "--pick", "837,2110", "--smooth", "60", "--width-target", "3.4"] + LIT),
  P("deltoidFront", "bare", F.deltoid_front),
  P("shinSeam", "both", F2.shin_seam),
]
CL = [
  # (v14 kept, as herleft) R("shirtChest", "clothed", ["--box", "941", "520", "1008", "598", "--pick", "960,545", "--smooth", "40", "--width-target", "3.0",
  #   "--band", "off"], resid=0, keep_in=1.2),
  # (v14 kept, as herleft) R("underboobC", "clothed", ["--box", "963", "606", "1018", "652", "--pick", "1003,628", "--smooth", "25", "--width-target", "3.0",
  #   "--corner", "994,641"] + AUTOL),
  # (v14 kept, as herleft) {"n": "hemFront", "t": "vec", "k": "clothed", "poly": "1017,624;963,628;963,598;1017,590", "w": 3.0, "smooth": 2.0},
  {"n": "hemArm", "t": "vec", "k": "clothed", "poly": "837,676;805,676;805,630;837,630", "w": 3.2, "smooth": 2.0},
  {"n": "sleeveHemF", "t": "vec", "k": "clothed", "poly": "837,616;807,616;807,578;837,578", "w": 3.2, "smooth": 2.0},
  # (v14 kept, as herleft) R("shortsFront", "clothed", ["--box", "947", "1056", "1008", "1168", "--pick", "995,1130", "--smooth", "34", "--width-target", "3.3",
  #   "--push", "999,1068,-3,12", "--band", "off"], resid=0, keep_in=1.2),
  {"n": "gloveCuff", "t": "vec", "k": "clothed", "poly": "737,1084;711,1084;711,1050;737,1050", "w": 3.2, "smooth": 2.0},
  {"n": "gloveCuffF", "t": "vec", "k": "clothed", "poly": "817,1125;787,1125;787,1090;817,1090", "w": 3.2, "smooth": 2.0},
  {"n": "thumbC", "t": "vec", "k": "clothed", "poly": "833,1270;791,1270;791,1196;833,1196", "w": 2.7, "smooth": 2.0},
  {"n": "thumbB", "t": "vec", "k": "bare", "poly": "833,1262;803,1262;803,1164;833,1164", "w": 2.7, "smooth": 2.0},
]
HAIR_OFF_UNUSED = [
  R("hairOut", "both", ["--box", "541", "455", "663", "872", "--pick", "554,700", "--smooth", "60", "--width-target", "2.6",
                         "--band", "auto"], resid=0),
]
FIX2 = [
  # P("forearmJ", "both", F2.forearm_junction),  (superseded by handJoin, as herleft: it widened the forearm line)
  P("waistTips", "both", F2.waist_tips),
  P("apexNudge", "both", F2.apex_nudge),
  P("armSideRestore", "both", F2.arm_side_restore),
  # P("underbustCorner", "both", F2.underbust_corner),  (superseded by underbustCorner2: it widened the lines it joined)
  P("underbustCorner2", "both", F2.underbust_corner2),
  P("nippleJoin", "bare", F2.nipple_join),
  P("instepNudge", "bare", F2.instep_nudge),
  P("toeInterior", "bare", F2.toe_interior_restore),
  P("vlineMons", "bare", F2.vline_mons),
  P("tuftRestore", "bare", F2.tuft_restore),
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
    out[1028:1075, 964:1014] = False  # belly above the shorts' waistband: soft blend (_waist_blend)
    out[1138:1182, 632:660] = False   # buttock outline just below the shorts' hem: soft blend (_butt_band_blend)
    return out


def _waist_blend(ctx, k):
    """Belly just above the shorts' waistband (y 1028-1075): the clothed takes the bare's re-inked line where skin
    shows in both, fading back to the v14 clothed line over y 1034-1046 so the waistband junction stays v14."""
    from scipy import ndimage as ndi
    bb, bc = ctx.base["bare"].astype(int), ctx.base["clothed"].astype(int)
    near = ndi.binary_erosion(np.abs(bb - bc).max(-1) <= 6, iterations=4)
    H, W = near.shape
    yy, xx = np.mgrid[0:H, 0:W]
    box = (yy >= 1028) & (yy < 1075) & (xx >= 964) & (xx < 1014)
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
        if er > 0:
            m = ndi.binary_erosion(m, iterations=er)
        H, W = m.shape
        yy, xx = np.mgrid[0:H, 0:W]
        box = (yy >= y0) & (yy < y1) & (xx >= x0) & (xx < x1)
        w = (m & box).astype(np.float32) * np.clip((yzero - yy) / float(yzero - yfull), 0, 1)
        img = ctx.img[k].astype(np.float32)
        bare = ctx.img["bare"].astype(np.float32)
        return img + w[..., None] * (bare - img)
    return f


def _thigh_blend(ctx, k):
    """Front thigh just below the shorts' leg opening (x 948-988, y 1199-1262): skin shows in both, so the clothed
    takes the bare's re-inked outline and rim band, fading in over y 1198-1201 right under the hem line's end."""
    import sys
    from scipy import ndimage as ndi
    sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools")
    from common import is_bandlike
    bb, bc = ctx.base["bare"].astype(int), ctx.base["clothed"].astype(int)
    m = ndi.binary_erosion(np.abs(bb - bc).max(-1) < 40, iterations=1) | is_bandlike(ctx.base["clothed"].astype(np.float32))
    H, W = m.shape
    yy, xx = np.mgrid[0:H, 0:W]
    box = (yy >= 1199) & (yy < 1262) & (xx >= 948) & (xx < 988)
    w = (m & box).astype(np.float32) * np.clip((yy - 1198.0) / 3.0, 0, 1)
    img = ctx.img[k].astype(np.float32)
    bare = ctx.img["bare"].astype(np.float32)
    return img + w[..., None] * (bare - img)


def _arm_notch(ctx, k):
    """Clothed: where the shorts' top edge meets the forearm line (x 718-730, y 986-998) v14 had a concave notch in
    the outline and a solid ink knot below it. The clothed takes the bare's junction there: the same smooth outline
    web and the same thin crotch between the hand line and the edge line, with the shorts' blue in place of the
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
    box = (yy >= 986) & (yy < 999) & (xx >= 718) & (xx < 730)
    Lb = luma(bare)
    bgl = (np.abs(bare - bgm).max(-1) < 10)
    nearbg = ndi.binary_dilation(bgl, iterations=2)
    S = np.array([0x66, 0x75, 0x90], np.float32)   # shorts mid blue (the light blue would read as a rim band)
    K = np.array([0x14, 0x0b, 0x0e], np.float32)
    Cb = bare.max(-1) - bare.min(-1)
    cp = box & (bgl | ((Lb <= 100) & (Cb < 30)) | nearbg)   # ink (and its grey AA) and the outer edge
    img[cp] = bare[cp]
    mx = box & ~cp
    a = np.clip((Lb - 13.0) / (150.0 - 13.0), 0, 1)[..., None]
    D = np.array([0x57, 0x5e, 0x71], np.float32)
    T = np.where((xx >= 727)[..., None], S, D)
    img[mx] = (a * T + (1 - a) * K)[mx]
    box2 = (yy >= 996) & (yy < 1006) & (xx >= 717) & (xx < 731)
    C = img.max(-1) - img.min(-1)
    lt = box2 & (luma(img) > 118) & (C > 20) & (img[..., 2] > img[..., 0] + 20)   # the light blue strip, not background
    img[lt] = S
    return img


def _crotch_open(ctx, k):
    """Clothed: the thin shorts-blue wedge between the hand-back line and the shorts' top edge opens from y 991 (as one
    clean V), not as a 4 px run of grey ink-blue mix that thickened the silhouette line just above the corner."""
    img = ctx.img[k].astype(np.float32).copy()
    S = np.array([0x66, 0x75, 0x90], np.float32)
    K = np.array([0x14, 0x0b, 0x0e], np.float32)
    for x, y, a in [(728, 991, 0.5), (728, 992, 0.75), (728, 993, 0.9), (728, 994, 1.0), (728, 995, 1.0),
                    (729, 995, 0.6), (729, 996, 0.9)]:
        img[y, x] = S * a + K * (1 - a)
    return img


def _skin_sync(x0, y0, x1, y1, tol=40, er=2):
    """Feet: where skin shows in both (v14 bare and clothed within tol levels, er px away from straps/footbed) the
    clothed takes the bare's re-inked outline and rim band, so both match exactly."""
    def f(ctx, k=None):
        from scipy import ndimage as ndi
        bb, bc = ctx.base["bare"].astype(int), ctx.base["clothed"].astype(int)
        m = ndi.binary_erosion(np.abs(bb - bc).max(-1) < tol, iterations=er)
        box = np.zeros(m.shape, bool)
        box[y0:y1, x0:x1] = True
        return m & box & (ctx.img["bare"] != ctx.img["clothed"]).any(-1)
    return f


def _foot_blend(ctx, k):
    """Clothed feet: the bare's re-inked far-ankle and near-instep outline where skin shows in both (exact copy),
    fading back to the v14 clothed line over x 907-919 on the far ankle so the strap junction (x > 919) stays v14."""
    m = _skin_sync(784, 2140, 984, 2320)(ctx).astype(np.float32)
    H, W = m.shape
    yy, xx = np.mgrid[0:H, 0:W]
    fa = (yy > 2236) & (yy < 2290) & (xx > 873)
    ramp = np.clip((919.0 - xx) / 12.0, 0, 1)
    w = np.where(fa, m * ramp, m)
    img = ctx.img[k].astype(np.float32)
    bare = ctx.img["bare"].astype(np.float32)
    return img + w[..., None] * (bare - img)


def _butt_band(ctx):
    """Below the shorts' back hem the buttock skin shows in both: the clothed takes the bare's re-inked outline and
    rim band there so both match exactly."""
    import paint_hr as pb
    poly = pb.pmask(ctx.img["bare"].shape, "670,1143;648,1163;631,1163;631,1332;678,1332;678,1150")
    bb, bc = ctx.base["bare"].astype(int), ctx.base["clothed"].astype(int)
    skin = np.abs(bb - bc).max(-1) < 40
    return poly & skin & (ctx.img["bare"] != ctx.img["clothed"]).any(-1)


def _butt_band_blend(ctx, k):
    """As _butt_band, but near the outline (x <= 657) the bare's band and line fade in over y 1168-1180, so the
    shorts' hem tips and cuff (y < 1160) keep their v14 surroundings."""
    m = _butt_band(ctx).astype(np.float32)
    H, W = m.shape
    yy, xx = np.mgrid[0:H, 0:W]
    ramp = np.where(xx <= 657, np.clip((yy - 1168.0) / 12.0, 0, 1), 1.0)
    w = m * ramp
    img = ctx.img[k].astype(np.float32)
    bare = ctx.img["bare"].astype(np.float32)
    return img + w[..., None] * (bare - img)


CLEAN = [
  P("hairTipTrim", "both", F2.hair_tip_trim),
  P("handJoin", "bare", F2.hand_join),
  P("wedgeFill", "bare", F2.wedge_fill),
  C("blotchHair", "both", [669, 578, 707, 618]),
  # C("buttMudB", "bare", [697, 993, 727, 1034]),  (widened the band into the skin; herleft dropped it too)
  C("crotchTint", "bare", [947, 1160, 969, 1200]),
  C("buttStrip", "bare", [646, 1138, 667, 1222]),
  C("handGhost", "bare", [729, 1078, 757, 1212]),
  P("buttBandSync", "clothed", _butt_band_blend),
  P("footSync", "clothed", _foot_blend),
  {"n": "heelSync", "t": "copy", "k": "clothed", "src": "bare", "box": [654, 2150, 744, 2346], "mask_f": _skin_sync(654, 2150, 744, 2346)},
  P("waistBlend", "clothed", _waist_blend),
  P("thighBlend", "clothed", _thigh_blend),
  P("forearmBlend", "clothed", _vblend(712, 940, 740, 996, 991.0, 994.0, tol=256, er=0)),
  P("armNotch", "clothed", _arm_notch),
  P("handJoinC", "clothed", F2.hand_join),
  P("crotchOpen", "clothed", _crotch_open),
  {"n": "syncShared", "t": "copy", "k": "clothed", "src": "bare", "box": [0, 0, 1664, 2496], "mask_f": _shared},
]
STAGES = [("prot", PROT), ("legs", LEGS), ("front", FRONT), ("back", BACK), ("junc", JUNC), ("arms", ARMS), ("hands", HANDS),
          ("feet", FEET), ("junc2", JUNC2), ("cl", CL), ("fix2", FIX2), ("hair", HAIR), ("clean", CLEAN)]

