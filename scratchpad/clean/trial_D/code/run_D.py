"""Trial D (hybrid) on the five trial crops.
Base: Real-CUGAN conservative 2x near strong edges and line work, waifu2x swin 2x in flat paint, swin only
in trial A's three no-CUGAN zones. On top: C's hard-edge re-render, an ink-weight lock against the original,
along-stroke clean of line work, C's metal geometry with model interiors, a clamped seam sharpen in dark
clothing, and C's regenerated outline + background. Variants: shared base, eye/mouth pasted in a mask."""
import sys, os, json, time, numpy as np, cv2
from scipy import ndimage as ndi
CODE = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean'
sys.path.insert(0, CODE + '/trial_D/code'); sys.path.insert(0, CODE + '/trial_C/code')
from c_base import lum, clamped_up, thin_map
from c_edges import rerender_edges
from c_outline import full_masks, outline_composite
import run_C
from d_models import run as model
from d_parts import rerender_edges_t, cugan_weight, blend_base, ink_lock, along_stroke, line_mask, metal, seam_sharpen, up2

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
D = S + '/clean/trial_D'
PAD = 24
BOX = run_C.BOX
# trial A: keep CUGAN off these (final 1x boxes)
NO_CUGAN = [(760, 1030, 1140, 1064), (760, 1137, 1140, 1191), (916, 1066, 976, 1151)]
NO_EDGE = [(760, 1026, 1140, 1068)]   # C's edge re-render drew a pink-brown fringe under the tee hem
SWIN_ITEMS = ('nose hoop', 'navel ring', 'navel ring bead', 'navel top ball')   # CUGAN bent / squared these

def items_for(key):
    out = []
    for it in run_C.CFG[key]['items']:
        it = dict(it)
        if it['kind'] in ('frame', 'bar'): it['halo'] = 1   # black on black: no skin pulled into the belt
        it['src'] = 'swin' if it['name'].split(' (')[0] in SWIN_ITEMS else 'cugan'
        out.append(it)
    return out

def box_map(boxes, wx0, wy0, h, w, feather=2.0):
    m = np.zeros((h, w), np.float32)
    for x0, y0, x1, y1 in boxes:
        m[max(y0 - wy0, 0):max(y1 - wy0, 0), max(x0 - wx0, 0):max(x1 - wx0, 0)] = 1
    return np.clip(ndi.gaussian_filter(m, feather) * 1.6, 0, 1) if feather else m

def build(key, fin, bg_full, core_full, cache_tag='E2_MB', stages=True):
    x0, y0, x1, y1 = BOX[key]; H1, W1 = fin.shape[:2]
    wx0, wy0, wx1, wy1 = max(x0 - PAD, 0), max(y0 - PAD, 0), min(x1 + PAD, W1), min(y1 + PAD, H1)
    win = fin[wy0:wy1, wx0:wx1]; h, w = win.shape[:2]
    t = time.time(); T = {}
    cug, T['cugan_s'] = model('cugan', np.clip(win, 0, 255).astype(np.uint8))
    swn, T['swin_s'] = model('swin', np.clip(win, 0, 255).astype(np.uint8))
    t1 = time.time()
    ref = clamped_up(win, 2)
    prot = box_map(NO_CUGAN, wx0, wy0, h, w)
    w1 = cugan_weight(win, prot)
    B, w2 = blend_base(cug, swn, w1)
    # no ringing: keep the model base inside the original's local 3x3 range (1x), as C's clamped cubic does
    k3 = np.ones((3, 3), np.uint8)
    lo1, hi1 = cv2.erode(win, k3), cv2.dilate(win, k3)
    B = np.clip(B, cv2.resize(lo1, (w * 2, h * 2), interpolation=cv2.INTER_NEAREST), cv2.resize(hi1, (w * 2, h * 2), interpolation=cv2.INTER_NEAREST))
    # C's hard-edge re-render (hair/skin, tee/skin, strap/skin, boot/jeans), off thin features and the tee hem
    thin = up2(thin_map(lum(win)))
    noedge = up2(box_map(NO_EDGE, wx0, wy0, h, w))
    E, egate = rerender_edges_t(B, ref, (1 - thin) * (1 - noedge), run_C.CFG[key]['r'])
    # ink-weight lock against the original
    K, ratio = ink_lock(E, ref)
    # along-stroke clean of line work
    lm = line_mask(K, ref)
    A_, ag = along_stroke(K, lm)
    # seams in dark clothing
    Q = seam_sharpen(A_, win)
    # metal: C geometry, model interiors
    bg1 = bg_full[wy0:wy1, wx0:wx1]; core1 = core_full[wy0:wy1, wx0:wx1]
    M, infos, mzone, malpha = metal(Q, ref, {'cugan': cug, 'swin': swn}, items_for(key), wx0, wy0)
    # outline + background (C)
    O, am = outline_composite(M, win, bg1, core1, fig_extra2=malpha > 0.5)
    T['code_s'] = round(time.time() - t1, 2)
    cx0, cy0 = (x0 - wx0) * 2, (y0 - wy0) * 2
    cut = lambda im: im[cy0:cy0 + (y1 - y0) * 2, cx0:cx0 + (x1 - x0) * 2]
    st = dict(cugan=cug, swin=swn, base=B, edges=E, inklock=K, along=A_, seams=Q, metal=M)
    maps = dict(w_cugan=w2, edge_gate=egate, ink_ratio=ratio, along_gate=ag)
    return cut(np.clip(O, 0, 255)), {k: cut(v) for k, v in st.items()}, {k: cut(v) for k, v in maps.items()}, infos, T

