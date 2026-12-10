"""Combination harness: stack parsing and rules, and every stack of the synthetic wardrobe at rest and in a reduced sweep."""
import common  # noqa: F401  (puts canon_tools/checks on the path first)
import json
import os
import unittest

import combos
from common import context, fails, args, figure, tmpfile


class TestParse(unittest.TestCase):
    def setUp(self):
        self.rig = context().rig

    def test_default_style_is_the_first_state(self):
        st, bad = combos.parse_stack(self.rig, {'garments': ['pants', {'id': 'tube', 'style': 'up'}]})
        self.assertEqual(st, {'pants': 'fastened', 'tube': 'up'})
        self.assertEqual(bad, [])

    def test_bad_input(self):
        _, bad = combos.parse_stack(self.rig, {'garments': ['socks']})
        self.assertIn('unknown garment socks', bad)
        _, bad = combos.parse_stack(self.rig, {'garments': [{'id': 'pants', 'style': 'rolled'}]})
        self.assertTrue(bad[0].startswith('garment pants has no style rolled'))
        _, bad = combos.parse_stack(self.rig, {'garments': ['pants', 'pants']})
        self.assertIn('garment pants listed twice', bad)

    def test_worn_with(self):
        self.rig.garments['tube']['wornWith'] = ['pants']
        try:
            _, bad = combos.parse_stack(self.rig, {'garments': ['tube']})
            self.assertEqual(bad, ['tube cannot be worn without pants'])
            _, bad = combos.parse_stack(self.rig, {'garments': ['tube', 'pants']})
            self.assertEqual(bad, [])
        finally:
            self.rig.garments['tube']['wornWith'] = []

    def test_empty_stack_is_nude(self):
        self.assertEqual(combos.parse_stack(self.rig, {'garments': []}), ({}, []))


class TestRun(unittest.TestCase):
    def test_every_synthetic_stack_passes(self):
        d = figure()
        doc = json.load(open(os.path.join(d, 'stacks.json')))
        doc['poses'] = os.path.join(d, 'poses.json')
        p = tmpfile('stacks_good.json', doc)
        out = tmpfile('combos_good_report.json')
        self.assertEqual(combos.main(args(None, '--stacks', p, '--out', out)), 0)
        rep = json.load(open(out))
        self.assertEqual(set(rep['per_stack']), {'nude', 'pantsOnly', 'pantsOpen', 'full', 'fullOpenTubeUp'})
        self.assertGreater(rep['stats']['frames'], 300)

    def test_reference_and_invalid_stacks(self):
        d = figure()
        doc = {'stacks': [{'name': 'nudeRef', 'garments': [], 'reference': 'bases/synth_nude.png'},
                          {'name': 'dressedVsNudeRef', 'garments': ['pants'], 'reference': 'bases/synth_nude.png'},
                          {'name': 'absRef', 'garments': [], 'reference': os.path.join(d, 'bases', 'synth_nude.png')},
                          {'name': 'escRef', 'garments': [], 'reference': os.path.join('..', os.path.basename(figure('gap_elbow')),
                                                                                       'bases', 'synth_nude.png')},
                          {'name': 'bad', 'garments': ['hat']}],
               'sweep': {'reduced': True, 'channels': ['elbowFlex_R']}}
        p = tmpfile('stacks_ref.json', doc)
        out = tmpfile('combos_ref_report.json')
        self.assertEqual(combos.main(args(None, '--stacks', p, '--refs', d, '--out', out)), 1)
        with open(out) as f:
            rep = json.load(f)
        self.assertEqual(rep['per_stack']['nudeRef'], 0)
        self.assertEqual(rep['rules'], 'v1 wardrobe rules only; the v2 combination test is W0c')
        by = {}
        for f in rep['failures']:
            by.setdefault(f['stack'], set()).add(f['kind'])
        self.assertIn('art_mismatch', by['dressedVsNudeRef'])
        self.assertEqual(by['absRef'], {'invalid'})   # absolute paths are refused
        self.assertEqual(by['escRef'], {'invalid'})   # so are paths that leave the refs folder
        self.assertEqual(by['bad'], {'invalid'})

    def test_a_broken_garment_fails_only_its_stacks(self):
        d = figure('poke_tube')
        doc = json.load(open(os.path.join(d, 'stacks.json')))
        doc['sweep'] = {'reduced': True, 'channels': ['trunkSide']}
        p = tmpfile('stacks_poke.json', doc)
        out = tmpfile('combos_poke_report.json')
        self.assertEqual(combos.main(args('poke_tube', '--stacks', p, '--out', out)), 1)
        per = json.load(open(out))['per_stack']
        self.assertEqual(per['nude'], 0)
        self.assertEqual(per['pantsOnly'], 0)
        self.assertGreater(per['full'], 0)
        self.assertEqual(per['fullOpenTubeUp'], 0)  # the fault is in the tube's `down` state only


if __name__ == '__main__':
    unittest.main()
