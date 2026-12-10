#!/usr/bin/env python3
"""regionmap.py - region maps and landmarks of a front head (v15face r1 / r2, or v14 for comparison).

Usage:
  python regionmap.py IMG --out PREFIX [--kind clothed|bare] [--no-lines] [--vis-scale 2]

Labels (PREFIX_labels.png, uint8; names in PREFIX_features.json 'legend'):
   0 keep      outside the head region (allowed mask of fix16/front widened by what v15face changed)
   1 bg        flat grey background inside the head region
   2 hair      blonde hair fill (lit, shadow, highlights)
   3 skin      face, ears and neck skin (blush and freckles are separate soft layers on top of it)
   4 visor     red visor fill (clothed)
   5 white     eye whites (sclera, with their blue-grey shadow)
   6 iris      aqua iris with its star highlight and dark ring
   7 liner     eye liner, lashes and wing (black, around each eye opening)
   8 brow      eyebrows
   9 mouth     mouth line
  10 nose      nose stroke and nose shading mark
  11 ink       every other black line: outline, jaw, hair strands, visor outline
  12 shadow    solid black fills (the chin shadow under the jaw)
  13 rim       blue-grey rim band inside the outline
  14 freckle   freckle dots (also listed in PREFIX_freckles.json)
Soft layers: PREFIX_blush.png (16-bit, 0..1 blush strength over skin), PREFIX_inkcov.png (16-bit ink coverage).
Ink centrelines: PREFIX_lines.json (vectorize.py format, each line tagged with its region label) and
PREFIX_centrelines.png. Landmarks: PREFIX_features.json (irises, eye corners, wing tips, brow ends, mouth, nose
tip, chin, visor box, crown, hair silhouette half-widths, face half-widths).
Pictures: PREFIX_vis.png (labels over the image), PREFIX_vis_classes.png (flat label colours).
"""
import argparse
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f17lib import (ALLOWED, AXIS_X, HEAD_BOX, V14, hsv, ink_coverage, jdump, load_mask, load_rgb, luma,
                    save_gray16, save_mask)

LEGEND = ['keep', 'bg', 'hair', 'skin', 'visor', 'white', 'iris', 'liner', 'brow', 'mouth', 'nose', 'ink',
          'shadow', 'rim', 'freckle']
COLORS = np.array([[0, 0, 0], [200, 200, 200], [240, 210, 120], [235, 140, 110], [220, 20, 30], [255, 255, 255],
                   [0, 230, 210], [40, 40, 160], [140, 60, 200], [255, 0, 160], [255, 140, 0], [20, 20, 20],
                   [90, 0, 0], [120, 170, 230], [120, 60, 20]], np.uint8)
ID = {n: i for i, n in enumerate(LEGEND)}


def head_region(rgb, shape):
    m = load_mask(ALLOWED, shape)
    v14c, v14b = load_rgb(V14['clothed']), load_rgb(V14['bare'])
    ch = (np.abs(rgb - v14c).max(-1) > 0) & (np.abs(rgb - v14b).max(-1) > 0)
    x0, y0, x1, y1 = HEAD_BOX
    box = np.zeros(shape[:2], bool)
    box[y0:y1, x0:x1] = True
    # what v15face changed outside the allowed mask in the head box counts too (its hair spills over)
    reg = (m | (ch & box)) & box
    return ndi.binary_closing(reg, np.ones((5, 5))) & box


def largest_cc(m, k=1):
    lab, n = ndi.label(m)
    if n == 0:
        return [np.zeros_like(m)]
    sizes = ndi.sum(m, lab, range(1, n + 1))
    order = np.argsort(-sizes)[:k]
    return [lab == (o + 1) for o in order]


