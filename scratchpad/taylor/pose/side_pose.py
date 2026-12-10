"""Side view: proportion warp + arm re-pose.
python side_pose.py S.png N.png armF.png cfg.json out.png [debug_prefix]
cfg: top, sole (figure rows), prof [[fy,d],...] (d = fraction of height the body moves UP at that height),
     P [x,y] shoulder pivot, C [x,y] cuff-top centre (source), yT target cuff-top row, cut [[x,y]...], L ramp px
"""
import sys, json
import numpy as np, cv2
from PIL import Image
Sp, Np, Ap, cfgp, outp = sys.argv[1:6]
dbg = sys.argv[6] if len(sys.argv) > 6 else None
cfg = json.load(open(cfgp))
S = np.asarray(Image.open(Sp).convert('RGB')).astype(np.float32)
N = np.asarray(Image.open(Np).convert('RGB')).astype(np.float32)
arm = np.asarray(Image.open(Ap)) > 127
H, W = S.shape[:2]
top, sole = cfg['top'], cfg['sole']; h = sole - top

def pchip(xk, yk, x):
    xk = np.asarray(xk, float); yk = np.asarray(yk, float)
    hk = np.diff(xk); dk = np.diff(yk) / hk
    m = np.zeros_like(yk)
    for i in range(1, len(xk) - 1):
        if dk[i - 1] * dk[i] > 0:
            w1 = 2 * hk[i] + hk[i - 1]; w2 = hk[i] + 2 * hk[i - 1]
            m[i] = (w1 + w2) / (w1 / dk[i - 1] + w2 / dk[i])
    m[0] = dk[0]; m[-1] = dk[-1]
    if dk[0] * m[0] <= 0: m[0] = 0
    if dk[-1] * m[-1] <= 0: m[-1] = 0
    x = np.asarray(x, float); i = np.clip(np.searchsorted(xk, x) - 1, 0, len(xk) - 2)
    t = (x - xk[i]) / hk[i]
    h00 = 2 * t**3 - 3 * t**2 + 1; h10 = t**3 - 2 * t**2 + t; h01 = -2 * t**3 + 3 * t**2; h11 = t**3 - t**2
    return h00 * yk[i] + h10 * hk[i] * m[i] + h01 * yk[i + 1] + h11 * hk[i] * m[i + 1]

prof = np.array(cfg['prof'], float)
ys = np.arange(H, dtype=float)
fy = (ys - top) / h
Dy = pchip(prof[:, 0], prof[:, 1], np.clip(fy, 0, 1)) * h          # upward shift of source row y
yout = ys - Dy                                                      # forward map source row -> output row
assert np.all(np.diff(yout) > 0), 'warp not monotonic'
g = np.interp(ys, yout, ys)                                         # inverse: output row -> source row
def Dat(y): return float(np.interp(y, ys, Dy))

# ---------- body base: S, with N where the arm (and what the AI redrew around it) was ----------
diff = np.abs(cv2.GaussianBlur(S, (0, 0), 1.0) - cv2.GaussianBlur(N, (0, 0), 1.0)).max(2)
D = (diff > 22).astype(np.uint8)
D = cv2.morphologyEx(D, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
k, lab, st, _ = cv2.connectedComponentsWithStats(D, 8)
D = (lab == 1 + np.argmax(st[1:, 4]))
D = cv2.morphologyEx(D.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))) > 0
armd = cv2.dilate(arm.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))) > 0
cut = np.array(cfg['cut'], float)
ycut = np.interp(np.arange(W), cut[:, 0], cut[:, 1], left=cut[0, 1], right=cut[-1, 1])
below = ys[:, None] > ycut[None, :] - 1
Dd = cv2.dilate(D.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * cfg.get('grow', 25) + 1,) * 2)) > 0
M = ((Dd | armd) & below).astype(np.float32)
M = cv2.GaussianBlur(M, (0, 0), 1.2)
M[~below] = 0
B = S * (1 - M[..., None]) + N * M[..., None]

# ---------- arm layer (premultiplied), with the anti-aliased outline ring unmixed against N ----------
INK = np.array([22, 12, 14], np.float32)
ring = (cv2.dilate(arm.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0) & ~arm & below
v = N - INK; u = N - S
ra = np.clip((u * v).sum(2) / np.maximum((v * v).sum(2), 1), 0, 1)
ra[ra < 0.08] = 0
alpha = np.where(arm, 1.0, np.where(ring, ra, 0.0)).astype(np.float32)
rgb = np.where(arm[..., None], S, INK[None, None, :])
prem = rgb * alpha[..., None]

# ---------- maps ----------
P = np.array(cfg['P'], float); C = np.array(cfg['C'], float)
Pp = np.array([P[0], P[1] - Dat(P[1])])
uvec = (C - P) / np.linalg.norm(C - P); nvec = np.array([uvec[1], -uvec[0]])
kscale = (cfg['yT'] - Pp[1]) / np.linalg.norm(C - P)
print('pivot out', Pp.round(1), 'arm angle from vertical %.2f deg' % np.degrees(np.arctan2(-uvec[0], uvec[1])), 'k %.4f' % kscale)
qy, qx = np.mgrid[0:H, 0:W].astype(np.float32)
# body inverse
gy = g[qy.astype(int)].astype(np.float32)
Bw = cv2.remap(B, qx, gy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
# arm rigid inverse
wx, wy = qx - Pp[0], qy - Pp[1]
a = wy / kscale; b = wx                       # output frame: u'=(0,1), n'=(1,0)
ax = P[0] + a * uvec[0] + b * nvec[0]; ay = P[1] + a * uvec[1] + b * nvec[1]
ycut_out = np.interp(np.arange(W), cut[:, 0], cut[:, 1] - np.array([Dat(y) for y in cut[:, 1]]), left=-1e9, right=-1e9)
L = cfg.get('L', 150)
t = np.clip((qy - (ycut_out[None, :] if True else 0)) / L, 0, 1)
t = t * t * (3 - 2 * t)
mx = (1 - t) * qx + t * ax; my = (1 - t) * gy + t * ay
mx = mx.astype(np.float32); my = my.astype(np.float32)
Aw = cv2.remap(prem, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
aw = np.clip(cv2.remap(alpha, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0), 0, 1)
Aw = np.clip(Aw, 0, 255)
out = Bw * (1 - aw[..., None]) + Aw
out = np.clip(out, 0, 255)
bgc = np.median(S[5:40, 5:40].reshape(-1, 3), 0)
isbg = np.abs(out - bgc).sum(2) < 18
fgm = (~isbg).astype(np.uint8)
kk, ll, ss, _ = cv2.connectedComponentsWithStats(fgm, 8)
bx0, by0, bx1, by1 = cfg.get('clean_box', [0, 0, 0, 0])
small = np.zeros(kk, bool)
for i in range(1, kk):
    x, y, w_, h_, a_ = ss[i]
    if a_ < 400 and x >= bx0 and y >= by0 and x + w_ <= bx1 and y + h_ <= by1:
        small[i] = True
spk = small[ll]
spk = cv2.dilate(spk.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
out[spk] = bgc
print('cleaned speck px', int(spk.sum()))
Image.fromarray(out.astype(np.uint8)).save(outp)
# report new cuff position
Cq = Pp + np.array([0, kscale * np.linalg.norm(C - P)])
print('cuff top out', Cq.round(1), 'fy %.4f' % ((Cq[1] - top) / h))
if dbg:
    Image.fromarray(np.clip(B, 0, 255).astype(np.uint8)).save(dbg + '_body.png')
    Image.fromarray((aw * 255).astype(np.uint8)).save(dbg + '_aw.png')
