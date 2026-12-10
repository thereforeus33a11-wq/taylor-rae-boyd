"""navel_build.py: the skin under the skull navel barbell (skin_navel_under, z 11, drawn only with the barbell off).

His navel shows above the barbell as a soft vertical crease and below it as the darker pink point of its lower end.
Under the barbell it is drawn as the crease running down into a small vertical hollow that ends in that lower point:
the skin (a membrane: the smooth surface that takes his skin's values all round the domain, his navel's column left
out of those values) less the larger of two dips. The crease dip is his crease's
own horizontal profile (mean of his rows just above the barbell under a straight line between his skin either side,
each row centred on its own darkest point), deepening
by up to a third towards the hollow and fading inside it. The hollow is his lower point's own profile (his first row
below the barbell's shadow) carried up above it, narrowing and getting lighter upwards to a point, so the slit runs from
the crease into his lower point without a step. The domain is the hole the barbell
leaves in skin_mid plus the barbell's outline, light rim and drop shadow that the split left in skin_mid (pixels within
6 px of the hole, above the lower end, more than 8 levels off a membrane over that 6 px band from the skin around it,
less the drawn navel). Skin grain: Gaussian noise matched to
his skin's own spread about its 5x5 median (fixed seed). Seven dark pixels of the barbell's outline that the split put
in the jeans layer go into the barbell's layer (layer_move.move_up; the dressed picture is unchanged). Seams: gradient-domain pass with his skin_mid pixels as the border.
usage: python3 navel_build.py --out ../under/navel"""
import argparse, json, os
import numpy as np, cv2
from PIL import Image
import ulib, edit_in_mask as em, septum_fill as sf, layer_move as lm

ap = argparse.ArgumentParser()
ap.add_argument('--out', required=True)
ap.add_argument('--top', type=int, nargs=2, default=[954, 960])     # rows of the crease profile
ap.add_argument('--bot', type=int, default=1008)                    # first row of the lower end below the shadow
ap.add_argument('--cx', type=float, default=838.0)
ap.add_argument('--seed', type=int, default=0)
ap.add_argument('--hollow', type=float, default=18.0)   # height of the hollow above his lower point (px)
ap.add_argument('--deepen', type=float, default=0.33)
a = ap.parse_args()
BOX = (785, 935, 895, 1030)
x0, y0, x1, y1 = BOX
L = ulib.Layers()
S = L.rgba('skin_mid')[y0:y1, x0:x1].astype(np.float64)
P = L.rgba('p_navel_skull')[y0:y1, x0:x1]
src = S[..., :3]
H, W = src.shape[:2]
YY, XX = np.mgrid[0:H, 0:W]
FX, FY = XX + x0, YY + y0
hole = (S[..., 3] < 255) & (cv2.dilate((P[..., 3] > 0).astype(np.uint8), sf.K(2)) > 0)
near = lambda r: cv2.dilate(hole.astype(np.uint8), sf.K(r)) > 0
cue = np.abs(FX - a.cx) <= 16
lum = src.mean(2)
# skin: quadratic fit on the skin 5..14 px from the hole, off the navel's column and his moles
ring = near(14) & ~near(5) & ~cue & (S[..., 3] == 255)
ring &= lum > cv2.medianBlur(np.clip(src, 0, 255).astype(np.uint8), 7).mean(2) - 12
base = sf.qfit(src, ring, H, W)
dip = base - src


def membrane(D, val, use):
    """Laplace fill of D: each pixel the mean of its 4 neighbours; neighbours outside D take `val` where `use`, and are
    left out elsewhere"""
    from scipy.sparse import lil_matrix
    from scipy.sparse.linalg import spsolve
    ys, xs = np.nonzero(D)
    idx = -np.ones(D.shape, np.int64); idx[ys, xs] = np.arange(len(ys))
    A = lil_matrix((len(ys), len(ys))); b = np.zeros((len(ys), 3))
    for k, (y, x) in enumerate(zip(ys, xs)):
        deg = 0
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            qy, qx = y + dy, x + dx
            if not (0 <= qy < D.shape[0] and 0 <= qx < D.shape[1]):
                continue
            if D[qy, qx]:
                A[k, idx[qy, qx]] = -1; deg += 1
            elif use[qy, qx]:
                b[k] += val[qy, qx]; deg += 1
        A[k, k] = max(deg, 1)
    A = A.tocsr()
    out = val.copy()
    out[ys, xs] = np.stack([spsolve(A, b[:, c]) for c in range(3)], 1)
    return out


