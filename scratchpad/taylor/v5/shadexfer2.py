"""Transfer cel-shadow shapes from the aligned user image onto P skin (median-cleaned, feathered).
python v5/shadexfer2.py P.png U_rs.png warp.npy dst y_top y_fade0 y_fade1 [x0 x1] [med] [strength]"""
import sys, numpy as np, cv2
from PIL import Image
Pp, Up, wp, dst = sys.argv[1:5]; yt, yf0, yf1 = map(int, sys.argv[5:8])
x0, x1 = (int(sys.argv[8]), int(sys.argv[9])) if len(sys.argv) > 9 else (0, 99999)
med = int(sys.argv[10]) if len(sys.argv) > 10 else 13; strength = float(sys.argv[11]) if len(sys.argv) > 11 else 1.0
P = np.asarray(Image.open(Pp).convert('RGB')).astype(np.float32)
U = np.asarray(Image.open(Up).convert('RGB')).astype(np.float32)
W = np.load(wp).astype(np.float32)
Uw = cv2.warpAffine(U, W, (P.shape[1], P.shape[0]), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
def sk(a):
    R, G, B = a[..., 0], a[..., 1], a[..., 2]; L = 0.3 * R + 0.59 * G + 0.11 * B
    return (R - B > 45) & (R > 115) & (L > 85) & (G / np.maximum(R, 1) < 0.76) & (G / np.maximum(R, 1) > 0.50), L
su, _ = sk(Uw); sp, _ = sk(P)
lit = np.array([220, 155, 127], np.float32)
f = np.clip(Uw / lit, 0.55, 1.0)
# where U is not skin (ink, drops' outlines, bg), fill factor from surroundings via normalized convolution
m = su.astype(np.float32)
num = cv2.GaussianBlur(f * m[..., None], (0, 0), 4); den = cv2.GaussianBlur(m, (0, 0), 4)[..., None]
ff = np.where(m[..., None] > 0, f, num / np.maximum(den, 1e-3))
ff = np.clip(ff, 0.55, 1.0)
f8 = (ff * 255).astype(np.uint8)
f8 = cv2.medianBlur(f8, med)
ff = f8.astype(np.float32) / 255
# row feather
H = P.shape[0]; ys = np.arange(H)[:, None]
wrow = np.clip((ys - yt) / 6.0, 0, 1) * np.clip((yf1 - ys) / max(yf1 - yf0, 1), 0, 1)
xs = np.arange(P.shape[1])[None, :]
wcol = ((xs >= x0) & (xs <= x1)).astype(np.float32)
w = (wrow * wcol * sp)[..., None] * strength
out = P * (1 + (ff - 1) * w)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
