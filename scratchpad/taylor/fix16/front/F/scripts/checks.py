"""checks.py - the extra pixel checks of the finishing plan (steps 1a, 1c, 2, 5). Writes F/checks.json.
Usage: python checks.py [tag]   (default tag v16face)"""
import os
import sys

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa
import landmarks as LMK
import build_field as BF

sys.path.insert(0, os.path.join(FRONT, 'tools'))
import qgate  # noqa
sys.path.insert(0, os.path.join(BDIR, 'tools'))
import silh  # noqa
import fieldstats  # noqa

BG = 201.4


def cheek_rows(a, lmj):
    Y = luma(a)
    out = []
    fl = np.array(lmj['face_L']); fr = np.array(lmj['face_R'])
    for y in range(282, 346):
        gl = float(np.interp(y, fl[:, 1], fl[:, 0])); gr = float(np.interp(y, fr[:, 1], fr[:, 0]))
        xl = LMK.trace_row(Y, y, gl, 'L'); xr = LMK.trace_row(Y, y, gr, 'R')
        # rows where the lock crosses the image-left outline (output rows 336-352)
        lock = 336 <= y <= 352
        if xl is None or xr is None or lock:
            out.append(dict(y=y, skipped='lock' if lock else 'no edge'))
            continue
        hl, hr = AXIS - xl, xr - AXIS
        out.append(dict(y=y, L=round(hl, 2), R=round(hr, 2), ratio=round(min(hl, hr) / max(hl, hr), 4)))
    r = [d['ratio'] for d in out if 'ratio' in d]
    return dict(rows=out, min_ratio=round(min(r), 4), mean_ratio=round(float(np.mean(r)), 4), measured=len(r),
                skipped=[d['y'] for d in out if 'skipped' in d], gate='>= 0.97 every measured row',
                pass_=bool(min(r) >= 0.97))


def silhouette(imgs):
    rows = [100, 140, 180, 220, 250, 280, 310, 340, 370, 400, 430]
    res = {}
    for name, a in imgs.items():
        t = {}
        for y in rows:
            r = silh.row_silh(a, y)
            t[y] = [r['inkL'], r['inkR']]
        res[name] = t
    tl = dict(zip(*BF.SIL_TL)); tr = dict(zip(*BF.SIL_TR))
    plan_L = {100: 77, 140: 120, 180: 133, 220: 142, 250: 146, 280: 150, 310: 155, 340: 159, 370: 162}
    res['plan_target'] = {y: [plan_L.get(y), tr.get(y)] for y in rows}
    res['used_target'] = {y: [tl.get(y), tr.get(y)] for y in rows}
    return res


def halos(a):
    """Light pixels on the outer background side of the head contour (tools/halo.py)."""
    import halo
    return int(halo.halo_mask(a).sum())


def edge_stats(a, box):
    w, lv, n = qgate.ink_edges(a, box=box, exclude_wedge=False)
    if not len(w):
        return dict(n=0)
    return dict(n=int(len(w)), median=round(float(np.median(w)), 3), p75=round(float(np.percentile(w, 75)), 3),
                ink=round(float(np.median(lv)), 1))


def clothed_checks(c, b, tag):
    al = np.load(os.path.join(WORK, 'visor_alpha_%s.npy' % tag))
    S = np.load(os.path.join(WORK, 'shadow_%s.npy' % tag))
    matte = (al > 0) | (S > 0)
    M = mask()          # outside the allowed mask both images are v14's own (qgate e)
    matte |= ~M
    d = np.abs(c - b).max(-1)
    outside = int(((d > 8) & ~matte).sum())
    outside_any = int(((d > 0) & ~matte).sum())
    Sm = S > 0.5
    H, W = Sm.shape
    mir = np.zeros_like(Sm)
    xs = np.arange(W)
    ok = (1600 - xs >= 0) & (1600 - xs < W)
    mir[:, xs[ok]] = Sm[:, (1600 - xs)[ok]]
    iou = float((Sm & mir).sum() / max(1, (Sm | mir).sum()))
    # visor-end to hair-outline gaps, rows 160-215
    vis = al > 0.5
    gaps = []
    for y in range(160, 216, 5):
        vx = np.nonzero(vis[y])[0]
        r = silh.row_silh(b, y)
        if not len(vx) or r is None:
            continue
        gl = (AXIS - r['bgL']) and (vx.min() - (AXIS - r['bgL']))
        gr = (AXIS + r['bgR']) - vx.max()
        gaps.append(dict(y=y, visor=[int(vx.min()), int(vx.max())], hair=[int(AXIS - r['bgL']), int(AXIS + r['bgR'])],
                         gapL=int(gl), gapR=int(gr), diff=int(abs(gl - gr))))
    md = max(g['diff'] for g in gaps)
    return dict(clothed_vs_bare_outside_matte_gt8=outside, clothed_vs_bare_outside_matte_any=outside_any,
                shadow_mirror_iou=round(iou, 3), visor_gaps=gaps, visor_gap_max_diff=md,
                pass_=bool(outside == 0 and iou >= 0.9 and md <= 10))


