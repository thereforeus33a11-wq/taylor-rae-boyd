#!/usr/bin/env python3
"""register.py - registration of v14's eyes, brows, mouth and freckle band onto v15face's positions.

Usage:
  python register.py --v15 r1|r2 [--kind clothed] --out maps/registration_r1.json [--sheet maps/registration_r1.png]

Inputs: the region maps of v14 and v15face (regionmap.py: maps/v14_clothed_*, maps/r1_clothed_*), plus the
hand-checked v14 landmarks of the v16 job (fix16/front/measure/v14_landmarks.json: the hidden L inner eye corner
and the v14 eye corners/brows were checked on 10-14x zooms; those values are preferred over the automatic ones).

Per feature (eye_L, eye_R, brow_L, brow_R, mouth, freckle_L, freckle_R, freckle_nose, freckle_band, face):
  1. landmark fits v14 -> v15: SIMILARITY (scale, rotation, translation) and AFFINE, least squares, with the
     residual of every landmark (px) and the rms,
  2. for eyes, brows and mouth a mask refinement: ECC (cv2.findTransformECC, MOTION_AFFINE, Gaussian-blurred
     masks) started from the landmark similarity; reported with the mask IoU before / after and the chamfer
     distance between the two outlines (mean and p90, px) as the residual,
  3. for the freckle bands (dot clouds, no point correspondences): affine from moments (centroid + covariance,
     symmetric stretch, no rotation), refined by ICP on the dots; residual = mean / p90 nearest-dot distance
     (both directions) and the correlation of the two dot-density maps (Gaussian sigma 4 px).
A transform 'A' is a 2x3 matrix [[a, b, tx], [c, d, ty]] mapping v14 (x, y) to v15 (x', y').
The sheet shows, at 3x per feature, the v15 outline (magenta) and the v14 outline mapped by the chosen transform
(green); freckles: v15 dots (magenta) and mapped v14 dots (green).
"""
import argparse
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f17lib import F17, ROOT, V14, V15, jdump, jload, load_rgb
from regionmap import ID

V14_HAND = os.path.join(ROOT, 'fix16/front/measure/v14_landmarks.json')


def fit_similarity(P, Q):
    P, Q = np.asarray(P, float), np.asarray(Q, float)
    mp, mq = P.mean(0), Q.mean(0)
    X, Yq = P - mp, Q - mq
    a = (X * Yq).sum() / max((X ** 2).sum(), 1e-9)
    b = (X[:, 0] * Yq[:, 1] - X[:, 1] * Yq[:, 0]).sum() / max((X ** 2).sum(), 1e-9)
    A = np.array([[a, -b], [b, a]])
    t = mq - A @ mp
    M = np.hstack([A, t[:, None]])
    s = float(np.hypot(a, b))
    th = float(np.degrees(np.arctan2(b, a)))
    return M, s, th


def fit_affine(P, Q):
    P, Q = np.asarray(P, float), np.asarray(Q, float)
    if len(P) < 3:
        return None
    X = np.hstack([P, np.ones((len(P), 1))])
    sol, *_ = np.linalg.lstsq(X, Q, rcond=None)
    return sol.T


def apply(M, P):
    P = np.asarray(P, float)
    return P @ np.asarray(M)[:, :2].T + np.asarray(M)[:, 2]


def residuals(M, P, Q):
    r = np.linalg.norm(apply(M, P) - np.asarray(Q, float), axis=1)
    return [round(float(v), 2) for v in r], round(float(np.sqrt((r ** 2).mean())), 3)


def decompose(M):
    A = np.asarray(M)[:, :2]
    sx = float(np.hypot(A[0, 0], A[1, 0]))
    th = float(np.degrees(np.arctan2(A[1, 0], A[0, 0])))
    sh = float((A[0, 0] * A[0, 1] + A[1, 0] * A[1, 1]) / max(sx, 1e-9))
    sy = float(np.linalg.det(A) / max(sx, 1e-9))
    return dict(scale_x=round(sx, 4), scale_y=round(sy, 4), rot_deg=round(th, 3), shear=round(sh / max(sy, 1e-9), 4),
                tx=round(float(M[0][2]), 2), ty=round(float(M[1][2]), 2))


