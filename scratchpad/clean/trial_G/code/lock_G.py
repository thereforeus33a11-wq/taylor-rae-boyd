"""Trial G, local lock step: puts the pod's guided redraw back onto the original's colour and shape.
  python3 lock_G.py <option> [keys...]      option: G1, G2 (edge gate) or GE (G2's redraw through E's agreement gate)
Per crop window (trial E's window, 2x grid):
 1. low band (Gaussian sigma 1.6 at 2x) = the original (Lanczos 2x of final_E2_MB), always;
 2. high band = the redraw's only where the original has a faint edge within 1 px at 1x (Canny 10/30, E's gate);
    GE also needs E's agreement (local mean within 6-16 levels, eroded 5 px) and halves the weight in trial A's
    very soft zones (tee hem, belt-top skin side, navel surround), exactly as E;
 3. flat paint (off the gate): the cleaner of the two high bands (the redraw's where it carries less energy than the
    original's blocking AND its fine local mean agrees with the original's), so blocking goes but no freckle,
    crease or shading step is dropped or added;
 4. no halos: clamp to the original's local 7x7 range (2x);
 5. metal: C's measured geometry; interiors = the original's own shading, edge-preserving smoothed (no blotches:
    D's model interiors were the blotch source), pushed out to the clean edge; the art's own highlight shapes with
    a crisp edge and the same total light (D's highlight step);
 6. outline band + background: C's regenerated outline (flat grey 170 band, anti-aliased; background grain of the
    art), with its outer edge re-fitted to the original's own outer edge (C's fixed 5 px offset is what failed IoU).
Outputs trial_G/<option>/<key>_2x.png and _1x.png (area), stages in trial_G/stages/<option>/."""
import sys, os, json, time, numpy as np, cv2
from scipy import ndimage as ndi
CL = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean'
sys.path.insert(0, CL + '/trial_D/code'); sys.path.insert(0, CL + '/trial_C/code')
from c_base import lum, clamped_up
from c_outline import full_masks
import run_C
from d_parts import metal, up2
from run_D import items_for, box_map, NO_CUGAN

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
G = CL + '/trial_G'
PAD = 24
BOX = run_C.BOX
KEYS = ['c1_face', 'c2_ears_choker', 'c3_hand_cuff', 'c4_belt_navel_hem', 'c5_boot_jeanshem']
P = dict(sig=1.6, gate_px=1, canny=(10, 30), clampk=7, metal_keep=4, soft_zone_w=0.5,
         agree_sig=3.0, agree_tol=(6, 16),
         flat_sig=2.0, flat_band_sig=4.0, fine_sig=1.2, fine_tol=(4, 8),      # flat-paint clean: energy window, fine agreement
         metal_bilat=(7, 18.0, 2.5, 2), metal_smooth=0.5,  # edge-preserving smooth of the original metal interiors
         band_grey=170.0, mid=91.0, band_max2=16, edge_ramp=1.3)          # outline: grey, outer-edge threshold, max band reach (2x)
SRC = {'G1': 'G1', 'G2': 'G2', 'GE': 'G2'}


