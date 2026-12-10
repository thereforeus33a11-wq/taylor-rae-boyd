#!/usr/bin/env python3
"""apply_layer.py - composite a definition layer onto a (merged) base.

Usage:
  python apply_layer.py --base MERGED.png --layer PREFIX_layer.png --out OUT.png
                        [--v14 V14.png] [--clip-skin] [--protect MASK.png ...]

The layer is PIL-alpha-composited over the base (pixels with alpha 0 stay
byte-identical). Options:
  --v14 V14.png   report how many layer pixels sit where MERGED differs from v14
                  (there the layer's colours were computed on v14 and may be
                  stale: re-render from the strokes JSON instead, see below).
  --clip-skin     drop layer pixels outside the skin mask of MERGED (DECISIONS P6:
                  the definition layer is clipped to the new skin mask, inside the
                  outline).
  --protect M     drop layer pixels inside M (repeatable).

Preferred for v15 (the strokes JSON is the source of truth, base-independent):
  python defline.py --base MERGED.png --strokes STROKES.json --out PREFIX_v15
which re-renders every stroke and shade on the merged pixels, clipped to the
merged image's own skin mask.
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deflib as dl  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--base', required=True)
    ap.add_argument('--layer', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--v14')
    ap.add_argument('--clip-skin', action='store_true')
    ap.add_argument('--protect', action='append', default=[])
    a = ap.parse_args()
    base = dl.load_rgb(a.base)
    layer = np.array(Image.open(a.layer).convert('RGBA'))
    if layer.shape[:2] != base.shape[:2]:
        sys.exit(f'layer {layer.shape[:2]} != base {base.shape[:2]}')
    on0 = int((layer[..., 3] > 0).sum())
    if a.clip_skin:
        skin = dl.figure_masks(base)['skin']
        layer[~skin] = 0
    for p in a.protect:
        layer[dl.load_mask(p, base.shape)] = 0
    if a.v14:
        v14 = dl.load_rgb(a.v14)
        stale = int(((layer[..., 3] > 0) & np.any(v14 != base, axis=-1)).sum())
        print(f'layer pixels where the base differs from v14 (possibly stale): {stale}')
    comp = dl.composite_layer(base, layer)
    Image.fromarray(comp).save(a.out)
    on1 = int((layer[..., 3] > 0).sum())
    print(f'apply_layer: layer px {on0} -> {on1} after clipping; wrote {a.out}')


if __name__ == '__main__':
    main()
