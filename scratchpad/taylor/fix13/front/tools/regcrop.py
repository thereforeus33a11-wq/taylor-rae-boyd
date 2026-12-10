"""regcrop.py gen.png ref_crop_box(x0,y0,x1,y1) clothed.png exclude_layer.png out.png -> gen resized+ECC-affine registered into the crop box of clothed (full canvas size output, NaN outside -> clothed)"""
import sys, json, numpy as np, cv2
from PIL import Image
gp, box, cp, lp, op = sys.argv[1], list(map(int, sys.argv[2].split(','))), sys.argv[3], sys.argv[4], sys.argv[5]
x0, y0, x1, y1 = box
C = np.asarray(Image.open(cp).convert('RGB')).astype(np.float32)
crop = C[y0:y1, x0:x1]
G = np.asarray(Image.open(gp).convert('RGB')).astype(np.float32)
G = cv2.resize(G, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
lay = np.asarray(Image.open(lp))[..., 3][y0:y1, x0:x1] > 0
mask = (~cv2.dilate(lay.astype(np.uint8), np.ones((31, 31), np.uint8)).astype(bool)).astype(np.uint8)
def gray(a): return cv2.GaussianBlur(cv2.cvtColor(a, cv2.COLOR_RGB2GRAY), (0, 0), 1.2)
w = np.eye(2, 3, dtype=np.float32)
cc, w = cv2.findTransformECC(gray(crop), gray(G), w, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 400, 1e-7), mask, 5)
Ga = cv2.warpAffine(G, w, (x1 - x0, y1 - y0), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
out = C.copy(); out[y0:y1, x0:x1] = Ga
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(op)
d = np.abs(Ga - crop).mean(2)[mask.astype(bool)]
print('cc', cc, 'warp', np.round(w, 4).tolist(), 'diff', d.mean())
