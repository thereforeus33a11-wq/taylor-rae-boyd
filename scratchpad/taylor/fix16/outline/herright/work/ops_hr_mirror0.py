# her-right outline ops (run by drive_hl.py)
import numpy as np
import masks_hr as MK
import fix_hr as F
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
  R("legF", "both", ["--box", "793", "1215", "1013", "2040", "--pick", "973,1400", "--smooth", "80", "--width-target", "3.5"] + LIT),
  R("legB", "both", ["--box", "663", "1290", "758", "2290", "--pick", "688,1850", "--smooth", "80", "--width-target", "4.1"] + SHD, resid=10),
]
NAVEL = "997.1,906;996.8,900;995.7,895.5;993.6,892;992.7,888;994.4,884.5;996.4,880;997.1,874;997.4,866"
FRONT = [
  R("bellyF", "both", ["--box", "973", "634", "1018", "856", "--pick", "1001,750", "--smooth", "40", "--width-target", "3.1",
                        "--corner", "994,641"] + LIT),
  R("bellyF2", "both", ["--box", "973", "914", "1018", "1045", "--pick", "999,980", "--smooth", "40", "--width-target", "3.1"] + LIT),
  R("chestB", "bare", ["--box", "863", "452", "1013", "563", "--pick", "943,520", "--smooth", "40", "--width-target", "3.2"] + LIT),
  R("nippleB", "bare", ["--box", "979", "556", "1011", "594", "--pick", "1004,575", "--smooth", "14", "--width-target", "2.8",
                         "--band", "auto", "--band-width", "2.5"] + BAND),
  R("lowBreastB", "bare", ["--box", "963", "588", "1008", "652", "--pick", "996,615", "--smooth", "30", "--width-target", "3.0",
                            "--corner", "994,641", "--push", "995,616,1.6,22"] + LIT),
  R("monsB", "bare", ["--box", "943", "1030", "1013", "1235", "--pick", "991,1100", "--smooth", "40", "--width-target", "3.3",
                       "--corner", "973,1172"] + LIT, outdir="1,0"),
]
BACK = [
  R("buttB", "both", ["--box", "633", "1140", "723", "1310", "--pick", "648,1180", "--smooth", "50", "--width-target", "3.9"] + SHD, resid=9, outdir="-1,0"),
  R("buttTopB", "bare", ["--box", "633", "985", "728", "1180", "--pick", "651,1100", "--smooth", "50", "--width-target", "3.8"] + SHD, resid=9, outdir="-1,0"),
  R("forearmB", "both", ["--box", "703", "870", "738", "1000", "--pick", "718,950", "--smooth", "50", "--width-target", "3.8"] + SHD),
  R("waistGap", "both", ["--box", "788", "772", "825", "895", "--pick", "814,835", "--smooth", "30", "--width-target", "3.2",
                          "--corner", "802,781", "--corner", "801,886"] + AUTOL),
]

JUNC = [
  P("underbust", "bare", F.underbust_join),
  P("vline", "bare", F.vline_fix),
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
  R("handBackB", "bare", ["--box", "705", "995", "748", "1252", "--pick", "725,1150", "--smooth", "40", "--width-target", "3.5"] + AUTOS, outdir="-1,0"),
  R("gloveFront", "clothed", ["--box", "793", "1092", "837", "1216", "--pick", "817,1150", "--smooth", "40", "--width-target", "3.3"] + AUTOL, outdir="1,0", resid=0),
  R("gloveBack", "clothed", ["--box", "701", "1078", "738", "1246", "--pick", "718,1150", "--smooth", "40", "--width-target", "3.6"] + AUTOS, outdir="-1,0", resid=0),
  {"n": "fingersB", "t": "vec", "k": "bare", "poly": FING, "w": 2.7, "smooth": 2.0},
  {"n": "fingersC", "t": "vec", "k": "clothed", "poly": FING, "w": 2.7, "smooth": 2.0},
]

