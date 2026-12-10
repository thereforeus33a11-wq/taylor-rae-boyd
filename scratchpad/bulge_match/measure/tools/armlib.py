"""Arm and hand measurements on the DISPLAY side views (fly_closed/final), read-only.
Frame: his-right is mirrored (x' = 1663 - x) so both side views face image-left; y unchanged.
Writes _arm_raw.json (all numbers) and _arm_masks.npz (masks for the overlays)."""
import json
import sys

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, '.')
from common import (DISP, OUT, W, H, md5, load, luma, figure_mask, front_edge, back_edge, smooth1d)

MIR = W - 1  # x_orig = 1663 - x_mirror


def r1(v):
    return None if v is None or (isinstance(v, float) and np.isnan(v)) else round(float(v), 1)


def masks(a):
    L = luma(a)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    ch = a.max(2) - a.min(2)
    skin = (R > 120) & (R - B > 18) & (L > 85)
    neutral = (ch <= 3.5) & (np.abs(B - R) <= 2) & (L < 80)
    neutral_s = ndi.uniform_filter(neutral.astype(float), 5) > 0.6
    return L, skin, neutral, neutral_s


def runs(b):
    d = np.diff(np.concatenate([[0], b.astype(np.int8), [0]]))
    s = np.where(d == 1)[0]
    e = np.where(d == -1)[0] - 1
    return list(zip(s, e))


def track_arm(skin, L, y_seed, x_seed, xlo=760, xhi=1120):
    """Per-row arm skin run, tracked up and down from a seed. Returns {y: (x0, x1)}."""
    sk = ndi.binary_closing(skin, structure=np.ones((1, 3)))
    out = {}
    for direction in (-1, +1):
        prev = None
        y = y_seed
        while 300 < y < 1700:
            rr = [(s + xlo, e + xlo) for s, e in runs(sk[y, xlo:xhi]) if e - s >= 8]
            if prev is None:
                cand = [r for r in rr if r[0] <= x_seed <= r[1]]
            else:
                cand = []
                for r in rr:
                    ov = min(r[1], prev[1]) - max(r[0], prev[0])
                    if ov > 0.4 * (prev[1] - prev[0]):
                        cand.append((ov, r))
                cand = [max(cand)[1]] if cand else []
            if not cand:
                break
            x0, x1 = cand[0]
            if prev is not None:
                pw = prev[1] - prev[0]
                # merged with torso skin in front: re-find the front edge as the darkest px near the old one
                if x0 < prev[0] - 6:
                    seg = L[y, prev[0] - 6:prev[0] + 7]
                    x0 = int(prev[0] - 6 + np.argmin(seg)) + 1
                if x1 > prev[1] + 6:
                    seg = L[y, prev[1] - 6:prev[1] + 7]
                    x1 = int(prev[1] - 6 + np.argmin(seg)) - 1
                if (x1 - x0) < 0.45 * pw:
                    break
            out[y] = (int(x0), int(x1))
            prev = (x0, x1)
            y += direction
    return dict(sorted(out.items()))


def hem_per_column(neutral_s, arm, y_top, n=40):
    """Sleeve/tee hem: for each column inside the top arm rows, the first tee row above the skin."""
    x0, x1 = arm[y_top + n]
    res = {}
    for x in range(x0 + 2, x1 - 1):
        y = y_top + n + 5
        # walk up from inside the arm until we hit tee (neutral dark)
        while y > y_top - 120 and not neutral_s[y, x]:
            y -= 1
        res[x] = y + 1
    return res


def blush_centroid(a, arm, y0, y1):
    R, G = a[..., 0], a[..., 1]
    red = R - G
    vals, ws, ys_, xs_ = [], [], [], []
    base = np.median(np.concatenate([red[y, arm[y][0] + 3:arm[y][1] - 2] for y in range(y0, y1) if y in arm]))
    rows = {}
    for y in range(y0, y1):
        if y not in arm:
            continue
        x0, x1 = arm[y]
        seg = red[y, x0 + 3:x1 - 2] - base - 15
        seg = np.clip(seg, 0, None)
        rows[y] = float(seg.sum())
        for i, v in enumerate(seg):
            if v > 0:
                ws.append(v)
                ys_.append(y)
                xs_.append(x0 + 3 + i)
    ws = np.array(ws)
    cy = float((ws * ys_).sum() / ws.sum())
    cx = float((ws * xs_).sum() / ws.sum())
    rs = np.array([rows.get(y, 0) for y in range(y0, y1)])
    rs_s = smooth1d(rs, 6)
    peak = int(y0 + np.argmax(rs_s))
    above = [y0 + i for i, v in enumerate(rs_s) if v > 0.5 * rs_s.max()]
    return {'centroid': [r1(cx), r1(cy)], 'row_peak': peak, 'rows_half_max': [min(above), max(above)],
            'redness_base': r1(base)}


