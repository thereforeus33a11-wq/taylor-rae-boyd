#!/usr/bin/env python3
"""freckles.py - re-place v14's own crisp freckle dots onto a new face (no resampling of any dot).

Two steps:

  python freckles.py extract --img V14.png [--labels V14_labels.png] --out BANK
      Finds v14's dots (qgate's detector over the whole face skin) and stores each one as a SPRITE: its exact
      pixel window (dot pixels + 1 px), the local skin colour under it (median 11 of the skin with dots removed)
      and the per-pixel ratio dot / skin. Writes BANK.npz (sprites) and BANK.json (list: id, x, y, area,
      contrast, side L / R / nose, window).

  python freckles.py place --base IMG --labels LABELS --bank BANK --out PREFIX
                           (--layout v14map --reg REG.json | --layout targets --targets DOTS.json)
                           [--clear-old] [--contrast 1.0] [--tint 0] [--min-gap 1] [--max-area 60]
                           [--seed 1] [--protect MASK.png] [--nudge 2] [--flat-tol 7] [--max-elong 3.0]
      Clears the base's own (soft) dots with --clear-old (each dot's pixels are refilled with the local skin
      median computed without dots), then pastes v14 sprites at WHOLE-PIXEL positions:
        new pixel = local skin of the base x sprite ratio   (so a dot keeps its exact shape and relative darkness
                                                              on the new skin colour; nothing is resampled)
      --layout v14map  every v14 dot goes to its position mapped by the band transform in REG.json (register.py:
                       'freckle_L', 'freckle_R', 'freckle_nose'), rounded to the nearest pixel,
      --layout targets positions from a JSON list of {x, y[, area]} (e.g. the v15 dots from regionmap, which is
                       v15's design layout); each target takes a different v14 sprite, chosen by the closest area
                       (no sprite is used twice while unused ones remain; the pattern is never mirrored).
      --contrast k     ratio' = 1 - k (1 - ratio): k < 1 gives lighter dots (DECISIONS V4), k = 1 is v14 exact.
      --tint t         0..1: moves the dot's hue toward reddish-brown (originals 682ff3a1) by t, at the same luma.
      A dot is skipped (and logged) when any of its pixels would land off the skin (hair, ink, eye, nose, mouth,
      within 1 px), within --min-gap px of a dot already placed, or on non-flat skin (luma std > --flat-tol: a
      shading step or edge); a blocked dot first tries whole-pixel offsets up to --nudge px. Sprites of area >= 6
      with elongation > --max-elong (streaks, e.g. v14's cheek-edge marks) are not used.
      Outputs: PREFIX_result.png, PREFIX_placed.json (per dot: sprite id, target, placed or the skip reason),
               PREFIX_change.png, PREFIX_ba4x.png (cheek band: base / result / v14).
"""
import argparse
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f17lib import V14, jdump, jload, load_mask, load_rgb, luma, save_mask, save_rgb
from regionmap import ID

SKINLIKE = (ID['skin'], ID['freckle'])


def skin_median(rgb, skin, dots, k=11):
    """Local skin colour with dots removed: dots and non-skin are filled from the nearest skin pixel first."""
    src = skin & ~dots
    _, (iy, ix) = ndi.distance_transform_edt(~src, return_indices=True)
    filled = rgb[iy, ix]
    u8 = np.clip(np.rint(filled), 0, 255).astype(np.uint8)
    med = np.stack([cv2.medianBlur(np.ascontiguousarray(u8[..., c]), k) for c in range(3)], -1).astype(np.float64)
    return med


def detect(rgb, lab=None):
    import qgate
    if lab is not None:
        sk = np.isin(lab, SKINLIKE)
        ys, xs = np.nonzero(sk & (np.arange(lab.shape[0])[:, None] > 250) & (np.arange(lab.shape[0])[:, None] < 400))
        band = (int(max(xs.min(), 640)), int(max(ys.min(), 250)), int(min(xs.max() + 1, 960)), int(min(ys.max() + 1, 400)))
    else:
        band = qgate.CHEEK_BAND
    fr = qgate.freckles(rgb, band=band)
    return fr['dots'], band


