"""split.py: turn the hard label map into his dressed layers (RGBA, straight alpha, body.jpg frame).

usage: python3 split.py --jpg body.jpg --work WORKDIR --boxes boxes.json --weights weights.png --out LAYERDIR

Edge model (one partial layer over one opaque layer per pixel):
  p = a F + (1 - a) C_D
C_D is the lower part's own colour next to p (from its interior; the exact flat colour for the background; the
refilled skin under the four face piercings; the fabric under the print). The lower part keeps C_D
with alpha 1 there, so it continues under the soft edge. a starts at the projection of p on C_D -> C_U (where p is
off that line and darker line art sits within 2 px, at the best fit of p by line art, C_U and C_D), is raised
where F would leave 0..255, then quantised to k/255 and raised one step at a time until a F + (1 - a) C_D (with F and
C_D the stored 8-bit values) reproduces p to within 0.5 per channel, so the composite of the saved files rounds back
to body.jpg. Where the fitted share of the upper part is under 0.1 and the lower part is not the background, the lower
part takes p itself and the upper part stays clear there. Background pixels within 1 level of the flat colour belong to nobody; brighter or darker ones (halo, JPEG
ringing) become soft edge of the nearest part and leave with it.

Writes LAYERDIR/<nn>_<name>.png (full frame), LAYERDIR/face/<name>.png (cropped face piercing sprites),
LAYERDIR/regions/*.png (slot regions), LAYERDIR/layers.json, WORKDIR/split_stats.json.
"""
import argparse, json, os, hashlib
import numpy as np, cv2
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument('--jpg', required=True)
ap.add_argument('--work', required=True)
ap.add_argument('--boxes', required=True)
ap.add_argument('--weights', required=True)
ap.add_argument('--out', required=True)
args = ap.parse_args()
OUT = args.out
for d in ('', '/face', '/regions'):
    os.makedirs(OUT + d, exist_ok=True)
BX = json.load(open(args.boxes))
L = json.load(open(args.work + '/label_ids.json'))
lab = np.load(args.work + '/labels.npy')
P8 = np.asarray(Image.open(args.jpg).convert('RGB'))
P = P8.astype(np.float64)
H, W, _ = P.shape
yy, xx = np.mgrid[0:H, 0:W]
BGC = np.array(BX['bg_colour']['decoded'], np.float64)
K3 = np.ones((3, 3), np.uint8)


def u8(m):
    return m.astype(np.uint8)


def dil(m, r):
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    return cv2.dilate(u8(m), k) > 0


def poly(pts):
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.array(pts, np.int32)], 1)
    return m.astype(bool)



def pname(n, prefix=''):
    """P_VAMP_R -> vamp_R, P_SEPTUM -> septum (with an optional prefix)"""
    parts = n[2:].split('_')
    if parts[-1] in ('R', 'L'):
        return prefix + '_'.join(x.lower() for x in parts[:-1]) + '_' + parts[-1]
    return prefix + '_'.join(x.lower() for x in parts)

# ------------------------------------------------------------------------------------------------ order
ORDER = ['BG', 'HAIR_BACK', 'SKIN', 'JEANS', 'TEE', 'PRINT', 'BOOTS_R', 'BOOTS_L', 'GLOVES_R', 'GLOVES_L',
         'NAILS_R', 'NAILS_L', 'CHOKER', 'P_HELIX_L', 'P_MIDHOOP_L', 'P_LOBE_L', 'P_RIM_R', 'P_LOBE_R', 'P_NAVEL',
         'HAIR_FRONT', 'HAIR_STRAND', 'P_SEPTUM', 'P_BROW', 'P_VAMP_R', 'P_VAMP_L']
RANK = {n: i for i, n in enumerate(ORDER)}
FACE_P = BX['face_pierce']                  # drawn on the face canvas
REFILL = list(FACE_P)                       # skin refilled under these (they move on the face canvas)
rank_of = np.full(256, -1, np.int32)
for n, i in RANK.items():
    rank_of[L[n]] = i
Z = rank_of[lab]
assert (Z >= 0).all(), 'unranked label'
# the print is its own soft layer over the tee; for edges against other parts it counts as tee
ZB = Z.copy()
ZB[Z == RANK['PRINT']] = RANK['TEE']

# ------------------------------------------------------------------------------------------------ refill skin
def lineart(sub):
    Lm = sub[..., 0] * 0.299 + sub[..., 1] * 0.587 + sub[..., 2] * 0.114
    return (Lm < 115) & ((sub[..., 0] - sub[..., 2]) > 15)


def local_outline(sub, c):
    """Line-art pixels that are the piece's own outline: components of the line-art mask that touch the piece (within
    2 px) and stay within 4 px of it. Line art that runs further (brow hair, lip and nose lines) stays skin."""
    la = lineart(sub) & ~c
    n, ll = cv2.connectedComponents(u8(la), connectivity=8)
    inner = dil(c, 4)
    near_ids = set(np.unique(ll[la & dil(c, 2)])) - {0}
    out_ids = set(np.unique(ll[la & ~inner])) - {0}
    return np.isin(ll, sorted(near_ids - out_ids))


def skinmask(sub):
    Lm = sub[..., 0] * 0.299 + sub[..., 1] * 0.587 + sub[..., 2] * 0.114
    return ((sub[..., 0] - sub[..., 2]) > 17) & (Lm > 105)