def classify(rgb, region, kind):
    H, W = rgb.shape[:2]
    h, s, v = hsv(rgb)
    Y = luma(rgb)
    R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    c, _, F = ink_coverage(rgb, r=5)
    lab = np.zeros((H, W), np.uint8)
    # ink is near-neutral dark; a dark saturated colour (the maroon visor end, about (110, 23, 45)) is not ink
    inkm = region & (((c > 0.35) & (Y < 110) & ((s < 0.62) | (Y < 30))) | ((Y < 55) & (s < 0.55)))
    # background: flat grey connected to the head box border
    greyish = region & (s < 0.07) & (Y > 180) & (Y < 218) & (np.abs(R - B) < 8)
    x0, y0, x1, y1 = HEAD_BOX
    seed = np.zeros((H, W), bool)
    seed[y0:y1, x0] = seed[y0:y1, x1 - 1] = seed[y0, x0:x1] = True
    seed |= ~region & ndi.binary_dilation(region, iterations=1)
    bgl, _ = ndi.label(greyish)
    ids = np.unique(bgl[ndi.binary_dilation(seed, iterations=2) & greyish])
    bg = np.isin(bgl, ids[ids > 0])
    rim = region & ~bg & (B >= R + 6) & (s < 0.30) & (Y > 130)
    visor = region & (((h < 10) | (h > 328)) & (s > 0.42) & (R > 90)) & (np.arange(H)[:, None] < 280)
    if kind == 'bare':
        visor &= False
    iris = region & (h >= 150) & (h <= 205) & (s > 0.22) & (v > 0.25)
    skin = region & (h >= 3) & (h < 23) & (s > 0.18) & (s < 0.80) & (R - G >= 30) & (v > 0.25)
    hair = region & (((h >= 23) & (h <= 60) & (s > 0.06) & (s < 0.65)) | ((s < 0.14) & (Y >= 215))) & (v > 0.30)
    lab[region] = ID['hair']
    lab[hair] = ID['hair']
    lab[skin] = ID['skin']
    lab[visor] = ID['visor']
    lab[rim] = ID['rim']
    lab[iris] = ID['iris']
    lab[bg] = ID['bg']
    lab[inkm] = ID['ink']
    lab[~region] = ID['keep']
    return lab, c, F, Y, (h, s, v)


def find_eyes(rgb, lab, hsv_):
    h, s, v = hsv_
    iris = lab == ID['iris']
    band = np.zeros_like(iris)
    band[200:320, 660:940] = True
    comps = largest_cc(iris & band, 2)
    eyes = []
    for cmask in comps:
        if cmask.sum() < 40:
            continue
        filled = ndi.binary_fill_holes(ndi.binary_closing(cmask, np.ones((3, 3))))
        ys, xs = np.nonzero(filled)
        eyes.append(dict(mask=filled, c=(float(xs.mean()), float(ys.mean())), w=float(xs.max() - xs.min() + 1),
                         h=float(ys.max() - ys.min() + 1), area=int(filled.sum())))
    eyes.sort(key=lambda e: e['c'][0])
    return eyes


