"""reg.py <gen.png> <template.png> <layer_rgba.png> <out.png> : global affine registration (ECC) of a generation to the template,
excluding garment pixels. Writes out.png at template size plus out.json with the matrix."""
import sys, json, numpy as np, cv2
from PIL import Image
g = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)
t = np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype(np.float32)
lay = np.asarray(Image.open(sys.argv[3]))[..., 3] > 0
H, W = t.shape[:2]
s = W / g.shape[1]
g0 = cv2.resize(g, (W, int(round(g.shape[0] * s))), interpolation=cv2.INTER_AREA)
# pad/crop to H
gp = np.full((H, W, 3), 201, np.float32); hh = min(H, g0.shape[0]); gp[:hh] = g0[:hh]
def gray(a): return cv2.GaussianBlur(cv2.cvtColor(a, cv2.COLOR_RGB2GRAY), (0, 0), 1.5)
mask = (~cv2.dilate(lay.astype(np.uint8), np.ones((41, 41), np.uint8)).astype(bool)).astype(np.uint8)
fg = (np.abs(t - 201).sum(2) > 25).astype(np.uint8)
mask = (mask & cv2.dilate(fg, np.ones((31, 31), np.uint8))).astype(np.uint8)
warp = np.eye(2, 3, dtype=np.float32)
best = None
for lev in [0.25, 0.5, 1.0]:
    tt = cv2.resize(gray(t), None, fx=lev, fy=lev); gg = cv2.resize(gray(gp), None, fx=lev, fy=lev)
    mm = cv2.resize(mask, (tt.shape[1], tt.shape[0]), interpolation=cv2.INTER_NEAREST)
    w = warp.copy(); w[:, 2] *= lev
    try:
        cc, w = cv2.findTransformECC(tt, gg, w, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-6), mm, 5)
    except cv2.error as e:
        print('ecc fail', lev, e); continue
    w[:, 2] /= lev; warp = w; best = cc
out = cv2.warpAffine(gp, warp, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(sys.argv[4])
d = np.abs(out - t).mean(2); m = mask.astype(bool)
print('cc', best, 'warp', warp.tolist(), 'meandiff outside garments', d[m].mean())
json.dump({'scale': s, 'warp': warp.tolist(), 'cc': best}, open(sys.argv[4][:-4] + '.json', 'w'))