def profile(rows, half=16):
    """mean dip profile of his rows (per channel) under a straight line between his skin 17-20 px either side, each row
    centred on its own darkest point; returns (f(dx), centre, profile)"""
    acc = []; cs = []
    dx = np.arange(-half, half + 1)
    for fy in rows:
        r = fy - y0
        xs_ = FX[r]
        lo = (xs_ >= a.cx - half - 4) & (xs_ <= a.cx - half - 1)
        hi = (xs_ >= a.cx + half + 1) & (xs_ <= a.cx + half + 4)
        bl, bh = src[r, lo].mean(0), src[r, hi].mean(0)
        t_ = (xs_ - (a.cx - half - 2.5)) / (2 * half + 5)
        basel = bl[None, :] * (1 - t_[:, None]) + bh[None, :] * t_[:, None]
        d_ = basel - src[r]
        cols = np.nonzero(np.abs(xs_ - a.cx) <= half)[0]
        wgt = np.clip(d_[cols].mean(1), 0, None) ** 2
        c = (xs_[cols] * wgt).sum() / max(wgt.sum(), 1e-9)
        cs.append(c)
        acc.append(np.stack([np.interp(c + dx, xs_, d_[:, ch]) for ch in range(3)], 1))
    prof = np.clip(np.mean(acc, 0), 0, None)
    return (lambda q: np.stack([np.interp(q, dx, prof[:, ch], left=0, right=0) for ch in range(3)], -1)), float(np.mean(cs)), prof


ftop, ctop, ptop = profile(range(a.top[0], a.top[1] + 1))
fbot, cbot, pbot = profile([a.bot])
ytop = a.top[1]
y_start = a.bot - a.hollow
cx_ = lambda fy: ctop + (cbot - ctop) * np.clip((fy - ytop) / (a.bot - ytop), 0, 1)
dipmap = np.zeros((H, W, 3))
for r in range(H):
    fy = FY[r, 0]
    if not ytop < fy < a.bot:
        continue
    q = FX[r] - cx_(fy)
    # crease: his profile, deepening towards the hollow, fading inside it
    u = np.clip((fy - ytop) / max(y_start - ytop, 1), 0, 1)
    g = 1 + a.deepen * u * u * (3 - 2 * u)
    sv = np.clip((fy - y_start) / (a.bot - y_start), 0, 1)
    crease = ftop(q) * g * (1 - sv)
    # hollow: his lower point's profile, narrower and lighter upwards
    k = max(sv ** 0.8, 0.12)
    hol = fbot(q / k) * (0.45 + 0.55 * sv) if sv > 0 else np.zeros_like(crease)
    dipmap[r] = np.maximum(crease, hol)