def segment_features(rgb, lab, c, Y, hsv_, eyes):
    H, W = lab.shape
    h, s, v = hsv_
    feats = {}
    ink = lab == ID['ink']
    inkany = ink | (c > 0.5)
    for side, e in zip(('L', 'R'), eyes):
        cx, cy = e['c']
        iw = e['w']
        bx0, bx1 = int(cx - 2.0 * iw), int(cx + 2.0 * iw)
        by0, by1 = int(cy - 0.95 * iw), int(cy + 0.60 * iw)
        box = np.zeros_like(ink)
        box[by0:by1, bx0:bx1] = True
        # eye white: light, low saturation pixels inside the box next to the iris (flood from the iris)
        lightc = box & (s < 0.18) & (Y > 150) & ~e['mask'] & (lab != ID['bg'])
        wl, _ = ndi.label(lightc)
        near = ndi.binary_dilation(e['mask'], iterations=3)
        ids = np.unique(wl[near & lightc])
        white = np.isin(wl, ids[ids > 0])
        # keep only white within 1.6 iris widths horizontally and 0.6 vertically of the iris centre
        yy, xx = np.mgrid[0:H, 0:W]
        white &= (np.abs(xx - cx) < 1.7 * iw) & (np.abs(yy - cy) < 0.65 * iw)
        opening = white | e['mask']
        lab[white] = ID['white']
        lab[e['mask'] & (lab != ID['white'])] = ID['iris']
        # liner: ink connected to the opening (dilated), within the box, below the brow band
        cand = box & inkany & (lab != ID['iris']) & (yy > cy - 0.75 * iw)
        cl, _ = ndi.label(cand, np.ones((3, 3)))
        touch = ndi.binary_dilation(opening, iterations=2)
        ids = np.unique(cl[touch & cand])
        liner = np.isin(cl, ids[ids > 0])
        lab[liner] = ID['liner']
        ys, xs = np.nonzero(opening)
        out_x = xs.max() if side == 'R' else xs.min()
        in_x = xs.min() if side == 'R' else xs.max()
        ly, lx = np.nonzero(liner)
        wing = (lx.max(), ly[lx == lx.max()].mean()) if side == 'R' else (lx.min(), ly[lx == lx.min()].mean())
        # brow: ink above the eye opening
        top = ys.min()
        bb = np.zeros_like(ink)
        bx0b, bx1b = (int(cx - 1.9 * iw), int(cx + 1.4 * iw)) if side == 'L' else (int(cx - 1.4 * iw), int(cx + 1.9 * iw))
        bb[int(top - 1.7 * iw):int(top - 0.25 * iw), bx0b:bx1b] = True
        bcand = bb & inkany & (lab != ID['liner'])
        blab, bn = ndi.label(bcand, np.ones((3, 3)))
        brow = np.zeros_like(ink)
        if bn:
            best, bscore = None, 0
            for i in range(1, bn + 1):
                m = blab == i
                yy_, xx_ = np.nonzero(m)
                span = xx_.max() - xx_.min() + 1
                hgt = yy_.max() - yy_.min() + 1
                score = m.sum() * (span / max(hgt, 1))
                if span >= 0.8 * iw and score > bscore:
                    best, bscore = m, score
            if best is not None:
                brow = best
                # cut crossing hair strands: fit the brow's centre curve (robust quadratic through the column
                # medians of the thickest columns) and keep pixels within 0.6 x thickness + 1.5 px of it
                yy_, xx_ = np.nonzero(brow)
                xs_u = np.unique(xx_)
                med = np.array([np.median(yy_[xx_ == x]) for x in xs_u])
                cnt = np.array([(xx_ == x).sum() for x in xs_u])
                wts = np.where(cnt <= np.percentile(cnt, 75), 1.0, 0.2)
                for _ in range(3):
                    pc = np.polyfit(xs_u, med, 2, w=wts)
                    res = med - np.polyval(pc, xs_u)
                    wts = wts * (np.abs(res) < 2.5 + 2 * np.median(np.abs(res)))
                th = np.median(cnt)
                keep = np.abs(yy_ - np.polyval(pc, xx_)) <= 0.6 * th + 1.5
                brow = np.zeros_like(brow)
                brow[yy_[keep], xx_[keep]] = True
                brow = largest_cc(brow, 1)[0]
                # trim end columns whose centre leaves the curve or whose run is much thicker (a strand joining)
                yy_, xx_ = np.nonzero(brow)
                xs_u = np.unique(xx_)
                good = []
                for x in xs_u:
                    col = yy_[xx_ == x]
                    good.append(abs(col.mean() - np.polyval(pc, x)) < 2.0 and len(col) <= 1.6 * th + 1)
                good = np.array(good)
                if good.any():
                    i0 = int(np.argmax(good))
                    i1 = len(good) - 1 - int(np.argmax(good[::-1]))
                    brow[:, :xs_u[i0]] = False
                    brow[:, xs_u[i1] + 1:] = False
        lab[brow] = ID['brow']
        f = dict(iris_c=e['c'], iris_w=e['w'], iris_h=e['h'], iris_area=e['area'],
                 opening_out=(float(out_x), float(ys[xs == out_x].mean())),
                 opening_in=(float(in_x), float(ys[xs == in_x].mean())),
                 opening_top=float(ys.min()), opening_bot=float(ys.max()),
                 opening_area=int(opening.sum()), wing=(float(wing[0]), float(wing[1])))
        if brow.any():
            by_, bx_ = np.nonzero(brow)
            o = bx_.max() if side == 'R' else bx_.min()
            i_ = bx_.min() if side == 'R' else bx_.max()
            f['brow_out'] = (float(o), float(by_[bx_ == o].mean()))
            f['brow_in'] = (float(i_), float(by_[bx_ == i_].mean()))
            f['brow_top'] = (float(bx_[by_ == by_.min()].mean()), float(by_.min()))
            # thickness profile: column heights of the brow
            cols = [int((brow[:, x]).sum()) for x in range(bx_.min(), bx_.max() + 1)]
            f['brow_thick_med'] = float(np.median(cols))
            f['brow_thick_max'] = float(np.max(cols))
            f['brow_len'] = float(bx_.max() - bx_.min() + 1)
        feats['eye_' + side] = f
    # mouth and nose: on the axis, below the eyes
    if len(eyes) == 2:
        ey = (eyes[0]['c'][1] + eyes[1]['c'][1]) / 2
        iod = eyes[1]['c'][0] - eyes[0]['c'][0]
        mx = (eyes[0]['c'][0] + eyes[1]['c'][0]) / 2
        yy, xx = np.mgrid[0:H, 0:W]
        # nose: darker-than-skin mark on the axis, 0.25..0.62 IOD below the eyes
        nb = (np.abs(xx - mx) < 0.22 * iod) & (yy > ey + 0.25 * iod) & (yy < ey + 0.62 * iod)
        bgY = cv2.medianBlur(np.clip(Y, 0, 255).astype(np.uint8), 9).astype(float)
        dark = nb & ((bgY - Y) > 22) & (lab != ID['hair']) & (lab != ID['bg'])
        nl, nn = ndi.label(dark, np.ones((3, 3)))
        nose = np.zeros_like(dark)
        if nn:
            sizes = ndi.sum(dark, nl, range(1, nn + 1))
            for i in np.argsort(-sizes)[:2]:
                if sizes[i] >= 6:
                    nose |= nl == i + 1
        lab[nose & (lab != ID['freckle'])] = ID['nose']
        if nose.any():
            ny_, nx_ = np.nonzero(nose)
            feats['nose'] = dict(tip=(float(nx_[ny_ == ny_.max()].mean()), float(ny_.max())),
                                 top=(float(nx_[ny_ == ny_.min()].mean()), float(ny_.min())),
                                 bbox=[int(nx_.min()), int(ny_.min()), int(nx_.max()), int(ny_.max())])
        # mouth: the widest dark horizontal mark 0.65..1.05 IOD below the eyes
        mb = (np.abs(xx - mx) < 0.45 * iod) & (yy > ey + 0.62 * iod) & (yy < ey + 1.05 * iod)
        dark = mb & ((bgY - Y) > 16) & (lab != ID['hair']) & (lab != ID['bg']) & (lab != ID['shadow'])
        ml, mn = ndi.label(ndi.binary_closing(dark, np.ones((1, 11))), np.ones((3, 3)))
        mouth = np.zeros_like(dark)
        if mn:
            best, bs = None, 0
            for i in range(1, mn + 1):
                m = ml == i
                yy_, xx_ = np.nonzero(m)
                span = xx_.max() - xx_.min() + 1
                hgt = yy_.max() - yy_.min() + 1
                if span > 2.5 * hgt and span > bs and span < 0.9 * iod:
                    best, bs = m, span
            if best is not None:
                mouth = best & dark
                # the mouth line is the run of dark pixels between its two ends (its faint middle included)
                yy_, xx_ = np.nonzero(mouth)
                for x in range(xx_.min(), xx_.max() + 1):
                    col = ((bgY[:, x] - Y[:, x]) > 10) & mb[:, x]
                    ys_ = np.nonzero(col)[0]
                    if len(ys_):
                        yc = np.median(yy_)
                        ys_ = ys_[np.abs(ys_ - yc) <= 2]
                        mouth[ys_, x] = True
        lab[mouth] = ID['mouth']
        if mouth.any():
            my_, mx_ = np.nonzero(mouth)
            feats['mouth'] = dict(L=(float(mx_.min()), float(my_[mx_ == mx_.min()].mean())),
                                  R=(float(mx_.max()), float(my_[mx_ == mx_.max()].mean())),
                                  c=(float(mx_.mean()), float(my_.mean())),
                                  thick_med=float(np.median([mouth[:, x].sum() for x in range(mx_.min(), mx_.max() + 1)])))
        feats['iod'] = float(iod)
        feats['eye_mid'] = (float(mx), float(ey))
    return feats