def extract(img, labels, out):
    rgb = load_rgb(img)
    lab = np.asarray(Image.open(labels)) if labels else None
    dots, band = detect(rgb, lab)
    Y = luma(rgb)
    u8 = np.clip(rgb, 0, 255).astype(np.uint8)
    bgY = cv2.medianBlur(np.clip(Y, 0, 255).astype(np.uint8), 11).astype(float)
    dotmask = np.zeros(Y.shape, bool)
    pix = []
    for d in dots:
        x, y = int(round(d['x'])), int(round(d['y']))
        r = 4
        win = (slice(y - r, y + r + 1), slice(x - r, x + r + 1))
        m = (bgY[win] - Y[win]) >= 8
        # keep the connected part touching the centre
        ml, _ = ndi.label(m, np.ones((3, 3)))
        cid = ml[r, r] if ml[r, r] else (np.bincount(ml[ml > 0]).argmax() if (ml > 0).any() else 0)
        m = ml == cid if cid else np.zeros_like(m)
        dotmask[win] |= m
        pix.append((x, y, m))
    skin = np.isin(lab, SKINLIKE) if lab is not None else np.ones(Y.shape, bool)
    skin |= dotmask
    med = skin_median(rgb, skin, ndi.binary_dilation(dotmask, iterations=1))
    sprites = []
    meta = []
    R = 4
    for k, ((x, y, m), d) in enumerate(zip(pix, dots)):
        if m.sum() == 0:
            continue
        win = (slice(y - R, y + R + 1), slice(x - R, x + R + 1))
        mm = ndi.binary_dilation(m, iterations=1) & (np.abs(rgb[win] - med[win]).max(-1) > 3)
        mm |= m
        ratio = np.clip(rgb[win] / np.maximum(med[win], 1), 0, 1.2)
        sprites.append(np.concatenate([ratio, mm[..., None].astype(float)], -1))
        side = 'nose' if abs(x - 800) < 14 else ('L' if x < 800 else 'R')
        yy, xx = np.nonzero(m)
        if len(xx) >= 2:
            ev = np.linalg.eigvalsh(np.cov(np.stack([xx, yy]).astype(float)) + np.eye(2) * 1 / 12.0)
            elong = float(np.sqrt(ev[1] / max(ev[0], 1e-6)))
        else:
            elong = 1.0
        meta.append(dict(id=len(meta), x=x, y=y, area=int(m.sum()), elong=round(elong, 2), contrast=float(d['contrast']),
                         peak=float(d['peak']), side=side, mean_rgb=[float(v) for v in rgb[win][m].mean(0)],
                         skin_rgb=[float(v) for v in med[y, x]]))
    np.savez_compressed(out + '.npz', sprites=np.array(sprites), R=R)
    jdump(out + '.json', dict(image=os.path.abspath(img), band=band, dots=meta))
    print('bank: %d sprites (band %s); sides: %s' % (len(meta), band,
          {s: sum(1 for m in meta if m['side'] == s) for s in ('L', 'R', 'nose')}))


def apply_affine(A, x, y):
    A = np.asarray(A, float)
    return A[0, 0] * x + A[0, 1] * y + A[0, 2], A[1, 0] * x + A[1, 1] * y + A[1, 2]


def tint_reddish(px, base, t):
    """Move the dot colour toward the originals' reddish-brown dot colour at the same luma, weighted per pixel by
    how dark the pixel is against the skin (the soft 1 px rim of a dot is barely tinted, so no orange halo)."""
    if t <= 0:
        return px
    target = np.array([185.0, 104.0, 80.0])          # mean dot colour on 682ff3a1 (GAP.md: hue 14, sat 0.57)
    Yp = luma(px)[..., None]
    Yb = luma(base)[..., None]
    tgt = target / luma(target) * Yp
    w = t * np.clip((Yb - Yp) / 25.0, 0, 1)
    return px * (1 - w) + tgt * w


