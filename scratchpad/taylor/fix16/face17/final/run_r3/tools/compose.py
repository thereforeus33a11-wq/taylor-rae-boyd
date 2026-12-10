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
import a2  # noqa: E402
import r2compose as R2C  # noqa: E402

WORK = os.path.join(RUN, 'work')
OUTD = os.environ.get('V17_OUT', os.path.join(F17, 'final'))
K_CONTRAST = float(os.environ.get('FRK_CONTRAST', '0.74'))
K_TINT = float(os.environ.get('FRK_TINT', '0.5'))


HB_LINE = [(646.0, 440.6), (652.0, 441.8), (660.0, 442.2), (668.0, 441.6), (674.0, 441.4), (680.0, 444.6),
           (688.0, 446.6), (700.0, 447.3), (712.0, 447.4), (724.0, 446.6), (736.0, 445.2), (746.0, 442.6),
           (753.5, 440.0)]
TIP_L = [(650.0, 440.5), (653.5, 448.0), (657.3, 456.0), (660.6, 463.0), (663.2, 469.5)]
TIP_R = [(674.0, 440.0), (671.6, 447.0), (668.9, 454.5), (665.9, 462.5), (663.2, 469.5)]


def tip_poly():
    L = a2.catmull(TIP_L, n_per=10)
    R = a2.catmull(TIP_R, n_per=10)
    return np.vstack([[[649.0, 434.0]], L, R[::-1], [[675.0, 434.0]]]), L, R


def tip_cov():
    poly, L, R = tip_poly()
    cov = a2.fillc(poly)
    for E in (L, R):
        cov = np.maximum(cov, a2.strokec(E, [(0, 2.0), (0.5, 1.6), (1, 0.3)]))
    return cov