def outline(mask):
    m = mask.astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not cs:
        return np.zeros((0, 2))
    return np.vstack([c.reshape(-1, 2) for c in cs]).astype(float)


def chamfer(A, B):
    if len(A) == 0 or len(B) == 0:
        return float('nan'), float('nan')
    da, _ = cKDTree(B).query(A)
    db, _ = cKDTree(A).query(B)
    d = np.concatenate([da, db])
    return round(float(d.mean()), 3), round(float(np.percentile(d, 90)), 3)


def warp_mask(mask, M, shape):
    return cv2.warpAffine(mask.astype(np.float32), np.asarray(M, np.float32), (shape[1], shape[0]),
                          flags=cv2.INTER_LINEAR) > 0.5


def iou(a, b):
    u = (a | b).sum()
    return round(float((a & b).sum() / u), 4) if u else float('nan')


def ecc_refine(src_mask, dst_mask, M0, box):
    x0, y0, x1, y1 = box
    S = cv2.GaussianBlur(src_mask.astype(np.float32), (0, 0), 1.5)
    D = cv2.GaussianBlur(dst_mask.astype(np.float32), (0, 0), 1.5)
    # ECC estimates the warp w with D(x) ~ S(w(x)): it maps destination -> source, so invert M0 first
    Minv = cv2.invertAffineTransform(np.asarray(M0, np.float32))
    # work in the box frame
    T = np.array([[1, 0, x0], [0, 1, y0]], np.float32)
    Mb = Minv.copy()
    Mb[:, 2] = Minv[:, :2] @ np.array([x0, y0], np.float32) + Minv[:, 2]
    tpl = D[y0:y1, x0:x1]
    try:
        crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6)
        cc, W = cv2.findTransformECC(tpl, S, Mb.astype(np.float32), cv2.MOTION_AFFINE, crit, None, 1)
    except cv2.error:
        return None, None
    # W maps box coords of D to full coords of S: x_s = W[:, :2] (x_d - [x0, y0]) + W[:, 2]
    Wf = W.copy()
    Wf[:, 2] = W[:, 2] - W[:, :2] @ np.array([x0, y0], np.float32)
    Mf = cv2.invertAffineTransform(Wf)
    return Mf, float(cc)


def pt(v):
    return [float(v[0]), float(v[1])]


def eye_points(f, side, hand=None):
    """Landmarks of one eye: iris centre, opening out / in corners, top and bottom of the opening at the iris
    column, liner wing tip."""
    e = f['eye_' + side]
    P = dict(iris=pt(e['iris_c']), out=pt(e['opening_out']), inn=pt(e['opening_in']),
             top=[e['iris_c'][0], e['opening_top']], bot=[e['iris_c'][0], e['opening_bot']], wing=pt(e['wing']))
    if hand is not None:
        h = hand['eye_' + side]
        P.update(out=h['out'], inn=h['in'], top=h['top'], bot=h['bot'], wing=h['wing'])
        P['iris'] = hand['iris_' + side]['c']
    return P


def brow_points(f, side, hand=None):
    e = f['eye_' + side]
    if 'brow_in' not in e:
        return None
    P = dict(inn=pt(e['brow_in']), out=pt(e['brow_out']), top=pt(e['brow_top']))
    if hand is not None:
        h = hand['brow_' + side]
        P.update(inn=h['in'], out=h['out'])
    return P