def shadows_and_rest(lab, c, Y):
    """Solid black fills (local thickness > 7 px and dark) -> shadow."""
    ink = (lab == ID['ink'])
    dt = cv2.distanceTransform(ink.astype(np.uint8), cv2.DIST_L2, 5)
    seeds = ink & (dt > 3.5) & (Y < 60)
    if seeds.any():
        rec = ndi.binary_propagation(seeds, mask=ink & (Y < 90))
        # only keep the solid part: grow seeds by their radius
        lab_s, n = ndi.label(seeds)
        solid = np.zeros_like(ink)
        ys, xs = np.nonzero(seeds)
        z = np.zeros(ink.shape, np.uint8)
        for yy, xx in zip(ys, xs):
            cv2.circle(z, (int(xx), int(yy)), int(np.ceil(dt[yy, xx])), 1, -1)
        solid = (z > 0) & rec
        sl, sn = ndi.label(solid)
        for i in range(1, sn + 1):
            m = sl == i
            if m.sum() >= 60:
                lab[m] = ID['shadow']
    return lab


def freckles_and_blush(rgb, lab, Y):
    """Freckle dots on the face skin (qgate's detector run over the whole face skin) and a soft blush map."""
    import qgate
    sk = (lab == ID['skin'])
    ys, xs = np.nonzero(sk & (np.arange(lab.shape[0])[:, None] < 400) & (np.arange(lab.shape[0])[:, None] > 250))
    dots = []
    if len(ys):
        band = (int(max(xs.min(), 640)), int(max(ys.min(), 250)), int(min(xs.max() + 1, 960)), int(min(ys.max() + 1, 400)))
        fr = qgate.freckles(rgb, band=band)
        # no dots in the lid creases or on the brows: drop any within 4 px of an eye or brow label
        near_eye = ndi.binary_dilation(np.isin(lab, [ID['white'], ID['iris'], ID['liner'], ID['brow']]), iterations=4)
        dots = [d for d in fr['dots'] if not near_eye[int(round(d['y'])), int(round(d['x']))]]
    fm = np.zeros(lab.shape, bool)
    bgY = cv2.medianBlur(np.clip(Y, 0, 255).astype(np.uint8), 11).astype(float)
    for d in dots:
        x, y = int(round(d['x'])), int(round(d['y']))
        r = 3
        win = (slice(y - r, y + r + 1), slice(x - r, x + r + 1))
        loc = (bgY[win] - Y[win]) >= 10
        fm[win] |= loc
    fm &= (lab == ID['skin'])
    lab[fm] = ID['freckle']
    # blush: chroma excess (Lab a*) over the face skin baseline, freckles removed, smoothed
    from f17lib import rgb2lab
    x0, y0, x1, y1 = HEAD_BOX
    sub = rgb[y0:y1, x0:x1]
    L_ = rgb2lab(sub)
    a_ = L_[..., 1]
    skin_sub = (lab[y0:y1, x0:x1] == ID['skin'])
    blush = np.zeros(lab.shape)
    if skin_sub.sum() > 100:
        base = np.percentile(a_[skin_sub], 20)
        top = np.percentile(a_[skin_sub], 99)
        a_f = a_.copy()
        a_f[~skin_sub] = base
        a_f = cv2.medianBlur(a_f.astype(np.float32), 5)
        a_f = cv2.GaussianBlur(a_f, (0, 0), 2.0)
        b = np.clip((a_f - base) / max(top - base, 1e-6), 0, 1) * skin_sub
        blush[y0:y1, x0:x1] = b
    return lab, dots, blush


