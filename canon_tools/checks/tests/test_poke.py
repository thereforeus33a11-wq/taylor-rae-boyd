"""Outfit poke-through: good garments pass in every state; skin through and garments sinking are caught."""
import common  # noqa: F401  (puts canon_tools/checks on the path first)
import unittest

import poke
from common import context, fails, args, figure
from ck_checks import check_garment_bones
from ck_sweep import run_sweep, run_poses
import json
import os


class TestPoke(unittest.TestCase):
    def test_stacks_cover_every_state(self):
        st = poke.garment_stacks(context().rig)
        self.assertIn({'pants': 'unfastened'}, st)
        self.assertIn({'tube': 'up'}, st)
        self.assertIn({'pants': 'fastened', 'tube': 'down'}, st)
        self.assertIn({'pants': 'fastened', 'tube': 'up'}, st)

    def test_good_full_stack_full_sweep(self):
        ctx = context()
        f, _ = run_sweep(ctx, {'pants': 'fastened', 'tube': 'down'})
        self.assertEqual(fails(f), [], fails(f)[:3])

    def test_good_cli_every_state_with_poses(self):
        d = figure()
        self.assertEqual(poke.main(args(None, '--reduced', '--poses', os.path.join(d, 'poses.json'))), 0)

    def test_rip_window_is_not_a_poke(self):
        # the right thigh shows through its rip at rest and in every pose: that is a hole in the paint, not a poke
        ctx = context()
        f, _ = run_sweep(ctx, {'pants': 'fastened'}, ['hipAbd_R', 'kneeFlex_R'], True)
        self.assertEqual(fails(f, 'poke'), [])

    def test_skin_through_is_caught(self):
        ctx = context('poke_tube')
        f, _ = run_sweep(ctx, {'tube': 'down'}, ['trunkSide'], True)
        st = fails(f, 'poke', 'skin_through')
        self.assertTrue(st)
        self.assertEqual({x['piece'] for x in st}, {'torsoUpper'})
        self.assertTrue(all(x['pose']['applied'] != 0 for x in st))

    def test_sink_is_caught(self):
        ctx = context('sink_pants')
        f, _ = run_sweep(ctx, {'pants': 'fastened'}, ['hipFlex_R'], True)
        sk = fails(f, 'poke', 'garment_sinks')
        self.assertTrue(sk)
        self.assertIn('pantsThigh_R', {x['piece'] for x in sk})
        self.assertTrue(all(x['body'] == 'thigh_R' for x in sk))

    def test_library_poses(self):
        ctx = context('sink_pants')
        poses = json.load(open(os.path.join(figure('sink_pants'), 'poses.json')))['poses']
        f = run_poses(ctx, poses, {'pants': 'fastened'})
        self.assertFalse(fails(f))  # the library lifts only the left knee: the broken right leg is never lifted
        f = run_poses(ctx, [{'id': 'kneeLift_R', 'values': {'hipFlex_R': 45, 'kneeFlex_R': 40}}], {'pants': 'fastened'})
        self.assertTrue(fails(f, 'poke', 'garment_sinks'))
        self.assertEqual(fails(f)[0]['pose']['library'], 'kneeLift_R')

    def test_unreachable_library_pose_only_the_hooks_catch(self):
        ctx = context('pose_through_hip')
        poses = json.load(open(os.path.join(figure('pose_through_hip'), 'poses.json')))['poses']
        f = run_poses(ctx, poses, None)
        self.assertEqual({(x['check'], x['kind'], x['pose']['library']) for x in fails(f)},
                         {('governor', 'check_stop', 'handIntoHip_R')})
        self.assertTrue(all(x['checks'] == ['armHip_R'] for x in fails(f)))
        hookless = context('pose_through_hip')
        from ck_pose import R0Governor
        hookless.gov = R0Governor(hookless.limits, hookless.gov.js, {}, hooks='none')
        self.assertEqual(fails(run_poses(hookless, poses, None)), [])  # nothing else sees it

    def test_garments_ride_known_bones(self):
        self.assertEqual(check_garment_bones(context()), [])


if __name__ == '__main__':
    unittest.main()
