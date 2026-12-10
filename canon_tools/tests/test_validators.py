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

    def findings(self, path, files):
        rig = common.load_json(path)
        return validate_rig2.validate(rig, root=os.path.dirname(path) if files else None)

    def test_clean_passes_with_files(self):
        self.assertEqual(validate_rig2.validate(self.rig, root=self.out), [])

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
