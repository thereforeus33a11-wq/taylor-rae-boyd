"""Transfer the user image's denim tone (low-frequency) onto P's shorts, keeping P's seams.
python v5/denimxfer.py P.png U_rs.png dst x0 y0 x1 y1 [sigma]"""
import sys, numpy as np, cv2
from PIL import Image
Pp, Up, dst = sys.argv[1:4]; x0, y0, x1, y1 = map(int, sys.argv[4:8]); sig = float(sys.argv[8]) if len(sys.argv) > 8 else 6
P = np.asarray(Image.open(Pp).convert('RGB')).astype(np.float32)
U = np.asarray(Image.open(Up).convert('RGB')).astype(np.float32)
Pi = cv2.GaussianBlur((P.mean(-1) < 70).astype(np.float32), (0, 0), 2.5); Ui = cv2.GaussianBlur((U.mean(-1) < 70).astype(np.float32), (0, 0), 2.5)
s = 0.5; mask = np.zeros((int(P.shape[0] * s), int(P.shape[1] * s)), np.uint8); mask[int(y0 * s):int(y1 * s), int(x0 * s):int(x1 * s)] = 1
cc, W = cv2.findTransformECC(cv2.resize(Pi, None, fx=s, fy=s), cv2.resize(Ui, None, fx=s, fy=s), np.eye(2, 3, dtype=np.float32), cv2.MOTION_AFFINE,
                             (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 400, 1e-7), mask, 5)
W[:, 2] /= s; print('shorts cc', round(cc, 3), np.round(W, 4).tolist())
Uw = cv2.warpAffine(U, W, (P.shape[1], P.shape[0]), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
def dm(a):
    R, G, B = a[..., 0], a[..., 1], a[..., 2]; L = 0.3 * R + 0.59 * G + 0.11 * B; sat = a.max(-1) - a.min(-1)
    return (B > R + 15) & (sat > 30) & (L > 50) & (L < 185)
mp, mu = dm(P), dm(Uw)
roi = np.zeros(mp.shape, bool); roi[y0:y1, x0:x1] = True
mp &= roi; mu &= roi
def mblur(a, m):
    mf = m.astype(np.float32)
    return cv2.GaussianBlur(a * mf[..., None], (0, 0), sig) / np.maximum(cv2.GaussianBlur(mf, (0, 0), sig)[..., None], 1e-3)
bu, bp = mblur(Uw, mu), mblur(P, mp)
# where U has little denim nearby, fall back to global ratio
cov = cv2.GaussianBlur(mu.astype(np.float32), (0, 0), sig)[..., None]
glob = np.median(Uw[mu], 0) / np.median(P[mp], 0)
ratio = np.where(cov > 0.15, bu / np.maximum(bp, 1), glob)
ratio = np.clip(ratio, 0.4, 1.3)
# apply to denim and to the dark ink/AA pixels inside the shorts (keep lines dark: they scale too)
R, G, B = P[..., 0], P[..., 1], P[..., 2]; L = 0.3 * R + 0.59 * G + 0.11 * B
apply = (mp | ((B > R + 5) & (L <= 185) & roi)) 
out = P.copy(); out[apply] = P[apply] * ratio[apply]
print('global ratio', np.round(glob, 3), 'px', int(apply.sum()))
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
