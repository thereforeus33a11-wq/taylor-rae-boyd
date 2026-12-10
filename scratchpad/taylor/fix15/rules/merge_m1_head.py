"""Merge the lead-approved DECISIONS M1 front head into the frozen front v15 inputs (RULES_V15 rev 2, section 1.1).

usage: python3 merge_m1_head.py <m1_clothed.png> <m1_bare.png> [out_dir]
  out_dir defaults to fix15/inputs/front; writes clothed_v14clean_m1.png and bare_v14clean_m1.png there.

The M1 head (fix15/front_face) was built on fix14/front/clothed_v14.png and fix14/front/bare_v14.png. The frozen clothed input
is identical to clothed_v14.png; the frozen bare input is bare_v14.png minus 24 dark shoulder specks (y 445-542). So only the
pixels that M1 itself changed (M1 output != its base) are copied onto the frozen inputs; everything else stays frozen, and no
speck can come back. The script refuses (exit 1) if M1 changed anything outside x 540-1060, y 0-500 (its documented change
region is x 565-1035, y 1-479).
"""
import sys
import numpy as np
from PIL import Image

T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
BASE = dict(clothed=f'{T}/fix14/front/clothed_v14.png', bare=f'{T}/fix14/front/bare_v14.png')
FROZEN = dict(clothed=f'{T}/fix15/inputs/front/clothed_v14clean.png', bare=f'{T}/fix15/inputs/front/bare_v14clean.png')
BOX = (540, 0, 1060, 500)


def ld(p):
    return np.asarray(Image.open(p).convert('RGB'))


def main():
    m1 = dict(clothed=sys.argv[1], bare=sys.argv[2])
    out_dir = sys.argv[3] if len(sys.argv) > 3 else f'{T}/fix15/inputs/front'
    bad = False
    for k in ('clothed', 'bare'):
        new, base, fz = ld(m1[k]), ld(BASE[k]), ld(FROZEN[k])
        if new.shape != fz.shape:
            print(f'{k}: size {new.shape} != frozen {fz.shape}')
            sys.exit(1)
        ch = (new.astype(int) != base.astype(int)).any(2)
        x0, y0, x1, y1 = BOX
        outside = ch.copy()
        outside[y0:y1, x0:x1] = False
        if outside.any():
            ys, xs = np.nonzero(outside)
            print(f'{k}: M1 changed {int(outside.sum())} px outside the head box, bbox x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}: refused')
            bad = True
            continue
        out = fz.copy()
        out[ch] = new[ch]
        ys, xs = np.nonzero(ch)
        p = f'{out_dir}/{k}_v14clean_m1.png'
        Image.fromarray(out).save(p)
        print(f'{k}: copied {int(ch.sum())} M1 px (bbox x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}) -> {p}')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
