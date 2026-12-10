"""Method F = method E (trial_E/code/run_E.py) applied to the whole figure, with the fixes from round 1.
Same pipeline as E: original low band + Venice high band gated to the original's own edges, local-range clamp,
metal rebuilt from measured geometry, original outline band and background.
Changes from E:
  - Venice source: the 8 full-figure tiles (master_work/venice), not trial B's 5 crops;
  - Venice is also gated by the original's local contrast (no Venice detail on faint skin shading: streaks);
  - metal: f_parts.metal_f (halo inpainted from outside only, wider halo on skin, highlight capped at the art's own);
  - right wrist cuff measured (2 studs, 2 side spikes);
  - outline band: crisp two-colour re-render in place (same position and width);
  - 1x: area downscale of the 2x, held to within K of the original per pixel (see one_x)."""
import sys, os, json, time, numpy as np, cv2
from scipy import ndimage as ndi
CL = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean'
MW = CL + '/master_work'
sys.path.insert(0, MW + '/code'); sys.path.insert(0, CL + '/trial_D/code'); sys.path.insert(0, CL + '/trial_C/code')
from c_base import lum, clamped_up
from c_outline import full_masks
import run_C
from d_models import run as model
from d_parts import up2, ss
from run_D import items_for, box_map, NO_CUGAN
from f_parts import metal_f, crisp_band, item_bbox

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
FIN = S + '/new_body/detail/mouth/final_{}.png'
P = dict(sig=1.6, gate_px=1, canny=(10, 30), clampk=7, bfade=12, metal_keep=4, soft_zone_w=0.5,
         agree_sig=3.0, agree_tol=(6, 16),
         contrast=(16, 32),   # new: 1x local range (5x5) below 16 gets no Venice detail, full from 32
         band_r=4, k1x=0.65)
PLAN = json.load(open(MW + '/venice/plan.json'))

# ---------------------------------------------------------------- metal items (final 1x coords)
RCUFF = [dict(name='right cuff stud upper (A2)', kind='sphere', c=(1535.3, 1199.3), rx=8.4, ry=8.1, trust=1.5, halo=2),
         dict(name='right cuff stud lower (A2)', kind='sphere', c=(1493.2, 1228.6), rx=8.3, ry=8.4, trust=1.5, halo=2),
         dict(name='right cuff side spike R (A2)', kind='tri', pts=[(1548.0, 1171.5), (1566.0, 1176.0), (1555.0, 1187.0)], halo=2),
         dict(name='right cuff side spike L (A2)', kind='tri', pts=[(1461.0, 1240.0), (1471.0, 1250.0), (1456.0, 1257.0)], halo=2)]
SKIN_ITEMS = ('brow stud', 'nose hoop', 'navel ring', 'navel ring bead', 'navel top ball')


def all_items():
    seen = {}; out = []
    for key in run_C.CFG:
        for it in items_for(key):
            if it['name'] in seen: continue
            seen[it['name']] = 1
            if it['name'].startswith('navel ring ('): it['halo'] = 7
            elif it['name'].split(' (')[0] in SKIN_ITEMS: it.setdefault('halo', 5)
            else: it.setdefault('halo', 4)
            out.append(it)
    for it in RCUFF:
        it = dict(it); it['src'] = 'cugan'; out.append(it)
    return out
ITEMS = all_items()


# ---------------------------------------------------------------- Venice tiles
_RAW = {}
def raw_tile(i, variant=None):
    k = (i, variant)
    if k not in _RAW:
        p = f'{MW}/venice/raw_t{i}_2x.png' if variant is None or i != 0 else f'{MW}/venice/raw_v_{variant}_t0_2x.png'
        _RAW[k] = cv2.imread(p, cv2.IMREAD_UNCHANGED)[:, :, :3][:, :, ::-1].astype(np.float32)
    return _RAW[k]


