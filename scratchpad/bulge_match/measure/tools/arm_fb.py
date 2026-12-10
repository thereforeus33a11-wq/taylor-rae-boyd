"""Hand / elbow / shoulder heights in the front and back views (display set), read-only. -> _arm_fb.json"""
import json
import sys

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, '.')
from common import DISP, OUT, md5, load, luma, figure_mask
from armlib import r1, masks

R = {}
for view in ('front', 'back'):
    path = DISP + 'clothed_%s.png' % view
    a = load(path)
    L, skin, neutral, neutral_s = masks(a)
    fig, _, _ = figure_mask(a)
    out = {'md5': md5(path)}
    lab, n = ndi.label(neutral_s[950:1450])
    sizes = ndi.sum(neutral_s[950:1450], lab, range(1, n + 1))
    gl = []
    for k in np.argsort(sizes)[::-1][:12]:
        m = lab == k + 1
        yy, xx = np.where(m)
        cx = xx.mean()
        if 400 < cx < 1264 or sizes[k] < 1500:
            continue
        gl.append((cx, m))
    for cx, m in sorted(gl, key=lambda t: t[0])[:1] + sorted(gl, key=lambda t: t[0])[-1:]:
        side_img = 'image_left' if cx < 832 else 'image_right'
        his = {('front', 'image_left'): 'his_right', ('front', 'image_right'): 'his_left',
               ('back', 'image_left'): 'his_left', ('back', 'image_right'): 'his_right'}[(view, side_img)]
        g = np.zeros_like(neutral)
        g[950:1450] = m
        g = ndi.binary_fill_holes(g)
        gy, gx = np.where(g)
        gbox = [int(gx.min()), int(gy.min()), int(gx.max()), int(gy.max())]
        # forearm skin above the glove: skin component touching the glove's top 15 rows
        sk = skin & ~g
        slab, sn = ndi.label(sk[700:1450, max(0, gbox[0] - 260):gbox[2] + 260])
        ox, oy = max(0, gbox[0] - 260), 700
        gd = ndi.binary_dilation(g, iterations=10)[700:1450, ox:gbox[2] + 260]
        comps = []
        for k in range(1, sn + 1):
            cm = slab == k
            if cm.sum() < 30 or not (cm & gd).any():
                continue
            yy, xx = np.where(cm)
            comps.append({'m': cm, 'y0': int(yy.min() + oy), 'y1': int(yy.max() + oy), 'x0': int(xx.min() + ox),
                          'x1': int(xx.max() + ox), 'px': int(cm.sum())})
        fore = max([c for c in comps if c['y0'] < gbox[1]], key=lambda c: c['px'])
        # cuff top row = per column lowest forearm px touching glove; report median over the glove's top edge
        fm = fore['m']
        cuff_rows = []
        for x in range(fore['x0'] - ox, fore['x1'] - ox + 1):
            col = np.where(fm[:, x])[0]
            if len(col) and gd[min(col.max() + 3, gd.shape[0] - 1), x]:
                cuff_rows.append(int(col.max() + oy))
        fingers = [c for c in comps if c is not fore and c['y0'] > gbox[1] + 10]
        # fingertips: lowest figure px in each finger's column band, connected below the finger (nails on bg)
        tips = []
        for c in fingers:
            yb = c['y1']
            xs = np.where(c['m'][yb - oy])[0] + ox
            xm = int(xs.mean())
            y = yb
            while y < 1500 and fig[y + 1, xm - 3:xm + 4].any():
                y += 1
                cols = np.where(fig[y, xm - 6:xm + 7])[0]
                if len(cols):
                    xm = int(xm - 6 + cols.mean())
            tips.append({'skin_box': [c['x0'], c['y0'], c['x1'], c['y1']], 'tip': [xm, y]})
        # elbow: blush centroid on the forearm/upper-arm skin component of this arm (rows 750-1050)
        arm_full = np.zeros_like(skin)
        arm_full[700:1450, ox:gbox[2] + 260] = fm
        lab2, _ = ndi.label(skin[650:1100])
        ids = set(lab2[arm_full[650:1100]].ravel()) - {0}
        armc = np.isin(lab2, list(ids))
        red = (a[650:1100, :, 0] - a[650:1100, :, 1])
        base = np.median(red[armc])
        wgt = np.clip(red - base - 15, 0, None) * armc
        ys_, xs_ = np.mgrid[650:1100, 0:a.shape[1]]
        ec = [r1((wgt * xs_).sum() / wgt.sum()), r1((wgt * ys_).sum() / wgt.sum())]
        out[his] = {'image_side': side_img, 'glove_box': gbox,
                    'cuff_top_row_median': int(np.median(cuff_rows)) if cuff_rows else None,
                    'cuff_top_rows_min_max': [min(cuff_rows), max(cuff_rows)] if cuff_rows else None,
                    'finger_skin_top_row_min': min(c['y0'] for c in fingers) if fingers else None,
                    'fingers': tips,
                    'fingertip_lowest_row': max(t['tip'][1] for t in tips) if tips else None,
                    'hand_box': [min([gbox[0]] + [t['skin_box'][0] for t in tips]), gbox[1],
                                 max([gbox[2]] + [t['skin_box'][2] for t in tips]),
                                 max([gbox[3]] + [t['tip'][1] for t in tips])],
                    'elbow_blush_centroid': ec}
    R[view] = out
json.dump(R, open(OUT + 'tools/_arm_fb.json', 'w'), indent=1)
for v in R:
    for k in R[v]:
        if k == 'md5':
            continue
        o = R[v][k]
        print(v, k, o['image_side'], 'glove', o['glove_box'], 'cuff', o['cuff_top_row_median'], o['cuff_top_rows_min_max'],
              'fingtop', o['finger_skin_top_row_min'], 'tips', [t['tip'] for t in o['fingers']], 'low', o['fingertip_lowest_row'],
              'elbow', o['elbow_blush_centroid'])