def elbow_from_edges(arm, y0, y1):
    ys = np.array([y for y in range(y0, y1) if y in arm])
    xb = smooth1d([arm[y][1] for y in ys], 2)
    xf = smooth1d([arm[y][0] for y in ys], 2)
    cl = (xb + xf) / 2
    # back edge: max posterior deviation from the chord
    chord = np.interp(ys, [ys[0], ys[-1]], [xb[0], xb[-1]])
    i = int(np.argmax(xb - chord))
    # centerline: best two-segment fit
    best = None
    for j in range(15, len(ys) - 15):
        e = 0
        for sl in (slice(0, j + 1), slice(j, len(ys))):
            p = np.polyfit(ys[sl], cl[sl], 1)
            e += ((np.polyval(p, ys[sl]) - cl[sl]) ** 2).sum()
        if best is None or e < best[0]:
            best = (e, j)
    jb = best[1]
    p1 = np.polyfit(ys[:jb + 1], cl[:jb + 1], 1)
    p2 = np.polyfit(ys[jb:], cl[jb:], 1)
    bend = float(np.degrees(np.arctan(p2[0]) - np.arctan(p1[0])))
    # front (inner elbow) edge: most anterior concavity = max of (chord - xf)? inner elbow is a dip backwards
    chf = np.interp(ys, [ys[0], ys[-1]], [xf[0], xf[-1]])
    k = int(np.argmax(xf - chf))
    return {'back_edge_point': {'row': int(ys[i]), 'x': r1(xb[i]), 'dev_from_chord_px': r1((xb - chord)[i])},
            'front_edge_most_posterior': {'row': int(ys[k]), 'x': r1(xf[k]), 'dev_px': r1((xf - chf)[k])},
            'centerline_break': {'row': int(ys[jb]), 'x': r1(cl[jb]), 'bend_deg': round(bend, 1)}}


def cuff_top(skin, neutral_s, arm, y_last):
    x0, x1 = arm[y_last - 6]
    res = {}
    for x in range(x0 + 2, x1 - 1):
        y = y_last - 40
        while y < y_last + 60 and not neutral_s[y, x]:
            y += 1
        res[x] = y
    return res


