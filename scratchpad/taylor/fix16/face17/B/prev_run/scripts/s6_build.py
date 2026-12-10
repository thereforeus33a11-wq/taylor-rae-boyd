#!/usr/bin/env python3
"""s6_build.py - candidate B build, end to end (from the s2 re-inked base):
s3 face (chin shadow, forehead, v14 eyes, notched thin brows, mouth, nose) -> s4 freckles (freckles.py, two passes)
-> s5 hair locks -> background clean-up -> clothed (visor, cast shadow, cap shine) and bare -> v14 bytes outside the
allowed head mask -> B/clothed_v17face.png, B/bare_v17face.png.
"""
import os, sys, json, subprocess
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
from f17lib import load_rgb, save_rgb, V14, ALLOWED, luma
import s3_face as S3
import s5_hair as S5
import s5b_hair as S5B
import s3b_eyes as E
import s3c_brows as BR
import visor as VI

F17 = os.path.abspath(os.path.join(HERE, '..', '..'))
W_ = lambda p: os.path.join(F17, 'B', p)
# freckle strength (V4 asks for lighter dots: 0.7 / 0.6 is the main build; a variant can be built with FRK_C=1.0)
FRK_C = os.environ.get('FRK_C', '0.7')
FRK_T = os.environ.get('FRK_T', '0.6')
SUFFIX = os.environ.get('OUT_SUFFIX', '')


def run(cmd):
    r = subprocess.run(cmd, cwd=F17, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout, r.stderr)
        raise SystemExit('failed: %s' % ' '.join(cmd))
    return r.stdout


def stage_face():
    img = load_rgb(W_('work/s2_result.png'))
    lab = np.asarray(Image.open(W_('maps/s1b_labels.png')))
    J = json.load(open(W_('maps/s1b_lines.json')))
    img, ci = S3.chin(img)
    lock = S3.lock_mask(img.shape, J)
    img, hole = BR.erase_old(img, lab, J)
    img, ei = E.transplant3(img, lab, lock, os.path.join(F17, 'maps/registration_r1.json'), V14['bare'],
                            os.path.join(F17, 'maps/v14_bare_labels.png'))
    img, bcov, binfo = BR.draw(img)
    img, mn = S3.mouth_nose(img)
    save_rgb(W_('work/s3c_brows.png'), img)
    np.save(W_('work/s3_eyemask.npy'), ei['newmask'])
    return dict(chin=ci, brows=binfo, eye_gain={k: v for k, v in ei.items() if k.startswith('gain')})


def stage_freckles():
    run(['python3', 'tools/freckles.py', 'place', '--base', 'B/work/s3c_brows.png', '--labels', 'B/maps/s1b_labels.png',
         '--bank', 'work/frk/v14bank', '--out', 'B/work/s4a', '--layout', 'v14map', '--reg', 'maps/registration_r1.json',
         '--clear-old', '--contrast', FRK_C, '--tint', FRK_T, '--max-area', '10', '--nudge', '2'])
    P = json.load(open(W_('work/s4a_placed.json')))['dots']
    pts = np.array([d['at'] for d in P if d.get('placed')], float)
    F = json.load(open(W_('maps/s1b_freckles.json')))
    T = [dict(x=f['x'], y=f['y'], area=min(f['area'], 6)) for f in F
         if 293 <= f['y'] <= 345 and np.min(np.hypot(pts[:, 0] - f['x'], pts[:, 1] - f['y'])) >= 4.5]
    json.dump(T, open(W_('work/s4_targets.json'), 'w'))
    o = run(['python3', 'tools/freckles.py', 'place', '--base', 'B/work/s4a_result.png', '--labels', 'B/maps/s1b_labels.png',
             '--bank', 'work/frk/v14bank', '--out', 'B/work/s4b', '--layout', 'targets', '--targets', 'B/work/s4_targets.json',
             '--contrast', FRK_C, '--tint', FRK_T, '--max-area', '10', '--nudge', '1'])
    return dict(pass1=int(sum(1 for d in P if d.get('placed'))), pass2=o.strip().splitlines()[-1])


