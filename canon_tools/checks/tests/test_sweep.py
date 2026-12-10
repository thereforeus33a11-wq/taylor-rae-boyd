"""Joint sweep at default settings: the good figure passes; each known defect is caught, with its pose."""
import common  # noqa: F401  (puts canon_tools/checks on the path first)
import copy
import unittest

import sweep
from common import context, fails, args
from ck_checks import check_switch_rules, check_hidden_rest
from ck_rig import Limits
from ck_sweep import run_sweep, sweep_values, firing_points


class TestGood(unittest.TestCase):
    def test_full_sweep_nude_passes_at_default_step(self):
        ctx = context()
        self.assertEqual(ctx.s.step_deg, 5.0)
        f, stats = sweep.sweep_all(ctx)
        self.assertEqual(fails(f), [], fails(f)[:3])
        self.assertEqual(ctx.gov_name.split()[0], 'R0')  # R0's own governor, through node, without hooks
        self.assertGreaterEqual(stats['channels'], 60)    # every R0 body channel whose bone is in the rig
        self.assertEqual(stats['joints_tested'], 18)
        self.assertEqual(stats['coupled'], 2)              # shoulderAbd_L/R swept again with the outward rotation overhead needs
        notes = {(x['check'], x['kind']) for x in f if x.get('level') == 'info'}
        self.assertIn(('sweep', 'coupled'), notes)
        self.assertIn(('governor', 'check_stop'), notes)   # where the hooks would stop it: reachability only, a note

    def test_sweep_path_goes_both_ways_through_every_firing_point(self):
        ctx = context(step_deg=20.0)  # a coarse step must still land either side of every switch's firing point
        v = sweep_values(ctx, 'hipFlex_R')
        self.assertEqual(v[0], 0)
        self.assertEqual(max(v), 45)   # R0 carry2d: about 45-50 deg (a knee lift)
        self.assertEqual(min(v), -20)
        self.assertEqual(v[-1], 0)
        self.assertLess(v.index(45), v.index(-20))
        for fp in firing_points(ctx, 'hipFlex_R'):
            for x in (fp - 0.5, fp + 0.5):
                if -20 <= x <= 45:
                    self.assertGreaterEqual(v.count(x), 2, x)  # both directions of travel

    def test_cli_exit_codes(self):
        self.assertEqual(sweep.main(args(None, '--channels', 'elbowFlex_L')), 0)
        self.assertEqual(sweep.main(args('gap_elbow', '--channels', 'elbowFlex_R')), 1)

    def test_paint_sweeps_run_without_hooks(self):
        ctx = context()
        self.assertEqual(ctx.gov.hooks, [])
        self.assertEqual(sorted(ctx.reach.hooks), ['armHip_L', 'armHip_R', 'balance', 'feetPlanted', 'thighs'])
        f, _ = run_sweep(ctx, None, ['elbowFlex_R'])
        got = [x for x in f if x['check'] == 'governor']
        self.assertTrue(got and all(x['kind'] == 'check_stop' and x.get('level') == 'info' for x in got))
        self.assertEqual(fails(f), [])