FEET = [
  R("farAnkle", "both", ["--box", "813", "2150", "963", "2268", "--pick", "863,2215", "--smooth", "50", "--width-target", "3.4"] + AUTOL),
  R("nearShinInstepB", "bare", ["--poly", "873,2280;922,2300;922,2335;797,2335;797,2045;873,2045", "--pick", "815,2150", "--smooth", "50", "--width-target", "3.5"] + AUTOL,
    outdir="0.8,-0.6"),
  R("nearShinInstepC", "clothed", ["--box", "797", "2045", "868", "2298", "--pick", "815,2150", "--smooth", "50", "--width-target", "3.5"] + AUTOL,
    outdir="0.8,-0.6"),
  R("heel", "both", ["--box", "657", "2200", "733", "2350", "--pick", "665,2310", "--smooth", "40", "--width-target", "4.2"] + SHD),
  R("heelSoleB", "bare", ["--box", "657", "2300", "863", "2394", "--pick", "703,2378", "--smooth", "40", "--width-target", "3.9"] + AUTOS),
  R("farToesB", "bare", ["--box", "923", "2268", "1023", "2330", "--pick", "1008,2300", "--smooth", "18", "--width-target", "3.0"] + AUTOL),
  R("nearToesB", "bare", ["--box", "853", "2322", "1008", "2396", "--pick", "963,2384", "--smooth", "18", "--width-target", "3.1"] + AUTOL),
  # toe separations kept as v14 (re-vectorising broke them into dots)
  # {"n": "toesB", "t": "vec", "k": "bare", "poly": "987,2370;973,2380;923,2384;868,2380;871,2352;923,2340;963,2336;987,2340", "w": 2.4, "smooth": 1.6},
  # {"n": "toesC", "t": "vec", "k": "clothed", "poly": "995,2372;973,2384;923,2386;891,2380;891,2350;923,2338;963,2333;995,2340", "w": 2.4, "smooth": 1.6},
]

JUNC2 = [
  R("farShin", "both", ["--box", "821", "2058", "873", "2160", "--pick", "837,2100", "--smooth", "60", "--width-target", "3.4"] + LIT),
  P("deltoidFront", "bare", F.deltoid_front),
]
CL = [
  R("shirtChest", "clothed", ["--box", "863", "453", "1008", "598", "--pick", "943,525", "--smooth", "40", "--width-target", "3.0",
                               "--band", "off"], resid=0),
  R("underboobC", "clothed", ["--box", "963", "606", "1018", "652", "--pick", "1003,628", "--smooth", "25", "--width-target", "3.0",
                               "--corner", "994,641"] + AUTOL),
  {"n": "hemFront", "t": "vec", "k": "clothed", "poly": "1017,624;963,628;963,598;1017,590", "w": 3.0, "smooth": 2.0},
  {"n": "hemArm", "t": "vec", "k": "clothed", "poly": "837,676;805,676;805,630;837,630", "w": 3.2, "smooth": 2.0},
  {"n": "sleeveHemF", "t": "vec", "k": "clothed", "poly": "837,616;807,616;807,578;837,578", "w": 3.2, "smooth": 2.0},
  R("shortsFront", "clothed", ["--box", "947", "1056", "1008", "1212", "--pick", "995,1130", "--smooth", "34", "--width-target", "3.3",
                                "--push", "999,1068,-3,12", "--band", "off"], resid=0),
  {"n": "liningEdges", "t": "vec", "k": "clothed", "poly": "967,1210;899,1210;899,1106;967,1106", "w": 2.8, "smooth": 2.0},
  {"n": "gloveCuff", "t": "vec", "k": "clothed", "poly": "737,1084;711,1084;711,1050;737,1050", "w": 3.2, "smooth": 2.0},
  {"n": "gloveCuffF", "t": "vec", "k": "clothed", "poly": "817,1125;787,1125;787,1090;817,1090", "w": 3.2, "smooth": 2.0},
  {"n": "thumbC", "t": "vec", "k": "clothed", "poly": "833,1270;791,1270;791,1196;833,1196", "w": 2.7, "smooth": 2.0},
  {"n": "thumbB", "t": "vec", "k": "bare", "poly": "833,1262;803,1262;803,1164;833,1164", "w": 2.7, "smooth": 2.0},
  P("hemBack", "clothed", F.shorts_hem_back),
]
HAIR_OFF = [
  R("hairOut", "both", ["--box", "541", "455", "663", "872", "--pick", "554,700", "--smooth", "60", "--width-target", "2.6",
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
  C("specksC1", "clothed", [814, 479, 830, 495], mode="bg"),
  C("blotchHair", "both", [669, 578, 707, 618]),
  C("buttMudB", "bare", [697, 993, 727, 1034]),
  C("crotchTint", "bare", [947, 1160, 969, 1200]),
  C("buttStrip", "both", [646, 1138, 667, 1222]),
  C("handGhost", "bare", [729, 1078, 757, 1212]),
  {"n": "syncShared", "t": "copy", "k": "clothed", "src": "bare", "box": [0, 0, 1664, 2496], "mask_f": _shared},
]
STAGES = [("prot", PROT), ("legs", LEGS), ("front", FRONT), ("back", BACK), ("junc", JUNC), ("arms", ARMS), ("hands", HANDS),
          ("feet", FEET), ("junc2", JUNC2), ("cl", CL), ("hair", HAIR), ("clean", CLEAN)]

