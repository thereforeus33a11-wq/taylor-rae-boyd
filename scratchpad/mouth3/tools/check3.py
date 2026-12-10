"""Checks for R1-R4 (reads options/<R>/front.png; prints a JSON dict per option)."""
import sys, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, '.')
import build3 as B
PLAN_B = {k: [tuple(v) for v in B.Geo(k).g['bites'].values()] for k in B.PLAN}
base = B.load_base().astype(int)
jaw = B.jaw_mask(base.astype(np.uint8))
chord = lambda x: 459.3 - 0.105 * (x - 841.0)
def lab(c):
    import cv2
    return cv2.cvtColor(np.uint8([[c]]), cv2.COLOR_RGB2LAB)[0, 0].astype(float) * [100 / 255, 1, 1] - [0, 128, 128]
res = {}
src = sys.argv[1]
for k in sys.argv[2:]:
    a = np.asarray(Image.open(src % k).convert('RGB')).astype(int)
    G = B.Geo(k)
    ch = np.any(a != base, 2)
    ys, xs = np.where(ch)
    rg = a[..., 0] - a[..., 1]
    lip = np.zeros(rg.shape, bool); lip[440:480, 798:890] = rg[440:480, 798:890] >= 58
    lab_, n = ndi.label(lip); big = lab_ == (np.bincount(lab_.ravel())[1:].argmax() + 1)
    lx = np.where(big.any(0))[0]
    # teeth pixels
    lum = a @ [299, 587, 114] / 1000
    teeth = (lum > 205) & (np.abs(a[..., 0] - a[..., 2]) < 14) & big.__invert__()
    teeth[:440] = False; teeth[480:] = False; teeth[:, :798] = False; teeth[:, 890:] = False
    yy_, xx_ = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    for (bx, by) in PLAN_B[k]:
        teeth &= np.hypot(xx_ - bx, yy_ - by) > 6
    tl, tn = ndi.label(teeth)
    # core colours (inner lips, x 828-855) vs the base core
    lo_c, up_c = [], []
    for x in range(828, 856):
        for y in range(440, 480):
            if G.llt(x) + 1.5 <= y <= G.bot(x) - 1.5: lo_c.append(a[y, x])
            if G.top(x) + 1.5 <= y <= G.ulb(x) - 1.5: up_c.append(a[y, x])
    lo_c, up_c = np.median(lo_c, 0), np.median(up_c, 0)
    lo_b, up_b = np.median(base[460:466, 828:856].reshape(-1, 3), 0), np.median(base[452:456, 830:852].reshape(-1, 3), 0)
    # skin ring colour check (ring 2-5 px outside the lips, inside the change zone)
    ring = ndi.binary_dilation(big, iterations=6) & ~ndi.binary_dilation(big, iterations=3) & ch
    sk_new = np.median(a[ring], 0); sk_base = np.median(base[ndi.binary_dilation(ring, iterations=0)], 0)
    up = big & (np.mgrid[0:a.shape[0], 0:a.shape[1]][0] < G.ulb(np.arange(a.shape[1]))[None, :])
    lo = big & ~up
    dE = lambda c1, c2: float(np.linalg.norm(lab(np.uint8(c1)) - lab(np.uint8(c2))))
    bl = np.zeros(rg.shape, bool); bl[447:472, 815:868] = (base[447:472, 815:868, 0] - base[447:472, 815:868, 1]) >= 44
    bys = np.arange(a.shape[0])[:, None]
    b_up = bl & (bys < 458); b_lo = bl & (bys > 459)
    res[k] = dict(
        changed_px=int(ch.sum()), changed_bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
        jaw_px_changed=int((ch & jaw).sum()),
        changed_above_446_under_ring=int(ch[:446, 822:854].sum()),
        lip_x_extent=[int(lx.min()), int(lx.max())], lip_width=int(lx.max() - lx.min() + 1),
        plan_width=int(G.CL[0] - G.CR[0]),
        corner_v=[round(float(chord(G.CR[0]) - G.CR[1]), 2), round(float(chord(G.CL[0]) - G.CL[1]), 2)],
        lip_top_min_y_ring=int(np.where(big[:, 824:852].any(1))[0].min()),
        lip_bottom_max_y=int(np.where(big.any(1))[0].max()),
        teeth_blobs=int(tn),
        upper_core='#%02X%02X%02X' % tuple(up_c.astype(int)), upper_core_base='#%02X%02X%02X' % tuple(up_b.astype(int)),
        lower_core='#%02X%02X%02X' % tuple(lo_c.astype(int)), lower_core_base='#%02X%02X%02X' % tuple(lo_b.astype(int)),
        dE_upper_core=round(dE(up_c, up_b), 2), dE_lower_core=round(dE(lo_c, lo_b), 2),
        skin_plain_dE=round(dE(np.median(a[ring & (yy_ < np.array([G.top(x) for x in range(a.shape[1])])[None, :])], 0), np.median(base[ring & (yy_ < np.array([G.top(x) for x in range(a.shape[1])])[None, :])], 0)), 2),
    )
print(json.dumps(res, indent=1))
