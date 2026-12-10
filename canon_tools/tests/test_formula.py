import unittest

import common  # noqa: F401
import formula


class Formula(unittest.TestCase):
    def test_parses(self):
        for s in ['clamp(elbow_R.flex / 145, 0, 1)', '0.5', 'a+b*c', '-(a)', 'max(a, b, c)', 'smoothstep(10, 40, knee_L.flex)',
                  'step(0.4, lips.funnel) * 1', 'min(1, abs(x - 2))']:
            self.assertIsNone(formula.check(s), s)

    def test_rejects(self):
        for s in ['', 'clamp(a, 1)', 'min(a)', 'foo(1)', 'a +', '(a', 'a b', '3 $ 4', 'clamp', 'a..b', '1 2']:
            self.assertIsNotNone(formula.check(s), s)

    def test_evaluate(self):
        self.assertAlmostEqual(formula.evaluate('clamp(e / 145, 0, 1)', {'e': 72.5}), 0.5)
        self.assertEqual(formula.evaluate('e * 10', {'e': 3}), 1.0)            # result clamped to 0..1
        self.assertEqual(formula.evaluate('missing', {}), 0.0)
        self.assertAlmostEqual(formula.evaluate('smoothstep(0, 10, x)', {'x': 5}), 0.5)
        self.assertEqual(formula.evaluate('step(0.4, x)', {'x': 0.5}), 1.0)
        self.assertEqual(formula.evaluate('a / b', {'a': 1, 'b': 0}), 0.0)


if __name__ == '__main__':
    unittest.main()
