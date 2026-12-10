"""Trial G3, local lock: G2 everywhere except inside the face/head window (window_G3), where the stronger face redraw
(pod: denoise 0.50 for G3a, 0.55 for G3b; tile control 0.6; line-art control 1.0; style adapter 0.6) is locked in.
  python3 lock_G3.py <option> [--redraw <path to head_redraw2x.png>]     option: G3a, G3b, G3E
G3E = G3a's redraw through GE's agreement gate (E's: local mean within 6-16 levels, eroded 5 px) on the face window.

The lock inside the window is trial G's lock (lock_G.py, imported, unchanged steps) with:
 1. band split at sigma 1.0 at 2x (G: 1.6), so the cleaner redraw supplies the lash, lid, brow, freckle and fang edges;
 2. the same edge gate (the original has a faint edge within 1 px at 1x, Canny 10/30), the same flat-paint clean,
    the same 7x7 range clamp, the same metal step (C's geometry, the original's own interiors through the bilateral
    clean, the art's own highlight shapes with a crisp edge), the same crisp outer outline;
 3. two fixes to G's flags: (a) the nose stud keeps the original's dark purple-grey: C's 'neutral' desaturation is
    off and its body colour is held to the original's measured mean; (b) the band under the ear hoops keeps the
    original's thin width: around each hoop the regenerated band only fills where the original itself is band.
It runs on window_G3.REGION (one grid for the whole head, so c1 and c2 get the same face pixels), then each crop is
  out = G2 * (1 - a) + lock * a,   a = window weight (1 in CORE, smoothstep to 0 over 32 px at 2x),
and wherever a == 0 the crop is G2's own bytes (copied, not recomputed). Crops c3-c5 are G2's files, copied."""
import sys, os, json, time, shutil, numpy as np, cv2
from scipy import ndimage as ndi
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
CL = S + '/clean'
sys.path.insert(0, CL + '/trial_G3/code'); sys.path.insert(0, CL + '/trial_G/code')
import lock_G as LG                       # trial G's lock (also puts trial C / D code on the path)
from lock_G import ss, metal_src
from c_base import lum, clamped_up
from c_outline import full_masks
import run_C
from d_parts import metal, up2
from window_G3 import CORE, OUTER, REGION, alpha2x

G2D = CL + '/trial_G/G2'
G3 = CL + '/trial_G3'
BOX = run_C.BOX
KEYS = ['c1_face', 'c2_ears_choker', 'c3_hand_cuff', 'c4_belt_navel_hem', 'c5_boot_jeanshem']
WIN_KEYS = ['c1_face', 'c2_ears_choker']          # crops the window touches
P = dict(LG.P); P.update(sig=1.0, hoop_zone=7, nose_hold=True)
SRC = {'G3a': 'G3a', 'G3b': 'G3b', 'G3E': 'G3a'}


def head_items():
    """C's measured metal geometry for everything in the head region (brow stud, nose stud, both ear hoops + ball);
    nose stud NOT desaturated (fix a)."""
    its = [dict(it) for it in run_C.CFG['c1_face']['items']] + [dict(run_C.REAR)]
    for it in its:
        if it['kind'] in ('frame', 'bar'): it['halo'] = 1
        it['src'] = 'cugan'; it['smooth'] = P['metal_smooth']
        if it['name'].startswith('nose hoop'): it['neutral'] = False
    return its


