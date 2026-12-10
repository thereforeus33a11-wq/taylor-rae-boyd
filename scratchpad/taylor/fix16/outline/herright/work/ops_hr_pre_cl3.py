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
  R("buttB", "both", ["--box", "633", "1140", "723", "1310", "--pick", "648,1180", "--smooth", "50", "--width-target", "3.9"] + SHD, resid=9, outdir="-1,0"),
  R("buttTopB", "bare", ["--box", "633", "991", "726", "1180", "--pick", "651,1100", "--smooth", "50", "--width-target", "3.8"] + SHD, resid=9,
    outdir="-1,0", band_f=band_taper(726.5, 991.5, 4.0, 18.0), flat_band_col=FLAT),
  R("forearmB", "bare", ["--box", "703", "870", "738", "1003", "--pick", "718,950", "--smooth", "50", "--width-target", "3.8"] + SHD,
    band_f=band_taper(726.5, 991.5, 2.0, 16.0), flat_band_col=FLAT),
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
  R("farAnkle", "both", ["--box", "813", "2150", "963", "2266", "--pick", "863,2215", "--smooth", "50", "--width-target", "3.4"] + AUTOL,
    band_f=band_smooth(6.0)),
  R("nearShinInstepB", "bare", ["--poly", "873,2280;922,2300;922,2335;797,2335;797,2080;873,2080", "--pick", "815,2150", "--smooth", "50", "--width-target", "3.5"] + AUTOL,
    outdir="0.8,-0.6"),
  R("nearShinInstepC", "clothed", ["--box", "797", "2080", "868", "2284", "--pick", "815,2150", "--smooth", "50", "--width-target", "3.5"] + AUTOL,
    outdir="0.8,-0.6"),
  R("heel", "both", ["--box", "657", "2200", "733", "2336", "--pick", "665,2310", "--smooth", "40", "--width-target", "4.2"] + SHD),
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
  R("shirtChest", "clothed", ["--box", "941", "520", "1008", "598", "--pick", "960,545", "--smooth", "40", "--width-target", "3.0",
                               "--band", "off"], resid=0, keep_in=1.2),
  R("underboobC", "clothed", ["--box", "963", "606", "1018", "652", "--pick", "1003,628", "--smooth", "25", "--width-target", "3.0",
                               "--corner", "994,641"] + AUTOL),
  {"n": "hemFront", "t": "vec", "k": "clothed", "poly": "1017,624;963,628;963,598;1017,590", "w": 3.0, "smooth": 2.0},
  {"n": "hemArm", "t": "vec", "k": "clothed", "poly": "837,676;805,676;805,630;837,630", "w": 3.2, "smooth": 2.0},
  {"n": "sleeveHemF", "t": "vec", "k": "clothed", "poly": "837,616;807,616;807,578;837,578", "w": 3.2, "smooth": 2.0},
  R("shortsFront", "clothed", ["--box", "947", "1056", "1008", "1168", "--pick", "995,1130", "--smooth", "34", "--width-target", "3.3",
                                "--push", "999,1068,-3,12", "--band", "off"], resid=0, keep_in=1.2),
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
  P("forearmJ", "both", F2.forearm_junction),
  P("waistTips", "both", F2.waist_tips),
  P("underbustCorner", "both", F2.underbust_corner),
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
    return near & chg & (ctx.img["bare"] != ctx.img["clothed"]).any(-1)


def _butt_band(ctx):
    """Below the shorts' back hem the buttock skin shows in both: the clothed takes the bare's re-inked outline and
    rim band there so both match exactly."""
    import paint_hr as pb
    poly = pb.pmask(ctx.img["bare"].shape, "670,1143;648,1163;631,1163;631,1332;678,1332;678,1150")
    bb, bc = ctx.base["bare"].astype(int), ctx.base["clothed"].astype(int)
    skin = np.abs(bb - bc).max(-1) < 40
    return poly & skin & (ctx.img["bare"] != ctx.img["clothed"]).any(-1)


CLEAN = [
  P("hairTipTrim", "both", F2.hair_tip_trim),
  P("wedgeFill", "bare", F2.wedge_fill),
  C("blotchHair", "both", [669, 578, 707, 618]),
  # C("buttMudB", "bare", [697, 993, 727, 1034]),  (widened the band into the skin; herleft dropped it too)
  C("crotchTint", "bare", [947, 1160, 969, 1200]),
  C("buttStrip", "both", [646, 1138, 667, 1222]),
  C("handGhost", "bare", [729, 1078, 757, 1212]),
  {"n": "buttBandSync", "t": "copy", "k": "clothed", "src": "bare", "box": [631, 1140, 679, 1332], "mask_f": _butt_band},
  {"n": "syncShared", "t": "copy", "k": "clothed", "src": "bare", "box": [0, 0, 1664, 2496], "mask_f": _shared},
]
STAGES = [("prot", PROT), ("legs", LEGS), ("front", FRONT), ("back", BACK), ("junc", JUNC), ("arms", ARMS), ("hands", HANDS),
          ("feet", FEET), ("junc2", JUNC2), ("cl", CL), ("fix2", FIX2), ("hair", HAIR), ("clean", CLEAN)]

