import numpy as np
# Back view outline ops (stages run by drive_back.py)
SH = ["--band-color", "176,185,198"]          # shadow side band (viewer-left edge of each form)
LT = ["--band-color", "197,206,217"]          # lit side band (viewer-right edge)
import fix_back as F
import fix_r1 as F1
def P(n, k, f):
    return {"n": n, "t": "paint", "k": k, "f": f}
def R(n, k, a, **kw):
    d = {"n": n, "t": "reink", "k": k, "a": a, "resid": 7}
    d.update(kw)
    return d

LEGS = [
  R("LLout", "both", ["--box", "560", "1262", "660", "2250", "--pick", "600,1900", "--smooth", "80",
                      "--band", "full", "--band-width", "8.5", "--width-target", "3.7"] + SH, nofeature=True, noslope=True, sliver=6),
  R("LLin", "both", ["--box", "700", "1262", "820", "2250", "--pick", "750,1900", "--smooth", "80",
                     "--band", "full", "--band-width", "6", "--width-target", "2.9"] + LT, nofeature=True, noslope=True, sliver=6),
  R("RLin", "both", ["--box", "840", "1262", "945", "2250", "--pick", "903,1900", "--smooth", "80",
                     "--band", "full", "--band-width", "8.5", "--width-target", "3.7"] + SH, nofeature=True, noslope=True, sliver=6),
  R("RLout", "both", ["--box", "990", "1262", "1100", "2250", "--pick", "1053,1900", "--smooth", "80",
                      "--band", "full", "--band-width", "6", "--width-target", "2.9"] + LT, nofeature=True, noslope=True, sliver=6),
]
# bare torso flanks / hips: hair tip down into the thigh (overlaps the leg run so the weight flows on)
FLANKS = [
  R("Lflank", "bare", ["--box", "540", "850", "700", "1330", "--pick", "626,1000", "--smooth", "70",
                       "--band", "full", "--band-width", "8.5", "--width-target", "3.4"] + SH, nofeature=True, noslope=True, sliver=6),
  R("Rflank", "bare", ["--box", "960", "856", "1110", "1330", "--pick", "1033,1000", "--smooth", "70",
                       "--band", "full", "--band-width", "6", "--width-target", "2.8"] + LT, nofeature=True, noslope=True, sliver=6),
]
_CLOTH = {}
def cloth_mask(ctx, k):
    """r1: clothing in the clothed image (sleeves, gloves, shorts, flip-flops): where clothed v14 differs strongly from
    bare v14, filled and grown by 1 px. Bare: nothing."""
    if k != "clothed":
        return np.zeros(ctx.base[k].shape[:2], bool)
    if "m" not in _CLOTH:
        from scipy import ndimage as nd
        d = np.abs(ctx.base["bare"].astype(np.float32) - ctx.base["clothed"].astype(np.float32)).max(-1)
        m = nd.binary_closing(d > 60, iterations=2)
        m = nd.binary_fill_holes(m)
        lab, n = nd.label(m)
        sz = nd.sum(m, lab, np.arange(1, n + 1))
        keep = np.zeros(n + 1, bool); keep[1:] = sz >= 150
        m = nd.binary_dilation(keep[lab], iterations=1)
        # gloves (y > 1000): colour-based, so the old v14 band strip next to the cuff is not protected
        c = ctx.base["clothed"].astype(np.float32)
        R, G = c[..., 0], c[..., 1]
        L = c @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        g = np.zeros(m.shape, bool)
        for (x0, y0, x1, y1) in ((395, 1030, 535, 1240), (1125, 1030, 1275, 1240)):
            box = np.zeros(m.shape, bool); box[y0:y1, x0:x1] = True
            red = box & (R > 50) & (G < 0.5 * R)
            core = nd.binary_fill_holes(nd.binary_closing(red, iterations=2))
            ink = box & (L < 110) & nd.binary_dilation(core, iterations=4)
            g |= nd.binary_dilation(core | ink, iterations=1)
        m[1000:] = g[1000:]
        # shorts (y 880-1262): colour-based denim + its outline ink, so the old thigh-gap background under the
        # crotch (which differs from bare's skin) is not protected
        B = c[..., 2]
        box = np.zeros(m.shape, bool); box[880:1262, 560:1100] = True
        den = box & (B > R + 8) & (L < 160)
        core = nd.binary_fill_holes(nd.binary_closing(den, iterations=2))
        labd, nd_ = nd.label(core)
        szd = nd.sum(core, labd, np.arange(1, nd_ + 1))
        okd = np.zeros(nd_ + 1, bool); okd[1:] = szd >= 400
        core = okd[labd]
        ink = box & (L < 110) & nd.binary_dilation(core, iterations=3)
        sh = nd.binary_dilation(core | ink, iterations=1)
        rows = np.zeros(m.shape, bool); rows[880:1262] = True
        m = np.where(rows & box, sh, m) | (g & ~rows)
        # r1b: sleeves + cuffs, whole (white / lavender / red cloth, filled, with their outline ink): the lavender
        # shading band inside the sleeve outline is close to bare's rim band in colour and was not protected
        m |= sleeve_mask(ctx)
        _CLOTH["m"] = m
    return _CLOTH["m"]


