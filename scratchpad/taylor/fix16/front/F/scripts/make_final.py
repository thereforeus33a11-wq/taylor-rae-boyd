#!/usr/bin/env python3
"""make_final.py - copy F's result to fix16/front/ and make the review sheets there.
Writes in fix16/front/:
  clothed_v16face.png, bare_v16face.png, qgate_{clothed,bare}.json, straight_{clothed,bare}.json, checks.json
  compare_head_3x_v14_v16face_v15face.png  head at 3x, nearest: v14 | v16face | v15face (clothed row, bare row)
  compare_whole_v14_v16face.png            whole figures at 1/2: v14 | v16face (clothed row, bare row)
  guides_v16face.png                       v16face heads at 3x with the guides (bare | clothed)
"""
import os
import shutil
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *  # noqa
import make_sheets as MS


def stack(rows, gap=16):
    W = max(r.size[0] for r in rows)
    out = Image.new('RGB', (W, sum(r.size[1] for r in rows) + gap * (len(rows) - 1)), 'white')
    y = 0
    for r in rows:
        out.paste(r, (0, y)); y += r.size[1] + gap
    return out


def main():
    for f in ('clothed_v16face.png', 'bare_v16face.png', 'qgate_clothed.json', 'qgate_bare.json',
              'straight_clothed.json', 'straight_bare.json', 'checks.json'):
        shutil.copyfile(os.path.join(BDIR, f), os.path.join(FRONT, f))
    v14 = {'clothed': V14C, 'bare': V14B}
    v15 = {'clothed': V15C, 'bare': V15B}
    mine = {k: os.path.join(FRONT, '%s_v16face.png' % k) for k in v14}
    rows = [MS.row([MS.labelled(MS.head3x(v14[k]), 'v14 (%s)' % k), MS.labelled(MS.head3x(mine[k]), 'v16face (%s)' % k),
                    MS.labelled(MS.head3x(v15[k]), 'v15face (%s)' % k)]) for k in ('clothed', 'bare')]
    stack(rows).save(os.path.join(FRONT, 'compare_head_3x_v14_v16face_v15face.png'))
    rows = []
    for k in ('clothed', 'bare'):
        ims = []
        for name, p in (('v14', v14[k]), ('v16face', mine[k])):
            im = Image.open(p).convert('RGB')
            im = im.resize((im.size[0] // 2, im.size[1] // 2), Image.LANCZOS)
            ims.append(MS.labelled(im, '%s (%s)' % (name, k), 24))
        rows.append(MS.row(ims))
    stack(rows).save(os.path.join(FRONT, 'compare_whole_v14_v16face.png'))
    tmp = []
    for k in ('bare', 'clothed'):
        p = os.path.join(WORK, 'guides_%s.png' % k)
        MS.guides(mine[k], os.path.join(BDIR, 'landmarks_%s.json' % k), p)
        tmp.append(Image.open(p).convert('RGB'))
    MS.row(tmp, 16).save(os.path.join(FRONT, 'guides_v16face.png'))
    print('final files and sheets written to', FRONT)


if __name__ == '__main__':
    main()
