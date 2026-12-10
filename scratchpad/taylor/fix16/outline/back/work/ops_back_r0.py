import numpy as np
# Back view outline ops (stages run by drive_back.py)
SH = ["--band-color", "176,185,198"]          # shadow side band (viewer-left edge of each form)
LT = ["--band-color", "197,206,217"]          # lit side band (viewer-right edge)
import fix_back as F
def P(n, k, f):
    return {"n": n, "t": "paint", "k": k, "f": f}
def R(n, k, a, **kw):
    d = {"n": n, "t": "reink", "k": k, "a": a, "resid": 7}
    d.update(kw)
    return d

LEGS = [
  R("LLout", "both", ["--box", "560", "1262", "660", "2250", "--pick", "600,1900", "--smooth", "80",
                      "--band", "full", "--band-width", "8.5", "--width-target", "3.7"] + SH),
  R("LLin", "both", ["--box", "700", "1262", "820", "2250", "--pick", "750,1900", "--smooth", "80",
                     "--band", "full", "--band-width", "6", "--width-target", "2.9"] + LT),
  R("RLin", "both", ["--box", "840", "1262", "945", "2250", "--pick", "903,1900", "--smooth", "80",
                     "--band", "full", "--band-width", "8.5", "--width-target", "3.7"] + SH),
  R("RLout", "both", ["--box", "990", "1262", "1100", "2250", "--pick", "1053,1900", "--smooth", "80",
                      "--band", "full", "--band-width", "6", "--width-target", "2.9"] + LT),
]
# bare torso flanks / hips: hair tip down into the thigh (overlaps the leg run so the weight flows on)
FLANKS = [
  R("Lflank", "bare", ["--box", "540", "850", "700", "1330", "--pick", "626,1000", "--smooth", "70",
                       "--band", "full", "--band-width", "8.5", "--width-target", "3.4"] + SH),
  R("Rflank", "bare", ["--box", "960", "856", "1110", "1330", "--pick", "1033,1000", "--smooth", "70",
                       "--band", "full", "--band-width", "6", "--width-target", "2.8"] + LT),
]
# arms (bare first; shared skin is copied into clothed later)
ARMS = [
  R("LarmOut", "bare", ["--box", "425", "443", "700", "1100", "--pick", "543,800", "--smooth", "70",
                        "--band", "full", "--band-width", "8.5", "--width-target", "3.2"] + SH),
  R("LarmIn", "bare", ["--box", "480", "700", "660", "1100", "--pick", "604,880", "--smooth", "70",
                       "--band", "auto", "--band-width", "6", "--width-target", "2.7"] + LT),
  R("RarmOut", "bare", ["--box", "1000", "440", "1235", "1100", "--pick", "1120,800", "--smooth", "70",
                        "--band", "full", "--band-width", "6", "--width-target", "2.8"] + LT),
  R("RarmIn", "bare", ["--box", "1025", "690", "1180", "1100", "--pick", "1057,880", "--smooth", "70",
                       "--band", "auto", "--band-width", "8.5", "--width-target", "3.1"] + SH),
]

LF = [(647.5,2226),(646.8,2245),(645.5,2262),(643.8,2276),(642.6,2288),(642.6,2297),(643.4,2306),(642.6,2313),(639.5,2320),
      (633,2328),(624.5,2337),(616,2346),(609,2355),(604.5,2364),(603,2372),(604.5,2379),(609.5,2384),(618,2386.5),(628,2387.5),
      (637,2388.5),(645,2392),(653,2398),(663,2403),(677,2406.5),(692,2407),(705,2405.5),(715,2401),(721,2395),(725,2389),(730,2384),
      (737,2380.5),(743,2375.5),(746.5,2368),(747,2360),(745,2350),(740.5,2340),(735,2331),(731,2323),(728.5,2316),(727.6,2310),
      (727.3,2306),(727.0,2296),(727.6,2284),(728.7,2272),(728.9,2262),(727.4,2252),(724.6,2240),(722.6,2226)]
