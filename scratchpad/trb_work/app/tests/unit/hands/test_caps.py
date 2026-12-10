#!/usr/bin/env python3
"""His screen caps (hands/caps.py, H1a): the house defaults and Free will's, an owner's number used as written (Free
will doesn't multiply it), a bad number read as the default, the direction rule's base (Free will left out), and parity
with js/config.js BUDGET and budgetFor once H2 has written the screen numbers there (skipped with a note until then).

    python3 -B tests/unit/hands/test_caps.py
"""
import json
import os
import subprocess
import sys
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, ROOT)
from hands import caps as C  # noqa: E402


def house(caps=None, will='off'):
    return {'switches': {'will': will}, 'hands': {'caps': dict(C.fresh(), **(caps or {}))}}


class Caps(unittest.TestCase):
    def test_the_numbers(self):
        self.assertEqual(C.KEYS, ('looksPerHour', 'looksPerDay', 'sessionLooks', 'sessionMinutes', 'fetchesPerHour', 'fetchKB'))
        self.assertEqual(C.DEFAULTS, {'looksPerHour': 40, 'looksPerDay': 240, 'sessionLooks': 40, 'sessionMinutes': 15,
                                      'fetchesPerHour': 30, 'fetchKB': 64})
        self.assertEqual(C.WILL, {'looksPerHour': 60, 'looksPerDay': 400, 'sessionLooks': 60, 'sessionMinutes': 25,
                                  'fetchesPerHour': 30, 'fetchKB': 64})
        self.assertEqual(C.RANGES, {'looksPerHour': (1, 200), 'looksPerDay': (1, 2000), 'sessionLooks': (5, 200),
                                    'sessionMinutes': (5, 120), 'fetchesPerHour': (1, 600), 'fetchKB': (16, 512)})
        self.assertEqual(C.fresh(), {k: None for k in C.KEYS})
        for k in C.KEYS:
            lo, hi = C.RANGES[k]
            self.assertTrue(lo <= C.DEFAULTS[k] <= hi and lo <= C.WILL[k] <= hi, k)
            self.assertTrue(C.valid(k, lo) and C.valid(k, hi))
            for bad in (lo - 1, hi + 1, float(lo), str(lo), True, None):
                self.assertFalse(C.valid(k, bad), (k, bad))
        self.assertFalse(C.valid('looks', 10))

    def test_effective_with_and_without_free_will(self):
        self.assertEqual(C.effective(house(), False), C.DEFAULTS)
        self.assertEqual(C.effective(house(), True), C.WILL)
        self.assertEqual(C.effective({}, False), C.DEFAULTS, 'no hands block: the house defaults')
        self.assertEqual(C.effective({'hands': None}, True), C.WILL)
        # the owner's number is used as written, Free will on or off
        mine = house({'looksPerHour': 10, 'sessionMinutes': 90, 'fetchKB': 16})
        for will in (False, True):
            e = C.effective(mine, will)
            self.assertEqual((e['looksPerHour'], e['sessionMinutes'], e['fetchKB']), (10, 90, 16))
        self.assertEqual(C.effective(mine, True)['looksPerDay'], 400)
        self.assertEqual(C.effective(mine, False)['looksPerDay'], 240)
        # a number out of range (a hand-edited file) reads as the default
        self.assertEqual(C.effective(house({'looksPerHour': 999, 'sessionLooks': '50'}), False), C.DEFAULTS)
        # the direction rule's base leaves Free will out
        self.assertEqual(C.base(house(will='on')), C.DEFAULTS)
        self.assertEqual(C.base(mine)['looksPerHour'], 10)

    def test_the_house_object_reads_free_will_from_the_house(self):
        h = house({'looksPerDay': 100}, will='on')
        obj = C.init(types.SimpleNamespace(load_house=lambda: h))
        self.assertEqual(obj.now(), dict(C.WILL, looksPerDay=100))
        self.assertEqual(obj.now(house(will='off')), C.DEFAULTS)
        self.assertEqual(C.ROUTES, ())

    def test_parity_with_js_config_budget(self):
        src = os.path.join(ROOT, 'js', 'config.js')
        with open(src, encoding='utf-8') as f:
            text = f.read()
        if 'screenLooksPerHour' not in text:
            self.skipTest('js/config.js BUDGET has no screen numbers yet (H2 writes them); the parity check waits for it')
        code = ("const c = await import(process.argv[1]);"
                "process.stdout.write(JSON.stringify({b: c.BUDGET, f: c.budgetFor(true)}));")
        out = subprocess.run(['node', '--input-type=module', '-e', code, src], capture_output=True, text=True, timeout=60)
        self.assertEqual(out.returncode, 0, out.stderr)
        got = json.loads(out.stdout)
        for k, js in C.JS_NAMES.items():
            self.assertEqual(got['b'].get(js), C.DEFAULTS[k], 'BUDGET.%s is caps.DEFAULTS[%s]' % (js, k))
            self.assertEqual(got['f'].get(js), C.WILL[k], 'budgetFor(true).%s is caps.WILL[%s]' % (js, k))


if __name__ == '__main__':
    unittest.main()
