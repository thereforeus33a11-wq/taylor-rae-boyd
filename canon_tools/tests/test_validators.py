"""The Python validator on the clean synthetic rig and on each broken case; the JSON schema agrees on structure."""
import json
import os
import unittest

import jsonschema

import common
import mutations
import validate_rig2


class Validators(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rig, cls.rep, cls.out = common.synth_rig()
        cls.corpus = mutations.write_corpus(cls.rig, cls.out, os.path.join(common.tmpdir(), 'corpus'))
        cls.schema = common.load_json(validate_rig2.SCHEMA_PATH)
        cls.limits = common.limits()

    def findings(self, path, files):
        return validate_rig2.validate_path(path, root=os.path.dirname(path) if files else None, limits=self.limits)

    def test_clean_passes_with_files(self):
        self.assertEqual(validate_rig2.validate(self.rig, root=self.out, limits=self.limits), [])

    def test_clean_passes_jsonschema(self):
        jsonschema.Draft202012Validator(self.schema).validate(self.rig)

    def test_each_case_caught(self):
        for name, code, path, files in self.corpus:
            if code is None:
                continue
            with self.subTest(case=name):
                f = self.findings(path, files)
                self.assertIn(code, {x['code'] for x in f}, json.dumps(f)[:400])

    def test_each_case_exact(self):
        # every case's findings are exactly the frozen (code, path) set: nothing missed, nothing over-flagged
        want = common.load_json(os.path.join(common.HERE, 'corpus_expected.json'))
        self.assertEqual(sorted(want), sorted(n for n, _, _, _ in self.corpus))
        for name, code, path, files in self.corpus:
            with self.subTest(case=name):
                got = sorted([x['code'], x['path']] for x in self.findings(path, files))
                self.assertEqual(got, want[name])

    def test_non_finite_numbers_in_memory(self):
        import copy
        for where in ('w', 'pivot'):
            r = copy.deepcopy(self.rig)
            if where == 'w':
                r['pieces'][0]['skin']['w'][0] = float('nan')
                path = 'pieces[0].skin.w[0]'
            else:
                r['bones'][4]['pivot'][0] = float('inf')
                path = 'bones[4].pivot[0]'
            f = validate_rig2.validate(r, limits=self.limits)
            self.assertEqual([(x['code'], x['path']) for x in f], [('E_SHAPE', path)])
        with self.assertRaises(ValueError):
            validate_rig2.loads('{"a": NaN}')

    def test_landmark_forms(self):
        import copy
        lm = self.rig['face']['landmarks']
        self.assertEqual(len(lm['noseTip']), 2)                      # one point
        self.assertEqual(len(lm['mouthCorners']), 2)                 # a short set
        self.assertEqual(sorted(lm['brow']), ['L', 'R'])             # sided, 3 points each
        self.assertEqual(sorted(lm['earLobe']), ['R'])               # sided, one side
        r = copy.deepcopy(self.rig)
        r['face']['landmarks']['nasolabialFold']['L'][1][0] = float('inf')
        f = validate_rig2.validate(r, limits=self.limits)
        self.assertEqual([(x['code'], x['path']) for x in f], [('E_SHAPE', 'face.landmarks.nasolabialFold')])
        r['face']['landmarks']['nasolabialFold']['L'][1][0] = 1.0
        r['face']['landmarks']['extra'] = {'L': [[1.0, 2.0], [3.0, 4.0]], 'R': [5.0, 6.0]}
        self.assertEqual(validate_rig2.validate(r, limits=self.limits), [])

    def test_shape_cases_agree_with_jsonschema(self):
        v = jsonschema.Draft202012Validator(self.schema)
        for name, code, path, files in self.corpus:
            with open(path) as fh:
                try:
                    validate_rig2.loads(fh.read())
                except ValueError:
                    continue                               # not strict JSON (NaN, Infinity): refused before any schema
            rig = common.load_json(path)
            ours = any(x['code'] == 'E_SHAPE' for x in validate_rig2.validate(rig, root=None))
            theirs = not v.is_valid(rig)
            with self.subTest(case=name):
                self.assertEqual(ours, theirs)

    def test_every_code_has_a_case(self):
        with open(os.path.join(common.TOOLS, 'SCHEMA.md')) as fh:
            doc = fh.read()
        import re
        codes = set(re.findall(r'`(E_[A-Z0-9_]+)`', doc))
        covered = {c for _, c, _, _ in mutations.CASES}
        self.assertEqual(codes - covered, set())

    def test_channels_form_only_without_limits(self):
        for name, code, path, files in self.corpus:
            if code != 'E_CHANNEL':
                continue
            with self.subTest(case=name):
                f = validate_rig2.validate_path(path, limits=None)
                self.assertNotIn('E_CHANNEL', {x['code'] for x in f})

    def test_rig_uses_r0_names(self):
        known, levels = validate_rig2.limit_names(self.limits)
        used = [sw['channel'] for p in self.rig['pieces'] for sw in p.get('zSwitch', []) if 'channel' in sw]
        used += [v['channel'] for v in self.rig['variants']] + list(self.rig['views']['front']['pArt'])
        self.assertTrue(used and all(u in known for u in used), used)
        import skeleton
        self.assertTrue(all(b in skeleton.BODY for b in levels))

    def test_side_view_garment_page_is_valid(self):
        import copy
        r = copy.deepcopy(self.rig)
        r['views']['side_r'] = dict(r['views']['front'])
        top = next(p for p in r['pieces'] if p['id'] == 'top.band')
        top['view'] = 'side_r'
        pg = next(p for p in r['pages'] if p['id'] == top['page'])
        pg['load'] = {'worn': 'top', 'view': 'side_r'}
        pg['view'] = 'side_r'
        self.assertEqual(validate_rig2.validate(r, limits=self.limits), [])
        d = os.path.join(common.tmpdir(), 'side_ok')
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, 'rig2.json'), 'w') as f:
            json.dump(r, f)
        js = common.node('validate_rig2.mjs', os.path.join(d, 'rig2.json'), '--no-files')
        self.assertEqual(js.returncode, 0, js.stdout[:300])
        pg['load'] = {'worn': 'top'}                      # a front-loaded page holding a side piece
        self.assertIn('E_PAGE_LOAD', {x['code'] for x in validate_rig2.validate(r, limits=self.limits)})

    def test_cli(self):
        import subprocess
        import sys
        r = subprocess.run([sys.executable, os.path.join(common.TOOLS, 'validate_rig2.py'), os.path.join(self.out, 'rig2.json')],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)
        bad = next(p for n, _, p, _ in self.corpus if n == 'z_dup')
        r = subprocess.run([sys.executable, os.path.join(common.TOOLS, 'validate_rig2.py'), bad, '--no-files'], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)


if __name__ == '__main__':
    unittest.main()