def venice_window(wx0, wy0, h, w, variant=None):
    acc = np.zeros((2 * h, 2 * w, 3), np.float32); wsum = np.zeros((2 * h, 2 * w), np.float32)
    f = P['bfade']
    for i, (tx0, ty0, tx1, ty1) in enumerate(PLAN['tiles']):
        ix0, iy0, ix1, iy1 = max(tx0, wx0), max(ty0, wy0), min(tx1, wx0 + w), min(ty1, wy0 + h)
        if ix0 >= ix1 or iy0 >= iy1: continue
        raw = raw_tile(i, variant); Ht, Wt = raw.shape[:2]
        m = np.zeros((Ht, Wt), np.float32); m[f:Ht - f, f:Wt - f] = 1
        m = cv2.GaussianBlur(m, (0, 0), f / 3)
        # at the image border there is no tile seam: no fade there
        sy, sx = slice(2 * (iy0 - ty0), 2 * (iy1 - ty0)), slice(2 * (ix0 - tx0), 2 * (ix1 - tx0))
        dy, dx = slice(2 * (iy0 - wy0), 2 * (iy1 - wy0)), slice(2 * (ix0 - wx0), 2 * (ix1 - wx0))
        acc[dy, dx] += raw[sy, sx] * m[sy, sx, None]; wsum[dy, dx] += m[sy, sx]
    V = acc / np.maximum(wsum, 1e-4)[..., None]
    return V, np.clip(wsum, 0, 1)


# ---------------------------------------------------------------- one window
def build(fin, wx0, wy0, wx1, wy1, bg_full, core_full, variant=None, keep_maps=False):
    win = fin[wy0:wy1, wx0:wx1]; h, w = win.shape[:2]
    O2 = cv2.resize(win, (2 * w, 2 * h), interpolation=cv2.INTER_LANCZOS4)
    bg1 = bg_full[wy0:wy1, wx0:wx1]; core1 = core_full[wy0:wy1, wx0:wx1]
    if bg1.all():
        return O2, {}
    ref = clamped_up(win, 2)
    Bv, bw = venice_window(wx0, wy0, h, w, variant)
    s = P['sig']
    lowO = cv2.GaussianBlur(O2, (0, 0), s); hiO = O2 - lowO
    hiB = Bv - cv2.GaussianBlur(Bv, (0, 0), s)
    L1 = lum(win)
    e1 = cv2.Canny(np.clip(L1, 0, 255).astype(np.uint8), *P['canny']) > 0
    g1 = ndi.binary_dilation(e1, structure=np.ones((3, 3)), iterations=P['gate_px'])
    k5 = np.ones((5, 5), np.uint8)
    rng1 = cv2.dilate(L1.astype(np.float32), k5) - cv2.erode(L1.astype(np.float32), k5)
    con1 = ss(rng1, *P['contrast'])
    gate = np.clip(cv2.GaussianBlur(up2((g1 * con1).astype(np.float32), cv2.INTER_NEAREST), (0, 0), 0.8), 0, 1)
    band1 = ndi.binary_dilation(core1, iterations=1) | (bg1 & ~ndi.binary_erosion(bg1, iterations=1)) | bg1
    band2 = np.clip(cv2.GaussianBlur(up2(band1.astype(np.float32), cv2.INTER_NEAREST), (0, 0), 1.0), 0, 1)
    # metal items in this window
    its = []
    for it in ITEMS:
        bx0, by0, bx1, by1 = item_bbox(it)
        if bx1 > wx0 + 2 and bx0 < wx1 - 2 and by1 > wy0 + 2 and by0 < wy1 - 2: its.append(it)
    if its:
        # models only on the items' own box (+20 px), to keep memory low; zeros elsewhere are never read
        bb = np.array([item_bbox(it) for it in its], float)
        ax0 = int(max(np.floor(bb[:, 0].min()) - 20 - wx0, 0)); ay0 = int(max(np.floor(bb[:, 1].min()) - 20 - wy0, 0))
        ax1 = int(min(np.ceil(bb[:, 2].max()) + 20 - wx0, w)); ay1 = int(min(np.ceil(bb[:, 3].max()) + 20 - wy0, h))
        w8 = np.clip(win[ay0:ay1, ax0:ax1], 0, 255).astype(np.uint8)
        srcs = {}
        for nm in ('cugan', 'swin'):
            full = np.zeros((2 * h, 2 * w, 3), np.float32)
            full[2 * ay0:2 * ay1, 2 * ax0:2 * ax1] = model(nm, w8)[0]
            srcs[nm] = full
        _, _, mzone0, _ = metal_f(O2, ref, srcs, its, wx0, wy0)
        mz = ndi.binary_dilation(ndi.binary_fill_holes(mzone0) | mzone0, iterations=P['metal_keep'])
        mz2 = np.clip(cv2.GaussianBlur(mz.astype(np.float32), (0, 0), 1.0), 0, 1)
    else:
        mz2 = np.zeros((2 * h, 2 * w), np.float32)
    dl = np.abs(lum(cv2.GaussianBlur(Bv, (0, 0), P['agree_sig'])) - lum(cv2.GaussianBlur(O2, (0, 0), P['agree_sig'])))
    a0, a1 = P['agree_tol']
    agree = cv2.erode(np.clip((a1 - dl) / (a1 - a0), 0, 1), np.ones((5, 5), np.uint8))
    soft = up2(box_map(NO_CUGAN, wx0, wy0, h, w))
    wB = (gate * agree * (1 - (1 - P['soft_zone_w']) * soft) * bw * (1 - band2) * (1 - mz2))[..., None]
    X = lowO + wB * hiB + (1 - wB) * hiO
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (P['clampk'], P['clampk']))
    X = np.clip(X, cv2.erode(O2, k), cv2.dilate(O2, k))
    if its:
        M, infos, mzone, malpha = metal_f(X, ref, srcs, its, wx0, wy0)
    else:
        M, infos, malpha = X, [], np.zeros((2 * h, 2 * w), np.float32)
    keepO = (band2 * (1 - np.clip(malpha * 2, 0, 1)))[..., None]
    out = M * (1 - keepO) + O2 * keepO
    # outline band: crisp re-render in place (band + 1 px each side at 1x), not over metal
    bz1 = ndi.binary_dilation(band1 & ~ndi.binary_erosion(bg1, iterations=3), iterations=2)
    bz2 = np.clip(cv2.GaussianBlur(up2(bz1.astype(np.float32), cv2.INTER_NEAREST), (0, 0), 0.7), 0, 1) * (1 - np.clip(malpha * 2, 0, 1))
    out, bg_gate = crisp_band(out, ref, bz2, P['band_r'])
    maps = dict(venice_w=wB[..., 0], band_gate=bg_gate, metal_alpha=malpha) if keep_maps else {}
    return np.clip(out, 0, 255), maps


