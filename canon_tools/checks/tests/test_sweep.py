"""Joint sweep: the good figure passes; each known defect is caught, with its pose."""
import common  # noqa: F401  (puts canon_tools/checks on the path first)
import unittest

import sweep
from common import context, fails, args
from ck_checks import check_switch_rules, check_hidden_rest
from ck_sweep import run_sweep, sweep_values


class TestGood(unittest.TestCase):
    def test_full_sweep_nude_passes(self):
        ctx = context()
        f, stats = sweep.sweep_all(ctx)
        self.assertEqual(fails(f), [], fails(f)[:3])
        self.assertEqual(ctx.gov_name.split()[0], 'R0')  # R0's own governor, through node
        self.assertGreaterEqual(stats['channels'], 60)    # every R0 body channel whose bone is in the rig
        self.assertEqual(stats['joints_tested'], 18)
        self.assertGreater(stats['frames'], 150)

    def test_sweep_path_goes_both_ways(self):
        ctx = context()
        v = sweep_values(ctx, 'hipFlex_R')
        self.assertEqual(v[0], 0)
        self.assertEqual(max(v), 45)   # R0 carry2d: about 45-50 deg (a knee lift)
        self.assertEqual(min(v), -20)
        self.assertEqual(v[-1], 0)
        i = v.index(45)
        self.assertLess(i, v.index(-20))

    def test_cli_exit_codes(self):
        self.assertEqual(sweep.main(args(None, '--channels', 'elbowFlex_L', '--reduced')), 0)
        self.assertEqual(sweep.main(args('gap_elbow', '--channels', 'elbowFlex_R', '--reduced')), 1)


class TestFaults(unittest.TestCase):
    def sweep(self, fault, chans, reduced=True, stack=None):
        ctx = context(fault)
        f, _ = sweep.sweep_all(ctx, stack, chans, reduced)
        return f

    def test_gap(self):
        f = self.sweep('gap_elbow', ['elbowFlex_R'])
        self.assertTrue(fails(f, 'joint', 'no_overlap'))
        gaps = fails(f, 'joint', 'gap')
        self.assertTrue(gaps)
        self.assertTrue(all(g['joint'] == 'forearm_R' for g in gaps))
        art = context('gap_elbow').part['elbowFlex_R']
        self.assertTrue(all(g['pose']['channel'] == 'elbowFlex_R' and g['pose']['applied'] != art for g in gaps))  # never at the art

    def test_tear(self):
        f = self.sweep('tear_elbow', ['elbowFlex_R'])
        tears = fails(f, 'joint', 'tear')
        self.assertTrue(tears)
        self.assertEqual({t['joint'] for t in tears}, {'forearm_R'})

    def test_hidden_part_showing_at_rest(self):
        f = check_hidden_rest(context('hidden_visible'))
        self.assertEqual({x['piece'] for x in fails(f, 'hidden', 'visible_at_rest')}, {'armpit_R', 'armpit_L'})
        self.assertEqual(fails(check_hidden_rest(context())), [])

    def test_hidden_part_missing(self):
        f = check_hidden_rest(context('missing_hidden'))
        self.assertEqual([x['piece'] for x in fails(f, 'hidden', 'missing')], ['armpit_R'])

    def test_wrong_z_order_when_a_switch_is_missing(self):
        f = self.sweep('no_zswitch', ['shoulderFlex_R'])
        wo = fails(f, 'zorder', 'wrong_order')
        self.assertTrue(wo)
        self.assertTrue(all(w['pose']['applied'] < 0 for w in wo))  # only with the arm back
        self.assertIn('upperArm_R', {w['over'] for w in wo})
        self.assertEqual(fails(self.sweep(None, ['shoulderFlex_R'])), [])

    def test_unreachable_switch(self):
        f = self.sweep('unreachable_switch', ['hipFlex_R'])
        self.assertTrue(fails(f, 'switch', 'unreachable'))
        self.assertTrue(fails(f, 'zorder', 'wrong_order'))  # and the order it should have fixed is wrong

    def test_narrow_band(self):
        f = check_switch_rules(context('narrow_band'))
        self.assertEqual([x['rule'] for x in fails(f, 'switch', 'unreachable')], ['palmFront_R'])
        self.assertEqual(fails(check_switch_rules(context())), [])

    def test_variants_swap_without_doubling(self):
        ctx = context()
        f, stats = run_sweep(ctx, None, ['forearmSup_R'], False, False)
        self.assertEqual(fails(f), [])
        self.assertGreater(stats['frames'], 10)


if __name__ == '__main__':
    unittest.main()
