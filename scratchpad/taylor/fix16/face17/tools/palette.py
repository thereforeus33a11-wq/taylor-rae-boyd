#!/usr/bin/env python3
"""palette.py - map v15face's fills to v14's colours, keeping v15's shading.

Default method 'shift': per region class (labels from regionmap.py) both images' class pixels are clustered into
cel TONES by k-means in CIE Lab; each v15 tone goes to its nearest v14 tone in Lab (a tone with none within --max-dist keeps
its colour), so a grey sheen tone goes to the grey sheen tone; every v15 pixel keeps its offset from its tone centre (v15 shading; a*/b* offset scaled
by the class chroma gain) and moves onto the matched v14 tone centre, with Gaussian soft weights over tones.
Method 'lmap' (older): tones by 1-D k-means on L*, matched by rank, piecewise-linear map of L*:
  L'   = the v14 tone level, interpolated between matched tone anchors (so v15's light/shadow pattern and its soft
         gradients stay exactly where they are; only the tone values become v14's),
  a*'  = a*_v14(L') + (a* - a*_v15(L)) * g_a,   b*' likewise (g = v14 / v15 chroma spread per class, clipped),
so the chroma of every tone becomes v14's (v14's saturated colour) while v15's local variation (blush, warm
bounce light) is kept, scaled. Ink, freckle dots and anything outside --classes are not touched. Pixels are mapped
with their own class; an anti-aliased edge pixel between two classes is mapped by the class it was labelled.

Usage:
  python palette.py --src V15.png --src-labels S_labels.png --ref V14.png --ref-labels R_labels.png --out PREFIX
                    [--classes skin,hair,visor,iris,white,rim] [--tones skin=3,hair=3,visor=2,iris=3,white=2,rim=1]
                    [--chroma-gain-clip 0.7,1.5] [--mask ONLY.png] [--method shift|lmap] [--max-dist 15]
Outputs: PREFIX_result.png, PREFIX_report.json (per class: tone anchors src -> ref, mean HSV saturation of src,
         ref and result), PREFIX_ba3x.png (src / result / v14 crops of the face)
"""
import argparse
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f17lib import hsv, jdump, lab2rgb, load_mask, load_rgb, rgb2lab, save_rgb
from regionmap import ID

TONES = dict(skin=3, hair=4, visor=2, iris=3, white=2, rim=1, freckle=1)


def kmeans1d(v, k, seed=1):
    v = np.asarray(v, np.float32).reshape(-1, 1)
    if k <= 1 or len(v) < 10 * k:
        return np.array([float(np.median(v))]), np.zeros(len(v), int)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 50, 0.05)
    cv2.setRNGSeed(seed)
    _, lab, cen = cv2.kmeans(v, k, None, crit, 5, cv2.KMEANS_PP_CENTERS)
    cen = cen.ravel()
    order = np.argsort(cen)
    remap = np.empty(k, int)
    remap[order] = np.arange(k)
    return cen[order], remap[lab.ravel()]


def tone_stats(lab_px, k):
    """Tone anchors of a class: per tone (sorted dark -> light) median L, a, b and a, b spread."""
    L = lab_px[:, 0]
    cen, asg = kmeans1d(L, k)
    rows = []
    for t in range(len(cen)):
        m = asg == t
        if m.sum() < 5:
            continue
        rows.append(dict(L=float(np.median(L[m])), a=float(np.median(lab_px[m, 1])), b=float(np.median(lab_px[m, 2])),
                         sa=float(np.std(lab_px[m, 1])), sb=float(np.std(lab_px[m, 2])), n=int(m.sum())))
    return rows


def build_map(src_rows, ref_rows):
    """Matched anchors (by rank). If the counts differ, both sides are resampled at quantile positions."""
    k = min(len(src_rows), len(ref_rows))
    if len(src_rows) != len(ref_rows):
        def pick(rows):
            idx = np.round(np.linspace(0, len(rows) - 1, k)).astype(int)
            return [rows[i] for i in idx]
        src_rows, ref_rows = pick(src_rows), pick(ref_rows)
    sL = np.array([r['L'] for r in src_rows])
    rL = np.array([r['L'] for r in ref_rows])
    sa = np.array([r['a'] for r in src_rows])
    ra = np.array([r['a'] for r in ref_rows])
    sb = np.array([r['b'] for r in src_rows])
    rb = np.array([r['b'] for r in ref_rows])
    return sL, rL, sa, ra, sb, rb


