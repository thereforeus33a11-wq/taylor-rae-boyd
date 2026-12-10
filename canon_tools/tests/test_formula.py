import unittest

import common  # noqa: F401
import formula


class Formula(unittest.TestCase):
    def test_parses(self):
        for s in ['clamp(elbowFlex_R / 145, 0, 1)', '0.5', 'a+b*c', '-(a)', 'max(a, b, c)', 'smoothstep(10, 40, kneeFlex_L)',
                  'step(0.4, AU22_L) * 1', 'min(1, abs(x - 2))']:
            self.assertIsNone(formula.check(s), s)

    def test_rejects(self):
        for s in ['', 'clamp(a, 1)', 'min(a)', 'foo(1)', 'a +', '(a', 'a b', '3 $ 4', 'clamp', 'a..b', '1 2']:
            self.assertIsNotNone(formula.check(s), s)

    def test_caps(self):
        self.assertIn('longer than 512', formula.check('(' * 5000 + 'a' + ')' * 5000))
        self.assertIn('nested deeper than 32', formula.check('(' * 40 + 'a' + ')' * 40))
        self.assertIn('nested deeper than 32', formula.check('-' * 400 + 'a'))
        self.assertIn('nested deeper than 32', formula.check('not ' * 40 + 'a'))
        self.assertIsNone(formula.check('(' * 31 + 'a' + ')' * 31))
        self.assertIsNone(formula.check(' + '.join(['a'] * 100)))                 # long but flat: under 512
        self.assertIn('longer than 512', formula.check(' + '.join(['AU1_L'] * 80)))

    def test_conditions(self):
        fang = 'AU22_L > 0.4 or AU18_L > 0.4 or (AU17_L > 0.6 and AU24_L > 0)'
        self.assertEqual(formula.value(fang, {'AU17_L': 0.7, 'AU24_L': 0.1}), 1.0)
        self.assertEqual(formula.value(fang, {'AU17_L': 0.7}), 0.0)
        self.assertEqual(formula.value('not a', {}), 1.0)
        self.assertEqual(formula.value('a <= 1 and a != 0', {'a': 1}), 1.0)
        self.assertEqual(formula.channels(fang), ['AU17_L', 'AU18_L', 'AU22_L', 'AU24_L'])
        for bad in ('a <', 'a < b < c', 'and a', 'a or', 'not'):
            self.assertIsNotNone(formula.check(bad), bad)

    def test_true_false_reserved(self):
        self.assertEqual(formula.value('true', {}), 1.0)
        self.assertEqual(formula.value('false or true', {'true': 0.0}), 1.0)     # never read as channels
        self.assertEqual(formula.channels('true and a > false'), ['a'])
        self.assertEqual(formula.channels('true'), [])
        self.assertTrue({'true', 'false', 'and', 'or', 'not'} <= formula.RESERVED)

    def test_evaluate(self):
        self.assertAlmostEqual(formula.evaluate('clamp(e / 145, 0, 1)', {'e': 72.5}), 0.5)
        self.assertEqual(formula.evaluate('e * 10', {'e': 3}), 1.0)            # result clamped to 0..1
        self.assertEqual(formula.evaluate('missing', {}), 0.0)
        self.assertAlmostEqual(formula.evaluate('smoothstep(0, 10, x)', {'x': 5}), 0.5)
        self.assertEqual(formula.evaluate('step(0.4, x)', {'x': 0.5}), 1.0)
        self.assertEqual(formula.evaluate('a / b', {'a': 1, 'b': 0}), 0.0)


if __name__ == '__main__':
    unittest.main()