def moments_affine(P, Q):
    """Affine from P's dot cloud to Q's: centroid match + symmetric stretch (covariance), no rotation."""
    mp, mq = P.mean(0), Q.mean(0)
    Cp = np.cov((P - mp).T) + 1e-3 * np.eye(2)
    Cq = np.cov((Q - mq).T) + 1e-3 * np.eye(2)

    def sqrtm(C):
        w, V = np.linalg.eigh(C)
        return V @ np.diag(np.sqrt(np.maximum(w, 1e-9))) @ V.T
    A = sqrtm(Cq) @ np.linalg.inv(sqrtm(Cp))
    t = mq - A @ mp
    return np.hstack([A, t[:, None]])


def icp_affine(P, Q, M0, iters=30):
    M = np.asarray(M0, float)
    tree = cKDTree(Q)
    for _ in range(iters):
        Pm = apply(M, P)
        d, j = tree.query(Pm)
        keep = d < np.percentile(d, 85) + 1e-6
        Mn = fit_affine(P[keep], Q[j[keep]])
        # regularise toward a similarity: blend 50 % with the similarity fit (dot clouds are sparse)
        Ms, _, _ = fit_similarity(P[keep], Q[j[keep]])
        M = 0.5 * Mn + 0.5 * Ms
    return M


def density_corr(P, Q, box, sigma=4.0):
    x0, y0, x1, y1 = box
    H, W = y1 - y0, x1 - x0

    def dmap(Z):
        m = np.zeros((H, W))
        for x, y in Z:
            xi, yi = int(round(x - x0)), int(round(y - y0))
            if 0 <= xi < W and 0 <= yi < H:
                m[yi, xi] += 1
        return ndi.gaussian_filter(m, sigma)
    a, b = dmap(P), dmap(Q)
    a, b = a - a.mean(), b - b.mean()
    return round(float((a * b).sum() / max(np.sqrt((a * a).sum() * (b * b).sum()), 1e-9)), 4)


def nn_resid(P, Q):
    d1, _ = cKDTree(Q).query(P)
    d2, _ = cKDTree(P).query(Q)
    d = np.concatenate([d1, d2])
    return round(float(d.mean()), 3), round(float(np.percentile(d, 90)), 3)


