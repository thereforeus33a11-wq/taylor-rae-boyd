"""(d) on the clean master: the judge's own script (clean/judge_G3/score/measure_d.py, thresholds, background seeds,
Canny settings, k-means regions and invented-structure rules unchanged) plus its region-means colour reading
(regmean.py), applied to crops cut from the master files instead of trial crop files, on:
  - the five judged crops (crops.json), so they compare with JUDGE_G3.md;
  - the whole figure (the full 1936x2903 frame);
  - the other regions of the figure (hair, torso, both arms, the right hand and cuff, jeans, both boots);
  - for each variant master: the face crop and its own eye/mouth boxes, against that variant's final.
The control (original Lanczos 2x, area 1x) is measured on every region too. Also a crispness proxy (trial G3's
acutance: gradient and high-frequency energy on the original's own edges at 2x, and the flat-area noise).
  python3 measure_d_master.py <master dir> <out json> [--src final] [--variant NAME=final ...]"""
import sys, json, argparse, numpy as np, cv2
from scipy import ndimage as ndi
from skimage.color import rgb2lab, deltaE_ciede2000
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'; C = S + '/clean'
CROPS = json.load(open(C + '/crops/crops.json'))['boxes_x0y0x1y1']
EXTRA = {'hair_top': (700, 40, 1200, 300), 'torso_tee': (560, 540, 1380, 1080), 'arm_l': (140, 600, 640, 1130),
         'arm_r': (1300, 600, 1800, 1130), 'hand_cuff_r': (1400, 1130, 1800, 1480), 'jeans_upper': (620, 1260, 1260, 1900),
         'jeans_lower': (620, 1900, 1260, 2450), 'boots_both': (700, 2380, 1250, 2876)}
T = 90
def lum(a): return a.astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
def rd(p): return cv2.imread(p)[:, :, ::-1]
def bgmask(img, seed):
    lab, _ = ndi.label(lum(img) < T); ids = np.unique(lab[seed]); ids = ids[ids > 0]
    return np.isin(lab, ids)
def iou(a, b): return float((a & b).sum() / max((a | b).sum(), 1))
def canny(img, lo, hi): return cv2.Canny(np.clip(lum(img), 0, 255).astype(np.uint8), lo, hi) > 0


