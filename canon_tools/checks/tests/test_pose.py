"""Governor (lite), forward kinematics and the switch state machines."""
import common  # noqa: F401  (puts canon_tools/checks on the path first)
import math
import unittest

import numpy as np

from common import context
from ck_pose import Governor, ZSwitch, VariantSwitch, forward
from ck_rig import Limits
from ck_checks import Context


def lim(rows, cons=()):
    return Limits({'channels': rows, 'constraints': list(cons)})


class TestGovernor(unittest.TestCase):
    def setUp(self):
        self.L = lim([{'id': 'a', 'min': -10, 'max': 100, 'max2d': 60, 'art': 0, 'comfort': [0, 30]},
                      {'id': 'b', 'min': 0, 'max': 135, 'art': 0}],
                     [{'id': 'slr', 'kind': 'linear', 'channels': ['a', 'b'], 'a': [1.0, -0.5], 'b': 40.0, 'yield': ['a']}])
        self.g = Governor(self.L, two_d=True)

    def test_range_and_2d_cap(self):
        out, notes = self.g.apply({'a': 90, 'b': 0})
        self.assertEqual(out['a'], 40)  # 2D cap 60, then the linear limit a - 0.5 b <= 40
        self.assertTrue(any(n['why'] == 'range' for n in notes))
        self.assertTrue(any(n['why'] == 'slr' for n in notes))
        g3 = Governor(self.L, two_d=False)
        self.assertEqual(g3.apply({'a': 90, 'b': 135})[0]['a'], 90)  # 3D: 90 - 67.5 <= 40 holds

    def test_comfort_gate(self):
        self.assertEqual(self.g.apply({'a': 50, 'b': 100}, effort=False)[0]['a'], 30)
        self.assertEqual(self.g.apply({'a': 50, 'b': 100}, effort=True)[0]['a'], 50)

    def test_linear_moves_only_the_yielding_channel(self):
        out, _ = self.g.apply({'a': 60, 'b': 20})
        self.assertAlmostEqual(out['a'], 50.0)
        self.assertEqual(out['b'], 20)

    def test_sanitise(self):
        for bad in (float('nan'), float('inf'), None):
            out, notes = self.g.apply({'a': bad, 'b': 0}, last={'a': 12.0})
            self.assertEqual(out['a'], 12.0)
            self.assertEqual(notes[0]['why'], 'sanitise')


