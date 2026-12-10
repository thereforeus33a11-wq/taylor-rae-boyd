"""Stage 5: hands. The orthographic front silhouette of a hanging hand is the mirror image of its back-view
silhouette, so each front hand is the back view's hand (v14a, mirrored + aligned to the front canvas),
rotated rigidly onto the front forearm (forearm centre-line and width matched; see handfit.py).
Same hand in all views: line weight, glove colour, size and finger shapes; clothed and bare fingers identical
(both come from the back view's matched clothed/bare pair)."""
import numpy as np, cv2, sys, json
RP = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose2/'
sys.path.insert(0, RP)
from geom import *
from seg2 import ld
from build_util import *
from scipy import ndimage as ndi

SC = ld(RP + 'stage4_C.png'); SB = ld(RP + 'stage4_B.png')
BC = ld(RP + 'in/back_m_c.png'); BB = ld(RP + 'in/back_m_b.png')
fit = json.load(open(RP + 'gen/handfit.json'))
yy, xx = np.mgrid[0:H, 0:W]
WIN = {'L': (350, 990, 570, 1320), 'R': (1030, 990, 1260, 1320)}
CUT0, CUT1 = -40.0, -4.0     # cross-fade band along the forearm axis (px from the pivot, + = towards the hand)

def frame(slope):
    n = np.hypot(slope, 1.0)
    u = np.array([slope, 1.0]) / n        # along the forearm, downwards
    v = np.array([1.0, -slope]) / n       # across
    return u, v

def fg_mask(img, win):
    x0, y0, x1, y1 = win
    c = img[y0:y1, x0:x1]
    sat = c.max(2) - c.min(2); L = c.mean(2)
    fg = (sat > 10) | (L < 182) | (L > 222)
    fg = cv2.morphologyEx(fg.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)) > 0
    fg = ndi.binary_fill_holes(fg)
    lab, n = ndi.label(fg)
    if n == 0: return np.zeros((H, W), bool)
    sizes = ndi.sum(fg, lab, range(1, n + 1))
    keep = lab == (1 + int(np.argmax(sizes)))
    m = np.zeros((H, W), bool); m[y0:y1, x0:x1] = keep
    return m

out = {'C': SC.copy(), 'B': SB.copy()}
# her-left hand: the back view lights that arm in shadow, so both front hands use the back view's lit
# her-right hand; for the her-left side it is mirrored about the body midline (the torso is mirror-symmetric too)
BCm = mirror(BC); BBm = mirror(BB)
fitL = fit['L']
fit['R']['slope_b'] = -fitL['slope_b']
fit['R']['Pb'] = [2 * C - fitL['Pb'][0], fitL['Pb'][1]]
WIN['R'] = (2 * C - WIN['L'][2], WIN['L'][1], 2 * C - WIN['L'][0], WIN['L'][3])
for side in ('L', 'R'):
    f = fit[side]
    BC_, BB_ = (BC, BB) if side == 'L' else (BCm, BBm)
    ub, vb = frame(f['slope_b']); uf, vf = frame(f['slope_f'])
    Pb = np.array(f['Pb']); Pf = np.array(f['Pf'])
    # forward map back->front: p' = Pf + R (p - Pb), R = [uf vf][ub vb]^T
    Ub = np.stack([ub, vb], 1); Uf = np.stack([uf, vf], 1)
    R = Uf @ Ub.T
    A = np.hstack([R, (Pf - R @ Pb)[:, None]]).astype(np.float64)
    # mask in back coords: hand silhouette below the cut, with a soft band along the forearm axis
    mC = fg_mask(BC_, WIN[side]); mB = fg_mask(BB_, WIN[side])
    a_ax = (xx - Pb[0]) * ub[0] + (yy - Pb[1]) * ub[1]
    ramp = np.clip((a_ax - CUT0) / (CUT1 - CUT0), 0, 1).astype(np.float32)
    for k, src, m in (('C', BC_, mC), ('B', BB_, mB)):
        al = (dil(m, 1).astype(np.float32)) * ramp
        al = cv2.GaussianBlur(al, (0, 0), 0.7) * dil(m, 2)
        src_w = cv2.warpAffine(src.astype(np.float32), A, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        # match the hand's skin tone to the front forearm (the back view lights the two arms differently)
        cx = int(Pf[0]); fr = out[k][1000:1012, cx - 22:cx + 23].reshape(-1, 3); br = src_w[1000:1012, cx - 22:cx + 23].reshape(-1, 3)
        ok = (fr.mean(1) > 100) & (br.mean(1) > 100)
        gain = fr[ok].mean(0) / br[ok].mean(0)
        Ls = src_w.mean(2)
        glove = (src_w[..., 0] > 95) & (src_w[..., 1] < 100) & (src_w[..., 2] < 100) & (src_w[..., 0] - src_w[..., 1] > 45)
        glove = dil(glove, 1)
        warm = np.clip((src_w[..., 0] - src_w[..., 2] - 25) / 30.0, 0, 1)
        wsk = (np.clip((Ls - 50) / 60.0, 0, 1) * warm * ~glove)[..., None]
        src_w = src_w * (1 - wsk) + np.clip(src_w * gain, 0, 255) * wsk
        print(side, k, 'gain', gain.round(3))
        al_w = cv2.warpAffine(al, A, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
        a3 = np.clip(al_w, 0, 1)[..., None]
        out[k] = out[k] * (1 - a3) + src_w * a3
        np.save(RP + 'gen/hand_alpha_%s_%s.npy' % (side, k), al_w.astype(np.float16))

sv(out['C'], RP + 'stage5_C.png'); sv(out['B'], RP + 'stage5_B.png')
print('done')
