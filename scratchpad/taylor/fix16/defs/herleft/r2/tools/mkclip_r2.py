"""Clip masks for herleft fix round 2 (shade and line items), both kinds.

shade_<kind>.png = (skin  |  AA ring)  minus rim  minus rim blends  minus hand  minus light-layer footprint
                   minus speck exclusions, small components dropped
  skin        deflib.figure_masks(base)['skin'] (what defline uses for clip 'skin')
  AA ring     pixels up to 2 px (geodesic, 8-neighbour steps) outside the skin mask whose colour is a darker
              copy of the local skin colour (angle to the local skin RGB < 6 deg, < 10 deg if luma < 60; luma
              >= 40 so the outline's black core itself is never touched): the
              anti-aliased skin/black-outline pixels that figure_masks drops with its 2 px outline dilation.
              Multiplying them is exact (m*(a*black + (1-a)*skin) ~ a*black + (1-a)*m*skin), so a shade now
              meets a black outline (the shorts' leg opening in clothed) with no unshaded light strip.
              (review r1: clothed hip_side_form stopped 1-3 px short of the shorts outline)
  rim         rim-coloured pixels (R-B < 35 and mean > 140) dilated by 1 px (as round 1)
  rim blends  pixels whose blue/red ratio is > 0.08 above the local skin's and luma > 60: the blue-grey
              rim band's anti-aliased transition pixels, which the round-1 test missed (review r1 nit:
              the fold shadow darkened 7 rim AA pixels under the notch)
  hand        clip/hand_both_dil4.png (round 1), closed with a 9 px disc (smooth lower boundary)
  light       --light-mask (the light layer's footprint dilated 1 px), so the dark and light layers are disjoint
  specks      --exclude masks (pass-2 speck exclusions), and clip components < 40 px are dropped
line_<kind>.png  = skin minus hand minus light footprint (as round 1 plus the light footprint)

Clothed: on every pixel where the two v14 bases are byte-identical the clothed clip takes the bare clip's value,
so the two composites are identical there (review r1 nit: 3 px at (758-759,1116-1117) differed).
Usage: python3 mkclip_r2.py OUTDIR [--light-mask M.png] [--exclude M.png ...] [--view herleft|herright]
       [--hand MASK.png] [--bare BARE.png --clothed CLOTHED.png]
"""
import argparse, sys, os, json
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as dl

T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H = T + '/fix16/defs/herleft'


def local_mean(img, m, k=9):
    w = cv2.boxFilter(m.astype(np.float32), -1, (k, k), normalize=False)
    out = np.zeros(img.shape, np.float32)
    for c in range(3):
        out[..., c] = cv2.boxFilter((img[..., c] * m).astype(np.float32), -1, (k, k), normalize=False)
    return out / np.maximum(w, 1e-6)[..., None], w


def clips_for(base, hand, light, excl):
    fm = dl.figure_masks(base)
    skin = fm['skin']
    b = base.astype(np.float32)
    R, G, B = b[..., 0], b[..., 1], b[..., 2]
    L = 0.299 * R + 0.587 * G + 0.114 * B
    rim = ((R - B) < 35) & (b.mean(-1) > 140)
    rimd = cv2.dilate(rim.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    # local skin colour from skin pixels away from the edge (eroded 1 px), widened until defined
    core = cv2.erode(skin.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    ls, w = local_mean(b, core, 9)
    ls2, w2 = local_mean(b, core, 21)
    ls = np.where((w > 3)[..., None], ls, ls2)
    br_pix = B / np.maximum(R, 1)
    br_skin = ls[..., 2] / np.maximum(ls[..., 0], 1)
    blend = ((br_pix - br_skin) > 0.08) & (L > 60)
    dot = (b * ls).sum(-1) / np.maximum(np.linalg.norm(b, axis=-1) * np.linalg.norm(ls, axis=-1), 1e-6)
    ang = np.degrees(np.arccos(np.clip(dot, -1, 1)))
    cand = ((ang < 6.0) | ((L < 60) & (ang < 10.0))) & (L >= 40) & ~fm['bg'] & ~rimd & ~blend & ~hand & (w2 > 3)
    ring = skin.copy()
    for _ in range(2):
        ring = (cv2.dilate(ring.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & (cand | skin)
    ring &= ~skin
    shade = (skin | ring) & ~rimd & ~blend & ~hand & ~light & ~excl
    lab, n = ndi.label(shade, structure=np.ones((3, 3)))
    if n:
        sz = ndi.sum(np.ones_like(L), lab, np.arange(1, n + 1))
        shade &= np.concatenate([[False], sz >= 40])[lab]
    line = skin & ~hand & ~light & ~excl
    return dict(shade=shade, line=line, ring=ring, blend=blend & skin, skin=skin)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('outdir')
    ap.add_argument('--light-mask', default=None)
    ap.add_argument('--exclude', action='append', default=[])
    ap.add_argument('--view', default='herleft')
    ap.add_argument('--hand', default=H + '/clip/hand_both_dil4.png')
    ap.add_argument('--bare', default=None)
    ap.add_argument('--clothed', default=None)
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    bp = a.bare or f'{T}/fix14/{a.view}/bare_v14.png'
    cp = a.clothed or f'{T}/fix14/{a.view}/clothed_v14.png'
    bases = dict(bare=dl.load_rgb(bp), clothed=dl.load_rgb(cp))
    shp = bases['bare'].shape
    hand = dl.load_mask(a.hand, shp)
    # smooth the hand mask's lower boundary (closing fills 1-2 px jogs between the fingertip outlines that
    # left a 2 px skin pocket at (921-922,1284), review r1 speck nit)
    hand = cv2.morphologyEx(hand.astype(np.uint8), cv2.MORPH_CLOSE,
                            cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))) > 0
    light = np.zeros(shp[:2], bool)
    if a.light_mask:
        light = cv2.dilate(dl.load_mask(a.light_mask, shp).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    excl = np.zeros(shp[:2], bool)
    for p in a.exclude:
        excl |= dl.load_mask(p, shp)
    res = {k: clips_for(bases[k], hand, light, excl) for k in bases}
    same = np.all(bases['bare'] == bases['clothed'], axis=-1)
    for key in ('shade', 'line'):
        res['clothed'][key] = (res['bare'][key] & same) | (res['clothed'][key] & ~same)
    info = {}
    for k in bases:
        for key in ('shade', 'line'):
            dl.save_mask(f'{a.outdir}/{key}_{k}.png', res[k][key])
        info[k] = {key: int(res[k][key].sum()) for key in ('shade', 'line', 'ring', 'blend', 'skin')}
    info['same_px'] = int(same.sum())
    info['clothed_vs_bare_shade_diff_on_same'] = int(((res['bare']['shade'] != res['clothed']['shade']) & same).sum())
    with open(f'{a.outdir}/clip_info.json', 'w') as f:
        json.dump(info, f, indent=1)
    print(json.dumps(info))


if __name__ == '__main__':
    main()
