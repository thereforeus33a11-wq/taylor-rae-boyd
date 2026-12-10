"""Transfer cel-shadow shapes from the aligned user image onto P skin.
python v5/shadexfer.py P.png U_rs.png warp.npy dst x0 y0 x1 y1 [minarea]"""
import sys, numpy as np, cv2
from PIL import Image
Pp, Up, wp, dst = sys.argv[1:5]; x0, y0, x1, y1 = map(int, sys.argv[5:9]); minarea = int(sys.argv[9]) if len(sys.argv) > 9 else 300
P = np.asarray(Image.open(Pp).convert('RGB')).astype(np.float32)
U = np.asarray(Image.open(Up).convert('RGB')).astype(np.float32)
W = np.load(wp).astype(np.float32)
Uw = cv2.warpAffine(U, W, (P.shape[1], P.shape[0]), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
def sk(a):
    R, G, B = a[..., 0], a[..., 1], a[..., 2]; L = 0.3 * R + 0.59 * G + 0.11 * B
    return (R - B > 45) & (R > 120) & (L > 90) & (G / np.maximum(R, 1) < 0.76) & (G / np.maximum(R, 1) > 0.52), L
su, Lu = sk(Uw); sp, Lp = sk(P)
lit = np.array([220, 155, 127], np.float32)
f = np.clip(Uw / lit, 0.55, 1.0)            # per-channel shadow factor
lf = 0.3 * f[..., 0] + 0.59 * f[..., 1] + 0.11 * f[..., 2]
sh = (su & sp & (lf < 0.94)).astype(np.uint8)
roi = np.zeros_like(sh); roi[y0:y1, x0:x1] = 1; sh &= roi
sh = cv2.morphologyEx(sh, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(sh, 8)
keep = np.zeros_like(sh)
for i in range(1, n):
    if st[i, 4] >= minarea: keep[lab == i] = 1
# soft mask: keep plus 1px antialias ring where P is skin
soft = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 0.8)
soft = np.maximum(soft, keep) * sp
# only modify P pixels that are near-flat lit skin (not band-aid, cuffs, slivers keep multiplicative anyway)
g = 1 + (f - 1) * soft[..., None]
# P's own lit colour is slightly different; apply as multiplicative factor
out = P * g
print('components', n - 1, 'kept px', int(keep.sum()))
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
Image.fromarray((keep * 255).astype(np.uint8)).save(dst + '.mask.png')