_SLEEVE = {}


def sleeve_mask(ctx, cuff_only=False):
    """Clothed v14 sleeves (and their red cuffs): cloth colours inside the sleeve boxes, filled, + outline ink <= 3 px."""
    key = "cuff" if cuff_only else "all"
    if key not in _SLEEVE:
        from scipy import ndimage as nd
        c = ctx.base["clothed"].astype(np.float32)
        R, G, B = c[..., 0], c[..., 1], c[..., 2]
        L = c @ np.array([0.299, 0.587, 0.114], np.float32)
        out = np.zeros(L.shape, bool)
        for (x0, y0, x1, y1) in ((572, 428, 708, 622), (992, 432, 1092, 612)):
            box = np.zeros(L.shape, bool); box[y0:y1, x0:x1] = True
            red = box & (R > 90) & (G < 0.55 * R) & (B < 0.6 * R)
            if cuff_only:
                cl = red
            else:
                white = box & (L > 200) & (np.abs(R - B) < 18) & (np.abs(R - G) < 18)
                lav = box & (B >= R - 4) & (B > G + 4) & (L > 140) & (L <= 215)
                # nothing below the cuff is sleeve (the arm's light band there is skin-side)
                redc = nd.binary_opening(red, iterations=1)
                ys = np.arange(L.shape[0])[:, None]
                has = redc.any(0)
                ylow = np.where(has, (redc * ys).max(0), 0)
                below = has[None, :] & (ys > ylow[None, :] - 2)
                cl = red | ((white | lav) & ~below)
            core = nd.binary_fill_holes(nd.binary_closing(cl, iterations=2))
            lab, n = nd.label(core)
            sz = nd.sum(core, lab, np.arange(1, n + 1))
            ok = np.zeros(n + 1, bool); ok[1:] = sz >= 300
            core = ok[lab]
            ink = box & (L < 110) & nd.binary_dilation(core, iterations=3)
            out |= nd.binary_dilation(core | ink, iterations=1)
        _SLEEVE[key] = out
    return _SLEEVE[key]


def internal_lines(ctx, k, box, dmin=3.0, lmax=45):
    """v14 dark pixels that are internal lines (farther than dmin px from the background), in box."""
    v = ctx.base[k].astype(np.float32)
    L = v @ np.array([0.299, 0.587, 0.114], np.float32)
    bg = (np.abs(v - 202).max(-1) < 6)
    d = _ndi.distance_transform_edt(~bg)
    m = np.zeros(L.shape, bool)
    x0, y0, x1, y1 = box
    m[y0:y1, x0:x1] = True
    core = m & (L < lmax) & (d > dmin)
    aa = _ndi.binary_dilation(core, iterations=1) & m & (L < 150) & (d > dmin)
    return core | aa
def interior(ctx, k, box, dmin=3.6):
    """v14 pixels deeper than dmin px inside the silhouette (plus internal line cores), in box."""
    v = ctx.base[k].astype(np.float32)
    bg = (np.abs(v - 202).max(-1) < 6)
    d = _ndi.distance_transform_edt(~bg)
    m = np.zeros(bg.shape, bool)
    x0, y0, x1, y1 = box
    m[y0:y1, x0:x1] = True
    return (m & (d > dmin)) | internal_lines(ctx, k, box)
def cuff_mask(ctx, k):
    if k != "clothed":
        return np.zeros(ctx.base[k].shape[:2], bool)
    return sleeve_mask(ctx, cuff_only=True)