class TestSwitches(unittest.TestCase):
    def test_zswitch_hysteresis_above(self):
        s = ZSwitch('p', {'channel': 'c', 'at': 10, 'hysteresis': 2, 'z': 5}, 0)
        seq = [(11, False), (12.5, True), (9, True), (8.5, True), (7.9, False), (11.9, False), (12.1, True)]
        for v, want in seq:
            self.assertEqual(s.update(v), want, v)

    def test_zswitch_starts_at_base_z_inside_its_band(self):
        # the renderer starts every piece at its base z: only a start past the firing point starts switched
        self.assertFalse(ZSwitch('p', {'channel': 'c', 'at': 0.5, 'hysteresis': 2, 'z': 5, 'dir': 'below'}, 0).on)
        self.assertTrue(ZSwitch('p', {'channel': 'c', 'at': 0.5, 'hysteresis': 2, 'z': 5, 'dir': 'below'}, -2).on)

    def test_zswitch_when(self):
        s = ZSwitch('p', {'when': 'jawGap > 5 and not AU22_L > 0.4', 'z': 5}, None, {'jawGap': 0})
        self.assertFalse(s.on)
        self.assertTrue(s.update(None, {'jawGap': 6}))
        self.assertFalse(s.update(None, {'jawGap': 6, 'AU22_L': 0.5}))

    def test_w0a_when_only_switch(self):
        # W0a's own synthetic cut: mouthInside switches to z 905 on a `when` condition alone (72b6ed3 raised KeyError)
        import os, subprocess, sys, tempfile, shutil
        from ck_rig import load_rig
        from ck_pose import SwitchState
        d = tempfile.mkdtemp(prefix='w0b_w0a_')
        try:
            # in its own process: W0a's pipeline imports its own synth.py, not this folder's
            subprocess.run([sys.executable, '-c', 'import sys, pipeline; pipeline.synth_rig(sys.argv[1])', d],
                           cwd=os.path.dirname(common.CHECKS), check=True, capture_output=True)
            rig = load_rig(os.path.join(d, 'rig2.json'))
            p = rig.piece_by_id['mouthInside']
            self.assertEqual([sw.get('when') is not None for sw in p.zswitch], [True])
            st = SwitchState(rig, {'jawGap': 0})
            self.assertEqual(st.z_of(p), p.z)
            st.update({'jawGap': 8})
            self.assertEqual(st.z_of(p), 905)
            st.update({'jawGap': 8, 'AU22_L': 0.6})
            self.assertEqual(st.z_of(p), p.z)
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_zswitch_below(self):
        s = ZSwitch('p', {'channel': 'c', 'at': -3, 'hysteresis': 2, 'z': 5, 'dir': 'below'}, 0)
        self.assertFalse(s.update(-4))
        self.assertTrue(s.update(-5.5))
        self.assertTrue(s.update(-1.5))
        self.assertFalse(s.update(-0.9))

    def test_bands_hand_over_without_a_gap(self):
        a = VariantSwitch({'id': 'a', 'channel': 'c', 'at': [-90, -40], 'hysteresis': 8, 'pieces': ['x']}, -75)
        b = VariantSwitch({'id': 'b', 'channel': 'c', 'at': [-40, 30], 'hysteresis': 8, 'pieces': ['y']}, -75)
        for v in list(np.arange(-80, 25, 0.5)) + list(np.arange(25, -85, -0.5)):
            a.update(v)
            b.update(v)
            self.assertTrue(a.on or b.on, v)          # never neither
            self.assertFalse(a.on and b.on, v)        # never both
        a2 = VariantSwitch({'id': 'a', 'channel': 'c', 'at': [-90, -40], 'hysteresis': 8, 'pieces': ['x']}, -75)
        b2 = VariantSwitch({'id': 'b', 'channel': 'c', 'at': [-40, 30], 'hysteresis': 8, 'pieces': ['y']}, -75)
        for v in (-35, -31.5):
            a2.update(v)
            b2.update(v)
        self.assertTrue(b2.on and not a2.on)  # handed over at -40 + 8 going up

    def test_pose_variant_stays_off(self):
        v = VariantSwitch({'id': 'p', 'channel': 'c', 'at': 1, 'hysteresis': 0.1, 'pieces': ['x'], 'pose': True}, 5)
        self.assertFalse(v.update(9))


class TestForward(unittest.TestCase):
    def test_identity_at_art(self):
        ctx = context()
        P = forward(ctx.rig, ctx.dmap, dict(ctx.part), ctx.part)
        for bid, b in ctx.rig.bones.items():
            self.assertLess(np.hypot(*(P.pivot[bid] - b.pivot)), 1e-9, bid)
            self.assertAlmostEqual(P.depth_pivot[bid], 0.0)

    def test_rotation_moves_children(self):
        ctx = context()
        pose = dict(ctx.part)
        pose['elbowFlex_R'] = ctx.part['elbowFlex_R'] + 90  # 90 deg from the art's bend
        P = forward(ctx.rig, ctx.dmap, pose, ctx.part)
        e, h0 = ctx.rig.bones['forearm_R'].pivot, ctx.rig.bones['hand_R'].pivot
        h = P.pivot['hand_R']
        self.assertAlmostEqual(np.hypot(*(h - e)), np.hypot(*(h0 - e)), places=6)  # rigid swing about the elbow
        ang = math.degrees(math.atan2(*(h - e)[::-1]) - math.atan2(*(h0 - e)[::-1]))
        self.assertAlmostEqual(abs(ang) % 360, 90, places=6)

    def test_fore_shortens_and_brings_forward(self):
        ctx = context()
        pose = dict(ctx.part)
        pose['hipFlex_R'] = 60
        P = forward(ctx.rig, ctx.dmap, pose, ctx.part)
        k0 = ctx.rig.bones['shin_R'].pivot
        hip = ctx.rig.bones['thigh_R'].pivot
        self.assertAlmostEqual(np.hypot(*(P.pivot['shin_R'] - hip)), np.hypot(*(k0 - hip)) * 0.5, places=6)
        L3 = ctx.rig.bones['thigh_R'].length / ctx.rig.px_per_mm
        self.assertAlmostEqual(P.depth_pivot['shin_R'], L3 * math.sin(math.radians(60)), places=2)
        self.assertGreater(P.depth_at('thigh_R', P.pivot['shin_R']), P.depth_at('thigh_R', hip))


