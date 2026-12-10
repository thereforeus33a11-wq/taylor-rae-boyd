"""CUT: split, unmix over a known base, the recomposite gate, hidden paint, joint overlaps (synthetic figure)."""
import os
import unittest

import numpy as np

import common
import cut
import synth


class Cut(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base, cls.lab, cls.names, cls.parts = synth.figure()
        cls.layers, cls.st = cut.split_labels(cls.base, cls.lab, cls.names, synth.BG, max_band_frac=synth.BAND_FRAC)

    def stack(self, layers=None):
        L = layers or self.layers
        return [L[n] for n in self.names]

    def test_split_recomposites_exactly(self):
        g = cut.gate(self.stack(), synth.BG, self.base)
        self.assertTrue(g['ok'], g)
        self.assertEqual(g['float']['max_abs_diff'], 0)
        self.assertEqual(g['gpu']['px_off_by_2_or_more'], 0)
        self.assertGreater(self.st['soft_px'], 500)       # soft edges really are soft

    def test_alpha_close_to_truth(self):
        errs = []
        for i, n in enumerate(self.names):
            ta = self.parts[n][..., 3]
            got = self.layers[n][..., 3] / 255.0
            m = (ta > 0.02) & (ta < 0.98) & (self.lab == i)
            if m.any():
                errs.append(np.abs(ta[m] - got[m]).mean())
        self.assertLess(np.mean(errs), 0.08)

    def test_lower_part_continues_under_soft_edge(self):
        # wherever two layers overlap, the bottom one is opaque: the lower part continues under the upper's soft edge
        A = np.stack([self.layers[n][..., 3] for n in self.names])           # back to front
        two = (A > 0).sum(0) >= 2
        self.assertGreater(two.sum(), 300)
        first = np.argmax(A > 0, axis=0)
        bottom = np.take_along_axis(A, first[None], 0)[0]
        self.assertTrue((bottom[two] == 255).all())

    def test_colour_zeroed_under_clear(self):
        for n in self.names:
            a = self.layers[n]
            self.assertFalse(a[a[..., 3] == 0, :3].any())

    def test_gate_fails_closed(self):
        bad = dict(self.layers)
        t = bad['chest'].copy()
        ys, xs = np.nonzero((t[..., 3] == 255) & (self.lab == self.names.index('chest')) & (self.st is not None))
        t[ys[0], xs[0], 0] = (int(t[ys[0], xs[0], 0]) + 3) % 256
        bad['chest'] = t
        g = cut.gate(self.stack(bad), synth.BG, self.base)
        self.assertFalse(g['ok'])
        self.assertEqual(g['float']['px_off_by_2_or_more'], 1)

    def test_gate_one_level_passes(self):
        bad = dict(self.layers)
        t = bad['head'].copy()
        ys, xs = np.nonzero((t[..., 3] == 255) & (self.lab == self.names.index('head')))
        t[ys[0], xs[0], 1] = min(255, int(t[ys[0], xs[0], 1]) + 1)
        bad['head'] = t
        g = cut.gate(self.stack(bad), synth.BG, self.base)
        self.assertTrue(g['ok'])
        self.assertEqual(g['float']['px_off_by_1'], 1)

    def test_unmix_over_known_base(self):
        dressed, ta, mask = synth.garment(self.base)
        L, st = cut.unmix_over_known(dressed, self.base, mask)
        g = cut.gate([L], self.base, dressed)
        self.assertTrue(g['ok'], g)
        self.assertEqual(st['unexplained_px'], 0)
        m = (ta > 0.02) & (ta < 0.98)
        self.assertLess(np.abs(ta[m] - L[..., 3][m] / 255.0).max(), 0.02)
        self.assertTrue((L[..., 3][ta == 0] == 0).all())

    def test_hidden_paint_kept_only_where_covered(self):
        cutl = self.stack()
        i = self.names.index('upperArm_R')
        paint = synth.to_u8(self.parts['upperArm_R'])
        merged, st = cut.merge_hidden(cutl[i], paint, cut.cover_above(cutl, i))
        self.assertGreater(st['hidden_px'], 0)
        layers = list(cutl)
        layers[i] = merged
        self.assertTrue(cut.gate(layers, synth.BG, self.base)['ok'])
        # a paint that adds pixels in the open is refused there and counted
        loud = paint.copy()
        loud[5:15, 5:15] = (255, 0, 0, 255)
        merged2, st2 = cut.merge_hidden(cutl[i], loud, cut.cover_above(cutl, i))
        self.assertGreaterEqual(st2['leak_px'], 100)
        self.assertFalse(merged2[5:15, 5:15, 3].any())

    def test_hidden_report(self):
        layers = dict(self.layers)
        hid = np.zeros_like(layers['head'])
        hid[40:50, 150:170] = (90, 30, 40, 255)
        layers['mouth'] = hid
        names = self.names + ['mouth']
        rep = cut.hidden_report(layers, names, {'mouth': False})
        self.assertTrue(rep['mouth']['present'])
        self.assertFalse(rep['mouth']['rest_visible'])
        self.assertGreater(rep['head']['shows_px'], 0)
        g = cut.gate([layers[n] for n in names if n != 'mouth'], synth.BG, self.base)
        self.assertTrue(g['ok'])

    def test_joint_overlap(self):
        a = np.zeros((100, 100), np.uint8)
        a[40:90, 45:55] = 255                      # a limb from y 40 down; joint pivot at y 50
        self.assertAlmostEqual(cut.joint_overlap(a, (50, 50), (0, -1)), 9.5)
        self.assertEqual(cut.joint_overlap(a, (50, 30), (0, -1)), 0.0)

    def test_crop_box_whole_cells_inside_frame(self):
        a = np.zeros((100, 120), np.uint8)
        a[90:99, 100:119] = 255
        fr = cut.crop_box(a, 16, (120, 100))
        self.assertEqual(fr[2] % 16, 0)
        self.assertEqual(fr[3] % 16, 0)
        self.assertLessEqual(fr[0] + fr[2], 120)
        self.assertLessEqual(fr[1] + fr[3], 100)
        self.assertTrue(fr[0] <= 99 and fr[1] <= 89)


class Fixes(unittest.TestCase):
    def test_master_size_memory(self):
        # the master is 3872 x 5806-5808; the old split kept 2 frame-sized float64 fields per part and was
        # OOM-killed at 13.55 GB. Run in a child process and read its peak RSS.
        import json
        import subprocess
        import sys
        r = subprocess.run([sys.executable, os.path.join(common.HERE, 'big_split.py'), '3872', '5806'],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        rep = json.loads(r.stdout.strip().splitlines()[-1])
        self.assertTrue(rep['ok'], rep)
        self.assertLess(rep['peak_rss_gb'], 6.0, rep)
        # O(band + largest part crop): the colour fields only ever cover one part's band crop
        self.assertLess(rep['stats']['largest_field_crop_px'], 3872 * 5806 // 4)
        print('\n  master-size split: %s' % json.dumps(rep))

    def test_crop_mode_matches_full(self):
        base, lab, names, _ = synth.figure()
        full, _ = cut.split_labels(base, lab, names, synth.BG, max_band_frac=synth.BAND_FRAC)
        crops, _ = cut.split_labels(base, lab, names, synth.BG, crop=True, max_band_frac=synth.BAND_FRAC)
        for n in names:
            self.assertTrue(np.array_equal(crops[n].full(), full[n]), n)
        self.assertTrue(cut.gate([crops[n] for n in names], synth.BG, base)['ok'])

    def test_unmix_rim_never_holes(self):
        # a garment whose own rim matches the base colour exactly still covers its whole mask
        base = np.full((40, 40, 3), 120, np.uint8)
        dressed = base.copy()
        mask = np.zeros((40, 40), bool)
        mask[10:30, 10:30] = True
        dressed[12:28, 12:28] = (30, 60, 200)          # the rim ring (2 px) is the base colour
        L, st = cut.unmix_over_known(dressed, base, mask)
        self.assertTrue((L[..., 3][mask] >= 1).all())
        self.assertTrue(cut.gate([L], base, dressed)['ok'])

    def test_solve_alpha_raises(self):
        import unittest.mock as um
        with um.patch.object(np, 'round', side_effect=lambda x, *a, **k: x * 0 + 999):
            with self.assertRaises(cut.CutError):
                cut.solve_alpha(np.array([[10.0, 10, 10]]), np.array([[200.0, 200, 200]]), np.array([[0.0, 0, 0]]))
        self.assertTrue(issubclass(cut.CutError, ValueError))

    def test_labels_out_of_range(self):
        with self.assertRaises(cut.CutError):
            cut.split_labels(np.zeros((4, 4, 3), np.uint8), np.full((4, 4), 3, np.int32), ['a'], (0, 0, 0))


class Round2(unittest.TestCase):
    def test_noisy_labels_fail_fast(self):
        # 30% of the figure's pixels relabelled at random: the band explodes; refuse in seconds, not minutes
        import time
        rng = np.random.default_rng(0)
        H, W = 1200, 900
        base = rng.integers(0, 256, (H, W, 3), dtype=np.uint8)
        lab = np.full((H, W), -1, np.int32)
        lab[100:1100, 100:800] = 0
        noisy = (lab == 0) & (rng.random((H, W)) < 0.30)
        lab[noisy] = rng.integers(1, 17, int(noisy.sum()))
        t = time.time()
        with self.assertRaises(cut.CutError) as cm:
            cut.split_labels(base, lab, ['p%d' % i for i in range(17)], (0, 0, 0))
        self.assertLess(time.time() - t, 10)
        msg = str(cm.exception)
        self.assertIn('max_band_frac 0.10', msg)
        self.assertIn('of the figure (700000 px)', msg)

    def test_band_guard_is_settable(self):
        base, lab, names, _ = synth.figure()
        with self.assertRaises(cut.CutError):
            cut.split_labels(base, lab, names, synth.BG)                  # 17% band on the tiny figure
        _, st = cut.split_labels(base, lab, names, synth.BG, max_band_frac=0.2)
        self.assertEqual(st['max_band_frac'], 0.2)
        self.assertLess(st['band_px'], 0.2 * st['figure_px'])

    def test_halo_dist_in_report(self):
        import pipeline
        base, lab, names, _ = synth.figure()
        _, rep = pipeline.cut_stack(base, lab, names, synth.BG, None, halo_dist=24, max_band_frac=synth.BAND_FRAC)
        self.assertEqual(rep['split']['halo_dist'], 24)

    def test_merge_hidden_crop_matches_full(self):
        base, lab, names, parts = synth.figure()
        full, _ = cut.split_labels(base, lab, names, synth.BG, max_band_frac=synth.BAND_FRAC)
        crops, _ = cut.split_labels(base, lab, names, synth.BG, crop=True, max_band_frac=synth.BAND_FRAC)
        cutl = [full[n] for n in names]
        cropl = [crops[n] for n in names]
        for n in ('pelvis', 'upperArm_R', 'thigh_L'):
            i = names.index(n)
            paint = synth.to_u8(parts[n])
            want, s1 = cut.merge_hidden(full[n], paint, cut.cover_above(cutl, i))
            got, s2 = cut.merge_hidden_crop(crops[n], cut.as_crop(paint), cropl[i + 1:])
            self.assertTrue(np.array_equal(got.full(), want), n)
            self.assertEqual(s1, s2)


class Round3(unittest.TestCase):
    def test_band_px_cap_guard(self):
        # the backdrop dodge: a frame-filling backdrop part makes a big band a small share of the figure
        fig = 3872 * 5808
        cut.band_guard(2050000, fig, 0.10)                       # about 9.1%, 2.05 M px: passes
        with self.assertRaises(cut.CutError) as cm:
            cut.band_guard(3100000, fig, 0.20)                   # 13.8% is under a 0.20 share, but over 3 M px
        self.assertIn('max_band_px 3000000', str(cm.exception))
        with self.assertRaises(cut.CutError):
            cut.band_guard(2050000, fig, 0.05)                   # the share cap still fires on its own
        cut.band_guard(3100000, fig, 0.20, max_band_px=4000000)  # settable

    def test_band_px_cap_in_split(self):
        # a master-size frame filled by a backdrop part, with a 1-px striped block of 3.1 M px in front
        import time
        H, W = 5808, 3872
        lab = np.zeros((H, W), np.int32)
        s = 1761                                                 # 1761^2 = 3.10 M px, all band
        lab[100:100 + s, 100:100 + s] = 1 + (np.arange(s)[None, :] % 2)
        base = np.zeros((H, W, 3), np.uint8)
        t = time.time()
        with self.assertRaises(cut.CutError) as cm:
            cut.split_labels(base, lab, ['backdrop', 'a', 'b'], (0, 0, 0), max_band_frac=0.20)
        self.assertIn('max_band_px', str(cm.exception))
        self.assertLess(time.time() - t, 30)

    def test_unmix_noisy_mask_refused(self):
        rng = np.random.default_rng(1)
        base = rng.integers(0, 256, (300, 300, 3), dtype=np.uint8)
        dressed = base.copy()
        mask = np.zeros((300, 300), bool)
        mask[50:250, 50:250] = rng.random((200, 200)) < 0.3      # a speckled, noisy garment mask
        dressed[mask] = (20, 40, 200)
        with self.assertRaises(cut.CutError) as cm:
            cut.unmix_over_known(dressed, base, mask)
        self.assertIn('the garment mask is too noisy', str(cm.exception))
        self.assertNotIn('label map', str(cm.exception))
        # a thin strap (17 px) is a real garment and passes the 0.5 default
        strap = np.zeros((300, 300), bool)
        strap[20:280, 140:157] = True
        d2 = base.copy()
        d2[strap] = (20, 40, 200)
        L, st = cut.unmix_over_known(d2, base, strap)
        self.assertTrue(cut.gate([L], base, d2)['ok'])


class Round4(unittest.TestCase):
    def test_max_parts_warns_not_refuses(self):
        import warnings
        base, lab, names, _ = synth.figure()
        with self.assertWarns(cut.CutWarning) as cm:
            layers, st = cut.split_labels(base, lab, names, synth.BG, max_band_frac=synth.BAND_FRAC, max_parts=10)
        self.assertIn('17 parts is over max_parts 10', str(cm.warning))
        self.assertEqual((st['parts'], st['max_parts']), (17, 10))
        self.assertTrue(cut.gate([layers[n] for n in names], synth.BG, base)['ok'])   # the cut still runs
        with warnings.catch_warnings():
            warnings.simplefilter('error', cut.CutWarning)
            cut.split_labels(base, lab, names, synth.BG, max_band_frac=synth.BAND_FRAC)  # 17 < 1000: no warning
        self.assertEqual(cut.MAX_PARTS, 1000)

    def test_label_map_message(self):
        with self.assertRaises(cut.CutError) as cm:
            cut.band_guard(10, 20, 0.1)
        self.assertIn('the label map is too noisy', str(cm.exception))


class CutCli(unittest.TestCase):
    def test_split_unmix_gate(self):
        import json
        import os
        import subprocess
        import sys
        from PIL import Image
        d = os.path.join(common.tmpdir(), 'cutcli')
        os.makedirs(d, exist_ok=True)
        base, lab, names, _ = synth.figure()
        Image.fromarray(base).save(os.path.join(d, 'base.png'))
        np.save(os.path.join(d, 'labels.npy'), lab)
        with open(os.path.join(d, 'names.json'), 'w') as f:
            json.dump(names, f)
        run = lambda *a: subprocess.run([sys.executable, os.path.join(common.TOOLS, 'cut.py')] + list(a), capture_output=True, text=True)
        r = run('split', '--base', os.path.join(d, 'base.png'), '--labels', os.path.join(d, 'labels.npy'),
                '--names', os.path.join(d, 'names.json'), '--bg', '201,201,203', '--out', os.path.join(d, 'layers'))
        self.assertEqual(r.returncode, 1, r.stderr)              # the tiny figure's band is over the 0.10 default
        r = run('split', '--base', os.path.join(d, 'base.png'), '--labels', os.path.join(d, 'labels.npy'),
                '--names', os.path.join(d, 'names.json'), '--bg', '201,201,203', '--out', os.path.join(d, 'layers'),
                '--max-band-frac', '0.25', '--halo-dist', '20')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)['stats']['halo_dist'], 20)
        r = run('gate', '--ref', os.path.join(d, 'base.png'), '--bg', '201,201,203',
                *[os.path.join(d, 'layers', n + '.png') for n in names])
        self.assertEqual(r.returncode, 0, r.stdout)
        r = run('gate', '--ref', os.path.join(d, 'base.png'), '--bg', '201,201,203',
                *[os.path.join(d, 'layers', n + '.png') for n in names[:-1]])
        self.assertEqual(r.returncode, 1)                     # head left out: fails closed
        dressed, _, mask = synth.garment(base)
        Image.fromarray(dressed).save(os.path.join(d, 'dressed.png'))
        Image.fromarray((mask * 255).astype(np.uint8)).save(os.path.join(d, 'mask.png'))
        r = run('unmix', '--dressed', os.path.join(d, 'dressed.png'), '--under', os.path.join(d, 'base.png'),
                '--mask', os.path.join(d, 'mask.png'), '--out', os.path.join(d, 'top.png'))
        self.assertEqual(r.returncode, 0, r.stderr)
        # gate needs exactly one of --bg and --under
        r = run('gate', '--ref', os.path.join(d, 'base.png'), os.path.join(d, 'top.png'))
        self.assertEqual(r.returncode, 2)
        r = run('gate', '--ref', os.path.join(d, 'base.png'), '--bg', '1,2,3', '--under', os.path.join(d, 'base.png'),
                os.path.join(d, 'top.png'))
        self.assertEqual(r.returncode, 2)
        # part names that could write outside --out are refused before anything is written
        for bad in (['../evil'] + names[1:], ['Head'] + names[1:], ['a/b'] + names[1:], [names[0]] * len(names)):
            with open(os.path.join(d, 'bad.json'), 'w') as f:
                json.dump(bad, f)
            r = run('split', '--base', os.path.join(d, 'base.png'), '--labels', os.path.join(d, 'labels.npy'),
                    '--names', os.path.join(d, 'bad.json'), '--bg', '201,201,203', '--out', os.path.join(d, 'badout'))
            self.assertEqual(r.returncode, 2, bad[:1])
            self.assertFalse(os.path.exists(os.path.join(d, 'badout')))
        self.assertFalse(os.path.exists(os.path.join(d, 'evil.png')))


if __name__ == '__main__':
    unittest.main()
