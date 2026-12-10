"""Clean master, method G3b, on the whole figure (and the variant finals).
  python3 build_master.py --work <work dir from prep_master.py + the pod's redraws in <work>/out>
        [--src final_E2_MB.png] [--main-name E2_MB] [--variant E1_MA=final_E1_MA.png ...] [--geom geom.json]
        [--head-redraw <2x head redraw of the main source>] --out <master dir>
Method (the winner of clean/JUDGE_G3.md):
  outside the face/head window: G2 (trial G's lock on G2's redraw: denoise 0.40, tile 0.8, line art 1.0, style 0.6),
     here run on the whole figure (one redraw of the figure window, the lock in bands, metal = the code geometry of
     every metal piece in items_G3.py);
  inside the window: G3b (redraw strength 0.55, tile 0.6, line art 1.0, style 0.6; lock band split at sigma 1.0 at
     2x; nose stud colour and ear-hoop band fixes), composed as out = G2 * (1 - a) + head * a, a = 1 in the core
     (850, 232, 1086, 470), smoothstep to 0 over 16 px at 1x; where a == 0 the pixel is G2's own byte;
  deep background (1x pixels that are background and more than 4 px from the figure): the original, nearest 2x
     (its grain at the 1x grain size, as the lock's outline step does);
  1x = area downscale of the 2x (as in trials G and G3, which is what the panel and (d) judged).
Variants: each variant final differs from the main one only inside the eye box and/or the mouth box. Its head window
  is redrawn and locked from the variant itself (same settings, same seeds), and only the pixels inside those boxes
  (their exact 2x footprint, the finals' own seams) are taken from it:
     master_v[box] = master[box] + (head_v - head_main_same_host)[box]
  (head_main_same_host = the main final's head redraw run in the same pod job as the variant's; when it equals the
  main redraw byte for byte this is simply head_v). Every pixel outside the boxes is the main master's, exactly."""
import argparse, json, os, sys, time, hashlib, numpy as np, cv2
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import items_G3, lock_master as LM
from c_outline import full_masks
from geom_G3 import Geom
CL = items_G3.CL


def alpha2x(geo, ox, oy, w2, h2):
    """window_G3.alpha2x with the geometry's core and feather."""
    C = geo.core(); F = geo.feather()
    xs = ox + (np.arange(w2) + 0.5) / 2.0; ys = oy + (np.arange(h2) + 0.5) / 2.0
    def ramp(v, a, b):
        d = np.maximum(np.maximum(a - v, v - b), 0) / F
        t = np.clip(1 - d, 0, 1); return t * t * (3 - 2 * t)
    return (ramp(ys, C[1], C[3])[:, None] * ramp(xs, C[0], C[2])[None, :]).astype(np.float32)


