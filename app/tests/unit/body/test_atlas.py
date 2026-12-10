#!/usr/bin/env python3
"""tools/atlas.py: parts in, atlases and rig.json "layers" out, every part back byte for byte. Small synthetic parts
(a frame that isn't a multiple of the tile, a soft edge, colour under alpha 0, repeated tiles, a slot), packed into
tiny atlases so several are made. Scratch under LIVE2/testdata.

    python3 -B tests/unit/body/test_atlas.py
"""
import hashlib
import json
import os
import struct
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
LIVE = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(LIVE, 'tools'))
import atlas  # noqa: E402

LIVE2 = os.environ.get('TAYLOR_LIVE2') or '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2'
W, H = 100, 70


def png_chunks(path):
    with open(path, 'rb') as f:
        b = f.read()
    i, out = 8, []
    while i < len(b):
        n = struct.unpack('>I', b[i:i + 4])[0]
        out.append(b[i + 4:i + 8].decode('ascii'))
        i += 12 + n
    return out


class TestAtlas(unittest.TestCase):
    def setUp(self):
        os.makedirs(os.path.join(LIVE2, 'testdata'), exist_ok=True)
        self.dir = tempfile.mkdtemp(prefix='atlas_', dir=os.path.join(LIVE2, 'testdata'))
        self.parts = os.path.join(self.dir, 'parts')
        os.makedirs(self.parts)
        rng = np.random.default_rng(7)
        a = np.zeros((H, W, 4), np.uint8); a[..., :3] = (201, 201, 203); a[..., 3] = 255
        b = np.zeros((H, W, 4), np.uint8)
        yy, xx = np.mgrid[0:H, 0:W]
        r = np.hypot(xx - 61.3, yy - 40.7)
        b[..., 3] = np.clip((18 - r) * 40, 0, 255).astype(np.uint8)
        b[..., :3] = rng.integers(0, 256, (H, W, 3), dtype=np.uint8)      # colour under alpha 0 is junk on purpose
        c = np.zeros((H, W, 4), np.uint8)
        c[0:64, 0:64] = (10, 20, 30, 255)                                  # four identical full tiles
        for n, arr in (('a', a), ('b', b), ('c', c)):
            Image.fromarray(arr, 'RGBA').save(os.path.join(self.parts, n + '.png'))
        self.base = os.path.join(self.dir, 'body.jpg')
        Image.fromarray(a[..., :3]).save(self.base)
        self.spec = {'bg': [201, 201, 203], 'order': ['a', 'd', 'b', 'c'],
                     'parts': {'a': {'z': 0}, 'b': {'z': 2}, 'c': {'z': 3}, 'd': {'z': 1, 'slot': True}},
                     'items': {'x': {'parts': ['c'], 'reveals': ['u']}}, 'under': {'u': {'parts': ['d'], 'status': 'slot'}}}
        self.rig = {'subject': 'test', 'size': [W, H], 'body': 'body.jpg'}

    def tearDown(self):
        # only what this test wrote: its own mkdtemp folder, file by file
        assert os.path.basename(self.dir).startswith('atlas_')
        for root, dirs, files in os.walk(self.dir, topdown=False):
            for n in files:
                os.remove(os.path.join(root, n))
            for n in dirs:
                os.rmdir(os.path.join(root, n))
        os.rmdir(self.dir)

    def test_round_trip_dedupe_and_small_atlases(self):
        out = os.path.join(self.dir, 'out')
        L, stats = atlas.build(self.parts, self.spec, self.rig, self.base, out, tile=32, atlas=64)
        self.rig['layers'] = L
        with open(os.path.join(out, 'rig.json'), 'w') as f:
            json.dump(self.rig, f)
        self.assertEqual(atlas.check(os.path.join(out, 'rig.json'), self.parts), [])
        self.assertLess(stats['unique'], stats['tiles'], 'identical tiles stored once')
        self.assertGreater(stats['atlases'], 1)
        c_tiles = L['parts']['c']['tiles']
        self.assertEqual(len({(t[0], t[1], t[2]) for t in c_tiles}), 1, 'the four same tiles share one slot')
        self.assertEqual(L['parts']['d'], {'z': 1, 'slot': True})
        self.assertEqual(L['base']['md5'], atlas.md5_file(self.base))
        self.assertEqual(L['frame'], [W, H])
        for a in L['atlases']:
            p = os.path.join(out, a['file'])
            self.assertLessEqual(a['size'][0], 64); self.assertLessEqual(a['size'][1], 64)
            self.assertEqual(atlas.md5_file(p), a['md5'])
            self.assertFalse({'gAMA', 'iCCP', 'sRGB', 'cHRM'} & set(png_chunks(p)), p)
        # the soft part's alpha edge comes back exact, and colour under alpha 0 is zero
        got = atlas.unpack_part(L['parts']['b'], [np.asarray(Image.open(os.path.join(out, a['file'])).convert('RGBA')) for a in L['atlases']], [W, H])
        want = atlas.load_rgba(os.path.join(self.parts, 'b.png'))
        self.assertTrue(np.array_equal(got, want))
        self.assertEqual(int(got[got[..., 3] == 0].sum()), 0)
        self.assertEqual(L['parts']['b']['md5'], hashlib.md5(want.tobytes()).hexdigest())

    def test_a_part_off_the_frame_size_is_refused(self):
        Image.fromarray(np.zeros((H, W + 1, 4), np.uint8), 'RGBA').save(os.path.join(self.parts, 'c.png'))
        with self.assertRaises(SystemExit):
            atlas.build(self.parts, self.spec, self.rig, self.base, os.path.join(self.dir, 'out2'))


if __name__ == '__main__':
    unittest.main(verbosity=2)
