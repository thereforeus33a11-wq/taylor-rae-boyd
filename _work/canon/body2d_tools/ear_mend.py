"""ear_mend.py: two mends on his left ear, item-off pictures only (the dressed picture stays body.jpg).

lobe  (p_lobe_L off): below the lobe, the white strand's right outline runs as one line from the lobe's lower outline
      down to where it continues on its own, and the light diagonal left by the hoop's lower edge is gone. The strand's
      partly transparent pixels there were the hoop's dark edge seen through the strand's anti-aliasing: they go to the
      hoop layer (the hoop takes the dressed colour of each such pixel, solved so the dressed composite is unchanged),
      and skin_ear_under_lobe_L carries the strand's outline and the background there.
mid   (p_midhoop_L off): the patch on the rim takes the rim's tone (harmonic fill of the low-frequency colour from the
      skin around the patch, the patch's own fine texture kept), and the ear's outline through the patch is one smooth
      curve with the same profile as above and below it. Only skin_ear_under_midhoop_L changes (it is drawn only with
      the hoop off).

usage: python3 ear_mend.py --under B2/under --out DIR [--write]
  writes DIR/{43_p_lobe_L,50_hair_strand,49_hair_front,skin_ear_under_lobe_L,skin_ear_under_midhoop_L}.png, previews and
  mend.json; --write also puts them in place in --under (moved/ layers of p_lobe_L and both underlayer files).
  49_hair_front.png is the split's hair_front with only this mend's pixels changed (merge_final.py merges it with the
  neck build's)."""
import argparse, json, os, shutil
import numpy as np
from PIL import Image
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve
import ulib
import under_fill as uf

ap = argparse.ArgumentParser()
ap.add_argument('--under', required=True)
ap.add_argument('--out', required=True)
ap.add_argument('--write', action='store_true')
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
L = ulib.Layers()
U = a.under
rd = lambda p: np.asarray(Image.open(os.path.join(U, p)).convert('RGBA'))
# the current merged set (every changed layer from under/final), the two underlayers
FINAL = {n: rd(os.path.join('final', 'layers', L.parts[n]['file'])) for n in json.load(open(os.path.join(U, 'final', 'merge.json')))['changed'] if n != 'p_septum'}
_und = json.load(open(os.path.join(U, 'final', 'merge.json')))['under']
_uc = {}


def get(n):
    if n in FINAL:
        return FINAL[n]
    if n in _und:
        if n not in _uc:
            _uc[n] = rd(_und[n]['file'])
        return _uc[n]
    return L.rgba(n)


S = rd('ears/p_lobe_L/moved/50_hair_strand.png').copy()
H = rd('ears/p_lobe_L/moved/43_p_lobe_L.png').copy()
UL = rd('ears/p_lobe_L/skin_ear_under_lobe_L.png').copy()
UM = rd('ears/p_midhoop_L/skin_ear_under_midhoop_L.png').copy()
BG = np.array(L.j['bg'], np.float64)
built = L.built()
# the parts the app draws with his usual on (jeans ankles drawn by the jeans item)
DRESSED_EXTRA = ['jeans_ankles_R', 'jeans_ankles_L']
und = json.load(open(os.path.join(U, 'final', 'merge.json')))['under']
UNDER_PARTS = set(und)


def comp(names, over, box, gpu=False):
    """composite of names (z order) with {name: rgba} overrides, crop box; float or 8-bit-per-step"""
    x0, y0, x1, y1 = box
    c = np.zeros((y1 - y0, x1 - x0, 3)) + (np.round(BG) if gpu else BG)
    for n in sorted(names, key=L.z):
        im = (over[n] if n in over else get(n))[y0:y1, x0:x1].astype(np.float64)
        al = im[..., 3:4] / 255
        c = np.round(im[..., :3] * al + c * (1 - al)) if gpu else c * (1 - al) + im[..., :3] * al
    return c


dressed_names = [n for n in built if n not in UNDER_PARTS] + DRESSED_EXTRA
report = {}

