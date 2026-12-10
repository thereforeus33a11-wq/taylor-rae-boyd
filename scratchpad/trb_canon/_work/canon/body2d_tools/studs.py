"""studs.py: stud-free face plates and visemes, the face-canvas piercing sprites, and an anchor per plate and viseme.

usage: python3 studs.py --rig LIVE_RIG_DIR --work WORKDIR --layers LAYERDIR --out OUTDIR

The face canvas draws one of 13 expression plates (256 x 288 at plate_box) and, while he talks, a viseme (121 x 75 at
mouth_box) over it. Each of those images carries its own copy of the four face piercings (septum ring, the two brow
balls, the two vampire bites), each at its own spot, so crossfades show two half-strength pairs. This tool:

1. Cuts the four face-canvas sprites from the neutral plate (the pre-JPEG art; the same drawing as body.jpg's studs):
   domain = the body split's refill domain (layers/regions/skin_under_*.png), skin under it refilled by a quadratic fit
   on the skin ring 1.5 to 7 px out (line art and pixels more than 16 levels of luma from the ring median left out),
   clipped per channel to the ring's own range, then the stud unmixed over that refill exactly as split.py does
   (core alpha 1; a F + (1 - a) refill reproduces the plate pixel within 0.5 per channel).
2. For every plate and viseme: finds each piece by matching the sprite's opaque core (least squares over integer
   shifts within 14 px, refined to sub-pixel by a parabola), takes that image's own stud there (the matched core where
   the image looks like metal or a dark ball, its outline and metal within 4 to 5 px, its light or dark halo out to
   3 px), refills it the same way
   (alpha unchanged) and records the anchor: the sprite pivot (darkness-weighted centroid; metal-weighted for the
   septum ring) placed at the matched position. It also cuts the plate's own stud over its refill and records its
   centroid, the PLAN 2.5 measure, next to the matched anchor.
3. Pastes the sprites back at the rounded anchors over each stud-free image and measures how far that is from the
   original image (how much each drawing's stud differs from the kit).

Writes OUTDIR/plates/<expr>.png, OUTDIR/mouths/<viseme>.png, OUTDIR/sprites/<piece>.png, OUTDIR/anchors.json,
OUTDIR/GATE.json, OUTDIR/PREVIEW.png. The closed_* and eye_* overlays carry no piercing pixels and are not rewritten.
"""
import argparse, json, os, hashlib
import numpy as np, cv2
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument('--rig', required=True)
ap.add_argument('--work', required=True)
ap.add_argument('--layers', required=True)
ap.add_argument('--out', required=True)
args = ap.parse_args()

RIG = json.load(open(args.rig + '/rig.json'))
LJ = json.load(open(args.layers + '/layers.json'))
lab = np.load(args.work + '/labels.npy')
IDS = json.load(open(args.work + '/label_ids.json'))
H, W = lab.shape
PX0, PY0 = RIG['plate_box'][:2]
MX0, MY0 = RIG['mouth_box'][:2]
EXPRS = list(RIG['plates'])
VISEMES = list(RIG['mouths'])
PIECES = [('p_septum', 'P_SEPTUM', 'skin_under_septum'), ('p_brow', 'P_BROW', 'skin_under_brow'),
          ('p_vamp_R', 'P_VAMP_R', 'skin_under_vamp_R'), ('p_vamp_L', 'P_VAMP_L', 'skin_under_vamp_L')]
SEARCH = 14
for d in ('plates', 'mouths', 'sprites'):
    os.makedirs(f'{args.out}/{d}', exist_ok=True)

K3 = np.ones((3, 3), np.uint8)


def u8(m):
    return m.astype(np.uint8)


def dil(m, r):
    if r <= 0:
        return m.copy()
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    return cv2.dilate(u8(m), k) > 0


