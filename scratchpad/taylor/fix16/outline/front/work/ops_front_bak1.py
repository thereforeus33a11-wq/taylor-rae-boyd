B = ["--band", "full", "--band-width", "6.5", "--band-color", "176,185,197"]
L = ["--smooth", "80"]
def R(n, k, a, **kw):
    d = {"n": n, "t": "reink", "k": k, "a": a, "resid": 7}
    d.update(kw)
    return d

LEGS = [
  R("Lout", "both", ["--box", "540", "1290", "660", "2236", "--pick", "576,1800"] + L + B),
  R("Lin", "both", ["--box", "680", "1290", "800", "2236", "--pick", "731,1800"] + L + B),
  R("Rin", "both", ["--box", "800", "1290", "930", "2236", "--pick", "871,1800"] + L + B),
  R("Rout", "both", ["--box", "960", "1290", "1080", "2236", "--pick", "1031,1800"] + L + B),
  R("RkneeStroke", "both", ["--box", "852", "1610", "900", "1765", "--pick", "876,1700", "--mode", "center", "--smooth", "30"], pzone=["Rin"], resid=0),
]
WAIST = [
  R("Lwaist", "both", ["--box", "630", "700", "700", "882", "--pick", "655,800", "--smooth", "60"] + B, outdir="-1,0"),
  R("Rwaist", "both", ["--box", "920", "700", "980", "882", "--pick", "945,800", "--smooth", "60"] + B, outdir="1,0"),
  R("Lgap", "both", ["--box", "560", "875", "680", "992", "--pick", "627,920", "--smooth", "60"] + B),
  R("Rgap", "both", ["--box", "940", "875", "1060", "992", "--pick", "973,920", "--smooth", "60"] + B),
  R("LhipB", "bare", ["--box", "540", "996", "640", "1300", "--pick", "584,1050", "--smooth", "70"] + B),
  R("RhipB", "bare", ["--box", "990", "996", "1080", "1300", "--pick", "1024,1050", "--smooth", "70"] + B),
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
  R("LarmInBg", "both", ["--box", "540", "848", "615", "1045", "--pick", "588,920", "--smooth", "80"] + BA),
  R("RarmInBg", "both", ["--box", "990", "848", "1065", "1045", "--pick", "1012,920", "--smooth", "80"] + BA),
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
  R("LwristInB", "bare", ["--box", "512", "1040", "552", "1168", "--pick", "536,1060"] + HW),
  R("LwristOutB", "bare", ["--box", "440", "1040", "500", "1212", "--pick", "485,1060"] + HW),
  R("RwristInB", "bare", ["--box", "1050", "1040", "1090", "1168", "--pick", "1065,1060"] + HW),
  R("RwristOutB", "bare", ["--box", "1100", "1040", "1165", "1212", "--pick", "1119,1060"] + HW),
  boost_op("LhandBoost", "bare", (440, 1150, 552, 1310), prot_zones=("LwristInB", "LwristOutB")),
  boost_op("RhandBoost", "bare", (1048, 1150, 1165, 1310), prot_zones=("RwristInB", "RwristOutB")),
  {"n": "LthumbBlotch", "t": "clean", "k": "bare", "box": [514, 1188, 542, 1234], "thresh": 3.0},
  {"n": "RthumbBlotch", "t": "clean", "k": "bare", "box": [1062, 1184, 1090, 1230], "thresh": 3.0},
]
FT = ["--band", "off", "--width-target", "3.3", "--ink-color", "7,6,6"]
FEET = [
  R("LankOutB", "bare", ["--box", "584", "2226", "632", "2335", "--pick", "607,2300", "--smooth", "40"] + B),
  R("LankInB", "bare", ["--box", "680", "2226", "735", "2335", "--pick", "704,2300", "--smooth", "40"] + B),
  R("RankInB", "bare", ["--box", "860", "2226", "925", "2335", "--pick", "900,2300", "--smooth", "40"] + B),
  R("RankOutB", "bare", ["--box", "980", "2226", "1022", "2335", "--pick", "1005,2300", "--smooth", "40"] + B),
  R("LfootOutB", "bare", ["--box", "584", "2325", "630", "2390", "--pick", "597,2350", "--smooth", "20", "--band", "off"]),
  R("LfootInB", "bare", ["--box", "696", "2325", "740", "2390", "--pick", "716,2350", "--smooth", "20", "--band", "off"]),
  R("RfootInB", "bare", ["--box", "858", "2325", "905", "2390", "--pick", "879,2350", "--smooth", "20", "--band", "off"]),
  R("RfootOutB", "bare", ["--box", "990", "2325", "1016", "2390", "--pick", "1006,2350", "--smooth", "20", "--band", "off"]),
  {"n": "cpAnkLO", "t": "copy", "src": "bare", "k": "clothed", "box": [585, 2228, 632, 2306]},
  {"n": "cpAnkLI", "t": "copy", "src": "bare", "k": "clothed", "box": [678, 2228, 728, 2306]},
  {"n": "cpAnkRI", "t": "copy", "src": "bare", "k": "clothed", "box": [870, 2228, 926, 2306]},
  {"n": "cpAnkRO", "t": "copy", "src": "bare", "k": "clothed", "box": [978, 2228, 1024, 2306]},
  R("LankOutC", "clothed", ["--box", "588", "2280", "632", "2318", "--pick", "607,2296", "--smooth", "30"] + B),
  R("LankInC", "clothed", ["--box", "680", "2280", "728", "2318", "--pick", "704,2296", "--smooth", "30"] + B),
  R("RankInC", "clothed", ["--box", "870", "2280", "924", "2316", "--pick", "900,2296", "--smooth", "30"] + B),
  R("RankOutC", "clothed", ["--box", "980", "2280", "1022", "2316", "--pick", "1005,2296", "--smooth", "30"] + B),
  R("LtoesB", "bare", ["--box", "586", "2368", "738", "2425", "--pick", "668,2400.5", "--smooth", "12", "--corner", "634,2393", "--corner", "654,2395", "--corner", "681,2394", "--corner", "614,2391"] + FT, resid=0),
  R("RtoesB", "bare", ["--box", "862", "2368", "1012", "2425", "--pick", "890,2401.5", "--smooth", "12", "--corner", "911,2393", "--corner", "940,2394", "--corner", "960,2393", "--corner", "977,2392"] + FT, resid=0),
  {"n": "LtoeSepB", "t": "auto", "k": "bare", "box": [598, 2355, 732, 2412], "center": ["--smooth", "10", "--width-target", "2.0", "--ink-color", "7,6,6"], "min_center": 6, "pzone_all": True},
  {"n": "RtoeSepB", "t": "auto", "k": "bare", "box": [872, 2355, 1006, 2412], "center": ["--smooth", "10", "--width-target", "2.0", "--ink-color", "7,6,6"], "min_center": 6, "pzone_all": True},
  {"n": "LfeetSpeckB", "t": "clean", "k": "bare", "mode": "bg", "box": [570, 2330, 760, 2450], "bg_tol": 3.5, "max_chroma": 40, "ink_clear": 1},
  {"n": "RfeetSpeckB", "t": "clean", "k": "bare", "mode": "bg", "box": [850, 2330, 1030, 2450], "bg_tol": 3.5, "max_chroma": 40, "ink_clear": 1},
  {"n": "LstrapOutC", "t": "auto", "k": "clothed", "box": [586, 2308, 616, 2350], "edge": ["--smooth", "8", "--band", "off"]},
  {"n": "RstrapOutC", "t": "auto", "k": "clothed", "box": [994, 2308, 1022, 2350], "edge": ["--smooth", "8", "--band", "off"]},
  {"n": "RstrapInC", "t": "auto", "k": "clothed", "box": [872, 2308, 906, 2354], "edge": ["--smooth", "8", "--band", "off"]},
]
STAGES = [("legs", LEGS), ("waist", WAIST), ("arms", ARMS), ("hands", HANDS), ("feet", FEET)]