def run(v15, kind, out, sheet):
    mdir = os.path.join(F17, 'maps')
    f14 = jload(os.path.join(mdir, 'v14_%s_features.json' % kind))
    f15 = jload(os.path.join(mdir, '%s_%s_features.json' % (v15, kind)))
    l14 = np.asarray(Image.open(os.path.join(mdir, 'v14_%s_labels.png' % kind)))
    l15 = np.asarray(Image.open(os.path.join(mdir, '%s_%s_labels.png' % (v15, kind))))
    hand = jload(V14_HAND) if os.path.exists(V14_HAND) else None
    res = dict(v14=V14[kind], v15=V15[(v15, kind)], note=__doc__.split('\n\n')[0], features={})
    shape = l14.shape
    vis = []
    for side in ('L', 'R'):
        # ---- eye
        p14 = eye_points(f14, side, hand)
        p15 = eye_points(f15, side)
        keys = ['iris', 'out', 'inn', 'top', 'bot', 'wing']
        P = np.array([p14[k] for k in keys])
        Q = np.array([p15[k] for k in keys])
        Ms, s, th = fit_similarity(P, Q)
        Ma = fit_affine(P, Q)
        rs, rms_s = residuals(Ms, P, Q)
        ra, rms_a = residuals(Ma, P, Q)
        m14 = np.isin(l14, [ID['white'], ID['iris'], ID['liner']])
        m15 = np.isin(l15, [ID['white'], ID['iris'], ID['liner']])
        cx, cy = p15['iris']
        box = (int(cx - 70), int(cy - 40), int(cx + 70), int(cy + 30))
        cx14, cy14 = p14['iris']
        sel14 = np.zeros(shape, bool)
        sel14[int(cy14 - 40):int(cy14 + 30), int(cx14 - 70):int(cx14 + 70)] = True
        sel15 = np.zeros(shape, bool)
        sel15[box[1]:box[3], box[0]:box[2]] = True
        a14, a15 = m14 & sel14, m15 & sel15
        before = warp_mask(a14, Ms, shape)
        Me, cc = ecc_refine(a14, a15, Ms, box)
        after = warp_mask(a14, Me, shape) if Me is not None else before
        ch_s = chamfer(outline(before), outline(a15))
        ch_e = chamfer(outline(after), outline(a15)) if Me is not None else (None, None)
        res['features']['eye_' + side] = dict(
            landmarks=keys, v14=P.round(2), v15=Q.round(2),
            similarity=dict(A=Ms.round(5), scale=round(s, 4), rot_deg=round(th, 3), residuals=rs, rms=rms_s),
            affine=dict(A=Ma.round(5), **decompose(Ma), residuals=ra, rms=rms_a),
            ecc=dict(A=None if Me is None else np.asarray(Me).round(5), cc=cc,
                     **({} if Me is None else decompose(Me)),
                     iou_similarity=iou(before, a15), iou_ecc=iou(after, a15),
                     chamfer_similarity=ch_s, chamfer_ecc=ch_e),
            mask='white + iris + liner')
        vis.append(('eye_' + side, box, outline(a15), outline(after), None, None))
        # ---- brow
        b14 = brow_points(f14, side, hand)
        b15 = brow_points(f15, side)
        if b14 and b15:
            keys = ['inn', 'out', 'top']
            P = np.array([b14[k] for k in keys])
            Q = np.array([b15[k] for k in keys])
            Ms, s, th = fit_similarity(P, Q)
            Ma = fit_affine(P, Q)
            rs, rms_s = residuals(Ms, P, Q)
            ra, rms_a = residuals(Ma, P, Q)
            m14 = l14 == ID['brow']
            m15 = l15 == ID['brow']
            m14 &= (np.arange(shape[1])[None, :] < 800) if side == 'L' else (np.arange(shape[1])[None, :] >= 790)
            m15 &= (np.arange(shape[1])[None, :] < 810) if side == 'L' else (np.arange(shape[1])[None, :] >= 790)
            ys, xs = np.nonzero(m15)
            box = (int(xs.min() - 15), int(ys.min() - 15), int(xs.max() + 15), int(ys.max() + 15))
            before = warp_mask(m14, Ms, shape)
            Me, cc = ecc_refine(m14, m15, Ms, box)
            after = warp_mask(m14, Me, shape) if Me is not None else before
            res['features']['brow_' + side] = dict(
                landmarks=keys, v14=P.round(2), v15=Q.round(2),
                similarity=dict(A=Ms.round(5), scale=round(s, 4), rot_deg=round(th, 3), residuals=rs, rms=rms_s),
                affine=dict(A=Ma.round(5), **decompose(Ma), residuals=ra, rms=rms_a, note='exact with 3 points'),
                ecc=dict(A=None if Me is None else np.asarray(Me).round(5), cc=cc,
                         iou_similarity=iou(before, m15), iou_ecc=iou(after, m15),
                         chamfer_similarity=chamfer(outline(before), outline(m15)),
                         chamfer_ecc=chamfer(outline(after), outline(m15))),
                thickness=dict(v14_med=f14['eye_' + side].get('brow_thick_med'),
                               v15_med=f15['eye_' + side].get('brow_thick_med'),
                               v14_len=f14['eye_' + side].get('brow_len'), v15_len=f15['eye_' + side].get('brow_len')))
            vis.append(('brow_' + side, box, outline(m15), outline(after), None, None))
    # ---- mouth
    if 'mouth' in f14 and 'mouth' in f15:
        P14 = [f14['mouth']['L'], f14['mouth']['R']]
        if hand is not None:
            P14 = [hand['mouth']['L'], hand['mouth']['R']]
        P15 = [f15['mouth']['L'], f15['mouth']['R']]
        P = np.array(P14 + [np.mean(P14, 0).tolist()])
        Q = np.array(P15 + [np.mean(P15, 0).tolist()])
        Ms, s, th = fit_similarity(P[:2], Q[:2])
        rs, rms_s = residuals(Ms, P, Q)
        m14 = l14 == ID['mouth']
        m15 = l15 == ID['mouth']
        ys, xs = np.nonzero(m15)
        box = (int(xs.min() - 15), int(ys.min() - 12), int(xs.max() + 15), int(ys.max() + 12))
        before = warp_mask(m14, Ms, shape)
        res['features']['mouth'] = dict(
            landmarks=['L', 'R', 'mid'], v14=P.round(2), v15=Q.round(2),
            similarity=dict(A=Ms.round(5), scale=round(s, 4), rot_deg=round(th, 3), residuals=rs, rms=rms_s,
                            note='exact through the two corners; the mid residual is the bow mismatch'),
            iou_similarity=iou(before, m15), chamfer_similarity=chamfer(outline(before), outline(m15)),
            length=dict(v14=float(np.linalg.norm(np.subtract(*P14))), v15=float(np.linalg.norm(np.subtract(*P15)))),
            thickness=dict(v14_med=f14['mouth'].get('thick_med'), v15_med=f15['mouth'].get('thick_med')))
        vis.append(('mouth', box, outline(m15), outline(before), None, None))
    # ---- freckle bands
    d14 = jload(os.path.join(mdir, 'v14_%s_freckles.json' % kind))
    d15 = jload(os.path.join(mdir, '%s_%s_freckles.json' % (v15, kind)))
    P_all = np.array([[d['x'], d['y']] for d in d14])
    Q_all = np.array([[d['x'], d['y']] for d in d15])
    groups = dict(freckle_L=lambda Z: Z[:, 0] < 786, freckle_R=lambda Z: Z[:, 0] > 814,
                  freckle_nose=lambda Z: np.abs(Z[:, 0] - 800) <= 14, freckle_band=lambda Z: np.ones(len(Z), bool))
    for name, g in groups.items():
        P, Q = P_all[g(P_all)], Q_all[g(Q_all)]
        if len(P) < 3 or len(Q) < 3:
            res['features'][name] = dict(skipped=True, n_v14=int(len(P)), n_v15=int(len(Q)))
            continue
        M0 = moments_affine(P, Q)
        M1 = icp_affine(P, Q, M0)
        box = (int(min(P[:, 0].min(), Q[:, 0].min()) - 10), int(min(P[:, 1].min(), Q[:, 1].min()) - 10),
               int(max(P[:, 0].max(), Q[:, 0].max()) + 10), int(max(P[:, 1].max(), Q[:, 1].max()) + 10))
        res['features'][name] = dict(
            n_v14=int(len(P)), n_v15=int(len(Q)),
            centroid_v14=P.mean(0).round(2), centroid_v15=Q.mean(0).round(2),
            spread_v14=P.std(0).round(2), spread_v15=Q.std(0).round(2),
            moments=dict(A=M0.round(5), **decompose(M0), nn_resid=nn_resid(apply(M0, P), Q),
                         density_corr=density_corr(apply(M0, P), Q, box)),
            icp=dict(A=M1.round(5), **decompose(M1), nn_resid=nn_resid(apply(M1, P), Q),
                     density_corr=density_corr(apply(M1, P), Q, box)),
            unmoved=dict(nn_resid=nn_resid(P, Q), density_corr=density_corr(P, Q, box)),
            A=M1.round(5), note='A = icp (use for freckles.py --layout v14map)')
        if name in ('freckle_L', 'freckle_R'):
            vis.append((name, box, None, None, Q, apply(M1, P)))
    # ---- whole face (context): eyes' centres + chin
    try:
        P = np.array([eye_points(f14, 'L', hand)['iris'], eye_points(f14, 'R', hand)['iris'],
                      hand['chin'] if hand else f14['chin']])
        Q = np.array([f15['eye_L']['iris_c'], f15['eye_R']['iris_c'], f15['chin']])
        Ms, s, th = fit_similarity(P, Q)
        rs, rms_s = residuals(Ms, P, Q)
        res['features']['face'] = dict(landmarks=['iris_L', 'iris_R', 'chin'], v14=P.round(2), v15=Q.round(2),
                                       similarity=dict(A=Ms.round(5), scale=round(s, 4), rot_deg=round(th, 3),
                                                       residuals=rs, rms=rms_s))
    except Exception as ex:
        res['features']['face'] = dict(error=str(ex))
    jdump(out, res)
    if sheet:
        draw_sheet(vis, V15[(v15, kind)], sheet)
    return res