def main(tag='v16face'):
    Fb = load(os.path.join(BDIR, 'bare_%s.png' % tag)); Fc = load(os.path.join(BDIR, 'clothed_%s.png' % tag))
    Bb = load(os.path.join(FRONT, 'B', 'bare_v16face.png')); Bc = load(os.path.join(FRONT, 'B', 'clothed_v16face.png'))
    Vb, Vc = load(V14B), load(V14C)
    res = {}
    for k, a in (('bare', Fb), ('clothed', Fc)):
        res['cheek_' + k] = cheek_rows(a, jload(os.path.join(BDIR, 'landmarks_%s.json' % k)))
    res['cheek_B_bare'] = cheek_rows(Bb, jload(os.path.join(FRONT, 'B', 'landmarks_bare.json')))
    res['cheek_B_bare'].pop('rows')
    res['silhouette_ink_halfwidth'] = silhouette(dict(v14=Vb, B=Bb, F=Fb))
    res['field'] = fieldstats.stats(os.path.join(WORK, 'field.npz'), fieldstats.BOXES)
    # eye band: F vs B (the eyes are not meant to move)
    eb = (690, 225, 915, 300)
    eyes = dict(eyeL=(700, 236, 790, 282), eyeR=(810, 236, 900, 282), browL=(700, 212, 790, 240), browR=(810, 212, 900, 240))
    res['eye_band_vs_B_mean_abs'] = {k + '_' + n: round(float(np.abs(luma(f[y0:y1, x0:x1]) - luma(g[y0:y1, x0:x1])).mean()), 3)
                                     for k, f, g in (('bare', Fb, Bb), ('clothed', Fc, Bc))
                                     for n, (x0, y0, x1, y1) in eyes.items()}
    res['eye_band_edges'] = {k: edge_stats(a, eb) for k, a in (('v14', Vb), ('B', Bb), ('F', Fb))}
    res['halo_count'] = {k: halos(a) for k, a in (('v14_bare', Vb), ('B_bare', Bb), ('F_bare', Fb),
                                                   ('v14_clothed', Vc), ('B_clothed', Bc), ('F_clothed', Fc))}
    res['halo_gate'] = {k: bool(res['halo_count']['F_' + k] <= 1.15 * res['halo_count']['v14_' + k])
                        for k in ('bare', 'clothed')}
    # jaw: stroke edge width (both jaws) vs v14's visible L jaw
    res['jaw_edges'] = dict(v14_L=edge_stats(Vb, (745, 358, 795, 406)), F_L=edge_stats(Fb, (745, 358, 795, 406)),
                            F_R=edge_stats(Fb, (805, 358, 855, 406)))
    sj = jload(os.path.join(BDIR, 'straight_bare.json'))
    jr = [c for c in sj['checks'] if 'jaw mirror error rms' in c['name']][0]
    res['jaw_mirror_rms_px'] = jr['value']
    res['step5'] = clothed_checks(Fc, Fb, tag)
    jsave(res, os.path.join(BDIR, 'checks.json'))
    for k in ('cheek_bare', 'cheek_clothed', 'cheek_B_bare'):
        print(k, {kk: v for kk, v in res[k].items() if kk != 'rows'})
    print('silhouette', res['silhouette_ink_halfwidth'])
    print('field', res['field'])
    print('eye vs B', res['eye_band_vs_B_mean_abs'], res['eye_band_edges'])
    print('halos', res['halo_count'], res['halo_gate'])
    print('jaw', res['jaw_edges'], res['jaw_mirror_rms_px'])
    print('step5', res['step5'])


if __name__ == '__main__':
    main(*sys.argv[1:])
