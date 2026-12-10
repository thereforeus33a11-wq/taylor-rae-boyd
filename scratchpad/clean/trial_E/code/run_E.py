"""Trial E (the judge's fix) on the five trial crops. No new paid call: reuses trial B's Venice results.
E = original's low band (Lanczos 2x of the final)
  + Venice's high band only where the original already has an edge within 1 px (1x), else the original's own high band
  + clamp to the original's local range (no halo, no overshoot)
  + C's measured metal shapes with D's model interiors (D's metal step, unchanged)
  + the original's own outline band and background (Lanczos 2x of the final), no regenerated outline.
"""
import sys, os, json, time, numpy as np, cv2
from scipy import ndimage as ndi
CL = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean'
sys.path.insert(0, CL + '/trial_D/code'); sys.path.insert(0, CL + '/trial_C/code')
from c_base import lum, clamped_up
from c_outline import full_masks
import run_C
from d_models import run as model
from d_parts import metal, up2
from run_D import items_for, box_map, NO_CUGAN

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
E_DIR = CL + '/trial_E'
PAD = 24
BOX = run_C.BOX
PLAN = json.load(open(CL + '/trial_B/inputs/plan.json'))
P = dict(sig=1.6,        # band split, Gaussian sigma in 2x px (0.8 px at 1x)
         gate_px=1,      # original edge within this many 1x px
         canny=(10, 30), # the faint-edge set the (d) script uses
         clampk=7,       # local range window at 2x
         bfade=12,       # fade Venice out within this many 2x px of its tile border (border garbling)
         metal_keep=4,
         soft_zone_w=0.5,  # trial A's very soft edges (tee hem, belt-top skin side, navel surround): steepen half way only
         agree_sig=3.0, agree_tol=(6, 16))  # Venice's local mean must match the original's (no moved or new line)


def venice_window(key, wx0, wy0, h, w):
    """Venice raw 2x placed into the window grid; weight 0 where there is none or near its tile border."""
    raw = cv2.imread(f'{CL}/trial_B/raw_{key}_2x.png', cv2.IMREAD_UNCHANGED)[:, :, :3][:, :, ::-1].astype(np.float32)
    sx0, sy0, sx1, sy1 = PLAN[key]['sent_box']
    Bw = np.zeros((2 * h, 2 * w, 3), np.float32); Wt = np.zeros((2 * h, 2 * w), np.float32)
    ox, oy = 2 * (sx0 - wx0), 2 * (sy0 - wy0)
    H, W = raw.shape[:2]
    ys0, xs0 = max(0, -oy), max(0, -ox); yd0, xd0 = max(0, oy), max(0, ox)
    hh = min(H - ys0, 2 * h - yd0); ww = min(W - xs0, 2 * w - xd0)
    Bw[yd0:yd0 + hh, xd0:xd0 + ww] = raw[ys0:ys0 + hh, xs0:xs0 + ww]
    m = np.zeros((H, W), np.float32); f = P['bfade']
    m[f:H - f, f:W - f] = 1
    m = cv2.GaussianBlur(m, (0, 0), f / 3)
    Wt[yd0:yd0 + hh, xd0:xd0 + ww] = m[ys0:ys0 + hh, xs0:xs0 + ww]
    return Bw, Wt