def landmarks_extra(lab, rgb, feats, kind):
    H, W = lab.shape
    fg = (lab != ID['bg']) & (lab != ID['keep'])
    out = {}
    # crown: top of the head silhouette at the axis, ignoring the ahoge (thin): first row where the
    # non-background run across x 790..810 is full
    for y in range(0, 300):
        if fg[y, 785:816].mean() > 0.95:
            out['crown_y'] = y
            break
    # hair silhouette half-widths (outer ink) every 10 rows
    hw = {}
    for y in range(100, 440, 10):
        row = np.nonzero(fg[y, 560:1042])[0]
        if len(row):
            hw[y] = (float(AXIS_X - (row.min() + 560)), float(row.max() + 560 - AXIS_X))
    out['hair_halfwidth'] = hw
    # face skin half-widths (skin + freckle + nose + mouth incl. ink inside the face)
    face = np.isin(lab, [ID['skin'], ID['freckle'], ID['nose'], ID['mouth'], ID['white'], ID['iris'],
                         ID['liner'], ID['brow']])
    fw = {}
    for y in range(240, 440, 5):
        row = np.nonzero(face[y, 640:960])[0]
        if len(row) > 3:
            fw[y] = (float(AXIS_X - (row.min() + 640)), float(row.max() + 640 - AXIS_X))
    out['face_halfwidth'] = fw
    # chin: lowest face-skin pixel within 25 px of the axis above the shadow
    sk = (lab == ID['skin']) | (lab == ID['freckle'])
    col = sk[300:440, 775:826]
    ys, xs = np.nonzero(col)
    if len(ys):
        # the face skin ends at the jaw; the neck skin below the shadow is a separate run: take the bottom of
        # the run connected to the face centre
        faceC = largest_cc(sk & (np.arange(H)[:, None] < 445), 1)[0]
        yy, xx = np.nonzero(faceC[:, 775:826])
        if len(yy):
            yb = yy.max()
            out['chin'] = (float(xx[yy == yb].mean() + 775), float(yb))
    if kind == 'clothed':
        vz = lab == ID['visor']
        if vz.any():
            vy, vx = np.nonzero(largest_cc(vz, 1)[0])
            colc = vy[np.abs(vx - AXIS_X) < 3]
            out['visor'] = dict(x0=int(vx.min()), x1=int(vx.max()), y0=int(vy.min()), y1=int(vy.max()),
                                top_axis=int(colc.min()) if len(colc) else None,
                                bot_axis=int(colc.max()) if len(colc) else None,
                                width=int(vx.max() - vx.min() + 1), area=int(vz.sum()))
    return out


