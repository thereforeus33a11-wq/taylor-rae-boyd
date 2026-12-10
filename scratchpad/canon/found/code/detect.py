"""Detectors shared by A1 (measure) and A6 (check). Pure numpy/OpenCV; deterministic."""
import numpy as np, cv2
from scipy import ndimage as ndi
from common import to_lab


class Frame:
    """One RGB image in the front frame, with its figure, outline ring and Lab channels."""

    def __init__(self, rgb):
        self.rgb = rgb
        self.H, self.W = rgb.shape[:2]
        self.lab = to_lab(rgb)
        self.L = self.lab[..., 0]
        self.C = np.hypot(self.lab[..., 1], self.lab[..., 2])
        g = rgb.astype(np.float32).mean(2)
        dark = (g < 45).astype(np.uint8)
        n, lb, st, _ = cv2.connectedComponentsWithStats(dark)
        self.bg = lb == lb[0, 0]
        # enclosed background pockets (between a hair lock and the neck, under a choker spike): dark components
        # whose surrounding ring is mostly the grey sticker outline
        olg = ((g > 110) & (g < 215) & (self.C < 6)).astype(np.uint8)
        for i in range(1, n):
            if i == lb[0, 0] or st[i, 4] < 20:
                continue
            x, y, w, h, a = st[i]
            sl = (slice(max(y - 3, 0), y + h + 3), slice(max(x - 3, 0), x + w + 3))
            m = (lb[sl] == i).astype(np.uint8)
            ring = (cv2.dilate(m, np.ones((5, 5), np.uint8)) > 0) & (m == 0)
            if ring.any() and olg[sl][ring].mean() >= 0.65:
                self.bg[sl] |= m.astype(bool)
        self.fig = ~self.bg
        dist = cv2.distanceTransform(self.fig.astype(np.uint8), cv2.DIST_L2, 5)
        ring = self.fig & (dist <= 8) & (self.C < 10) & (g > 95)
        self.outline = ring
        # rows and widths: figure minus the outline core and its outer anti-aliased edge (pixels touching both the
        # outline core and the background); the inner anti-aliased edge counts as figure, as tall5 measured it
        core = self.fig & (dist <= 8) & (self.C < 8) & (g > 120)
        k3 = np.ones((3, 3), np.uint8)
        outer_aa = self.fig & ~core & (cv2.dilate(core.astype(np.uint8), k3) > 0) & (cv2.dilate(self.bg.astype(np.uint8), k3) > 0)
        self.inner = self.fig & ~core & ~outer_aa
        self.interior = self.fig & ~(cv2.dilate(ring.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)

    def runs(self, y, mask=None, minw=4):
        row = (self.fig if mask is None else mask)[int(round(y))]
        r = np.flatnonzero(np.diff(np.r_[0, row.astype(np.int8), 0]))
        return [(int(a), int(b) - 1) for a, b in zip(r[::2], r[1::2]) if b - a >= minw]


def detect_item(fr, it, win_pad=0):
    """Return the measured item dict or None (absent)."""
    x0, y0, x1, y1 = it['win']
    x0 -= win_pad; y0 -= win_pad; x1 += win_pad; y1 += win_pad
    L = fr.L[y0:y1, x0:x1]; C = fr.C[y0:y1, x0:x1]
    inn = fr.interior[y0:y1, x0:x1]
    m = inn & (C < it['cmax']) & (L > it['lmin']) & (L < it['lmax'])
    if it.get('bg') == 'skin':
        # relative to the local skin: darker than it, or much greyer than it
        sk = inn & (C > 6) & (L > 50)
        Lsk = np.percentile(L[sk], 80) if sk.sum() > 20 else 90.0
        Csk = np.percentile(C[sk & (L > Lsk - 12)], 60) if (sk & (L > Lsk - 12)).sum() > 10 else 15.0
        m &= (L < Lsk - it.get('dl', 7)) | (C < it.get('kc', 0.6) * Csk)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, lb, st, ce = cv2.connectedComponentsWithStats(m)
    if n <= 1:
        return None
    sx, sy = it['seed'][0] - x0, it['seed'][1] - y0
    if it.get('mode') == 'union':
        keep = [i for i in range(1, n) if st[i, 4] >= 6]
        if not keep:
            return None
        comp = np.isin(lb, keep)
        return _stats(fr, comp, L, x0, y0, it)
    best, bd = None, 1e9
    for i in range(1, n):
        if st[i, 4] < 6:
            continue
        ys, xs = np.nonzero(lb == i)
        d = np.min((xs - sx) ** 2 + (ys - sy) ** 2)
        if d < bd:
            bd, best = d, i
    if best is None or bd > 9 ** 2:
        return None
    comp = lb == best
    if it.get('fill'):
        comp = ndi.binary_fill_holes(comp)
    return _stats(fr, comp, L, x0, y0, it)


def _stats(fr, comp, L, x0, y0, it):
    y1, x1 = y0 + comp.shape[0], x0 + comp.shape[1]
    ys, xs = np.nonzero(comp)
    lab = fr.lab[y0:y1, x0:x1][comp]
    Lc = L[comp]
    hi = Lc >= np.percentile(Lc, 95)
    return dict(
        cx=float(xs.mean() + x0), cy=float(ys.mean() + y0),
        bbox=[int(xs.min() + x0), int(ys.min() + y0), int(xs.max() + x0), int(ys.max() + y0)],
        area=int(comp.sum()), eqd=float(2 * np.sqrt(comp.sum() / np.pi)),
        lab_mean=[float(v) for v in lab.mean(0)], L_p10=float(np.percentile(Lc, 10)), L_p95=float(np.percentile(Lc, 95)),
        hi_x=float(xs[hi].mean() + x0), hi_y=float(ys[hi].mean() + y0),
        mask=(comp, (x0, y0)))


def metal_candidates(fr, region, lmin=40, lmax=97, cmax=12, min_area=12, max_area=900):
    """Every neutral, mid-to-light blob in `region` (bool mask): used to find extra items."""
    m = region & fr.interior & (fr.C < cmax) & (fr.L > lmin) & (fr.L < lmax)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, lb, st, ce = cv2.connectedComponentsWithStats(m)
    out = []
    for i in range(1, n):
        if min_area <= st[i, 4] <= max_area:
            out.append(dict(cx=float(ce[i][0]), cy=float(ce[i][1]), area=int(st[i, 4]),
                            bbox=[int(st[i, 0]), int(st[i, 1]), int(st[i, 0] + st[i, 2] - 1), int(st[i, 1] + st[i, 3] - 1)]))
    return out


def freckles(fr, box, skin_cmin=14):
    """Freckle dots in a face/body box: small warm dark spots against a smooth local skin field."""
    x0, y0, x1, y1 = box
    L = fr.L[y0:y1, x0:x1].astype(np.float32)
    a = fr.lab[y0:y1, x0:x1, 1].astype(np.float32)
    skin = (fr.C[y0:y1, x0:x1] > skin_cmin) & (L > 55)
    bgL = cv2.GaussianBlur(L, (0, 0), 4.0)
    dog = cv2.GaussianBlur(L, (0, 0), 0.8) - bgL
    bga = cv2.GaussianBlur(a, (0, 0), 4.0)
    da = cv2.GaussianBlur(a, (0, 0), 0.8) - bga
    m = skin & (dog < -2.2) & (da > 1.0)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, lb, st, ce = cv2.connectedComponentsWithStats(m)
    pts = [(float(ce[i][0] + x0), float(ce[i][1] + y0), int(st[i, 4])) for i in range(1, n) if 3 <= st[i, 4] <= 40]
    return pts
