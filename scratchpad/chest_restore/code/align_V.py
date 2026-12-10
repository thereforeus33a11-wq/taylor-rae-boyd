"""Align a Venice torso-crop edit back onto final_E2_MB (T frame) by ECC affine, fitted only on what must not change
(arms, cuffs, choker, belly, belt), then resample it into the full T canvas. usage: align_V.py edit.png out_T.png"""
import sys, json
from common import *
CROP = (430, 470, 1470, 1250)
E = load(E2MB)
x0, y0, x1, y1 = CROP
ref = E[y0:y1, x0:x1]
mov = load(sys.argv[1])
sc = mov.shape[1] / ref.shape[1]
tee = np.load(CR + 'work/tee_mask.npy')[y0:y1, x0:x1]
# fit mask: figure pixels outside a generously dilated tee, plus background near the figure
fig = fig_mask_T(E)[y0:y1, x0:x1]
fitm = (ndi.binary_dilation(fig, iterations=25) & ~ndi.binary_dilation(tee, iterations=30)).astype(np.uint8)
def gray(a, s):
    g = cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
    if s != 1: g = cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    return cv2.GaussianBlur(g, (5, 5), 0).astype(np.float32) / 255
# work at ref scale: downsample mov to ref size first
movr = cv2.resize(mov, (ref.shape[1], ref.shape[0]), interpolation=cv2.INTER_AREA)
r = gray(ref, 1); m = gray(movr, 1)
Wm = np.eye(2, 3, dtype=np.float32)
crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 500, 1e-7)
cc, Wm = cv2.findTransformECC(r, m, Wm, cv2.MOTION_AFFINE, crit, fitm, 5)
print('ecc', cc, Wm.round(5).tolist())
# compose: T canvas pixel (X,Y) -> crop ref coords (X-x0, Y-y0) -> movr coords via Wm -> mov coords * sc
YY, XX = np.mgrid[0:HT, 0:WT].astype(np.float32)
u = XX - x0; v = YY - y0
mx = (Wm[0, 0] * u + Wm[0, 1] * v + Wm[0, 2]) * sc
my = (Wm[1, 0] * u + Wm[1, 1] * v + Wm[1, 2]) * sc
outT = cv2.remap(mov, mx, my, cv2.INTER_AREA if sc > 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
# INTER_AREA is not supported by remap; use a pre-blurred cubic instead for downsampling
if sc > 1:
    movb = cv2.GaussianBlur(mov, (0, 0), 0.5 * sc)
    outT = cv2.remap(movb, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
save(outT, sys.argv[2])
# residual check outside the tee
res = np.abs(outT[y0:y1, x0:x1] - ref).mean(2)
print('mean abs diff on fit region', float(res[fitm > 0].mean()))
json.dump(dict(ecc=float(cc), warp=Wm.tolist(), scale=sc, crop=CROP), open(sys.argv[2].replace('.png', '_align.json'), 'w'))