RF = [(1653 - x, y) for (x, y) in LF][::-1]
FEET = [
  R("footL", "bare", ["--box", "590", "2224", "762", "2416", "--pick", "690,2406", "--smooth", "30", "--band", "auto",
                      "--band-width", "8", "--width-target", "3.45"] + SH, target=LF, band_side=(685, 8.5, 6.0),
    wscale_side=(700, 1.06, 0.86)),
  R("footR", "bare", ["--box", "890", "2224", "1064", "2416", "--pick", "968,2406", "--smooth", "30", "--band", "auto",
                      "--band-width", "8", "--width-target", "3.45"] + SH, target=RF, band_side=(968, 8.5, 6.0),
    wscale_side=(985, 1.06, 0.86)),
  P("medial", "bare", F.medial_redo),
  P("lateralSeam", "bare", F.lateral_seam),
  P("achilles", "both", F.achilles_soften),
]
JUNC = [
  P("shL", "bare", F.shoulder_L),
  P("shR", "bare", F.shoulder_R),
]
CROTCH = [
  R("gapTop", "bare", ["--box", "796", "1222", "862", "1300", "--pick", "829,1231", "--smooth", "24", "--band", "auto",
                       "--band-width", "7", "--width-target", "3.2"] + SH, band_side=(829, 8.5, 6.0)),
  P("closure", "bare", F.crotch_closure),
]
HN = ["--band", "auto", "--band-width", "5", "--width-target", "2.7"]
HANDS = [
  # her right hand (viewer right)
  R("RhOut", "bare", ["--box", "1196", "1092", "1263", "1246", "--pick", "1245,1160", "--smooth", "34", "--push", "1254,1192,-2.2,16"] + HN + LT),
  R("RhIn", "bare", ["--box", "1148", "1092", "1186", "1186", "--pick", "1163,1140", "--smooth", "34"] + HN + SH),
  R("RhThumb", "bare", ["--box", "1160", "1180", "1206", "1224", "--pick", "1180,1218", "--smooth", "16",
                        "--band", "off", "--width-target", "2.5"]),
  R("RhFing", "bare", ["--box", "1162", "1240", "1252", "1312", "--pick", "1215,1302", "--smooth", "16",
                       "--band", "off", "--width-target", "2.5"]),
  # her left hand (viewer left)
  R("LhOut", "bare", ["--box", "398", "1092", "460", "1250", "--pick", "415,1160", "--smooth", "34", "--push", "406,1190,-2.2,16"] + HN + SH),
  R("LhIn", "bare", ["--box", "484", "1092", "512", "1186", "--pick", "497,1140", "--smooth", "34"] + HN + LT),
  R("LhThumb", "bare", ["--box", "452", "1180", "506", "1224", "--pick", "478,1218", "--smooth", "16",
                        "--band", "off", "--width-target", "2.5"]),
  R("LhFing", "bare", ["--box", "404", "1240", "496", "1312", "--pick", "450,1302", "--smooth", "16",
                       "--band", "off", "--width-target", "2.5"]),
]
from scipy import ndimage as _ndi
import numpy as _np
def _shared(ctx):
    eq = (ctx.base["bare"] == ctx.base["clothed"]).all(-1)
    eq = _ndi.binary_erosion(eq, iterations=6)
    return eq & ctx.chg["bare"]
def _eq_chg(ctx):
    return (ctx.base["bare"] == ctx.base["clothed"]).all(-1) & ctx.chg["bare"]
def _sync(ctx):
    eq = (ctx.base["bare"] == ctx.base["clothed"]).all(-1)
    eq = _ndi.binary_erosion(eq, iterations=6)
    return eq & (ctx.img["bare"] != ctx.img["clothed"]).any(-1)
def _ankle_sync(ctx):
    d = np.abs(ctx.base["bare"].astype(np.float32) - ctx.base["clothed"].astype(np.float32)).max(-1)
    ok = _ndi.binary_erosion(d < 6, iterations=3)
    m = np.zeros(ok.shape, bool)
    m[2224:2340, 590:1070] = True
    return m & ok & (ctx.img["bare"] != ctx.img["clothed"]).any(-1)