def glove_and_hand(a, L, skin, neutral, neutral_s, cuff, arm):
    xs = sorted(cuff)
    yc = int(np.median(list(cuff.values())))
    xm = int(np.median(xs))
    bx0, bx1, by0, by1 = xm - 200, xm + 160, yc - 15, yc + 320
    sub = neutral_s[by0:by1, bx0:bx1]
    lab, n = ndi.label(sub)
    seed = lab[yc - by0 + 8, xm - bx0]
    if seed == 0:
        seed = np.bincount(lab[yc - by0 + 4:yc - by0 + 14, xm - bx0 - 5:xm - bx0 + 6].ravel()).argmax()
    g = lab == seed
    g = ndi.binary_fill_holes(g)
    gy, gx = np.where(g)
    glove = np.zeros_like(neutral)
    glove[by0:by1, bx0:bx1] = g
    # remove the forearm-above part (should be none) and anything above the cuff
    # skin components touching the glove
    sk = skin.copy()
    sk[glove] = False
    ssub = sk[by0:by1, bx0:bx1]
    slab, sn = ndi.label(ssub)
    gdist = ndi.distance_transform_edt(~g)
    parts = []
    for k in range(1, sn + 1):
        m = slab == k
        if m.sum() < 30:
            continue
        if gdist[m].min() > 10:
            continue
        yy, xx = np.where(m)
        if yy.min() + by0 < yc + 5:  # forearm skin above the cuff
            continue
        parts.append({'m': m, 'x': [int(xx.min() + bx0), int(xx.max() + bx0)],
                      'y': [int(yy.min() + by0), int(yy.max() + by0)], 'px': int(m.sum()),
                      'cx': float(xx.mean() + bx0), 'cy': float(yy.mean() + by0)})
    # glove bottom row per column (knuckle line): lowest glove px per column
    gb = {}
    for x in range(gx.min(), gx.max() + 1):
        col = np.where(g[:, x])[0]
        if len(col):
            gb[x + bx0] = int(col.max() + by0)
    # thumb: the part whose top is highest (comes out of the glove side), fingers: the others
    parts.sort(key=lambda p: p['y'][0])
    gbot_med = None
    thumb = None
    fingers = []
    if parts:
        tops = [p['y'][0] for p in parts]
        lowest_tops = np.median(tops[1:]) if len(tops) > 2 else max(tops)
        for p in parts:
            if p['y'][0] < lowest_tops - 40 and thumb is None:
                thumb = p
            else:
                fingers.append(p)
    # nails: raw-neutral components (not glove) touching each finger/thumb bottom
    Lb = L[by0:by1, bx0:bx1]
    ab = a[by0:by1, bx0:bx1]
    nn = (Lb < 32) & ((ab[..., 2] - ab[..., 0]) <= 1) & ~ndi.binary_dilation(g, iterations=1)
    nlab, _ = ndi.label(nn)
    tips = []
    allm = g.copy()
    for p in ([thumb] if thumb else []) + fingers:
        m = p['m']
        allm |= m
        ring = ndi.binary_dilation(m, iterations=3) & ~m
        yy, xx = np.where(m)
        ylo = yy.mean()
        ids = set(nlab[ring & (np.arange(m.shape[0])[:, None] > ylo)].ravel()) - {0}
        nm = np.zeros_like(m)
        for i in ids:
            cm = nlab == i
            if cm.sum() <= 600:
                nm |= cm
        allm |= nm
        um = m | nm
        uy, ux = np.where(um)
        tip_y = int(uy.max())
        tip_x = float(ux[uy == tip_y].mean())
        sy, sx = np.where(m)
        p['skin_bottom_row'] = int(sy.max() + by0)
        p['nail_px'] = int(nm.sum())
        p['tip'] = [r1(tip_x + bx0), tip_y + by0]
        p['nail_box'] = None
        if nm.any():
            ny, nx = np.where(nm)
            p['nail_box'] = [int(nx.min() + bx0), int(ny.min() + by0), int(nx.max() + bx0), int(ny.max() + by0)]
        tips.append(p)
    hy, hx = np.where(allm)
    hand_box = [int(hx.min() + bx0), int(hy.min() + by0), int(hx.max() + bx0), int(hy.max() + by0)]
    gbox = [int(gx.min() + bx0), int(gy.min() + by0), int(gx.max() + bx0), int(gy.max() + by0)]
    # glove front/back edge every 10 rows
    gedge = {}
    for y in range(gbox[1], gbox[3] + 1, 10):
        row = np.where(g[y - by0])[0]
        if len(row):
            gedge[y] = [int(row.min() + bx0), int(row.max() + bx0)]
    finger_tops = [p['y'][0] for p in fingers]
    hand_mask = np.zeros_like(neutral)
    hand_mask[by0:by1, bx0:bx1] = allm
    clean = lambda p: {k: v for k, v in p.items() if k not in ('m',)}
    partmasks = []
    for p in ([thumb] if thumb else []) + sorted(fingers, key=lambda p: p['cx']):
        fm = np.zeros_like(neutral)
        fm[by0:by1, bx0:bx1] = p['m']
        partmasks.append(fm)
    return {
        'glove_box': gbox, 'glove_px': int(g.sum()),
        'glove_front_back_x_every10': gedge,
        'glove_bottom_knuckle_row_median(finger skin tops)': int(np.median(finger_tops)) if finger_tops else None,
        'thumb': clean(thumb) if thumb else None,
        'fingers': [clean(p) for p in sorted(fingers, key=lambda p: p['cx'])],
        'hand_box': hand_box,
        'fingertip_lowest_row': max(p['tip'][1] for p in tips),
    }, glove, hand_mask, partmasks, (thumb is not None)


