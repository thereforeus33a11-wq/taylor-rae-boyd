"""Make tan-line edges crisp: split the freckles off as a layer, re-sort the skin into pale or tan along a
smooth target edge, refill each pixel from clean colour of its class nearby, then lay the freckles back on.

python snap.py src dst cfg.json [overlay.png]

cfg = {"regions": [ {
   "roi":   [[x,y],...],        skin inside may change (keep hands, gloves and the outline rim light out)
   "target":[[x,y],...],        optional: pale inside this polygon (4x supersampled edge); else "auto"
   "auto_sigma": 2.5,           auto target = current pale classification, smoothed with this sigma
   "add": [[[x,y],...],...],    auto target: polygons forced pale
   "cut": [[[x,y],...],...],    auto target: polygons forced tan
   "gr_pale": 0.755, "gr_tan": 0.715,   G/R of clean pale / clean tan (freckle-free)
   "drop_freckles": [[[x,y],...],...],  freckles inside these polygons are not laid back
   "new_pale": "nc" | "map"     colour for skin that turns pale: nearby clean pale (nc) or tan->pale mapping
   "band": [{"edge":[[x,y],..], "T":17, "down":14}]   pale = strip T px thick on the skin side of an ink edge
                                (perpendicular offset toward smaller y unless "side": -1)
   "hair": {"box":[x0,y0,x1,y1], "gr":0.855, "R":175}  cream hair strands kept as they are (glow is not hair)
   "erase": [poly,...]          inside: every non-hair pixel is repainted (ink tails, rim stripes, glow)
   "tan_exclude"/"pale_exclude": [poly,...]  pixels there are not used as clean colour sources
   "tan_set": [{"poly":..., "rgb":[r,g,b]}]  flat tan there
   "restamp": {"scale":0.6, "rmin":0.7, "rmax":1.8}  redraw freckles as crisp dots instead of the soft layer
   "retint": [{"poly":..., "min_gr":0.73, "gr":0.70, "br":0.585}]  after: pale-ish skin there tinted to tan ratios
 }, ...]}
Pale tone mapping (same as tanband): tan lit (228,162,138) -> (243,204,172); tan shade (188,116,90) -> (210,168,136).
"""
import json, sys
import cv2, numpy as np
from PIL import Image, ImageDraw

src, dst, cfgp = sys.argv[1:4]
ovp = sys.argv[4] if len(sys.argv) > 4 else None
cfg = json.load(open(cfgp))
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
H, W = a.shape[:2]
PLIT, PDARK = np.array([243, 204, 172], np.float32), np.array([210, 168, 136], np.float32)
YL, YS = 0.3 * 228 + 0.59 * 162 + 0.11 * 138, 0.3 * 188 + 0.59 * 116 + 0.11 * 90


def lum(x):
    return 0.3 * x[..., 0] + 0.59 * x[..., 1] + 0.11 * x[..., 2]


def poly_cov(pts, ss=4):
    m = Image.new('L', (W * ss, H * ss), 0)
    ImageDraw.Draw(m).polygon([(p[0] * ss + ss / 2 - 0.5, p[1] * ss + ss / 2 - 0.5) for p in pts], fill=255)
    return np.asarray(m.resize((W, H), Image.BOX)).astype(np.float32) / 255


def poly_mask(pts):
    return poly_cov(pts, 1) > 0.5


def band_poly(edge, T, down, side=1):
    e = np.array(edge, float)
    d = np.gradient(e, axis=0)
    n = np.stack([d[:, 1], -d[:, 0]], 1) / np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-6)[:, None]
    n *= np.where(n[:, 1:2] > 0, -1, 1) * side            # normal pointing up (smaller y)
    top = e + n * T; bot = e - n * down
    return [list(map(float, p)) for p in np.vstack([top, bot[::-1]])]


