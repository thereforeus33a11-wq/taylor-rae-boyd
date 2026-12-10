"""Piece registry: pieces keyed to their base's md5; a base change flags every dependent piece."""
import json
import os
import subprocess
import sys
import unittest

import common
from registry import Registry

M = lambda c: c * 32


class Reg(unittest.TestCase):
    def setUp(self):
        r = Registry()
        r.set_base('nude', M('a'), 'nude.png')
        r.set_base('face2x', M('b'), 'face.png')
        r.add_piece('thigh_R', 'nude', M('1'))
        r.add_piece('shin_R', 'nude', M('2'))
        r.add_piece('lid_R', 'face2x', M('3'))
        r.add_piece('jeans_leg_R', 'nude', M('4'), depends_on=['thigh_R', 'shin_R'])   # unmixed against them
        r.add_piece('jeans_fold_R', 'nude', M('5'), depends_on=['jeans_leg_R'])
        self.r = r

    def test_unchanged_base_flags_nothing(self):
        self.assertEqual(self.r.set_base('nude', M('a')), [])
        self.assertEqual(self.r.stale(), [])

    def test_base_change_flags_dependents(self):
        flagged = self.r.set_base('nude', M('c'))
        self.assertEqual(flagged, ['jeans_fold_R', 'jeans_leg_R', 'shin_R', 'thigh_R'])
        self.assertEqual(self.r.stale(), ['jeans_fold_R', 'jeans_leg_R', 'shin_R', 'thigh_R'])
        self.assertNotIn('lid_R', self.r.stale())

    def test_other_base_flags_only_its_pieces(self):
        self.assertEqual(self.r.set_base('face2x', M('d')), ['lid_R'])

    def test_refresh_order(self):
        self.r.set_base('nude', M('c'))
        with self.assertRaises(ValueError):
            self.r.refresh('jeans_leg_R', M('4'))              # its inputs are still stale
        self.r.refresh('thigh_R', M('1'))
        self.r.refresh('shin_R', M('2'))
        self.r.refresh('jeans_leg_R', M('4'))
        self.assertEqual(self.r.stale(), ['jeans_fold_R'])
        self.r.refresh('jeans_fold_R', M('5'))
        self.assertEqual(self.r.stale(), [])

    def test_changed_piece_flags_its_dependents(self):
        self.assertEqual(self.r.add_piece('thigh_R', 'nude', M('9')), ['jeans_fold_R', 'jeans_leg_R'])

    def test_refresh_with_new_pixels_flags_dependents(self):
        self.r.set_base('nude', M('c'))
        self.r.refresh('thigh_R', M('8'))
        self.r.refresh('shin_R', M('2'))
        self.assertIn('jeans_leg_R', self.r.stale())

    def test_cycles_and_unknowns_refused(self):
        with self.assertRaises(ValueError):
            self.r.add_piece('thigh_R', 'nude', M('1'), depends_on=['jeans_fold_R'])
        self.assertEqual(self.r.d['pieces']['thigh_R']['dependsOn'], [])
        with self.assertRaises(KeyError):
            self.r.add_piece('x', 'nobase', M('1'))
        with self.assertRaises(KeyError):
            self.r.add_piece('x', 'nude', M('1'), depends_on=['nope'])

    def test_check_rig(self):
        rig = {'pieces': [{'id': 'thigh_R', 'base': {'name': 'nude', 'md5': M('a')}, 'md5': M('1')},
                          {'id': 'ghost', 'base': {'name': 'nude', 'md5': M('a')}, 'md5': M('1')}]}
        self.assertEqual(self.r.check_rig(rig), [('ghost', 'not registered')])
        self.r.set_base('nude', M('c'))
        self.assertIn(('thigh_R', 'stale'), self.r.check_rig(rig))

    def test_check_rig_piece_md5_and_base(self):
        ok = {'id': 'thigh_R', 'base': {'name': 'nude', 'md5': M('a')}, 'md5': M('1')}
        self.assertEqual(self.r.check_rig({'pieces': [ok]}), [])
        self.assertEqual(self.r.check_rig({'pieces': [dict(ok, md5=M('7'))]}), [('thigh_R', 'piece md5 differs')])
        self.assertEqual(self.r.check_rig({'pieces': [dict(ok, base={'name': 'face2x', 'md5': M('b')})]}),
                         [('thigh_R', 'piece base differs')])
        self.assertEqual(self.r.check_rig({'pieces': [dict(ok, base={'name': 'nude', 'md5': M('e')})]}),
                         [('thigh_R', 'base md5 differs from the registry')])

    def test_add_on_stale_dep_is_stale(self):
        self.r.set_base('nude', M('c'))
        self.r.refresh('thigh_R', M('1'))                    # shin_R still stale
        self.r.add_piece('sock_R', 'nude', M('6'), depends_on=['shin_R', 'thigh_R'])
        self.assertTrue(self.r.d['pieces']['sock_R']['stale'])
        self.assertIn('shin_R', self.r.d['pieces']['sock_R']['why'])
        self.assertIn('sock_R', self.r.stale())

    def test_readd_stale_refused(self):
        self.r.set_base('nude', M('c'))
        with self.assertRaises(ValueError):
            self.r.add_piece('thigh_R', 'nude', M('1'))     # must go through refresh, in order
        self.r.refresh('thigh_R', M('1'))
        self.r.add_piece('thigh_R', 'nude', M('1'))         # fine once fresh

    def test_cli_round_trip(self):
        d = common.tmpdir()
        reg = os.path.join(d, 'reg.json')
        img = os.path.join(d, 'b.bin')
        with open(img, 'wb') as f:
            f.write(b'one')
        run = lambda *a: subprocess.run([sys.executable, os.path.join(common.TOOLS, 'registry.py'), reg] + list(a),
                                        capture_output=True, text=True)
        self.assertEqual(run('add-base', 'nude', img).returncode, 0)
        self.assertEqual(run('add-piece', 'p1', 'nude', M('1')).returncode, 0)
        self.assertEqual(run('stale').returncode, 0)
        with open(img, 'wb') as f:
            f.write(b'two')
        out = json.loads(run('add-base', 'nude', img).stdout)
        self.assertEqual(out['flagged'], ['p1'])
        self.assertEqual(run('stale').returncode, 1)


if __name__ == '__main__':
    unittest.main()
