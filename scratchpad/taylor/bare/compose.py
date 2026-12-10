"""Bare-skin base + clothing layer for one view.
python compose.py cfg.json
cfg: {"mine": clothed view, "pad_h": rows the AI input was padded to (front) or null,
      "masks": prefix of masks.py output, "out": prefix,
      "items": {"shirt": {"src": ai.png, "pale": true, "min_tan": 3000}, ...}}
Per item: the AI sample is resized to the input frame, registered to the clothed view on a ring of unchanged
pixels around the item (sub-pixel shift search), then pasted inside the item mask (+3 px). Inside shirt/shorts/
gloves/flip-flop areas, large tan regions become pale untanned skin (tan->pale map that keeps the cel steps);
small features (areolae, nipples, labia, creases) keep their colour.
Writes <out>_base.png (opaque) and <out>_clothes.png (RGBA: the clothes and their outlines over the base)."""
import json, sys
import numpy as np, cv2
from PIL import Image
cfg = json.load(open(sys.argv[1]))
M = np.asarray(Image.open(cfg['mine']).convert('RGB')).astype(np.float32)
H, W = M.shape[:2]
K = np.array([33 / 40, 36 / 46, 36 / 48], np.float32)
C = np.array([210, 168, 136], np.float32) - K * np.array([188, 116, 90], np.float32)
INK = np.array([22, 12, 14], np.float32)


def load_ai(p):
    im = Image.open(p).convert('RGB')
    hh = cfg.get('pad_h') or H
    im = im.resize((W, hh), Image.LANCZOS)
    return np.asarray(im).astype(np.float32)[:H]


