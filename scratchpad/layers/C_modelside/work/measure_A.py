"""Measure test A outputs (his-right vampire-bite fix) against the input and the hand-made ground truth.
All coordinates in the aligned 1664x2496 frame; the crop box is (540,50,1180,690)."""
import cv2, json, glob, os, sys
import numpy as np
from PIL import Image, ImageDraw
C = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/layers/C_modelside/tests/A_bites_fix_hisright/'
OX, OY = 540, 50
L = lambda p: np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
inp = L(C + 'inputs/in_side_prefix_640.png'); gt = L(C + 'inputs/gt_side_fixed_640.png')
GT_STUD = (944, 446); OLD_BALL = (951, 449)
MOUTH = (915, 420, 980, 470)   # frame box excluded from "kept" metrics
ITEMS = {  # name: frame box of template (taken from the input)
    'septum_ring': (954, 390, 988, 422), 'ear_rim_hoop': (732, 356, 768, 388), 'ear_lobe_hoop': (766, 376, 802, 418),
    'eye_iris': (898, 318, 942, 362), 'nose_tip': (965, 360, 1005, 398), 'brow': (912, 272, 962, 302),
    'ear_bowl': (700, 300, 760, 360), 'choker_front': (840, 455, 880, 495)}
def load_out(p):
    im = Image.open(p).convert('RGB')
    if 'refsheet' in os.path.basename(p): im = im.crop((0, 0, im.width // 2, im.height))
    return np.asarray(im.resize((640, 640), Image.LANCZOS)).astype(np.float32), im.size
def gray(a): return cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
def register(out):
    m = np.ones((640, 640), np.uint8); x0, y0, x1, y1 = MOUTH; m[y0-OY:y1-OY, x0-OX:x1-OX] = 0
    W = np.eye(2, 3, dtype=np.float32)
    try:
        _, W = cv2.findTransformECC(gray(inp), gray(out), W, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-6), m, 5)
    except cv2.error as e: print('ECC fail', e)
    reg = cv2.warpAffine(out, W, (640, 640), flags=cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    return reg, W
def track(out, box, R=24):
    x0, y0, x1, y1 = [v - o for v, o in zip(box, (OX, OY, OX, OY))]
    t = gray(inp)[y0:y1, x0:x1]; s = gray(out)[max(0, y0-R):y1+R, max(0, x0-R):x1+R]
    r = cv2.matchTemplate(s, t, cv2.TM_CCOEFF_NORMED); _, mx, _, loc = cv2.minMaxLoc(r)
    return round(loc[0] - min(R, x0), 1), round(loc[1] - min(R, y0), 1), round(float(mx), 3)
def blobs(a, box=(920, 425, 975, 470), thr=55):
    x0, y0, x1, y1 = box; sub = a[y0-OY:y1-OY, x0-OX:x1-OX]; dark = (sub.max(2) < thr).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(dark, 8); res = []
    for i in range(1, n):
        if st[i, 4] < 5: continue
        cx, cy = cen[i][0] + x0, cen[i][1] + y0
        # outside test: walk right from the blob's right edge along its centre row until skin or background appears
        row = int(round(cy)) - OY; xr = x0 + st[i, 0] + st[i, 2]; side = 'unknown'
        for x in range(xr, min(xr + 10, 1180)):
            p = a[row, x - OX]; sat = p.max() - p.min()
            if p.max() < 120: continue
            side = 'skin (inside face)' if sat > 28 else 'background (on outline = labret-like)'; break
        res.append(dict(cx=round(float(cx), 1), cy=round(float(cy), 1), area=int(st[i, 4]), right_of_blob=side,
                        d_gt=round(float(np.hypot(cx - GT_STUD[0], cy - GT_STUD[1])), 1), d_oldball=round(float(np.hypot(cx - OLD_BALL[0], cy - OLD_BALL[1])), 1)))
    return res
def changed(a, b, thr=24):
    d = np.abs(a - b).max(2) > thr; m = np.ones_like(d); x0, y0, x1, y1 = MOUTH; m[y0-OY:y1-OY, x0-OX:x1-OX] = False
    return round(100.0 * d[m].mean(), 2), round(float(np.abs(a - b).mean(2)[m].mean()), 2)
res = {'input_prefix': {'blobs': blobs(inp)}, 'ground_truth_fixed': {'blobs': blobs(gt), 'changed_vs_input_pct_outside_mouth': changed(gt, inp)}}
for p in sorted(glob.glob(C + 'outputs/*.png')):
    k = os.path.basename(p)[:-4]; out, sz = load_out(p); reg, W = register(out)
    sc = float(np.sqrt(abs(np.linalg.det(W[:, :2]))))
    r = dict(out_size=sz, ecc_affine=[[round(float(v), 4) for v in row] for row in W], ecc_scale=round(sc, 4),
             ecc_shift_px=[round(float(W[0, 2]), 1), round(float(W[1, 2]), 1)],
             items_raw={n: track(out, b) for n, b in ITEMS.items()},
             items_after_registration={n: track(reg, b) for n, b in ITEMS.items()},
             blobs_mouth_registered=blobs(reg), blobs_mouth_raw=blobs(out),
             changed_pct_outside_mouth_raw=changed(out, inp), changed_pct_outside_mouth_registered=changed(reg, inp))
    res[k] = r
    Image.fromarray(reg.clip(0, 255).astype(np.uint8)).save(C + 'crops/_reg_' + k + '.png')
json.dump(res, open(C + 'measure_A.json', 'w'), indent=1)
for k, r in res.items():
    if 'items_raw' not in r: print(k, r); continue
    mv = {n: (v[0], v[1]) for n, v in r['items_after_registration'].items()}
    mx = max(np.hypot(*v) for n, v in mv.items())
    print(f"{k:28s} shift {r['ecc_shift_px']} scale {r['ecc_scale']} chg_raw {r['changed_pct_outside_mouth_raw']} chg_reg {r['changed_pct_outside_mouth_registered']} maxitem {mx:.1f}")
    print('   raw', {n: v for n, v in r['items_raw'].items()})
    print('   reg', mv)
    print('   blobs', [(b['cx'], b['cy'], b['area'], b['right_of_blob'][:10], b['d_gt']) for b in r['blobs_mouth_registered']])