def draw_sheet(vis, img15, path, sc=3):
    rgb = load_rgb(img15)
    tiles = []
    for name, box, o15, o14, d15, d14 in vis:
        x0, y0, x1, y1 = box
        sub = rgb[y0:y1, x0:x1]
        im = Image.fromarray(np.clip(sub * 0.6 + 100, 0, 255).astype(np.uint8)).resize(((x1 - x0) * sc, (y1 - y0) * sc), Image.NEAREST)
        d = ImageDraw.Draw(im)
        if o15 is not None:
            for x, y in o15:
                d.point(((x - x0 + 0.5) * sc, (y - y0 + 0.5) * sc), fill=(255, 0, 255))
            for x, y in o14:
                d.point(((x - x0 + 0.5) * sc, (y - y0 + 0.5) * sc), fill=(0, 170, 0))
        else:
            for x, y in d15:
                X, Y = (x - x0 + 0.5) * sc, (y - y0 + 0.5) * sc
                d.ellipse([X - 4, Y - 4, X + 4, Y + 4], outline=(255, 0, 255))
            for x, y in d14:
                X, Y = (x - x0 + 0.5) * sc, (y - y0 + 0.5) * sc
                d.ellipse([X - 2, Y - 2, X + 2, Y + 2], fill=(0, 170, 0))
        d.text((4, 4), name, fill=(0, 0, 0))
        tiles.append(im)
    W = max(t.width for t in tiles)
    cols = 2
    rows = (len(tiles) + 1) // 2
    hs = [max(t.height for t in tiles[r * 2:r * 2 + 2]) for r in range(rows)]
    S = Image.new('RGB', (cols * W + 10, sum(hs) + 10 * rows), 'white')
    y = 0
    for r in range(rows):
        for c in range(2):
            i = r * 2 + c
            if i < len(tiles):
                S.paste(tiles[i], (c * (W + 10), y))
        y += hs[r] + 10
    S.save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--v15', default='r1')
    ap.add_argument('--kind', default='clothed')
    ap.add_argument('--out', required=True)
    ap.add_argument('--sheet', default=None)
    a = ap.parse_args()
    r = run(a.v15, a.kind, a.out, a.sheet)
    for k, v in r['features'].items():
        if 'similarity' in v:
            line = '%-13s sim s %.3f rot %+.2f rms %.2f' % (k, v['similarity']['scale'], v['similarity']['rot_deg'],
                                                             v['similarity']['rms'])
            if 'affine' in v and v['affine'].get('rms') is not None:
                line += ' | aff rms %.2f' % v['affine']['rms']
            if 'ecc' in v:
                line += ' | ecc IoU %s -> %s chamfer %s -> %s' % (v['ecc']['iou_similarity'], v['ecc']['iou_ecc'],
                                                                  v['ecc']['chamfer_similarity'], v['ecc']['chamfer_ecc'])
            print(line)
        elif 'icp' in v:
            print('%-13s n %d -> %d  icp s %.3f/%.3f nn %s corr %s (unmoved nn %s corr %s)' % (
                k, v['n_v14'], v['n_v15'], v['icp']['scale_x'], v['icp']['scale_y'], v['icp']['nn_resid'],
                v['icp']['density_corr'], v['unmoved']['nn_resid'], v['unmoved']['density_corr']))


if __name__ == '__main__':
    main()
