#!/usr/bin/env python3
"""Generate the back-view definition strokes JSON (bare + clothed) and helper clip masks.

All coordinates are v14 back pixels (1664x2496). Writes:
  ../bare_strokes.json, ../clothed_strokes.json
  masks/above_fold_{bare,clothed}.png  (skin above the gluteal-fold ink centre)
"""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image

T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
sys.path.insert(0, T + '/fix16/defs/tools')
import deflib as dl  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
MASKS = os.path.join(HERE, 'masks')
os.makedirs(MASKS, exist_ok=True)

P = dict(json.load(open(os.path.join(HERE, 'params.json')))) if os.path.exists(os.path.join(HERE, 'params.json')) else {}


def p(k, d):
    return P.get(k, d)


LINE_INK = [118, 72, 52]     # secondary-line brown, dE76 6.9 to the v14 crease ink (gate G)


def fold_curve(L):
    """Gluteal fold ink centre y per x (darkest pixel, y 1222-1258), x 655-1000."""
    ys = {}
    for x in range(640, 1016):
        col = L[1218:1260, x]
        if col.min() < 60:
            ys[x] = 1218 + int(np.argmin(col))
    return ys


def above_fold_mask(base, fm, kind):
    """Skin above the gluteal-fold ink centre. Beyond the detected ink tips the fold curve is
    extrapolated (quadratic fit per side), so a shade never ends in a vertical cut."""
    L = dl.luma(base.astype(float))
    fy = fold_curve(L)
    H, W = L.shape
    m = np.zeros((H, W), bool)
    yy = {}
    for side, (a, b) in (('L', (640, 812)), ('R', (853, 1016))):
        xs = np.array([x for x in fy if a <= x < b and fy[x] > 1226], float)
        ys = np.array([fy[int(x)] for x in xs], float)
        cf = np.polyfit(xs, ys, 2)
        for x in range(a, b):
            if x in fy and xs.min() + 3 <= x <= xs.max() - 3:
                yy[x] = fy[x]
            else:
                yy[x] = int(round(np.polyval(cf, x)))
    for x in range(812, 853):
        if x in fy:
            yy[x] = fy[x]
    for x, y in yy.items():
        m[1150:y, x] = True     # stop at the ink centre (the ink hides the cut)
    m &= fm['skin']
    path = os.path.join(MASKS, f'above_fold_{kind}.png')
    dl.save_mask(path, m)
    return path, fy


