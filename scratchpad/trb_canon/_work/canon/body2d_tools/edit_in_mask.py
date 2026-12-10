"""edit_in_mask.py: turn an image-model edit of a crop into one underlayer, kept only inside the item's mask.

Steps: resize the model output to the crop; register it to his own picture (ECC affine, on the pixels the item does
not touch); colour-match it on a ring of his own skin next to the item (per-channel gain 0.85-1.15, offset +-25);
keep it only inside the mask (item alpha > 0, grown by --grow px); background-coloured pixels become transparent and
the edge against the background is unmixed (alpha + colour); the last --feather px at the mask border blend into his
own pixels below.

usage (as a module): build(L, item_parts, crop_box, model_png, grow=2, feather=2.0, ...) -> dict
"""
import json
import numpy as np, cv2
from PIL import Image
import ulib, under_fill as uf


def load_model(path, box):
    x0, y0, x1, y1 = box
    im = Image.open(path).convert('RGB')
    im = im.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    return np.asarray(im).astype(np.float64)


def register(ref, mov, valid, scale=2, iters=300):
    """ECC affine of mov onto ref (float RGB crops) using `valid` pixels; done at `scale`x. Returns warped mov, warp."""
    g = lambda im: cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
    R = cv2.resize(g(ref), None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    M = cv2.resize(g(mov), None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    V = cv2.resize(valid.astype(np.uint8), None, fx=scale, fy=scale, interpolation=cv2.INTER_NEAREST)
    warp = np.eye(2, 3, dtype=np.float32)
    crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, iters, 1e-6)
    cc, warp = cv2.findTransformECC(R, M, warp, cv2.MOTION_AFFINE, crit, V, 5)
    w1 = warp.copy()
    w1[:, 2] /= scale
    out = cv2.warpAffine(mov.astype(np.float32), w1, (ref.shape[1], ref.shape[0]),
                         flags=cv2.INTER_CUBIC + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
    return out.astype(np.float64), w1, float(cc)


def colour_match(ref, mov, ring):
    gains, offs = [], []
    out = mov.copy()
    for c in range(3):
        x, y = mov[..., c][ring], ref[..., c][ring]
        A = np.stack([x, np.ones_like(x)], 1)
        (g, o), *_ = np.linalg.lstsq(A, y, rcond=None)
        g = float(np.clip(g, 0.85, 1.15))
        o = float(np.clip(np.mean(y - g * x), -25, 25))
        out[..., c] = mov[..., c] * g + o
        gains.append(round(g, 4)); offs.append(round(o, 2))
    return np.clip(out, 0, 255), gains, offs


def colour_match2(ref, mov, ring, bg):
    """Two anchors per channel: the model's background goes to the flat background, the model's figure pixels in the
    ring go to his own (medians), linear in between (gain 0.7-1.3)."""
    isbg = ring & (np.abs(ref - bg).max(2) <= 1)
    isfig = ring & ~isbg
    out = mov.copy(); gains, offs = [], []
    for c in range(3):
        mb, mf = np.median(mov[..., c][isbg]), np.median(mov[..., c][isfig])
        sb, sf = bg[c], np.median(ref[..., c][isfig])
        g = float(np.clip((sb - sf) / max(mb - mf, 1e-3), 0.7, 1.3))
        o = float(sb - g * mb)
        out[..., c] = mov[..., c] * g + o
        gains.append(round(g, 4)); offs.append(round(o, 2))
    return np.clip(out, 0, 255), gains, offs


def unmix_bg(rgb, bg, region, tol=7, edge=2):
    """Inside `region`: pixels within tol of the flat background (connected to background outside the figure) become
    transparent; pixels within `edge` px of them are unmixed against the background with the colour of the nearest
    opaque pixel. Returns (rgb, alpha)."""
    H, W = rgb.shape[:2]
    near_bg = (np.abs(rgb - bg).max(2) <= tol) & region
    opaque = region & ~near_bg
    dist = cv2.distanceTransform((~near_bg).astype(np.uint8), cv2.DIST_L2, 5)
    core = opaque & (dist > edge)
    alpha = np.where(near_bg, 0.0, 1.0)
    out = rgb.copy()
    band = opaque & ~core
    if band.any() and core.any():
        d2, lab = cv2.distanceTransformWithLabels((~core).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        cy, cx = np.nonzero(core)
        lut = np.zeros((lab.max() + 1, 3))
        lut[lab[cy, cx]] = rgb[cy, cx]
        F = lut[lab]
        by, bx = np.nonzero(band)
        p, f = rgb[by, bx], F[by, bx]
        dv = f - bg
        a = np.clip(((p - bg) * dv).sum(1) / np.maximum((dv * dv).sum(1), 1e-6), 0, 1)
        # where p is far off the bg -> F line (a pale halo, a different colour), keep p itself, opaque
        resid = np.sqrt(((p - bg - a[:, None] * dv) ** 2).sum(1))
        a = np.where(resid > 18, 1.0, a)
        col = np.where(a[:, None] > 0.02, (p - (1 - a[:, None]) * bg) / np.maximum(a[:, None], 1e-6), f)
        col = np.where(resid[:, None] > 18, p, col)
        alpha[by, bx] = a
        out[by, bx] = np.clip(col, 0, 255)
    return out, alpha


def build(L, item_parts, box, model_png, grow=2, feather=2.0, ring_px=10, extra_mask=None, reg_exclude=8, clean=True, bg_behind=None, ring_mode='skin', model_rgb=None):
    bg_behind = L.bg if bg_behind is None else bg_behind
    x0, y0, x1, y1 = box
    item_a = np.zeros((y1 - y0, x1 - x0))
    for n in item_parts:
        item_a = np.maximum(item_a, L.rgba(n)[y0:y1, x0:x1, 3] / 255.0)
    Mi = item_a > 0
    K = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    M = cv2.dilate(Mi.astype(np.uint8), K(grow)) > 0
    if extra_mask is not None:
        M |= extra_mask
    src = L.src[y0:y1, x0:x1].astype(np.float64)
    mov = load_model(model_png, box) if model_rgb is None else model_rgb
    valid = ~(cv2.dilate(M.astype(np.uint8), K(reg_exclude)) > 0)
    try:
        reg, warp, cc = register(src, mov, valid)
    except cv2.error:
        reg, warp, cc = mov.copy(), np.eye(2, 3), float('nan')
    fig = valid & (np.abs(src - L.bg).max(2) > 8)
    e_reg = np.abs(reg - src).max(2)[fig].mean()
    e_id = np.abs(mov - src).max(2)[fig].mean()
    if not (e_reg < e_id):          # registration made it worse (or failed): keep the model's own placement
        reg, warp = mov.copy(), np.eye(2, 3)
    # his own skin ring next to the item (not line art, not background)
    low = uf.lower_names(L, item_parts)
    rgb_low, a_low = ulib.composite(L, low, box=box, bg=False)
    Lm = uf.luma(src)
    ringm = (cv2.dilate(M.astype(np.uint8), K(ring_px)) > 0) & ~(cv2.dilate(M.astype(np.uint8), K(2)) > 0)
    if ring_mode == 'skin':
        ringm &= (a_low > 0.99) & (Lm > 120) & ((src[..., 0] - src[..., 2]) > 20)
    elif ring_mode == 'any':   # any of his own opaque pixels next to the item (jeans, socks), not background
        ringm &= (a_low > 0.99) & (np.abs(src - L.bg).max(2) > 20)
    else:                      # 'all': his opaque pixels and the flat background next to the item (dark items)
        ringm &= ((a_low > 0.99) & (np.abs(src - L.bg).max(2) > 20)) | ((a_low < 0.01) & (np.abs(src - L.bg).max(2) <= 1))
    if ring_mode == 'all':
        matched, gains, offs = colour_match2(src, reg, ringm, L.bg)
    else:
        matched, gains, offs = colour_match(src, reg, ringm)
    # cut to the mask; background becomes transparent, the edge is unmixed
    rgb_u, a_u = unmix_bg(matched, L.bg, M)
    # feather into his own pixels below at the mask border (where his lower stack is opaque)
    din = cv2.distanceTransform(M.astype(np.uint8), cv2.DIST_L2, 5)
    t = np.clip((din - 0.5) / feather, 0, 1)
    low_op = a_low > 0.99
    pm_u = np.concatenate([rgb_u * a_u[..., None], a_u[..., None]], -1)
    pm_l = np.concatenate([rgb_low * a_low[..., None], a_low[..., None]], -1)
    blend = np.where((low_op & ~Mi)[..., None], pm_u * t[..., None] + pm_l * (1 - t[..., None]), pm_u)
    blend[~M] = 0
    a = blend[..., 3]
    rgb = np.where(a[..., None] > 1e-6, blend[..., :3] / np.maximum(a[..., None], 1e-6), 0)
    clean_rep = {}
    if clean:
        rgb, a, clean_rep = cleanup(rgb, a, M, a_low, **(clean if isinstance(clean, dict) else {}))
        a[~M] = 0
    # his lower layers still hold the item's old edge pixels inside M (the split's colour estimate under a soft
    # edge); where the new picture shows background there, the layer paints the flat background colour over them
    stale = M & (a_low > 0.004) & (a < 0.999)
    rgb[stale] = rgb[stale] * a[stale, None] + bg_behind * (1 - a[stale, None])
    a[stale] = 1.0
    clean_rep['bg_painted_px'] = int(stale.sum())
    rep = dict(cleanup=clean_rep, ecc=round(cc, 4), warp=np.round(warp, 4).tolist(), gains=gains, offsets=offs, ring_px=int(ringm.sum()),
               mask_px=int(M.sum()), opaque_px=int((a > 0.99).sum()))
    # residual on the registration area (how well the model kept what it was told to keep)
    keep = valid & (np.abs(src - L.bg).max(2) > 8)
    rep['kept_area_mean_abs'] = round(float(np.abs(matched - src)[keep].mean()), 2)
    return dict(rgb=np.clip(rgb, 0, 255), a=np.clip(a, 0, 1), M=M, Mi=Mi, reg=reg, matched=matched, rep=rep)


def cleanup(rgb, a, M, a_low, light_lines=True, max_speck=40, spur=True, dark_specks=0):
    """After the cut: (1) components of the new layer that do not touch his body (specks the model left in the
    background) go; (2) 1-2 px dark spurs sticking out of the outline into the background go; (3) thin faint light
    lines inside the skin (a ghost of the item's edge the model left) are replaced by the local median."""
    rep = {}
    A = a > 0.25
    body = A | (a_low > 0.5)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(body.astype(np.uint8), connectivity=8)
    big = np.argmax(stats[1:, cv2.CC_STAT_AREA]) + 1 if n > 1 else 0
    speck = (lab != big) & A & (stats[lab, cv2.CC_STAT_AREA] <= max_speck)
    a = np.where(speck, 0.0, a)
    rep['speck_px'] = int(speck.sum())
    if spur:
        A = a > 0.25
        op = cv2.morphologyEx(A.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
        lum = uf.luma(rgb)
        cand = A & ~op & M & (a_low < 0.5)
        n2, lab2, st2, _ = cv2.connectedComponentsWithStats(cand.astype(np.uint8), connectivity=8)
        sp = cand & (st2[lab2, cv2.CC_STAT_AREA] <= 4) & (lum < 120)
        a = np.where(sp, 0.0, a)
        rep['spur_px'] = int(sp.sum())
    if dark_specks:
        # small dark marks the model left inside the mask (not part of a long line): replaced by the local median
        lum = uf.luma(rgb)
        med9 = cv2.medianBlur(np.clip(rgb, 0, 255).astype(np.uint8), 9).astype(np.float64)
        dk = M & (a > 0.5) & (lum < uf.luma(med9) - 35)
        n4, lab4, st4, _ = cv2.connectedComponentsWithStats(dk.astype(np.uint8), connectivity=8)
        small = (st4[:, cv2.CC_STAT_AREA] <= dark_specks)
        small[0] = False
        sp = small[lab4] & dk
        sp = (cv2.dilate(sp.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & M
        rgb = np.where(sp[..., None], med9, rgb)
        rep['dark_speck_px'] = int(sp.sum())
    if light_lines:
        lum = uf.luma(rgb)
        med = cv2.medianBlur(np.clip(rgb, 0, 255).astype(np.uint8), 5).astype(np.float64)
        res = lum - uf.luma(med)
        inner = (cv2.erode((a > 0.99).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) & M
        thin = inner & (res > 5.0) & (res < 30)
        # keep only line-like groups (elongated, 6+ px), not single bright pixels of texture
        n3, lab3, st3, _ = cv2.connectedComponentsWithStats(thin.astype(np.uint8), connectivity=8)
        ext = np.maximum(st3[:, cv2.CC_STAT_WIDTH], st3[:, cv2.CC_STAT_HEIGHT])
        keep = (ext >= 8)
        keep[0] = False
        ln = keep[lab3] & thin
        ln = cv2.dilate(ln.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        ln &= inner
        rgb = np.where(ln[..., None], med, rgb)
        rep['light_line_px'] = int(ln.sum())
    return rgb, a, rep


def seam_poisson(rgb, a, M, src, a_low, bg, outer, cut=None, tol=12.0):
    """Gradient-domain pass over the new layer's opaque pixels (Omega = M & a > 0.99): keeps the layer's own
    gradients (and the model's own, `outer`, across the border), takes its values at the border from his own picture (4-neighbours outside M where his lower stack is
    opaque, not background, and within `tol` of the model's colour there), and drops the gradients listed in `cut`
    (bool H x W: the vertical step from pixel (y, x) to (y + 1, x)), so a tone step the model drew along the item's
    old edge goes. Returns the new rgb and the number of border pixels used."""
    from scipy.sparse import lil_matrix
    from scipy.sparse.linalg import spsolve
    H, W = M.shape
    om = M & (a > 0.99)
    idx = -np.ones((H, W), np.int64)
    ys, xs = np.nonzero(om)
    idx[ys, xs] = np.arange(len(ys))
    n = len(ys)
    fixed = (~M) & (a_low > 0.99) & (np.abs(src - bg).max(2) > 8) & (np.abs(src - outer).max(2) <= tol)
    A = lil_matrix((n, n))
    b = np.zeros((n, 3))
    used = set()
    for k in range(n):
        y, x = ys[k], xs[k]
        deg = 0
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            qy, qx = y + dy, x + dx
            if not (0 <= qy < H and 0 <= qx < W):
                continue
            g = rgb[y, x] - (rgb[qy, qx] if M[qy, qx] else outer[qy, qx])
            if cut is not None and dx == 0:
                yy = min(y, qy)
                if cut[yy, x]:
                    g = np.zeros(3)
            if om[qy, qx]:
                A[k, idx[qy, qx]] = -1
                deg += 1
                b[k] += g
            elif fixed[qy, qx]:
                deg += 1
                b[k] += g + src[qy, qx]
                used.add((qy, qx))
        # a weak tie to the layer's own value keeps parts with no border on his picture where they are
        A[k, k] = deg + 1e-3
        b[k] += 1e-3 * rgb[y, x]
    A = A.tocsr()
    out = rgb.copy()
    if n:
        sol = np.stack([spsolve(A, b[:, c]) for c in range(3)], 1)
        out[ys, xs] = np.clip(sol, 0, 255)
    return out, len(used)


def final_specks(rgb, a, M, src, max_px=12, drop=35, cont=40):
    """Last pass on the finished layer: small dark marks inside the mask (components of up to `max_px` pixels, `drop`
    levels under the 9x9 median of the picture as it will show) that do not continue one of his own dark pixels just
    outside the mask (one within `cont` levels of the mark) are replaced by that median. Returns rgb and the count."""
    view = np.where((M & (a > 0.99))[..., None], rgb, src)
    med = cv2.medianBlur(np.clip(view, 0, 255).astype(np.uint8), 9).astype(np.float64)
    lv, lm_ = uf.luma(view), uf.luma(med)
    dk = M & (a > 0.99) & (lv < lm_ - drop)
    n, lab, st, _ = cv2.connectedComponentsWithStats(dk.astype(np.uint8), connectivity=8)
    out = rgb.copy(); cnt = 0
    outside_dark = (~M) & (lv < lm_ - drop)
    for k in range(1, n):
        if st[k, cv2.CC_STAT_AREA] > max_px:
            continue
        comp = lab == k
        ring = (cv2.dilate(comp.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & outside_dark
        if ring.any() and np.abs(lv[ring].mean() - lv[comp].mean()) <= cont:
            continue
        grow = (cv2.dilate(comp.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & M & (a > 0.99)
        out[grow] = med[grow]; cnt += int(grow.sum())
    return out, cnt