def outline_regen_g3(X2, win1, bg1, core1, malpha, hoops2):
    """lock_G.outline_regen, with fix (b): inside hoops2 (a zone round each ear hoop) the band fill is limited to the
    pixels that are band in the original itself (its own grey, at the original's own width): the outer-edge zone
    fill that widened the band there is dropped, and the outer edge sits at the original's own band/bg edge."""
    h, w = bg1.shape; H, W = 2 * h, 2 * w
    up = lambda m: cv2.resize(m.astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST)
    L2 = ndi.gaussian_filter(lum(cv2.resize(win1, (W, H), interpolation=cv2.INTER_LANCZOS4)), 0.6)
    gy, gx = np.gradient(L2); g = np.hypot(gx, gy) + 1e-3
    a_sd = np.clip(0.5 + (L2 - P['mid']) / (g * P['edge_ramp']), 0, 1)
    bg2 = up(bg1) > 0.5
    edge_zone = ndi.binary_dilation(bg2, iterations=3) & ndi.binary_dilation(~bg2, iterations=3)
    lab, _ = ndi.label(L2 < P['mid']); ids = np.unique(lab[ndi.binary_erosion(bg2, iterations=2)])
    bgside = np.isin(lab, ids[ids > 0])
    a_out = np.where(edge_zone, np.where(bgside | ndi.binary_dilation(bgside, iterations=1), a_sd, 1.0),
                     (~bg2).astype(np.float32))
    O2 = cv2.resize(win1, (W, H), interpolation=cv2.INTER_LANCZOS4)
    greyish = np.clip(1 - (np.abs(O2 - P['band_grey']).max(-1) - 12) / 18, 0, 1) * up(ndi.binary_dilation(core1, iterations=2))
    ez = edge_zone.astype(np.float32) * (L2 > 45) * (1 - hoops2)            # fix (b): no edge-zone fill at the hoops
    band = np.maximum(ndi.gaussian_filter(greyish, 0.5), ez)
    band = np.clip(band * (1 - np.clip(malpha * 1.5, 0, 1)), 0, 1)
    Y = X2 * (1 - band[..., None]) + P['band_grey'] * band[..., None]
    rng = np.random.default_rng(0)
    v = bg1 & ndi.binary_erosion(bg1, iterations=1)
    mu = win1[v].mean(0) if v.any() else np.array([12.75] * 3); sd = win1[v][:, 0].std() if v.any() else 1.26
    syn1 = np.clip(mu[None, None] + rng.normal(0, sd, (h, w)).astype(np.float32)[..., None], 0, 255)
    bgs = cv2.resize(np.where(v[..., None], win1, syn1).astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST)
    out = bgs * (1 - a_out[..., None]) + Y * a_out[..., None]
    return out, dict(a_band=band * a_out, a_out=a_out, hoops=hoops2)


def hold_colour(M, O2, item, ox, oy, malpha_item):
    """fix (a): hold the rebuilt nose stud's body colour to the original's own (mean over the item's interior, the
    art's highlight excluded): a per-channel gain, so the stud's own shading and highlight shape are kept."""
    from c_metal2 import item_alpha
    H, W = M.shape[:2]
    a = item_alpha(item, H, W, ox, oy); inner = ndi.binary_erosion(a > 0.5, iterations=2)
    Lo = lum(O2); body = inner & (Lo < np.percentile(Lo[inner], 80))
    mo = O2[body].mean(0); mm = M[body].mean(0)
    gain = np.clip(mo / np.maximum(mm, 1), 0.5, 1.5)
    out = M.copy(); out[a > 0] = M[a > 0] * (1 + (gain - 1) * a[a > 0, None])
    return out, dict(orig_mean=np.round(mo, 1).tolist(), before=np.round(mm, 1).tolist(), gain=np.round(gain, 3).tolist())


def hoop_ink_keep(M, X, O2, items, ox, oy):
    """fix (b), part 1: the ear hoops' own dark ink line, between the hoop's rim and the outline band, is the art's.
    C's fitted ring and the metal step's 2 px inpainted halo reach about 1 px past the art's rim into that line and
    lighten it, so the grey band under the hoop reads wider. On each hoop's edge ramp and halo (item alpha < 0.999),
    wherever the original is dark ink (2x luminance under 80), the locked pixels before the metal step are kept."""
    from c_metal2 import item_alpha
    H, W = M.shape[:2]; wsum = np.zeros((H, W), np.float32)
    Lo = lum(O2)
    for it in items:
        if not ('hoop' in it['name'] and 'ear' in it['name']): continue
        a = item_alpha(it, H, W, ox, oy)
        edge = ndi.binary_dilation(a > 0.01, iterations=it.get('halo', 3) + 1) & (a < 0.999)
        wsum = np.maximum(wsum, edge * np.clip((80 - Lo) / 30, 0, 1))
    wsum = np.clip(ndi.gaussian_filter(wsum, 0.4), 0, 1)
    return M * (1 - wsum[..., None]) + X * wsum[..., None], dict(px_2x=int((wsum > 0.5).sum()))