def hair_cast_polygons(base, fm, dx=-3, dy=14):
    """Polygon(s) = hair tips region (lower back) unioned with itself shifted down-left.
    The skin clip removes the hair part, so the shadow is full strength at the hair edge."""
    H, W = fm['skin'].shape
    x0, x1, y0, y1 = 694, 968, 846, 934
    sub_skin = fm['skin'][y0:y1, x0:x1]
    sub_bg = fm['bg'][y0:y1, x0:x1]
    hair = (~sub_skin) & (~sub_bg)
    # keep only the hair hanging from the top of the box (connected to row 0)
    lab, n = __import__('scipy.ndimage', fromlist=['label']).label(hair)
    top = set(np.unique(lab[0])) - {0}
    hair = np.isin(lab, list(top))
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    sh = cv2.warpAffine(hair.astype(np.uint8), M, (x1 - x0, y1 - y0), flags=cv2.INTER_NEAREST) > 0
    u = (hair | sh).astype(np.uint8)
    u[:2] = 1
    u = cv2.morphologyEx(u, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    cs, _ = cv2.findContours(u, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    polys = []
    for c in cs:
        if cv2.contourArea(c) < 60:
            continue
        c = cv2.approxPolyDP(c, 0.8, True)
        polys.append([[float(q[0][0] + x0), float(q[0][1] + y0)] for q in c])
    return polys


def items_common(kind, fold_clip, hair_polys):
    it = []
    # ---- lower back -------------------------------------------------------
    for i, poly in enumerate(hair_polys):
        it.append(dict(type='shade', name=f'lumbar_hair_cast_{i}', polygon=poly,
                       strength=p('hair_s', 0.16), feather=p('hair_f', 7)))
    # spine line (family B), bare to y 942, clothed to y 938
    yend = 942 if kind == 'bare' else 938
    pts = [[832.0, 895.0], [832.0, 905.0], [831.8, 915.0], [831.5, 925.0], [831.2, 934.0], [831.0, yend]]
    it.append(dict(type='line', name='spine', curve='spline', points=pts, color=LINE_INK,
                   widths=p('spine_w', [0.25, 0.9, 1.4, 1.55, 1.5, 1.3, 1.0, 0.65, 0.35, 0.12])))
    # sacral V strokes (soft shading strokes); bare: tails onto the pale band toward the dimples
    vw = p('V_w', [0.3, 4.5, 7.0, 7.0, 6.0, 4.0, 2.0, 0.4])
    vs = p('V_s', 0.6)
    vf = p('V_f', 2.5)
    # straight converging diagonals (no hook); they fade out on the pale band above the dimples
    VL = [[755, 913], [765, 924], [774, 934], [780, 943], [784, 952]]
    VR = [[901, 913], [891, 924], [882, 934], [876, 943], [872, 952]]
    it.append(dict(type='shade', name='sacral_V_L', curve='spline', points=VL, widths=vw, strength=vs, feather=vf))
    it.append(dict(type='shade', name='sacral_V_R', curve='spline', points=VR, widths=vw, strength=vs, feather=vf))
    if kind == 'bare':
        # soft spine groove on the pale skin
        it.append(dict(type='shade', name='spine_groove_soft', curve='spline',
                       points=[[831.2, 936], [830.8, 950], [830.5, 965], [830.2, 978], [830, 988]],
                       width=p('groove_w', [0.5, 6.0, 0.5]), strength=p('groove_s', 0.10), feather=p('groove_f', 5)))
        # sacral diamond, lower half (dimples -> top of the cleft), darkest near the cleft top
        dw = p('dia_w', [2.0, 5.0, 8.0, 11.0, 13.0, 12.0, 6.0])
        ds = p('dia_s', 0.17)
        df = p('dia_f', 9)
        it.append(dict(type='shade', name='sacral_diamond_L', curve='spline',
                       points=[[781, 976], [791, 986], [800, 995], [810, 1002], [818, 1008], [825, 1014], [828, 1018]],
                       widths=dw, strength=ds, feather=df))
        it.append(dict(type='shade', name='sacral_diamond_R', curve='spline',
                       points=[[879, 976], [870, 986], [862, 995], [852, 1002], [844, 1008], [837, 1014], [833, 1018]],
                       widths=dw, strength=ds, feather=df))
        # inner contour + form shading of each cheek (wide soft + narrow deeper core at the cleft)
        # inner edges follow the real cleft ink path (x 827 at y 1034, 833.5 at y 1082-1140, 828 at y 1200,
        # then the Y split); the right cheek's inner side faces away from the light, so its band is wider
        IL = [[829, 1044], [831, 1056], [833, 1068], [834.5, 1082], [834.5, 1140], [833.5, 1158], [832, 1178], [829, 1198],
              [824, 1210], [819, 1218], [813, 1226], [806, 1231], [792, 1230], [774, 1225], [786, 1203], [798, 1172],
              [808, 1138], [815, 1105], [822, 1075], [827, 1050]]
        IR = [[827, 1044], [829, 1056], [831, 1068], [832.5, 1082], [832.5, 1140], [831.5, 1158], [830, 1178], [827, 1198],
              [832, 1210], [837, 1218], [843, 1226], [850, 1232], [866, 1232], [890, 1228], [905, 1220], [890, 1198],
              [875, 1165], [863, 1130], [852, 1095], [842, 1065], [832, 1046]]
        it.append(dict(type='shade', name='inner_contour_L', polygon=IL, strength=p('innerL_s', 0.22), feather=p('inner_f', 12)))
        it.append(dict(type='shade', name='inner_contour_R', polygon=IR, strength=p('innerR_s', 0.30), feather=p('inner_f', 12)))
        it.append(dict(type='shade', name='cleft_core_L', curve='spline',
                       points=[[830, 1052], [832, 1080], [831, 1130], [829, 1170], [825, 1198], [816, 1214], [806, 1224]],
                       widths=p('coreL_w', [1, 4, 6, 8, 11, 14, 8]), strength=p('coreL_s', 0.20), feather=p('core_f', 6)))
        it.append(dict(type='shade', name='cleft_core_R', curve='spline',
                       points=[[836, 1052], [837, 1080], [837, 1130], [836, 1160], [836, 1185], [840, 1205], [850, 1220], [860, 1228]],
                       widths=p('coreR_w', [1, 5, 8, 11, 14, 16, 16, 9]), strength=p('coreR_s', 0.22), feather=p('core_f', 6)))
        # small crotch closure: soft roundness, darker toward the bottom
        it.append(dict(type='shade', name='crotch_closure', polygon=[[822, 1214], [838, 1206], [854, 1214], [860, 1232], [818, 1232]],
                       strength=p('crotch_s', 0.22), feather=p('crotch_f', 4)))
    # fold core shadow (both images), clipped above the fold ink centre
    FL = [[806, 1231], [760, 1242], [700, 1243], [672, 1238], [694, 1208], [740, 1203], [785, 1208], [802, 1218]]
    FR = [[862, 1235], [900, 1244], [950, 1245], [990, 1237], [964, 1210], [920, 1202], [878, 1204], [864, 1216]]
    FLc = [[806, 1232], [780, 1240], [740, 1245], [700, 1244], [684, 1240], [704, 1224], [740, 1216], [778, 1218], [798, 1224]]
    FRc = [[862, 1236], [890, 1244], [940, 1246], [968, 1244], [986, 1240], [962, 1224], [940, 1215], [900, 1214], [872, 1220]]
    it.append(dict(type='shade', name='fold_shadow_L_soft', polygon=FL, strength=p('foldL_s', 0.22), feather=p('fold_f', 13), clip=fold_clip))
    it.append(dict(type='shade', name='fold_shadow_R_soft', polygon=FR, strength=p('foldR_s', 0.30), feather=p('fold_f', 13), clip=fold_clip))
    it.append(dict(type='shade', name='fold_shadow_L_core', polygon=FLc, strength=p('foldLc_s', 0.32), feather=p('foldc_f', 7), clip=fold_clip))
    it.append(dict(type='shade', name='fold_shadow_R_core', polygon=FRc, strength=p('foldRc_s', 0.42), feather=p('foldc_f', 7), clip=fold_clip))
    # ---- legs: inner calf (medial gastrocnemius lower border), short and light ------
    if p('calf', True):
        it.append(dict(type='line', name='calf_L_medial', curve='spline', color=LINE_INK,
                       points=[[737, 1962], [731, 1985], [723, 2004], [714, 2020]],
                       widths=p('calf_w', [0.12, 0.6, 1.05, 1.15, 0.95, 0.5, 0.12]), opacity=p('calf_o', 0.85)))
        it.append(dict(type='line', name='calf_R_medial', curve='spline', color=LINE_INK,
                       points=[[924, 1964], [929, 1985], [936, 2004], [944, 2020]],
                       widths=p('calf_w', [0.12, 0.6, 1.05, 1.15, 0.95, 0.5, 0.12]), opacity=p('calf_o', 0.85)))
    # ---- ankle bones (bare feet only: v14b's inner-ankle diagonal is faint) ----
    if kind == 'bare' and p('ankle', True):
        it.append(dict(type='shade', name='ankle_R_inner', curve='spline', points=[[1003, 2296], [997, 2310], [990, 2324]],
                       width=[0.5, 4.5, 0.5], strength=p('ank_s', 0.3), feather=2.5))
        it.append(dict(type='shade', name='ankle_L_inner', curve='spline', points=[[656, 2296], [661, 2310], [667, 2324]],
                       width=[0.5, 4.5, 0.5], strength=p('ank_s', 0.3), feather=2.5))
    return it


def main():
    for kind in ('bare', 'clothed'):
        base = dl.load_rgb(f'{T}/fix14/back/{kind}_v14.png')
        fm = dl.figure_masks(base)
        clip, fy = above_fold_mask(base, fm, kind)
        hp = hair_cast_polygons(base, fm)
        items = items_common(kind, clip, hp)
        data = dict(view=f'back_{kind}', note='DECISIONS O: restored back-view definition (fix16/defs/back). '
                    'Coordinates in v14 back pixels. Re-render on the v15 merged base with defline.py.',
                    items=items)
        with open(os.path.join(OUT, f'{kind}_strokes.json'), 'w') as f:
            json.dump(data, f, indent=1)
        print(kind, len(items), 'items; fold y range', min(fy.values()), max(fy.values()), '; hair polys', len(hp))


if __name__ == '__main__':
    main()