model = base - dipmap
# the domain: the hole and what of the barbell the split left around it
notcue = (S[..., 3] == 255) & ~(np.abs(FX - a.cx) <= 16)
# his skin estimate over the hole grown 6 px (border values 7+ px out: clean skin), less the navel drawn above
big = near(6) & (FY < a.bot)
m0 = membrane(big, src, notcue) - dipmap
off = np.abs(src - m0).mean(2) > 8
D = hole | (big & off & (FY > ytop))
D = D | (cv2.morphologyEx(D.astype(np.uint8), cv2.MORPH_CLOSE, sf.K(2)) > 0) & big
# the skin inside the domain: membrane from his skin around it (his navel's column left out of the border values)
skin = membrane(D, src, notcue)
model = np.where(D[..., None], skin, src) - np.where(D[..., None], dipmap, 0)
# grain
med5 = cv2.medianBlur(np.clip(src, 0, 255).astype(np.uint8), 5).astype(np.float64).mean(2)
sd = float(np.std((lum - med5)[ring]))
rng = np.random.default_rng(a.seed)
noise = cv2.GaussianBlur(rng.normal(0, 1, (H, W)), (0, 0), 0.5)
nm = noise - cv2.medianBlur(np.clip(noise * 20 + 128, 0, 255).astype(np.uint8), 5).astype(np.float64) / 20 + 128 / 20
noise *= sd / max(nm.std(), 1e-9)
fill = model + noise[..., None]
ones = np.ones((H, W))
fill, nb = em.seam_poisson(np.where(D[..., None], fill, src), ones, D, src, (S[..., 3] / 255.0), np.array([-999.0] * 3), model)
out = np.zeros((L.H, L.W, 4), np.uint8)
blk = out[y0:y1, x0:x1]
blk[D, :3] = np.clip(np.round(fill[D]), 0, 255).astype(np.uint8)
blk[D, 3] = 255
os.makedirs(a.out, exist_ok=True)
rep = dict(box=BOX, domain_px=int(D.sum()), hole_px=int(hole.sum()), rim_px=int((D & ~hole).sum()), skin_fit_px=int(ring.sum()),
           grain_sd=round(sd, 2), seam_border_px=nb, crease_centre=round(ctop, 2), lower_end_centre=round(cbot, 2),
           crease_depth=[round(float(v), 1) for v in ptop.max(0)], lower_end_depth=[round(float(v), 1) for v in pbot.max(0)])
rep['md5'] = ulib.save_rgba(os.path.join(a.out, 'skin_navel_under.png'), out)
# the barbell's outline pixels in the jeans layer go to the barbell's layer
mm = np.zeros((L.H, L.W), bool)
mm[y0:y1, x0:x1] = cv2.dilate((P[..., 3] > 0).astype(np.uint8), sf.K(2)) > 0
J2, P2, mv = lm.move_up(L, 'jeans', 'p_navel_skull', mm)
rep['jeans_to_barbell'] = mv
os.makedirs(os.path.join(a.out, 'moved'), exist_ok=True)
rep['moved_md5'] = {'26_jeans.png': ulib.save_rgba(os.path.join(a.out, 'moved', '26_jeans.png'), J2),
                    '46_p_navel_skull.png': ulib.save_rgba(os.path.join(a.out, 'moved', '46_p_navel_skull.png'), P2)}
Image.fromarray((mm & (L.rgba('jeans')[..., 3] > 0)).astype(np.uint8) * 255).save(os.path.join(a.out, 'move_jeans_to_barbell.png'))
rep['dressed_after_move'] = lm.dressed_check(L, {'jeans': J2, 'p_navel_skull': P2}, box=BOX)
# the barbell off: every built layer but the barbell, with this layer at z 11; and on: unchanged (this layer is not drawn)
names = [n for n in L.built() if n not in ('p_navel_skull', 'jeans')]
c_off, _ = ulib.composite(L, names, extra={'skin_navel_under': (11, out), 'jeans': (26, J2)}, box=BOX)
np.save(os.path.join(a.out, 'off_crop.npy'), c_off)
c_on, _ = ulib.composite(L, L.built(), box=BOX)
S5 = 5
ims = [ulib.up(c_on, S5), ulib.up(c_off, S5)]
dm = c_on.copy(); dm[D] = dm[D] * 0.4 + np.array([0, 255, 0]) * 0.6
ims.append(ulib.up(dm, S5))
w_, h_ = ims[0].size
sheet = Image.new('RGB', (3 * w_ + 16, h_), (40, 40, 40))
for i, im in enumerate(ims):
    sheet.paste(im, (i * (w_ + 8), 0))
sheet.save(os.path.join(a.out, 'compare_5x.png'))
json.dump(rep, open(os.path.join(a.out, 'build.json'), 'w'), indent=1)
print(json.dumps(rep))