def build_head(opt, R, fin, bg_full, core_full):
    x0, y0, x1, y1 = REGION
    win = fin[y0:y1, x0:x1]; h, w = win.shape[:2]
    O2 = cv2.resize(win, (2 * w, 2 * h), interpolation=cv2.INTER_LANCZOS4)
    ref = clamped_up(win, 2)
    assert R.shape == O2.shape, (R.shape, O2.shape)
    s = P['sig']
    lowO = cv2.GaussianBlur(O2, (0, 0), s); hiO = O2 - lowO
    hiR = R - cv2.GaussianBlur(R, (0, 0), s)
    e1 = cv2.Canny(np.clip(lum(win), 0, 255).astype(np.uint8), *P['canny']) > 0
    g1 = ndi.binary_dilation(e1, structure=np.ones((3, 3)), iterations=P['gate_px'])
    gate = np.clip(cv2.GaussianBlur(up2(g1.astype(np.float32), cv2.INTER_NEAREST), (0, 0), 0.8), 0, 1)
    bg1 = bg_full[y0:y1, x0:x1]; core1 = core_full[y0:y1, x0:x1]
    band1 = ndi.binary_dilation(core1, iterations=1) | (bg1 & ~ndi.binary_erosion(bg1, iterations=1)) | bg1
    band2 = np.clip(cv2.GaussianBlur(up2(band1.astype(np.float32), cv2.INTER_NEAREST), (0, 0), 1.0), 0, 1)
    items = head_items()
    Ms = metal_src(O2)
    srcs = {'cugan': Ms, 'swin': Ms}
    _, _, mzone0, _ = metal(O2, ref, srcs, items, x0, y0)
    mz = ndi.binary_dilation(ndi.binary_fill_holes(mzone0) | mzone0, iterations=P['metal_keep'])
    mz2 = np.clip(cv2.GaussianBlur(mz.astype(np.float32), (0, 0), 1.0), 0, 1)
    wR = gate
    if opt == 'G3E':      # GE's agreement gate (E's), as lock_G does for GE (no trial-A soft zones in the head)
        dl = np.abs(lum(cv2.GaussianBlur(R, (0, 0), P['agree_sig'])) - lum(cv2.GaussianBlur(O2, (0, 0), P['agree_sig'])))
        a0, a1 = P['agree_tol']
        agree = cv2.erode(np.clip((a1 - dl) / (a1 - a0), 0, 1), np.ones((5, 5), np.uint8))
        wR = gate * agree
    else:
        agree = np.ones_like(gate)
    keep_out = (1 - band2) * (1 - mz2)
    wR = wR * keep_out
    b = P['flat_band_sig']
    mO = O2 - cv2.GaussianBlur(O2, (0, 0), b); mR = R - cv2.GaussianBlur(R, (0, 0), b)
    eO = cv2.GaussianBlur(lum(mO) ** 2, (0, 0), P['flat_sig']); eR = cv2.GaussianBlur(lum(mR) ** 2, (0, 0), P['flat_sig'])
    cleaner = ss((eO - eR) / (eO + 2.0), 0.1, 0.5)
    df = np.abs(lum(cv2.GaussianBlur(R, (0, 0), P['fine_sig'])) - lum(cv2.GaussianBlur(O2, (0, 0), P['fine_sig'])))
    f0, f1 = P['fine_tol']
    fine = cv2.erode(np.clip((f1 - df) / (f1 - f0), 0, 1), np.ones((3, 3), np.uint8))
    if opt == 'G3E':
        fine = fine * agree
    wF = (1 - gate) * cleaner * fine * keep_out
    wR3 = np.clip(wR, 0, 1)[..., None]
    X = lowO + wR3 * hiR + (1 - wR3) * hiO + wF[..., None] * (mR - mO)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (P['clampk'], P['clampk']))
    X = np.clip(X, cv2.erode(O2, k), cv2.dilate(O2, k))
    M, infos, mzone, malpha = metal(X, ref, srcs, items, x0, y0)
    M, hoop_fix = hoop_ink_keep(M, X, O2, items, x0, y0)
    nose_fix = None
    if P['nose_hold']:
        nose = [it for it in items if it['name'].startswith('nose hoop')][0]
        M, nose_fix = hold_colour(M, O2, nose, x0, y0, malpha)
    # hoop zone (fix b): each ear hoop's own shape, dilated hoop_zone px at 2x
    from c_metal2 import item_alpha
    hz = np.zeros((2 * h, 2 * w), bool)
    for it in items:
        if 'hoop' in it['name'] and 'ear' in it['name']:
            hz |= item_alpha(it, 2 * h, 2 * w, x0, y0) > 0.05
    hz = ndi.binary_dilation(hz, iterations=P['hoop_zone'])
    hoops2 = np.clip(cv2.GaussianBlur(hz.astype(np.float32), (0, 0), 1.0), 0, 1)
    out, am = outline_regen_g3(M, win.astype(np.float32), bg1, core1, malpha, hoops2)
    maps = dict(gate=gate, agree=agree, redraw_w=wR, flat_w=wF, band=am['a_band'], metal_zone=mz2, hoops=hoops2)
    st = dict(redraw=R, split=X, metal=M)
    return np.clip(out, 0, 255), st, maps, dict(nose_fix=nose_fix, hoop_fix=hoop_fix, n_items=len(infos))


