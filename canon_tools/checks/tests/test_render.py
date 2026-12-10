"""The CPU renderer: exact at rest, area-preserving under rotation, the 2x face path, and recomposite."""
import common  # noqa: F401  (puts canon_tools/checks on the path first)
import unittest

import numpy as np

from common import context, fails
from ck_render import warp_piece
from ck_checks import check_recomposite, paste_composite, diffstat


def square_tex(n=20):
    t = np.zeros((n, n, 4), np.float32)
    t[2:-2, 2:-2] = (0.8, 0.4, 0.2, 1.0)
    return t


def lattice(x0, y0, w, h, nx=3, ny=3):
    xs, ys = np.linspace(x0, x0 + w, nx), np.linspace(y0, y0 + h, ny)
    V = np.array([(x, y) for y in ys for x in xs])
    tri = []
    for r in range(ny - 1):
        for c in range(nx - 1):
            a = r * nx + c
            tri += [[a, a + 1, a + nx], [a + 1, a + nx + 1, a + nx]]
    return V, np.array(tri)


class TestWarp(unittest.TestCase):
    def test_identity_is_exact(self):
        t = square_tex()
        V, tri = lattice(0, 0, 20, 20)
        x0, y0, buf = warp_piece(t, V, V + (30, 40), tri, (100, 100))
        self.assertEqual((x0, y0), (30, 40))
        np.testing.assert_allclose(buf, t, atol=1e-5)

    def test_rotation_keeps_area(self):
        t = square_tex(40)
        V, tri = lattice(0, 0, 40, 40, 5, 5)
        c = np.array([20.0, 20.0])
        a = np.radians(30)
        R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        D = (V - c) @ R.T + c + 30
        _, _, buf = warp_piece(t, V, D, tri, (120, 120))
        self.assertAlmostEqual(buf[..., 3].sum() / t[..., 3].sum(), 1.0, delta=0.02)

    def test_scale2_texture(self):
        t = np.zeros((8, 8, 4), np.float32)
        t[..., 3] = 1
        t[:, :4, 0] = 1.0  # left half red at 2x
        V, tri = lattice(0, 0, 4, 4)
        _, _, buf = warp_piece(t, V * 2, V, tri, (10, 10))  # uv at 2x, drawn at 1x
        self.assertEqual(buf.shape[:2], (4, 4))
        np.testing.assert_allclose(buf[:, :2, 0], 1.0)
        np.testing.assert_allclose(buf[:, 2:, 0], 0.0)

    def test_extra_channel_follows_the_texture(self):
        t = square_tex()
        m = np.zeros((20, 20, 1), np.float32)
        m[5:10, 5:10] = 1
        V, tri = lattice(0, 0, 20, 20)
        _, _, buf = warp_piece(t, V, V + 3, tri, (50, 50), m)
        np.testing.assert_array_equal(buf[..., 4] > 0.5, np.pad(m[..., 0] > 0.5, 0))


class TestRecomposite(unittest.TestCase):
    def test_good_figure_reproduces_the_paste_and_its_base(self):
        ctx = context()
        found, F = check_recomposite(ctx, None, ctx.rig.base_image())
        self.assertEqual(fails(found), [])
        mx, n1, n2 = diffstat(F.rgb, ctx.rig.base_image())
        self.assertEqual((mx, n2), (0, 0))

    def test_dressed_rest_matches_paste(self):
        ctx = context()
        found, _ = check_recomposite(ctx, {'pants': 'unfastened', 'tube': 'up'})
        self.assertEqual(fails(found), [])

    def test_shifted_uv_is_caught(self):
        ctx = context('recomp_uv')
        found, _ = check_recomposite(ctx, None)
        self.assertTrue(fails(found, 'recomposite', 'rest_mismatch'))


if __name__ == '__main__':
    unittest.main()
