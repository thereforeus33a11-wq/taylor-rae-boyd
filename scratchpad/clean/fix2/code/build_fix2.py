"""Fix round 2: build the clean masters from the round-1 masters (kept in fix2/prev_masters).
 1. metal, local: navel ring + both balls and the left wrist cuff refit to the art's own edges (fix_metal.py);
    the navel's skin halo refilled without Telea arcs; the buckle rebuilt by F's generic path (buckle.py).
 2. 1x-scale transition steepening of the whole figure, done on the 2x so that the 1x downscale carries it
    (warp sharpening, field from the 1x final, common.steep_field), then a 1x-scale unsharp mask clamped to each
    pixel's local min/max (common.usm2). Neither can overshoot: no halos, no ringing.
 3. 1x = plain area downscale of the 2x (no blend back toward the old final).
Variants: shared work from E2_MB; the warp field inside the eye/mouth paste masks comes from each variant's own final."""
import sys, json, time
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/fix2/code')
from fix_metal import *
PREV = FX + '/prev_masters/final_{}_2x.png'
P = dict(alpha=3.0, cap=1.1, sig=0.8, con=(10, 28), usm_amt=0.8, usm_sig_2x=1.6)
EYE = (881, 313, 1060, 362); MOUTH = (905, 417, 1000, 464)
NAVB = (880, 1040, 1010, 1172); CUFB = (290, 1140, 480, 1280); BUCB = (880, 1160, 1010, 1280)
log = {}

def paste_mask(fa, fb, box):
    x0, y0, x1, y1 = box
    d = np.abs(fa - fb).max(-1) > 2
    d = ndi.binary_closing(d, iterations=3)
    m = ndi.gaussian_filter(ndi.binary_dilation(d, iterations=6).astype(np.float32), 2.0)
    m = np.clip(m * 1.5, 0, 1)
    clip = np.zeros_like(m); clip[y0:y1, x0:x1] = 1
    return m * clip

fins = {v: rd(FIN.format(v)) for v in VARS}
base = rd(PREV.format('E2_MB'))
# ---- 1. metal patches on the shared art
NAV = items(['navel ring (T2)', 'navel ring bead (T2)', 'navel top ball (T2)'])
CUF = items(['cuff side spike L (A1)', 'cuff cone stud 1 (A1)', 'cuff dome (A1)', 'cuff cone stud 2 (A1)', 'cuff side spike R (A1)'])
pn, _, inf_n = fix_group(base, fins['E2_MB'], NAVB, NAV, 150, -1,
                         est={'navel ring (T2)': 'level', 'navel ring bead (T2)': 'grad', 'navel top ball (T2)': 'grad'},
                         refill=9, gain={'navel ring (T2)'}, protect=[(928, 1060, 964, 1114)])
pc, _, inf_c = fix_group(base, fins['E2_MB'], CUFB, CUF, 85, 1, est='level', refill=0, gain=True,
                        fixed={'cuff side spike R (A1)': {0: 0.5}})   # level estimate 1.38 overshot the art by ~5%
pb = rd(FX + '/work/buckle_patch_2x.png'); mb = cv2.imread(FX + '/work/buckle_mask_2x.png', 0).astype(np.float32)[..., None] / 255
log['metal'] = inf_n + inf_c
def apply_patches(img):
    for (x0, y0, x1, y1), p in [(NAVB, pn), (CUFB, pc)]:
        img[2 * y0:2 * y1, 2 * x0:2 * x1] = p
    x0, y0, x1, y1 = BUCB
    s = img[2 * y0:2 * y1, 2 * x0:2 * x1]; img[2 * y0:2 * y1, 2 * x0:2 * x1] = s * (1 - mb) + pb * mb
    return img
# ---- 2. warp field
f0 = fins['E2_MB']
dx0, dy0 = steep_field(lum(f0), alpha=P['alpha'], sig=P['sig'], cap=P['cap'], con=P['con'])
mE = paste_mask(f0, fins['E1_MA'], EYE); mM = paste_mask(f0, fins['E1_MA'], MOUTH)
H1, W1 = f0.shape[:2]
for V, masks in [('E2_MB', []), ('E1_MB', [mE]), ('E2_MA', [mM]), ('E1_MA', [mE, mM])]:
    t = time.time()
    img = rd(PREV.format(V))
    # the patched regions are the same art in every variant
    assert np.abs(img[2 * 1040:2 * 1280, 2 * 290:2 * 1010] - base[2 * 1040:2 * 1280, 2 * 290:2 * 1010]).max() == 0
    img = apply_patches(img)
    dx, dy = dx0.copy(), dy0.copy(); L1 = lum(f0)
    if masks:
        m = np.maximum.reduce(masks) if len(masks) > 1 else masks[0]
        dxv, dyv = steep_field(lum(fins[V]), alpha=P['alpha'], sig=P['sig'], cap=P['cap'], con=P['con'])
        dx = dx * (1 - m) + dxv * m; dy = dy * (1 - m) + dyv * m
        L1 = L1 * (1 - m) + lum(fins[V]) * m
    dx2 = cv2.resize(dx, (2 * W1, 2 * H1), interpolation=cv2.INTER_LINEAR) * 2
    dy2 = cv2.resize(dy, (2 * W1, 2 * H1), interpolation=cv2.INTER_LINEAR) * 2
    out2 = warp(img, dx2, dy2)
    del img
    out2 = np.round(np.clip(usm2(out2, L1, amt=P['usm_amt'], s=P['usm_sig_2x'], con=P['con']), 0, 255))
    del dx2, dy2
    out1 = cv2.resize(out2, (W1, H1), interpolation=cv2.INTER_AREA)
    wr(CL + f'/master_2x/final_{V}_2x.png', out2); wr(CL + f'/master_1x/final_{V}_1x.png', out1)
    log[V] = dict(s=round(time.time() - t, 1))
    print(V, log[V], flush=True)
    del out2, out1
json.dump(dict(params=P, boxes=dict(navel=NAVB, cuff=CUFB, buckle=BUCB), **log), open(FX + '/build_fix2.json', 'w'), indent=1, default=str)
print('done')
