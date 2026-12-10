"""under_fill.py: procedural underlayers (skin under a small item) and the re-unmix that keeps the dressed body exact.

fill_shape(): the region under an item is rebuilt from his own pixels around it.
  1. D = every pixel the item touches (alpha > 0). Known = the composite of the parts below the item, outside D.
  2. Silhouette: inside = known alpha > 0.5. The smoothed inside/outside field is continued into D (biharmonic), so
     the outline of the body part runs on through the gap with its own curvature.
  3. Signed distance d to the completed outline. Pixels of D near the outline (d <= band) take the premultiplied colour
     and alpha of known pixels at the same d (inverse-distance weights, radius R): his own line weight, line colour and
     soft edge, carried along the contour from both sides. Deeper pixels take a biharmonic fill of the interior skin.
  4. Optional strokes (outline pieces, creases) and marks are drawn by the caller on top.
reunmix(): every item part keeps its look over the new layer: where its alpha is under 255 and the colour below it
changed, (alpha, colour) are solved again so that alpha F + (1 - alpha) C_below_new reproduces the old result
within 0.5 per channel (alpha only goes up from the old value).
"""
import numpy as np, cv2
from skimage.restoration import inpaint_biharmonic
import ulib


def box_of(mask, m, H, W):
    ys, xs = np.nonzero(mask)
    return (max(int(xs.min()) - m, 0), max(int(ys.min()) - m, 0), min(int(xs.max()) + 1 + m, W), min(int(ys.max()) + 1 + m, H))


def lower_names(L, item_parts):
    zmin = min(L.z(n) for n in item_parts)
    return [n for n in L.built() if L.z(n) < zmin and n not in item_parts]