def place(a):
    base = load_rgb(a.base)
    lab = np.asarray(Image.open(a.labels))
    bank = np.load(a.bank + '.npz')
    sprites = bank['sprites']
    R = int(bank['R'])
    meta = jload(a.bank + '.json')['dots']
    H, W = lab.shape
    skin = np.isin(lab, SKINLIKE)
    old = lab == ID['freckle']
    prot = load_mask(a.protect, base.shape) if a.protect else np.zeros((H, W), bool)
    med = skin_median(base, skin, ndi.binary_dilation(old, iterations=1))
    out = base.copy()
    if a.clear_old:
        cl = ndi.binary_dilation(old, iterations=1) & skin & ~prot
        out[cl] = med[cl]
    allowed = ndi.binary_erosion(skin, iterations=1) & ~prot
    targets = []
    if a.layout == 'v14map':
        reg = jload(a.reg)
        reg = reg.get('features', reg)
        for m in meta:
            key = {'L': 'freckle_L', 'R': 'freckle_R', 'nose': 'freckle_nose'}[m['side']]
            if key not in reg:
                key = 'freckle_band'
            A = reg[key]['A']
            tx, ty = apply_affine(A, m['x'], m['y'])
            targets.append(dict(x=tx, y=ty, sprite=m['id']))
    else:
        T = jload(a.targets)
        T = T['dots'] if isinstance(T, dict) else T
        avail = list(range(len(meta)))
        rng = np.random.default_rng(a.seed)
        for t in T:
            want = t.get('area', None)
            cand = [i for i in avail if meta[i]['area'] <= a.max_area]
            if not cand:
                cand = [i for i in range(len(meta)) if meta[i]['area'] <= a.max_area]
            if want is not None:
                dd = np.array([abs(meta[i]['area'] - want) for i in cand], float) + rng.uniform(0, 0.5, len(cand))
                pick = cand[int(np.argmin(dd))]
            else:
                pick = cand[int(rng.integers(len(cand)))]
            if pick in avail:
                avail.remove(pick)
            targets.append(dict(x=t['x'], y=t['y'], sprite=pick))
    placed = np.zeros((H, W), bool)
    log = []
    outY = luma(out)
    rr_ = a.nudge
    offsets = sorted([(dx, dy) for dx in range(-rr_, rr_ + 1) for dy in range(-rr_, rr_ + 1) if dx * dx + dy * dy <= rr_ * rr_],
                     key=lambda o: (o[0] ** 2 + o[1] ** 2, o))
    for t in targets:
        sp = sprites[t['sprite']]
        ratio, m = sp[..., :3], sp[..., 3] > 0.5
        if meta[t['sprite']]['area'] > a.max_area:
            log.append(dict(t, placed=False, why='area > max'))
            continue
        if meta[t['sprite']].get('elong', 1.0) > a.max_elong and meta[t['sprite']]['area'] >= 6:
            log.append(dict(t, placed=False, why='sprite elongated (a streak, not a dot)'))
            continue
        x0r, y0r = int(round(t['x'])), int(round(t['y']))
        why = None
        for dx, dy in offsets:
            x, y = x0r + dx, y0r + dy
            if not (R <= x < W - R and R <= y < H - R):
                why = 'off image'
                continue
            win = (slice(y - R, y + R + 1), slice(x - R, x + R + 1))
            if not allowed[win][m].all():
                why = 'off skin / near a feature'
                continue
            gap = ndi.binary_dilation(placed[win], iterations=a.min_gap) if a.min_gap > 0 else placed[win]
            if (gap & m).any():
                why = 'touches a placed dot'
                continue
            sk = skin[win] & ~placed[win]
            if sk.sum() >= 10 and outY[win][sk].std() > a.flat_tol:
                why = 'skin under the dot not flat (edge / shading step)'
                continue
            why = None
            break
        if why is not None:
            log.append(dict(t, placed=False, why=why))
            continue
        rr = 1 - a.contrast * (1 - ratio)
        newpx = med[win] * rr
        newpx = tint_reddish(newpx, med[win], a.tint)
        o = out[win]
        o[m] = newpx[m]
        out[win] = o
        placed[win] |= m
        log.append(dict(t, placed=True, at=[x, y], nudged=[x - x0r, y - y0r]))
    save_rgb(a.out + '_result.png', out)
    ch = np.abs(np.rint(out) - base).max(-1) > 0
    save_mask(a.out + '_change.png', ch)
    jdump(a.out + '_placed.json', dict(n_targets=len(targets), n_placed=int(sum(l['placed'] for l in log)), dots=log))
    x0, y0, x1, y1 = a.sheet_box
    ref = load_rgb(V14['clothed'])
    tiles = [base, np.rint(out), ref]
    ims = [Image.fromarray(np.clip(t[y0:y1, x0:x1], 0, 255).astype(np.uint8)).resize(((x1 - x0) * 4, (y1 - y0) * 4), Image.NEAREST)
           for t in tiles]
    S = Image.new('RGB', (ims[0].width, sum(i.height for i in ims) + 16), 'white')
    yy = 0
    for i in ims:
        S.paste(i, (0, yy))
        yy += i.height + 8
    S.save(a.out + '_ba4x.png')
    print('placed %d of %d dots; skipped: %s' % (sum(l['placed'] for l in log), len(log),
          {w: sum(1 for l in log if not l['placed'] and l['why'] == w) for w in set(l.get('why') for l in log if not l['placed'])}))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    e = sub.add_parser('extract')
    e.add_argument('--img', default=V14['clothed'])
    e.add_argument('--labels', default=None)
    e.add_argument('--out', required=True)
    p = sub.add_parser('place')
    p.add_argument('--base', required=True)
    p.add_argument('--labels', required=True)
    p.add_argument('--bank', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--layout', choices=['v14map', 'targets'], default='v14map')
    p.add_argument('--reg', default=None)
    p.add_argument('--targets', default=None)
    p.add_argument('--clear-old', action='store_true')
    p.add_argument('--contrast', type=float, default=1.0)
    p.add_argument('--tint', type=float, default=0.0)
    p.add_argument('--min-gap', type=int, default=1)
    p.add_argument('--max-area', type=int, default=60)
    p.add_argument('--seed', type=int, default=1)
    p.add_argument('--protect', default=None)
    p.add_argument('--nudge', type=int, default=2, help='try whole-pixel offsets up to this radius when blocked')
    p.add_argument('--flat-tol', type=float, default=7.0, help='max luma std of the skin under a dot window')
    p.add_argument('--max-elong', type=float, default=3.0, help='skip sprites (area >= 6) more elongated than this')
    p.add_argument('--sheet-box', nargs=4, type=int, default=[700, 276, 905, 350])
    a = ap.parse_args()
    if a.cmd == 'extract':
        extract(a.img, a.labels, a.out)
    else:
        place(a)


if __name__ == '__main__':
    main()