# ---------------------------------------------------------------- lobe ----------------------------------------------------------
box = (940, 410, 975, 455)
x0, y0, x1, y1 = box
src = L.src[y0:y1, x0:x1].astype(np.float64)
LINE = np.array([79.0, 48.0, 48.0])        # the strand's outline colour (its own line just below and above, measured)
T = {}
for y in range(427, 441):
    t = (y - 427) / 13.0
    xc = 953.5 + (952.0 - 953.5) * t
    hw = 1.0 + (0.6 - 1.0) * t
    for x in range(953, 958):
        if y == 427 and x >= 955:
            continue                        # the lobe's own lower outline, kept
        cov = float(np.clip(hw + 0.5 - abs(x - xc), 0, 1))
        if y == 428 and x >= 955:
            cov = max(cov, 0.12)            # the lobe outline's soft lower edge
        T[(y, x)] = LINE * cov + BG * (1 - cov)
GHOST = (439, 445, 954, 962)                # rows, cols of the light diagonal the hoop's lower edge left
for y in range(GHOST[0], GHOST[1]):
    for x in range(GHOST[2], GHOST[3]):
        if (y, x) not in T:
            T[(y, x)] = BG.copy()
# pixels another drawn layer between the underlayer and the strand covers stay as they are
zU, zH, zS = L.z('skin_ear_under_lobe_L'), L.z('p_lobe_L'), L.z('hair_strand')
# (hair_front's light pixels in the ghost box are that same halo: they go to the hoop too)
between = [n for n in built if zU < L.z(n) < zS and n not in ('p_lobe_L', 'hair_front') and n not in UNDER_PARTS]
blocked = np.zeros((L.H, L.W), bool)
for n in between:
    blocked |= get(n)[..., 3] > 0
HF = get('hair_front')
gy, gx = np.mgrid[0:L.H, 0:L.W]
ghost = (gy >= GHOST[0]) & (gy < GHOST[1]) & (gx >= GHOST[2]) & (gx < GHOST[3])
blocked |= (HF[..., 3] > 0) & ~ghost
E = [(y, x) for (y, x) in sorted(T) if not blocked[y, x]]
report['lobe'] = {'pixels': len(E), 'blocked': len(T) - len(E)}
S2, H2, UL2 = S.copy(), H.copy(), UL.copy()
HF_split = L.rgba('hair_front').copy()       # merge_final takes a build's changes against the split
HF2 = HF.copy()
hf_moved = 0
for (y, x) in E:
    S2[y, x] = 0
    if HF[y, x, 3] > 0:
        HF2[y, x] = 0; HF_split[y, x] = 0; hf_moved += 1
    UL2[y, x, :3] = np.clip(np.round(T[(y, x)]), 0, 255).astype(np.uint8)
    UL2[y, x, 3] = 255
# hoop: solved so the dressed picture is body.jpg at those pixels (8-bit-per-step composite below it, as the GPU does)
below = [n for n in dressed_names if L.z(n) < zH]
cd_gpu = comp(below, {}, box, gpu=True)
ys = np.array([p[0] for p in E]); xs = np.array([p[1] for p in E])
k, F = uf.exact_alpha(src[ys - y0, xs - x0], cd_gpu[ys - y0, xs - x0], H[ys, xs, 3].astype(np.float64) / 255)
H2[ys, xs, 3] = k
H2[ys, xs, :3] = F
H2[H2[..., 3] == 0, :3] = 0
# checks: dressed (float and 8-bit) against body.jpg, item off against the target
report['lobe']['hair_front_px'] = hf_moved
ov = {'hair_strand': S2, 'p_lobe_L': H2, 'hair_front': HF2}
dn = dressed_names
st = {}
for gpu in (False, True):
    c = comp(dn, ov, box, gpu)
    d = np.abs(np.round(c) - src).max(-1)
    st['gpu' if gpu else 'float'] = {'max': int(d.max()), 'px1': int((d == 1).sum()), 'px2plus': int((d >= 2).sum())}