class TestR0(unittest.TestCase):
    """R0's table (names, levels, carry) and R0's own governor, as the sweeps use them."""

    def setUp(self):
        self.ctx = context()
        if not self.ctx.gov_name.startswith('R0'):
            self.skipTest("R0's limits.js or node not present")

    def test_drives_read_from_r0_names(self):
        dm = self.ctx.dmap
        self.assertEqual(dm['elbowFlex_R'][0]['bone'], 'forearm_R')
        self.assertEqual(dm['fingerPIP_ring_L'][0]['bone'], 'ring2_L')
        self.assertEqual(dm['hipFlex_L'][0]['mode'], 'fore')
        self.assertEqual(dm['shoulderAbd_R'][0]['sign'], -dm['shoulderAbd_L'][0]['sign'])  # in-plane moves mirror
        self.assertEqual(dm['pelvisShift'][0]['mode'], 'tx')
        self.assertNotIn('AU12_L', dm)
        self.assertNotIn('forearmSup_R', dm)  # drawn by variants (V), moves no bone
        # levels: trunk forward splits lumbar 45 / chest 25, backward 20 / 10
        tf = {d['bone']: d for d in dm['trunkFlex']}
        self.assertAlmostEqual(tf['lumbar']['pos'], 45 / 70)
        self.assertAlmostEqual(tf['chest']['neg'], 10 / 30)

    def test_carry_from_r0_text(self):
        ch = self.ctx.limits.channels
        self.assertEqual(ch['trunkFlex'].carry(), [-15.0, 20.0])
        self.assertEqual(ch['hipFlex_R'].carry(), [-20.0, 45.0])  # "about 45–50°": one side, its low end; the other stays
        self.assertEqual(ch['trunkTwist'].carry(), [-15.0, 15.0])
        self.assertIsNone(ch['wristFlex_R'].carry())               # no words, no carry: nothing invented
        self.assertIsNone(ch['elbowFlex_R'].carry())
        self.assertEqual(self.ctx.sweep_range('kneeFlex_R'), (-4, 45.0))

    def test_r0_governor_settles_legal(self):
        g = self.ctx.gov
        (path,) = g.apply_paths([[dict(self.ctx.part, hipFlex_R=125, kneeFlex_R=0), dict(self.ctx.part, shoulderAbd_L=170)]])
        (a, n1), (b, n2) = path
        self.assertLess(a['hipFlex_R'], 91)   # straight-leg raise: no more than 90 deg with the knee straight
        self.assertTrue(n1 and n1[0]['channel'] == 'hipFlex_R')
        self.assertAlmostEqual(b['shoulderAbd_L'], 120, places=6)  # overhead needs outward rotation (the active cap here)

    def _with_declared(self, mutate=None, carry=None):
        """R0's table with R0b's fields filled in from today's reading of the names (what R0b should agree with)."""
        import copy
        from ck_rig import Limits, r0_drives
        doc = copy.deepcopy(self.ctx.limits.doc)
        inferred = r0_drives(self.ctx.limits, self.ctx.rig)
        for row in doc['channels']:
            if row['id'] in inferred:
                row['drives'] = [dict({'bone': d['bone'], 'axis': {'rot': 'inPlane', 'fore': 'toward', 'tx': 'x'}[d['mode']],
                                       'signFront': d['sign']}, **{k: d[k] for k in ('pos', 'neg', 'gain') if k in d})
                                 for d in inferred[row['id']]]
            if carry and row['id'] in carry:
                row['carry2dRange'] = carry[row['id']]
        if mutate:
            mutate(doc)
        L = Limits(doc)
        L.path = self.ctx.limits.path
        return L

    def test_declared_drives_agree_with_the_names_today(self):
        # today's snapshot: whatever drives it declares (none before R0b) agree with the names
        from ck_rig import drive_conflicts
        self.assertEqual(drive_conflicts(self.ctx.limits, self.ctx.rig), [])
        L = self._with_declared(carry={'trunkFlex': [-15, 20], 'hipFlex_R': [-60, 45]})
        self.assertEqual(drive_conflicts(L, self.ctx.rig), [])
        ctx = Context(self.ctx.rig, L, None, self.ctx.s, 'lite')
        self.assertEqual([n for n in ctx.notes if n['check'] == 'drive' and n['kind'] != 'missing'], [])
        self.assertEqual(ctx.sweep_range('hipFlex_R'), (-20, 45))

    def test_a_disagreement_is_reported_not_resolved(self):
        def flip(doc):
            for row in doc['channels']:
                if row['id'] == 'elbowFlex_L':
                    row['drives'][0]['signFront'] *= -1
                if row['id'] == 'kneeFlex_R':
                    row['drives'][0]['bone'] = 'thigh_R'
                if row['id'] == 'trunkSide':
                    row['drives'][0]['pos'] = 0.7  # the +/- split differs
                if row['id'] == 'hipAbd_R':
                    row['drives'][0]['axis'] = 'sideways?'  # a junk axis: fail closed
        L = self._with_declared(flip, carry={'trunkFlex': [-10, 20], 'hipFlex_R': [-20, 45]})
        ctx = Context(self.ctx.rig, L, None, self.ctx.s, 'lite')
        drv = [n for n in ctx.notes if n['check'] == 'drive']
        dis = [n for n in drv if n['kind'] == 'disagree']
        self.assertEqual(len(dis), 1)  # one summary finding
        self.assertEqual(set(dis[0]['channels']), {'elbowFlex_L', 'kneeFlex_R', 'trunkSide', 'hipAbd_R'})
        car = [n for n in drv if n['kind'] == 'carry_disagree']
        self.assertEqual(car[0]['channels'], ['trunkFlex'])  # hipFlex_R's range agrees with the side its words state
        self.assertTrue(all(n.get('level') != 'info' for n in dis + car))  # failures, not notes
        self.assertEqual(ctx.dmap['elbowFlex_L'][0]['sign'], -self.ctx.dmap['elbowFlex_L'][0]['sign'])  # the table is used
        self.assertNotIn('hipAbd_R', ctx.dmap)  # never swept on an inferred drive
        self.assertEqual(L.channels['trunkFlex'].carry(), [-10.0, 20.0])

    def test_missing_drives_listed_once(self):
        miss = [n for n in self.ctx.notes if (n['check'], n['kind']) == ('drive', 'missing')]
        self.assertEqual(len(miss), 1)
        self.assertEqual(miss[0].get('level'), 'info')  # a warning at stage test (a failure at stage final)
        self.assertEqual(set(miss[0]['channels']), {'fingerSpread_L', 'fingerSpread_R', 'thumbCMCAbd_L', 'thumbCMCAbd_R'})

    def test_tolerances_in_mm(self):
        s = self.ctx.s
        self.assertEqual(s.px_per_mm, 0.4)
        self.assertEqual((s.joint_rmax, s.min_hole_px, s.poke_edge_px, s.min_overlap_px), (40.0, 2, 1, 6))

    def test_check_hooks_attached(self):
        self.assertEqual(self.ctx.gov.hooks, [])  # paint sweeps: no hooks
        self.assertEqual(sorted(self.ctx.reach.hooks), ['armHip_L', 'armHip_R', 'balance', 'feetPlanted', 'thighs'])
        (path,) = self.ctx.reach.apply_paths([[dict(self.ctx.part, shoulderAbd_R=8, elbowFlex_R=110)]])
        stops = [n for n in path[0][1] if n['why'] == 'check']
        self.assertIn('elbowFlex_R', [n['channel'] for n in stops])
        self.assertTrue(all(n['checks'] == ['armHip_R'] for n in stops))
        self.assertLess(path[0][0]['elbowFlex_R'], 110)

    def test_levels_split_matches_r0(self):
        pose = dict(self.ctx.part)
        pose['trunkSide'] = 20
        P = forward(self.ctx.rig, self.ctx.dmap, pose, self.ctx.part)
        th = lambda b: math.degrees(math.atan2(P.M[b][1, 0], P.M[b][0, 0]))
        self.assertAlmostEqual(th('lumbar'), 10.0, places=6)
        self.assertAlmostEqual(th('chest'), 20.0, places=6)


if __name__ == '__main__':
    unittest.main()