refill = {}          # name -> (region bool full frame, refill rgb float full frame values inside region)
refill_dom = np.zeros((H, W), bool)
refill_val = np.zeros((H, W, 3), np.float64)
refill_stats = {}
for n in REFILL:
    core = lab == L[n]
    ys, xs = np.nonzero(core)
    m = 14
    x0, y0, x1, y1 = xs.min() - m, ys.min() - m, xs.max() + 1 + m, ys.max() + 1 + m
    sub = P[y0:y1, x0:x1]
    c = core[y0:y1, x0:x1]
    others = (lab[y0:y1, x0:x1] != L['SKIN']) & ~c
    prot = lineart(sub) & ~c & ~local_outline(sub, c)
    dom0 = dil(c, 3) & ~prot & ~others
    din = cv2.distanceTransform(u8(~dom0), cv2.DIST_L2, 5)
    Lm = sub[..., 0] * 0.299 + sub[..., 1] * 0.587 + sub[..., 2] * 0.114
    sk = skinmask(sub) & ~dom0 & ~others & ~prot
    med = np.median(Lm[sk & (din <= 7)])
    ring = (din >= 1.5) & (din <= 7) & sk & (np.abs(Lm - med) < 16)
    ly, lx = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(np.float64)
    A = np.stack([np.ones_like(lx), lx, ly, lx * lx, ly * ly, lx * ly], -1)
    cf, *_ = np.linalg.lstsq(A[ring], sub[ring], rcond=None)
    pred = np.clip(A @ cf, 0, 255)
    resid = np.abs(pred[ring] - sub[ring]).mean()
    # the sprite takes the piece, its 1 px edge, and the ring pixels out to 3 px that it changed (halo, contact
    # shadow); ring pixels further out that are within fit noise of the skin stay skin as drawn
    dev = np.abs(sub - np.round(pred)).max(2)
    dom = c | (dom0 & dil(c, 1)) | (dom0 & (dev > BX.get('refill_dev', 6)))
    D = np.zeros((H, W), bool)
    # keep only ring pixels connected to the piece
    nl, ll = cv2.connectedComponents(u8(dom), connectivity=8)
    keep_ids = set(np.unique(ll[c])) - {0}
    dom = np.isin(ll, list(keep_ids))
    D[y0:y1, x0:x1] = dom
    refill_dom |= D
    refill_val[y0:y1, x0:x1][dom] = pred[dom]
    refill[n] = D
    refill_stats[n] = dict(domain_px=int(dom.sum()), fit_ring_px=int(ring.sum()), fit_mean_abs_resid=round(float(resid), 2),
                           box=[int(x0), int(y0), int(x1), int(y1)])
refill_val = np.round(refill_val)

# ------------------------------------------------------------------------------------------------ band (U over D)
pad = np.pad(ZB, 1, constant_values=-1)
zmax = ZB.copy()
for dy in (-1, 0, 1):
    for dx in (-1, 0, 1):
        zmax = np.maximum(zmax, pad[1 + dy:1 + dy + H, 1 + dx:1 + dx + W])
padn = np.pad(ZB, 1, constant_values=10 ** 6)
zmin = ZB.copy()
for dy in (-1, 0, 1):
    for dx in (-1, 0, 1):
        zmin = np.minimum(zmin, padn[1 + dy:1 + dy + H, 1 + dx:1 + dx + W])
band = (zmax != zmin)
lower = np.full((H, W), -1, np.int32)
for dy in (-1, 0, 1):
    for dx in (-1, 0, 1):
        nb = pad[1 + dy:1 + dy + H, 1 + dx:1 + dx + W]
        lower = np.maximum(lower, np.where(nb < ZB, nb, -1))
Uz = np.where(ZB < zmax, zmax, ZB)
Dz = np.where(ZB < zmax, ZB, lower)