def build(key, fin, bg_full, core_full, models=None):
    x0, y0, x1, y1 = BOX[key]; H1, W1 = fin.shape[:2]
    wx0, wy0, wx1, wy1 = max(x0 - PAD, 0), max(y0 - PAD, 0), min(x1 + PAD, W1), min(y1 + PAD, H1)
    win = fin[wy0:wy1, wx0:wx1]; h, w = win.shape[:2]
    O2 = cv2.resize(win, (2 * w, 2 * h), interpolation=cv2.INTER_LANCZOS4)
    ref = clamped_up(win, 2)
    Bv, bw = venice_window(key, wx0, wy0, h, w)
    # 1. band split
    s = P['sig']
    lowO = cv2.GaussianBlur(O2, (0, 0), s); hiO = O2 - lowO
    hiB = Bv - cv2.GaussianBlur(Bv, (0, 0), s)
    # 2. gate: original edge within 1 px (1x), Canny on the original's luminance
    e1 = cv2.Canny(np.clip(lum(win), 0, 255).astype(np.uint8), *P['canny']) > 0
    g1 = ndi.binary_dilation(e1, structure=np.ones((3, 3)), iterations=P['gate_px'])
    gate = np.clip(cv2.GaussianBlur(up2(g1.astype(np.float32), cv2.INTER_NEAREST), (0, 0), 0.8), 0, 1)
    # 3. outline band + background: the original's own (no Venice)
    bg1 = bg_full[wy0:wy1, wx0:wx1]; core1 = core_full[wy0:wy1, wx0:wx1]
    band1 = ndi.binary_dilation(core1, iterations=1) | (bg1 & ~ndi.binary_erosion(bg1, iterations=1)) | bg1
    band2 = np.clip(cv2.GaussianBlur(up2(band1.astype(np.float32), cv2.INTER_NEAREST), (0, 0), 1.0), 0, 1)
    # 4. metal: models for D's interiors, C's geometry; first pass only to learn the metal zone
    if models is None:
        cug, _ = model('cugan', np.clip(win, 0, 255).astype(np.uint8))
        swn, _ = model('swin', np.clip(win, 0, 255).astype(np.uint8))
    else:
        cug, swn = models
    items = items_for(key)
    if items:
        _, _, mzone0, _ = metal(O2, ref, {'cugan': cug, 'swin': swn}, items, wx0, wy0)
        mz = ndi.binary_dilation(ndi.binary_fill_holes(mzone0) | mzone0, iterations=P['metal_keep'])
        mz2 = np.clip(cv2.GaussianBlur(mz.astype(np.float32), (0, 0), 1.0), 0, 1)
    else:
        mz2 = np.zeros((2 * h, 2 * w), np.float32)
    # 2b. agreement: where Venice moved an edge or drew a new line, its local mean differs from the original's
    dl = np.abs(lum(cv2.GaussianBlur(Bv, (0, 0), P['agree_sig'])) - lum(cv2.GaussianBlur(O2, (0, 0), P['agree_sig'])))
    a0, a1 = P['agree_tol']
    agree = np.clip((a1 - dl) / (a1 - a0), 0, 1)
    agree = cv2.erode(agree, np.ones((5, 5), np.uint8))   # the whole neighbourhood must agree
    soft = up2(box_map(NO_CUGAN, wx0, wy0, h, w))
    wB = (gate * agree * (1 - (1 - P['soft_zone_w']) * soft) * bw * (1 - band2) * (1 - mz2))[..., None]
    X = lowO + wB * hiB + (1 - wB) * hiO
    # 5. no ringing: clamp to the original's local range
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (P['clampk'], P['clampk']))
    X = np.clip(X, cv2.erode(O2, k), cv2.dilate(O2, k))
    # 6. metal on top (D's step: geometry cut, halo inpaint, model interior pushed to the edge, crisp own highlight)
    if items:
        M, infos, mzone, malpha = metal(X, ref, {'cugan': cug, 'swin': swn}, items, wx0, wy0)
    else:
        M, infos, malpha = X, [], np.zeros((2 * h, 2 * w), np.float32)
    # 7. original outline band and background back on top (metal that pokes into the band stays)
    keepO = (band2 * (1 - np.clip(malpha * 2, 0, 1)))[..., None]
    out = M * (1 - keepO) + O2 * keepO
    cx0, cy0 = (x0 - wx0) * 2, (y0 - wy0) * 2
    cut = lambda im: im[cy0:cy0 + (y1 - y0) * 2, cx0:cx0 + (x1 - x0) * 2]
    maps = dict(gate=gate, agree=agree, venice_w=wB[..., 0], band=band2, metal_zone=mz2)
    st = dict(split=X, metal=M)
    return cut(np.clip(out, 0, 255)), {k_: cut(v) for k_, v in st.items()}, {k_: cut(v) for k_, v in maps.items()}, infos


def save(name, im2, d=E_DIR):
    out2 = np.round(np.clip(im2, 0, 255)).astype(np.uint8)
    h, w = out2.shape[:2]
    out1 = cv2.resize(out2.astype(np.float32), (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'{d}/{name}_2x.png', out2[:, :, ::-1])
    cv2.imwrite(f'{d}/{name}_1x.png', np.round(out1).astype(np.uint8)[:, :, ::-1])


if __name__ == '__main__':
    fin = cv2.imread(S + '/new_body/detail/mouth/final_E2_MB.png')[:, :, ::-1].astype(np.float32)
    bg_full, core_full = full_masks(fin)
    keys = sys.argv[1:] or list(run_C.CFG)
    info = {'params': P}
    for k in keys:
        t = time.time()
        out, st, maps, infos = build(k, fin, bg_full, core_full)
        save(k, out)
        for n, im in st.items():
            cv2.imwrite(f'{E_DIR}/stages/{k}_{n}_2x.png', np.round(np.clip(im, 0, 255)).astype(np.uint8)[:, :, ::-1])
        for n, m in maps.items():
            cv2.imwrite(f'{E_DIR}/stages/{k}_map_{n}.png', np.round(np.clip(m, 0, 1) * 255).astype(np.uint8))
        info[k] = dict(seconds=round(time.time() - t, 1), venice_share=round(float(maps['venice_w'].mean()), 3), n_items=len(infos))
        print(k, info[k], flush=True)
    if not sys.argv[1:]:
        json.dump(info, open(E_DIR + '/run_info.json', 'w'), indent=1)