def measure(FULL, BGFULL, box, M2full, M1full, diag=None):
    x0, y0, x1, y1 = box; O = FULL[y0:y1, x0:x1].copy(); h, w = O.shape[:2]
    O2 = cv2.resize(O, (2 * w, 2 * h), interpolation=cv2.INTER_LANCZOS4)
    bgO = BGFULL[y0:y1, x0:x1]; seed = ndi.binary_erosion(bgO, iterations=4)
    bgO2 = cv2.resize(bgO.astype(np.uint8), (2 * w, 2 * h), interpolation=cv2.INTER_NEAREST) > 0
    seed2 = ndi.binary_erosion(bgO2, iterations=8)
    silO = ~bgO; silO2 = ~bgmask(O2, seed2) if seed2.any() else np.ones_like(bgO2)
    eO = canny(O, 30, 80); eOlo = canny(O, 10, 30); dOlo = ndi.distance_transform_edt(~eOlo); dO = ndi.distance_transform_edt(~eO)
    labO = rgb2lab(O / 255.)
    Z = labO.reshape(-1, 3).astype(np.float32); cv2.setRNGSeed(0)
    _, lbl, cent = cv2.kmeans(Z, 6, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 50, 0.1), 5, cv2.KMEANS_PP_CENTERS); lbl = lbl.reshape(h, w)
    out = {}
    for m in ('master', 'original_lanczos2x'):
        if m == 'original_lanczos2x':
            M2 = O2; M1 = cv2.resize(O2, (w, h), interpolation=cv2.INTER_AREA)
        else:
            M2 = M2full[2 * y0:2 * y1, 2 * x0:2 * x1]; M1 = M1full[y0:y1, x0:x1]
        r = {}
        sil1 = ~bgmask(M1, seed) if seed.any() else np.ones((h, w), bool)
        sil2 = ~bgmask(M2, seed2) if seed2.any() else np.ones((2 * h, 2 * w), bool)
        r['sil_iou_1x'] = round(iou(sil1, silO), 4); r['sil_iou_2x'] = round(iou(sil2, silO2), 4)
        r['bg_share'] = round(float(bgO.mean()), 3)
        eM = canny(M1, 30, 80); dM = ndi.distance_transform_edt(~eM)
        a = dM[eO]; b = dO[eM]
        ma = a[a <= 3]; mb = b[b <= 3]
        r['edge_shift_px'] = round(float(np.concatenate([ma, mb]).mean()), 3)
        r['edge_shift_p95'] = round(float(np.percentile(np.concatenate([ma, mb]), 95)), 2)
        r['orig_edges_matched'] = round(float((a <= 3).mean()), 3); r['new_edges_matched'] = round(float((b <= 3).mean()), 3)
        g1 = lum(O); g2 = lum(M1)
        dE = deltaE_ciede2000(labO, rgb2lab(M1 / 255.))
        per = [float(dE[lbl == k].mean()) for k in range(6) if (lbl == k).sum() > 20]
        r['dE_region_max'] = round(max(per), 2); r['dE_p99'] = round(float(np.percentile(dE, 99)), 2)
        L1 = rgb2lab(M1 / 255.); v = []
        for k in range(6):
            mk = lbl == k
            if mk.sum() <= 20: continue
            v.append(float(deltaE_ciede2000(labO[mk].mean(0)[None], L1[mk].mean(0)[None])[0]))
        r['dE_of_region_means_max'] = round(max(v), 2)
        far = dOlo > 2
        newE = eM & far; lab_, n_ = ndi.label(newE, structure=np.ones((3, 3)))
        sz = ndi.sum(newE, lab_, range(1, n_ + 1)) if n_ else np.array([])
        chains = int((np.array(sz) >= 8).sum())
        rr = np.abs(g2 - g1) >= 30; rr &= far; lab2, n2 = ndi.label(rr, structure=np.ones((3, 3)))
        sz2 = ndi.sum(rr, lab2, range(1, n2 + 1)) if n2 else np.array([])
        blobs = int((np.array(sz2) >= 8).sum())
        r['new_edge_chains'] = chains; r['new_blobs'] = blobs
        r['new_struct_px'] = int(sum(s for s in sz if s >= 8) + sum(s for s in sz2 if s >= 8))
        r['pass_d'] = bool(r['sil_iou_1x'] >= 0.99 and r['sil_iou_2x'] >= 0.99 and r['edge_shift_px'] < 1.0 and r['dE_region_max'] <= 3.0 and chains == 0 and blobs == 0)
        r['pass_d_region_means'] = bool(r['sil_iou_1x'] >= 0.99 and r['sil_iou_2x'] >= 0.99 and r['edge_shift_px'] < 1.0 and r['dE_of_region_means_max'] <= 3.0 and chains == 0 and blobs == 0)
        # crispness proxy at 2x on the original's own edges
        Lo = lum(O2); E = ndi.binary_dilation(cv2.Canny(np.clip(Lo, 0, 255).astype(np.uint8), 30, 80) > 0, iterations=1)
        Lm = lum(M2); hf = np.abs(Lm - cv2.GaussianBlur(Lm, (0, 0), 1.0))
        gx = cv2.Sobel(Lm, cv2.CV_32F, 1, 0); gy = cv2.Sobel(Lm, cv2.CV_32F, 0, 1)
        r['edge_grad_2x'] = round(float((np.hypot(gx, gy) / 8)[E].mean()), 2) if E.any() else None
        r['edge_hf_2x'] = round(float(hf[E].mean()), 3) if E.any() else None
        flat = ~ndi.binary_dilation(E, iterations=3) & ~cv2.resize(bgO.astype(np.uint8), (2 * w, 2 * h), interpolation=cv2.INTER_NEAREST).astype(bool)
        r['flat_hf_2x'] = round(float(hf[flat].mean()), 3) if flat.any() else None
        out[m] = r
        if diag and m == 'master':
            vis = (M1 * 0.5).astype(np.uint8).copy()
            big_e = np.isin(lab_, np.where(np.array(sz) >= 8)[0] + 1) if n_ else np.zeros((h, w), bool)
            big_b = np.isin(lab2, np.where(np.array(sz2) >= 8)[0] + 1) if n2 else np.zeros((h, w), bool)
            lost = eO & (dM > 3)
            vis[lost] = (0, 220, 220); vis[big_b] = (255, 230, 0); vis[big_e] = (255, 0, 255); vis[sil1 ^ silO] = (255, 0, 0)
            sc = 1 if max(h, w) > 1200 else 2
            cv2.imwrite(diag, cv2.resize(vis[:, :, ::-1], (sc * w, sc * h), interpolation=cv2.INTER_NEAREST))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('master_dir'); ap.add_argument('out_json')
    ap.add_argument('--src', default=S + '/new_body/detail/mouth/final_E2_MB.png'); ap.add_argument('--name', default='E2_MB')
    ap.add_argument('--variant', action='append', default=[])
    ap.add_argument('--diag', default=None)
    a = ap.parse_args()
    FULL = rd(a.src); H, W = FULL.shape[:2]
    L = lum(FULL); lab, n = ndi.label(L < T); BGFULL = (lab == lab[0, 0])
    M2 = rd(f'{a.master_dir}/final_{a.name}_2x.png'); M1 = rd(f'{a.master_dir}/final_{a.name}_1x.png')
    res = {a.name: {}}
    regs = dict(CROPS); regs.pop('t400', None); regs.update(EXTRA); regs['whole_figure'] = (0, 0, W, H)
    for k, b in regs.items():
        res[a.name][k] = measure(FULL, BGFULL, b, M2, M1, f'{a.diag}/diag_{a.name}_{k}.png' if a.diag else None)
        r = res[a.name][k]['master']; c = res[a.name][k]['original_lanczos2x']
        print(a.name, k.ljust(18), 'IoU', r['sil_iou_1x'], r['sil_iou_2x'], '| shift', r['edge_shift_px'], '| dE', r['dE_region_max'], r['dE_of_region_means_max'],
              '| new', r['new_edge_chains'], r['new_blobs'], '|', 'PASS' if r['pass_d'] and r['pass_d_region_means'] else 'FAIL',
              '| hf', c['edge_hf_2x'], '->', r['edge_hf_2x'], 'flat', c['flat_hf_2x'], '->', r['flat_hf_2x'], flush=True)
    for spec in a.variant:
        name, path = spec.split('=', 1)
        FV = rd(path); V2 = rd(f'{a.master_dir}/final_{name}_2x.png'); V1 = rd(f'{a.master_dir}/final_{name}_1x.png')
        res[name] = {}
        vb = {'c1_face': CROPS['c1_face'], 'eye_box': (881, 313, 1059, 361), 'mouth_box': (905, 417, 999, 463), 'whole_figure': (0, 0, W, H)}
        for k, b in vb.items():
            res[name][k] = measure(FV, BGFULL, b, V2, V1, f'{a.diag}/diag_{name}_{k}.png' if a.diag and k != 'whole_figure' else None)
            r = res[name][k]['master']
            print(name, k.ljust(18), 'IoU', r['sil_iou_1x'], r['sil_iou_2x'], '| shift', r['edge_shift_px'], '| dE', r['dE_region_max'], r['dE_of_region_means_max'],
                  '| new', r['new_edge_chains'], r['new_blobs'], '|', 'PASS' if r['pass_d'] and r['pass_d_region_means'] else 'FAIL', flush=True)
    json.dump(res, open(a.out_json, 'w'), indent=1)


if __name__ == '__main__':
    main()
