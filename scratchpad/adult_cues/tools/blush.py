"""Face blush reduction (front and his-left), by removing a share of the blurred redness.
Freckles, moles, the under-eye band, liner, lips and piercings keep their detail."""
import numpy as np, cv2
from scipy import ndimage as ndi
import canon as C, paint as P

CFG = {
 'front': dict(roi=(700, 378, 960, 460), base_pts=[(840, 485), (870, 480), (846, 352), (812, 482)],
               lips=[((841, 458), (29, 13))], bands=[(735, 803, 390, 6), (864, 942, 379, 6)],
               keep_extra=[]),
 'hisleft': dict(roi=(660, 325, 820, 485), base_pts=[(735, 470), (750, 480), (770, 460)],
                 lips=[((695, 445), (17, 22))], bands=[(705, 772, 370, 6)],
                 keep_extra=[]),
}


def lower_lid_rows(a, x0, x1, y_guess):
    """Per column, the bottom row of the lower lash line (dark) near y_guess."""
    L = C.lum(a)
    rows = {}
    for x in range(x0, x1):
        col = L[y_guess - 12:y_guess + 10, x]
        ys = np.where(col < 95)[0]
        rows[x] = (y_guess - 12 + ys.max()) if len(ys) else y_guess
    return rows


def masks(a, view):
    cfg = CFG[view]
    x0, y0, x1, y1 = cfg['roi']
    f = a.astype(np.int32); R, G, B = f[..., 0], f[..., 1], f[..., 2]
    L = C.lum(a)
    region = np.zeros(L.shape, bool); region[y0:y1, x0:x1] = True
    skinish = (R > 110) & (R - G > 8) & (R - B > 8)
    lines = (L < 115) & region
    lab, n = ndi.label(lines)
    sz = ndi.sum(np.ones_like(L), lab, range(1, n + 1))
    big = np.isin(lab, np.where(sz > 30)[0] + 1)            # outlines, liner, lash lines, under-eye band core
    very_dark = (L < 60) & (R < 90)                          # black moles, bites, liner cores (not red-brown freckles)
    grey = (np.abs(R - B) < 14) & (np.abs(R - G) < 18) & (L > 60)   # silver piercings, white hair
    spots = (L < cv2.GaussianBlur(L, (0, 0), 4) - 9) & region   # freckles: kept out of the colour field only
    excl = C.dilate(big, 1) | C.dilate(very_dark, 2) | C.dilate(grey, 2)
    yy, xx = np.mgrid[0:C.H, 0:C.W]
    for (cx, cy), (rx, ry) in cfg['lips']:
        excl |= ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1
    for (bx0, bx1, yg, h) in cfg['bands']:
        rows = lower_lid_rows(a, bx0, bx1, yg)
        for x, yb in rows.items():
            excl[yb:yb + h + 1, x] = True
    apply = region & skinish & ~excl
    # taper to zero over 10 px inside the box edges so the change has no hard border
    ramp = np.zeros(L.shape, np.float32)
    yy2, xx2 = np.mgrid[y0:y1, x0:x1]
    dist = np.minimum.reduce([xx2 - x0, x1 - 1 - xx2, yy2 - y0, y1 - 1 - yy2]).astype(np.float32)
    ramp[y0:y1, x0:x1] = np.clip(dist / 10.0, 0, 1)
    apply = C.feather(apply, 0.7) * ramp
    sense = region & skinish & ~C.dilate(spots, 1) & ~excl
    return apply, sense, excl


def reduce(a, view, frac):
    cfg = CFG[view]
    apply, sense, excl = masks(a, view)
    base = P.sample(a, cfg['base_pts'], r=2)
    out, gate = P.reduce_redness(a, cfg['roi'], apply, sense, base, frac, sigma=6)
    return out, dict(base=[round(float(v), 1) for v in base], gate=gate, excl=excl)
