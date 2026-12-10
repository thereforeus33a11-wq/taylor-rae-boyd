"""Route W: the breasts from the first-pass T0 edits (qwen / grok), carried through T0's align + per-row fit
(new_body/work/tools/fit_body.py -> work/fit_<src>.png, S frame) and T5's uniform below-neck scale (common.to_T),
then a controlled local scale about the bust centre, layered over final_E2_MB inside the tee with soft masks.

usage: build_W.py <src: qwen|grok> <scale> <out.png> [--dx DX] [--dy DY] [--tone]
All geometry below is given in the S frame (51489 / T0) and mapped to the T frame (final_E2_MB) with s2t.
"""
import sys, json, argparse
from common import *

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('scale', type=float); ap.add_argument('out')
ap.add_argument('--dx', type=float, default=0.0, help='extra x shift of the bust centre, S px')
ap.add_argument('--dy', type=float, default=0.0, help='extra y shift of the bust centre, S px')
ap.add_argument('--tone', action='store_true', help='match the layer fabric tone/contrast to the base tee')
a = ap.parse_args()

E = load(E2MB)
SRCFILE = {'qwen': 'work/T_fit_qwen.png', 'grok': 'work/T_fit_grok.png', 'venice': 'work/T_v1_grok.png'}[a.src]
SRC = load(CR + SRCFILE)
tee = np.load(CR + 'work/tee_mask.npy')
YY, XX = np.mgrid[0:HT, 0:WT].astype(np.float32)

# ---- breast region in the source (S frame), traced from its own outer contour lines (work/contour_<src>.png)
if a.src == 'qwen':
    cL = {650: 668, 680: 658, 700: 650, 720: 643, 740: 637, 760: 635, 780: 636, 800: 643, 815: 652, 830: 660}
    cR = {650: 992, 680: 1000, 700: 1007, 720: 1015, 740: 1018, 760: 1020, 780: 1019, 800: 1015, 815: 1004, 830: 998}
    centre = (827.5, 762.0)            # mid of the outer edges, fullest row
elif a.src == 'venice':   # Venice grok edit of the torso crop, aligned back by align_V.py (S frame values = t2s of T)
    cL = {650: 668, 671: 645, 680: 641, 688: 636, 696: 631, 704: 626, 712: 622.7, 720: 619.4, 729: 616.1, 737: 614.4, 745: 612.8,
          753: 612, 770: 612, 778: 612.8, 786: 614.4, 795: 617, 805: 622, 815: 627, 828: 634}
    cR = {650: 995, 671: 1016, 680: 1019.4, 688: 1024.3, 696: 1028.5, 704: 1032.6, 712: 1036.7, 720: 1039.2, 729: 1041.6, 737: 1043.3,
          745: 1044.9, 753: 1045.7, 770: 1045.7, 778: 1044.9, 786: 1043.3, 795: 1040.8, 803: 1038.3, 812: 1034, 820: 1030, 828: 1024}
    centre = (829.0, 761.5)
else:  # grok
    cL = {650: 657, 670: 656, 690: 649, 700: 644, 720: 638, 740: 634, 760: 636, 780: 640, 800: 647, 815: 656, 830: 664}
    cR = {650: 1005, 670: 1005, 690: 1010, 700: 1014, 720: 1020, 740: 1023, 760: 1022, 780: 1018, 800: 1009, 815: 1000, 830: 994}
    centre = (828.5, 755.0)            # measured on Wg100: fullest T 802 -> S 755
pad = 3.0   # include the dark contour line itself
# extend down inside the torso (the drape from the bust to above the hem) and up to below the neckline
polyS = [(690, 612), (970, 612)] + [(cR[y] + pad, y) for y in sorted(cR)] + [(985, 860), (975, 905), (690, 905), (680, 860)] + \
        [(cL[y] - pad, y) for y in sorted(cL, reverse=True)]
polyS = np.array(polyS, float)

# ---- local transform about the bust centre (S frame), then to T
s = a.scale
cS = np.array(centre)
tS = cS + np.array([a.dx, a.dy])
# forward map of the polygon
polyS2 = tS + s * (polyS - cS)
pT = np.stack(s2t(polyS2[:, 0], polyS2[:, 1]), 1)
# layer: backward map out(T) <- src(T): T->S, inverse local affine, S->T
xs_, ys_ = t2s(XX, YY)
sx = cS[0] + (xs_ - tS[0]) / s; sy = cS[1] + (ys_ - tS[1]) / s
bx, by = s2t(sx, sy)
layer = cv2.remap(SRC, bx.astype(np.float32), by.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

# ---- mask: polygon, sharp-ish at the outer contour (occlusion edge), soft at top and bottom (plain fabric)
M = np.zeros((HT, WT), np.uint8); cv2.fillPoly(M, [np.round(pT * 4).astype(np.int32)], 1, lineType=cv2.LINE_AA, shift=2)
M = M.astype(np.float32)
Ms = cv2.GaussianBlur(M, (0, 0), 2.0)
# vertical ramps: top (below the neckline) and bottom (above the hem) fade over ~40 T px
ytop = s2t(0, 612)[1]; ybot = s2t(0, 905)[1]
ramp = np.clip((YY - ytop) / 45.0, 0, 1) * np.clip((ybot - YY) / 45.0, 0, 1)
M = Ms * ramp
# never outside the tee interior (keeps the sticker outline, the arms and the skin below the hem byte-exact)
teeI = cv2.GaussianBlur(ndi.binary_erosion(tee, iterations=3).astype(np.float32), (0, 0), 1.0)
M = np.minimum(M, teeI)
# the layer must bring only fabric: no skin, sticker outline or background from the source beside the bust
lg = layer.mean(2); lsat = layer.max(2) - layer.min(2)
notfab = (lg > 75) | ((layer[..., 0] - layer[..., 2]) > 25)
notfab = ndi.binary_dilation(notfab, iterations=2)
M = M * (1 - cv2.GaussianBlur(notfab.astype(np.float32), (0, 0), 1.0))

if a.tone:
    # match mean and contrast of the layer to the base inside the chest (fabric only, dark pixels)
    sel = (M > 0.5) & (E.mean(2) < 80) & (layer.mean(2) < 80)
    for c in range(3):
        mb, sb = E[..., c][sel].mean(), E[..., c][sel].std()
        ml, sl = layer[..., c][sel].mean(), layer[..., c][sel].std()
        k = min(1.0, sb / max(sl, 1e-3)) if a.src == 'grok' else 1.0
        layer[..., c] = (layer[..., c] - ml) * k + mb

out = E * (1 - M[..., None]) + layer * M[..., None]
out8 = np.clip(np.round(out), 0, 255).astype(np.uint8)
# byte-exact outside the mask
out8[M <= 0] = np.asarray(Image.open(E2MB).convert('RGB'))[M <= 0]
Image.fromarray(out8).save(a.out)
np.save(a.out.replace('.png', '_mask.npy'), M)
Image.fromarray(np.clip(np.round(layer), 0, 255).astype(np.uint8)).save(a.out.replace('.png', '_layer.png'))
cT = s2t(*tS)
info = dict(src=a.src, scale=s, centre_S=list(cS), target_centre_S=list(tS), centre_T=[float(cT[0]), float(cT[1])],
            src_edges_S=dict(L=min(cL.values()), R=max(cR.values())),
            new_edges_S=dict(L=float(tS[0] + s * (min(cL.values()) - cS[0])), R=float(tS[0] + s * (max(cR.values()) - cS[0]))),
            tone=a.tone)
json.dump(info, open(a.out.replace('.png', '_info.json'), 'w'), indent=1)
print(json.dumps(info))