COPY = [{"n": "copyShared", "t": "copy", "k": "clothed", "src": "bare", "box": [0, 0, 1664, 2496], "mask_f": _shared}]
LFa, LFm = LF[:8], LF[-9:]
RFm, RFa = [(1653 - x, y) for (x, y) in LFm], [(1653 - x, y) for (x, y) in LFa]
CL = [
  # ankles (same targets as the bare feet), down to the straps
  # (replaced by ankleSync) R("LankAc", "clothed", ["--box", "625", "2224", "662", "2316", "--pick", "643,2290", "--smooth", "30", "--band", "full",
#                         "--band-width", "8.5", "--width-target", "3.6"] + SH, target=LFa),
  # (replaced by ankleSync) R("LankMc", "clothed", ["--box", "712", "2224", "745", "2316", "--pick", "728,2270", "--smooth", "30", "--band", "full",
#                         "--band-width", "6", "--width-target", "3.0"] + LT, target=LFm),
  # (replaced by ankleSync) R("RankMc", "clothed", ["--box", "908", "2224", "942", "2316", "--pick", "925,2270", "--smooth", "30", "--band", "full",
#                         "--band-width", "8.5", "--width-target", "3.6"] + SH, target=RFm),
  # (replaced by ankleSync) R("RankAc", "clothed", ["--box", "990", "2224", "1028", "2316", "--pick", "1010,2290", "--smooth", "30", "--band", "full",
#                         "--band-width", "6", "--width-target", "3.0"] + LT, target=RFa),
  # flip-flop soles
  R("LsoleC", "clothed", ["--box", "584", "2352", "766", "2444", "--pick", "680,2438", "--smooth", "30", "--band", "off",
                          "--width-target", "3.4"]),
  R("RsoleC", "clothed", ["--box", "852", "2352", "1068", "2444", "--pick", "968,2438", "--smooth", "30", "--band", "off",
                          "--width-target", "3.4"]),
  # sleeves
  R("LsleeveC", "clothed", ["--box", "588", "441", "704", "578", "--pick", "610,520", "--smooth", "60", "--band", "off",
                            "--width-target", "3.3"], resid=0),
  P("LsleeveRestore", "clothed", F.sleeve_L_restore),
  R("RsleeveC", "clothed", ["--box", "1000", "446", "1086", "598", "--pick", "1065,520", "--smooth", "60", "--band", "on",
                            "--band-width", "3.5", "--band-color", "250,249,250", "--width-target", "3.0"], resid=0),
  R("LarmCuffC", "clothed", ["--box", "588", "600", "640", "668", "--pick", "600,630", "--smooth", "60", "--band", "full",
                             "--band-width", "8.5", "--width-target", "3.2"] + SH),
  R("RarmCuffC", "clothed", ["--box", "1056", "598", "1100", "680", "--pick", "1075,640", "--smooth", "60", "--band", "full",
                             "--band-width", "6", "--width-target", "2.8"] + LT),
  # gloves
  R("LgCuffC", "clothed", ["--box", "426", "1042", "452", "1094", "--pick", "438,1070", "--smooth", "30", "--band", "off",
                           "--width-target", "3.0"]),
  R("LgOutC", "clothed", ["--box", "398", "1098", "440", "1236", "--pick", "418,1150", "--smooth", "40", "--band", "auto",
                          "--width-target", "3.0", "--push", "406,1185,-1.8,14"]),
  R("LgInC", "clothed", ["--box", "486", "1100", "514", "1190", "--pick", "500,1140", "--smooth", "40", "--band", "off",
                         "--width-target", "2.9"]),
  R("RgCuffC", "clothed", ["--box", "1134", "1050", "1160", "1100", "--pick", "1146,1075", "--smooth", "30", "--band", "off",
                           "--width-target", "3.0"]),
  R("RgCuffOutC", "clothed", ["--box", "1218", "1046", "1240", "1104", "--pick", "1230,1075", "--smooth", "30", "--band", "off",
                              "--width-target", "3.0"]),
  R("RgOutC", "clothed", ["--box", "1226", "1104", "1266", "1236", "--pick", "1245,1150", "--smooth", "40", "--band", "auto",
                          "--width-target", "3.0", "--push", "1257,1188,-1.8,14"]),
  R("RgInC", "clothed", ["--box", "1148", "1100", "1180", "1196", "--pick", "1162,1140", "--smooth", "40", "--band", "off",
                         "--width-target", "2.9"]),
  # shorts silhouette: flank -> shorts side -> cuff flap, then thigh under the cuff
  R("LshortsC", "clothed", ["--box", "585", "905", "690", "1062", "--pick", "620,1010", "--smooth", "40", "--band", "auto",
                            "--width-target", "3.2"]),
  R("RshortsC", "clothed", ["--box", "970", "905", "1078", "1050", "--pick", "1035,1010", "--smooth", "40", "--band", "auto",
                            "--width-target", "2.9"]),
  R("LthighC", "clothed", ["--box", "575", "1080", "625", "1170", "--pick", "590,1120", "--smooth", "50", "--band", "full",
                           "--band-width", "8.5", "--width-target", "3.5"] + SH),
  R("RthighC", "clothed", ["--box", "1040", "1084", "1095", "1170", "--pick", "1070,1120", "--smooth", "50", "--band", "full",
                           "--band-width", "6", "--width-target", "2.9"] + LT),
  # waistband top edge (skin above, denim below)
  R("waistC", "clothed", ["--box", "676", "940", "1006", "976", "--pick", "840,962", "--smooth", "60", "--band", "off",
                          "--width-target", "2.8"], outdir="0,-1", resid=0),
  # crotch / thigh gap
  R("gapTopC", "clothed", ["--box", "796", "1222", "862", "1300", "--pick", "829,1236", "--smooth", "24", "--band", "auto",
                           "--band-width", "7", "--width-target", "3.2"] + SH, band_side=(829, 8.5, 6.0)),
]
HAIR = [
  R("hairR", "both", ["--box", "846", "76", "975", "434", "--pick", "950,250", "--smooth", "60", "--band", "on",
                      "--band-width", "5", "--width-target", "3.0"], resid=0),
  R("hairTL", "both", ["--box", "698", "76", "828", "205", "--pick", "740,120", "--smooth", "60", "--band", "on",
                       "--band-width", "5", "--width-target", "3.0"], resid=0),
  R("hairArmR", "bare", ["--box", "990", "606", "1022", "712", "--pick", "1005,650", "--smooth", "60", "--band", "off",
                         "--width-target", "2.8"], outdir="1,0", resid=0),
  R("hairR2", "both", ["--box", "940", "330", "986", "434", "--pick", "968,400", "--smooth", "60", "--band", "on",
                       "--band-width", "5", "--width-target", "3.0"], resid=0),
  {"n": "hairArmRcopy", "t": "copy", "k": "clothed", "src": "bare", "box": [975, 603, 1035, 730], "mask_f": _eq_chg},
]
def C(n, k, box, **kw):
    d = {"n": n, "t": "clean", "k": k, "box": box}
    d.update(kw)
    return d