def draw_tip(c):
    """final (judges: v14's hair tip over the left collar was cut off and the collar under it repainted with a jog;
    V2: pointed lock tips): a crisp pointed lock tip hangs from the hair's bottom edge over the collar / shoulder,
    where v14 had its soft one. Hair fill blending into the hair above (it covers the bottom line between its
    edges), a cel shade along its right edge, a fine highlight, tapered ink edges meeting in the point."""
    poly, L, R = tip_poly()
    cov = a2.fillc(poly)
    ramp = np.clip((a2.YY - 434.5) / 4.0, 0, 1)
    c = a2.over(c, a2.HAIR_MID, cov * ramp)
    c = a2.over(c, a2.HAIR_SH, a2.fillc(np.vstack([R, (R + [-4.5, 0.0])[::-1][:-1]])) * cov * ramp)
    hl = a2.catmull([(657.0, 442.0), (659.0, 451.0), (661.0, 459.0)], n_per=8)
    c = a2.over(c, a2.HAIR_HL, a2.strokec(hl, [(0, 0.2), (0.3, 1.5), (1, 0.1)]) * cov)
    for E, w0 in ((L, 2.0), (R, 1.8)):
        c = a2.over(c, a2.INK, a2.strokec(E, [(0, w0), (0.5, 1.5), (0.85, 0.9), (1, 0.25)]))
    return c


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
    # final (judges: light orange '+' specks): a placed dot whose darkest pixel is less than 14 % darker than the
    # skin under it reads as an orange speck, not a freckle: it is dropped (the skin is left as it was)
    # (dot pixels = clearly darker than before; the --clear-old refills, ratio ~1, are not dots and are kept)
    Yf = luma(frk)
    Yp = luma(pre['clothed'])
    ratio = Yf / np.maximum(Yp, 1.0)
    dots = dchg & (ratio < 0.97)
    lab, nd = ndi.label(dots, structure=np.ones((3, 3)))
    drop = np.zeros_like(dchg)
    kept = 0
    for i in range(1, nd + 1):
        comp = lab == i
        if ratio[comp].min() > 0.86:
            drop |= ndi.binary_dilation(comp, iterations=1) & dchg
        else:
            kept += 1
    dchg &= ~drop
    print('freckle dots kept', kept, 'dropped as specks', nd - kept)
    out = {}
    keep = np.zeros((H, W), bool)
    keep[dchg & (ratio < 0.97)] = True
    for k in ('clothed', 'bare'):
        f = pre[k].copy()
        f[dchg] = frk[dchg]
        # round 2 (design): blush hatching on both cheeks, under the hair and under the freckles
        f[OY:OY + CH, OX:OX + CW] = R2C.blush(f[OY:OY + CH, OX:OX + CW], keep[OY:OY + CH, OX:OX + CW])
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
    # v14's left hair tip that hung over the red collar (x 644..676, y 438..476) is now cut off from any hair
    # (the new hair ends higher there): that piece of v14's old hair outline goes too, and the collar under it
    # is continued from v14's own collar pixels, copied along the band (direction d) from just past the tip.
    v14c = v14['clothed']
    boxs = (xx >= 644) & (xx <= 676) & (yy >= 438) & (yy <= 476)
    rbv = v14c[..., 0] - v14c[..., 2]
    hairlike = boxs & (v14c[..., 1] > 120) & (rbv < 90) & (rbv > 15) & ~mask
    lab, n = ndi.label(hairlike)
    touch = np.unique(lab[ndi.binary_dilation(mask, iterations=1) & hairlike])
    spike = np.isin(lab, touch[touch > 0])
    spike_d = ndi.binary_dilation(spike, iterations=1) & boxs & ~mask
    d = np.array([0.44, 0.90]); d = d / np.linalg.norm(d)
    patch = {}
    for (y, x) in zip(*np.nonzero(spike_d)):
        for t in range(1, 60):
            qx, qy = int(round(x + t * d[0])), int(round(y + t * d[1]))
            if not spike_d[qy, qx]:
                patch[(y, x)] = (qy, qx)
                break
    print('collar spike px', int(spike.sum()), 'repainted', len(patch))
    widen2 = spike_d
    mask = mask | widen2
    print('mask widened by', int(widen.sum()), 'px (lower-left hair outline), rows', yy[widen].min(), yy[widen].max(),
          'cols', xx[widen].min(), xx[widen].max())
    # ---- neck seam: blend to v14's own neck at the bottom of the mask
    neck = (np.abs(xx - AX) < 52) & (yy > 438)
    a_v14 = np.clip((yy - 440.0) / 12.0, 0, 1) * neck
    # right hair bottom: the last rows above v14's hair-bottom line (x 934..1015) blend to v14 so its line stays whole
    # round 1: only at the inner junction (x < 938); further right the lock tips / notches run down to the line
    # round 2 (R6): no blend there any more - the hair-bottom line runs on through the lock-1 tip to v14's line
    # (r2compose.right_bottom), with v14's own shoulder below it
    # bare: the base under both kinds was built from r1's clothed render, so below the hair's bottom edge on the left
    # (shoulder, x < 760, inside the mask) the bare would still carry r1's shirt collar: take v14's bare body there.
    fc = out['clothed']
    lum = fc @ np.array([0.299, 0.587, 0.114])
    hairish = (fc[..., 1] > 120) & ((fc[..., 0] - fc[..., 2]) > 15) & ((fc[..., 0] - fc[..., 2]) < 90) & (lum > 120)
    body = np.zeros((H, W), bool)
    for x in range(600, 760):
        ys_ = np.nonzero(hairish[425:458, x])[0]
        hb = 425 + ys_.max() if len(ys_) else 430
        body[hb + 4:, x] = True
    body &= mask & (yy > 436) & (yy < 470)
    a_body = ndi.gaussian_filter(body.astype(float), 0.7) * body
    print('bare body px from v14 bare', int(body.sum()))
    tipcov = tip_cov()
    tip_full = np.zeros((H, W))
    tip_full[OY:OY + CH, OX:OX + CW] = tipcov
    mask = mask | (tip_full > 0.002)
    # round 1 (Q10 / D10): v14's pale-blue rim chip under the left hair-bottom line (x 641..647, y 438..440) showed
    # just outside the mask: the mask is widened by this box (hair outline / collar seam) and the chip repainted
    # round 2 (R7): the chip box and its 12-px offset copy are gone; instead the mask takes only the band of the
    # re-inked left hair-bottom / shoulder line (x 634..652) and, on the right (R6), the line through the lock-1 tip
    # (x 924..946) - both hair outline
    lm = np.zeros((H, W), bool)
    lm[OY:OY + CH, OX:OX + CW] = R2C.left_mask()
    rm = np.zeros((H, W), bool)
    rm[OY:OY + CH, OX:OX + CW] = R2C.right_mask()
    print('mask widened by the left line band', int((lm & ~mask).sum()), 'px, right line band',
          int((rm & ~mask).sum()), 'px')
    mask = mask | lm | rm
    Image.fromarray((mask * 255).astype(np.uint8)).save(os.path.join(OUTD, 'head_mask.png'))
    print('mask widened by the collar hair tip', int(((tip_full > 0.002) & ~allowed).sum()), 'px outside v16')
    # final: below the new hair's bottom edge on the left shoulder (x 646..753) the body is v14's own (both kinds;
    # the crop there still carried r1's clothed collar, which showed as red / white fringes in the bare and as a
    # jog in the clothed collar line); the hair bottom line is re-inked crisp over the seam, then the tip
    Lc = a2.catmull(HB_LINE, n_per=8)
    liney = np.interp(xx, Lc[:, 0], Lc[:, 1])
    below = mask & (xx >= 646) & (xx <= 753) & (yy > liney + 1.1) & (yy < 472)
    print('body px below the hair bottom taken from v14', int(below.sum()))
    for k in ('clothed', 'bare'):
        f = out[k] * (1 - a_v14[..., None]) + v14[k] * a_v14[..., None]
        f[below] = v14[k][below]
        for (y, x), (qy, qx) in patch.items():
            f[y, x] = v14[k][qy, qx]
        cr = f[OY:OY + CH, OX:OX + CW]
        v14cr = v14[k][OY:OY + CH, OX:OX + CW].astype(float)
        cr = R2C.chin_cel(cr)
        cr = R2C.left_shoulder(cr, v14cr)
        cr = R2C.right_bottom(cr, v14cr)
        seg = Lc[Lc[:, 0] >= 672.5]
        cr = a2.over(cr, a2.INK, a2.strokec(seg, [(0, 2.4), (0.15, 2.7), (0.85, 2.6), (1, 2.3)]))
        f[OY:OY + CH, OX:OX + CW] = draw_tip(cr)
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
