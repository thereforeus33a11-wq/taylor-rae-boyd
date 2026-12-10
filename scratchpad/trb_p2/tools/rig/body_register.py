"""Register a Venice edit of a crop back onto the crop it was made from (ECC affine on the parts that should not
change), adapted from taylor/face/register2.py.

python3 body_register.py <sent_crop.png> <venice_out.png> <fly_region_fullsize.png> <crop_x0> <crop_y0> <aligned_out.png>

The fit ignores the edit region (dilated 30 px) and everything that is light (skin/background differ little, but
ignoring nothing else keeps it honest). Prints the warp and the mean error outside the region.
"""
import sys
import numpy as np, cv2
from PIL import Image

sent, ven, regp, cx, cy, outp = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
base = np.asarray(Image.open(sent).convert('RGB')).astype(np.float32)
H, W = base.shape[:2]
reg = np.asarray(Image.open(regp).convert('L'))[cy:cy + H, cx:cx + W] > 0
keep = ~(cv2.dilate(reg.astype(np.uint8), np.ones((61, 61), np.uint8)) > 0)
v = np.asarray(Image.open(ven).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32)
g = lambda a: cv2.GaussianBlur(cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32), (0, 0), 1.0)
warp = np.eye(2, 3, dtype=np.float32)
_, warp = cv2.findTransformECC(g(base), g(v), warp, cv2.MOTION_AFFINE,
                               (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-7), keep.astype(np.uint8), 5)
a = cv2.warpAffine(v, warp, (W, H), flags=cv2.INTER_CUBIC + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
err0 = float(np.abs(v - base)[keep].mean())
err = float(np.abs(a - base)[keep].mean())
Image.fromarray(np.clip(a + 0.5, 0, 255).astype(np.uint8)).save(outp)
print(f'warp {warp.round(4).tolist()}  keep_err before {err0:.2f} after {err:.2f}')
