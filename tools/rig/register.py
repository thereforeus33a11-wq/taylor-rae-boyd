"""Register face variants to the neutral head crop (face/head1280.png) with an ECC affine fit on the parts that should
not change (hair, ears, neck, choker, shoulders), adapted from taylor/face/register.py.

python3 register.py gen/<slot>__tN.png [...]      -> face/reg/<slot>__tN.png + face/reg/scores.json (merged)
Then a per-feature check: phase correlation of small patches (nose/septum, eye outer corners via the liner wings,
brow-bar, both ears, crown, choker) between the aligned variant and the neutral; residual shifts in px at 1280 scale."""
import os, sys, json
import numpy as np, cv2
from PIL import Image, ImageDraw
ROOT = os.environ.get('TAYLOR_RIG_WORK') or sys.exit('set TAYLOR_RIG_WORK to the rig work folder (face/, body/, rig/)'); FACE = os.path.join(ROOT, 'face')
REG = os.path.join(FACE, 'reg'); os.makedirs(REG, exist_ok=True)
base = np.asarray(Image.open(os.path.join(FACE, 'head1280.png')).convert('RGB')).astype(np.float32)
H, W = base.shape[:2]
# canon -> 1280 crop: x' = (x-525)*2, y' = (y-40)*2
c = lambda x, y: ((x - 525) * 2, (y - 40) * 2)
cx, cy = c(842, 402)
yy, xx = np.mgrid[0:H, 0:W]
face = ((xx - cx) / 270.0) ** 2 + ((yy - cy) / 300.0) ** 2 <= 1          # brows to chin, cheek to cheek
keep = ~(cv2.dilate(face.astype(np.uint8), np.ones((31, 31), np.uint8)) > 0)
keep &= yy < 900                                  # head only (hair, ears, top of the neck): shoulders may shift on their own
g = lambda a: cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
gb = g(base)
# feature patches (centre in 1280 coords, half-size); chosen on rigid or expression-stable details
PATCH = {'nose': (c(842, 428), (40, 28)), 'moles': (c(931, 397), (26, 26)), 'eyeR_img': (c(912, 372), (70, 40)),
         'eyeL_img': (c(775, 378), (50, 30)), 'crown': (c(884, 150), (60, 60)), 'ear_R': (c(690, 425), (44, 44)),
         'ear_L': (c(995, 400), (48, 48)), 'strand': (c(950, 470), (40, 40))}


def shift(a, b, ctr, hs):
    x, y = int(ctr[0]), int(ctr[1]); w, h = hs
    pa, pb = g(a)[y - h:y + h, x - w:x + w], gb[y - h:y + h, x - w:x + w]
    win = cv2.createHanningWindow((2 * w, 2 * h), cv2.CV_32F)
    (dx, dy), resp = cv2.phaseCorrelate(pb, pa, win)
    return round(dx, 2), round(dy, 2), round(resp, 3)


def sift_init(v):
    """feature-based start for variants the model re-framed: SIFT on the keep region, RANSAC partial affine
    (similarity), returned as an ECC inverse-map warp (template coords -> variant coords)"""
    s = cv2.SIFT_create(6000)
    m8 = keep.astype(np.uint8) * 255
    kb, db = s.detectAndCompute(gb.astype(np.uint8), m8)
    kv, dv = s.detectAndCompute(g(v).astype(np.uint8), None)
    mt = cv2.BFMatcher().knnMatch(db, dv, k=2)
    good = [a for a, b in mt if a.distance < 0.75 * b.distance]
    if len(good) < 12: return None, len(good)
    pb = np.float32([kb[m.queryIdx].pt for m in good]); pv = np.float32([kv[m.trainIdx].pt for m in good])
    M, inl = cv2.estimateAffinePartial2D(pb, pv, method=cv2.RANSAC, ransacReprojThreshold=3.0)
    return (M.astype(np.float32) if M is not None else None), int(inl.sum()) if inl is not None else 0


def ecc(v, warp):
    _, warp = cv2.findTransformECC(gb, g(v), warp.copy(), cv2.MOTION_AFFINE,
                                   (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-7), keep.astype(np.uint8), 5)
    a = cv2.warpAffine(v, warp, (W, H), flags=cv2.INTER_CUBIC + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    return warp, a, float(np.abs(a - base)[keep].mean())


def register(path):
    v = np.asarray(Image.open(path).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32)
    best = None
    for init in ('identity', 'sift'):
        if init == 'identity': w0 = np.eye(2, 3, dtype=np.float32)
        else:
            if best and best[2] < 2.5: break
            w0, n = sift_init(v)
            print('  sift init', os.path.basename(path), n, None if w0 is None else w0.round(3).tolist())
            if w0 is None: continue
        try: r = ecc(v, w0) + (init,)
        except cv2.error as e: r = None
        if r and (best is None or r[2] < best[2]): best = r
    if best is None: return None, {'err': 'ECC failed from identity and SIFT starts'}
    warp, a, _, init = best
    rec = {'init': init, 'keep_err': round(float(np.abs(a - base)[keep].mean()), 2), 'face_diff': round(float(np.abs(a - base)[face].mean()), 2),
           'warp': warp.round(5).tolist(), 'patch_shift': {k: shift(a, base, ctr, hs) for k, (ctr, hs) in PATCH.items()}}
    return np.clip(a, 0, 255).astype(np.uint8), rec


def register_old(path):
    v = np.asarray(Image.open(path).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32)
    warp = np.eye(2, 3, dtype=np.float32)
    try:
        _, warp = cv2.findTransformECC(gb, g(v), warp, cv2.MOTION_AFFINE,
                                       (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-7), keep.astype(np.uint8), 5)
    except cv2.error as e:
        return None, {'err': str(e)[:200]}
    a = cv2.warpAffine(v, warp, (W, H), flags=cv2.INTER_CUBIC + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    rec = {'keep_err': round(float(np.abs(a - base)[keep].mean()), 2), 'face_diff': round(float(np.abs(a - base)[face].mean()), 2),
           'warp': warp.round(5).tolist(), 'patch_shift': {k: shift(a, base, ctr, hs) for k, (ctr, hs) in PATCH.items()}}
    return np.clip(a, 0, 255).astype(np.uint8), rec


if __name__ == '__main__':
    sp = os.path.join(REG, 'scores.json')
    scores = json.load(open(sp)) if os.path.exists(sp) else {}
    for p in sys.argv[1:]:
        tag = os.path.basename(p)[:-4]
        a, rec = register(p)
        scores[tag] = rec
        if a is not None:
            Image.fromarray(a).save(os.path.join(REG, tag + '.png'))
            w = rec['warp']; ps = rec['patch_shift']
            worst = max((abs(s[0]) ** 2 + abs(s[1]) ** 2) ** .5 for k, s in ps.items() if s[2] > 0.15) if any(s[2] > 0.15 for s in ps.values()) else -1
            print(f"{tag:22s} keep {rec['keep_err']:5.2f} face {rec['face_diff']:5.2f} sx {w[0][0]:.4f} sy {w[1][1]:.4f} "
                  f"t {w[0][2]:6.2f} {w[1][2]:6.2f} worst_patch {worst:4.2f}  " +
                  ' '.join(f"{k}:{s[0]:+.1f},{s[1]:+.1f}({s[2]:.2f})" for k, s in ps.items()))
        else:
            print(tag, 'FAILED', rec)
        json.dump(scores, open(sp, 'w'), indent=1)