def one_x(out2, orig1, k=None):
    """1x master: area downscale of the 2x, held to the original by factor k (1 = plain downscale)."""
    k = P['k1x'] if k is None else k
    h, w = out2.shape[0] // 2, out2.shape[1] // 2
    d = cv2.resize(out2.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)
    return orig1 + k * (d - orig1)


# ---------------------------------------------------------------- whole image
def build_full(fin, bg_full, core_full, core=384, pad=32, region=None, variant=None, log=None, ckdir=None):
    if ckdir: os.makedirs(ckdir, exist_ok=True)
    H1, W1 = fin.shape[:2]
    out = np.zeros((2 * H1, 2 * W1, 3), np.uint8) if region is None else None
    rx0, ry0, rx1, ry1 = region or (0, 0, W1, H1)
    res = {}
    for y0 in range(ry0, ry1, core):
        for x0 in range(rx0, rx1, core):
            x1, y1 = min(x0 + core, rx1), min(y0 + core, ry1)
            wx0, wy0, wx1, wy1 = max(x0 - pad, 0), max(y0 - pad, 0), min(x1 + pad, W1), min(y1 + pad, H1)
            t = time.time()
            ck = f'{ckdir}/{variant or "base"}_{x0}_{y0}_{x1}_{y1}.png' if ckdir else None
            if ck and os.path.exists(ck):
                piece = cv2.imread(ck)[:, :, ::-1]
            else:
                o, _ = build(fin, wx0, wy0, wx1, wy1, bg_full, core_full, variant)
                cx0, cy0 = 2 * (x0 - wx0), 2 * (y0 - wy0)
                piece = np.round(o[cy0:cy0 + 2 * (y1 - y0), cx0:cx0 + 2 * (x1 - x0)]).astype(np.uint8)
                if ck: cv2.imwrite(ck, piece[:, :, ::-1])
                del o
            if out is not None: out[2 * y0:2 * y1, 2 * x0:2 * x1] = piece
            else: res[(x0, y0, x1, y1)] = piece
            if log: print(f'window {x0},{y0} {time.time() - t:.1f}s', file=log, flush=True)
    if out is None:
        out = np.zeros((2 * (ry1 - ry0), 2 * (rx1 - rx0), 3), np.uint8)
        for (x0, y0, x1, y1), p in res.items():
            out[2 * (y0 - ry0):2 * (y1 - ry0), 2 * (x0 - rx0):2 * (x1 - rx0)] = p
    return out