def sdf(inside):
    i8 = inside.astype(np.uint8)
    din = cv2.distanceTransform(i8, cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
    dout = cv2.distanceTransform(1 - i8, cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
    return np.where(inside, din - 0.5, -(dout - 0.5))


def fill_shape(rgb_low, a_low, D, band_hi=6.0, band_lo=-4.0, R=22, inside_override=None, smooth=1.2):
    """rgb_low, a_low: crop of the lower composite (straight colour, alpha, no background). D: bool crop of the hole.
    Returns (rgb, alpha, d, inside) for the crop; only D pixels are new."""
    known = ~D
    u = np.where(a_low > 0.5, 1.0, -1.0)
    kf = known.astype(np.float64)
    num = cv2.GaussianBlur(u * kf, (0, 0), smooth)
    den = cv2.GaussianBlur(kf, (0, 0), smooth)
    g = np.where(den > 1e-3, num / np.maximum(den, 1e-6), 0)
    g[D] = 0
    g = inpaint_biharmonic(g, D)
    inside = np.where(D, g > 0, a_low > 0.5)
    if inside_override is not None:
        m_in, m_out = inside_override
        inside = (inside | m_in) & ~m_out
    d = sdf(inside)
    # --- band: same-d inverse-distance copy of premultiplied colour + alpha
    pm = np.concatenate([rgb_low * a_low[..., None], a_low[..., None]], -1)
    out = np.zeros(rgb_low.shape[:2] + (4,))
    ky, kx = np.nonzero(known & (d >= band_lo - 1) & (d <= band_hi + 1))
    kd = d[ky, kx]
    qy, qx = np.nonzero(D & (d >= band_lo) & (d <= band_hi))
    for y, x in zip(qy, qx):
        sel = np.abs(kd - d[y, x]) <= 0.6
        dy, dx = ky[sel] - y, kx[sel] - x
        r2 = dy * dy + dx * dx
        near = r2 <= R * R
        if near.sum() < 3:
            near = np.argsort(r2)[:6]
        w = 1.0 / np.maximum(r2[near], 1.0)
        out[y, x] = (pm[ky[sel][near], kx[sel][near]] * w[:, None]).sum(0) / w.sum()
    # --- interior: biharmonic fill of the deep skin colour
    deep_known = known & (d > band_hi - 1) & (a_low > 0.99)
    unk = ~deep_known
    if (D & (d > band_hi)).any():
        col = np.zeros_like(rgb_low)
        col[deep_known] = rgb_low[deep_known]
        # restrict the solve to the interior so outside pixels do not pull on it
        fillm = unk & (d > band_hi - 3)
        sub = col.copy()
        for c in range(3):
            ch = sub[..., c]
            ch[~deep_known] = 0
            sub[..., c] = inpaint_biharmonic(ch, fillm)
        qi = D & (d > band_hi)
        out[qi, :3] = sub[qi]
        out[qi, 3] = 1.0
        # blend the last 1.5 px of the band into the interior (premultiplied)
        tb = D & (d > band_hi - 1.5) & (d <= band_hi)
        t = ((d[tb] - (band_hi - 1.5)) / 1.5)[:, None]
        out[tb] = out[tb] * (1 - t) + np.concatenate([sub[tb], np.ones((tb.sum(), 1))], 1) * t
    a = np.clip(out[..., 3], 0, 1)
    rgb = np.where(a[..., None] > 1e-6, out[..., :3] / np.maximum(a[..., None], 1e-6), 0)
    a[D & (d < band_lo)] = 0
    return np.clip(rgb, 0, 255), a, d, inside


def exact_alpha(p, cd, a0, tol=0.5):
    n = len(p)
    k = np.clip(np.ceil(a0 * 255 - 1e-9), 0, 255).astype(np.int32)
    F = np.zeros((n, 3))
    todo = np.ones(n, bool)
    for _ in range(258):
        if not todo.any():
            break
        kk = k[todo].astype(np.float64)
        a = kk / 255.0
        pp, cc = p[todo], cd[todo]
        with np.errstate(divide='ignore', invalid='ignore'):
            f = np.where(a[:, None] > 0, np.round((pp - (1 - a[:, None]) * cc) / np.maximum(a[:, None], 1e-12)), 0)
        f = np.clip(f, 0, 255)
        comp = a[:, None] * f + (1 - a[:, None]) * cc
        ok = (np.abs(comp - pp) < tol - 1e-9).all(1)
        idx = np.nonzero(todo)[0]
        F[idx[ok]] = f[ok]
        todo[idx[ok]] = False
        k[idx[~ok]] += 1
        k = np.minimum(k, 255)
    if todo.any():
        idx = np.nonzero(todo)[0]
        k[idx] = 255
        F[idx] = np.clip(np.round(p[idx]), 0, 255)
    return k.astype(np.uint8), F.astype(np.uint8)


def reunmix(L, item_parts, new_layers, box):
    """new_layers: {name: (z, rgba uint8 full frame)}. Returns {part: new rgba uint8 full frame} for the item parts
    (only pixels inside box can change) and the count of pixels changed."""
    x0, y0, x1, y1 = box
    out = {}
    changed = 0
    for n in sorted(item_parts, key=L.z):
        zn = L.z(n)
        below_old = [m for m in L.built() if L.z(m) < zn]
        rgb_old, _ = ulib.composite(L, below_old, box=box)
        ext = {k: v for k, v in new_layers.items() if v[0] < zn}
        ext.update({m: (L.z(m), out[m]) for m in out})   # item parts below n already re-solved
        below_new = [m for m in below_old if m not in out]
        rgb_new, _ = ulib.composite(L, below_new, extra=ext, box=box)
        im = L.rgba(n).copy()
        sub = im[y0:y1, x0:x1]
        a = sub[..., 3].astype(np.float64) / 255
        target = rgb_old * (1 - a[..., None]) + sub[..., :3] * a[..., None]
        need = (sub[..., 3] < 255) & (np.abs(rgb_new - rgb_old).max(2) > 0.25)
        ys, xs = np.nonzero(need)
        if len(ys):
            k, F = exact_alpha(target[ys, xs], rgb_new[ys, xs], a[ys, xs])
            sub[ys, xs, 3] = k
            sub[ys, xs, :3] = F
            changed += len(ys)
        im[y0:y1, x0:x1] = sub
        out[n] = im
    return out, changed


def luma(rgb):
    return rgb[..., 0] * 0.299 + rgb[..., 1] * 0.587 + rgb[..., 2] * 0.114


def complete_silhouette(a_low, D, smooth=1.2, inside_override=None):
    """Inside/outside of the body part with the outline continued through D (biharmonic continuation of the smoothed
    inside indicator). inside_override = (force_in, force_out) bool crops."""
    known = ~D
    u = np.where(a_low > 0.5, 1.0, -1.0)
    kf = known.astype(np.float64)
    num = cv2.GaussianBlur(u * kf, (0, 0), smooth)
    den = cv2.GaussianBlur(kf, (0, 0), smooth)
    g = np.where(den > 1e-3, num / np.maximum(den, 1e-6), 0)
    g[D] = 0
    g = inpaint_biharmonic(g, D)
    inside = np.where(D, g > 0, a_low > 0.5)
    if inside_override is not None:
        m_in, m_out = inside_override
        inside = (inside | m_in) & ~m_out
    return inside


def fill_model(rgb_low, a_low, D, ring=3, line_w=None, line_rgb=None, feather=2.0, inside_override=None,
               smooth_inside=True, line_offset=0.0):
    """Model of a simple body edge under a small item: skin fill inside, his outline stroke along the edge, a clean
    anti-aliased edge to transparent outside. Applied in D grown by `ring` px (so contact shadows and the item's own
    dark edge left in the skin go too), feathered into his own pixels over `feather` px.
    Returns rgba float crop (straight colour, alpha 0..1) for the new layer, plus diagnostics."""
    K3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ring + 1, 2 * ring + 1))
    Dg = cv2.dilate(D.astype(np.uint8), K3) > 0
    inside = complete_silhouette(a_low, D, inside_override=inside_override)
    d = sdf(inside)
    Lm = luma(rgb_low)
    known = ~Dg
    near = (cv2.distanceTransform((~Dg).astype(np.uint8), cv2.DIST_L2, 5) <= 14) & known
    # outline pixels in the known ring: inside, within 5 px of the edge, darker than the local skin by 40+
    skin_k = known & (d > 6) & (a_low > 0.99)
    skin_l = np.median(Lm[skin_k & near]) if (skin_k & near).sum() > 10 else np.median(Lm[skin_k])
    ol = known & near & (d >= 0) & (d <= 6) & (Lm < skin_l - 40) & (a_low > 0.5)
    if line_rgb is None:
        line_rgb = np.median(rgb_low[ol], 0) if ol.sum() > 3 else np.array([40., 12, 10])
    if line_w is None:
        # mean count of outline px per unit of edge length near the gap
        edge_len = max(((d >= 0) & (d < 1) & near).sum(), 1)
        line_w = float(np.clip(ol.sum() / edge_len, 1.5, 4.5))
    # interior skin: biharmonic fill of deep known skin
    deep = known & (d > line_w + 1.5) & (a_low > 0.99) & (Lm > skin_l - 35)
    col = np.zeros_like(rgb_low)
    fillm = ~deep
    for c in range(3):
        ch = np.where(deep, rgb_low[..., c], 0.0)
        col[..., c] = inpaint_biharmonic(ch, fillm) if fillm.any() else ch
    if smooth_inside:
        # keep only the low-frequency of the fill (cel shading), so no stray specks are carried in
        sm = cv2.GaussianBlur(col, (0, 0), 1.0)
        col = np.where(Dg[..., None], sm, col)
    # stroke: centred at d = line_offset + line_w / 2 inside the edge, anti-aliased
    cdist = np.abs(d - (line_offset + line_w / 2))
    la = np.clip(line_w / 2 + 0.5 - cdist, 0, 1)
    rgb = col * (1 - la[..., None]) + line_rgb * la[..., None]
    alpha = np.clip(d + 0.5, 0, 1)
    # feather the model into his own pixels at the outer border of Dg
    din = cv2.distanceTransform(Dg.astype(np.uint8), cv2.DIST_L2, 5)
    t = np.clip(din / feather, 0, 1)                      # 1 deep in Dg, 0 at its border
    pm_model = np.concatenate([rgb * alpha[..., None], alpha[..., None]], -1)
    pm_low = np.concatenate([rgb_low * a_low[..., None], a_low[..., None]], -1)
    pm = pm_model * t[..., None] + pm_low * (1 - t[..., None])
    pm[~Dg] = 0
    a = pm[..., 3]
    rgb_o = np.where(a[..., None] > 1e-6, pm[..., :3] / np.maximum(a[..., None], 1e-6), 0)
    diag = dict(line_w=round(line_w, 2), line_rgb=[round(float(x), 1) for x in line_rgb], skin_luma=round(float(skin_l), 1),
                outline_px=int(ol.sum()), deep_px=int(deep.sum()), Dg_px=int(Dg.sum()))
    return np.clip(rgb_o, 0, 255), np.clip(a, 0, 1), Dg, inside, d, diag
