"""python3 -B tests/unit/hands/test_kidguard_hands.py -- KidGuard on what his hands touch, the server side (PLAN_slice1
§3.11, H11): hands/kidguard.py page() (a marker anywhere with a sexual word anywhere = 'stop', a marker alone = 'flag',
by presence over the whole text) and kept_line(), with the year markers, over serve.py's own tokenizer and table
(serve.py loaded directly; the hands ctx gets the same functions by name). The vectors are the page side's
(fixtures/kid_hands_vectors.json, run by kidguard_hands.test.mjs against js/kidguard.js), and both must agree.
Placeholder tokens only: every input resolves from js/kidguard_words.js itself."""
import calendar
import importlib.util
import json
import os
import re
import shutil
import sys
import tempfile
import time
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True

from hands import kidguard as K  # noqa: E402

with open(os.path.join(HERE, 'fixtures', 'kid_hands_vectors.json'), encoding='utf-8') as _f:
    VEC = json.load(_f)


def load_serve(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, 'serve.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


SERVE = load_serve('taylor_serve_kid_hands_py')
W = SERVE.KIDGUARD
_LEET_OUT = {'o': '0', 'i': '1', 'e': '3', 'a': '4', 's': '5', 't': '7'}


def resolve(t, year):
    """The same resolver as kidguard_hands.test.mjs."""
    pick = {'M': W['minor']['en'], 'S': W['sexual']['en'], 'Mes': W['minor']['es'], 'Ses': W['sexual']['es'],
            'A': W['alone']['words'], 'SP': [' '.join(p) for p in W['sexual']['phrases']],
            'MP': [' '.join(p) for p in W['minor']['phrases']]}

    def yr(m):
        y = str(year + int(m.group(2)))
        return y[-2:] if m.group(1) else y

    def sub(m):
        k, i, tr = m.group(1), m.group(2), m.group(3)
        if k == 'K':
            v = W['kidAddress']['word']
        elif k == 'F':
            v = ' '.join(['word'] * int(i))
        else:
            v = pick[k][int(i or 0)]
        if tr == 'leet':
            v = re.sub('[oieast]', lambda c: _LEET_OUT[c.group(0)], v)
        elif tr == 'spaced':
            v = ' '.join(v)
        elif tr == 'upper':
            v = v.upper()
        return v
    t = re.sub(r'\{Y(2?):(-?\d+)\}', yr, t)
    return re.sub(r'\{(Mes|Ses|MP|SP|M|S|A|K|F)(?::(\d+))?(?:\|(leet|spaced|upper))?\}', sub, t)


def iso_ms(s):
    return calendar.timegm(time.strptime(s, '%Y-%m-%dT%H:%M:%SZ')) * 1000


def now_of(v):
    return iso_ms(v.get('now') or VEC['now'])


def year_of(v):
    return time.localtime(now_of(v) / 1000).tm_year


def ctx(minor=False, now=None, mod=SERVE):
    return types.SimpleNamespace(kid_tokens=mod.kid_tokens, kid_marks=mod._k_marks,
                                 now_ms=(lambda: now) if now is not None else mod.now_ms,
                                 minor_here=lambda: minor)


class PageRule(unittest.TestCase):
    def test_shared_page_vectors(self):
        self.assertGreaterEqual(len(VEC['page']), 40)
        for v in VEC['page']:
            g = K.init(ctx(minor=bool(v.get('minor'))))
            self.assertEqual(g.page(resolve(v['t'], year_of(v)), now_of(v)), v['page'], '%s: %s' % (v['why'], v['t']))

    def test_shared_kept_vectors(self):
        self.assertGreaterEqual(len(VEC['kept']), 8)
        g = K.init(ctx())
        for v in VEC['kept']:
            self.assertIs(g.kept_line(resolve(v['t'], year_of(v)), v['flagged']), v['kept'], '%s: %s' % (v['why'], v['t']))

    def test_no_window(self):
        far = resolve('{M:0} {F:10000} {S:0}', 2026)
        self.assertGreaterEqual(len(far), 50000)
        self.assertFalse(SERVE.kid_hit(far), 'the talk check pairs by distance')
        self.assertEqual(K.init(ctx()).page(far), 'stop')

    def test_year_markers_stay_out_of_kid_check(self):
        y = time.localtime().tm_year
        for t in ('born in %d' % (y - 15), 'class of %d' % (y + 1), 'born in %d %s' % (y - 15, W['sexual']['en'][0])):
            self.assertEqual(SERVE.kid_check(t), {'hit': False, 'kind': None})

    def test_the_clock_is_ctx_now_when_none_is_given(self):
        born = 'born in 2010'
        self.assertEqual(K.init(ctx(now=iso_ms('2026-07-01T12:00:00Z'))).page(born), 'flag')
        self.assertEqual(K.init(ctx(now=iso_ms('2031-07-01T12:00:00Z'))).page(born), None)
        y = time.localtime().tm_year
        self.assertEqual(K.init(ctx()).page('born in %d' % (y - 15)), 'flag')

    def test_a_bad_clock_is_ctx_now(self):
        g = K.init(ctx(now=iso_ms('2026-07-01T12:00:00Z')))
        for bad in (None, float('nan'), float('inf'), 1e20, True, 'soon', {}):
            self.assertEqual(g.page('born in 2010', bad), 'flag', repr(bad))
            self.assertEqual(g.page('class of 2027', bad), 'flag', repr(bad))
            self.assertEqual(g.page('born in 1996', bad), None, repr(bad))

    def test_answers_carry_no_words(self):
        g = K.init(ctx())
        for v in VEC['page']:
            self.assertIn(g.page(resolve(v['t'], year_of(v)), now_of(v)), (None, 'flag', 'stop'))

    def test_init_needs_nothing_and_has_no_routes(self):
        self.assertEqual(K.ROUTES, ())
        self.assertIsInstance(K.init(types.SimpleNamespace()), K.KidGuard)


class MinorHere(unittest.TestCase):
    """ctx.minor_here() is serve.minor_here(): somebody at the phone who said they're under 18 counts as a marker."""

    def setUp(self):
        live2 = os.environ.get('TAYLOR_LIVE2') or tempfile.gettempdir()
        os.makedirs(live2, exist_ok=True)
        self.data = tempfile.mkdtemp(prefix='kid_hands_', dir=live2)
        self.mod = load_serve('taylor_serve_kid_hands_minor')
        self.mod.CFG.data = self.data

    def tearDown(self):
        shutil.rmtree(self.data, ignore_errors=True)

    def guard(self):
        m = self.mod
        return K.init(types.SimpleNamespace(kid_tokens=m.kid_tokens, kid_marks=m._k_marks, now_ms=m.now_ms,
                                            minor_here=m.minor_here))

    def test_people_file_drives_it(self):
        g = self.guard()
        term = W['sexual']['en'][0]
        self.assertIsNone(g.page('hello there'))
        self.assertIsNone(g.page(term))
        p = self.mod.fresh_people()
        p['here']['minor'] = True
        self.mod.save_people(p)
        self.assertEqual(g.page('hello there'), 'flag')
        self.assertEqual(g.page(term), 'stop')


if __name__ == '__main__':
    unittest.main()
