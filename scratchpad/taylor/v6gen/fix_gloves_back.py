"""Back view gloves: bright red like the front, maroon only on the shade side.
python fix_gloves_back.py src dst"""
import sys, cv2, numpy as np
from PIL import Image
src, dst = sys.argv[1:3]
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
out = a.copy()
H, W = a.shape[:2]
R, G, B = a[..., 0], a[..., 1], a[..., 2]
glove = (G < 0.35 * R) & (R > 40)
LIT, SHADE, DEEP = np.array([186, 48, 44.]), np.array([118, 28, 44.]), np.array([62, 14, 22.])
yy, xx = np.mgrid[0:H, 0:W]

def remap(base_col, mask, lo=60, hi=108):
    t = np.clip((R - lo) / (hi - lo), 0, 1)[..., None]
    col = DEEP + (base_col - DEEP) * t
    out[mask] = col[mask]

# left glove (her left hand): maroon cluster (R<125) -> lit red on the outer side, shade maroon on the inner side
L = np.zeros((H, W), bool); L[1040:1270, 455:605] = True
split = 530 + (yy - 1080) * (-13 / 160)          # inner (body-side) edge of the lit area
soft = np.clip((split - xx) / 1.5 + 0.5, 0, 1)    # 1 = lit
mL = L & glove & (R < 125)
litc = DEEP + (LIT - DEEP) * np.clip((R - 60) / 48, 0, 1)[..., None]
shc = DEEP + (SHADE - DEEP) * np.clip((R - 60) / 48, 0, 1)[..., None]
mix = litc * soft[..., None] + shc * (1 - soft[..., None])
out[mL] = mix[mL]
# right glove: keep its lit half, match the maroon to the front's shade tone
Rg = np.zeros((H, W), bool); Rg[1040:1270, 1055:1215] = True
mR = Rg & glove & (R < 125)
out[mR] = shc[mR]
print('left px', int(mL.sum()), 'right px', int(mR.sum()))
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