CLEAN = [
  P("gapFill", "both", F.gap_fill),
  P("bgSpecks", "both", F.bg_specks),
  P("newDark", "both", F.new_dark_specks),
  P("bandTapers", "both", F.band_tapers),
  P("tinyFixes", "both", F.tiny_fixes),
  {"n": "syncShared", "t": "copy", "k": "clothed", "src": "bare", "box": [0, 0, 1664, 2496], "mask_f": _sync},
  {"n": "ankleSync", "t": "copy", "k": "clothed", "src": "bare", "box": [590, 2224, 1070, 2340], "mask_f": _ankle_sync},
  C("foldPaleL", "both", [690, 1238, 772, 1258]),
  C("foldPaleR", "both", [896, 1236, 946, 1254]),
  C("buttMud", "bare", [760, 1092, 832, 1168]),
  C("cuffSpeck", "clothed", [668, 1084, 686, 1102]),
  C("strapL1", "clothed", [618, 2314, 656, 2354]),
  C("strapL2", "clothed", [718, 2318, 752, 2356]),
  C("strapR1", "clothed", [884, 2322, 916, 2356]),
  C("strapR2", "clothed", [1014, 2314, 1048, 2354]),
  C("gloveDots", "clothed", [404, 1188, 432, 1234]),
]
STAGES = [("legs", LEGS), ("flanks", FLANKS), ("arms", ARMS), ("junc", JUNC), ("feet", FEET), ("crotch", CROTCH), ("hands", HANDS), ("copy", COPY), ("clothed", CL), ("hair", HAIR), ("clean", CLEAN)]
