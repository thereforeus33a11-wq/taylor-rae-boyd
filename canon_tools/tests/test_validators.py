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
        rig = common.load_json(path)
        return validate_rig2.validate(rig, root=os.path.dirname(path) if files else None, limits=self.limits)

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

    def test_shape_cases_agree_with_jsonschema(self):
        v = jsonschema.Draft202012Validator(self.schema)
        for name, code, path, files in self.corpus:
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
                f = validate_rig2.validate(common.load_json(path), limits=None)
                self.assertNotIn('E_CHANNEL', {x['code'] for x in f})

    def test_rig_uses_r0_names(self):
        known, levels = validate_rig2.limit_names(self.limits)
        used = [p['zSwitch'][0]['channel'] for p in self.rig['pieces'] if 'zSwitch' in p]
        used += [v['channel'] for v in self.rig['variants']] + list(self.rig['views']['front']['pArt'])
        self.assertTrue(used and all(u in known for u in used), used)
        import skeleton
        self.assertTrue(all(b in skeleton.BODY for b in levels))

    def test_side_view_garment_page_is_valid(self):
        import copy
        r = copy.deepcopy(self.rig)
        r['views']['side_r'] = dict(r['views']['front'])
        top = next(p for p in r['pieces'] if p['id'] == 'top')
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