def interp_ext(x, xp, fp):
    """Linear interpolation with linear extrapolation at both ends (slope of the end segments, 1 if single)."""
    xp = np.asarray(xp, float)
    fp = np.asarray(fp, float)
    if len(xp) == 1:
        return fp[0] + (x - xp[0])
    y = np.interp(x, xp, fp)
    lo = x < xp[0]
    hi = x > xp[-1]
    s0 = (fp[1] - fp[0]) / max(xp[1] - xp[0], 1e-6)
    s1 = (fp[-1] - fp[-2]) / max(xp[-1] - xp[-2], 1e-6)
    s0 = np.clip(s0, 0.5, 2.0)
    s1 = np.clip(s1, 0.5, 2.0)
    y = np.where(lo, fp[0] + (x - xp[0]) * s0, y)
    y = np.where(hi, fp[-1] + (x - xp[-1]) * s1, y)
    return y


def transfer(src, slab, ref, rlab, classes, tones, gclip=(0.7, 1.5), only=None):
    out = src.copy()
    report = {}
    Ls = rgb2lab(src)
    Lr = rgb2lab(ref)
    for cname in classes:
        cid = ID[cname]
        ms = slab == cid
        mr = rlab == cid
        if only is not None:
            ms &= only
        if ms.sum() < 20 or mr.sum() < 20:
            report[cname] = dict(skipped=True, src_px=int(ms.sum()), ref_px=int(mr.sum()))
            continue
        # statistics on the class interior (1 px erosion: no anti-aliased edge pixels)
        mse = ndi.binary_erosion(ms, iterations=1)
        mre = ndi.binary_erosion(mr, iterations=1)
        if mse.sum() < 20:
            mse = ms
        if mre.sum() < 20:
            mre = mr
        k = tones.get(cname, 2)
        srows = tone_stats(Ls[mse], k)
        rrows = tone_stats(Lr[mre], k)
        sL, rL, sa, ra, sb, rb = build_map(srows, rrows)
        px = Ls[ms]
        Lnew = interp_ext(px[:, 0], sL, rL)
        a_src_at = interp_ext(px[:, 0], sL, sa) if len(sL) > 1 else np.full(len(px), sa[0])
        b_src_at = interp_ext(px[:, 0], sL, sb) if len(sL) > 1 else np.full(len(px), sb[0])
        a_ref_at = interp_ext(Lnew, rL, ra) if len(rL) > 1 else np.full(len(px), ra[0])
        b_ref_at = interp_ext(Lnew, rL, rb) if len(rL) > 1 else np.full(len(px), rb[0])
        ga = np.clip(np.std(Lr[mre][:, 1]) / max(np.std(Ls[mse][:, 1]), 1e-3), *gclip)
        gb = np.clip(np.std(Lr[mre][:, 2]) / max(np.std(Ls[mse][:, 2]), 1e-3), *gclip)
        # the per-tone chroma spread is what is scaled; the tone shift itself is exact
        anew = a_ref_at + (px[:, 1] - a_src_at) * ga
        bnew = b_ref_at + (px[:, 2] - b_src_at) * gb
        newlab = np.stack([np.clip(Lnew, 0, 100), anew, bnew], 1)
        rgbn = lab2rgb(newlab.reshape(-1, 1, 3)).reshape(-1, 3)
        out[ms] = np.clip(rgbn, 0, 255)
        _, s_s, v_s = hsv(src[mse])
        _, s_r, v_r = hsv(ref[mre])
        _, s_o, v_o = hsv(np.rint(out[mse]))
        report[cname] = dict(tones=len(sL), src_anchor_Lab=[[round(v, 2) for v in t] for t in zip(sL, sa, sb)],
                             ref_anchor_Lab=[[round(v, 2) for v in t] for t in zip(rL, ra, rb)],
                             chroma_gain=[round(float(ga), 3), round(float(gb), 3)],
                             sat_src=round(float(s_s.mean()), 4), sat_ref=round(float(s_r.mean()), 4),
                             sat_out=round(float(s_o.mean()), 4), val_src=round(float(v_s.mean()), 4),
                             val_ref=round(float(v_r.mean()), 4), val_out=round(float(v_o.mean()), 4),
                             src_px=int(ms.sum()), ref_px=int(mr.sum()))
    return out, report