def luma(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def lineart(sub):
    return (luma(sub) < 115) & ((sub[..., 0] - sub[..., 2]) > 15)


def local_component(mask, c, touch=2, within=4):
    """Components of mask that touch c (within `touch` px) and stay within `within` px of it."""
    n, ll = cv2.connectedComponents(u8(mask & ~c), connectivity=8)
    near_ids = set(np.unique(ll[mask & ~c & dil(c, touch)])) - {0}
    out_ids = set(np.unique(ll[mask & ~c & ~dil(c, within)])) - {0}
    return np.isin(ll, sorted(near_ids - out_ids))


def skinmask(sub):
    return ((sub[..., 0] - sub[..., 2]) > 17) & (luma(sub) > 105)


def exact_alpha(p, cd, a0):
    """Same loop as split.py: alpha k/255 raised until a F + (1 - a) cd reproduces p within 0.5 on every channel."""
    n = len(p)
    k = np.clip(np.ceil(a0 * 255 - 1e-9), 0, 255).astype(np.int32)
    F = np.zeros((n, 3), np.float64)
    todo = np.ones(n, bool)
    for _ in range(257):
        if not todo.any():
            break
        a = k[todo].astype(np.float64) / 255.0
        pp, cc = p[todo], cd[todo]
        with np.errstate(divide='ignore', invalid='ignore'):
            f = np.where(a[:, None] > 0, np.round((pp - (1 - a[:, None]) * cc) / np.maximum(a[:, None], 1e-12)), 0)
        f = np.clip(f, 0, 255)
        ok = (np.abs(a[:, None] * f + (1 - a[:, None]) * cc - pp) < 0.5 - 1e-9).all(1)
        it = np.nonzero(todo)[0]
        F[it[ok]] = f[ok]
        todo[it[ok]] = False
        k[it[~ok]] = np.minimum(k[it[~ok]] + 1, 255)
    assert not todo.any()
    return k.astype(np.uint8), F.astype(np.uint8)


def start_alpha(p, cu, cd):
    diff = cu - cd
    den = (diff ** 2).sum(1)
    a = np.clip(((p - cd) * diff).sum(1) / np.maximum(den, 1e-6), 0, 1)
    a = np.where(den < 15 ** 2, 1.0, a)
    up = np.where(p > cd, (p - cd) / np.maximum(255 - cd, 1e-3), 0)
    dn = np.where(p < cd, (cd - p) / np.maximum(cd, 1e-3), 0)
    return np.maximum(a, np.clip(np.maximum(up, dn).max(1), 0, 1))


def colour_field(img, m, wins=(5, 11, 21)):
    out = np.zeros(img.shape[:2] + (3,), np.float64)
    have = np.zeros(img.shape[:2], bool)
    mf = m.astype(np.float32)
    for win in wins:
        c = cv2.boxFilter(mf, -1, (win, win), normalize=False)
        fill = (~have) & (c > 0.5)
        for ch in range(3):
            s = cv2.boxFilter((img[..., ch] * mf).astype(np.float32), -1, (win, win), normalize=False)
            out[..., ch][fill] = s[fill] / c[fill]
        have |= fill
    return out


def refill(img, dom, avoid):
    """Quadratic skin fit on the ring 1.5..7 px outside dom; values clipped per channel to the ring's range."""
    din = cv2.distanceTransform(u8(~dom), cv2.DIST_L2, 5)
    L = luma(img)
    sk = skinmask(img) & ~dom & ~avoid & ~lineart(img)
    near = sk & (din <= 7)
    med = np.median(L[near])
    ring = (din >= 1.5) & (din <= 7) & sk & (np.abs(L - med) < 16)
    ly, lx = np.mgrid[0:img.shape[0], 0:img.shape[1]].astype(np.float64)
    A = np.stack([np.ones_like(lx), lx, ly, lx * lx, ly * ly, lx * ly], -1)
    cf, *_ = np.linalg.lstsq(A[ring], img[ring], rcond=None)
    pred = A @ cf
    lo, hi = img[ring].min(0), img[ring].max(0)
    pred = np.round(np.clip(pred, lo, hi))
    resid = float(np.abs(A[ring] @ cf - img[ring]).mean())
    return pred, dict(ring_px=int(ring.sum()), fit_mean_abs_resid=round(resid, 2), ring_min_luma=round(float(L[ring].min()), 1),
                      ring_median_luma=round(float(med), 1))


def pivot_of(F, a, septum):
    al = a.astype(np.float64) / 255.0
    v = F.astype(np.float64).mean(2)
    w = al * np.clip((110 - v) / 110, 0, 1)
    if septum:
        w = al * np.clip((np.abs(F.astype(np.float64) - 128).max(2) + 1) / 128, 0, 1)
    ly, lx = np.mgrid[0:F.shape[0], 0:F.shape[1]]
    return float((w * lx).sum() / w.sum()), float((w * ly).sum() / w.sum())


def unmix(img, dom, core, rv):
    """Stud over refilled skin: returns full-size (aq, F, low) with low = what the image holds under the stud."""
    ys, xs = np.nonzero(dom)
    p = img[ys, xs]
    cdv = rv[ys, xs]
    cu = colour_field(img, core)[ys, xs]
    a0 = start_alpha(p, cu, cdv)
    is_core = core[ys, xs]
    a0[is_core] = 1.0
    a0[(np.abs(p - cdv).max(1) <= 1) & ~is_core] = 0
    aq, F = exact_alpha(p, cdv, a0)
    A = np.zeros(img.shape[:2], np.uint8)
    FF = np.zeros(img.shape, np.uint8)
    low = img.copy()
    A[ys, xs] = aq
    FF[ys, xs] = F
    low[ys, xs] = np.where((aq == 0)[:, None], p, cdv)
    return A, FF, low


def load(path):
    return np.asarray(Image.open(path).convert('RGBA')).astype(np.float64)


def to_local(mask_full, ox, oy, h, w):
    out = np.zeros((h, w), bool)
    x0, y0 = max(ox, 0), max(oy, 0)
    x1, y1 = min(ox + w, W), min(oy + h, H)
    out[y0 - oy:y1 - oy, x0 - ox:x1 - ox] = mask_full[y0:y1, x0:x1]
    return out


def shift(m, dx, dy):
    out = np.zeros_like(m)
    h, w = m.shape
    ys, xs = np.nonzero(m)
    ys, xs = ys + dy, xs + dx
    ok = (ys >= 0) & (ys < h) & (xs >= 0) & (xs < w)
    out[ys[ok], xs[ok]] = True
    return out


# ------------------------------------------------------------------------------------------------ 1. kit from neutral
N = load(f"{args.rig}/plates/neutral.png")
ph, pw = N.shape[:2]
NRGB = N[..., :3]
kit = {}
doms_n = {}
for name, lname, reg in PIECES:
    core = to_local(lab == IDS[lname], PX0, PY0, ph, pw)
    dom = to_local(np.asarray(Image.open(f"{args.layers}/regions/{reg}.png")) > 0, PX0, PY0, ph, pw) | core
    doms_n[name] = (dom, core)
avoid_all_n = np.zeros((ph, pw), bool)
for name in doms_n:
    avoid_all_n |= dil(doms_n[name][0], 1)
kit_low = NRGB.copy()
for name, lname, reg in PIECES:
    dom, core = doms_n[name]
    rv, st = refill(NRGB, dom, avoid_all_n & ~dom)
    A, FF, low = unmix(NRGB, dom, core, rv)
    kit_low[dom] = low[dom]
    ys, xs = np.nonzero(A > 0)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    spr = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    spr[..., :3] = FF[y0:y1, x0:x1]
    spr[..., 3] = A[y0:y1, x0:x1]
    fn = f"{args.out}/sprites/{name}.png"
    Image.fromarray(spr, 'RGBA').save(fn, compress_level=9)
    piv = pivot_of(spr[..., :3], spr[..., 3], name == 'p_septum')
    kit[name] = dict(sprite=f'sprites/{name}.png', size=[int(x1 - x0), int(y1 - y0)], pivot=[round(piv[0], 3), round(piv[1], 3)],
                     neutral_origin=[int(x0 + PX0), int(y0 + PY0)],
                     neutral_anchor=[round(x0 + PX0 + piv[0], 3), round(y0 + PY0 + piv[1], 3)],
                     pivot_def='metal-weighted centroid' if name == 'p_septum' else 'darkness-weighted centroid',
                     opaque_px=int((spr[..., 3] == 255).sum()), soft_px=int(((spr[..., 3] > 0) & (spr[..., 3] < 255)).sum()),
                     md5=hashlib.md5(open(fn, 'rb').read()).hexdigest(), neutral_refill=st,
                     _spr=spr, _core=(spr[..., 3] == 255), _dom=dom[y0:y1, x0:x1].copy(), _org=(int(x0), int(y0)))
    body = [p for p in LJ['parts'] if p['name'] == name][0]['face']
    kit[name]['body_sprite'] = dict(file='layers/' + body['sprite'], neutral_anchor=body['neutral_anchor'], md5=body['md5'])

# ------------------------------------------------------------------------------------------------ 2. every plate / viseme
def process(img, ox, oy, pieces, is_neutral=False):
    """img RGBA float local; ox, oy its origin in body pixels. Returns fixed RGBA, per-piece records."""
    h, w = img.shape[:2]
    rgb = img[..., :3]
    out = img.copy()
    recs = {}
    found = {}
    for name in pieces:
        k = kit[name]
        spr = k['_spr'].astype(np.float64)
        cy, cx = np.nonzero(k['_core'])
        # sprite origin in local coords at the neutral position
        bx = k['neutral_origin'][0] - ox
        by = k['neutral_origin'][1] - oy
        Fc = spr[cy, cx, :3]
        S = np.full((2 * SEARCH + 1, 2 * SEARCH + 1), np.inf)
        for dy in range(-SEARCH, SEARCH + 1):
            for dx in range(-SEARCH, SEARCH + 1):
                yy, xx = cy + by + dy, cx + bx + dx
                if yy.min() < 0 or xx.min() < 0 or yy.max() >= h or xx.max() >= w:
                    continue
                S[dy + SEARCH, dx + SEARCH] = ((rgb[yy, xx] - Fc) ** 2).sum()
        iy, ix = np.unravel_index(np.argmin(S), S.shape)
        dy, dx = iy - SEARCH, ix - SEARCH

        def para(a, b, c):
            den = a - 2 * b + c
            return 0.0 if not np.isfinite(den) or den <= 0 else float(np.clip(0.5 * (a - c) / den, -0.5, 0.5))
        sx = para(S[iy, ix - 1], S[iy, ix], S[iy, ix + 1]) if 0 < ix < 2 * SEARCH else 0.0
        sy = para(S[iy - 1, ix], S[iy, ix], S[iy + 1, ix]) if 0 < iy < 2 * SEARCH else 0.0
        core_mad = float(np.sqrt(S[iy, ix] / len(cy) / 3))
        found[name] = (dx, dy, sx, sy, core_mad, bx, by)
    # domains (all pieces first, so each refill avoids the others)
    doms = {}
    for name in pieces:
        k = kit[name]
        dx, dy, sx, sy, core_mad, bx, by = found[name]
        d0 = np.zeros((h, w), bool)
        c0 = np.zeros((h, w), bool)
        ky, kx = np.nonzero(k['_dom'])
        yy, xx = ky + by + dy, kx + bx + dx
        ok = (yy >= 0) & (yy < h) & (xx >= 0) & (xx < w)
        d0[yy[ok], xx[ok]] = True
        ky, kx = np.nonzero(k['_core'])
        yy, xx = ky + by + dy, kx + bx + dx
        c0[yy, xx] = True
        doms[name] = [d0, c0]
    for name in pieces:
        d0, c0 = doms[name]
        others = np.zeros((h, w), bool)
        for o in pieces:
            if o != name:
                others |= dil(doms[o][0], 1)
        if not is_neutral:
            # this image's own stud: the matched sprite core where the image looks like metal or a dark ball, plus the
            # dark pixels and line art right next to it that stay within 4 px (its outline; brow hair, lip and nose
            # lines run further and stay), metal-grey or near-black pixels within 5 px, plus its halo out to 3 px (more
            # than 8 levels off the refill and on the line from the skin to the stud's dark colour or to white; lips
            # are off both lines; freckles are neither near-black nor grey)
            L = luma(rgb)
            rv0, _ = refill(rgb, d0, others)
            Lr = luma(rv0)
            chroma = rgb.max(2) - rgb.min(2)
            studlike = (L < Lr - 25) | ((chroma < 35) & (np.abs(rgb - rv0).max(2) > 20))
            c = c0 & studlike
            dark_a = (lineart(rgb) | (L < np.minimum(125, Lr - 40))) & ~c & ~others
            metal = ((L < 95) | ((chroma < 30) & (np.abs(rgb - rv0).max(2) > 25))) & ~c & ~others
            c = c | local_component(dark_a, c, 2, 4) | local_component(metal, c, 3, 5)
            rv1, _ = refill(rgb, c, others)
            dev = np.abs(rgb - rv1).max(2)
            dkp = rgb[c & (L < 80)]
            dk = dkp.mean(0) if len(dkp) else np.array([30.0, 20.0, 20.0])
            def off_line(target):
                dirv = target[None, None, :] - rv1
                t = np.clip(((rgb - rv1) * dirv).sum(2) / np.maximum((dirv ** 2).sum(2), 1e-6), 0, 1)
                return np.sqrt(((rgb - rv1 - t[..., None] * dirv) ** 2).sum(2))
            Lv = luma(rv1)
            halo = ((L < Lv - 4) & (off_line(dk) < 15)) | ((L > Lv + 4) & (off_line(np.array([255.0, 255, 255])) < 15))
            ext = dil(c, 3) & ~c & (dev > 8) & halo & ~others & ~lineart(rgb)
            d0 = c | ext
            n_, l_ = cv2.connectedComponents(u8(d0), connectivity=8)
            keep = set(np.unique(l_[c])) - {0}
            d0 = np.isin(l_, list(keep))
            c0 = c
        doms[name] = [d0, c0, others]
    for name in pieces:
        d0, c0, others = doms[name]
        dx, dy, sx, sy, core_mad, bx, by = found[name]
        rv, st = refill(rgb, d0, others)
        if is_neutral:
            low = kit_low
        else:
            low = rv
        out[d0, :3] = low[d0]
        # the image's own stud, cut over its refill: its centroid is the PLAN 2.5 measure
        A, FF, _ = unmix(rgb, d0, c0, rv)
        ys, xs = np.nonzero(A > 0)
        x0, y0 = xs.min(), ys.min()
        crop_F = FF[y0:ys.max() + 1, x0:xs.max() + 1]
        crop_A = A[y0:ys.max() + 1, x0:xs.max() + 1]
        pv = pivot_of(crop_F, crop_A, name == 'p_septum')
        own = [x0 + ox + pv[0], y0 + oy + pv[1]]
        k = kit[name]
        matched = [k['neutral_anchor'][0] + dx + sx, k['neutral_anchor'][1] + dy + sy]
        own_dark = int((crop_A == 255).sum())
        recs[name] = dict(anchor=[round(matched[0], 2), round(matched[1], 2)],
                          own_centroid=[round(own[0], 2), round(own[1], 2)],
                          anchor_vs_own_px=round(float(np.hypot(matched[0] - own[0], matched[1] - own[1])), 2),
                          shift_from_neutral=[round(dx + sx, 2), round(dy + sy, 2)],
                          core_rms_vs_kit=round(core_mad, 2), own_opaque_px=own_dark, kit_opaque_px=int(k['_core'].sum()),
                          refilled_px=int(d0.sum()), refill=st)
        # darkness check: nothing in the refilled area darker than the darkest ring skin
        Lr = luma(out[..., :3])[d0]
        recs[name]['refilled_min_luma'] = round(float(Lr.min()), 1)
        recs[name]['refill_not_darker'] = bool(Lr.min() >= st['ring_min_luma'] - 0.5)
        doms[name].append(rv)
    return out, recs, doms


def paste(base, ox, oy, recs, pieces):
    """Sprites over the fixed image at the rounded anchors (straight alpha, float)."""
    o = base.copy()
    h, w = o.shape[:2]
    for name in pieces:
        k = kit[name]
        spr = k['_spr'].astype(np.float64)
        ax, ay = recs[name]['anchor']
        x0 = int(round(ax - k['pivot'][0])) - ox
        y0 = int(round(ay - k['pivot'][1])) - oy
        sh, sw = spr.shape[:2]
        ys0, xs0 = max(0, -y0), max(0, -x0)
        ys1, xs1 = min(sh, h - y0), min(sw, w - x0)
        s = spr[ys0:ys1, xs0:xs1]
        a = s[..., 3:] / 255.0
        reg = o[y0 + ys0:y0 + ys1, x0 + xs0:x0 + xs1]
        reg[..., :3] = s[..., :3] * a + reg[..., :3] * (1 - a)
    return o


report = dict(plates={}, mouths={})
fixed = {}
orig = {}
for e in EXPRS:
    img = load(f"{args.rig}/plates/{e}.png")
    out, recs, doms = process(img, PX0, PY0, [p[0] for p in PIECES], is_neutral=(e == 'neutral'))
    fixed['plate/' + e] = (out, PX0, PY0, recs, [p[0] for p in PIECES])
    orig['plate/' + e] = img
    report['plates'][e] = recs
for v in VISEMES:
    img = load(f"{args.rig}/mouths/{v}.png")
    pieces = ['p_septum', 'p_vamp_R', 'p_vamp_L']
    out, recs, doms = process(img, MX0, MY0, pieces)
    fixed['mouth/' + v] = (out, MX0, MY0, recs, pieces)
    orig['mouth/' + v] = img
    report['mouths'][v] = recs

# ------------------------------------------------------------------------------------------------ 3. save + checks
gate = dict(rule='neutral plate with the four sprites at their neutral anchors equals the original neutral plate within 1 '
                 'level; alpha of every plate and viseme unchanged; pixels outside the refilled areas unchanged; no refilled '
                 'pixel darker than the darkest skin in its fit ring', items={})
ok_all = True
for key, (out, ox, oy, recs, pieces) in fixed.items():
    kind, nm = key.split('/')
    o8 = np.clip(np.round(out), 0, 255).astype(np.uint8)
    fn = f"{args.out}/{'plates' if kind == 'plate' else 'mouths'}/{nm}.png"
    Image.fromarray(o8, 'RGBA').save(fn, compress_level=9)
    src = orig[key]
    alpha_same = bool((o8[..., 3] == src[..., 3]).all())
    touched = np.abs(o8[..., :3].astype(np.float64) - src[..., :3]).max(2) > 0
    pasted = paste(o8.astype(np.float64), ox, oy, recs, pieces)
    diff = np.abs(np.round(pasted[..., :3]) - src[..., :3]).max(2)
    vis = src[..., 3] > 0
    it = dict(file=os.path.relpath(fn, args.out), md5=hashlib.md5(open(fn, 'rb').read()).hexdigest(), alpha_identical=alpha_same,
              changed_px=int(touched.sum()), pasted_vs_original=dict(max=int(diff[vis].max()), px_over_1=int((diff[vis] > 1).sum()),
                                                                     px_over_16=int((diff[vis] > 16).sum())),
              refill_not_darker=all(recs[n]['refill_not_darker'] for n in pieces))
    ok_all &= alpha_same and it['refill_not_darker']
    if key == 'plate/neutral':
        it['neutral_exact'] = bool(diff[vis].max() <= 1)
        ok_all &= it['neutral_exact']
    gate['items'][key] = it
gate['pass'] = bool(ok_all)

# anchors.json
anchors = dict(
    v=1, frame='body.jpg pixels (1664 x 2496); plate_box %s, mouth_box %s' % (RIG['plate_box'], RIG['mouth_box']),
    sprites={n: {k: v for k, v in kit[n].items() if not k.startswith('_')} for n in kit},
    draw='each sprite once per face-canvas frame, after the viseme and before hair_front.png, at full opacity, at '
         'Math.round(anchor - pivot) on the face canvas (anchor minus plate_box origin)',
    blend=dict(expression='E = lerp(A[prevExpr], A[expr], exprT) while crossfading, else A[expr]',
               viseme='amt = mouthAmt * (1 - 0.4 * smileHold); with a previous viseme fading (mouthT < 1): weights base '
                      '(1 - amt)(1 - amt mouthT), previous amt (1 - amt mouthT), current amt mouthT; else base 1 - amt, current '
                      'amt; anchor = weighted sum of E, A[prevMouth], A[mouth]',
               pieces_following_visemes=['p_septum', 'p_vamp_R', 'p_vamp_L'], pieces_expression_only=['p_brow'],
               septum_note='every viseme holds the ring at its neutral spot; its viseme anchors are measured like the rest'),
    plates={e: {n: report['plates'][e][n]['anchor'] for n in report['plates'][e]} for e in EXPRS},
    mouths={v: {n: report['mouths'][v][n]['anchor'] for n in report['mouths'][v]} for v in VISEMES},
    unchanged=sorted([f for f in os.listdir(args.rig + '/plates') if f.startswith(('closed_', 'eye_')) or f.endswith('_open.png')]),
)
json.dump(anchors, open(args.out + '/anchors.json', 'w'), indent=1)
gate['measures'] = report
json.dump(gate, open(args.out + '/GATE.json', 'w'), indent=1)

# ------------------------------------------------------------------------------------------------ preview
win = (790, 290, 950, 500)
s = 2


def cell(arr, ox, oy, bg=(128, 128, 128)):
    full = np.zeros((H, W, 4))
    h, w = arr.shape[:2]
    full[oy:oy + h, ox:ox + w] = arr
    c = full[win[1]:win[3], win[0]:win[2]]
    a = c[..., 3:] / 255
    o = c[..., :3] * a + np.array(bg) * (1 - a)
    return np.kron(o, np.ones((s, s, 1)))


def draw(dst, src, x, y, alpha=1.0):
    """source-over of a straight-alpha RGBA image at integer (x, y) on a straight-alpha float canvas"""
    h, w = src.shape[:2]
    H2, W2 = dst.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W2), min(y + h, H2)
    s_ = src[y0 - y:y1 - y, x0 - x:x1 - x]
    d_ = dst[y0:y1, x0:x1]
    sa = s_[..., 3:] / 255.0 * alpha
    da = d_[..., 3:] / 255.0
    oa = sa + da * (1 - sa)
    rgb = np.where(oa > 0, (s_[..., :3] * sa + d_[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-9), 0)
    d_[..., :3] = rgb
    d_[..., 3:] = oa * 255


def face_frame(plates, mouths, expr, prev_expr=None, expr_t=1.0, mouth=None, prev_mouth=None, mouth_t=1.0, mouth_amt=0.0,
               smile_hold=0.0, studs=False):
    """composeFace (plates, visemes; irises and hair_front left out) and, with studs, the four sprites at the anchor blend"""
    cv = np.zeros((ph, pw, 4))
    if prev_expr and expr_t < 1 and prev_expr != expr:
        a = np.zeros((ph, pw, 4)); draw(a, plates[prev_expr], 0, 0)
        b = np.zeros((ph, pw, 4)); draw(b, plates[expr], 0, 0)
        draw(cv, a, 0, 0); draw(cv, b, 0, 0, expr_t)
    else:
        draw(cv, plates[expr], 0, 0)
    amt = 0.0
    if mouth and mouth_amt > 0.01:
        amt = mouth_amt * (1 - 0.4 * min(1.0, max(0.0, smile_hold)))
        ox, oy = MX0 - PX0, MY0 - PY0
        if prev_mouth and mouth_t < 1:
            draw(cv, mouths[prev_mouth], ox, oy, amt)
            draw(cv, mouths[mouth], ox, oy, amt * mouth_t)
        else:
            draw(cv, mouths[mouth], ox, oy, amt)
    if studs:
        for name in kit:
            A_e = np.array(anchors['plates'][expr][name])
            if prev_expr and expr_t < 1 and prev_expr != expr:
                A_e = np.array(anchors['plates'][prev_expr][name]) * (1 - expr_t) + A_e * expr_t
            pos = A_e
            if mouth and amt > 0 and name in anchors['mouths'][mouth]:
                if prev_mouth and mouth_t < 1:
                    wb, wp, wc = (1 - amt) * (1 - amt * mouth_t), amt * (1 - amt * mouth_t), amt * mouth_t
                    pos = wb * A_e + wp * np.array(anchors['mouths'][prev_mouth][name]) + wc * np.array(anchors['mouths'][mouth][name])
                else:
                    pos = (1 - amt) * A_e + amt * np.array(anchors['mouths'][mouth][name])
            k = kit[name]
            draw(cv, k['_spr'].astype(np.float64), int(round(pos[0] - k['pivot'][0])) - PX0, int(round(pos[1] - k['pivot'][1])) - PY0)
    return cv


P_ORIG = {e: orig['plate/' + e] for e in EXPRS}
M_ORIG = {v: orig['mouth/' + v] for v in VISEMES}
P_FIX = {e: np.clip(np.round(fixed['plate/' + e][0]), 0, 255) for e in EXPRS}
M_FIX = {v: np.clip(np.round(fixed['mouth/' + v][0]), 0, 255) for v in VISEMES}

rows = []
labels = []
for key in fixed:
    kind, nm = key.split('/')
    if kind == 'plate':
        a = face_frame(P_ORIG, M_ORIG, nm)
        b = face_frame(P_FIX, M_FIX, nm)
        c = face_frame(P_FIX, M_FIX, nm, studs=True)
    else:
        a = face_frame(P_ORIG, M_ORIG, 'neutral', mouth=nm, mouth_amt=1.0)
        b = face_frame(P_FIX, M_FIX, 'neutral', mouth=nm, mouth_amt=1.0)
        c = face_frame(P_FIX, M_FIX, 'neutral', mouth=nm, mouth_amt=1.0, studs=True)
    d = np.abs(c[..., :3] - a[..., :3]).max(2, keepdims=True)
    dimg = np.concatenate([np.clip(d * 8, 0, 255)] * 3 + [np.full(d.shape, 255.0)], 2)
    rows.append([cell(a, PX0, PY0), cell(b, PX0, PY0), cell(c, PX0, PY0), cell(dimg, PX0, PY0, (0, 0, 0))])
    labels.append(key + ('' if kind == 'plate' else ' (over neutral, amt 1)'))
# talking frames: today's images vs stud-free images with one sprite per piece at the anchor blend
FRAMES = [dict(expr='grin', mouth='O', mouth_amt=0.7), dict(expr='laugh', mouth='A', mouth_amt=0.6),
          dict(expr='neutral', mouth='A', prev_mouth='E', mouth_t=0.5, mouth_amt=0.8),
          dict(expr='grin', prev_expr='sad', expr_t=0.5, mouth='talk', mouth_amt=0.6),
          dict(expr='smile', mouth='O', mouth_amt=0.9, smile_hold=1.0), dict(expr='surprised', mouth='U', mouth_amt=0.5)]
for f in FRAMES:
    a = face_frame(P_ORIG, M_ORIG, **f)
    c = face_frame(P_FIX, M_FIX, studs=True, **f)
    rows.append([cell(a, PX0, PY0), cell(c, PX0, PY0)])
    labels.append('talking ' + ', '.join(f'{k}={v}' for k, v in f.items()) + ': today | fixed')
cw, chh = (win[2] - win[0]) * s, (win[3] - win[1]) * s
per_row = 2
nrows = (len(rows) + per_row - 1) // per_row
sheet = Image.new('RGB', (per_row * (4 * (cw + 3) + 12), nrows * (chh + 16) + 22), (255, 255, 255))
dr = ImageDraw.Draw(sheet)
dr.text((4, 4), 'plates and visemes: today | stud-free | stud-free + kit sprites at the anchors | |that - today| x8. '
                'Last rows: talking frames, today | fixed (one sprite per piece at the anchor blend)', fill=(0, 0, 0))
for i, (cells, lb) in enumerate(zip(rows, labels)):
    X = (i % per_row) * (4 * (cw + 3) + 12)
    Y = 22 + (i // per_row) * (chh + 16)
    dr.text((X + 2, Y), lb, fill=(0, 0, 0))
    for j, c in enumerate(cells):
        sheet.paste(Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)), (X + j * (cw + 3), Y + 14))
sheet.save(args.out + '/PREVIEW.png')
print(json.dumps({k: (v['pasted_vs_original'], v['alpha_identical'], v.get('neutral_exact')) for k, v in gate['items'].items()}, indent=0))
print('PASS', gate['pass'])
