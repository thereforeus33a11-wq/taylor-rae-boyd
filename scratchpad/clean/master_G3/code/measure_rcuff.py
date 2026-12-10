"""Measure the metal outside the five crops (the right wrist cuff, A2) against the art before building.
For each item: the art's bright area (luminance > level on the bicubic 2x) near the item vs the item's code area,
the centroid offset, and the median edge offset along the item's boundary normals (where the art crosses the level).
Level 85, as fix2 used for the left cuff. Writes work/measure_rcuff.json."""
import sys, json, numpy as np, cv2
from scipy import ndimage as ndi
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/master_G3/code')
from items_G3 import RCUFF, SRC_DEFAULT, bbox, run_C
from c_metal2 import item_alpha
from c_base import lum
src = sys.argv[1] if len(sys.argv) > 1 else SRC_DEFAULT
out = sys.argv[2] if len(sys.argv) > 2 else '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/master_G3/work/measure_rcuff.json'
fin = cv2.imread(src)[:, :, ::-1].astype(np.float32)
LEV = 85
res = {}
items = RCUFF + [it for it in run_C.CFG['c3_hand_cuff']['items']]     # left cuff as the reference (judged geometry)
for it in items:
    x0, y0, x1, y1 = [int(round(v)) for v in bbox(it, 6)]
    win = fin[y0:y1, x0:x1]; h, w = win.shape[:2]
    L2 = lum(cv2.resize(win, (2 * w, 2 * h), interpolation=cv2.INTER_CUBIC))
    a = item_alpha(it, 2 * h, 2 * w, x0, y0)
    m = a > 0.5
    zone = ndi.binary_dilation(m, iterations=6)
    lab, n = ndi.label((L2 > LEV) & zone)
    keep = np.unique(lab[m & (L2 > LEV)]); bright = np.isin(lab, keep[keep > 0])
    # edge offsets: along the item's own boundary normal, distance to the art's level crossing (2x px; + = art larger)
    d_in = ndi.distance_transform_edt(m); d_out = ndi.distance_transform_edt(~m); sd = d_out - d_in
    gy, gx = np.gradient(ndi.gaussian_filter(sd, 1.0)); g = np.hypot(gx, gy) + 1e-6
    by, bx = np.nonzero(m & ~ndi.binary_erosion(m))
    offs = []
    for yy, xx in zip(by, bx):
        nx, ny = gx[yy, xx] / g[yy, xx], gy[yy, xx] / g[yy, xx]
        ts = np.arange(-6, 6.01, 0.25)
        px = np.clip(xx + ts * nx, 0, 2 * w - 1); py = np.clip(yy + ts * ny, 0, 2 * h - 1)
        v = ndi.map_coordinates(L2, [py, px], order=1)
        cr = np.nonzero((v[:-1] > LEV) & (v[1:] <= LEV))[0]
        if len(cr): offs.append(ts[cr[np.argmin(np.abs(ts[cr]))]])
    cy_a, cx_a = ndi.center_of_mass(m); cy_b, cx_b = ndi.center_of_mass(bright) if bright.any() else (np.nan, np.nan)
    res[it['name']] = dict(area_code_2x=int(m.sum()), area_art_2x=int(bright.sum()),
                           area_ratio=round(float(bright.sum()) / max(int(m.sum()), 1), 3),
                           centroid_shift_1x=[round(float(cx_b - cx_a) / 2, 2), round(float(cy_b - cy_a) / 2, 2)],
                           edge_offset_2x_median=round(float(np.median(offs)), 2) if offs else None, n_edge=len(offs))
    print(it['name'], res[it['name']])
# studs: the radius where the art crosses the half level between the stud body (about 110) and the leather (about 15),
# in 16 directions on the 1x art (bilinear); the level-85 area above undercounts a stud's shaded side
L1 = lum(fin)
for it in RCUFF[:2]:
    cx, cy = it['c']; rr = []
    for ang in np.arange(0, 360, 22.5):
        t = np.deg2rad(ang); rs = np.arange(3, 13.01, 0.1)
        v = ndi.map_coordinates(L1, [cy + rs * np.sin(t), cx + rs * np.cos(t)], order=1)
        cr = np.nonzero((v[:-1] >= 60) & (v[1:] < 60))[0]
        if len(cr): rr.append(float(rs[cr[0]]))
    res[it['name']]['half_level_radius_1x'] = dict(mean=round(float(np.mean(rr)), 2), min=round(float(np.min(rr)), 2), max=round(float(np.max(rr)), 2),
                                                 code_rx_ry=[it['rx'], it['ry']], n=len(rr))
    print(it['name'], res[it['name']]['half_level_radius_1x'])
json.dump(dict(level=LEV, source=src, items=res, note='spikes sit in the grey outline band (170), so their level-85 area also counts band pixels; they were checked by eye at 6x (look/inv_rcuff_items.png)'), open(out, 'w'), indent=1)
