"""jaw.py - symmetric jaw without the black wedge (artist B).

After the warp, the image-left jaw line is clean (v14 pixels, warped onto the target
outline). The image-right jaw is rebuilt from it:
 1. MIRROR: columns x 801..XM on the right take the pixels of columns 1600-x on the
    left (mirror about x = 800, whole pixels, no resampling), from 3 px above the jaw
    line down to y YM. This gives the right jaw line, the pale rim under it, the neck
    line and the neck skin, all v14 pixels. Feathered at the edges.
 2. CORNER: from the right cheek outline (y ~314) to the mirrored line (x ~XM), the
    left side is hidden by the lock, so there is nothing to mirror. There the wedge is
    replaced by the hair below it (per-column vertical stretch of v14's hair, 4x
    Lanczos), and a fitted anti-aliased stroke is drawn whose width and colour are
    measured from the clean left jaw line and the right cheek outline.
"""
import math

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.interpolate import splprep, splev

from common import luma, AXIS

XM = 855            # last mirrored column on the right (source column 745)
YM = 436            # mirror down to here (v14 neck is already a mirror below ~420)
FEATHER_X = 5
CHEEK_Y0 = 306      # the right cheek outline is used as-is above this row


def jaw_line_L(out, x0=742, x1=800):
    """Top (skin side) and bottom edge of the left jaw line per column, sub-pixel."""
    Y = luma(out)
    res = {}
    for x in range(x0, x1 + 1):
        ys = 362 if x < 778 else 366
        col = Y[ys:430, x]
        skin = np.median(Y[ys - 6:ys, x]) if x < 778 else np.median(Y[ys - 4:ys, x])
        thr = 0.5 * (skin + col.min())
        idx = np.nonzero(col < thr)[0]
        if len(idx) == 0:
            continue
        i0 = idx[0]
        # contiguous dark run
        i1 = i0
        while i1 + 1 < len(col) and col[i1 + 1] < thr:
            i1 += 1
        # sub-pixel crossings
        def cross(i, j):
            a, b = col[i], col[j]
            return i + (thr - a) / (b - a) if b != a else i
        top = ys + (cross(i0 - 1, i0) if i0 > 0 else i0)
        bot = ys + (cross(i1, i1 + 1) if i1 + 1 < len(col) else i1)
        res[x] = dict(top=float(top), bot=float(bot), core=float(col[i0:i1 + 1].min() if i1 >= i0 else col[i0]),
                      skin=float(skin))
    return res


def outline_R(out, rows):
    """Centre and width of the right cheek outline ink per row (x 860..905)."""
    Y = luma(out)
    res = {}
    for y in rows:
        seg = Y[y, 860:906]
        i = int(np.argmin(seg))
        if seg[i] > 90:
            continue
        thr = 0.5 * (seg[i] + np.median(Y[y, 840:858]))
        l = i
        while l - 1 >= 0 and seg[l - 1] < thr:
            l -= 1
        r = i
        while r + 1 < len(seg) and seg[r + 1] < thr:
            r += 1
        lx = l - 1 + (thr - seg[l - 1]) / (seg[l] - seg[l - 1]) if l > 0 else l
        rx = r + (seg[r] - thr) / (seg[r] - seg[r + 1]) if r + 1 < len(seg) else r
        res[y] = dict(c=860 + 0.5 * (lx + rx), w=float(rx - lx), skin_edge=860 + lx)
    return res


def stroke_cov(shape, pts, widths, box, ss=4):
    """Anti-aliased coverage of a variable-width stroke (round joins), 4x supersampled."""
    x0, y0, x1, y1 = box
    H, W = (y1 - y0) * ss, (x1 - x0) * ss
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    xx = (xx + 0.5) / ss - 0.5 + x0
    yy = (yy + 0.5) / ss - 0.5 + y0
    best = np.full((H, W), 1e9)
    wbest = np.zeros((H, W))
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        ab = b - a
        L2 = ab @ ab
        t = np.clip(((xx - a[0]) * ab[0] + (yy - a[1]) * ab[1]) / max(L2, 1e-9), 0, 1)
        qx, qy = a[0] + t * ab[0], a[1] + t * ab[1]
        d = np.hypot(xx - qx, yy - qy)
        w = widths[i] + t * (widths[i + 1] - widths[i])
        sel = d - w / 2 < best - wbest / 2
        best = np.where(sel, d, best)
        wbest = np.where(sel, w, wbest)
    inside = (best <= wbest / 2).astype(np.float64)
    cov = inside.reshape(y1 - y0, ss, x1 - x0, ss).mean((1, 3))
    full = np.zeros(shape[:2])
    full[y0:y1, x0:x1] = cov
    return full