def shift(img, dx, dy):
    A = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(img, A, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def register(ai, ring):
    ys, xs = np.nonzero(ring)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    g = lambda x: (0.3 * x[..., 0] + 0.59 * x[..., 1] + 0.11 * x[..., 2])
    gm = g(M)[y0:y1, x0:x1]; rr = ring[y0:y1, x0:x1]
    best = (1e18, 0, 0)
    for step, rng, c0 in ((1.0, 4, (0, 0)), (0.25, 1, None)):
        cx, cy = (0, 0) if c0 is not None else (best[1], best[2])
        for dy in np.arange(cy - rng, cy + rng + 1e-6, step):
            for dx in np.arange(cx - rng, cx + rng + 1e-6, step):
                A = np.float32([[1, 0, dx], [0, 1, dy]])
                ga = cv2.warpAffine(g(ai), A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[y0:y1, x0:x1]
                e = float(np.mean((ga[rr] - gm[rr]) ** 2))
                if e < best[0]:
                    best = (e, dx, dy)
    return best


def disk(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


PL = np.array([243, 204, 172], np.float32); PS = np.array([210, 168, 136], np.float32)


def nblur(v, w, s):
    """Gaussian blur of v over the pixels with weight w (normalised)."""
    num = cv2.GaussianBlur(v * w if v.ndim == 2 else v * w[..., None], (0, 0), s)
    den = cv2.GaussianBlur(w, (0, 0), s)
    return num / np.maximum(den if v.ndim == 2 else den[..., None], 1e-4), den


HAIRZONE = np.ones((H, W), bool)


def repaint(A, md):
    """All skin inside md becomes untanned skin in the sheet's pale palette, with the AI's own shading level
    (tan and pale pixels each measured against their own class) smoothed; ink, hair and pink features
    (areolae, nipples, labia) are kept from the AI on top."""
    R_, G_, B_ = A[..., 0], A[..., 1], A[..., 2]
    Y_ = 0.3 * R_ + 0.59 * G_ + 0.11 * B_
    gr = G_ / np.maximum(R_, 1); bgr = B_ / np.maximum(G_, 1)
    hair_c = (((gr > 0.865) | ((bgr < 0.775) & (gr > 0.74) & (Y_ > 110))) & (R_ > 150)) & HAIRZONE
    hair_a = cv2.GaussianBlur(hair_c.astype(np.float32), (0, 0), 0.6)
    pink_a = np.clip((bgr - 0.88) / 0.08, 0, 1) * np.clip((R_ - G_ - 30) / 15, 0, 1) * (R_ > 120) * (~hair_c)
    dark = cv2.dilate((Y_ < 95).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    yloc = cv2.dilate(Y_, np.ones((7, 7), np.uint8))
    ink_a = np.where(dark, np.clip((yloc - Y_) / np.maximum(yloc - 30, 1), 0, 1), 0)
    skin = (R_ - B_ > 25) & ~hair_c & (ink_a < 0.3) & (pink_a < 0.3) & md
    tan = skin & (gr < 0.745); pale = skin & ~tan
    # continuous tan fraction from G/R (no hard class edge: the AI's tan lines are soft gradients)
    g_t = np.median(gr[tan]) if tan.sum() > 800 else 0.64
    g_p = np.median(gr[pale]) if pale.sum() > 800 else 0.83
    if g_p - g_t < 0.08:
        g_t, g_p = 0.64, 0.83
    t = np.clip((g_p - gr) / (g_p - g_t), 0, 1)
    def lv(cls, d0, d1):
        return (np.percentile(Y_[cls], 10), np.percentile(Y_[cls], 90)) if cls.sum() > 800 else (d0, d1)
    (ts, tl), (ps_, pl_) = lv(tan & (t > 0.8), 134.7, 179.2), lv(pale & (t < 0.2), 177.0, 212.2)
    ys_ = ts * t + ps_ * (1 - t); yl_ = tl * t + pl_ * (1 - t)
    s = np.where(skin, (Y_ - ys_) / np.maximum(yl_ - ys_, 8), 0)
    s = np.clip(s, -0.25, 1.25)
    s2, den = nblur(s, skin.astype(np.float32), 2.0)
    col = PS + (PL - PS) * s2[..., None]
    out = col.copy()
    out = out * (1 - pink_a[..., None]) + A * pink_a[..., None]
    out = out * (1 - hair_a[..., None]) + A * hair_a[..., None]
    out = out * (1 - ink_a[..., None]) + A * ink_a[..., None]
    # the AI's own background (connected to the border) and the rim light right along its silhouette stay as
    # drawn; white highlights and stray blue rim inside the body are repainted
    nb = ((A.max(2) - A.min(2) < 30) & (Y_ > 140)).astype(np.uint8)
    n_, lb_ = cv2.connectedComponents(nb, connectivity=4)
    bd_ = np.unique(np.r_[lb_[0], lb_[-1], lb_[:, 0], lb_[:, -1]])
    outs = np.isin(lb_, bd_[bd_ > 0]) & (nb > 0)
    near_out = cv2.dilate(outs.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0
    bgish = outs | (near_out & (nb > 0))
    res = A.copy(); sel = md & ~bgish; res[sel] = out[sel]
    print('   repaint: tan px', int(tan.sum()), 'pale px', int(pale.sum()), 'pink', int((pink_a > 0.5).sum()), 'hair', int(hair_c[md].sum()))
    return res


# my silhouette: background connected to the border stays background, and my outline ink along the
# silhouette is kept, so the bare body keeps exactly the clothed view's outline
_bgc = np.median(M[5:40, 5:40].reshape(-1, 3), 0)
_nb = (np.abs(M - _bgc).sum(2) < 40).astype(np.uint8)
_n, _lb = cv2.connectedComponents(_nb, connectivity=4)
_bd = np.unique(np.r_[_lb[0], _lb[-1], _lb[:, 0], _lb[:, -1]])
OUTSIDE = np.isin(_lb, _bd[_bd > 0]) & (_nb > 0)
_dist = cv2.distanceTransform((~OUTSIDE).astype(np.uint8), cv2.DIST_L2, 5)
YM = 0.3 * M[..., 0] + 0.59 * M[..., 1] + 0.11 * M[..., 2]
SIL_KEEP = OUTSIDE | ((_dist <= 6) & (YM < 120))


base = M.copy()
cloth_a = np.zeros((H, W), np.float32)
cache = {}
for name, it in cfg['items'].items():
    m = (np.asarray(Image.open(f"{cfg['masks']}_{name}.png")) > 0)[:H]
    if not m.any():
        continue
    extra = it.get('add_poly')
    if extra:
        from PIL import ImageDraw
        pm = Image.new('L', (W, H), 0); ImageDraw.Draw(pm).polygon([tuple(p) for p in extra], fill=1)
        m |= np.asarray(pm) > 0
    md = cv2.dilate(m.astype(np.uint8), disk(it.get('grow', 3))) > 0
    ring = (cv2.dilate(m.astype(np.uint8), disk(40)) > 0) & ~(cv2.dilate(m.astype(np.uint8), disk(8)) > 0)
    if it['src'] not in cache:
        cache[it['src']] = load_ai(it['src'])
    ai = cache[it['src']]
    e, dx, dy = register(ai, ring)
    A = shift(ai, dx, dy)
    print(name, 'shift %.2f %.2f rmse %.1f' % (dx, dy, e ** 0.5), 'px', int(md.sum()))
    A_raw = A.copy()
    if it.get('pale') == 'repaint':
        HAIRZONE[:] = False
        if it.get('hairbox'):
            x0, y0, x1, y1 = it['hairbox']; HAIRZONE[y0:y1, x0:x1] = True
        A = repaint(A, md)
    tf = it.get('tuft')
    if tf:   # pubic tuft from the AI, stretched up so it meets the wisps that show above the waistband
        x0, y0, x1, y1 = tf['box']
        R_, G_, B_ = A_raw[..., 0], A_raw[..., 1], A_raw[..., 2]
        gr_ = G_ / np.maximum(R_, 1); bg_ = B_ / np.maximum(G_, 1); Y_ = 0.3 * R_ + 0.59 * G_ + 0.11 * B_
        hc = ((gr_ > 0.865) | ((bg_ < 0.775) & (gr_ > 0.74) & (Y_ > 110))) & (R_ > 150)
        bx = np.zeros((H, W), bool); bx[y0:y1, x0:x1] = True
        hc &= bx
        ha = cv2.GaussianBlur(hc.astype(np.float32), (0, 0), 0.7)
        yt, yb = tf['top'], tf['bottom']
        src_top = int(np.where(hc.any(1))[0][0])
        k = (yb - yt) / max(yb - src_top, 1)
        mapy = np.tile(np.arange(H, dtype=np.float32)[:, None], (1, W))
        yy = np.arange(H, dtype=np.float32)
        sy = np.where((yy >= yt) & (yy <= yb), yb - (yb - yy) / k, yy)
        mapy[:] = sy[:, None]
        mapx = np.tile(np.arange(W, dtype=np.float32), (H, 1))
        hs = cv2.remap(A_raw, mapx, mapy, cv2.INTER_LINEAR)
        has = cv2.remap(ha, mapx, mapy, cv2.INTER_LINEAR)
        has[:yt - 2] = 0
        A = A * (1 - has[..., None]) + hs * has[..., None]
        md = md | (has > 0.05)
        print('   tuft: src top', src_top, 'stretch %.2f' % k)
    elif it.get('pale'):
        R_, G_, B_ = A[..., 0], A[..., 1], A[..., 2]
        Y_ = 0.3 * R_ + 0.59 * G_ + 0.11 * B_
        gr = G_ / np.maximum(R_, 1)
        bg_ = B_ / np.maximum(G_, 1)
        hair = (gr > 0.86) & (bg_ < 0.80) & (R_ > 170)
        skin = (R_ - B_ > 35) & (Y_ > 70) & ~hair
        mdp = cv2.dilate(m.astype(np.uint8), disk(it['pale_grow'])) > 0 if 'pale_grow' in it else md
        tan = skin & (gr < 0.745) & mdp
        tan_o = cv2.morphologyEx(tan.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(tan_o, 8)
        big = np.zeros(n, bool); big[1:] = st[1:, cv2.CC_STAT_AREA] >= it.get('min_tan', 3000)
        conv = big[lab]
        conv = cv2.dilate(conv.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & tan
        A[conv] = A[conv] * K + C
        print('   tan->pale px', int(conv.sum()), 'kept small tan features', int((tan & ~conv).sum()))
    ks = it.get('keep_sil', False)
    if ks:
        kk = SIL_KEEP.copy()
        if isinstance(ks, list):
            from PIL import ImageDraw
            pm = Image.new('L', (W, H), 0); ImageDraw.Draw(pm).polygon([tuple(p) for p in ks], fill=1)
            kk &= np.asarray(pm) > 0
        A[kk] = M[kk]
    pg = it.get('paste_grow')
    if pg:   # paste the AI's whole hand (fingers too), so no outline is doubled; only the glove area is pale
        md = cv2.dilate(m.astype(np.uint8), disk(pg)) > 0
        a = cv2.GaussianBlur(md.astype(np.float32), (0, 0), 3.0)
        a = np.where(cv2.erode(md.astype(np.uint8), disk(6)) > 0, 1.0, a)
    else:
        a = cv2.GaussianBlur(md.astype(np.float32), (0, 0), 0.9)
        a = np.where(md, np.maximum(a, 0.5), a)
    base = base * (1 - a[..., None]) + A * a[..., None]
    cloth_a = np.maximum(cloth_a, m.astype(np.float32))
# clothing layer: item+outline pixels opaque; the outer AA ring unmixed against the base as ink
ring = (cv2.dilate((cloth_a > 0).astype(np.uint8), disk(2)) > 0) & (cloth_a == 0)
d = M - base
v = INK - base
ra = np.clip((d * v).sum(2) / np.maximum((v * v).sum(2), 1), 0, 1)
resid = np.abs(base * (1 - ra[..., None]) + INK * ra[..., None] - M).max(2)
hard = ring & (resid > 25)                       # ring pixels that are not ink AA (halo, trim): copy as they are
ca = np.where((cloth_a > 0) | hard, 1.0, np.where(ring, ra, 0)).astype(np.float32)
crgb = np.where(((cloth_a > 0) | hard)[..., None], M, INK)
rgba = np.dstack([np.clip(crgb, 0, 255), ca * 255]).astype(np.uint8)
Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).save(cfg['out'] + '_base.png')
Image.fromarray(rgba, 'RGBA').save(cfg['out'] + '_clothes.png')
rec = base * (1 - ca[..., None]) + crgb * ca[..., None]
print('recon err (mean abs over all px):', float(np.abs(rec - M).mean()), 'max:', float(np.abs(rec - M).max()))