def ss(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def outline_refit(X2, win1, bg1, core1, fig_extra2, seed=0):
    """C's regenerated outline (outline_composite), with the band's OUTER edge taken from the original's own edge
    (sub-pixel: the original's luminance upsampled and cut at the bg/band midpoint) instead of a fixed 5 px offset."""
    h, w = bg1.shape; H, W = 2 * h, 2 * w; Ss = 4
    F1 = (~bg1 & ~core1)
    # specks only (C's binary opening also deleted the thin ink rims of the hoops where they sit in the band)
    lab, n = ndi.label(F1); sz = ndi.sum(F1, lab, range(1, n + 1)) if n else []
    Fb = np.isin(lab, np.where(np.array(sz) >= 6)[0] + 1) if n else F1
    F1s = ndi.gaussian_filter(Fb.astype(np.float32), 0.7)
    F8o = cv2.resize(F1s, (W * Ss, H * Ss), interpolation=cv2.INTER_CUBIC) > 0.5
    L1 = ndi.gaussian_filter(lum(win1.astype(np.float32)), 0.4)
    L8 = cv2.resize(L1, (W * Ss, H * Ss), interpolation=cv2.INTER_CUBIC)
    d = ndi.distance_transform_edt(~F8o) / Ss
    U8 = F8o | ((L8 > P['mid']) & (d <= P['band_max2']))
    lab, n = ndi.label(U8); keep = np.unique(lab[F8o]); U8 = np.isin(lab, keep[keep > 0])
    # rebuilt metal belongs to the figure, but never past the original's own outer edge
    m8 = cv2.resize(fig_extra2.astype(np.float32), (W * Ss, H * Ss), interpolation=cv2.INTER_CUBIC) > 0.5
    F8 = F8o | (m8 & U8)
    af = cv2.resize(F8.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)
    au = cv2.resize(U8.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)
    a_band = np.clip(au - af, 0, 1); a_bg = 1 - au
    rng = np.random.default_rng(seed)
    v = bg1 & ndi.binary_erosion(bg1, iterations=1)
    mu = win1[v].mean(0) if v.any() else np.array([12.75] * 3); sd = win1[v][:, 0].std() if v.any() else 1.26
    syn1 = np.clip(mu[None, None] + rng.normal(0, sd, (h, w)).astype(np.float32)[..., None], 0, 255)
    bgsrc1 = np.where(v[..., None], win1, syn1).astype(np.float32)
    bg2 = cv2.resize(bgsrc1, (W, H), interpolation=cv2.INTER_NEAREST)
    trusted = cv2.resize(ndi.binary_erosion(Fb, iterations=1).astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST) > 0
    trusted &= af > 0.99; trusted |= (fig_extra2 > 0.5)
    _, (iy, ix) = ndi.distance_transform_edt(~trusted, return_indices=True)
    Xe = np.where(trusted[..., None], X2, X2[iy, ix])
    out = bg2 * a_bg[..., None] + P['band_grey'] * a_band[..., None] + Xe * af[..., None]
    return out, dict(af=af, a_band=a_band, a_bg=a_bg)


def outline_regen(X2, win1, bg1, core1, malpha, seed=0):
    """The regenerated outline used by G (C's idea, rebuilt so it keeps the silhouette and the hoops' ink rims):
    - band = flat grey 170 (C's colour) over the original's pure band pixels and out to the outer edge;
    - outer edge = a crisp anti-aliased edge (about 1 px ramp at 2x) placed at the original's own sub-pixel edge
      (the bg/band midpoint of the original's luminance), so silhouette and IoU stay the original's;
    - background = the art's own grain at its 1x grain size (C), synthesised where the band used to be;
    - rebuilt metal and any figure line work that sits in the band stay on top (C's step put flat grey over them)."""
    h, w = bg1.shape; H, W = 2 * h, 2 * w
    up = lambda m: cv2.resize(m.astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST)
    L2 = ndi.gaussian_filter(lum(cv2.resize(win1, (W, H), interpolation=cv2.INTER_LANCZOS4)), 0.6)
    gy, gx = np.gradient(L2); g = np.hypot(gx, gy) + 1e-3
    a_sd = np.clip(0.5 + (L2 - P['mid']) / (g * P['edge_ramp']), 0, 1)       # signed-distance coverage
    bg2 = up(bg1) > 0.5
    edge_zone = ndi.binary_dilation(bg2, iterations=3) & ndi.binary_dilation(~bg2, iterations=3)
    lab, _ = ndi.label(L2 < P['mid']); ids = np.unique(lab[ndi.binary_erosion(bg2, iterations=2)])
    bgside = np.isin(lab, ids[ids > 0])          # dark pixels joined to the background (not ink inside the band)
    a_out = np.where(edge_zone, np.where(bgside | ndi.binary_dilation(bgside, iterations=1), a_sd, 1.0),
                     (~bg2).astype(np.float32))
    # band fill: pixels that are band grey in the original (soft weight), plus the outer edge zone; never metal
    O2 = cv2.resize(win1, (W, H), interpolation=cv2.INTER_LANCZOS4)
    greyish = np.clip(1 - (np.abs(O2 - P['band_grey']).max(-1) - 12) / 18, 0, 1) * up(ndi.binary_dilation(core1, iterations=2))
    band = np.maximum(ndi.gaussian_filter(greyish, 0.5), edge_zone.astype(np.float32) * (L2 > 45))
    band = np.clip(band * (1 - np.clip(malpha * 1.5, 0, 1)), 0, 1)
    Y = X2 * (1 - band[..., None]) + P['band_grey'] * band[..., None]
    rng = np.random.default_rng(seed)
    v = bg1 & ndi.binary_erosion(bg1, iterations=1)
    mu = win1[v].mean(0) if v.any() else np.array([12.75] * 3); sd = win1[v][:, 0].std() if v.any() else 1.26
    syn1 = np.clip(mu[None, None] + rng.normal(0, sd, (h, w)).astype(np.float32)[..., None], 0, 255)
    bgs = cv2.resize(np.where(v[..., None], win1, syn1).astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST)
    out = bgs * (1 - a_out[..., None]) + Y * a_out[..., None]
    return out, dict(a_band=band * a_out, a_out=a_out)


def metal_src(O2):
    """The original's own metal shading without its blocking: repeated small bilateral filter (2x)."""
    d, sc, sp, n = P['metal_bilat']
    X = O2.astype(np.float32)
    for _ in range(n):
        X = cv2.bilateralFilter(X, d, sc, sp)
    return X


def build(key, opt, fin, bg_full, core_full):
    x0, y0, x1, y1 = BOX[key]; H1, W1 = fin.shape[:2]
    wx0, wy0, wx1, wy1 = max(x0 - PAD, 0), max(y0 - PAD, 0), min(x1 + PAD, W1), min(y1 + PAD, H1)
    win = fin[wy0:wy1, wx0:wx1]; h, w = win.shape[:2]
    O2 = cv2.resize(win, (2 * w, 2 * h), interpolation=cv2.INTER_LANCZOS4)
    ref = clamped_up(win, 2)
    R = cv2.imread(f'{G}/work/out/{SRC[opt]}/{key}_redraw2x.png')[:, :, ::-1].astype(np.float32)
    assert R.shape == O2.shape, (R.shape, O2.shape)
    s = P['sig']
    lowO = cv2.GaussianBlur(O2, (0, 0), s); hiO = O2 - lowO
    hiR = R - cv2.GaussianBlur(R, (0, 0), s)
    # gate: original faint edge within 1 px (1x)
    e1 = cv2.Canny(np.clip(lum(win), 0, 255).astype(np.uint8), *P['canny']) > 0
    g1 = ndi.binary_dilation(e1, structure=np.ones((3, 3)), iterations=P['gate_px'])
    gate = np.clip(cv2.GaussianBlur(up2(g1.astype(np.float32), cv2.INTER_NEAREST), (0, 0), 0.8), 0, 1)
    # outline band + background zone (redraw kept out; regenerated outline goes on top)
    bg1 = bg_full[wy0:wy1, wx0:wx1]; core1 = core_full[wy0:wy1, wx0:wx1]
    band1 = ndi.binary_dilation(core1, iterations=1) | (bg1 & ~ndi.binary_erosion(bg1, iterations=1)) | bg1
    band2 = np.clip(cv2.GaussianBlur(up2(band1.astype(np.float32), cv2.INTER_NEAREST), (0, 0), 1.0), 0, 1)
    items = items_for(key)
    Ms = metal_src(O2)
    for it in items:
        it['src'] = 'cugan'; it['smooth'] = P['metal_smooth']
    srcs = {'cugan': Ms, 'swin': Ms}
    if items:
        _, _, mzone0, _ = metal(O2, ref, srcs, items, wx0, wy0)
        mz = ndi.binary_dilation(ndi.binary_fill_holes(mzone0) | mzone0, iterations=P['metal_keep'])
        mz2 = np.clip(cv2.GaussianBlur(mz.astype(np.float32), (0, 0), 1.0), 0, 1)
    else:
        mz2 = np.zeros((2 * h, 2 * w), np.float32)
    wR = gate
    if opt == 'GE':
        dl = np.abs(lum(cv2.GaussianBlur(R, (0, 0), P['agree_sig'])) - lum(cv2.GaussianBlur(O2, (0, 0), P['agree_sig'])))
        a0, a1 = P['agree_tol']
        agree = cv2.erode(np.clip((a1 - dl) / (a1 - a0), 0, 1), np.ones((5, 5), np.uint8))
        soft = up2(box_map(NO_CUGAN, wx0, wy0, h, w))
        wR = gate * agree * (1 - (1 - P['soft_zone_w']) * soft)
    else:
        agree = np.ones_like(gate)
    keep_out = (1 - band2) * (1 - mz2)
    wR = wR * keep_out
    # flat paint: off the gate, the cleaner of the two mid+high bands (above sigma 4 at 2x = 1x-scale structure,
    # where the source's JPEG blocking lives), only where the redraw's fine local mean agrees with the original's
    b = P['flat_band_sig']
    mO = O2 - cv2.GaussianBlur(O2, (0, 0), b); mR = R - cv2.GaussianBlur(R, (0, 0), b)
    eO = cv2.GaussianBlur(lum(mO) ** 2, (0, 0), P['flat_sig']); eR = cv2.GaussianBlur(lum(mR) ** 2, (0, 0), P['flat_sig'])
    cleaner = ss((eO - eR) / (eO + 2.0), 0.1, 0.5)
    df = np.abs(lum(cv2.GaussianBlur(R, (0, 0), P['fine_sig'])) - lum(cv2.GaussianBlur(O2, (0, 0), P['fine_sig'])))
    f0, f1 = P['fine_tol']
    fine = cv2.erode(np.clip((f1 - df) / (f1 - f0), 0, 1), np.ones((3, 3), np.uint8))
    wF = (1 - gate) * cleaner * fine * keep_out
    wR3 = np.clip(wR, 0, 1)[..., None]
    X = lowO + wR3 * hiR + (1 - wR3) * hiO + wF[..., None] * (mR - mO)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (P['clampk'], P['clampk']))
    X = np.clip(X, cv2.erode(O2, k), cv2.dilate(O2, k))
    if items:
        M, infos, mzone, malpha = metal(X, ref, srcs, items, wx0, wy0)
    else:
        M, infos, malpha = X, [], np.zeros((2 * h, 2 * w), np.float32)
    out, am = outline_regen(M, win.astype(np.float32), bg1, core1, malpha)
    cx0, cy0 = (x0 - wx0) * 2, (y0 - wy0) * 2
    cut = lambda im: im[cy0:cy0 + (y1 - y0) * 2, cx0:cx0 + (x1 - x0) * 2]
    maps = dict(gate=gate, agree=agree, redraw_w=wR, flat_w=wF, band=am['a_band'], metal_zone=mz2)
    st = dict(redraw=R, split=X, metal=M)
    return cut(np.clip(out, 0, 255)), {a: cut(b) for a, b in st.items()}, {a: cut(b) for a, b in maps.items()}, infos


