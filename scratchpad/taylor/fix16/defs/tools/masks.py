#!/usr/bin/env python3
"""masks.py - skin / body / protect masks for the definition-line work.

Usage:
  python masks.py --all                      # all 8 v14 bases -> masks/
  python masks.py --base BASE.png [--view front] [--out-dir DIR] [--overlay]

Writes, per base (<view>_<kind>_...png, white = True):
  skin      skin pixels (tan + pale); interior lines/freckles inside skin are
            included; outline, rim band, hair, clothes, background excluded.
            Use it to clip shading.
  body      skin + the outline zone and rim band next to skin. Use it to clip
            lines that end in the outline (ink never lightens the outline:
            defline's darken guard).
  tan       tanned part of the skin (the rest of skin is pale).
  protect_head   head + neck (front: fix16/front/measure/allowed_mask.png;
                 other views: rows above the neck base, NECK_BASE_Y).
  protect_chest  front only: fix16/chest/mask_v16chest.png if it exists,
                 else the measured box FRONT_CHEST_BOX (x0,y0,x1,y1) =
                 (625, 505, 976, 658).
  protect_all    union of the protect masks.
  overlay   (with --overlay) a 1/2-size check image.
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deflib as dl  # noqa: E402


def make(base, view=None, kind=None, out_dir=dl.MASKDIR, overlay=False, quiet=False):
    rgb = dl.load_rgb(base)
    gv, gk = dl.guess_view_kind(base)
    view = view or gv
    kind = kind or gk or 'img'
    fm = dl.figure_masks(rgb)
    pm = dl.protect_masks(rgb.shape, view)
    os.makedirs(out_dir, exist_ok=True)
    tag = f'{view}_{kind}'
    paths = {}
    for k in ('skin', 'body', 'tan'):
        p = os.path.join(out_dir, f'{tag}_{k}.png')
        dl.save_mask(p, fm[k])
        paths[k] = p
    allp = np.zeros(rgb.shape[:2], bool)
    for k, m in pm.items():
        p = os.path.join(out_dir, f'{tag}_protect_{k}.png')
        dl.save_mask(p, m)
        paths['protect_' + k] = p
        allp |= m
    p = os.path.join(out_dir, f'{tag}_protect_all.png')
    dl.save_mask(p, allp)
    paths['protect_all'] = p
    if overlay:
        v = rgb.astype(np.float32) * 0.45
        col = np.zeros_like(v)
        col[fm['skin'] & fm['tan']] = (255, 140, 60)
        col[fm['skin'] & ~fm['tan']] = (255, 230, 120)
        col[fm['body'] & ~fm['skin']] = (60, 200, 255)
        col[allp] = (255, 0, 255)
        sel = col.sum(-1) > 0
        v[sel] = v[sel] + col[sel] * 0.55
        im = Image.fromarray(np.clip(v, 0, 255).astype(np.uint8))
        im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
        p = os.path.join(out_dir, f'{tag}_overlay.png')
        im.save(p)
        paths['overlay'] = p
    if not quiet:
        print(f'{tag}: skin {int(fm["skin"].sum())} px, tan {int(fm["tan"].sum())} px, '
              f'protect {int(allp.sum())} px -> {out_dir}')
    return paths


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--base')
    ap.add_argument('--view', choices=dl.VIEWS)
    ap.add_argument('--kind')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--out-dir', default=dl.MASKDIR)
    ap.add_argument('--overlay', action='store_true')
    a = ap.parse_args()
    if a.all:
        for v in dl.VIEWS:
            for k in dl.KINDS:
                make(dl.base_path(v, k), v, k, a.out_dir, a.overlay)
    elif a.base:
        make(a.base, a.view, a.kind, a.out_dir, a.overlay)
    else:
        ap.error('--base or --all')


if __name__ == '__main__':
    main()