def save(name, im2):
    out2 = np.round(np.clip(im2, 0, 255)).astype(np.uint8)
    h, w = out2.shape[:2]
    out1 = cv2.resize(out2.astype(np.float32), (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'{D}/{name}_2x.png', out2[:, :, ::-1])
    cv2.imwrite(f'{D}/{name}_1x.png', np.round(out1).astype(np.uint8)[:, :, ::-1])

def variant_mask(fa, fb, box):
    x0, y0, x1, y1 = box
    d = np.abs(fa[y0:y1, x0:x1] - fb[y0:y1, x0:x1]).max(-1) > 2
    d = ndi.binary_closing(d, iterations=3)
    m = ndi.binary_dilation(d, iterations=6).astype(np.float32)
    return ndi.gaussian_filter(m, 2.0)

if __name__ == '__main__':
    os.makedirs(D + '/stages', exist_ok=True)
    fin = cv2.imread(S + '/new_body/detail/mouth/final_E2_MB.png')[:, :, ::-1].astype(np.float32)
    bg_full, core_full = full_masks(fin)
    keys = sys.argv[1:] or list(run_C.CFG)
    allinfo = {}
    for k in keys:
        out, st, maps, infos, T = build(k, fin, bg_full, core_full)
        save(k, out)
        for n, im in st.items():
            cv2.imwrite(f'{D}/stages/{k}_{n}_2x.png', np.round(np.clip(im, 0, 255)).astype(np.uint8)[:, :, ::-1])
        for n, m in maps.items():
            cv2.imwrite(f'{D}/stages/{k}_map_{n}.png', np.round(np.clip(m * (127 if n == 'ink_ratio' else 255), 0, 255)).astype(np.uint8))
        allinfo[k] = dict(timing=T, items=infos)
        print(k, T, flush=True)
        if k == 'c1_face':
            for v in ['E1_MA', 'E1_MB', 'E2_MA']:
                fv = cv2.imread(S + f'/new_body/detail/mouth/final_{v}.png')[:, :, ::-1].astype(np.float32)
                ov, _, _, _, Tv = build(k, fv, bg_full, core_full)
                m1 = variant_mask(fin, fv, BOX[k]); m2 = up2(m1)[..., None]
                comp = out * (1 - m2) + ov * m2
                save(f'{k}_{v}', comp)
                cv2.imwrite(f'{D}/stages/{k}_{v}_pastemask.png', np.round(m2[..., 0] * 255).astype(np.uint8))
                allinfo[f'{k}_{v}'] = dict(timing=Tv, paste_mask_share=round(float(m1.mean()), 4))
                print(k, v, Tv, flush=True)
    if not sys.argv[1:]:
        json.dump(allinfo, open(D + '/items.json', 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
