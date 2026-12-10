"""Outfit poke-through and library poses: good garments pass in every state; skin through, garments sinking, library
clamps and library-only defects are caught."""
import common  # noqa: F401  (puts canon_tools/checks on the path first)
import json
import os
import unittest

import poke
from common import context, fails, args, figure
from ck_checks import check_garment_bones
from ck_sweep import run_sweep, run_poses


def poses(fault=None):
    with open(os.path.join(figure(fault), 'poses.json')) as f:
        return json.load(f)['poses']


class TestPoke(unittest.TestCase):
    def test_stacks_cover_every_state(self):
        st = poke.garment_stacks(context().rig)
        for want in ({'pants': 'unfastened'}, {'tube': 'up'}, {'pants': 'fastened', 'tube': 'down'},
                     {'pants': 'fastened', 'tube': 'up'}):
            self.assertIn(want, st)

    def test_good_full_stack_full_sweep(self):
        f, _ = run_sweep(context(), {'pants': 'fastened', 'tube': 'down'})
        self.assertEqual(fails(f), [], fails(f)[:3])

    def test_good_cli_every_state_with_poses(self):
        self.assertEqual(poke.main(args(None, '--reduced', '--poses', os.path.join(figure(), 'poses.json'))), 0)

    def test_rip_window_is_not_a_poke(self):
        # the right thigh shows through its rip at rest and in every pose: a hole in the paint, not a poke
        f, _ = run_sweep(context(), {'pants': 'fastened'}, ['hipAbd_R', 'kneeFlex_R'])
        self.assertEqual(fails(f, 'poke'), [])

    def test_skin_through_is_caught(self):
        f, _ = run_sweep(context('poke_tube'), {'tube': 'down'}, ['trunkSide'])
        st = fails(f, 'poke', 'skin_through')
        self.assertTrue(st)
        self.assertEqual({x['piece'] for x in st}, {'skin.torsoUpper'})
        self.assertTrue(all(x['pose']['applied'] != 0 for x in st))

    def test_pants_sinking_is_caught(self):
        f, _ = run_sweep(context('sink_pants'), {'pants': 'fastened'}, ['hipFlex_R'])
        sk = fails(f, 'poke', 'garment_sinks')
        self.assertTrue(sk)
        self.assertIn('pants.thigh_R', {x['piece'] for x in sk})
        self.assertTrue(all(x['body'] == 'skin.thigh_R' for x in sk))

    def test_library_poses_are_legal_and_clean(self):
        f = run_poses(context(), poses(), {'pants': 'fastened', 'tube': 'down'})
        self.assertEqual(fails(f), [])
        self.assertEqual(fails(run_poses(context(), poses(), None)), [])

    def test_library_clamp(self):
        f = run_poses(context('library_clamp'), poses('library_clamp'))
        cl = fails(f, 'governor', 'library_clamp')
        self.assertEqual([(x['channel'], x['pose']['library']) for x in cl], [('shoulderAbd_R', 'armUpNoRotation_R')])

    def test_library_only_defect(self):
        # the fist is a pose variant: only a library pose turns it on, and only then is it off the wrist
        ctx = context('library_only')
        f, _ = run_sweep(ctx, None, ['fingerMCP_index_R', 'wristFlex_R'])
        self.assertEqual(fails(f), [])
        f = run_poses(ctx, poses('library_only'))
        bad = fails(f)
        self.assertTrue(bad)
        self.assertEqual({x['pose']['library'] for x in bad}, {'fist_R'})
        self.assertTrue({x['kind'] for x in bad} & {'separated', 'detached'})

    def test_sink_in_a_library_pose(self):
        ctx = context('sink_pants')
        self.assertFalse(fails(run_poses(ctx, poses('sink_pants'), {'pants': 'fastened'})))  # the library lifts only the left knee
        f = run_poses(ctx, [{'id': 'kneeLift_R', 'values': {'hipFlex_R': 45, 'kneeFlex_R': 40}}], {'pants': 'fastened'})
        self.assertTrue(fails(f, 'poke', 'garment_sinks'))
        self.assertEqual(fails(f)[0]['pose']['library'], 'kneeLift_R')

    def test_garments_ride_known_bones(self):
        self.assertEqual(check_garment_bones(context()), [])


if __name__ == '__main__':
    unittest.main()
