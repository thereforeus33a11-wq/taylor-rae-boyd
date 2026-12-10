import json, os, sys
import numpy as np, cv2
sys.path.insert(0, '.')
exec(open('../work/probe.py').read().split('item, on, x0')[0])
bg = L.bg
for item, on, box in [('boots_R', ['skin_feet_R'], (440, 1950, 730, 2496)), ('boots_L', ['skin_feet_L'], (935, 1950, 1220, 2496)),
                      ('boots_R', ['socks_R'], (440, 1950, 730, 2496)), ('boots_L', ['socks_L'], (935, 1950, 1220, 2496)),
                      ('gloves_R', ['skin_hands_under_R'], (250, 1050, 460, 1300)), ('gloves_L', ['skin_hands_under_L'], (1210, 1050, 1420, 1300))]:
    x0, y0, x1, y1 = box
    o, _ = compose([item], on, box=box)
    d, _ = compose([], [], box=box)
    foot = (L.rgba(item) if item not in merged else merged[item])[y0:y1, x0:x1, 3] > 0
    ua = under[on[0]][y0:y1, x0:x1, 3]
    # the drawn figure in the off picture: every layer's alpha except the item's
    names = [n for n in L.built() if n != item and n != 'p_septum']
    fig = np.zeros(foot.shape, np.float64)
    for n in names:
        A = (merged[n] if n in merged else L.rgba(n))[y0:y1, x0:x1, 3] / 255.
        fig = 1 - (1 - fig) * (1 - A)
    for n in on + ['jeans_ankles_R', 'jeans_ankles_L']:
        fig = 1 - (1 - fig) * (1 - under[n][y0:y1, x0:x1, 3] / 255.)
    solid = fig > 0.5
    dist = cv2.distanceTransform((~solid).astype(np.uint8), cv2.DIST_L2, 3)
    dev = np.abs(o - bg).max(2)
    ddev = np.abs(d - bg).max(2)
    res = {}
    for lo, hi in ((0, 1.5), (1.5, 3), (3, 6)):
        ring = foot & ~solid & (dist > lo) & (dist <= hi)
        res['ring_%g_%g' % (lo, hi)] = dict(px=int(ring.sum()), mean_dev=round(float(dev[ring].mean()), 2) if ring.any() else None,
                                            over8=int((ring & (dev > 8)).sum()))
    # his own edges, same measure, outside the item's footprint
    far = ~(cv2.dilate(foot.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0)
    for lo, hi in ((0, 1.5), (1.5, 3)):
        ring = far & ~solid & (dist > lo) & (dist <= hi)
        res['his_%g_%g' % (lo, hi)] = dict(px=int(ring.sum()), mean_dev=round(float(dev[ring].mean()), 2) if ring.any() else None)
    # enclosed background pockets that are new
    isbg = dev <= 3
    n, lab, st, _ = cv2.connectedComponentsWithStats(isbg.astype(np.uint8), 4)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
    pockets = [(i, int(st[i, 4])) for i in range(1, n) if i not in border and (foot & (lab == i)).any()]
    res['pockets'] = len(pockets); res['pocket_px'] = sum(p for _, p in pockets)
    print(item, on[0], json.dumps(res))
