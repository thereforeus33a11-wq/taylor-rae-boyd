"""Atlas packer: 2048 pages, 32 px tiles, md5 per tile and page, face page, outfit pages per garment."""
import hashlib
import os
import unittest

import numpy as np
from PIL import Image

import common
import atlas2


def blob(h, w, seed):
    rng = np.random.default_rng(seed)
    a = rng.integers(0, 256, (h, w, 4), dtype=np.uint8)
    a[..., 3] = 255
    a[0, 0, 3] = 0
    return a


class Atlas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = os.path.join(common.tmpdir(), 'atlas')
        cls.pieces = (
            [dict(id='b%d' % i, rgba=blob(100 + 13 * i, 60 + 7 * i, i), kind='skin', texScale=1) for i in range(12)] +
            [dict(id='f%d' % i, rgba=blob(80, 120, 50 + i), kind='face', texScale=2) for i in range(3)] +
            [dict(id='jeans%d' % i, rgba=blob(300, 90, 70 + i), kind='outfit', texScale=1, garment='jeans') for i in range(2)] +
            [dict(id='belt', rgba=blob(40, 200, 90), kind='outfit', texScale=1, garment='belt'),
             dict(id='side', rgba=blob(50, 50, 91), kind='skin', texScale=1, view='side_r'),
             dict(id='jeans_side', rgba=blob(120, 60, 92), kind='outfit', texScale=1, garment='jeans', view='side_r')])
        cls.res = atlas2.pack(cls.pieces, cls.out)
        cls.pg = {e['id']: e for e in cls.res['pages']}

    def test_pages(self):
        self.assertEqual(sorted(self.pg), ['body0', 'face', 'outfit_belt0', 'outfit_jeans0', 'outfit_jeans_side_r0', 'view_side_r0'])
        for e in self.res['pages']:
            self.assertEqual(e['size'], [2048, 2048])
            with Image.open(os.path.join(self.out, e['file'])) as im:
                self.assertEqual((im.mode, im.size), ('RGBA', (2048, 2048)))
            with open(os.path.join(self.out, e['file']), 'rb') as f:
                self.assertEqual(hashlib.md5(f.read()).hexdigest(), e['md5'])

    def test_loading_rules(self):
        self.assertEqual(self.pg['body0']['load'], 'always')
        self.assertEqual(self.pg['face']['load'], 'always')
        self.assertEqual(self.pg['outfit_jeans0']['load'], {'worn': 'jeans'})
        self.assertEqual(self.pg['outfit_belt0']['load'], {'worn': 'belt'})
        self.assertEqual(self.pg['view_side_r0']['load'], {'view': 'side_r'})
        self.assertEqual(self.pg['outfit_jeans_side_r0']['load'], {'worn': 'jeans', 'view': 'side_r'})
        self.assertEqual((self.pg['outfit_jeans_side_r0']['kind'], self.pg['outfit_jeans_side_r0']['view']), ('outfit', 'side_r'))
        placed = self.res['placed']
        self.assertEqual(placed['f0'][0], 'face')
        self.assertEqual(placed['jeans1'][0], 'outfit_jeans0')
        self.assertEqual(placed['belt'][0], 'outfit_belt0')

    def test_round_trip_and_md5(self):
        for p in self.pieces:
            pid, rect = self.res['placed'][p['id']]
            arr = np.asarray(Image.open(os.path.join(self.out, self.pg[pid]['file'])))
            want = p['rgba'].copy()
            want[want[..., 3] == 0] = 0
            self.assertTrue(np.array_equal(atlas2.unpack(arr, rect), want), p['id'])
            self.assertEqual(atlas2.piece_md5(arr, rect), hashlib.md5(want.tobytes()).hexdigest())

    def test_tiles(self):
        for e in self.res['pages']:
            arr = np.asarray(Image.open(os.path.join(self.out, e['file'])))
            t = e['tiles']
            self.assertEqual((t['cols'], t['rows'], len(t['md5'])), (64, 64, 4096))
            for k in (0, 1, 65, 4095):
                ty, tx = divmod(k, 64)
                tile = arr[ty * 32:(ty + 1) * 32, tx * 32:(tx + 1) * 32]
                self.assertEqual(t['md5'][k], None if not tile.any() else hashlib.md5(tile.tobytes()).hexdigest())
            self.assertEqual(e['rgbaMd5'], hashlib.md5(arr.tobytes()).hexdigest())

    def test_cells_on_grid_with_gutter(self):
        by_page = {}
        for pid, (page, (x, y, w, h)) in self.res['placed'].items():
            self.assertEqual((x - atlas2.GUTTER) % 32, 0)
            self.assertEqual((y - atlas2.GUTTER) % 32, 0)
            by_page.setdefault(page, []).append((x, y, w, h))
        for rects in by_page.values():
            for i, a in enumerate(rects):
                for b in rects[i + 1:]:
                    g = 2 * atlas2.GUTTER
                    apart = a[0] + a[2] + g <= b[0] or b[0] + b[2] + g <= a[0] or a[1] + a[3] + g <= b[1] or b[1] + b[3] + g <= a[1]
                    self.assertTrue(apart)

    def test_spills_to_more_pages(self):
        ps = [dict(id='big%d' % i, rgba=np.full((1000, 1000, 4), 9, np.uint8), kind='skin', texScale=1) for i in range(5)]
        res = atlas2.pack(ps)
        self.assertEqual([e['id'] for e in res['pages']], ['body0', 'body1'])

    def test_face_must_fit_one_page(self):
        ps = [dict(id='f%d' % i, rgba=np.full((1500, 1500, 4), 9, np.uint8), kind='face', texScale=2) for i in range(2)]
        with self.assertRaises(ValueError):
            atlas2.pack(ps)

    def test_too_big(self):
        with self.assertRaises(ValueError):
            atlas2.pack([dict(id='x', rgba=np.zeros((2047, 10, 4), np.uint8), kind='skin', texScale=1)])

    def test_budget(self):
        b = atlas2.budget(self.res['pages'], worn={'jeans'})
        self.assertEqual(b['pages'], 3)                  # body, face, jeans; not the belt, not the side view
        self.assertTrue(b['ok'])
        self.assertAlmostEqual(b['rgba_mb'], 3 * 16.8, places=0)
        # the always (front) pages count in every view: side page + side jeans + body + face
        self.assertEqual(atlas2.budget(self.res['pages'], view='side_r')['pages'], 4)
        self.assertEqual(atlas2.budget(self.res['pages'], worn={'belt'}, view='side_r')['pages'], 3)
        self.assertEqual(atlas2.budget(self.res['pages'])['pages'], 4)                  # front: body, face, belt, jeans
        self.assertFalse(atlas2.budget(self.res['pages'], max_rgba_mb=60)['ok'])

    def test_budget_transition(self):
        # a front <-> side swap holds both views' pages: body, face, belt, jeans, side, side jeans
        b = atlas2.budget(self.res['pages'], view='side_r', transition_from='front')
        self.assertEqual(b['pages'], 6)
        self.assertEqual(b['rgba_mb'], 100.7)
        self.assertEqual((b['cap'], b['cap_rgba_mb'], b['cap_etc2_mb']), ('transition', 128.0, 32.0))
        self.assertTrue(b['ok'])                          # 100.7 MB fits the 128 MB transition cap
        steady = atlas2.budget(self.res['pages'], view='side_r', transition_from='front', transition_cap_mb=(96.0, 24.0))
        self.assertFalse(steady['ok'])                    # ... but not the 96 MB steady cap
        self.assertEqual(atlas2.budget(self.res['pages'], view='side_r')['cap'], 'steady')
        self.assertFalse(atlas2.budget(self.res['pages'] + [dict(id='x%d' % i, load='always') for i in range(3)],
                                       view='side_r', transition_from='front')['ok'])   # 9 pages: 151 MB
        self.assertEqual(atlas2.budget(self.res['pages'], view='side_r', transition_from='side_r')['pages'], 4)

    def test_budget_defaults_match_the_ruling(self):
        four = [dict(id='p%d' % i, load='always') for i in range(4)]
        b = atlas2.budget(four)
        self.assertEqual((b['rgba_mb'], b['etc2_mb'], b['ok']), (67.1, 16.8, True))
        self.assertFalse(atlas2.budget(four + [dict(id='p4', load='always'), dict(id='p5', load='always')])['ok'])

    def test_worn_must_be_a_set(self):
        with self.assertRaises(TypeError):
            atlas2.budget(self.res['pages'], worn='jeans')    # a str would match by characters
        self.assertEqual(atlas2.budget(self.res['pages'], worn=['jeans'])['pages'], 3)

    def test_empty_or_clear_piece_refused(self):
        for rgba in (np.zeros((0, 0, 4), np.uint8), np.zeros((10, 0, 4), np.uint8), np.zeros((20, 20, 4), np.uint8)):
            with self.assertRaises(ValueError) as cm:
                atlas2.pack([dict(id='ghost', rgba=rgba, kind='skin', texScale=1)])
            self.assertIn('ghost', str(cm.exception))

if __name__ == '__main__':
    unittest.main()
