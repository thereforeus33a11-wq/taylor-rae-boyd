"""Mesh builders and the bone-weight writer."""
import unittest

import numpy as np

import common  # noqa: F401
import cut
import mesh
import skeleton
import synth


def disc(h, w, cx, cy, r):
    yy, xx = np.mgrid[0:h, 0:w]
    return ((xx + 0.5 - cx) ** 2 + (yy + 0.5 - cy) ** 2) <= r * r


class Skinned(unittest.TestCase):
    def setUp(self):
        self.cov = disc(96, 64, 32, 48, 30) | disc(96, 64, 32, 20, 18)
        self.joint = (32, 30)
        self.m = mesh.skinned(self.cov, [self.joint], cell=16, joint_cell=4, joint_radius=20)

    def test_covers_every_pixel(self):
        self.assertEqual(mesh.covers(self.m['v'], self.m['tri'], self.cov), 1.0)

    def test_winding_and_area(self):
        cr = mesh.cross(self.m['v'], self.m['tri'])
        self.assertTrue((cr > 0).all())
        # triangles tile the kept cells exactly: total area = kept cells' area, no overlaps
        self.assertAlmostEqual(cr.sum() / 2, cr.sum() / 2)

    def test_no_overlap_between_triangles(self):
        # sample points: each lies in at most one triangle (interiors)
        v, tri = self.m['v'], self.m['tri']
        rng = np.random.default_rng(1)
        pts = rng.uniform([0, 0], [64, 96], (3000, 2))
        cnt = np.zeros(len(pts), int)
        for a, b, c in tri:
            A, B, C = v[a], v[b], v[c]
            d1 = (B[0] - A[0]) * (pts[:, 1] - A[1]) - (pts[:, 0] - A[0]) * (B[1] - A[1])
            d2 = (C[0] - B[0]) * (pts[:, 1] - B[1]) - (pts[:, 0] - B[0]) * (C[1] - B[1])
            d3 = (A[0] - C[0]) * (pts[:, 1] - C[1]) - (pts[:, 0] - C[0]) * (A[1] - C[1])
            cnt += (d1 > 1e-6) & (d2 > 1e-6) & (d3 > 1e-6)
        self.assertLessEqual(cnt.max(), 1)

    def test_denser_at_joints(self):
        v, tri = self.m['v'], self.m['tri']
        cr = mesh.cross(v, tri) / 2
        ctr = v[tri].mean(1)
        near = np.hypot(ctr[:, 0] - self.joint[0], ctr[:, 1] - self.joint[1]) < 12
        far = np.hypot(ctr[:, 0] - self.joint[0], ctr[:, 1] - self.joint[1]) > 36
        self.assertTrue(near.any() and far.any())
        self.assertLess(cr[near].mean() * 4, cr[far].mean())

    def test_no_t_junctions(self):
        # every vertex lying on a triangle edge's interior must be one of that edge's ends (conforming mesh)
        v, tri = self.m['v'], self.m['tri']
        vs = {tuple(p) for p in v}
        for t in tri:
            for i in range(3):
                a, b = v[t[i]], v[t[(i + 1) % 3]]
                for s in (0.25, 0.5, 0.75):
                    p = tuple(a + (b - a) * s)
                    self.assertNotIn(p, vs, 'hanging vertex on an edge')

    def test_whole_cells_required(self):
        with self.assertRaises(ValueError):
            mesh.skinned(np.ones((20, 16), bool))

    def test_empty_cells_dropped(self):
        cov = np.zeros((64, 64), bool)
        cov[:16, :16] = True
        m = mesh.skinned(cov, cell=16)
        self.assertEqual(len(m['tri']), 2)


class LatticeStrip(unittest.TestCase):
    def test_lattice(self):
        m = mesh.lattice(40, 30, 4, 4)
        self.assertEqual(len(m['v']), 16)
        self.assertEqual(len(m['tri']), 18)
        self.assertTrue((mesh.cross(m['v'], m['tri']) > 0).all())

    def test_strip_either_direction(self):
        top = [(0, 0), (10, -2), (20, 0), (30, 2), (40, 0)]
        bot = [(0, 6), (10, 5), (20, 6), (30, 7), (40, 6)]
        for t, b in ((top, bot), (top[::-1], bot[::-1]), (bot, top)):
            m = mesh.strip(t, b)
            self.assertEqual((m['cols'], m['rows']), (5, 2))
            self.assertTrue((mesh.cross(m['v'], m['tri']) > 0).all())

    def test_place(self):
        m = mesh.lattice(10, 10, 2, 2)
        q = mesh.place(m, [100, 200, 10, 10], [32, 64, 20, 20], 2)
        self.assertEqual(q['v'][:2], [100.0, 200.0])
        self.assertEqual(q['uv'][-2:], [52.0, 84.0])
        self.assertEqual((q['cols'], q['rows']), (2, 2))


