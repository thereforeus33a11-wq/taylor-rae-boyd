#!/usr/bin/env python3
"""His patterns (H9): every kind at every angle draws a valid 1080 x 2400 PNG, the same recipe always draws the same
bytes, a different recipe a different picture, each in well under 2 s; colours by hex or chip name; recipes outside the
ranges refused with a plain reason.

    python3 -B tests/unit/hands/test_patterns.py
"""
import json
import os
import struct
import sys
import tempfile
import time
import unittest
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, ROOT)
from hands import patterns as P  # noqa: E402

# scratch files under LIVE2/testdata, as every other suite here (tests/run.sh sets TAYLOR_LIVE2)
SCRATCH = os.path.join(os.environ.get('TAYLOR_LIVE2') or tempfile.gettempdir(), 'testdata')


def scratch():
    os.makedirs(SCRATCH, exist_ok=True)
    return tempfile.TemporaryDirectory(prefix='patterns-', dir=SCRATCH)


class TestPatterns(unittest.TestCase):
    def test_every_kind_and_angle_is_a_valid_phone_sized_png(self):
        for kind in P.KINDS:
            for angle in P.ANGLES:
                for scale in (P.SCALE_MIN, 24, P.SCALE_MAX):
                    r = {'kind': kind, 'angle': angle, 'scale': scale}
                    t = time.time()
                    data = P.render(r)
                    took = time.time() - t
                    w, h, raw = P.png_info(data)
                    self.assertEqual((w, h), (1080, 2400), r)
                    self.assertLess(took, 1.0, r)       # a phone is slower; the plan's bound is 2 s there
                    # palette PNG: 8-bit, colour type 3, every pixel a palette index the palette has
                    ihdr = struct.unpack('>IIBBBBB', data[16:29])
                    self.assertEqual(ihdr[2:4], (8, 3))
                    i = data.index(b'PLTE')
                    n = struct.unpack('>I', data[i - 4:i])[0] // 3
                    used = set(raw[1::1081]) | set(raw[540::1081])
                    self.assertTrue(used <= set(range(n)), r)

    def test_more_than_one_colour_shows(self):
        for kind in P.KINDS:
            _, _, raw = P.png_info(P.render({'kind': kind, 'scale': 24}))
            rows = [raw[y * 1081 + 1:(y + 1) * 1081] for y in range(0, 2400, 7)]
            self.assertGreaterEqual(len(set(b''.join(rows))), 2, kind)

    def test_deterministic(self):
        for kind in P.KINDS:
            r = {'kind': kind, 'colors': ['#112233', '#ddeeff', '#884422'], 'scale': 30, 'angle': 45}
            self.assertEqual(P.render(r), P.render(dict(r)), kind)
            self.assertEqual(P.recipe_id(r), P.recipe_id(json.loads(json.dumps(r))))
        a = P.render({'kind': 'leopard', 'seed': 1})
        self.assertEqual(a, P.render({'kind': 'leopard', 'seed': 1}))
        self.assertNotEqual(a, P.render({'kind': 'leopard', 'seed': 2}))
        self.assertNotEqual(P.recipe_id({'kind': 'stripes', 'scale': 20}), P.recipe_id({'kind': 'stripes', 'scale': 21}))

    def test_rows_repeat_by_the_tile(self):
        for kind in P.KINDS:
            for angle in P.ANGLES:
                lines, p = P.rows({'kind': kind, 'angle': angle, 'scale': 10})
                _, _, raw = P.png_info(P.render({'kind': kind, 'angle': angle, 'scale': 10}))
                for y in (0, p - 1, p, 2 * p + 3, 2399):
                    self.assertEqual(raw[y * 1081 + 1:(y + 1) * 1081], lines[y % p], (kind, angle, y))

    def test_colours_by_hex_and_chip_name(self):
        r = P.normalize({'kind': 'gingham', 'colors': ['#AABBCC']})
        self.assertEqual(r['colors'], ['#aabbcc', P.DEFAULT_COLORS['gingham'][1]])
        with scratch() as d:
            p = os.path.join(d, 'chips.json')
            with open(p, 'w') as f:
                json.dump([{'name': 'Oxblood', 'hex': '#4a0e17'}, {'name': 'bone', 'hex': '#e3dac9'}], f)
            t = P.chips(p)
            self.assertEqual(P.color_hex('oxblood', t), '#4a0e17')
            self.assertEqual(P.color_hex(' Bone ', t), '#e3dac9')
            with open(p, 'w') as f:
                json.dump({'oxblood': '#4a0e17'}, f)
            self.assertEqual(P.chips(p), {'oxblood': '#4a0e17'})
            with self.assertRaises(ValueError):
                P.color_hex('no such chip', t)
        # the palette carries the colours given
        data = P.render({'kind': 'stripes', 'colors': ['#010203', '#fefdfc']})
        i = data.index(b'PLTE')
        self.assertEqual(data[i + 4:i + 10], bytes([1, 2, 3, 254, 253, 252]))

    def test_out_of_range_recipes_are_refused(self):
        bad = [None, [], {}, {'kind': 'paisley'}, {'kind': 'stripes', 'scale': 3}, {'kind': 'stripes', 'scale': 121},
               {'kind': 'stripes', 'scale': True}, {'kind': 'stripes', 'angle': 30}, {'kind': 'stripes', 'angle': True},
               {'kind': 'stripes', 'colors': '#000000'}, {'kind': 'stripes', 'colors': ['#000000'] * 5},
               {'kind': 'stripes', 'colors': ['red; rm -rf /']}, {'kind': 'leopard', 'seed': -1},
               {'kind': 'leopard', 'seed': 'x'}]
        for r in bad:
            with self.assertRaises(ValueError, msg=repr(r)):
                P.normalize(r)

    def test_png_info_catches_damage(self):
        data = bytearray(P.render({'kind': 'toile'}))
        data[40] ^= 0xff
        with self.assertRaises(ValueError):
            P.png_info(bytes(data))
        with self.assertRaises(ValueError):
            P.png_info(b'GIF89a')
        # the PNG decodes the standard way too
        good = P.render({'kind': 'toile'})
        i = good.index(b'IDAT')
        n = struct.unpack('>I', good[i - 4:i])[0]
        self.assertEqual(len(zlib.decompress(good[i + 4:i + 4 + n])), 2400 * 1081)

    def test_render_to_writes_one_file_per_recipe(self):
        with scratch() as d:
            pt = P.init(None)
            a, sa = pt.render_to({'kind': 'houndstooth'}, d)
            b, sb = pt.render_to({'kind': 'houndstooth', 'angle': 0}, d)
            self.assertEqual((a, sa), (b, sb))
            self.assertEqual(os.path.basename(a), P.recipe_id({'kind': 'houndstooth'}) + '.png')
            self.assertEqual(os.listdir(d), [os.path.basename(a)])


if __name__ == '__main__':
    unittest.main(verbosity=2)