def vis(rgb, lab, path, sc=2, box=HEAD_BOX):
    x0, y0, x1, y1 = box
    sub = rgb[y0:y1, x0:x1]
    L = lab[y0:y1, x0:x1]
    col = COLORS[L].astype(float)
    over = sub * 0.45 + col * 0.55
    edge = (L != np.roll(L, 1, 0)) | (L != np.roll(L, 1, 1))
    over[edge] = over[edge] * 0.4
    im = Image.fromarray(np.clip(over, 0, 255).astype(np.uint8)).resize(((x1 - x0) * sc, (y1 - y0) * sc), Image.NEAREST)
    # legend
    leg = Image.new('RGB', (im.width, 40), 'white')
    d = ImageDraw.Draw(leg)
    try:
        f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 12)
    except Exception:
        f = ImageFont.load_default()
    x = 4
    for i, n in enumerate(LEGEND[1:], 1):
        d.rectangle([x, 4 + (i > 7) * 18, x + 12, 16 + (i > 7) * 18], fill=tuple(int(v) for v in COLORS[i]), outline='black')
        d.text((x + 15, 3 + (i > 7) * 18), n, fill='black', font=f)
        x = x + 75 if i != 7 else 4
    S = Image.new('RGB', (im.width, im.height + 40), 'white')
    S.paste(leg, (0, 0))
    S.paste(im, (0, 40))
    S.save(path)
    flat = Image.fromarray(COLORS[L]).resize(((x1 - x0) * sc, (y1 - y0) * sc), Image.NEAREST)
    flat.save(path.replace('_vis.png', '_vis_classes.png'))