def bg_clean(img, v14, allowed, seed=7):
    """Background inside the allowed mask: v14's own bytes where v14 is background too, else v14 background texture
    sampled nearby. Background = bg-grey pixels connected to the outside of the mask (removes faint ghost arcs)."""
    H, W = img.shape[:2]
    d = np.abs(img - 202.0).max(-1)
    s = img.max(-1) - img.min(-1)
    cand = (d < 14) & (s < 8)
    outside = ~allowed
    lb, n = ndi.label(cand | outside)
    keep = np.unique(lb[outside & (lb > 0)])
    bg = np.isin(lb, keep) & allowed & cand
    v14bg = (np.abs(v14 - 202.0).max(-1) < 12) & ((v14.max(-1) - v14.min(-1)) < 8)
    v14bg &= ~ndi.binary_dilation(~v14bg, iterations=3)
    out = img.copy()
    a = bg & v14bg
    out[a] = v14[a]
    b = bg & ~v14bg
    if b.any():
        rng = np.random.default_rng(seed)
        ys, xs = np.nonzero(b)
        res = np.zeros((len(ys), 3))
        done = np.zeros(len(ys), bool)
        for t in range(60):
            dy = rng.integers(-40, 41, len(ys)); dx = rng.integers(-40, 41, len(ys))
            yy = np.clip(ys + dy, 0, H - 1); xx = np.clip(xs + dx, 0, W - 1)
            ok = v14bg[yy, xx] & ~done
            res[ok] = v14[yy[ok], xx[ok]]
            done |= ok
            if done.all():
                break
        res[~done] = 202.0
        out[ys, xs] = res
    return out, bg


def edge_sharpen(img, region, amount=0.7, sigma=1.0, g0=8.0, g1=30.0):
    """Edge-limited unsharp mask: only where the luma gradient is strong (lines, cel edges; flat fills, freckle
    texture and skin noise are left alone), and clamped to each pixel's 3x3 source range so it can only steepen an
    edge, never overshoot into a halo."""
    Y = luma(img)
    gx = ndi.sobel(Y, 1); gy = ndi.sobel(Y, 0)
    g = np.hypot(gx, gy) / 8.0
    e = np.clip((g - g0) / (g1 - g0), 0, 1)
    e = e * e * (3 - 2 * e) * region
    out = img.copy()
    for c in range(3):
        ch = img[..., c]
        d = ch - ndi.gaussian_filter(ch, sigma)
        v = ch + amount * e * d
        out[..., c] = np.clip(v, ndi.minimum_filter(ch, 3), ndi.maximum_filter(ch, 3))
    return out


def main():
    info = {}
    info['face'] = stage_face()
    info['freckles'] = stage_freckles()
    lab = np.asarray(Image.open(W_('maps/s1b_labels.png')))
    head = load_rgb(W_('work/s4b_result.png'))
    allowed = np.asarray(Image.open(ALLOWED).convert('L')) > 127
    J = json.load(open(W_('maps/s1b_lines.json')))
    head, si = S5B.silhouette(head, load_rgb(V14['bare']), allowed, J, s1=load_rgb(W_('work/s1_bare.png')))
    info['ahoge_px'] = si['ahoge_px']
    info['silhouette_reset_px'] = si['reset_px']
    head = S5B.add_hair(head, lab)
    head = edge_sharpen(head, allowed.astype(np.float64))
    save_rgb(W_('work/s5_hair.png'), head)
    outs = {}
    for kind in ('bare', 'clothed'):
        v14 = load_rgb(V14[kind])
        img = head.copy()
        if kind == 'clothed':
            img, vm, sh = VI.add_visor(img, lab)
            img = S5.cap_shine(img, lab)
            # cap shine only on the cap above the visor
        img, bg = bg_clean(img, v14, allowed)
        fin = np.where(allowed[..., None], img, v14)
        save_rgb(W_('%s_v17face%s.png' % (kind, SUFFIX)), fin)
        outs[kind] = fin
    json.dump(info, open(W_('work/build_info.json'), 'w'), indent=1, default=str)
    print(json.dumps(info, indent=1, default=str))


if __name__ == '__main__':
    main()
