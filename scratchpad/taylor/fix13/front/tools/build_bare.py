"""build_bare.py <clothed.png> <layer.png> <G_registered.png> <outdir>
Composite the bare image: clothed outside the garments, the generation inside, covered skin recoloured pale."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image
from masks import garment_masks, pale_bands, edt_out, label
from align import local_align

Cp, Lp, Gp, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
C = np.asarray(Image.open(Cp).convert('RGB')).astype(np.float32)
G0 = np.asarray(Image.open(Gp).convert('RGB')).astype(np.float32)
H, W = C.shape[:2]
M = garment_masks(Lp)
from masks import glove_full
M.update(glove_full(C, M))
gm_all = np.zeros((H, W), bool)
for v in M.values(): gm_all |= v
pb = pale_bands(C, M['shirt'] | M['shorts'])
def dil(m, r): return cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1))).astype(bool)
def ero(m, r): return cv2.erode(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1))).astype(bool)
def ratios(A):
    R, G, B = A[..., 0], A[..., 1], A[..., 2]
    return R, G, B, G/np.maximum(R, 1), B/np.maximum(R, 1)

# 1. local alignment
ex = dil(gm_all | pb, 7)
G, flow = local_align(C, G0, ex)

# 2. colour match (per-channel affine) on skin ring outside garments
R, Gc, B, gr, br = ratios(C)
skinC = (gr > 0.48) & (gr < 0.78) & (R > 110) & (R - B > 45)
Rg_, Gg_, Bg_, grg, brg = ratios(G)
skinG = (grg > 0.48) & (grg < 0.80) & (Rg_ > 110) & (Rg_ - Bg_ > 45)
ring = dil(ex, 40) & ~ex & skinC & skinG
coef = []
for ch in range(3):
    x = G[..., ch][ring]; y = C[..., ch][ring]
    A = np.vstack([x, np.ones_like(x)]).T
    a, b = np.linalg.lstsq(A, y, rcond=None)[0]; coef.append((float(a), float(b)))
Gm = G.copy()
for ch in range(3):
    a, b = coef[ch]
    Gm[..., ch] = np.where(skinG, G[..., ch] * a + b, G[..., ch])
# soften the skin/non-skin switch
sk = cv2.GaussianBlur(skinG.astype(np.float32), (0, 0), 0.8)[..., None]
Gfit = G.copy()
for ch in range(3): Gfit[..., ch] = G[..., ch] * coef[ch][0] + coef[ch][1]
Gm = Gfit * sk + G * (1 - sk)
json.dump({'colour_coef': coef}, open(f'{out}/coef.json', 'w'))
Image.fromarray(np.clip(Gm, 0, 255).astype(np.uint8)).save(f'{out}/G_matched.png')
np.save(f'{out}/pb.npy', pb)

# 2b. mild unsharp mask so the generated line work matches the crispness of the drawing
bl_ = cv2.GaussianBlur(Gm, (0, 0), 1.2)
Gm = np.clip(Gm + 0.6 * (Gm - bl_), 0, 255)

# 3. move the image-left areola inward (G draws it on the breast's outer contour)
from patchops import plane_fill, disk
Gw = Gm.copy()
Rg_, Gg_, Bg_, grg, brg = ratios(Gw)
dark = (Gw.sum(2) < 330) | ((Bg_ > Rg_ * 0.8) & (Rg_ < 200)) | (Bg_ >= Rg_ * 0.92)   # lines and rim light
AL = json.load(open(os.path.join(os.path.dirname(Gp), 'areola.json'))) if os.path.exists(os.path.join(os.path.dirname(Gp), 'areola.json')) else None
srcx, srcy, srcr = 911, 578, 21          # image-right areola (kept)
oldx, oldy, oldr = 705, 581, 15          # image-left areola (erase)
newx, newy, sx = 733, 580, 0.82          # new image-left areola centre, x-scale (slight turn)
n_, lab_ = cv2.connectedComponents(dark.astype(np.uint8), connectivity=8)
sizes = np.bincount(lab_.ravel()); bigdark = (sizes[lab_] > 150) & dark
XX = np.arange(W)[None, :].repeat(H, 0)
keep_ = np.zeros((H, W), bool)
for yy in range(oldy - oldr - 14, oldy + oldr + 14):
    row = Gw[yy]; xs_ = [x for x in range(672, 704) if row[x].sum() < 200]
    if not xs_: continue
    x = xs_[0]
    while x < 712 and (row[x].sum() < 260 or row[x, 2] > 0.78 * row[x, 0] or row[x].sum() > 560): x += 1
    keep_[yy, :x] = True
er = disk(H, W, oldx + 1, oldy, oldr) & ~keep_ & (XX >= 686)
ringm = disk(H, W, oldx + 4, oldy, oldr + 12) & ~disk(H, W, oldx + 1, oldy, oldr + 2) & (XX >= 698) & (grg < 0.72) & ~dark & ~keep_
Gw = plane_fill(Gw, er, ringm, order=2)
# masked smoothing at the fill edge (skin pixels only)
sk_ = (~keep_ & ~bigdark).astype(np.float32)
num = cv2.GaussianBlur(Gw * sk_[..., None], (0, 0), 2.0); den = cv2.GaussianBlur(sk_, (0, 0), 2.0)
bl = num / np.maximum(den, 1e-3)[..., None]
band_ = (dil(er, 3) & ~ero(er, 3) & ~keep_).astype(np.float32)
erf = cv2.GaussianBlur(band_, (0, 0), 1.5)[..., None]
Gw = Gw * (1 - erf) + bl * erf
# source areola delta relative to its local skin
sa0 = disk(H, W, srcx, srcy, srcr)
sa = sa0 & dil(sa0 & (grg < 0.665), 1)
sa = dil(sa, 1) & sa0
sring = disk(H, W, srcx, srcy, srcr + 8) & ~dil(sa, 3)
srcskin = plane_fill(Gm, sa, sring)
delta = (Gm - srcskin)            # areola minus skin
y0, y1, x0, x1 = srcy - srcr - 2, srcy + srcr + 3, srcx - srcr - 2, srcx + srcr + 3
pd = delta[y0:y1, x0:x1][:, ::-1]                    # mirror
pa = sa[y0:y1, x0:x1][:, ::-1].astype(np.float32)
pa = cv2.GaussianBlur(pa, (0, 0), 1.2)
nw = int(round(pd.shape[1] * sx)); nh = pd.shape[0]
pd = cv2.resize(pd, (nw, nh), interpolation=cv2.INTER_CUBIC); pa = cv2.resize(pa, (nw, nh), interpolation=cv2.INTER_LINEAR)
ty0 = newy - nh // 2; tx0 = newx - nw // 2
Gw[ty0:ty0+nh, tx0:tx0+nw] += pd * pa[..., None]
areola_mask = np.zeros((H, W), np.float32)
areola_mask[ty0:ty0+nh, tx0:tx0+nw] = np.maximum(areola_mask[ty0:ty0+nh, tx0:tx0+nw], pa)
am_r = cv2.GaussianBlur(sa.astype(np.float32), (0, 0), 1.2)
areola_mask = np.maximum(areola_mask, am_r)

# 4. remove the generated pubic tuft (it is redrawn procedurally later)
pel = np.zeros((H, W), bool); pel[1000:1110, 715:835] = True
hair = pel & (grg > 0.715) & (Rg_ > 165)
hair = dil(hair, 5) & pel
ringt = dil(hair, 12) & ~dil(hair, 3) & ~dark & (grg < 0.72)
Gw = plane_fill(Gw, hair, ringt, order=2)
# soften the fill edge
soft = cv2.GaussianBlur(hair.astype(np.float32), (0, 0), 2.0)[..., None]
Gw = Gw  # plane fill already continuous with the surroundings
Image.fromarray(np.clip(Gw, 0, 255).astype(np.uint8)).save(f'{out}/G_work.png')
np.save(f'{out}/areola_mask.npy', areola_mask)

# 5. regions
Rw, Gw_, Bw, grw, brw = ratios(Gw)
bgG = (np.abs(Gw - Gw[5, 5]).max(2) < 10)
Gw[bgG] = C[5, 5] + np.random.default_rng(3).normal(0, 0.9, (int(bgG.sum()), 1))
skinC_open = skinC & ~gm_all
def region(gmask, bands):
    P = gmask | bands
    P = cv2.morphologyEx(P.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))).astype(bool) | P
    R_ = P | (dil(gmask, 10) & ~skinC_open)
    return P, R_
near_shirt = edt_out(M['shirt']) < 40
P_s, R_s = region(M['shirt'], pb & near_shirt)
P_sh, R_sh = region(M['shorts'], pb & ~near_shirt)
P_gl, R_gl = region(M['gloveL'] | M['gloveR'], np.zeros((H, W), bool))
R_v = dil(M['visor'], 6)
Yg, Xg = np.mgrid[:H, :W]
fgC = np.abs(C - C[5, 5]).max(2) > 12
fgG = np.abs(Gw - C[5, 5]).max(2) > 12
feetbox = (Yg >= 2296) & (((Xg > 560) & (Xg < 760)) | ((Xg > 840) & (Xg < 1040)))
R_ft = feetbox & dil(fgC | fgG, 4)
ramp_ft = np.clip((Yg - 2296) / 10.0, 0, 1)
# clothed tuft pixels above the waistband -> replaced (the bare tuft is redrawn)
Rc, Gc_, Bc, grc, brc = ratios(C)
tb = np.zeros((H, W), bool); tb[990:1040, 725:850] = True
tuftC = tb & (((grc > 0.855) & (Rc > 170)) | ((grc > 0.78) & (Rc > 205)))
tuftC = dil(tuftC, 2) & tb
Pn = P_sh & ~tuftC
xs_t = np.nonzero(tuftC.any(0))[0]
top = np.array([np.nonzero(Pn[900:1100, x])[0].min() + 900 if Pn[900:1100, x].any() else np.nan for x in range(W)])
xa, xb = xs_t.min() - 25, xs_t.max() + 25
ref = [x for x in list(range(xa - 30, xa)) + list(range(xb, xb + 30)) if not np.isnan(top[x])]
pf = np.polyfit(ref, top[ref], 2)
Y_, X_ = np.mgrid[:H, :W]
curve = np.polyval(pf, X_)
band_x = (X_ >= xa) & (X_ <= xb) & (Y_ > 980) & (Y_ < 1050)
newP = band_x & (Y_ >= curve) & (Pn | tuftC | dil(Pn, 3))
P_sh = (P_sh & ~band_x) | newP | (Pn & band_x & (Y_ >= curve + 2))
R_sh |= tuftC
# glove remnants (red/maroon pixels just outside the layer mask)
gl = M['gloveL'] | M['gloveR']
rem = dil(gl, 5) & (Rc - Gc_ > 60) & (Gc_ < 120) & (Rc > 90)
P_gl |= rem; R_gl |= dil(rem, 1)
P_all = P_s | P_sh | P_gl
R_all = R_s | R_sh | R_gl | R_v | R_ft
np.save(f'{out}/P_all.npy', P_all); np.save(f'{out}/R_all.npy', R_all)

# 6. pale recolour of covered skin
L_ = Gw.mean(2)
anc = np.array([60, 100, 126, 143, 170, 184, 200, 225, 255], float)
dR = np.array([42, 42, 34, 28, 16, 10, 6, 3, 0], float)
dG = np.array([55, 62, 62, 57, 42, 38, 32, 22, 10], float)
dB = np.array([50, 56, 56, 51, 37, 34, 32, 24, 12], float)
D = np.dstack([np.interp(L_, anc, d) for d in (dR, dG, dB)])
wsk = np.clip((Gw.sum(2) - 260) / 140, 0, 1) * ((grw > 0.42) & (grw < 0.82) & (Rw - Bw > 35)).astype(np.float32)
wsk = cv2.GaussianBlur(wsk, (0, 0), 0.6)
wsk = wsk * (1 - 0.62 * np.clip(areola_mask, 0, 1))
straps = np.load(os.path.join(os.path.dirname(Cp), 'straps.npy'))
P_st = ero(straps, 2) & fgG
P_all = P_all | P_st
Pf = cv2.GaussianBlur(P_all.astype(np.float32), (0, 0), 1.6)
Pf = np.clip((Pf - 0.5) * 2.2 + 0.5, 0, 1)
Gp_ = Gw + D * (wsk * Pf)[..., None]
Gp_ = np.clip(Gp_, 0, 255)

# 7. composite
A = cv2.GaussianBlur(R_all.astype(np.float32), (0, 0), 1.0)
A = np.where(R_ft & ~(R_s | R_sh | R_gl | R_v), np.minimum(A, ramp_ft), A)
Bimg = C * (1 - A[..., None]) + Gp_ * A[..., None]
Image.fromarray(np.clip(Bimg, 0, 255).astype(np.uint8)).save(f'{out}/bare_stage1.png')
np.save(f'{out}/P_sh.npy', P_sh); np.save(f'{out}/tuftC.npy', tuftC); np.save(f'{out}/curve_pf.npy', pf)
