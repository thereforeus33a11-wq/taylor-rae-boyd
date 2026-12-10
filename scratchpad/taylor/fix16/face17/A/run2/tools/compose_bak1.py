"""compose.py - candidate A run 2: freckles + final composite into v14.

1. pre_<kind>.png = v14 with the head crop (work/top_<kind>.npy) pasted in the head box.
2. freckles (clothed): face17/tools/freckles.py place, v14's own dot sprites (bank work/frk/v14bank), layout v14map
   through registration_r1.json, lighter and redder (DECISIONS V4: --contrast K --tint T), whole-pixel pastes.
   The cheeks of the two kinds are pixel-identical below y 234, so the clothed freckle change is copied to bare.
3. final = v14 everywhere, except inside the allowed mask (v16 face mask, widened only for r1's lower-left hair
   outline, see notes), where the new head goes. A short blend band at the bottom of the neck (y 440..452) lands
   the neck on v14's own neck so the seam at the mask edge is v14 on both sides.
Writes face17/A/clothed_v17face.png, bare_v17face.png, A/allowed_mask_v17A.png.
"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a2 import F17, RUN, OX, OY, CW, CH, AX, V14, load_rgb, save_rgb, luma  # noqa: E402

WORK = os.path.join(RUN, 'work')
OUTD = os.path.join(F17, 'A')
K_CONTRAST = float(os.environ.get('FRK_CONTRAST', '0.66'))
K_TINT = float(os.environ.get('FRK_TINT', '0.6'))


def main():
    allowed = np.asarray(Image.open(os.path.join(F17, 'prep', 'allowed_mask_v16.png')).convert('L')) > 127
    H, W = allowed.shape
    yy, xx = np.mgrid[0:H, 0:W]
    v14 = {k: load_rgb(V14[k]) for k in ('clothed', 'bare')}
    crops = {k: np.load(os.path.join(WORK, 'top_%s.npy' % k)).astype(float) for k in ('clothed', 'bare')}
    pre = {}
    for k in ('clothed', 'bare'):
        f = v14[k].copy()
        f[OY:OY + CH, OX:OX + CW] = crops[k]
        pre[k] = f
    save_rgb(os.path.join(WORK, 'pre_clothed.png'), pre['clothed'])
    # ---- freckles on the clothed pre-image
    tools = os.path.join(F17, 'tools')
    bank = os.path.join(F17, 'work', 'frk', 'v14bank')
    prefix = os.path.join(WORK, 'frk_clothed')
    cmd = [sys.executable, os.path.join(tools, 'freckles.py'), 'place', '--base', os.path.join(WORK, 'pre_clothed.png'),
           '--labels', os.path.join(F17, 'maps', 'r1_clothed_labels.png'), '--bank', bank, '--out', prefix,
           '--clear-old',
           '--contrast', str(K_CONTRAST), '--tint', str(K_TINT), '--max-area', '12', '--nudge', '3']
    tj = os.path.join(WORK, 'frk_targets.json')
    if os.path.exists(tj) and os.environ.get('FRK_LAYOUT', 'targets') == 'targets':
        cmd += ['--layout', 'targets', '--targets', tj]
    else:
        cmd += ['--layout', 'v14map', '--reg', os.path.join(F17, 'maps', 'registration_r1.json')]
    extra = os.environ.get('FRK_EXTRA', '')
    if extra:
        cmd += extra.split()
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=F17)
    print(r.stdout[-1500:], r.stderr[-1500:])
    frk = load_rgb(prefix + '_result.png')
    dchg = np.abs(frk - pre['clothed']).max(-1) > 0
    # only the cheek / nose band may change (y 270..360, inside the head)
    dchg &= (yy > 262) & (yy < 372) & (xx > 680) & (xx < 920)
    out = {}
    for k in ('clothed', 'bare'):
        f = pre[k].copy()
        f[dchg] = frk[dchg]
        out[k] = f
    # ---- the final mask: the v16 face mask, widened for r1's lower-left hair outline (hair pixels only)
    bgc = np.array([201.4, 201.4, 201.3])
    head = np.zeros((H, W), bool)
    for k in ('clothed', 'bare'):
        c = crops[k]
        nb = np.abs(c - bgc).max(-1) > 6
        hb = np.zeros((H, W), bool)
        hb[OY:OY + CH, OX:OX + CW] = nb
        head |= hb
    widen = ndi.binary_dilation(head, iterations=2) & ~allowed & (xx < 660) & (yy > 280) & (yy <= 437)
    mask = allowed | widen
    Image.fromarray((mask * 255).astype(np.uint8)).save(os.path.join(OUTD, 'allowed_mask_v17A.png'))
    print('mask widened by', int(widen.sum()), 'px (lower-left hair outline), rows', yy[widen].min(), yy[widen].max(),
          'cols', xx[widen].min(), xx[widen].max())
    # ---- neck seam: blend to v14's own neck at the bottom of the mask
    neck = (np.abs(xx - AX) < 52) & (yy > 438)
    a_v14 = np.clip((yy - 440.0) / 12.0, 0, 1) * neck
    for k in ('clothed', 'bare'):
        f = out[k] * (1 - a_v14[..., None]) + v14[k] * a_v14[..., None]
        final = v14[k].copy()
        final[mask] = f[mask]
        final = np.clip(np.rint(final), 0, 255).astype(np.uint8)
        Image.fromarray(final).save(os.path.join(OUTD, '%s_v17face.png' % k))
        diff = np.any(final != v14[k].astype(np.uint8), -1)
        print(k, 'changed px', int(diff.sum()), 'outside v16 mask', int((diff & ~allowed).sum()),
              'outside final mask', int((diff & ~mask).sum()))
    pl = json.load(open(prefix + '_placed.json'))
    n_ok = sum(1 for d in (pl if isinstance(pl, list) else pl.get('dots', [])) if d.get('placed', d.get('status') == 'placed'))
    print('freckle log entries', len(pl) if isinstance(pl, list) else list(pl.keys())[:5])


if __name__ == '__main__':
    main()