class TestFaults(unittest.TestCase):
    """Every defect at default settings, on the channel that shows it."""

    def sweep(self, fault, chans, stack=None):
        ctx = context(fault)
        f, _ = sweep.sweep_all(ctx, stack, chans)
        return f

    def test_gap(self):
        f = self.sweep('gap_elbow', ['elbowFlex_R'])
        self.assertTrue(fails(f, 'joint', 'no_overlap'))
        gaps = fails(f, 'joint', 'gap')
        self.assertTrue(gaps)
        art = context('gap_elbow').part['elbowFlex_R']
        self.assertTrue(all(g['joint'] == 'forearm_R' and g['pose']['applied'] != art for g in gaps))  # never at the art

    def test_late_gap_past_the_hook_stop(self):
        # a bent-arm variant past ~103 deg of elbow flexion, not painted past the elbow: R0's armHip hook stops the
        # elbow at 88.9, so a hooked sweep never reaches it; the paint sweep (no hooks) does
        f = self.sweep('late_gap', ['elbowFlex_R'])
        gaps = fails(f, 'joint', 'gap')
        self.assertTrue(gaps)
        self.assertTrue(all(g['pose']['applied'] > 87 for g in gaps))
        stop = [x for x in f if x['kind'] == 'check_stop']
        self.assertTrue(stop and stop[0]['pose']['applied'] < 90)

    def test_tear(self):
        tears = fails(self.sweep('tear_elbow', ['elbowFlex_R']), 'joint', 'tear')
        self.assertTrue(tears)
        self.assertEqual({t['joint'] for t in tears}, {'forearm_R'})

    def test_hidden_part_showing_at_rest(self):
        f = check_hidden_rest(context('hidden_visible'))
        self.assertEqual({x['piece'] for x in fails(f, 'hidden', 'visible_at_rest')}, {'skin.armpit_R', 'skin.armpit_L'})
        self.assertEqual(fails(check_hidden_rest(context())), [])

    def test_hidden_part_missing(self):
        f = check_hidden_rest(context('missing_hidden'))
        self.assertEqual([x['piece'] for x in fails(f, 'hidden', 'missing')], ['skin.armpit_R'])

    def test_missing_z_switch(self):
        wo = fails(self.sweep('no_zswitch', ['shoulderFlex_R']), 'zorder', 'wrong_order')
        self.assertTrue(wo)
        self.assertTrue(all(w['pose']['applied'] < 0 for w in wo))  # only with the arm back
        self.assertIn('skin.upperArm_R', {w['over'] for w in wo})
        self.assertEqual(fails(self.sweep(None, ['shoulderFlex_R'])), [])

    def test_switch_at_the_wrong_angle(self):
        wo = fails(self.sweep('late_switch', ['hipFlex_R']), 'zorder', 'wrong_order')
        self.assertTrue(wo)
        self.assertTrue(all(1 < w['pose']['applied'] <= 23 for w in wo))  # between where it should and where it does switch

    def test_double_variant(self):
        dv = fails(self.sweep('double_variant', ['forearmSup_R']), 'switch', 'double_variant')
        self.assertTrue(dv)
        self.assertEqual({d['piece'] for d in dv}, {'skin.hand_R'})

    def test_flicker_with_tiny_hysteresis(self):
        f = check_switch_rules(context('tiny_hysteresis'))
        self.assertEqual({x['kind'] for x in fails(f)}, {'hysteresis_small', 'flicker'})
        self.assertEqual(fails(check_switch_rules(context())), [])

    def test_unreachable_switch(self):
        f = self.sweep('unreachable_switch', ['hipFlex_R'])
        self.assertTrue(fails(f, 'switch', 'unreachable'))
        self.assertTrue(fails(f, 'zorder', 'wrong_order'))  # and the order it should have fixed is wrong

    def test_narrow_band(self):
        f = check_switch_rules(context('narrow_band'))
        self.assertEqual([x['rule'] for x in fails(f, 'switch', 'unreachable')], ['palmFront_R'])

    def test_unreached_channel(self):
        # a combined limit with no partner to relieve it: the knee stops at 20, short of its 45 deg carry
        ctx = context()
        doc = copy.deepcopy(ctx.limits.doc)
        doc['derived'].append({'id': 'testKneeRoom_R', 'op': 'linear', 'c': 20, 'terms': {'kneeFlex_R': -1}})
        doc['constraints'].append({'id': 'testKnee_R', 'kind': 'linear', 'of': 'testKneeRoom_R', 'lo': 0, 'method': 'ordered',
                                   'yield': [{'ch': 'kneeFlex_R', 'dir': -1}]})
        path = common.tmpfile('limits_unreached.json', doc)
        L = Limits(doc)
        L.path = path
        import shutil, os
        shutil.copy(ctx.gov.js, os.path.join(os.path.dirname(path), 'limits.js'))
        from ck_checks import Context
        c2 = Context(ctx.rig, L, None, ctx.s, os.path.join(os.path.dirname(path), 'limits.js'), 'none')
        f, _ = run_sweep(c2, None, ['kneeFlex_R'])
        un = fails(f, 'sweep', 'unreached')
        self.assertEqual([(u['channel'], u['side']) for u in un], [('kneeFlex_R', 'hi')])
        self.assertAlmostEqual(un[0]['got'], 20, places=3)

    def test_variants_swap_without_doubling(self):
        f, stats = run_sweep(context(), None, ['forearmSup_R'], False, False)
        self.assertEqual(fails(f), [])
        self.assertGreater(stats['frames'], 10)

    def test_mouth_stencil(self):
        ctx = context()
        face = ctx.rig.doc['face']
        lower = face['lipColumns']['lowerInner']
        try:
            # lips closed: the mouth interior shows 0 px although it is drawn over the head
            self.assertEqual(fails(check_hidden_rest(ctx)), [])
            face['lipColumns']['lowerInner'] = [[198.0, 138.0], [210.0, 143.0], [222.0, 138.0]]  # lips apart
            ctx._cache.clear()
            self.assertEqual([x['piece'] for x in fails(check_hidden_rest(ctx), 'hidden', 'visible_at_rest')], ['skin.mouthInside'])
            face['lipColumns']['lowerInner'] = lower
            p = next(p for p in ctx.rig.pieces if p.id == 'skin.mouthInside')
            p.clip = {'stencil': 'mouth', 'invert': True}  # inverted: everywhere but the (empty) aperture
            ctx._cache.clear()
            self.assertTrue(fails(check_hidden_rest(ctx), 'hidden', 'visible_at_rest'))
            p.clip = {'stencil': 'mouth'}
            st = face.pop('stencils')
            ctx._cache.clear()
            und = fails(check_hidden_rest(ctx), 'hidden', 'stencil_undefined')  # never "treated as closed"
            self.assertEqual(und[0]['pieces'], ['skin.mouthInside'])
            face['stencils'] = st
        finally:
            face['lipColumns']['lowerInner'] = lower
            ctx._cache.clear()


if __name__ == '__main__':
    unittest.main()