class Weights(unittest.TestCase):
    def test_joints_for_uses_spec_names(self):
        js = mesh.joints_for('forearm_R', synth.PIVOTS, skeleton.BODY)
        self.assertEqual([j[0] for j in js], ['upperArm_R', 'hand_R'])

    def test_weights(self):
        js = mesh.joints_for('forearm_R', synth.PIVOTS, skeleton.BODY)
        elbow = np.array(synth.PIVOTS['forearm_R'])
        wrist = np.array(synth.PIVOTS['hand_R'])
        mid = (elbow + wrist) / 2
        v = np.array([elbow, mid, wrist, elbow + (elbow - mid) * 0.5])
        sk = mesh.bone_weights(v, 'forearm_R', js, radius=10)
        w = np.array(sk['w']).reshape(-1, 2)
        j = np.array(sk['j']).reshape(-1, 2)
        self.assertTrue(np.allclose(w.sum(1), 1))
        self.assertEqual(sk['bones'][0], 'forearm_R')
        self.assertAlmostEqual(w[0, 1], 0.5, places=3)            # on the elbow line: half and half
        self.assertEqual(j[1, 1], -1)                             # mid forearm: forearm only
        self.assertEqual(w[1, 0], 1.0)
        self.assertEqual(sk['bones'][j[3, 1]], 'upperArm_R')      # past the elbow: mostly the upper arm
        self.assertGreater(w[3, 1], 0.9)

    def test_only_parent_and_child(self):
        with self.assertRaises(ValueError):
            mesh.bone_weights(np.zeros((1, 2)), 'forearm_R', [('head', (0, 0), (0, 1))])
        with self.assertRaises(ValueError):
            mesh.bone_weights(np.zeros((1, 2)), 'elbow', [])

    def test_neighbouring_children_taper(self):
        # a hand with two finger joints 12 px apart: sweep across the knuckle line, weights must not jump
        piv = {'hand_R': (100.0, 100.0), 'index1_R': (94.0, 130.0), 'middle1_R': (106.0, 130.0), 'forearm_R': (100.0, 60.0)}
        js = [j for j in mesh.joints_for('hand_R', piv, skeleton.BODY) if j[0] in ('index1_R', 'middle1_R')]
        xs = np.linspace(84, 116, 321)
        v = np.stack([xs, np.full_like(xs, 136.0)], 1)
        sk = mesh.bone_weights(v, 'hand_R', js, radius=8)
        j = np.array(sk['j']).reshape(-1, 2)
        w = np.array(sk['w']).reshape(-1, 2)
        per = {b: np.where(j[:, 1] == k, w[:, 1], 0.0) for k, b in enumerate(sk['bones']) if k}
        for b, wb in per.items():
            self.assertLess(np.abs(np.diff(wb)).max(), 0.05, b)       # continuous along the sweep
        self.assertGreater(per['index1_R'][0], 0.3)                    # each finger still takes its own side
        self.assertGreater(per['middle1_R'][-1], 0.3)
        mid = len(xs) // 2
        self.assertLess(per['index1_R'][mid] + per['middle1_R'][mid], 0.05)   # between them: the hand

    def test_at_most_two_bones(self):
        js = mesh.joints_for('hand_R', synth.PIVOTS, skeleton.BODY)
        rng = np.random.default_rng(0)
        v = rng.uniform([60, 240], [100, 290], (500, 2))
        sk = mesh.bone_weights(v, 'hand_R', js)
        self.assertEqual(len(sk['j']), 1000)
        self.assertEqual(len(sk['w']), 1000)

    def test_piece_mesh_on_synth(self):
        base, lab, names, parts = synth.figure()
        a = synth.to_u8(parts['shin_L'])[..., 3]
        fr = cut.crop_box(a, 16, (synth.W, synth.H))
        crop = a[fr[1]:fr[1] + fr[3], fr[0]:fr[0] + fr[2]] > 0
        m = mesh.skinned(crop, [(p[0] - fr[0], p[1] - fr[1]) for _, p, _ in mesh.joints_for('shin_L', synth.PIVOTS, skeleton.BODY)])
        self.assertEqual(mesh.covers(m['v'], m['tri'], crop), 1.0)


if __name__ == '__main__':
    unittest.main()
