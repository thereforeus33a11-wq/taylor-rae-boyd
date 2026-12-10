#!/usr/bin/env python3
"""Quiet hours on the house side (review, M1): serve.py quiet_now against tests/unit/alive/fixtures/quiet_vectors.json,
the same vectors tests/unit/mind/quiet.test.mjs runs through js/life.js inQuietHours, so the two never disagree.

    python3 -B tests/unit/alive/test_quiet.py
"""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402

with open(os.path.join(HERE, 'fixtures', 'quiet_vectors.json'), encoding='utf-8') as f:
    VECTORS = json.load(f)['vectors']
MOD = kit.TS.load_serve('taylor_serve_quiet')


class TestQuiet(unittest.TestCase):
    def test_the_shared_vectors(self):
        self.assertGreaterEqual(len(VECTORS), 20)
        for v in VECTORS:
            hh, mm = (int(x) for x in v['at'].split(':'))
            self.assertIs(MOD.quiet_now(v['house'], kit.local_ms(hh, mm)), v['quiet'], v['why'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
