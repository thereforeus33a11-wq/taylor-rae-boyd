"""The §4.10 runner: the good figure passes all six; a broken item fails on its own line."""
import common  # noqa: F401  (puts canon_tools/checks on the path first)
import json
import os
import re
import unittest

import readiness
from common import args, figure, tmpfile, context


def run(fault=None, *extra):
    out = tmpfile(f'ready_{fault or "good"}_{len(extra)}.json')
    code = readiness.main(args(fault, '--reduced', '--out', out, *extra))
    return code, json.load(open(out))


class TestReadiness(unittest.TestCase):
    def test_good_passes_every_item(self):
        code, rep = run(None, '--poses', os.path.join(figure(), 'poses.json'))
        self.assertEqual(code, 0, rep['failures'][:3])
        self.assertEqual(set(rep['items'].values()), {'PASS'})
        self.assertEqual(len(rep['items']), 7)

    def test_art_mismatch_fails_item_1(self):
        code, rep = run('recomp_uv', '--skip-file')
        self.assertEqual(code, 1)
        self.assertEqual(rep['items']['1 art match'], 'FAIL')
        self.assertEqual(rep['items']['3 joint sweep'], 'PASS')

    def test_hidden_fails_item_2(self):
        code, rep = run('hidden_visible', '--skip-file')
        self.assertEqual(rep['items']['2 hidden parts'], 'FAIL')
        self.assertEqual(rep['items']['1 art match'], 'PASS')

    def test_over_budget_fails_item_6(self):
        code, rep = run('atlas_budget', '--skip-file')
        self.assertEqual(rep['items']['6 atlas budget'], 'FAIL')
        self.assertEqual([k for k, v in rep['items'].items() if v == 'FAIL'], ['6 atlas budget'])

    def test_landmarks_required_at_final(self):
        ctx = context()
        req = {'blocks': ['tmj', 'eyes'], 'landmarks': [{'name': 'L brow'}, {'name': 'Jaw joint (TMJ) pivots', 'block': 'tmj'}]}
        f = readiness.item5_landmarks(ctx, req)
        self.assertFalse([x for x in f if x.get('level') != 'info'])  # stage test: notes only
        ctx.rig.doc['stage'] = 'final'
        lms = ctx.rig.doc['face']['landmarks']
        try:
            f = readiness.item5_landmarks(ctx, req)
            kinds = sorted((x['kind'], x.get('landmark') or x.get('block')) for x in f if x.get('level') != 'info')
            self.assertEqual(kinds, [('missing', 'L brow'), ('missing_block', 'eyes')])  # tmj: its own block counts
            lms['L brow'] = {'inner': [966, 308], 'arch': [997, float('nan')]}
            f = readiness.item5_landmarks(ctx, req)
            self.assertEqual([x['landmark'] for x in f if x['kind'] == 'bad_value'], ['L brow'])
            lms['L brow'] = {'inner': [6, 8], 'arch': [17, 9], 'outer': [[30, 10], [32, 11]]}
            f = readiness.item5_landmarks(ctx, req)
            self.assertFalse([x for x in f if x['kind'] == 'bad_value'])
        finally:
            ctx.rig.doc['stage'] = 'test'
            lms.pop('L brow', None)

    def test_required_names_are_the_spec_rows_verbatim(self):
        spec = open(os.path.join(common.CHECKS, '..', '..', '_work', 'canon', 'docs', 'ARTICULATION_SPEC.md')).read()
        sec = spec[spec.index('### 2.2 '):spec.index('### 2.3 ')]
        want = []
        for line in sec.splitlines():
            if line.startswith('|') and not line.startswith(('|---', '| Landmark')):
                cells = [c.strip() for c in line.strip('|').split('|')]
                if re.match(r'^(R|E)\b', cells[-1]):
                    want.append(cells[0].replace('**', ''))
        req = json.load(open(os.path.join(common.CHECKS, 'landmarks_required.json')))
        self.assertIn('SINGLE SOURCE', req['header'])
        self.assertEqual([e['name'] for e in req['landmarks']], want)


class TestFixtures(unittest.TestCase):
    def test_every_synthetic_rig_is_schema_true(self):
        try:
            import validate_rig2
        except ImportError:
            self.skipTest('canon_tools/validate_rig2.py (W0a) not present')
        import synth
        for fault in (None,) + synth.FAULTS:
            d = figure(fault)
            doc = json.load(open(os.path.join(d, 'rig2.json')))
            self.assertEqual(validate_rig2.validate(doc, root=d), [], fault)


if __name__ == '__main__':
    unittest.main()