report['lobe']['dressed_crop'] = st
off_names = [n for n in dressed_names if n != 'p_lobe_L'] + ['skin_ear_under_lobe_L']
off_new = comp(off_names, {'hair_strand': S2, 'skin_ear_under_lobe_L': UL2, 'hair_front': HF2}, box)
off_old = comp(off_names, {'hair_strand': S, 'skin_ear_under_lobe_L': UL}, box)
dr_old = comp(dn, {'hair_strand': S, 'p_lobe_L': H}, box)
report['lobe']['off_vs_target_max'] = float(max(np.abs(off_new[y - y0, x - x0] - T[(y, x)]).max() for (y, x) in E))
gap = np.full((box[3] - box[1], 1, 3), 255.0)
sheet = np.concatenate([dr_old, gap, off_old, gap, off_new], 1)
ulib.up(sheet, 10).save(os.path.join(a.out, 'lobe_dressed_old_new_10x.png'))

# ---------------------------------------------------------------- mid ------------------------------------------------------------
mb = (976, 360, 1012, 404)
mx0, my0, mx1, my1 = mb
offm_names = [n for n in dressed_names if n != 'p_midhoop_L'] + ['skin_ear_under_midhoop_L']
offm = comp(offm_names, {'skin_ear_under_midhoop_L': UM}, mb)
fp = UM[my0:my1, mx0:mx1, 3] > 0
lum = offm.mean(-1)
Wd, Hd = mx1 - mx0, my1 - my0


def centre(row, lo, hi):
    """darkness-weighted centre of the outline in this row between columns lo..hi (frame x)"""
    xs_ = np.arange(lo, hi + 1)
    w = np.clip(170 - lum[row - my0, lo - mx0:hi - mx0 + 1], 0, None) ** 2
    return float((xs_ * w).sum() / w.sum())


# the outline's centre where it is his own (above and below the patch), and a smooth curve through the patch
known = {}
for y in range(366, 378):
    known[y] = centre(y, 995, 1002)
for y in range(390, 397):
    known[y] = centre(y, 988, 998)
kys = np.array(sorted(known)); kxs = np.array([known[y] for y in kys])
coef = np.polyfit(kys, kxs, 3)
xc_of = lambda y: float(np.polyval(coef, y))
report['mid'] = {'outline_fit_rms': float(np.sqrt(np.mean((np.polyval(coef, kys) - kxs) ** 2)))}


def profile(rows):
    """mean RGB across the outline at offsets -4..+5 px from its centre (quarter-pixel steps), from his own rows"""
    offs = np.arange(-4, 5.01, 0.25)
    acc = np.zeros((len(offs), 3))
    for y in rows:
        xc = xc_of(y)
        for i, o in enumerate(offs):
            xf = xc + o - mx0
            xi = int(np.floor(xf)); f = xf - xi
            acc[i] += offm[y - my0, xi] * (1 - f) + offm[y - my0, xi + 1] * f
    return offs, acc / len(rows)


offs, P_up = profile(range(368, 378))
_, P_lo = profile(range(390, 396))
M = offm.copy()
# outline band: -2.5 .. +5 px around the curve, inside the underlayer's footprint
band = np.zeros((Hd, Wd), bool)
for y in range(378, 390):
    xc = xc_of(y)
    t = np.clip((y - 377) / (390 - 377), 0, 1)
    P = P_up * (1 - t) + P_lo * t
    for x in range(mx0, mx1):
        o = x - xc
        if -2.5 <= o <= 5 and fp[y - my0, x - mx0]:
            M[y - my0, x - mx0] = np.array([np.interp(o, offs, P[:, c]) for c in range(3)])
            band[y - my0, x - mx0] = True
# skin left of the band inside the footprint: harmonic fill of the low-frequency colour from his skin around it
skin_in = np.zeros((Hd, Wd), bool)
for y in range(376, 392):
    xc = xc_of(y)
    for x in range(mx0, mx1):
        if fp[y - my0, x - mx0] and x - xc < -2.5:
            skin_in[y - my0, x - mx0] = True
