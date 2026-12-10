#!/usr/bin/env python3
"""his_refs.py: reference pictures of his layered body for tests/unit/body/layers.browser.mjs.

For each state in --states (JSON: [{"name": ..., "parts": [...]}], the parts js/appearance.js drawState lists, in
order), the parts are unpacked from rig.json's atlases (tools/atlas.py) and composed over the background as the
compose pass does it on the GPU: each step premultiplied and rounded to 8 bits (dst = round(src * a + dst * (1 - a))).
Writes OUT/ref_<name>.png (RGB) for each state.

usage: python3 his_refs.py --rig rig/rig.json --states states.json --out DIR
"""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import atlas  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--rig', required=True)
    ap.add_argument('--states', required=True)
    ap.add_argument('--out', required=True)
    o = ap.parse_args()
    rig = json.load(open(o.rig))
    L = rig['layers']
    root = os.path.dirname(os.path.abspath(o.rig))
    atl = [np.asarray(Image.open(os.path.join(root, a['file'])).convert('RGBA'), dtype=np.uint8) for a in L['atlases']]
    W, H = L['frame']
    cache = {}

    def part(n):
        if n not in cache:
            cache[n] = atlas.unpack_part(L['parts'][n], atl, L['frame'], L.get('tile', atlas.TILE)).astype(np.float64)
        return cache[n]

    os.makedirs(o.out, exist_ok=True)
    for st in json.load(open(o.states)):
        g = np.zeros((H, W, 3)) + np.round(np.asarray(L.get('bg', [201, 201, 203]), np.float64))
        for n in st['parts']:
            if L['parts'].get(n, {}).get('slot'):
                continue
            p = part(n)
            a = p[..., 3:4] / 255.0
            g = np.round(p[..., :3] * a + g * (1 - a))
        Image.fromarray(np.clip(g, 0, 255).astype(np.uint8), 'RGB').save(os.path.join(o.out, 'ref_%s.png' % st['name']))
    print('ok')


if __name__ == '__main__':
    main()
