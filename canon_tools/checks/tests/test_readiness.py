"""The §4.10 runner: the good figure passes every line on a full run; a broken item fails on its own line; at stage final
nothing fails open."""
import common  # noqa: F401  (puts canon_tools/checks on the path first)
import json
import os
import re
import unittest

import readiness
from common import args, figure, tmpfile, context


def run(fault=None, *extra, reduced=True):
    out = tmpfile(f'ready_{fault or "good"}_{len(extra)}_{reduced}.json')
    code = readiness.main(args(fault, *(['--reduced'] if reduced else []), '--out', out, *extra))
    with open(out) as f:
        return code, json.load(f)


class TestReadiness(unittest.TestCase):
    def test_good_passes_every_item_full_run(self):
        code, rep = run(None, '--poses', os.path.join(figure(), 'poses.json'), reduced=False)
        self.assertEqual(code, 0, rep['failures'][:3])
        self.assertEqual(set(rep['items'].values()), {'PASS'})
        self.assertEqual(len(rep['items']), 8)  # the run's mode, then items 0-6
        m = rep['mode']
        self.assertEqual((m['reduced'], m['step_deg'], m['governor']), (False, 5.0, 'R0'))
        self.assertEqual(len(m['limits_js_md5']), 32)
        self.assertEqual(m['settings']['px']['joint_rmax_mm'], 40.0)  # 100 mm at 0.4 px/mm

    def test_item_4_keeps_every_dressed_finding(self):
        # a dressed sweep's draw-order failure (not poke) must reach item 4
        code, rep = run('late_switch', '--skip-file')
        self.assertEqual(rep['items']['4 outfits'], 'FAIL')
        kinds = {(f['check'], f['kind']) for f in rep['failures'] if f['item'] == '4 outfits'}
        self.assertIn(('zorder', 'wrong_order'), kinds)

    def test_stage_final_never_fails_open(self):
        import copy
        d = figure()
        doc = json.load(open(os.path.join(d, 'rig2.json')))
        doc = copy.deepcopy(doc)
        doc['stage'] = 'final'
        doc['bases']['synth_nude']['file'] = 'bases/missing.png'
        p = os.path.join(d, 'rig2_final_test.json')
        with open(p, 'w') as f:
            json.dump(doc, f)
        out = tmpfile('ready_final.json')
        try:
            readiness.main(['--rig', p, '--limits', os.path.join(d, 'limits.json'), '--reduced', '--skip-file',
                            '--governor', 'lite', '--quiet', '--out', out])
            with open(out) as f:
                rep = json.load(f)
        finally:
            os.remove(p)
        mode = {f['kind'] for f in rep['failures'] if f['check'] == 'mode'}
        self.assertEqual(mode, {'reduced', 'skip_file'})  # lite was asked for, not a fallback
        self.assertIn(('art', 'no_base'), {(f['check'], f['kind']) for f in rep['failures']})
        self.assertIn(('drive', 'missing'), {(f['check'], f['kind']) for f in rep['failures']})
        self.assertEqual(rep['items']['mode'], 'FAIL')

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
        self.assertEqual(rep['items']['6 atlas budget'], 'FAIL')  # atlas2's own caps (96 / 24 MB)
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
            with open(os.path.join(d, 'rig2.json')) as f:
                doc = json.load(f)
            with open(os.path.join(d, 'limits.json')) as f:
                lim = json.load(f)
            self.assertEqual(validate_rig2.validate(doc, root=d, limits=lim), [], fault)
            ids = [p['id'] for p in doc['pieces']]
            self.assertTrue(all(i.startswith(('skin.', 'tube.', 'pants.')) for i in ids), fault)
            self.assertFalse(set(ids) & {b['id'] for b in doc['bones']} & {g['id'] for g in doc['garments']})


if __name__ == '__main__':
    unittest.main()