ring = np.zeros((Hd, Wd), bool)
for y in range(my0 + 1, my1 - 1):
    for x in range(mx0 + 1, mx1 - 1):
        yy, xx = y - my0, x - mx0
        if fp[yy, xx] or x - xc_of(y) >= -2.5:
            continue
        if fp[yy - 2:yy + 3, xx - 2:xx + 3].any() and lum[yy, xx] > 140:
            ring[yy, xx] = True
idx = -np.ones((Hd, Wd), int)
cells = np.argwhere(skin_in)
for i, (yy, xx) in enumerate(cells):
    idx[yy, xx] = i
A = lil_matrix((len(cells), len(cells)))
b = np.zeros((len(cells), 3))
for i, (yy, xx) in enumerate(cells):
    nb = 0
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        y2, x2 = yy + dy, xx + dx
        if not (0 <= y2 < Hd and 0 <= x2 < Wd):
            continue
        if idx[y2, x2] >= 0:
            A[i, idx[y2, x2]] = -1; nb += 1
        elif ring[y2, x2]:
            b[i] += offm[y2, x2]; nb += 1
    A[i, i] = max(nb, 1)
A = A.tocsr()
fill = np.stack([spsolve(A, b[:, c]) for c in range(3)], 1)
# keep the patch's own fine texture (its difference from a 3x3 mean of itself), at half strength
pat = offm.copy()
blur = pat.copy()
for (yy, xx) in cells:
    blur[yy, xx] = pat[max(yy - 1, 0):yy + 2, max(xx - 1, 0):xx + 2].reshape(-1, 3).mean(0)
for i, (yy, xx) in enumerate(cells):
    M[yy, xx] = fill[i] + 0.5 * (pat[yy, xx] - blur[yy, xx])
UM2 = UM.copy()
chg = (band | skin_in) & fp
yy, xx = np.nonzero(chg)
UM2[yy + my0, xx + mx0, :3] = np.clip(np.round(M[yy, xx]), 0, 255).astype(np.uint8)
UM2[yy + my0, xx + mx0, 3] = 255
offm_new = comp(offm_names, {'skin_ear_under_midhoop_L': UM2}, mb)
report['mid'].update({'changed_px': int(chg.sum()), 'band_px': int(band.sum()), 'skin_px': int(skin_in.sum()),
                      'ring_px': int(ring.sum()),
                      'patch_mean_old': [round(float(v), 1) for v in offm[skin_in].mean(0)],
                      'patch_mean_new': [round(float(v), 1) for v in offm_new[skin_in].mean(0)],
                      'ring_mean': [round(float(v), 1) for v in offm[ring].mean(0)]})
drm = comp(dressed_names, {}, mb)
gap = np.full((Hd, 1, 3), 255.0)
ulib.up(np.concatenate([drm, gap, offm, gap, offm_new], 1), 10).save(os.path.join(a.out, 'mid_dressed_old_new_10x.png'))

# ---------------------------------------------------------------- out ------------------------------------------------------------
for name, arr in (('43_p_lobe_L', H2), ('50_hair_strand', S2), ('49_hair_front', HF_split), ('skin_ear_under_lobe_L', UL2), ('skin_ear_under_midhoop_L', UM2)):
    report.setdefault('md5', {})[name] = ulib.save_rgba(os.path.join(a.out, name + '.png'), arr)
if a.write:
    for name, dst in (('43_p_lobe_L', 'ears/p_lobe_L/moved/43_p_lobe_L.png'), ('50_hair_strand', 'ears/p_lobe_L/moved/50_hair_strand.png'),
                      ('49_hair_front', 'ears/p_lobe_L/moved/49_hair_front.png'),
                      ('skin_ear_under_lobe_L', 'ears/p_lobe_L/skin_ear_under_lobe_L.png'),
                      ('skin_ear_under_midhoop_L', 'ears/p_midhoop_L/skin_ear_under_midhoop_L.png')):
        shutil.copyfile(os.path.join(a.out, name + '.png'), os.path.join(U, dst))
    report['written'] = True
json.dump(report, open(os.path.join(a.out, 'mend.json'), 'w'), indent=1)
print(json.dumps(report))