# arms: rendered in BOTH images (r1); in clothed the sleeves and gloves are protected, so the bare curve runs on
# right up to the sleeve cuff and the glove cuff with no seam
ARMS = [
  R("LarmOut", "both", ["--box", "425", "443", "700", "1100", "--pick", "543,800", "--smooth", "70",
                        "--band", "full", "--band-width", "8.5", "--width-target", "3.2"] + SH, pmask_f=cloth_mask),
  R("LarmIn", "both", ["--box", "480", "700", "660", "1100", "--pick", "604,880", "--smooth", "70",
                       "--band", "auto", "--band-width", "6", "--width-target", "2.7"] + LT, pmask_f=cloth_mask,
     band_meas=(6, 0.0, 10, 160), sliver=5),
  R("RarmOut", "both", ["--box", "1000", "440", "1235", "1100", "--pick", "1120,800", "--smooth", "70",
                        "--band", "full", "--band-width", "6", "--width-target", "2.8"] + LT, pmask_f=cloth_mask),
  R("RarmIn", "both", ["--box", "1035", "806", "1180", "1100", "--pick", "1057,880", "--smooth", "70",
                       "--band", "auto", "--band-width", "8.5", "--width-target", "3.1"] + SH, pmask_f=cloth_mask,
     band_meas=(6, 0.0, 10, 160), sliver=5),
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
    wscale_side=(700, 1.06, 0.86), band_taper_y=(2282, 2318), nofeature=True, noslope=True, sliver=6),
  R("footR", "bare", ["--box", "890", "2224", "1064", "2416", "--pick", "968,2406", "--smooth", "30", "--band", "auto",
                      "--band-width", "8", "--width-target", "3.45"] + SH, target=RF, band_side=(968, 8.5, 6.0),
    wscale_side=(985, 1.06, 0.86), band_taper_y=(2282, 2318), nofeature=True, noslope=True, sliver=6),
  P("medial", "bare", F.medial_redo),
  P("lateralSeam", "bare", F.lateral_seam),
  P("achilles", "both", F.achilles_soften),
]
JUNC = [
  P("shL", "bare", F.shoulder_L),
  P("shR", "bare", F.shoulder_R),
  P("shDots", "bare", F1.shoulder_dots),
]
# r1: the thigh gap becomes a narrow teardrop under the crotch (P4; inner thighs curve in toward the closure, the gap
# opens lower down, 05b4bed0 middle panel); one curve from the left inner thigh round the apex to the right inner
# thigh, rendered in both images (shorts protected in clothed); bands tapered in width to nothing toward the apex,
# lit band on the left leg's inner side, shadow band on the right leg's inner side (as the leg re-inks).
TEAR = [(807.6, 1323.2), (808.6, 1313.3), (809.6, 1303.3), (810.6, 1293.0), (811.8, 1283.0), (813.4, 1273.0),
        (815.4, 1263.0), (817.8, 1254.0), (820.3, 1246.0), (822.8, 1239.5), (825.0, 1235.0), (826.9, 1232.4),
        (829.0, 1231.2), (831.1, 1232.4), (833.0, 1235.0), (835.2, 1239.5), (837.7, 1246.0), (840.2, 1254.0),
        (842.6, 1263.0), (844.4, 1273.0), (845.6, 1283.0), (846.4, 1293.0), (846.8, 1303.3), (847.0, 1313.3),
        (847.4, 1323.2)]