def rd(p):
    im = cv2.imread(p)
    assert im is not None, p
    return im[:, :, ::-1]


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def save_pair(out2, d, name):
    H2, W2 = out2.shape[:2]
    out1 = np.round(cv2.resize(out2.astype(np.float32), (W2 // 2, H2 // 2), interpolation=cv2.INTER_AREA)).astype(np.uint8)
    p2, p1 = f'{d}/final_{name}_2x.png', f'{d}/final_{name}_1x.png'
    cv2.imwrite(p2, out2[:, :, ::-1]); cv2.imwrite(p1, out1[:, :, ::-1])
    return out1, p2, p1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--work', required=True)
    ap.add_argument('--src', default=items_G3.SRC_DEFAULT)
    ap.add_argument('--main-name', default='E2_MB')
    ap.add_argument('--variant', action='append', default=[])
    ap.add_argument('--geom', default=None)
    ap.add_argument('--head-redraw', default=None, help='2x head redraw of the main source (default: the pod job\'s own)')
    ap.add_argument('--out', required=True)
    ap.add_argument('--stages', action='store_true')
    a = ap.parse_args()
    t0 = time.time(); log = []
    def L(*m):
        s = ' '.join(str(x) for x in m); print(s, flush=True); log.append(s)
    geo = Geom.load(a.geom)
    os.makedirs(a.out, exist_ok=True); SD = f'{a.work}/stages'; os.makedirs(SD, exist_ok=True)
    win = json.load(open(f'{a.work}/windows.json'))
    fin8 = rd(a.src); fin = fin8.astype(np.float32); H1, W1 = fin.shape[:2]
    bg, core = full_masks(fin)
    # ---------------- G2 over the whole figure
    fw = tuple(win['windows']['fig']['window_1x'])
    R2 = rd(f'{a.work}/out/fig_redraw2x.png').astype(np.float32)
    items = LM.fig_items(geo)
    g2, maps, infos, cuts = LM.g2_figure(fin, bg, core, R2, fw, items, log=L)
    del R2
    g2u = np.round(g2).astype(np.uint8); del g2
    if a.stages:
        cv2.imwrite(f'{SD}/fig_G2_lock_2x.png', g2u[:, :, ::-1])
        cv2.imwrite(f'{SD}/fig_map_redraw_w.png', np.round(np.clip(maps['redraw_w'], 0, 1) * 255).astype(np.uint8))
        cv2.imwrite(f'{SD}/fig_map_flat_w.png', np.round(np.clip(maps['flat_w'], 0, 1) * 255).astype(np.uint8))
    share = dict(redraw_edges=round(float(maps['redraw_w'].mean()), 4), flat=round(float(maps['flat_w'].mean()), 4)); del maps
    L('G2 figure lock done', f'{time.time() - t0:.0f}s', share)
    # canvas: the original nearest 2x (background grain), the G2 figure window on it
    M = cv2.resize(fin8, (2 * W1, 2 * H1), interpolation=cv2.INTER_NEAREST)
    M[fw[1] * 2:fw[3] * 2, fw[0] * 2:fw[2] * 2] = g2u; del g2u
    # deep background back to the original's own pixels (the lock synthesises grain at its window's outer ring)
    deep = bg & (ndi.distance_transform_edt(bg) > 4)
    deep2 = cv2.resize(deep.astype(np.uint8), (2 * W1, 2 * H1), interpolation=cv2.INTER_NEAREST) > 0
    orig2n = cv2.resize(fin8, (2 * W1, 2 * H1), interpolation=cv2.INTER_NEAREST)
    n_deep_changed = int((deep2 & (M != orig2n).any(-1)).sum())
    M[deep2] = orig2n[deep2]; del orig2n
    L('deep background restored, pixels that had differed:', n_deep_changed)
    G2canvas = M.copy()
    # ---------------- G3b inside the face/head window
    reg = geo.region()
    hp = a.head_redraw or f'{a.work}/out/head_{a.main_name}_redraw2x.png'
    RH = rd(hp).astype(np.float32)
    head2, hmaps, hinfo = LM.head_window(fin, bg, core, RH, reg, LM.head_items(geo))
    rx0, ry0, rx1, ry1 = reg
    al = alpha2x(geo, rx0, ry0, (rx1 - rx0) * 2, (ry1 - ry0) * 2)
    sub = M[ry0 * 2:ry1 * 2, rx0 * 2:rx1 * 2]
    bl = sub.astype(np.float32) * (1 - al[..., None]) + head2 * al[..., None]
    M[ry0 * 2:ry1 * 2, rx0 * 2:rx1 * 2] = np.where((al > 0)[..., None], np.round(np.clip(bl, 0, 255)).astype(np.uint8), sub)
    # the window weight never reaches the region's edge (the lock's filters never reach past it)
    assert al[0].max() == 0 and al[-1].max() == 0 and al[:, 0].max() == 0 and al[:, -1].max() == 0
    if a.stages:
        cv2.imwrite(f'{SD}/head_{a.main_name}_lock_2x.png', np.round(head2).astype(np.uint8)[:, :, ::-1])
    L('head window done', hinfo['nose_fix'], 'head redraw', hp)
    out1, p2, p1 = save_pair(M, a.out, a.main_name)
    rep = dict(source=a.src, geom=geo.cfg, fig_window_1x=fw, band_cuts_1x=cuts, n_items=len(items),
               items=[i['name'] for i in items], head_region_1x=reg, core_1x=geo.core(), feather_1x=geo.feather(),
               head_redraw=hp, head_redraw_sha256=sha(hp), lock_share=share, head_info=hinfo,
               deep_bg_restored_px=n_deep_changed, outputs={a.main_name: dict(x2=p2, x1=p1, sha2=sha(p2), sha1=sha(p1))})
    # ---------------- variants
    if a.variant:
        hb = f'{a.work}/out/head_{a.main_name}_redraw2x.png'
        RB = rd(hb).astype(np.float32)
        same = bool((RB == RH).all())
        rep['main_head_same_host_equals_used'] = same
        rep['main_head_A_vs_B_redraw'] = dict(max=int(np.abs(RB - RH).max()), mean=round(float(np.abs(RB - RH).mean()), 4))
        headB = head2 if same else LM.head_window(fin, bg, core, RB, reg, LM.head_items(geo))[0]
        boxes = geo.variant_boxes()
        for spec in a.variant:
            name, path = spec.split('=', 1)
            fv8 = rd(path); fv = fv8.astype(np.float32)
            diff1 = np.abs(fv8.astype(int) - fin8).max(-1) > 0
            inbox = np.zeros((H1, W1), bool)
            used = []
            for bn, (bx0, by0, bx1, by1) in boxes.items():
                if diff1[by0:by1, bx0:bx1].any():
                    inbox[by0:by1, bx0:bx1] = True; used.append(bn)
            assert not (diff1 & ~inbox).any(), f'{name} differs from the main final outside the eye/mouth boxes'
            RV = rd(f'{a.work}/out/head_{name}_redraw2x.png').astype(np.float32)
            hv, _, hvi = LM.head_window(fv, bg, core, RV, reg, LM.head_items(geo))
            V = M.copy()
            for bn in used:
                bx0, by0, bx1, by1 = boxes[bn]
                sy, sx = slice((by0 - ry0) * 2, (by1 - ry0) * 2), slice((bx0 - rx0) * 2, (bx1 - rx0) * 2)
                assert (al[sy, sx] == 1).all(), 'variant box is not wholly inside the window core'
                tgt = (slice(by0 * 2, by1 * 2), slice(bx0 * 2, bx1 * 2))
                val = M[tgt].astype(np.float32) + (hv[sy, sx] - headB[sy, sx])
                V[tgt] = np.round(np.clip(val, 0, 255)).astype(np.uint8)
            o1v, q2, q1 = save_pair(V, a.out, name)
            m2 = cv2.resize(inbox.astype(np.uint8), (2 * W1, 2 * H1), interpolation=cv2.INTER_NEAREST) > 0
            eq2 = bool((V[~m2] == M[~m2]).all()); eq1 = bool((o1v[~inbox] == out1[~inbox]).all())
            assert eq2 and eq1, 'variant differs from the main master outside its boxes'
            rep['outputs'][name] = dict(x2=q2, x1=q1, sha2=sha(q2), sha1=sha(q1), boxes=used, outside_boxes_equal_main_2x=eq2,
                                        outside_boxes_equal_main_1x=eq1, head_redraw_sha256=sha(f'{a.work}/out/head_{name}_redraw2x.png'),
                                        nose_fix=hvi['nose_fix'])
            L('variant', name, used, 'outside boxes equal main:', eq2, eq1)
    rep['seconds'] = round(time.time() - t0, 1); rep['log'] = log
    json.dump(rep, open(f'{a.out}/build_info.json', 'w'), indent=1, default=str)
    L('DONE', f'{time.time() - t0:.0f}s')


if __name__ == '__main__':
    main()
