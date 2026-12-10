# her-left outline ops (run by drive_hl.py)
import numpy as np
import masks_hl as MK
import fix_hl as F
BAND = ["--band-color", "176,185,197"]
LIT = ["--band", "full", "--band-width", "3"] + BAND
SHD = ["--band", "full", "--band-width", "4.5"] + BAND
AUTOL = ["--band", "auto", "--band-width", "3"] + BAND
AUTOS = ["--band", "auto", "--band-width", "4.5"] + BAND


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
  R("legB", "both", ["--box", "905", "1290", "1000", "2290", "--pick", "975,1850", "--smooth", "80", "--width-target", "4.1"] + SHD, resid=10),
]
NAVEL = "665.6,866;665.9,874;666.6,880;668.6,884.5;670.3,888;669.4,892;667.3,895.5;666.2,900;665.9,906"
FRONT = [
  R("bellyF", "both", ["--box", "645", "634", "690", "856", "--pick", "662,750", "--smooth", "40", "--width-target", "3.1",
                        "--corner", "669,641"] + LIT),
  R("bellyF2", "both", ["--box", "645", "914", "690", "1045", "--pick", "664,980", "--smooth", "40", "--width-target", "3.1"] + LIT),
  R("chestB", "bare", ["--box", "650", "452", "800", "563", "--pick", "720,520", "--smooth", "40", "--width-target", "3.2"] + LIT),
  R("nippleB", "bare", ["--box", "652", "556", "684", "594", "--pick", "659,575", "--smooth", "14", "--width-target", "2.8",
                         "--band", "auto", "--band-width", "2.5"] + BAND),
  R("lowBreastB", "bare", ["--box", "655", "588", "700", "652", "--pick", "667,615", "--smooth", "30", "--width-target", "3.0",
                            "--corner", "669,641", "--push", "668,616,1.6,22"] + LIT),
  R("monsB", "bare", ["--box", "650", "1030", "720", "1235", "--pick", "672,1100", "--smooth", "40", "--width-target", "3.3",
                       "--corner", "690,1172"] + LIT, outdir="-1,0"),
]
BACK = [
  R("buttB", "both", ["--box", "940", "1140", "1030", "1310", "--pick", "1015,1180", "--smooth", "50", "--width-target", "3.9"] + SHD, resid=9, outdir="1,0"),
  R("buttTopB", "bare", ["--box", "935", "985", "1030", "1180", "--pick", "1012,1100", "--smooth", "50", "--width-target", "3.8"] + SHD, resid=9, outdir="1,0"),
  R("forearmB", "both", ["--box", "925", "870", "960", "1000", "--pick", "945,950", "--smooth", "50", "--width-target", "3.8"] + SHD),
  R("waistGap", "both", ["--box", "838", "772", "875", "895", "--pick", "849,835", "--smooth", "30", "--width-target", "3.2",
                          "--corner", "861,781", "--corner", "862,886"] + AUTOL),
]

JUNC = [
  P("underbust", "bare", F.underbust_join),
  P("vline", "bare", F.vline_fix),
  # P("bandaidEnd", "both", F.bandaid_end),  (not needed: the band runs over the band-aid edge now)
]
ARMS = [
  R("armBack", "both", ["--box", "925", "612", "975", "805", "--pick", "955,700", "--smooth", "60", "--width-target", "3.8"] + SHD, outdir="1,0", resid=8),
  R("deltoidB", "bare", ["--box", "895", "455", "975", "650", "--pick", "956,540", "--smooth", "60", "--width-target", "3.6",
                          "--push", "956,556,-2.5,34"] + SHD, outdir="1,0", resid=8),
  R("armFrontU", "bare", ["--box", "828", "600", "862", "772", "--pick", "845,700", "--smooth", "50", "--width-target", "3.3", "--mode", "center"]),
  R("armFrontL", "bare", ["--box", "850", "897", "875", "1052", "--pick", "863,960", "--smooth", "50", "--width-target", "3.3", "--mode", "center"]),
]
FING = "836,1212;862,1200;900,1196;935,1196;960,1222;962,1268;932,1302;880,1308;850,1270;834,1240"
HANDS = [
  R("handFrontB", "bare", ["--box", "835", "1050", "875", "1182", "--pick", "850,1120", "--smooth", "34", "--width-target", "3.2"] + AUTOL, outdir="-1,0"),
  R("handBackB", "bare", ["--box", "915", "995", "958", "1252", "--pick", "938,1150", "--smooth", "40", "--width-target", "3.5"] + AUTOS, outdir="1,0"),
  R("gloveFront", "clothed", ["--box", "826", "1092", "870", "1216", "--pick", "846,1150", "--smooth", "40", "--width-target", "3.3"] + AUTOL, outdir="-1,0", resid=0),
  R("gloveBack", "clothed", ["--box", "925", "1078", "962", "1246", "--pick", "945,1150", "--smooth", "40", "--width-target", "3.6"] + AUTOS, outdir="1,0", resid=0),
  {"n": "fingersB", "t": "vec", "k": "bare", "poly": FING, "w": 2.7, "smooth": 2.0},
  {"n": "fingersC", "t": "vec", "k": "clothed", "poly": FING, "w": 2.7, "smooth": 2.0},
]