def run(img_path, out, kind, lines=True, sc=2):
    rgb = load_rgb(img_path)
    region = head_region(rgb, rgb.shape)
    lab, c, F, Y, hsv_ = classify(rgb, region, kind)
    lab = shadows_and_rest(lab, c, Y)
    eyes = find_eyes(rgb, lab, hsv_)
    feats = segment_features(rgb, lab, c, Y, hsv_, eyes)
    lab, dots, blush = freckles_and_blush(rgb, lab, Y)
    extra = landmarks_extra(lab, rgb, feats, kind)
    feats.update(extra)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    Image.fromarray(lab).save(out + '_labels.png')
    save_gray16(out + '_blush.png', blush)
    save_gray16(out + '_inkcov.png', c * region)
    for n in ('hair', 'skin', 'visor', 'white', 'iris', 'liner', 'brow', 'mouth', 'nose', 'ink', 'shadow', 'rim',
              'freckle'):
        save_mask(out + '_mask_%s.png' % n, lab == ID[n])
    jdump(out + '_freckles.json', dots)
    counts = {n: int((lab == i).sum()) for i, n in enumerate(LEGEND)}
    feats_out = dict(image=os.path.abspath(img_path), kind=kind, legend=LEGEND, counts=counts,
                     blush=dict(mean_over_skin=float(blush[lab == ID['skin']].mean()) if counts['skin'] else 0,
                                area_gt_03=int((blush > 0.3).sum())),
                     freckle_count=len(dots), **feats)
    jdump(out + '_features.json', feats_out)
    vis(rgb, lab, out + '_vis.png', sc)
    if lines:
        from vectorize import vectorize, debug_png
        inkish = np.isin(lab, [ID['ink'], ID['liner'], ID['brow'], ID['mouth'], ID['nose'], ID['shadow']])
        res, _, _, _ = vectorize(rgb, HEAD_BOX, mask=ndi.binary_dilation(inkish, iterations=2) & region,
                                 thr_lo=0.12, min_depth=22)
        for ln in res['lines']:
            P = np.rint(np.asarray(ln['pts'])).astype(int)
            ll = lab[np.clip(P[:, 1], 0, lab.shape[0] - 1), np.clip(P[:, 0], 0, lab.shape[1] - 1)]
            ll = ll[np.isin(ll, [ID['ink'], ID['liner'], ID['brow'], ID['mouth'], ID['nose'], ID['shadow']])]
            ln['region'] = LEGEND[int(np.bincount(ll).argmax())] if len(ll) else 'ink'
        res['image'] = os.path.abspath(img_path)
        jdump(out + '_lines.json', res)
        debug_png(rgb, res, HEAD_BOX, out + '_centrelines.png', sc=3)
    return lab, feats_out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('image')
    ap.add_argument('--out', required=True)
    ap.add_argument('--kind', default=None)
    ap.add_argument('--no-lines', action='store_true')
    ap.add_argument('--vis-scale', type=int, default=2)
    a = ap.parse_args()
    kind = a.kind or ('bare' if 'bare' in os.path.basename(a.image) else 'clothed')
    lab, f = run(a.image, a.out, kind, not a.no_lines, a.vis_scale)
    print('labels:', {k: v for k, v in f['counts'].items() if v})
    for k in ('eye_L', 'eye_R'):
        if k in f:
            e = f[k]
            print(k, 'iris', tuple(round(v, 1) for v in e['iris_c']), 'w %.0f h %.0f' % (e['iris_w'], e['iris_h']),
                  'out', e['opening_out'], 'in', e['opening_in'], 'wing', e['wing'],
                  'brow', e.get('brow_in'), e.get('brow_out'), 'thick %.1f' % e.get('brow_thick_med', 0))
    for k in ('mouth', 'nose', 'chin', 'crown_y', 'visor', 'iod'):
        if k in f:
            print(k, f[k])
    print('freckles', f['freckle_count'])


if __name__ == '__main__':
    main()