def save(path_noext, im2):
    out2 = np.round(np.clip(im2, 0, 255)).astype(np.uint8)
    h, w = out2.shape[:2]
    out1 = cv2.resize(out2.astype(np.float32), (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'{path_noext}_2x.png', out2[:, :, ::-1])
    cv2.imwrite(f'{path_noext}_1x.png', np.round(out1).astype(np.uint8)[:, :, ::-1])


if __name__ == '__main__':
    opt = sys.argv[1]; keys = sys.argv[2:] or KEYS
    fin = cv2.imread(S + '/new_body/detail/mouth/final_E2_MB.png')[:, :, ::-1].astype(np.float32)
    bg_full, core_full = full_masks(fin)
    od = f'{G}/{opt}'; sd = f'{G}/stages/{opt}'
    os.makedirs(od, exist_ok=True); os.makedirs(sd, exist_ok=True)
    info = {'params': P, 'source_redraw': SRC[opt]}
    for k in keys:
        t = time.time()
        out, st, maps, infos = build(k, opt, fin, bg_full, core_full)
        save(f'{od}/{k}', out)
        for n, im in st.items():
            cv2.imwrite(f'{sd}/{k}_{n}_2x.png', np.round(np.clip(im, 0, 255)).astype(np.uint8)[:, :, ::-1])
        for n, m in maps.items():
            cv2.imwrite(f'{sd}/{k}_map_{n}.png', np.round(np.clip(m, 0, 1) * 255).astype(np.uint8))
        info[k] = dict(seconds=round(time.time() - t, 1), redraw_share_edges=round(float(maps['redraw_w'].mean()), 3),
                       redraw_share_flat=round(float(maps['flat_w'].mean()), 3), n_items=len(infos))
        print(opt, k, info[k], flush=True)
    if not sys.argv[2:]:
        json.dump(info, open(f'{od}/lock_info.json', 'w'), indent=1)
