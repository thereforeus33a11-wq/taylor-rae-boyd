"""The whole chain on the made-up figure: cut, hidden paint, meshes, weights, garment, atlas, rig2.json, rest
composite rebuilt from the written pages."""
import os
import subprocess
import sys
import unittest

import numpy as np

import common
import atlas2
import formula
import mesh
import pipeline
import validate_rig2
from registry import Registry


class Pipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rig, cls.rep, cls.out = common.synth_rig()
        cls.P = {p['id']: p for p in cls.rig['pieces']}
        for p in cls.rig['pieces']:                       # short names: skin.head -> head, top.band -> top
            if p['id'].startswith('skin.'):
                cls.P[p['id'][5:]] = p
        cls.P['top'] = cls.P['top.band']

    def test_gates(self):
        self.assertTrue(self.rep['gate_cut']['ok'])
        self.assertTrue(self.rep['gate']['ok'])                # after hidden paint: rest unchanged
        self.assertTrue(self.rep['rest_from_pages']['ok'])     # rebuilt from the written atlas pages
        self.assertTrue(self.rep['garment']['gate']['ok'])

    def test_hidden_paint_present(self):
        h = self.rep['hidden']
        self.assertGreater(sum(v['hidden_px'] for v in h.values()), 3000)
        self.assertGreater(h['pelvis']['hidden_px'], 500)      # under the belly and thighs
        self.assertFalse(self.P['mouthInside']['restVisible'])
        self.assertEqual(self.P['mouthInside']['page'], 'face')
        self.assertEqual(self.P['mouthInside']['texScale'], 2)

    def test_overlaps_past_joints(self):
        for pid in ('forearm_R', 'shin_L', 'hand_L', 'head'):
            ov = self.P[pid]['overlaps'][0]
            self.assertEqual(ov['joint'], self.P[pid]['bone'])
            self.assertGreaterEqual(ov['pastPx'], validate_rig2.OVERLAP_MIN_PX)

    def test_skin_weights_at_joints_only(self):
        p = self.P['forearm_R']
        v = np.array(p['mesh']['v']).reshape(-1, 2)
        w = np.array(p['skin']['w']).reshape(-1, 2)
        j = np.array(p['skin']['j']).reshape(-1, 2)
        piv = [np.array(b['pivot']) for b in self.rig['bones'] if b['id'] in ('forearm_R', 'hand_R')]
        d = np.min([np.hypot(*(v - q).T) for q in piv], axis=0)
        self.assertTrue((j[d > 3 * 10 + 1, 1] == -1).all())     # beyond the blend reach: one bone
        self.assertTrue((w[:, 1] > 0).any())

    def test_mesh_denser_at_joints(self):
        p = self.P['shin_R']
        v = np.array(p['mesh']['v']).reshape(-1, 2)
        t = np.array(p['mesh']['tri']).reshape(-1, 3)
        area = mesh.cross(v, t) / 2
        ctr = v[t].mean(1)
        joints = [np.array(b['pivot']) for b in self.rig['bones'] if b['id'] in ('shin_R', 'foot_R')]   # knee, ankle
        dist = np.min([np.hypot(*(ctr - q).T) for q in joints], axis=0)
        self.assertTrue((dist < 10).any() and (dist > 45).any())
        self.assertLess(area[dist < 10].mean() * 4, area[dist > 45].mean())

    def test_outfit_on_its_own_page(self):
        top = self.P['top']
        self.assertEqual(top['page'], 'outfit_top0')
        pg = next(p for p in self.rig['pages'] if p['id'] == 'outfit_top0')
        self.assertEqual(pg['load'], {'worn': 'top'})
        self.assertEqual(self.rig['garments'][0]['pages'], ['outfit_top0'])
        self.assertTrue(atlas2.budget(self.rig['pages'], worn={'top'})['ok'])

    def test_map_and_variant(self):
        m = self.rig['maps'][0]
        self.assertAlmostEqual(formula.evaluate(m['drive'], {'elbowFlex_R': 145}), 1.0)
        self.assertEqual(formula.evaluate(m['drive'], {}), 0.0)
        self.assertEqual(self.rig['variants'][0]['replaces'], ['skin.hand_R'])

    def test_r5_fields_present_and_valid(self):
        P = self.P
        self.assertEqual(P['mouthInside']['clip'], {'stencil': 'mouth'})
        self.assertIn('when', P['mouthInside']['zSwitch'][0])
        self.assertEqual(P['lid.upper_R']['spline'], 'lidUpper_R')
        self.assertEqual(P['lid.upper_R']['mesh']['type'], 'strip')
        self.assertEqual(P['browStud_L']['pin'], {'piece': 'brow_L', 'u': 0.8})
        self.assertEqual(P['foreheadLines']['rides'], 'forehead')
        self.assertEqual(P['forehead']['mesh']['type'], 'lattice')
        deformer = next(b for b in self.rig['bones'] if b['id'] == 'breathBelly')
        self.assertEqual((deformer['axis'], deformer['scale']), ([0.0, -1.0], [1.0, 1.04]))
        self.assertEqual(self.rig['viewSwitches'][0]['view'], 'tq_l')
        self.assertEqual(sorted(self.rig['face']['stencils']), ['eye_L', 'eye_R', 'mouth'])
        self.assertEqual(validate_rig2.validate(self.rig, limits=common.limits()), [])
        # ids are unique across every collection
        ids = [x['id'] for k in ('bones', 'pages', 'garments', 'pieces', 'variants', 'maps', 'viewSwitches') for x in self.rig[k]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_registry_from_rig(self):
        r = Registry()
        for name, b in self.rig['bases'].items():
            r.set_base(name, b['md5'], b['file'])
        for p in self.rig['pieces']:
            r.add_piece(p['id'], p['base']['name'], p['md5'])
        self.assertEqual(r.check_rig(self.rig), [])
        flagged = r.set_base('synthBase', 'e' * 32)
        self.assertEqual(len(flagged), sum(1 for p in self.rig['pieces'] if p['base']['name'] == 'synthBase'))
        self.assertNotIn('top', flagged)

    def test_master_size_pipeline_memory(self):
        # cut_stack (split, hidden paint as crops, both gates) and a mesh, weights and overlaps for each of the 17 parts
        # at 3872 x 5808, in a child process: peak RSS under 2 GB
        import json
        r = subprocess.run([sys.executable, os.path.join(common.HERE, 'big_pipeline.py'), '3872', '5808'],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        rep = json.loads(r.stdout.strip().splitlines()[-1])
        self.assertTrue(rep['gate'], rep)
        self.assertEqual(rep['parts'], 17)
        self.assertGreater(rep['hidden_px'], 0)
        self.assertLess(rep['peak_rss_gb'], 2.0, rep)
        self.assertTrue(rep['all_crops'])
        self.assertLessEqual(rep['layer_crops_mb'], 1.5 * rep['crop_total_mb'])
        print('\n  master-size pipeline: %s' % json.dumps(rep))

    def test_cut_stack_layers_are_crops(self):
        import cut
        import synth
        base, lab, names, parts = synth.figure()
        paint = {n: synth.to_u8(parts[n]) for n in names}
        for pt in (paint, None):
            layers, _ = pipeline.cut_stack(base, lab, names, synth.BG, pt, max_band_frac=synth.BAND_FRAC)
            self.assertTrue(all(isinstance(L, cut.Crop) for L in layers.values()))
        with self.assertRaises(TypeError):
            cut.merge_hidden_crop(np.zeros((synth.H, synth.W, 4), np.uint8), paint[names[0]], [])

    def test_cli(self):
        d = os.path.join(common.tmpdir(), 'cli')
        r = subprocess.run([sys.executable, os.path.join(common.TOOLS, 'pipeline.py'), 'synth', d], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(os.path.exists(os.path.join(d, 'rig2.json')))
        js = common.node('validate_rig2.mjs', os.path.join(d, 'rig2.json'))      # finds the snapshot's limits.json
        self.assertEqual(js.returncode, 0, js.stdout[:300])


if __name__ == '__main__':
    unittest.main()