def kmeans_lab(px, k, seed=1, wL=1.0):
    """k-means on (wL*L, a, b); returns centres (k,3) in plain Lab, labels, per-cluster rms radius."""
    X = px.astype(np.float32).copy()
    X[:, 0] *= wL
    if k <= 1 or len(X) < 20 * k:
        c = np.median(px, 0)[None]
        return c, np.zeros(len(px), int), np.array([float(np.sqrt(((px - c) ** 2).sum(1).mean()))])
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 60, 0.05)
    cv2.setRNGSeed(seed)
    _, lab, cen = cv2.kmeans(X, k, None, crit, 6, cv2.KMEANS_PP_CENTERS)
    lab = lab.ravel()
    C = np.array([np.median(px[lab == j], 0) if (lab == j).any() else cen[j] / [wL, 1, 1] for j in range(k)])
    order = np.argsort(C[:, 0])
    C = C[order]
    remap = np.empty(k, int)
    remap[order] = np.arange(k)
    lab = remap[lab]
    rad = np.array([float(np.sqrt(((px[lab == j] - C[j]) ** 2).sum(1).mean())) if (lab == j).sum() > 2 else 5.0
                    for j in range(k)])
    return C, lab, rad


def transfer_shift(src, slab, ref, rlab, classes, tones, gclip=(0.7, 1.5), only=None, wL=1.0, max_dist=15.0):
    """Tone clusters in Lab (not by L rank: a grey sheen tone is matched to the grey sheen tone), matched one to one
    by Lab distance (nearest, at most max_dist). Every pixel keeps its own offset from its tone centre (v15's shading, scaled in
    a*/b* by the chroma gain) and gets the matched v14 tone centre, with soft (Gaussian) weights over tones so cel
    borders stay smooth."""
    out = src.astype(np.float64).copy()
    report = {}
    Ls = rgb2lab(src)
    Lr = rgb2lab(ref)
    for cname in classes:
        cid = ID[cname]
        ms = slab == cid
        mr = rlab == cid
        if only is not None:
            ms &= only
        if ms.sum() < 20 or mr.sum() < 20:
            report[cname] = dict(skipped=True, src_px=int(ms.sum()), ref_px=int(mr.sum()))
            continue
        mse = ndi.binary_erosion(ms, iterations=1)
        mre = ndi.binary_erosion(mr, iterations=1)
        if mse.sum() < 40:
            mse = ms
        if mre.sum() < 40:
            mre = mr
        k = tones.get(cname, 2)
        Cs, _, rs = kmeans_lab(Ls[mse], k, wL=wL)
        Cr, _, rr = kmeans_lab(Lr[mre], k, wL=wL)
        D = np.sqrt(((Cs[:, None, :] - Cr[None, :, :]) ** 2).sum(-1))
        # nearest v14 tone per v15 tone (many-to-one allowed); a v15 tone with no v14 tone within max_dist keeps
        # its own colour (e.g. a dark strand tone v14 does not have)
        ci = D.argmin(1)
        md = D[np.arange(len(Cs)), ci]
        Cr_m = np.where((md <= max_dist)[:, None], Cr[ci], Cs)
        ga = float(np.clip(np.std(Lr[mre][:, 1]) / max(np.std(Ls[mse][:, 1]), 1e-3), *gclip))
        gb = float(np.clip(np.std(Lr[mre][:, 2]) / max(np.std(Ls[mse][:, 2]), 1e-3), *gclip))
        G = np.array([1.0, ga, gb])
        px = Ls[ms]
        d2 = ((px[:, None, :] - Cs[None, :, :]) ** 2).sum(-1)
        sig = np.maximum(rs, 3.0)[None, :]
        w = np.exp(-0.5 * d2 / sig ** 2) + 1e-12
        w /= w.sum(1, keepdims=True)
        newlab = np.zeros_like(px)
        for j in range(len(Cs)):
            newlab += w[:, j:j + 1] * (Cr_m[j] + (px - Cs[j]) * G)
        newlab[:, 0] = np.clip(newlab[:, 0], 0, 100)
        rgbn = lab2rgb(newlab.reshape(-1, 1, 3)).reshape(-1, 3)
        out[ms] = np.clip(rgbn, 0, 255)
        _, s_s, v_s = hsv(src[mse])
        _, s_r, v_r = hsv(ref[mre])
        _, s_o, v_o = hsv(np.rint(out[mse]))
        report[cname] = dict(method='shift', tones=len(Cs),
                             src_centres_Lab=np.round(Cs, 2).tolist(), ref_centres_Lab=np.round(Cr_m, 2).tolist(),
                             match_dist=np.round(md, 2).tolist(), matched=(md <= max_dist).tolist(), chroma_gain=[round(ga, 3), round(gb, 3)],
                             sat_src=round(float(s_s.mean()), 4), sat_ref=round(float(s_r.mean()), 4),
                             sat_out=round(float(s_o.mean()), 4), val_src=round(float(v_s.mean()), 4),
                             val_ref=round(float(v_r.mean()), 4), val_out=round(float(v_o.mean()), 4),
                             src_px=int(ms.sum()), ref_px=int(mr.sum()))
    return out, report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--src', required=True)
    ap.add_argument('--src-labels', required=True)
    ap.add_argument('--ref', required=True)
    ap.add_argument('--ref-labels', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--classes', default='skin,hair,visor,iris,white,rim')
    ap.add_argument('--tones', default=None)
    ap.add_argument('--chroma-gain-clip', default='0.7,1.5')
    ap.add_argument('--mask', default=None, help='only recolour pixels inside this mask')
    ap.add_argument('--sheet-box', nargs=4, type=int, default=[690, 200, 910, 420])
    ap.add_argument('--max-dist', type=float, default=15.0, help='shift: max Lab distance for a tone match')
    ap.add_argument('--method', choices=['shift', 'lmap'], default='shift',
                    help='shift (default): Lab tone clusters matched by distance, per-pixel offsets kept; '
                         'lmap: L-rank piecewise-linear map (fails when a class has a grey sheen tone)')
    a = ap.parse_args()
    src = load_rgb(a.src)
    ref = load_rgb(a.ref)
    slab = np.asarray(Image.open(a.src_labels))
    rlab = np.asarray(Image.open(a.ref_labels))
    tones = dict(TONES)
    if a.tones:
        for kv in a.tones.split(','):
            k, v = kv.split('=')
            tones[k] = int(v)
    only = load_mask(a.mask, src.shape) if a.mask else None
    gc = tuple(float(v) for v in a.chroma_gain_clip.split(','))
    if a.method == 'shift':
        out, rep = transfer_shift(src, slab, ref, rlab, a.classes.split(','), tones, gc, only, max_dist=a.max_dist)
    else:
        out, rep = transfer(src, slab, ref, rlab, a.classes.split(','), tones, gc, only)
    out = np.rint(out).astype(np.uint8)
    save_rgb(a.out + '_result.png', out)
    jdump(a.out + '_report.json', rep)
    x0, y0, x1, y1 = a.sheet_box
    tiles = [src, np.rint(out), ref]
    ims = [Image.fromarray(t[y0:y1, x0:x1].astype(np.uint8)).resize(((x1 - x0) * 3, (y1 - y0) * 3), Image.NEAREST)
           for t in tiles]
    S = Image.new('RGB', (sum(i.width for i in ims) + 16, ims[0].height), 'white')
    x = 0
    for i in ims:
        S.paste(i, (x, 0))
        x += i.width + 8
    S.save(a.out + '_ba3x.png')
    for k, v in rep.items():
        if v.get('skipped'):
            print('%-6s skipped' % k)
        else:
            print('%-6s tones %d  sat src %.3f ref %.3f out %.3f | val src %.3f ref %.3f out %.3f' % (
                k, v['tones'], v['sat_src'], v['sat_ref'], v['sat_out'], v['val_src'], v['val_ref'], v['val_out']))


if __name__ == '__main__':
    main()