def stretch_columns(out, src, cols, top, wbot, length=22, sc=4):
    """Per column: rows [top, wbot+length] <- rows [wbot+1, wbot+1+length] (linear, 4x Lanczos)."""
    res = out.copy()
    for x in cols:
        t, b = top[x], wbot[x]
        if b <= t:
            continue
        y_a, y_b = int(math.floor(t)), int(math.ceil(b + 1 + length))
        n = y_b - y_a
        col = src[y_a - 4:y_b + 8, x].astype(np.float32)          # with context
        up = cv2.resize(col[:, None, :], (1, col.shape[0] * sc), interpolation=cv2.INTER_LANCZOS4)[:, 0, :]
        # output rows y in [y_a, y_b): source row = (b+1) + (y - t) * length / (y_b - t)
        ys = np.arange(y_a, y_b, dtype=np.float64)
        s_row = (b + 1.0) + (ys - t) * ((y_b - (b + 1.0)) / max(y_b - t, 1e-6))
        s_row = np.maximum(s_row, b + 1.0)
        s4 = ((s_row - (y_a - 4)) + 0.5) * sc - 0.5
        vals = np.stack([np.interp(s4, np.arange(up.shape[0]), up[:, k]) for k in range(3)], -1)
        r0 = np.clip(np.floor(s_row - (y_a - 4)).astype(int), 0, col.shape[0] - 2)
        vals = np.clip(vals, np.minimum(col[r0], col[r0 + 1]), np.maximum(col[r0], col[r0 + 1]))
        sel = ys >= t
        res[y_a:y_b, x][sel] = vals[sel]
    return res


def chin_fix(out, L, x_a=790, chin_y=405.2, cands=range(776, 790)):
    """Make the left line reach the axis flat (blunt chin). Each column x_a+1..800 takes
    the vertical profile of a clean column of the same line, moved by a WHOLE number of
    rows (no resampling) onto the curve y = chin_y - k (800 - x)^2, which matches the line
    in height and slope at x_a and is level at x = 800. The source column is the one
    whose sub-pixel edge phase best matches, so the anti-aliasing stays right."""
    ya = L[x_a]['top']
    k = (chin_y - ya) / float((800 - x_a) ** 2)
    res = out.copy()
    used = {}
    good = [c for c in cands if c in L and L[c]['core'] < 15 and 1.6 <= L[c]['bot'] - L[c]['top'] <= 2.4]
    for x in range(x_a + 1, 801):
        tt = chin_y - k * (800 - x) ** 2
        best = None
        for c in good:
            n = int(round(tt - L[c]['top']))
            e = abs(tt - (L[c]['top'] + n))
            if best is None or e < best[0]:
                best = (e, c, n)
        e, c, n = best
        used[x] = [c, n, round(e, 2)]
        y0, y1 = int(math.floor(tt - 7)), int(math.ceil(tt + 8))
        for y in range(y0, y1):
            d = min(y - y0, y1 - 1 - y)
            al = float(np.clip((d + 1) / 3.0, 0, 1))
            res[y, x] = out[y, x] * (1 - al) + out[y - n, c] * al
    return res, dict(x_a=x_a, k=round(k, 4), chin_y=chin_y, cols=used)