FEET = [
  R("farAnkle", "both", ["--box", "700", "2150", "850", "2268", "--pick", "800,2215", "--smooth", "50", "--width-target", "3.4"] + AUTOL),
  R("nearShinInstepB", "bare", ["--poly", "790,2045;866,2045;866,2335;741,2335;741,2300;790,2280", "--pick", "848,2150", "--smooth", "50", "--width-target", "3.5"] + AUTOL,
    outdir="-0.8,-0.6"),
  R("nearShinInstepC", "clothed", ["--box", "795", "2045", "866", "2298", "--pick", "848,2150", "--smooth", "50", "--width-target", "3.5"] + AUTOL,
    outdir="-0.8,-0.6"),
  R("heel", "both", ["--box", "930", "2200", "1006", "2350", "--pick", "998,2310", "--smooth", "40", "--width-target", "4.2"] + SHD),
  R("heelSoleB", "bare", ["--box", "800", "2300", "1006", "2394", "--pick", "960,2378", "--smooth", "40", "--width-target", "3.9"] + AUTOS),
  R("farToesB", "bare", ["--box", "640", "2268", "740", "2330", "--pick", "655,2300", "--smooth", "18", "--width-target", "3.0"] + AUTOL),
  R("nearToesB", "bare", ["--box", "655", "2322", "810", "2396", "--pick", "700,2384", "--smooth", "18", "--width-target", "3.1"] + AUTOL),
  # toe separations kept as v14 (re-vectorising broke them into dots)
  # {"n": "toesB", "t": "vec", "k": "bare", "poly": "676,2340;700,2336;740,2340;792,2352;795,2380;740,2384;690,2380;676,2370", "w": 2.4, "smooth": 1.6},
  # {"n": "toesC", "t": "vec", "k": "clothed", "poly": "668,2340;700,2333;740,2338;772,2350;772,2380;740,2386;690,2384;668,2372", "w": 2.4, "smooth": 1.6},
]

JUNC2 = [
  R("farShin", "both", ["--box", "790", "2058", "842", "2160", "--pick", "826,2100", "--smooth", "60", "--width-target", "3.4"] + LIT),
  P("deltoidFront", "bare", F.deltoid_front),
]
CL = [
  R("shirtChest", "clothed", ["--box", "655", "453", "800", "598", "--pick", "720,525", "--smooth", "40", "--width-target", "3.0",
                               "--band", "off"], resid=0),
  R("underboobC", "clothed", ["--box", "645", "606", "700", "652", "--pick", "660,628", "--smooth", "25", "--width-target", "3.0",
                               "--corner", "669,641"] + AUTOL),
  {"n": "hemFront", "t": "vec", "k": "clothed", "poly": "646,590;700,598;700,628;646,624", "w": 3.0, "smooth": 2.0},
  {"n": "hemArm", "t": "vec", "k": "clothed", "poly": "826,630;858,630;858,676;826,676", "w": 3.2, "smooth": 2.0},
  {"n": "sleeveHemF", "t": "vec", "k": "clothed", "poly": "826,578;856,578;856,616;826,616", "w": 3.2, "smooth": 2.0},
  R("shortsFront", "clothed", ["--box", "655", "1056", "716", "1212", "--pick", "668,1130", "--smooth", "34", "--width-target", "3.3",
                                "--push", "664,1068,-3,12", "--band", "off"], resid=0),
  {"n": "liningEdges", "t": "vec", "k": "clothed", "poly": "696,1106;764,1106;764,1210;696,1210", "w": 2.8, "smooth": 2.0},
  {"n": "gloveCuff", "t": "vec", "k": "clothed", "poly": "926,1050;952,1050;952,1084;926,1084", "w": 3.2, "smooth": 2.0},
  {"n": "gloveCuffF", "t": "vec", "k": "clothed", "poly": "846,1090;876,1090;876,1125;846,1125", "w": 3.2, "smooth": 2.0},
  {"n": "thumbC", "t": "vec", "k": "clothed", "poly": "830,1196;872,1196;872,1270;830,1270", "w": 2.7, "smooth": 2.0},
  {"n": "thumbB", "t": "vec", "k": "bare", "poly": "830,1164;860,1164;860,1262;830,1262", "w": 2.7, "smooth": 2.0},
  P("hemBack", "clothed", F.shorts_hem_back),
]
HAIR_OFF = [
  R("hairOut", "both", ["--box", "1000", "455", "1122", "872", "--pick", "1109,700", "--smooth", "60", "--width-target", "2.6",
                         "--band", "auto"], resid=0),
  P("hairTips", "both", F.hair_tips),
]
HAIR = []  # v14 hair outline kept: re-ink/sharpen made it worse (cuts, halos)
def _shared(ctx):
    from scipy import ndimage as ndi
    eq = (ctx.base["bare"] == ctx.base["clothed"]).all(-1)
    eq = ndi.binary_erosion(eq, iterations=6)
    return eq & (ctx.img["bare"] != ctx.img["clothed"]).any(-1)
CLEAN = [
  C("specksC1", "clothed", [833, 479, 849, 495], mode="bg"),
  C("blotchHair", "both", [956, 578, 994, 618]),
  C("buttMudB", "bare", [936, 993, 966, 1034]),
  C("crotchTint", "bare", [694, 1160, 716, 1200]),
  C("buttStrip", "both", [996, 1138, 1017, 1222]),
  C("handGhost", "bare", [906, 1078, 934, 1212]),
  {"n": "syncShared", "t": "copy", "k": "clothed", "src": "bare", "box": [0, 0, 1664, 2496], "mask_f": _shared},
]
STAGES = [("prot", PROT), ("legs", LEGS), ("front", FRONT), ("back", BACK), ("junc", JUNC), ("arms", ARMS), ("hands", HANDS),
          ("feet", FEET), ("junc2", JUNC2), ("cl", CL), ("hair", HAIR), ("clean", CLEAN)]