def nc_fill(img, mask, region, sigmas=(2.5, 5, 10, 20, 40), final=True):
    """normalized convolution: smallest sigma that has enough clean pixels nearby"""
    out = np.zeros_like(img); done = np.zeros(img.shape[:2], bool)
    m = mask.astype(np.float32)
    for s in sigmas:
        w = cv2.GaussianBlur(m, (0, 0), s)
        num = np.stack([cv2.GaussianBlur(img[..., c] * m, (0, 0), s) for c in range(3)], -1)
        ok = region & ~done & (w > 0.12)
        out[ok] = (num / np.maximum(w[..., None], 1e-4))[ok]
        done |= ok
    if final and mask.any():                        # anything left: nearest clean pixel
        left = region & ~done
        if left.any():
            _, lab = cv2.distanceTransformWithLabels((~mask).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
            sy, sx = np.nonzero(mask)
            l = lab[left] - 1
            out[left] = img[sy[l], sx[l]]
            done |= left
    return out, done


overlay = a.copy()
for rg in cfg['regions']:
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    Y = lum(a); gr = G / np.maximum(R, 1)
    roi = poly_mask(rg['roi'])
    skin = (R - B > 30) & (R > 110) & (Y > 70) & (gr < 0.92)
    # freckle layer: small dark spots against an 11 px median
    a8 = np.clip(a, 0, 255).astype(np.uint8)
    med = cv2.medianBlur(a8, 11).astype(np.float32)
    Ym = lum(med)
    dark = ((Ym - Y) > 9) & roi
    n, lab, st, _ = cv2.connectedComponentsWithStats(dark.astype(np.uint8), connectivity=8)
    small = np.zeros(n, bool)
    small[1:] = (st[1:, cv2.CC_STAT_AREA] <= 70) & (st[1:, cv2.CC_STAT_WIDTH] <= 12) & (st[1:, cv2.CC_STAT_HEIGHT] <= 12)
    fr = small[lab] & roi
    # only spots on skin: the 11 px median must be skin, and keep away from the long ink lines and their AA
    medsk = (med[..., 0] - med[..., 2] > 30) & (med[..., 0] > 110) & (lum(med) > 80)
    ink = (Y < 85).astype(np.uint8)
    ni, li, si, _ = cv2.connectedComponentsWithStats(ink, connectivity=8)
    bigink = np.zeros(ni, bool); bigink[1:] = si[1:, cv2.CC_STAT_AREA] > 70
    nearink = cv2.dilate(bigink[li].astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    nonskin = ~skin & ~dark
    nearns = cv2.dilate(nonskin.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    fr &= medsk & ~nearink & ~nearns
    fr = cv2.dilate(fr.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & roi & ((Ym - Y) > 2.5) & ~nearink & medsk
    if not rg.get('freckles', True):
        fr[:] = False
    ratio = np.ones_like(a)
    ratio[fr] = np.clip(a[fr] / np.maximum(med[fr], 1), 0.2, 1.0)
    for p in rg.get('drop_freckles', []):
        ratio[poly_mask(p)] = 1.0
    hair = np.zeros_like(roi)
    hc = rg.get('hair')
    if hc:
        hx0, hy0, hx1, hy1 = hc['box']
        hb = np.zeros_like(roi); hb[hy0:hy1, hx0:hx1] = True
        glow = (R > 246) & (B / np.maximum(R, 1) > 0.78)
        hair = hb & (gr > hc.get('gr', 0.855)) & (R > hc.get('R', 175)) & ~glow
        ratio[hair] = 1.0; fr &= ~hair
    paint = roi & (skin | fr) & ~hair
    if rg.get('no_red'):   # red garment trims (hems, sleeve bands) are not skin
        paint &= ~((R > 140) & (G < 110) & (R - G > 80))
    for p in rg.get('erase', []):
        paint |= poly_mask(p) & ~hair & roi
    base = a.copy(); base[fr] = med[fr]
    grb = base[..., 1] / np.maximum(base[..., 0], 1)
    gp, gt = rg.get('gr_pale', 0.755), rg.get('gr_tan', 0.715)
    inner = cv2.erode(paint.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)   # no AA with rim or ink
    clean_p = paint & (grb > gp) & inner & (base[..., 1] - base[..., 2] > 18)
    clean_t = paint & (grb < gt) & inner
    erased = np.zeros_like(roi)
    for p in rg.get('erase', []):
        erased |= poly_mask(p)
    clean_p &= ~erased; clean_t &= ~erased
    for p in rg.get('tan_exclude', []):
        clean_t &= ~poly_mask(p)
    cm = rg.get('clean_margin', 0)
    if cm:   # AA left along an old pale edge is neither clean tan nor clean pale: refill it
        oldp = (paint & (grb > (gp + gt) / 2)).astype(np.uint8)
        clean_t &= ~cv2.dilate(oldp, np.ones((2 * cm + 1, 2 * cm + 1), np.uint8)).astype(bool)
    for p in rg.get('pale_exclude', []):
        clean_p &= ~poly_mask(p)
    # target coverage
    if rg.get('target') or rg.get('band'):
        c = poly_cov(rg['target']) if rg.get('target') else np.zeros(a.shape[:2], np.float32)
        for bd in rg.get('band', []):
            c = np.maximum(c, poly_cov(band_poly(bd['edge'], bd.get('T', 17), bd.get('down', 14), bd.get('side', 1))))
        for p in rg.get('cut', []):
            c[poly_mask(p)] = 0
    else:
        P = (paint & (grb > (gp + gt) / 2)).astype(np.float32)
        s = rg.get('auto_sigma', 2.5)
        k = int(s * 3) | 1
        P = cv2.morphologyEx(P, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
        P = cv2.morphologyEx(P, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
        ht = rg.get('hem_touch', 0)
        if ht:   # the band always reaches the hem: skin within ht px of the shorts (denim, cuff, their ink) is pale
            gar = (B > R + 8) & (B >= G - 5) & (Y > 55)
            gar = cv2.dilate(gar.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
            gar = gar | (cv2.dilate(gar.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool) & (Y < 80))
            Dg = cv2.distanceTransform((~gar).astype(np.uint8), cv2.DIST_L2, 5)
            hp = rg.get('hem_poly')
            near = (Dg <= ht) & paint & (poly_mask(hp) if hp else True)
            P[near] = 1
        for p in rg.get('add', []):
            P[poly_mask(p)] = 1
        for p in rg.get('cut', []):
            P[poly_mask(p)] = 0
        Ps = cv2.GaussianBlur(P, (0, 0), s)
        c = np.clip((Ps - 0.5) * s * 2.5066 + 0.5, 0, 1)
    c = c * paint
    # fills
    tanfill, okt = nc_fill(base, clean_t, paint)
    tanfill[clean_t] = base[clean_t]
    for ts in rg.get('tan_set', []):
        m_ = poly_mask(ts['poly']) & paint
        tanfill[m_] = np.array(ts['rgb'], np.float32)
    palefill, okp = nc_fill(base, clean_p, paint, sigmas=tuple(rg.get('pale_sigmas', (2.5, 5, 10))), final=rg.get('pale_final', False))
    palefill[clean_p] = base[clean_p]
    Yt = lum(tanfill)
    sc = np.clip((Yt - YS) / (YL - YS), 0.0, 1.3)[..., None]
    mapped = np.clip(PDARK + (PLIT - PDARK) * sc, 0, 255)
    if rg.get('new_pale', 'nc') == 'map':
        palefill = np.where(clean_p[..., None], base, mapped)
    else:
        palefill = np.where(okp[..., None] | clean_p[..., None], palefill, mapped)
    nm = (paint & ~clean_p & (c > 0)).astype(np.float32)      # smooth seams between fill scales in new pale
    if nm.any():
        wn = cv2.GaussianBlur(nm, (0, 0), 3)
        sm = np.stack([cv2.GaussianBlur(palefill[..., k] * nm, (0, 0), 3) for k in range(3)], -1) / np.maximum(wn[..., None], 1e-4)
        palefill = np.where(nm[..., None] > 0, sm, palefill)
    pb = rg.get('pale_blur')
    if pb:   # even out column steps in the pale band: blur along x inside the band only
        bm = ((c > 0.5) & paint).astype(np.float32)
        wb = cv2.GaussianBlur(bm, (0, 0), sigmaX=pb, sigmaY=0.6)
        sb = np.stack([cv2.GaussianBlur(palefill[..., k] * bm, (0, 0), sigmaX=pb, sigmaY=0.6) for k in range(3)], -1) / np.maximum(wb[..., None], 1e-4)
        palefill = np.where((bm > 0)[..., None], sb, palefill)
    fl = rg.get('flat')
    if fl:   # flat cel pale: lit or shade tone, from the current pale's / tan's own lit-or-shade value
        Yb = lum(base)
        lit = np.where(grb > (gp + gt) / 2, Yb > fl.get('y_pale', 190), Yb > fl.get('y_tan', 150))
        lit = cv2.medianBlur((lit * 255).astype(np.uint8), fl.get('med', 7)) > 127
        if fl.get('shade_poly'):            # explicit cel split instead
            lit = ~poly_mask(fl['shade_poly'])
        if fl.get('from_above'):            # lit/shade of the tan just above the band top, per column (slanted lookup)
            cm = (c > 0.5)
            ys_, xs_ = np.nonzero(cm)
            xa_, xb_ = xs_.min(), xs_.max() + 1
            ytop = np.full(W, -1)
            for x in range(xa_, xb_):
                col = np.nonzero(cm[:, x])[0]
                if len(col): ytop[x] = col.min()
            tY = np.full(W, np.nan)
            tsk = skin & ~hair & (gr < 0.72)
            for x in range(xa_, xb_):
                if ytop[x] < 0: continue
                rr = np.arange(ytop[x] - 7, ytop[x] - 2)
                ok_ = tsk[rr, x]
                if ok_.any(): tY[x] = Y[rr[ok_], x].mean()
            idx = np.arange(W); okc = ~np.isnan(tY)
            tY = np.interp(idx, idx[okc], tY[okc])
            sm_ = fl.get('smooth', 9)
            tYs = tY.copy()
            for x in range(xa_, xb_):
                tYs[x] = np.median(tY[max(0, x - sm_ // 2):x + sm_ // 2 + 1])
            kmap = np.zeros((H, W), np.float32)
            for sl in fl.get('slants', []):
                kmap[poly_mask(sl['poly'])] = sl['k']
            lit = np.zeros((H, W), bool)
            hh = np.clip(ys_ - ytop[xs_], 0, None)
            xl = np.clip(np.round(xs_ + kmap[ys_, xs_] * hh).astype(int), xa_, xb_ - 1)
            lit[ys_, xs_] = tYs[xl] > fl.get('thr', 163)
            for p in fl.get('lit_poly', []):
                lit[poly_mask(p)] = True
            for p in fl.get('shade_polys', []):
                lit[poly_mask(p)] = False
            # pixels just outside the >0.5 mask (AA ring): nearest decided pixel
            _, lab_ = cv2.distanceTransformWithLabels((~cm).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
            l_ = lab_ - 1
            lit = lit[ys_[l_], xs_[l_]]
        palefill = np.where(lit[..., None], np.array(fl['lit'], np.float32), np.array(fl['shade'], np.float32))
    cc = c[..., None]
    new = palefill * cc + tanfill * (1 - cc)
    rs = rg.get('restamp')
    if rs:
        fr0 = small[lab] & roi & medsk & ~nearink & ~nearns & ~hair
        if not rg.get('freckles', True):
            fr0[:] = False
        nn, l2, st2, cen = cv2.connectedComponentsWithStats(fr0.astype(np.uint8), connectivity=8)
        SS = 4
        for k in range(1, nn):
            x0_, y0_, w_, h_, A_ = st2[k]
            cx, cy = cen[k]
            r = float(np.clip(np.sqrt(A_ / np.pi) * rs.get('scale', 0.6), rs.get('rmin', 0.7), rs.get('rmax', 1.8)))
            pix = a[l2 == k]
            core = pix[np.argmin(lum(pix))]
            core = np.clip(core, [100, 70, 55], [150, 108, 92])          # warm grey-brown, never orange
            X0_, Y0_ = int(np.floor(cx - r - 2)), int(np.floor(cy - r - 2))
            X1_, Y1_ = int(np.ceil(cx + r + 2)), int(np.ceil(cy + r + 2))
            yy_, xx_ = np.mgrid[Y0_ * SS:Y1_ * SS, X0_ * SS:X1_ * SS]
            dd = np.hypot((xx_ + 0.5) / SS - 0.5 - cx, (yy_ + 0.5) / SS - 0.5 - cy)
            cv_ = (dd <= r).astype(np.float32).reshape(Y1_ - Y0_, SS, X1_ - X0_, SS).mean((1, 3))[..., None]
            sl_ = (slice(Y0_, Y1_), slice(X0_, X1_))
            new[sl_] = new[sl_] * (1 - cv_) + core * cv_
    else:
        new = new * ratio
    ie = rg.get('ink_edge')
    if ie is not None:   # antialias the new band against the garment's outline: ink coverage above the edge line
        e = np.array(rg['band'][0]['edge'], float); e[:, 1] += ie
        cov_i = poly_cov([list(p) for p in e] + [[e[-1][0], e[-1][1] - 40], [e[0][0], e[0][1] - 40]])
        cov_i = (cov_i * paint)[..., None]
        new = new * (1 - cov_i) + np.array([35, 18, 15], np.float32) * cov_i
    if rg.get('line_aa'):   # ink lines crossing or touching the band keep their AA: old ink coverage over the new colour
        Yo = lum(a)
        core = (Yo < 85) & roi
        nearL = cv2.dilate(core.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & paint & ~core
        refo, _ = nc_fill(a, paint & ~nearL & ~core, nearL, sigmas=(1.5, 3, 6))
        Yr = lum(refo)
        al = np.clip((Yr - Yo) / np.maximum(Yr - 35, 1), 0, 1) * nearL
        al[al < 0.04] = 0
        new = new * (1 - al[..., None]) + np.array([35, 18, 15], np.float32) * al[..., None]
    a = np.where(paint[..., None], new, a)
    for rt in rg.get('retint', []):
        m_ = poly_mask(rt['poly']) & skin & (gr > rt.get('min_gr', 0.73))
        a[m_, 1] = a[m_, 0] * rt.get('gr', 0.70)
        a[m_, 2] = a[m_, 0] * rt.get('br', 0.585)
    if ovp:
        overlay[c > 0.5] = 0.5 * overlay[c > 0.5] + 0.5 * np.array([0, 255, 0])
        overlay[fr] = [255, 0, 255]
    print(rg.get('name', '?'), 'paint', int(paint.sum()), 'pale', int((c > 0.5).sum()), 'freckle px', int(fr.sum()),
          'changed', int((np.abs(new - base * ratio).sum(-1) > 6)[paint].sum()))

Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(dst)
if ovp:
    Image.fromarray(np.clip(overlay, 0, 255).astype(np.uint8)).save(ovp)