def rebuild(out, a, kind):
    out = out.copy()
    info = {}
    L = jaw_line_L(out)
    out, info['chin_fix'] = chin_fix(out, L)
    L = jaw_line_L(out)
    xs = sorted(L)
    info['jawL'] = {int(x): [round(L[x]['top'], 2), round(L[x]['bot'], 2)] for x in xs[::5]}
    core = np.median([L[x]['core'] for x in xs])
    widthL = np.median([L[x]['bot'] - L[x]['top'] for x in xs])
    # ink colour: the darkest pixels of the left jaw line
    pix = []
    for x in xs:
        y = int(round((L[x]['top'] + L[x]['bot']) / 2))
        pix.append(out[y, x])
    pix = np.array(pix)
    ink = pix[np.argsort(luma(pix))[:max(5, len(pix) // 3)]].mean(0)
    info['ink_rgb'] = [round(float(v), 1) for v in ink]
    info['widthL_vertical'] = round(float(widthL), 2)

    # 1. mirror
    orig = out.copy()
    for x in range(801, XM + 1):
        xs_ = 1600 - x
        if xs_ not in L:
            continue
        top = L[xs_]['top']
        y0 = int(math.floor(top - 3))
        for y in range(y0 - 3, YM + 1):
            # vertical feather at the top (3 px into the skin) and at the bottom
            at = np.clip((y - (top - 6)) / 3.0, 0, 1)
            ab = np.clip((YM - y) / 6.0, 0, 1)
            ax = np.clip((XM - x) / float(FEATHER_X), 0, 1) if x > XM - FEATHER_X else 1.0
            al = at * ab * ax
            if al <= 0:
                continue
            out[y, x] = orig[y, x] * (1 - al) + orig[y, xs_] * al
    # 2. corner: right cheek outline -> mirrored line
    R = outline_R(out, range(296, CHEEK_Y0 + 14))
    top_pts = [(R[y]['c'], y) for y in sorted(R) if y <= CHEEK_Y0 + 4]
    wR = float(np.median([R[y]['w'] for y in sorted(R) if y <= CHEEK_Y0]))
    info['widthR_cheek'] = round(wR, 2)
    # target outline (skin edge) on the right, from the measure step
    import build_field as BF
    curves, Ys, Hs = BF.target_curves()
    C = curves['face_R']
    # mirrored line centre near XM (from the left line, in mirrored coordinates)
    mid_pts = []
    for x in range(XM - 2, XM - 22, -3):
        xs_ = 1600 - x
        if xs_ in L:
            mid_pts.append((x, 0.5 * (L[xs_]['top'] + L[xs_]['bot'])))
    # target outline points in between (shifted out by half the line width along the normal)
    tp = []
    for y in np.arange(CHEEK_Y0 + 10, 372, 4.0):
        xr = np.interp(y, C[:, 1], C[:, 0])
        if xr < XM + 2:
            continue
        tp.append((xr + 0.9, y + 0.6))
    pts = np.array(top_pts + tp + mid_pts[:3][::-1][::-1], float)
    # order from top to bottom-left
    pts = np.array(sorted(pts.tolist(), key=lambda p: (p[1] - 0.3 * (p[0] - 880))))
    tck, u = splprep([pts[:, 0], pts[:, 1]], s=len(pts) * 0.6, k=3)
    uu = np.linspace(0, 1, 220)
    cx, cy = splev(uu, tck)
    path = np.stack([cx, cy], 1)
    # widths: cheek width at the top -> left-line width at the end (perpendicular)
    wperp_L = widthL * math.cos(math.atan2(1, 1.25))      # vertical run -> perpendicular (jaw ~39 deg)
    widths = np.interp(np.linspace(0, 1, len(path)), [0, 0.25, 1], [wR, wR, max(wperp_L, 1.8)])
    info['corner_path'] = [[round(p[0], 1), round(p[1], 1)] for p in path[::20]]
    # stroke centre per column for the corner fill
    box = (XM - 8, CHEEK_Y0 - 2, 906, 392)
    Y = luma(out)
    top_c, wbot = {}, {}
    for x in range(XM - 6, 896):
        # the lowest point of the stroke at this column
        sel = np.abs(path[:, 0] - x) < 0.6
        if not sel.any():
            continue
        yc = path[sel, 1].max()
        wl = widths[sel].max()
        t = yc + wl * 0.75
        # wedge bottom: first row below the stroke that is not dark
        y = int(math.ceil(t))
        while y < 420 and Y[y, x] < 70:
            y += 1
        if y - t < 1.0:
            continue
        top_c[x] = t
        wbot[x] = y + 0.5      # skip the soft edge row
    cols = sorted(top_c)
    out = stretch_columns(out, out.copy(), cols, top_c, wbot)
    info['corner_fill_cols'] = [cols[0], cols[-1]] if cols else []
    # inside the face: any dark fringe within 3 px inside the stroke -> skin from further in
    cov = stroke_cov(out.shape, path, widths, box)
    covw = stroke_cov(out.shape, path, widths + 3.0, box)
    fringe = (covw > 0) & (cov < 0.5) & (luma(out) < 150)
    # only the face side: left of / above the path
    yy, xx = np.nonzero(fringe)
    for y, x in zip(yy, xx):
        d = np.hypot(path[:, 0] - x, path[:, 1] - y)
        j = int(np.argmin(d))
        n = np.array([x, y]) - path[j]
        if (n[0] < 0 or n[1] < 0) and luma(out[y:y + 1, x:x + 1])[0, 0] < 150:
            # face side: copy from 3 px further inward
            q = path[j] + n / (np.hypot(*n) + 1e-9) * (np.hypot(*n) + 3.0)
            qy, qx = int(round(q[1])), int(round(q[0]))
            out[y, x] = out[qy, qx]
    # draw the stroke
    cov = stroke_cov(out.shape, path, widths, box)[..., None]
    out = out * (1 - cov) + ink[None, None, :] * cov
    info['stroke_widths'] = [round(float(widths[0]), 2), round(float(widths[-1]), 2)]
    return out, info