CROTCH = [
  R("gapTop", "both", ["--box", "796", "1222", "862", "1300", "--pick", "829,1260", "--smooth", "20", "--band", "full",
                       "--band-width", "8", "--width-target", "3.3"], target=TEAR, target_smooth=1.0,
    band_side=(829, 6.0, 8.5), band_col_side=(829, (197, 206, 217), (176, 185, 198)), band_taper_y=(1292, 1246),
    wscale_side=(829, 0.88, 1.12), nofeature=True, noslope=True, sliver=6, pmask_f=cloth_mask,
    nokeep=[(790, 1215, 866, 1330)]),
  P("closure", "bare", F1.crotch_closure),
  P("foldJoins", "bare", F1.fold_joins),
  P("crotchCopy", "clothed", F1.crotch_copy),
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
  # r1: the right hand's finger crevice (index finger's lower edge, cut by the finger re-ink) is v14's
  P("RhCrevice", "bare", F1.restore_boxes([(1199, 1268, 1210, 1272)])),
  P("LhInner", "bare", F1.lh_inner_stroke),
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
def _arm_copy(ctx):
    """r1b: below the sleeve cuffs and above the glove cuffs the arms (and the torso sides beside them) are skin in
    both images: clothed takes bare's pixels there (one silhouette, one band), the clothing itself excluded."""
    m = np.zeros(ctx.base["bare"].shape[:2], bool)
    for (x0, y0, x1, y1) in ((400, 570, 705, 900), (985, 570, 1265, 900)):
        m[y0:y1, x0:x1] = True
    excl = sleeve_mask(ctx).copy()
    cm = cloth_mask(ctx, "clothed").copy(); cm[:880] = False
    excl |= cm
    # forearms down into the glove cuffs: everything but the cuff itself (red + the cuff's own outline, i.e. v14
    # dark pixels within 3 px of the red where bare has no line of its own)
    fm = np.zeros_like(m)
    for (x0, y0, x1, y1) in ((400, 900, 575, 1120), (1085, 900, 1265, 1120)):
        fm[y0:y1, x0:x1] = True
    v = ctx.base["clothed"].astype(np.float32)
    red = (v[..., 1] < 0.5 * v[..., 0]) & (v[..., 2] < 0.6 * v[..., 0]) & (v[..., 0] > 35) & fm
    red = _ndi.binary_fill_holes(_ndi.binary_closing(red, iterations=2)) & fm
    Lc = v @ np.array([0.299, 0.587, 0.114], np.float32)
    Lb = ctx.img["bare"].astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
    near = _ndi.binary_dilation(red, iterations=3)
    cuff = red | (near & (Lc < 120) & (Lb >= 120))
    bgb = np.abs(ctx.img["bare"].astype(np.float32) - 202).max(-1) < 6
    bgc = np.abs(v - 202).max(-1) < 6
    keep_fm = fm & ~cuff & ~(bgb & ~bgc)
    m = (m & ~excl) | keep_fm
    return m & (ctx.img["bare"] != ctx.img["clothed"]).any(-1)
COPY = [{"n": "copyShared", "t": "copy", "k": "clothed", "src": "bare", "box": [0, 0, 1664, 2496], "mask_f": _shared},
        {"n": "armCopy", "t": "copy", "k": "clothed", "src": "bare", "box": [0, 0, 1664, 2496], "mask_f": _arm_copy},
        P("cuffAA", "clothed", F1.cuff_aa)]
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
  # r1b: the left sleeve is v14's (its re-ink + restore left specks, a kink and a blotched lavender band; v14's
  # sleeve outline is clean)
  # R("LsleeveC", "clothed", ["--box", "588", "441", "704", "578", "--pick", "610,520", "--smooth", "60", "--band", "off",
  #                           "--width-target", "3.3"], resid=0, pmask_f=cuff_mask),
  # P("LsleeveRestore", "clothed", F.sleeve_L_restore),
  R("RsleeveC", "clothed", ["--box", "1000", "446", "1086", "566", "--pick", "1065,520", "--smooth", "60", "--band", "on",
                            "--band-width", "3.5", "--band-color", "250,249,250", "--width-target", "3.0"], resid=0,
    pmask_f=cuff_mask),
  # r1 (arms now rendered in clothed too) R("LarmCuffC", "clothed", ["--box", "588", "600", "640", "668", "--pick", "600,630", "--smooth", "60", "--band", "full",
#                            "--band-width", "8.5", "--width-target", "3.2"] + SH),
  # r1 R("RarmCuffC", "clothed", ["--box", "1056", "598", "1100", "680", "--pick", "1075,640", "--smooth", "60", "--band", "full",
#                            "--band-width", "6", "--width-target", "2.8"] + LT),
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
  # r1: start at the waistband (skin above is bare's line, copied); band off (the side highlight is denim
  # shading, not a rim band) and the belt-end notch kept as two real corners
  # (internal seams that run into the outline: waistband top, belt bottom, cap edges stay v14 beyond the line)
  # r1: only the line is redrawn; the denim side highlight, belt caps and seams inside stay v14 (interior protected)
  R("LshortsC", "clothed", ["--box", "585", "964", "690", "1062", "--pick", "620,1010", "--smooth", "40", "--band", "off",
                            "--width-target", "3.2", "--corner", "640.3,972.8", "--corner", "628.4,983.8"], resid=0,
    pmask_f=lambda ctx, k: interior(ctx, k, (585, 940, 690, 1062))),
  R("RshortsC", "clothed", ["--box", "970", "960", "1078", "1050", "--pick", "1035,1010", "--smooth", "40", "--band", "off",
                            "--width-target", "2.9"], resid=0,
    pmask_f=lambda ctx, k: interior(ctx, k, (970, 940, 1078, 1050))),
  R("LthighC", "clothed", ["--box", "575", "1080", "625", "1170", "--pick", "590,1120", "--smooth", "50", "--band", "full",
                           "--band-width", "8.5", "--width-target", "3.5"] + SH),
  R("RthighC", "clothed", ["--box", "1040", "1084", "1095", "1170", "--pick", "1070,1120", "--smooth", "50", "--band", "full",
                           "--band-width", "6", "--width-target", "2.9"] + LT),
  # waistband top edge (skin above, denim below)
  R("waistC", "clothed", ["--box", "676", "940", "1006", "976", "--pick", "840,962", "--smooth", "60", "--band", "off",
                          "--width-target", "2.8"], outdir="0,-1", resid=0, pbox=[(842, 940, 860, 976)]),
  # crotch / thigh gap
  # r1 (gapTop renders both) R("gapTopC", "clothed", ["--box", "796", "1222", "862", "1300", "--pick", "829,1236", "--smooth", "24", "--band", "auto",
#                          "--band-width", "7", "--width-target", "3.2"] + SH, band_side=(829, 8.5, 6.0)),
]
HAIR = [
  R("hairR", "both", ["--box", "846", "76", "975", "434", "--pick", "950,250", "--smooth", "60", "--band", "on",
                      "--band-width", "5", "--width-target", "3.0"], resid=0, band_meas=(6, 1.5, 13)),
  R("hairTL", "both", ["--box", "698", "76", "828", "180", "--pick", "740,120", "--smooth", "60", "--band", "on",
                       "--band-width", "5", "--width-target", "3.0"], resid=0, band_meas=(6, 1.5, 13)),
  R("hairArmR", "bare", ["--box", "990", "606", "1022", "712", "--pick", "1005,650", "--smooth", "60", "--band", "off",
                         "--width-target", "2.8"], outdir="1,0", resid=0),
  R("hairR2", "both", ["--box", "940", "330", "986", "434", "--pick", "968,400", "--smooth", "60", "--band", "on",
                       "--band-width", "5", "--width-target", "3.0"], resid=0),
  {"n": "hairArmRcopy", "t": "copy", "k": "clothed", "src": "bare", "box": [975, 603, 1035, 730], "mask_f": _eq_chg},
  P("ahogeJoin", "both", F1.ahoge_join),
  P("lockSingle", "both", F1.lock_single_line),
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
  P("lobeL1", "both", F1.two_tone((606, 2344, 640, 2384), lthr=165.0, sig_shape=1.4, sig_aa=0.45, sig_col=2.0, keep_frk=False)),
  P("lobeR1", "both", F1.two_tone((904, 2350, 930, 2392), lthr=165.0, sig_shape=1.4, sig_aa=0.45, sig_col=2.0, keep_frk=False)),
  P("ankleCopy", "clothed", F1.ankle_copy),
  P("strapSideR", "clothed", F1.strap_side_skin("921,2316;946,2316;946,2384;921,2384", (880, 2224, 1075, 2400))),
  P("strapEdgeL", "clothed", F1.edge_patch([(743.3, 2338.0), (745.4, 2341.5), (747.2, 2344.5), (748.8, 2347.5),
                                             (749.6, 2350.0), (750.2, 2353.0), (750.8, 2356.0)])),
  P("strapPockets", "clothed", F1.pocket_clean([(596, 2300, 770, 2400), (884, 2300, 1068, 2400)])),
  P("flankTooth", "both", F1.flank_tan_tooth),
  P("gloveStreak", "clothed", F1.streak_smooth(1190, 1226, 426, 0.2)),
  P("flapHoles", "clothed", F1.ink_holes([(596, 1044, 612, 1062)])),
  P("crumbsL", "clothed", F1.two_tone((588, 1064, 614, 1100))),
  P("shHiL", "clothed", F1.dir_smooth("640,455;700,441;700,451;640,466", (1.0, -0.24))),
  P("capL", "clothed", F1.light_fit((622, 972, 646, 1010), (634, 992), lmin=118.0)),
  P("capDots", "clothed", lambda ctx, k: F1.dot_clean(ctx.img[k], F1.pb.pmask(ctx.img[k].shape, "1018,994;1040,994;1040,1012;1018,1012"), thr=8.0, size=5)),
  P("capR", "clothed", F1.light_fit((1008, 966, 1040, 1002), (1022, 984), lmin=130.0)),
  P("sideEdgeL", "clothed", F1.side_edge_L),
  P("elbowDisc", "both", F1.soft_edges((1074, 832, 1122, 872), sigma=1.0)),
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