# background pixels off the flat colour that touch no part: soft edge of the nearest part
bgr = RANK['BG']
off_bg = (Z == bgr) & (np.abs(P - BGC).max(2) > 1) & ~band
figure = Z != bgr
dist, idx = cv2.distanceTransformWithLabels(u8(~figure), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
fy, fx = np.nonzero(figure)
lut = np.zeros(idx.max() + 1, np.int32)
lut[idx[fy, fx]] = ZB[fy, fx]
nearZ = lut[idx]
ring_bg = off_bg & (dist <= 16)
far_off = off_bg & (dist > 16)
band |= ring_bg
Uz[ring_bg] = nearZ[ring_bg]
Dz[ring_bg] = bgr
# a band pixel whose lower neighbour is the background but which is itself within 1 of the flat colour stays bg
# (handled in the alpha solve: a = 0 there)

# refill domains are solved separately (sprite over refilled skin)
band &= ~refill_dom
# print pixels are solved separately (strokes over fabric), unless they touch another part
prn = Z == RANK['PRINT']
prn_soft = prn & ~band
band_print_touch = prn & band            # these behave as tee pixels in the band solve

# ------------------------------------------------------------------------------------------------ colour fields
def colour_field(m, wins=(7, 17, 41)):
    out = np.zeros((H, W, 3), np.float64)
    have = np.zeros((H, W), bool)
    mf = m.astype(np.float32)
    for win in wins:
        c = cv2.boxFilter(mf, -1, (win, win), normalize=False)
        fill = (~have) & (c > 0.5)
        if fill.any():
            for ch in range(3):
                s = cv2.boxFilter((P[..., ch] * mf).astype(np.float32), -1, (win, win), normalize=False)
                out[..., ch][fill] = s[fill] / c[fill]
            have |= fill
    return out, have


need = sorted(set(np.unique(Uz[band]).tolist()) | set(np.unique(Dz[band]).tolist()) - {-1})
fields = {}
for zi in need:
    if zi == bgr:
        continue
    m = (ZB == zi) & ~band & ~refill_dom
    f, ok = colour_field(m)
    m2 = ZB == zi                              # thin parts: their own pixels, band included
    f2, ok2 = colour_field(m2, (5, 11))
    f[~ok & ok2] = f2[~ok & ok2]
    fields[zi] = (f, ok | ok2)

# ------------------------------------------------------------------------------------------------ solve
low_id = np.full((H, W), -1, np.int32)      # opaque part at the pixel (-1 = background)
low_rgb = np.zeros((H, W, 3), np.uint8)
up_id = np.full((H, W), -1, np.int32)       # partial part over it
up_rgb = np.zeros((H, W, 3), np.uint8)
up_a = np.zeros((H, W), np.uint8)

core = ~band & ~refill_dom & ~prn_soft
cz = Z[core]
low_id[core] = np.where(cz == bgr, -1, cz)
low_rgb[core] = P8[core]
# background core pixels hold nothing (the constant bg)
low_rgb[core & (Z == bgr)] = 0


def exact_alpha(p, cd, a0):
    """p, cd: (n,3) float (cd integer-valued); a0: (n,) start alpha in [0,1].
    Returns aq (n,) uint8 and F (n,3) uint8 with |aq/255 F + (1 - aq/255) cd - p| < 0.5 on every channel."""
    n = len(p)
    k = np.clip(np.ceil(a0 * 255 - 1e-9), 0, 255).astype(np.int32)
    F = np.zeros((n, 3), np.float64)
    todo = np.ones(n, bool)
    for _ in range(257):
        if not todo.any():
            break
        kk = k[todo].astype(np.float64)
        a = kk / 255.0
        pp, cc = p[todo], cd[todo]
        with np.errstate(divide='ignore', invalid='ignore'):
            f = np.where(a[:, None] > 0, np.round((pp - (1 - a[:, None]) * cc) / np.maximum(a[:, None], 1e-12)), 0)
        f = np.clip(f, 0, 255)
        comp = a[:, None] * f + (1 - a[:, None]) * cc
        ok = (np.abs(comp - pp) < 0.5 - 1e-9).all(1)
        idx_t = np.nonzero(todo)[0]
        F[idx_t[ok]] = f[ok]
        todo[idx_t[ok]] = False
        k[idx_t[~ok]] += 1
        k = np.minimum(k, 255)
    assert not todo.any()
    return k.astype(np.uint8), F.astype(np.uint8)


def start_alpha(p, cu, cd, fit_only=False):
    diff = cu - cd
    den = (diff ** 2).sum(1)
    a = np.clip(((p - cd) * diff).sum(1) / np.maximum(den, 1e-6), 0, 1)
    a = np.where(den < 15 ** 2, 1.0, a)      # colours too close to tell apart: start opaque (the loop still lowers nothing)
    if fit_only:
        return a
    up = np.where(p > cd, (p - cd) / np.maximum(255 - cd, 1e-3), 0)
    dn = np.where(p < cd, (cd - p) / np.maximum(cd, 1e-3), 0)
    a_req = np.clip(np.maximum(up, dn).max(1), 0, 1)
    return np.maximum(a, a_req)


def start_alpha3(p, cu, cd, o, fit_only=False):
    """Start alpha with the upper part's line art: p - cd = ao (o - cd) + au (cu - cd), ao, au >= 0, ao + au <= 1.
    Used where p sits off the cd -> cu line and a darker line-art colour o is next to it; a = ao + au."""
    a2 = start_alpha(p, cu, cd, fit_only=True)
    d1, d2, r = o - cd, cu - cd, p - cd
    best = np.full(len(p), np.inf)
    a = a2.copy()
    cands = []
    # interior solution
    g11, g22, g12 = (d1 * d1).sum(1), (d2 * d2).sum(1), (d1 * d2).sum(1)
    b1, b2 = (d1 * r).sum(1), (d2 * r).sum(1)
    det = g11 * g22 - g12 ** 2
    ok = det > 1e-6 * np.maximum(g11 * g22, 1)
    ao = np.where(ok, (b1 * g22 - b2 * g12) / np.where(ok, det, 1), -1)
    au = np.where(ok, (b2 * g11 - b1 * g12) / np.where(ok, det, 1), -1)
    cands.append((ao, au, ok))
    # edges of the feasible triangle: ao = 0, au = 0, ao + au = 1
    t = np.clip(b2 / np.maximum(g22, 1e-9), 0, 1); cands.append((np.zeros_like(t), t, np.ones(len(p), bool)))
    t = np.clip(b1 / np.maximum(g11, 1e-9), 0, 1); cands.append((t, np.zeros_like(t), np.ones(len(p), bool)))
    d3 = d1 - d2; r3 = r - d2
    t = np.clip((d3 * r3).sum(1) / np.maximum((d3 * d3).sum(1), 1e-9), 0, 1); cands.append((t, 1 - t, np.ones(len(p), bool)))
    for ao_, au_, ok_ in cands:
        feas = ok_ & (ao_ >= -1e-9) & (au_ >= -1e-9) & (ao_ + au_ <= 1 + 1e-9)
        res = ((r - ao_[:, None] * d1 - au_[:, None] * d2) ** 2).sum(1)
        take = feas & (res < best - 1e-9)
        best[take] = res[take]
        a[take] = np.clip(ao_[take] + au_[take], 0, 1)
    if fit_only:
        return a
    up = np.where(p > cd, (p - cd) / np.maximum(255 - cd, 1e-3), 0)
    dn = np.where(p < cd, (cd - p) / np.maximum(cd, 1e-3), 0)
    a_req = np.clip(np.maximum(up, dn).max(1), 0, 1)
    return np.maximum(a, a_req)


def line_colour(by, bx, cu, cd, rad=2):
    """Darkest pixel within rad of each band pixel (the line art next to it), and whether it is darker than both
    part colours by 25 levels of luma or more."""
    Lm = P[..., 0] * 0.299 + P[..., 1] * 0.587 + P[..., 2] * 0.114
    k = 2 * rad + 1
    padL = np.pad(Lm, rad, constant_values=1e9)
    best = np.full(len(by), 1e9)
    oy, ox = by.copy(), bx.copy()
    for dy in range(-rad, rad + 1):
        for dx in range(-rad, rad + 1):
            v = padL[by + rad + dy, bx + rad + dx]
            t = v < best
            best[t] = v[t]
            oy[t] = by[t] + dy
            ox[t] = bx[t] + dx
    o = P[oy, ox]
    lu = cu @ np.array([0.299, 0.587, 0.114])
    ld = cd @ np.array([0.299, 0.587, 0.114])
    return o, best < np.minimum(lu, ld) - 25


stats = dict(band_px=int(band.sum()), ring_bg_px=int(ring_bg.sum()), far_off_bg_px=int(far_off.sum()))
by, bx = np.nonzero(band)
uz, dz = Uz[by, bx], Dz[by, bx]
own = ZB[by, bx]
p = P[by, bx]
CU = np.zeros_like(p)
CD = np.zeros_like(p)
okU = np.ones(len(by), bool)
okD = np.ones(len(by), bool)
for zi in np.unique(np.concatenate([uz, dz])):
    if zi < 0:
        continue
    for arr, sel_z, okarr in ((CU, uz, okU), (CD, dz, okD)):
        sel = sel_z == zi
        if not sel.any():
            continue
        if zi == bgr:
            arr[sel] = BGC
        else:
            f, ok = fields[zi]
            arr[sel] = f[by[sel], bx[sel]]
            okarr[sel] = ok[by[sel], bx[sel]]
CDq = np.clip(np.round(CD), 0, 255)
a0 = start_alpha(p, CU, CDq)
# off the cd -> cu line with line art next to it: three-colour start (line art, part colour, lower colour)
O, has_line = line_colour(by, bx, CU, CDq)
dvec = CU - CDq
den_ = (dvec ** 2).sum(1)
proj = np.clip(((p - CDq) * dvec).sum(1) / np.maximum(den_, 1e-6), 0, 1)
off_line = np.sqrt(((p - CDq - proj[:, None] * dvec) ** 2).sum(1)) > 8
use3 = has_line & off_line & (den_ >= 15 ** 2)
a0[use3] = start_alpha3(p[use3], CU[use3], CDq[use3], O[use3])
stats['band_three_colour'] = int(use3.sum())
# fit alpha (before the 0..255 range raise): under 0.1 the upper part adds less than the lower part's own texture
# varies, so a lower part (not the background) takes p itself there
afit = start_alpha(p, CU, CDq, fit_only=True)
afit[use3] = start_alpha3(p[use3], CU[use3], CDq[use3], O[use3], fit_only=True)
lower_takes = (afit < 0.1) & (dz != bgr) & (dz >= 0)
# hard cases: no lower part, or a missing colour estimate -> the pixel's own part takes it whole
hard = (dz < 0) | ~okU | ~okD
a0[hard] = (own[hard] == uz[hard]).astype(np.float64)
# pixels that already equal the lower colour within 1 level: nothing on top
same = (np.abs(p - CDq).max(1) <= 1) & ~hard
a0[same] = 0
lower_takes &= ~hard
a0[lower_takes] = 0
stats['band_hard'] = int(hard.sum())
stats['band_lower_takes'] = int(lower_takes.sum())
aq, F = exact_alpha(p, np.where((hard[:, None] & (own[:, None] != uz[:, None])) | lower_takes[:, None], p, CDq), a0)
# where the start alpha was 0 (the pixel is the lower part's own colour), the lower part takes p itself
zero = aq == 0
low_col = np.where(zero[:, None], p, CDq).astype(np.uint8)
dzl = np.where(dz == bgr, -1, dz)
low_id[by, bx] = dzl
low_rgb[by, bx] = np.where((dzl == -1)[:, None], 0, low_col)
up_id[by[~zero], bx[~zero]] = uz[~zero]
up_rgb[by[~zero], bx[~zero]] = F[~zero]
up_a[by[~zero], bx[~zero]] = aq[~zero]
# bg pixels within 1 of the flat colour on the bg side of an edge: nothing at all
stats['band_soft'] = int((~zero).sum())
# soft pixels whose colour is far (> 60) from both the part colour and the line art next to it
fd = np.minimum(np.sqrt(((F.astype(np.float64) - CU) ** 2).sum(1)), np.sqrt(((F.astype(np.float64) - O) ** 2).sum(1)))
farc = (fd > 60) & ~zero & ~hard & (aq < 255)
stats['band_soft_far_colour'] = dict(over_bg=int((farc & (dz == bgr)).sum()), over_part=int((farc & (dz != bgr)).sum()))
stats['band_alpha0'] = int(zero.sum())

# ---- far off-bg pixels (should be none)
if far_off.any():
    fy_, fx_ = np.nonzero(far_off)
    low_id[fy_, fx_] = nearZ[fy_, fx_]
    low_rgb[fy_, fx_] = P8[fy_, fx_]

# ---- print: strokes over the fabric
tee_m = (Z == RANK['TEE']) & ~band
dp = dil(prn, 2)
wf = (tee_m & ~dp).astype(np.float32)
fabric = np.zeros((H, W, 3), np.float64)
for sig in (3.0, 6.0, 12.0):
    den = cv2.GaussianBlur(wf, (0, 0), sig)
    num = [cv2.GaussianBlur((P[..., c] * wf).astype(np.float32), (0, 0), sig) for c in range(3)]
    fill = prn_soft & (np.abs(fabric).sum(2) == 0) & (den > 1e-3)
    for c in range(3):
        fabric[..., c][fill] = num[c][fill] / den[fill]
assert (np.abs(fabric[prn_soft]).sum(1) > 0).all()
py_, px_ = np.nonzero(prn_soft)
pp = P[py_, px_]
cdp = np.clip(np.round(fabric[py_, px_]), 0, 255)
lum = pp.mean(1)
CP = pp[lum >= np.percentile(lum, 99.5)].mean(0)
a0p = start_alpha(pp, np.repeat(CP[None], len(pp), 0), cdp)
a0p[np.abs(pp - cdp).max(1) <= 1] = 0
aqp, Fp = exact_alpha(pp, cdp, a0p)
low_id[py_, px_] = RANK['TEE']
low_rgb[py_, px_] = np.where((aqp == 0)[:, None], pp, cdp).astype(np.uint8)
nz = aqp > 0
up_id[py_[nz], px_[nz]] = RANK['PRINT']
up_rgb[py_[nz], px_[nz]] = Fp[nz]
up_a[py_[nz], px_[nz]] = aqp[nz]
stats['print_px'] = int(prn_soft.sum())
stats['print_colour'] = [round(float(v), 1) for v in CP]

# ---- sprites over refilled skin (4 face piercings)
for n in REFILL:
    D = refill[n]
    ry, rx = np.nonzero(D)
    pp = P[ry, rx]
    rv = refill_val[ry, rx]
    is_core = lab[ry, rx] == L[n]
    f, ok = colour_field(lab == L[n], (5, 11, 21))
    cu = f[ry, rx]
    a0r = start_alpha(pp, cu, rv)
    Or, hl = line_colour(ry, rx, cu, rv)
    u3 = hl & ~is_core
    a0r[u3] = start_alpha3(pp[u3], cu[u3], rv[u3], Or[u3])
    a0r[is_core] = 1.0
    a0r[(np.abs(pp - rv).max(1) <= 1) & ~is_core] = 0
    aqr, Fr = exact_alpha(pp, rv, a0r)
    low_id[ry, rx] = RANK['SKIN']
    low_rgb[ry, rx] = np.where((aqr == 0)[:, None], pp, rv).astype(np.uint8)
    nz = aqr > 0
    up_id[ry[nz], rx[nz]] = RANK[n]
    up_rgb[ry[nz], rx[nz]] = Fr[nz]
    up_a[ry[nz], rx[nz]] = aqr[nz]
    refill_stats[n]['sprite_px'] = int(nz.sum())

# ------------------------------------------------------------------------------------------------ parts
# skin regions (one skin body; regions are a hard partition of its pixels)
skin_any = (low_id == RANK['SKIN']) | (up_id == RANK['SKIN'])
MK = BX.get('rig_masks')
neck_mask = np.zeros((H, W), bool)
nb = BX['neck_box']
neck_zone = np.zeros((H, W), bool)
neck_zone[nb[1]:nb[3], nb[0]:nb[2]] = True
jaw = BX.get('jaw_poly')
below_jaw = poly(jaw) if jaw else (yy > 505)
mid_zone = poly(BX['mid_zone']['poly'])
legs_rip = poly(BX['legs_zone']['poly']) & (yy > BX['mid_zone'].get('y_max', 1060))
region = np.full((H, W), '', object)
skin_regions = {}
skin_regions['skin_head'] = skin_any & (yy < BX['head_zone']['y_max']) & ~(neck_zone & below_jaw)
skin_regions['skin_neck'] = skin_any & neck_zone & below_jaw & ~skin_regions['skin_head']
skin_regions['skin_mid'] = skin_any & mid_zone & ~skin_regions['skin_head'] & ~skin_regions['skin_neck']
skin_regions['skin_rips'] = skin_any & legs_rip & ~skin_regions['skin_mid']
taken = np.zeros((H, W), bool)
for k in skin_regions:
    skin_regions[k] &= ~taken
    taken |= skin_regions[k]
skin_regions['skin_upper'] = skin_any & ~taken

# full draw order, bottom to top: built parts (cut here) and slots (region + z, no pixels yet)
# (name, label, skin region or None, group, slot region or None)
FULL = [
    ('hair_back', 'HAIR_BACK', None, 'hair', None),
    ('skin_head', 'SKIN', 'skin_head', 'skin', None),
    ('skin_neck', 'SKIN', 'skin_neck', 'skin', None),
    ('skin_neck_under', None, None, 'skin', 'neck_under'),
    ('skin_upper', 'SKIN', 'skin_upper', 'skin', None),
    ('skin_hands_under_R', None, None, 'skin', 'hands_under_R'),
    ('skin_hands_under_L', None, None, 'skin', 'hands_under_L'),
    ('skin_tips_R', None, None, 'skin', 'tips_R'),
    ('skin_tips_L', None, None, 'skin', 'tips_L'),
    ('skin_mid', 'SKIN', 'skin_mid', 'skin', None),
    ('skin_navel_under', None, None, 'skin', 'navel_under'),
    ('skin_torso_under', None, None, 'skin', 'torso_under'),
    ('skin_rips', 'SKIN', 'skin_rips', 'skin', None),
    ('skin_lower_full', None, None, 'skin', 'lower_full'),
    ('skin_feet_R', None, None, 'skin', 'feet_R'),
    ('skin_feet_L', None, None, 'skin', 'feet_L'),
    ('skin_ear_under_helix_L', None, None, 'skin', 'ear_under_helix_L'),
    ('skin_ear_under_midhoop_L', None, None, 'skin', 'ear_under_midhoop_L'),
    ('skin_ear_under_lobe_L', None, None, 'skin', 'ear_under_lobe_L'),
    ('skin_ear_under_rim_R', None, None, 'skin', 'ear_under_rim_R'),
    ('skin_ear_under_lobe_R', None, None, 'skin', 'ear_under_lobe_R'),
    ('underwear', None, None, 'clothes', 'lower_full'),
    ('socks_R', None, None, 'clothes', 'feet_R'),
    ('socks_L', None, None, 'clothes', 'feet_L'),
    ('undershirt', None, None, 'clothes', 'torso_under'),
    ('jeans', 'JEANS', None, 'clothes', None),
    ('jeans_ankles_R', None, None, 'clothes', 'feet_R'),
    ('jeans_ankles_L', None, None, 'clothes', 'feet_L'),
    ('jeans_fly_open', None, None, 'clothes', None),
    ('tee', 'TEE', None, 'clothes', None),
    ('tee_print', 'PRINT', None, 'clothes', None),
    ('tee_impression', None, None, 'clothes', None),
    ('boots_R', 'BOOTS_R', None, 'clothes', None),
    ('boots_L', 'BOOTS_L', None, 'clothes', None),
    ('gloves_R', 'GLOVES_R', None, 'clothes', None),
    ('gloves_L', 'GLOVES_L', None, 'clothes', None),
    ('nails_R', 'NAILS_R', None, 'accessory', None),
    ('nails_L', 'NAILS_L', None, 'accessory', None),
    ('choker_shadow', None, None, 'accessory', 'neck_under'),
    ('choker', 'CHOKER', None, 'accessory', None),
    ('p_helix_L', 'P_HELIX_L', None, 'kit', None),
    ('p_midhoop_L', 'P_MIDHOOP_L', None, 'kit', None),
    ('p_lobe_L', 'P_LOBE_L', None, 'kit', None),
    ('p_rim_R', 'P_RIM_R', None, 'kit', None),
    ('p_lobe_R', 'P_LOBE_R', None, 'kit', None),
    ('p_navel_skull', 'P_NAVEL', None, 'kit', None),
    ('p_nipple_R', None, None, 'kit', 'torso_under'),
    ('p_nipple_L', None, None, 'kit', 'torso_under'),
    ('hair_front', 'HAIR_FRONT', None, 'hair', None),
    ('hair_strand', 'HAIR_STRAND', None, 'hair', None),
    ('p_septum', 'P_SEPTUM', None, 'kit', None),
    ('p_brow', 'P_BROW', None, 'kit', None),
    ('p_vamp_R', 'P_VAMP_R', None, 'kit', None),
    ('p_vamp_L', 'P_VAMP_L', None, 'kit', None),
]
wts = np.asarray(Image.open(args.weights).convert('RGBA'))
wsc = H // wts.shape[0]
wfull = cv2.resize(wts, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float64) / 255.0
WCH = ['head', 'breath', 'sway', 'face']

manifest = []
for zi, (name, lname, rmask, group, slot_region) in enumerate(FULL):
    if lname is None:
        manifest.append(dict(name=name, z=zi + 1, slot=True, group=group, region_key=slot_region))
        continue
    r = RANK[lname]
    lo = low_id == r
    up = up_id == r
    if rmask:
        lo &= skin_regions[rmask]
        up &= skin_regions[rmask]
    rgba = np.zeros((H, W, 4), np.uint8)
    rgba[lo, :3] = low_rgb[lo]
    rgba[lo, 3] = 255
    rgba[up, :3] = up_rgb[up]
    rgba[up, 3] = up_a[up]
    assert not (lo & up).any()
    nzm = rgba[..., 3] > 0
    ys, xs = np.nonzero(nzm)
    bbox = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
    fn = f'{zi + 1:02d}_{name}.png'
    Image.fromarray(rgba, 'RGBA').save(OUT + '/' + fn, compress_level=9)
    a = rgba[..., 3].astype(np.float64) / 255.0
    wmean = {WCH[c]: round(float((wfull[..., c] * a).sum() / a.sum()), 3) for c in range(4)}
    rec = dict(name=name, z=zi + 1, file=fn, group=group, label=lname, box=bbox,
               opaque_px=int((rgba[..., 3] == 255).sum()), soft_px=int(((rgba[..., 3] > 0) & (rgba[..., 3] < 255)).sum()),
               md5=hashlib.md5(open(OUT + '/' + fn, 'rb').read()).hexdigest(),
               weights=[k for k, v in wmean.items() if v >= 0.05], weight_mean=wmean)
    if lname in FACE_P:
        crop = rgba[bbox[1]:bbox[3], bbox[0]:bbox[2]]
        Image.fromarray(crop, 'RGBA').save(f'{OUT}/face/{name}.png', compress_level=9)
        al = crop[..., 3].astype(np.float64) / 255.0
        v = crop[..., :3].astype(np.float64).mean(2)
        w = al * np.clip((110 - v) / 110, 0, 1)
        if lname == 'P_SEPTUM':
            w = al * np.clip((np.abs(crop[..., :3].astype(np.float64) - 128).max(2) + 1) / 128, 0, 1)
        ly, lx = np.mgrid[0:crop.shape[0], 0:crop.shape[1]]
        piv = [float((w * lx).sum() / w.sum()), float((w * ly).sum() / w.sum())]
        rec['face'] = dict(sprite=f'face/{name}.png', size=[int(crop.shape[1]), int(crop.shape[0])],
                           pivot=[round(piv[0], 2), round(piv[1], 2)],
                           neutral_anchor=[round(bbox[0] + piv[0], 2), round(bbox[1] + piv[1], 2)],
                           pivot_def='darkness-weighted centroid' if lname != 'P_SEPTUM' else 'metal-weighted centroid',
                           md5=hashlib.md5(open(f'{OUT}/face/{name}.png', 'rb').read()).hexdigest())
        rec['refill_box'] = refill_stats[lname]['box']
    manifest.append(rec)

# ------------------------------------------------------------------------------------------------ slot regions
def save_region(name, m):
    Image.fromarray(u8(m) * 255, 'L').save(f'{OUT}/regions/{name}.png', compress_level=9)
    ys, xs = np.nonzero(m)
    return dict(file=f'regions/{name}.png', box=[int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1],
                px=int(m.sum()))


def opaque_of(r):
    return (low_id == RANK[r]) | ((up_id == RANK[r]) & (up_a > 0))


regions = {}
regions['neck_under'] = save_region('neck_under', opaque_of('CHOKER'))
regions['hands_under_R'] = save_region('hands_under_R', opaque_of('GLOVES_R'))
regions['hands_under_L'] = save_region('hands_under_L', opaque_of('GLOVES_L'))
regions['tips_R'] = save_region('tips_R', opaque_of('NAILS_R'))
regions['tips_L'] = save_region('tips_L', opaque_of('NAILS_L'))
regions['navel_under'] = save_region('navel_under', opaque_of('P_NAVEL'))
regions['torso_under'] = save_region('torso_under', opaque_of('TEE') | opaque_of('PRINT'))
regions['lower_full'] = save_region('lower_full', opaque_of('JEANS') | opaque_of('BOOTS_R') | opaque_of('BOOTS_L'))
regions['feet_R'] = save_region('feet_R', opaque_of('BOOTS_R'))
regions['feet_L'] = save_region('feet_L', opaque_of('BOOTS_L'))
for n in ('P_HELIX_L', 'P_MIDHOOP_L', 'P_LOBE_L', 'P_RIM_R', 'P_LOBE_R'):
    regions[pname(n, 'ear_under_')] = save_region(pname(n, 'ear_under_'), opaque_of(n))
for n in FACE_P:
    regions[pname(n, 'skin_under_')] = save_region(pname(n, 'skin_under_'), refill[n])
# hair zones for later dye work: 1 white, 2 black, 3 crimson (rig masks), inside the hair layers
hz = np.zeros((H, W), np.uint8)
hair_px = opaque_of('HAIR_FRONT') | opaque_of('HAIR_BACK') | opaque_of('HAIR_STRAND')
for v, mname in ((1, 'hair_white'), (2, 'hair_black'), (3, 'hair_crimson')):
    mm = np.asarray(Image.open(BX['rig_masks_dir'] + f'/{mname}.png')) > 127
    hz[mm & hair_px] = v
hz[hair_px & (hz == 0)] = 1
Image.fromarray(hz, 'L').save(f'{OUT}/regions/hair_zones.png', compress_level=9)

json.dump(dict(stats=stats, refill=refill_stats), open(args.work + '/split_stats.json', 'w'), indent=1)
json.dump(dict(manifest=manifest, regions=regions), open(args.work + '/split_manifest.json', 'w'), indent=1)
print(json.dumps(stats))
print(json.dumps(refill_stats))

# ------------------------------------------------------------------------------------------------ layers.json
for rec in manifest:
    if rec.get('slot'):
        rk = rec.pop('region_key')
        if rk:
            rec['region'] = regions[rk]['file']
            rec['region_box'] = regions[rk]['box']
UNDER = {  # what each removable piece reveals; status slot | built | passed (only passed lets the piece come off)
    'neck_under': dict(parts=['skin_neck_under'], status='slot'),   # choker_shadow is the choker's own part and leaves with it
    'hands_under_R': dict(parts=['skin_hands_under_R'], status='slot'),
    'hands_under_L': dict(parts=['skin_hands_under_L'], status='slot'),
    'tips_R': dict(parts=['skin_tips_R'], status='slot'),
    'tips_L': dict(parts=['skin_tips_L'], status='slot'),
    'navel_under': dict(parts=['skin_navel_under'], status='slot'),
    'torso_under': dict(parts=['skin_torso_under', 'p_nipple_R', 'p_nipple_L'], status='slot'),
    'lower_full': dict(parts=['skin_lower_full', 'underwear'], status='slot', rule='skin_lower_full is drawn only with underwear drawn over it'),
    'socks_R': dict(parts=['socks_R', 'jeans_ankles_R'], status='slot'),
    'socks_L': dict(parts=['socks_L', 'jeans_ankles_L'], status='slot'),
    'feet_R': dict(parts=['skin_feet_R'], status='slot'),
    'feet_L': dict(parts=['skin_feet_L'], status='slot'),
    'ear_under_helix_L': dict(parts=['skin_ear_under_helix_L'], status='slot'),
    'ear_under_midhoop_L': dict(parts=['skin_ear_under_midhoop_L'], status='slot'),
    'ear_under_lobe_L': dict(parts=['skin_ear_under_lobe_L'], status='slot'),
    'ear_under_rim_R': dict(parts=['skin_ear_under_rim_R'], status='slot'),
    'ear_under_lobe_R': dict(parts=['skin_ear_under_lobe_R'], status='slot'),
}
for n in FACE_P:
    k = pname(n, 'skin_under_')
    UNDER[k] = dict(parts=['skin_head'], status='built', region=regions[k]['file'],
                    note='refilled skin inside skin_head (quadratic fit on the skin ring around the piece); its gate has not run')
for k, v in UNDER.items():
    v.setdefault('gate', None)
ITEMS = {
    'choker_plain': dict(zone='neck', level=1, parts=['choker', 'choker_shadow'], reveals=['neck_under']),
    'tee_erase': dict(zone='torso', level=2, parts=['tee', 'tee_print', 'tee_impression'], reveals=['torso_under']),
    'undershirt_black': dict(zone='torso', level=1, parts=['undershirt'], reveals=['torso_under'], worn_day0=False),
    'jeans_ripped': dict(zone='legs', level=3, parts=['jeans', 'jeans_ankles_R', 'jeans_ankles_L'], reveals=['lower_full'],
                         opts=dict(fly=dict(shut=[], open=['jeans_fly_open']))),
    'briefs_black': dict(zone='legs', level=1, parts=['underwear'], reveals=['lower_full'], worn_day0=True),
    'boots_combat': dict(zone='feet', level=2, sides=dict(R=['boots_R'], L=['boots_L']), reveals=['socks_R', 'socks_L']),
    'socks_black': dict(zone='feet', level=1, sides=dict(R=['socks_R'], L=['socks_L']), reveals=['feet_R', 'feet_L']),
    'gloves_fingerless': dict(zone='hands', level=1, sides=dict(R=['gloves_R'], L=['gloves_L']), reveals=['hands_under_R', 'hands_under_L']),
    'nails_black': dict(zone='nails', level=1, sides=dict(R=['nails_R'], L=['nails_L']), reveals=['tips_R', 'tips_L']),
    'p_helix_L': dict(zone='ears', parts=['p_helix_L'], reveals=['ear_under_helix_L']),
    'p_midhoop_L': dict(zone='ears', parts=['p_midhoop_L'], reveals=['ear_under_midhoop_L']),
    'p_lobe_L': dict(zone='ears', parts=['p_lobe_L'], reveals=['ear_under_lobe_L']),
    'p_rim_R': dict(zone='ears', parts=['p_rim_R'], reveals=['ear_under_rim_R']),
    'p_lobe_R': dict(zone='ears', parts=['p_lobe_R'], reveals=['ear_under_lobe_R']),
    'p_navel_skull': dict(zone='navel', parts=['p_navel_skull'], reveals=['navel_under']),
    'p_septum': dict(zone='face', face=True, parts=['p_septum'], reveals=['skin_under_septum']),
    'p_brow': dict(zone='face', face=True, parts=['p_brow'], reveals=['skin_under_brow']),
    'p_vamp_R': dict(zone='face', face=True, parts=['p_vamp_R'], reveals=['skin_under_vamp_R']),
    'p_vamp_L': dict(zone='face', face=True, parts=['p_vamp_L'], reveals=['skin_under_vamp_L']),
}
USUAL = ['choker_plain', 'tee_erase', 'jeans_ripped', 'briefs_black', 'gloves_fingerless', 'nails_black', 'socks_black',
         'boots_combat', 'p_septum', 'p_brow', 'p_vamp_R', 'p_vamp_L', 'p_helix_L', 'p_midhoop_L', 'p_lobe_L', 'p_rim_R',
         'p_lobe_R', 'p_navel_skull']
item_of = {}
for it, v in ITEMS.items():
    for pn in v.get('parts', []) + sum(v.get('sides', {}).values(), []):
        item_of.setdefault(pn, it)
for rec in manifest:
    it = item_of.get(rec['name'])
    rec['item'] = it
    covers = list(ITEMS[it]['reveals']) if it else []
    rec['covers'] = covers
    rec['removable'] = bool(it) and all(UNDER[c]['status'] == 'passed' for c in covers)
    if rec['name'] in ('boots_R', 'gloves_R', 'nails_R', 'boots_L', 'gloves_L', 'nails_L'):
        side = rec['name'][-1]
        rec['covers'] = [c for c in covers if c.endswith('_' + side)]
        rec['removable'] = all(UNDER[c]['status'] == 'passed' for c in rec['covers'])
base_md5 = hashlib.md5(open(args.jpg, 'rb').read()).hexdigest()
LJ = dict(
    v=1,
    base=dict(file='body.jpg', md5=base_md5),
    frame=[W, H],
    bg=[int(v) for v in BGC],
    alpha='straight; compose bottom to top with normal alpha (premultiply in the shader, blend ONE, ONE_MINUS_SRC_ALPHA)',
    weights=dict(file='weights.png', channels=dict(R='head', G='breath', B='sway', A='face'),
                 note='the composite is warped as one picture through the rig mesh; weights lists the channels that move each part (mean >= 0.05 over its alpha)'),
    order=[r['name'] for r in manifest],
    parts=manifest,
    items=ITEMS,
    under=UNDER,
    usual=USUAL,
    day0=dict(worn=USUAL, opts=dict(jeans_ripped=dict(fly='shut'))),
    lowest_drawn='underwear',
    face_canvas=dict(parts=[pname(n, 'p_') for n in FACE_P], draw='after the viseme, before hair_front.png, once each at full opacity, at the blended anchor',
                     plates='stud-free plates and visemes, the face-canvas sprite set (cut from the neutral plate) and the per-plate and per-viseme anchors: plates_fix/ (tools/studs.py)'),
)
json.dump(LJ, open(OUT + '/layers.json', 'w'), indent=1)