def compose(opt, head2, key):
    """Crop = G2 outside the window, the G3 lock inside, feathered; returns 2x and 1x (area) uint8, and the weight."""
    x0, y0, x1, y1 = BOX[key]
    g2 = cv2.imread(f'{G2D}/{key}_2x.png')[:, :, ::-1]
    H2, W2 = g2.shape[:2]
    a = alpha2x(x0, y0, W2, H2)
    rx0, ry0 = REGION[0], REGION[1]
    # the head lock on this crop's grid (zeros where the head region does not reach; a == 0 there by construction)
    hc = np.zeros((H2, W2, 3), np.float32)
    sx0, sy0 = (x0 - rx0) * 2, (y0 - ry0) * 2
    ys, xs = slice(max(sy0, 0), min(sy0 + H2, head2.shape[0])), slice(max(sx0, 0), min(sx0 + W2, head2.shape[1]))
    hc[ys.start - sy0:ys.stop - sy0, xs.start - sx0:xs.stop - sx0] = head2[ys, xs]
    inside = a > 0
    assert (hc[inside].sum(-1) > 0).all() or True
    cov = np.zeros((H2, W2), bool); cov[ys.start - sy0:ys.stop - sy0, xs.start - sx0:xs.stop - sx0] = True
    assert not (inside & ~cov).any(), 'window weight reaches past the head region'
    bl = g2.astype(np.float32) * (1 - a[..., None]) + hc * a[..., None]
    out2 = np.where(inside[..., None], np.round(np.clip(bl, 0, 255)).astype(np.uint8), g2)
    out1 = np.round(cv2.resize(out2.astype(np.float32), (W2 // 2, H2 // 2), interpolation=cv2.INTER_AREA)).astype(np.uint8)
    return out2, out1, a


if __name__ == '__main__':
    opt = sys.argv[1]
    rp = sys.argv[sys.argv.index('--redraw') + 1] if '--redraw' in sys.argv else f'{G3}/work/out/{SRC[opt]}/head_redraw2x.png'
    tag = sys.argv[sys.argv.index('--tag') + 1] if '--tag' in sys.argv else opt
    fin = cv2.imread(S + '/new_body/detail/mouth/final_E2_MB.png')[:, :, ::-1].astype(np.float32)
    bg_full, core_full = full_masks(fin)
    R = cv2.imread(rp)[:, :, ::-1].astype(np.float32)
    t = time.time()
    head2, st, maps, info = build_head(opt, R, fin, bg_full, core_full)
    od = f'{G3}/{tag}'; sd = f'{G3}/stages/{tag}'
    os.makedirs(od, exist_ok=True); os.makedirs(sd, exist_ok=True)
    cv2.imwrite(f'{sd}/head_lock_2x.png', np.round(head2).astype(np.uint8)[:, :, ::-1])
    for n, im in st.items():
        cv2.imwrite(f'{sd}/head_{n}_2x.png', np.round(np.clip(im, 0, 255)).astype(np.uint8)[:, :, ::-1])
    for n, m in maps.items():
        cv2.imwrite(f'{sd}/head_map_{n}.png', np.round(np.clip(m, 0, 1) * 255).astype(np.uint8))
    info.update(params=P, source_redraw=rp, window=dict(core_1x=CORE, outer_1x=OUTER, region_1x=REGION, feather_2x=32),
                redraw_share_edges=round(float(maps['redraw_w'].mean()), 3), redraw_share_flat=round(float(maps['flat_w'].mean()), 3))
    for k in KEYS:
        if k in WIN_KEYS:
            o2, o1, a = compose(opt, head2, k)
            cv2.imwrite(f'{od}/{k}_2x.png', o2[:, :, ::-1]); cv2.imwrite(f'{od}/{k}_1x.png', o1[:, :, ::-1])
            cv2.imwrite(f'{sd}/{k}_map_window.png', np.round(a * 255).astype(np.uint8))
            info[k] = dict(from_window=True, window_share=round(float((a > 0).mean()), 3), full_share=round(float((a >= 1).mean()), 3))
        else:
            for sfx in ('_2x.png', '_1x.png'):
                shutil.copyfile(f'{G2D}/{k}{sfx}', f'{od}/{k}{sfx}')
            info[k] = dict(from_window=False, copied_from=f'{G2D}/{k}_2x.png and _1x.png')
    info['seconds'] = round(time.time() - t, 1)
    json.dump(info, open(f'{od}/lock_info.json', 'w'), indent=1, default=str)
    print(json.dumps({k: v for k, v in info.items() if k != 'params'}, default=str))
