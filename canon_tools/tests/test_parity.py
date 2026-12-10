"""Python and JS validators agree: same codes at the same paths on every corpus case; same skeleton; same formula
grammar and values."""
import json
import os
import subprocess
import unittest

import common
import formula
import mutations
import skeleton
import validate_rig2

FORMULAS = ['clamp(elbowFlex_R / 145, 0, 1)', 'min(a)', '1 +', 'max(a, b, c) * -2', 'clamp', 'x.y.z', '(a', '3 $ 4',
            'smoothstep(10, 40, kneeFlex_L)', 'step(0.4, AU22_L)', 'abs(a - b) / 2', '.5 * a', 'a / 0', '',
            'min(1, max(0, a))', 'foo(1)', 'a..b', '-(-a)', '2.5e3', 'clamp(a, 0, 1, 2)',
            'AU22_L > 0.4 or AU18_L > 0.4 or (AU17_L > 0.6 and AU24_L > 0)', 'not a and b <= 2', 'a == b', 'a != 0.3',
            'a < b < c', '(' * 32 + 'a' + ')' * 32, '(' * 31 + 'a' + ')' * 31, '-' * 33 + 'a', 'x' * 513, '1 / 0 + a',
            'not not a', 'and', 'a > 0.1 and', 'true', 'false or true', 'true and a > false', 'true(1)']
CH = {'elbowFlex_R': 100.0, 'a': 0.3, 'b': 0.9, 'c': 0.1, 'kneeFlex_L': 25.0, 'AU22_L': 0.5, 'x.y.z': 0.25}


class Parity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rig, _, out = common.synth_rig()
        cls.corpus = mutations.write_corpus(rig, out, os.path.join(common.tmpdir(), 'corpus_parity'))
        man = dict(rigs=[[p, files] for _, _, p, files in cls.corpus], formulas=[[s, CH] for s in FORMULAS],
                   limits=validate_rig2.find_limits())
        cls.limits = common.limits()
        r = subprocess.run(['node', os.path.join(common.HERE, 'parity_run.mjs')], input=json.dumps(man),
                           capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(r.stderr)
        cls.js = json.loads(r.stdout)

    def test_rig_findings_match(self):
        n = 0
        for name, code, path, files in self.corpus:
            py = validate_rig2.validate_path(path, root=os.path.dirname(path) if files else None, limits=self.limits)
            js = self.js['rigs'][path]
            with self.subTest(case=name):
                self.assertEqual(sorted((f['code'], f['path']) for f in py), sorted((f['code'], f['path']) for f in js))
                if code is None:
                    self.assertEqual(py, [])
            n += 1
        self.assertEqual(n, len(mutations.CASES) + 1)

    def test_rig_findings_match_without_limits(self):
        for name, code, path, files in self.corpus:
            py = validate_rig2.validate_path(path, root=None, limits=None)
            js = self.js['rigsNoLimits'][path]
            with self.subTest(case=name):
                self.assertEqual(sorted((f['code'], f['path']) for f in py), sorted((f['code'], f['path']) for f in js))

    def test_skeleton_matches(self):
        self.assertEqual([list(x) for x in skeleton.body_bones()], self.js['skeleton'])

    def test_formulas_match(self):
        for s, (jc, jv) in zip(FORMULAS, self.js['formulas']):
            with self.subTest(expr=s):
                pc = formula.check(s)
                self.assertEqual(pc is None, jc is None)
                if pc is None:
                    self.assertAlmostEqual(formula.evaluate(s, CH), jv, places=12)


if __name__ == '__main__':
    unittest.main()
