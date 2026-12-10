#!/usr/bin/env python3
"""His style's store and rules (hands/style.py, H6): plain, every value rule, Readable captions (WCAG contrast pairs,
the caption floor; the shared vectors js/style.js runs too), the rates (4 a minute, 120 a day, a theme once a minute,
nothing while held), versions folded at 500 and rebuilt, undo, go back, reset, his shelf, and file names his papers
carry. Scratch data under LIVE2/testdata, removed after the run.

    python3 -B tests/unit/hands/test_style.py
"""
import json
import os
import re
import shutil
import sys
import time
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, ROOT)
from hands import style as S  # noqa: E402

LIVE2 = os.environ.get('TAYLOR_LIVE2') or os.path.join(ROOT, '..', 'live2')
TESTDATA = os.path.join(os.path.abspath(LIVE2), 'testdata')
RUN = os.path.join(TESTDATA, 'h6_style_%d_%d' % (int(time.time()), os.getpid()))
T0 = 1_765_000_000_000


def setUpModule():
    os.makedirs(RUN, exist_ok=True)


def tearDownModule():
    if RUN.startswith(TESTDATA + os.sep) and os.path.isdir(RUN):
        shutil.rmtree(RUN)


def read(*p):
    with open(os.path.join(*p), encoding='utf-8') as f:
        return f.read()


def safety_on(h, key):          # serve.py's rule: missing reads ON, the master off suspends every item
    sw = (h or {}).get('switches') or {}
    if sw.get('safety') == 'off':
        return key == 'money'
    return ((h or {}).get('safety') or {}).get(key) != 'off'


_n = [0]


def art_root(sheet=None):
    """An app root with the real chips and fonts and a house sheet of our own (H8 writes the real one)."""
    _n[0] += 1
    r = os.path.join(RUN, 'root%d' % _n[0])
    os.makedirs(os.path.join(r, 'space', 'art'))
    for f in ('chips.json', 'fonts.json'):
        shutil.copy(os.path.join(ROOT, 'space', f), os.path.join(r, 'space', f))
    if sheet is not False:
        with open(os.path.join(r, 'space', 'art', 'stickers.json'), 'w') as fh:
            json.dump(sheet or {'note': 'H8 writes the real one', 'stickers': ['skull', 'pines', 'bike'],
                                'cases': ['plain', 'denim'], 'keyboards': ['plain', 'tape']}, fh)
    return r


def store(house=None, sheet=None):
    _n[0] += 1
    data = os.path.join(RUN, 'data%d' % _n[0])
    os.makedirs(data)
    clock = {'now': T0}
    h = {'switches': {}} if house is None else house
    ctx = types.SimpleNamespace(dp=lambda *p: os.path.join(data, *p), now_ms=lambda: clock['now'],
                                load_house=lambda: h, safety_on=safety_on, ROOT=art_root(sheet))
    st = S.init(ctx)
    st.clock, st.house, st.data = clock, h, data
    return st


def ok(change, cur=None, floor=True, t=None):
    new, why = S.validate_style(cur or S.plain(), change, floor, t or S.Tables(art_root()))
    assert why is None, (change, why)
    return new


def refused(change, cur=None, floor=True, t=None):
    new, why = S.validate_style(cur or S.plain(), change, floor, t or S.Tables(art_root()))
    assert new is None, change
    return why


class Plain(unittest.TestCase):
    def test_plain_is_todays_look(self):
        p = S.plain()
        self.assertEqual(set(p), set(S.KEYS) | {'v', 'held'})
        self.assertEqual((p['v'], p['held']), (0, False))
        t = S.Tables()
        # css/app.css: --bg #c9c9cc, --ink #f3f4f6, --accent #39d5cf, the glass's colour, 19 px captions
        self.assertEqual([t.hex(p[k]) for k in ('wall', 'ink', 'accent', 'glass')], ['#c9c9cc', '#f3f4f6', '#39d5cf', '#16181e'])
        self.assertEqual(p['layout']['captionSize'], S.CAPTION_MIN_PX)
        self.assertEqual(p['fonts'], {'caption': 'phone', 'card': 'phone', 'corner': 'phone'})
        self.assertEqual(S.normalise(p), p)
        self.assertTrue(S.readable(p, t)[0])
        p['wall'] = 'tar'
        self.assertEqual(S.plain()['wall'], 'fog', 'plain() hands out a fresh copy')

    def test_the_tables(self):
        t = S.Tables()
        self.assertGreaterEqual(len(t.chips), 110)
        for name in ('oxblood', 'bone', 'tar', 'dusty rose', 'pine', 'gulf teal', 'pollen', 'chrome', 'smoke', 'aqua'):
            self.assertIn(name, t.chips)
        self.assertEqual(t.colour('GULF TEAL'), 'Gulf teal')
        fonts = json.loads(read(ROOT, 'space', 'fonts.json'))
        self.assertEqual(len(fonts['fonts']), 10)
        self.assertEqual(t.fonts, {'phone'} | {f['id'] for f in fonts['fonts']})
        self.assertEqual(S.Tables(art_root(False)).stickers, set(), 'no sheet: no stickers')
        self.assertEqual(S.Tables(art_root(False)).cases, {'plain'})


class Values(unittest.TestCase):
    def test_known_keys_only(self):
        for ch in ({}, None, [], {'colour': 'red'}, {'v': 9}, {'held': False}, {'css': 'body{}'},
                   {'fonts': {'body': 'lora'}}, {'finish': {}}, {'layout': {'zoom': 2}}, {'names': 'x'}):
            self.assertEqual(refused(ch)['key'], 'style_refused_bad', ch)

    def test_colours(self):
        self.assertEqual(ok({'wall': 'Oxblood'})['wall'], 'oxblood')
        self.assertEqual(ok({'accent': '#7A1F2B'})['accent'], '#7a1f2b')
        self.assertEqual(ok({'wall': ' Gulf Teal '})['wall'], 'Gulf teal')
        for bad in ('#abc', '#12345g', 'red-ish', 'url(x)', 'var(--bg)', 12, None, ['oxblood'], ''):
            self.assertEqual(refused({'wall': bad})['field'], 'wall', bad)

    def test_fonts(self):
        new = ok({'fonts': {'caption': 'lora'}})
        self.assertEqual(new['fonts'], {'caption': 'lora', 'card': 'phone', 'corner': 'phone'})
        self.assertEqual(ok({'fonts': {'card': 'rye', 'corner': 'pacifico'}})['fonts']['corner'], 'pacifico')
        for bad in ('Lora', 'comic', '../rye', None, 3):
            self.assertEqual(refused({'fonts': {'caption': bad}})['field'], 'fonts.caption')

    def test_finish(self):
        self.assertEqual(ok({'finish': {'radius': 0, 'blur': 20}})['finish']['radius'], 0)
        self.assertEqual(ok({'finish': {'radius': 28, 'blur': 0, 'border': 'stitched', 'shadow': 'hard', 'grain': 'light'}})
                         ['finish'], {'radius': 28, 'blur': 0, 'border': 'stitched', 'shadow': 'hard', 'grain': 'light'})
        for b in S.BORDERS:
            ok({'finish': {'border': b}})
        for bad in ({'radius': 29}, {'radius': -1}, {'radius': 3.5}, {'radius': True}, {'blur': 21}, {'blur': '4'},
                    {'border': 'groove'}, {'shadow': 'glow'}, {'grain': 'heavy'}):
            self.assertEqual(refused({'finish': bad})['field'], 'finish', bad)

    def test_room(self):
        self.assertEqual(ok({'room': {'kind': 'solid', 'stops': ['bone']}})['room']['stops'], ['bone'])
        g = ok({'room': {'kind': 'gradient', 'stops': ['oxblood', '#000000', 'tar'], 'angle': 359, 'dim': 80, 'blur': 20}})
        self.assertEqual(g['room']['stops'], ['oxblood', '#000000', 'tar'])
        p = ok({'room': {'kind': 'pattern', 'pattern': {'kind': 'houndstooth', 'colors': ['tar', 'bone'], 'scale': 120, 'angle': 90, 'seed': 7}}})
        self.assertEqual(p['room']['pattern']['kind'], 'houndstooth')
        for k in S.PATTERNS:
            ok({'room': {'kind': 'pattern', 'pattern': {'kind': k, 'colors': ['tar', 'bone', 'pine', 'rust'], 'scale': 4, 'angle': 45}}})
        for bad in ({'kind': 'gradient', 'stops': ['tar']}, {'kind': 'gradient', 'stops': ['tar'] * 4},
                    {'kind': 'solid', 'stops': ['tar', 'bone']}, {'kind': 'video'}, {'angle': 360}, {'dim': 81},
                    {'blur': 21}, {'stops': ['nope']},
                    {'kind': 'pattern', 'pattern': {'kind': 'plaid', 'colors': ['tar', 'bone'], 'scale': 24, 'angle': 0}},
                    {'kind': 'pattern', 'pattern': {'kind': 'stripes', 'colors': ['tar'], 'scale': 24, 'angle': 0}},
                    {'kind': 'pattern', 'pattern': {'kind': 'stripes', 'colors': ['tar', 'bone'], 'scale': 121, 'angle': 0}},
                    {'kind': 'pattern', 'pattern': {'kind': 'stripes', 'colors': ['tar', 'bone'], 'scale': 24, 'angle': 30}},
                    {'kind': 'pattern', 'pattern': {'kind': 'stripes', 'colors': ['tar', 'bone'], 'scale': 24, 'angle': 0, 'url': 'x'}},
                    {'kind': 'pattern', 'pattern': {'kind': 'stripes', 'colors': ['tar', 'bone'], 'scale': 3, 'angle': 0}},
                    {'kind': 'pattern', 'pattern': {'kind': 'stripes', 'colors': ['tar'] * 5, 'scale': 24, 'angle': 0}},
                    {'kind': 'pattern', 'pattern': {'kind': 'leopard', 'colors': ['tar', 'bone'], 'scale': 24, 'angle': 0, 'seed': -1}},
                    {'kind': 'pattern', 'pattern': {'kind': 'leopard', 'colors': ['tar', 'bone'], 'scale': 24, 'angle': 0, 'seed': 2 ** 32}},
                    {'kind': 'pattern', 'pattern': {'kind': 'leopard', 'colors': ['tar', 'bone'], 'scale': 24.5, 'angle': 0}},
                    {'kind': 'pattern', 'stops': ['tar'], 'pattern': {'kind': 'stripes', 'colors': ['tar', 'bone'], 'scale': 24, 'angle': 0}},
                    {'kind': 'solid', 'pattern': {'kind': 'stripes', 'colors': ['tar', 'bone'], 'scale': 24, 'angle': 0}},
                    {'kind': 'pattern'}):
            self.assertTrue(refused({'room': bad})['field'].startswith('room'), bad)

    def test_stickers_in_their_slots(self):
        new = ok({'stickers': [{'id': 'skull', 'slot': 'corner-1'}, {'id': 'skull', 'slot': 'left-2'}]})
        self.assertEqual(len(new['stickers']), 2)
        twelve = [{'id': 'pines', 'slot': s} for s in S.SLOTS[:12]]
        self.assertEqual(len(ok({'stickers': twelve})['stickers']), 12)
        for bad in ([{'id': 'pines', 'slot': s} for s in S.SLOTS[:13]],
                    [{'id': 'skull', 'slot': 'top'}], [{'id': 'skull', 'slot': 'bar'}],
                    [{'id': 'nope', 'slot': 'corner-1'}],
                    [{'id': 'skull', 'slot': 'corner-1'}, {'id': 'bike', 'slot': 'corner-1'}],
                    [{'id': 'skull', 'slot': 'corner-1', 'text': 'hi'}], 'skull'):
            self.assertEqual(refused({'stickers': bad})['field'], 'stickers')
        self.assertEqual(refused({'stickers': [{'id': 'skull', 'slot': 'corner-1'}]}, t=S.Tables(art_root(False)))['field'],
                         'stickers', 'no sheet: no sticker ids')

    def test_corner_layout_phone(self):
        self.assertEqual(ok({'corner': {'side': 'left', 'size': 'large', 'widgets': ['clock', 'w-2']}})['corner']['widgets'],
                         ['clock', 'w-2'])
        for bad in ({'side': 'top'}, {'size': 'huge'}, {'widgets': ['a', 'b', 'c', 'd']}, {'widgets': ['a', 'a']},
                    {'widgets': ['A B']}):
            self.assertEqual(refused({'corner': bad})['field'], 'corner', bad)
        self.assertEqual(ok({'layout': {'captionPos': 'middle', 'captionSize': 30, 'cardSide': 'left', 'framing': 'face'}})
                         ['layout']['framing'], 'face')
        ok({'layout': {'framing': None}})
        for bad in ({'captionPos': 'top'}, {'captionSize': 41}, {'captionSize': 11}, {'cardSide': 'up'}, {'framing': 'feet'}):
            self.assertEqual(refused({'layout': bad}, floor=False)['field'], 'layout', bad)
        self.assertEqual(ok({'phone': {'case': 'denim', 'keyboard': 'tape', 'thumb': 'Hot Pink'}})['phone'],
                         {'case': 'denim', 'keyboard': 'tape', 'thumb': 'hot pink'})
        for bad in ({'case': 'gold'}, {'keyboard': 'qwerty'}, {'thumb': 'glow'}):
            self.assertEqual(refused({'phone': bad})['field'], 'phone', bad)

    def test_names(self):
        new = ok({'names': {'closet': '  Hall‮ of\nfame  ', 'widgets': {'clock': 'Time'}}})
        self.assertEqual(new['names']['closet'], 'Hall of fame')
        self.assertEqual(new['names']['widgets'], {'clock': 'Time'})
        self.assertEqual(new['names']['room'], 'Room')
        for bad in ({'room': ''}, {'room': '   '}, {'room': 'x' * 41}, {'room': 4}, {'start': None},
                    {'widgets': {'Bad Id': 'x'}}, {'widgets': {'w': ''}}, {'widgets': {'w%d' % i: 'n' for i in range(13)}}):
            self.assertTrue(refused({'names': bad})['field'].startswith('names'), bad)
        self.assertEqual(len(ok({'names': {'room': 'y' * 40}})['names']['room']), 40)


class Readable(unittest.TestCase):
    def test_wcag_anchors(self):
        self.assertAlmostEqual(S.contrast('#ffffff', '#000000'), 21.0, places=6)
        self.assertAlmostEqual(S.contrast('#777777', '#ffffff'), 4.478, places=3)
        self.assertAlmostEqual(S.luminance('#ffffff'), 1.0)
        self.assertEqual(S.over('#000000', 0.5, '#ffffff'), '#808080')
        self.assertEqual(S.over('#16181e', S.GLASS_ALPHA, '#ffffff'), '#37383e')

    def test_shared_vectors(self):
        fx = json.loads(read(HERE, 'fixtures', 'style_contrast_vectors.json'))
        self.assertEqual((fx['glassAlpha'], fx['floor']), (S.GLASS_ALPHA, S.FLOOR_RATIO))
        t = S.Tables()
        self.assertGreaterEqual(len(fx['vectors']), 50)
        self.assertTrue(any(v['readable'] for v in fx['vectors']) and not all(v['readable'] for v in fx['vectors']))
        for v in fx['vectors']:
            ink, glass = t.hex(v['ink']), t.hex(v['glass'])
            self.assertEqual(S.over(glass, S.GLASS_ALPHA, '#ffffff'), v['overWhite'])
            self.assertEqual(S.over(glass, S.GLASS_ALPHA, '#000000'), v['overBlack'])
            r = S.caption_contrast(ink, glass)
            self.assertAlmostEqual(r, v['ratio'], places=3)
            self.assertEqual(r >= S.FLOOR_RATIO, v['readable'], v)
            cur = dict(S.plain(), ink=v['ink'], glass=v['glass'])
            self.assertEqual(S.readable(cur, t)[0], v['readable'])

    def test_floor_on_and_off(self):
        # ash ink on fog glass: unreadable
        why = refused({'ink': 'ash', 'glass': 'fog'})
        self.assertEqual((why['key'], why['field']), ('style_refused_captions', 'ink/glass'))
        self.assertEqual(ok({'ink': 'ash', 'glass': 'fog'}, floor=False)['ink'], 'ash')
        # one half of the pair at a time: the glass alone, then the ink alone
        self.assertEqual(refused({'glass': 'chalk'})['key'], 'style_refused_captions')
        self.assertEqual(refused({'ink': 'smoke'})['key'], 'style_refused_captions')
        # his corner's text is the same ink on the same glass: its pair is this pair
        self.assertEqual(ok({'ink': 'bone', 'glass': 'oxblood'})['glass'], 'oxblood')
        self.assertEqual(refused({'layout': {'captionSize': 18}})['field'], 'layout.captionSize')
        self.assertEqual(ok({'layout': {'captionSize': 19}})['layout']['captionSize'], 19)
        self.assertEqual(ok({'layout': {'captionSize': 12}}, floor=False)['layout']['captionSize'], 12)
        # everything else stays as loud as he likes with the floor on
        ok({'wall': 'hot pink', 'accent': 'lime', 'accent2': 'highlighter', 'line': 'safety orange'})


class Store(unittest.TestCase):
    def test_apply_writes_a_version_and_current(self):
        st = store()
        out = st.apply({'wall': 'oxblood'}, 'him', why='grey was a dentist’s waiting room\n', session='s4')
        self.assertEqual(out['v'], 1)
        self.assertEqual(out['current']['wall'], 'oxblood')
        self.assertEqual(st.current(), out['current'])
        line = st.versions()[-1]
        self.assertEqual({k: line[k] for k in ('v', 'at', 'by', 'session', 'change')},
                         {'v': 1, 'at': T0, 'by': 'him', 'session': 's4', 'change': {'wall': ['fog', 'oxblood']}})
        self.assertEqual(line['why'], 'grey was a dentist’s waiting room')
        same = st.apply({'wall': 'Oxblood'}, 'him')
        self.assertTrue(same.get('same'))
        self.assertEqual(len(st.versions()), 1, 'nothing changed: no version')
        self.assertEqual(st.apply({'wall': 'x'}, 'him')['reason']['key'], 'style_refused_bad')
        self.assertEqual(st.apply({'wall': 'tar'}, 'stranger')['reason']['field'], 'by')
        self.assertEqual(st.apply({'wall': 'tar'}, 'theme:Bad Id')['reason']['field'], 'by')

    def test_floor_read_from_the_house(self):
        st = store({'switches': {}})
        self.assertEqual(st.apply({'ink': 'ash', 'glass': 'fog'}, 'him')['reason']['key'], 'style_refused_captions')
        st.house['safety'] = {'captionFloor': 'off'}
        self.assertEqual(st.apply({'ink': 'ash', 'glass': 'fog'}, 'him')['current']['ink'], 'ash')
        st2 = store({'switches': {'safety': 'off'}})
        self.assertIn('current', st2.apply({'layout': {'captionSize': 14}}, 'him'), 'the master off suspends the item')

    def test_four_a_minute(self):
        st = store()
        for i, c in enumerate(('tar', 'bone', 'pine', 'rust')):
            st.clock['now'] = T0 + i * 1000
            self.assertIn('current', st.apply({'wall': c}, 'him'))
        st.clock['now'] = T0 + 5000
        why = st.apply({'wall': 'oxblood'}, 'him')['reason']
        self.assertEqual(why, {'key': 'style_refused_rate', 'fills': {'n': 4}, 'field': 'rate'})
        self.assertIn('current', st.apply({'wall': 'oxblood'}, 'owner'), 'the owner is never rate-limited')
        st.clock['now'] = T0 + 60_000
        self.assertIn('current', st.apply({'wall': 'pollen'}, 'him'))

    def test_a_hundred_twenty_a_day(self):
        st = store()
        chips = ['tar', 'bone']
        for i in range(120):
            st.clock['now'] = T0 + i * 61_000
            self.assertIn('current', st.apply({'wall': chips[i % 2]}, 'him'), i)
        st.clock['now'] = T0 + 120 * 61_000
        self.assertEqual(st.apply({'wall': 'pine'}, 'him')['reason'], {'key': 'style_refused_day', 'fills': {'n': 120},
                                                                       'field': 'rate'})
        st.clock['now'] = T0 + S.DAY_MS + 61_000
        self.assertIn('current', st.apply({'wall': 'pine'}, 'him'), 'the oldest left the 24 hours')

    def test_a_theme_once_a_minute(self):
        st = store()
        self.assertIn('current', st.apply({'wall': 'tar'}, 'theme:night'))
        st.clock['now'] = T0 + 30_000
        self.assertEqual(st.apply({'wall': 'bone'}, 'theme:night')['reason']['key'], 'style_refused_theme')
        self.assertIn('current', st.apply({'wall': 'bone'}, 'theme:day'), 'another theme')
        self.assertIn('current', st.apply({'wall': 'pine'}, 'him'))
        st.clock['now'] = T0 + 60_000
        self.assertIn('current', st.apply({'wall': 'rust'}, 'theme:night'))

    def test_held(self):
        st = store()
        self.assertTrue(st.set_held(True)['held'])
        for by in ('him', 'theme:night'):
            self.assertEqual(st.apply({'wall': 'tar'}, by)['reason']['key'], 'style_refused_held')
        out = st.apply({'wall': 'tar'}, 'owner')
        self.assertTrue(out['current']['held'], 'the hold stays through a change')
        self.assertTrue(st.current()['held'])
        self.assertFalse(st.set_held(False)['held'])
        self.assertIn('current', st.apply({'wall': 'bone'}, 'him'))

    def test_undo_goto_reset(self):
        st = store()
        st.apply({'wall': 'oxblood'}, 'him')
        st.clock['now'] += 61_000
        st.apply({'accent': 'lime', 'fonts': {'caption': 'lora'}}, 'him')
        u = st.undo()
        self.assertEqual(u['what'], ['accent', 'fonts'])
        self.assertEqual((u['current']['accent'], u['current']['fonts']['caption'], u['current']['wall']),
                         ('aqua', 'phone', 'oxblood'))
        u2 = st.undo()
        self.assertEqual(u2['current']['wall'], 'fog', 'the next undo takes back the change before')
        self.assertIsNone(st.undo(), 'nothing of his left to take back')
        g = st.goto(2)
        self.assertEqual((g['current']['wall'], g['current']['accent']), ('oxblood', 'lime'))
        self.assertIsNone(st.goto(99))
        r = st.reset()
        self.assertEqual({k: r['current'][k] for k in S.KEYS}, {k: S.plain()[k] for k in S.KEYS})
        self.assertEqual(st.versions()[-1]['op'], 'reset')
        self.assertEqual(len(st.versions()), 6, 'versions kept')
        self.assertEqual(st.state_at(0), S.plain())

    def test_fold_at_500(self):
        st = store()
        chips = ['tar', 'bone', 'pine']
        for i in range(520):
            st.clock['now'] = T0 + i
            out = st.apply({'wall': chips[i % 3], 'finish': {'radius': i % 29}}, 'owner')
            self.assertEqual(out['v'], i + 1)
        lines = st._lines()
        self.assertEqual(len(lines), S.VERSIONS_MAX)
        self.assertEqual(lines[0]['by'], 'fold')
        self.assertEqual(lines[0]['folded'], 21)
        self.assertEqual(lines[0]['v'], 21)
        self.assertEqual(lines[1]['v'], 22)
        cur = st.current()
        self.assertEqual(st.state_at(520), dict(cur, held=False))
        self.assertEqual(st.state_at(21)['wall'], chips[20 % 3])
        self.assertEqual(st.state_at(300)['finish']['radius'], 299 % 29)
        self.assertIsNone(st.state_at(20), 'folded away')
        self.assertIsNone(st.goto(5))
        self.assertEqual(st.goto(400)['current']['finish']['radius'], 399 % 29)
        self.assertEqual(len(st._lines()), S.VERSIONS_MAX)
        self.assertEqual(st._lines()[0]['folded'], 22)
        # current.json gone: rebuilt from the versions
        os.remove(os.path.join(st.data, 'style', 'current.json'))
        self.assertEqual(st.current()['finish']['radius'], 399 % 29)

    def test_hand_edited_current(self):
        st = store()
        os.makedirs(os.path.join(st.data, 'style'))
        with open(os.path.join(st.data, 'style', 'current.json'), 'w') as f:
            json.dump({'v': 7, 'wall': 'url(evil)', 'ink': 'bone', 'finish': {'radius': 500}, 'held': 'yes', 'css': 'x'}, f)
        cur = st.current()
        self.assertEqual((cur['v'], cur['wall'], cur['ink'], cur['finish'], cur['held']),
                         (7, 'fog', 'bone', S.PLAIN['finish'], False))
        self.assertNotIn('css', cur)
        self.assertEqual(st.apply({'wall': 'tar'}, 'him')['v'], 8)

    def test_shelf(self):
        st = store()
        rec = {'kind': 'gingham', 'colors': ['Oxblood', 'bone'], 'scale': 30, 'angle': 45}
        obj = st.shelf_put('p1', rec, name='picnic‮')
        self.assertEqual(obj['recipe']['colors'], ['oxblood', 'bone'])
        self.assertEqual(obj['name'], 'picnic')
        self.assertEqual([x['id'] for x in st.shelf()], ['p1'])
        for sid, r in (('p2', dict(rec, kind='photo')), ('../x', rec), ('.h', rec), ('a.tmp', rec), ('', rec), (5, rec)):
            self.assertIsNone(st.shelf_put(sid, r), sid)
        for i in range(2, S.SHELF_MAX + 1):
            self.assertIsNotNone(st.shelf_put('p%d' % i, rec))
        self.assertIsNone(st.shelf_put('one-more', rec), 'the shelf is full')
        self.assertIsNotNone(st.shelf_put('p1', rec, name='picnic'), 'replacing one is fine')
        got = st.shelf_get('p1')
        self.assertEqual((got['name'], got['recipe']['kind'], got['recipe']['scale']), ('picnic', 'gingham', 30))
        for bad in ('../x', 'nope', '', None, 'p1.json'):
            self.assertIsNone(st.shelf_get(bad), bad)

    def test_shelf_files_hands_phoneset_writes(self):
        # hands/phoneset.py (H9) reads {name, recipe} or the bare recipe at data/style/shelf/<id>.json
        st = store()
        os.makedirs(os.path.join(st.data, 'style', 'shelf'))
        with open(os.path.join(st.data, 'style', 'shelf', 'a1.json'), 'w') as f:
            json.dump({'name': 'dusk', 'recipe': {'kind': 'leopard', 'colors': ['tan', 'tar', 'coffee'], 'scale': 40,
                                                  'angle': 0, 'seed': 12}}, f)
        with open(os.path.join(st.data, 'style', 'shelf', 'b2.json'), 'w') as f:
            json.dump({'kind': 'stripes', 'colors': ['#112233', 'bone'], 'scale': 8, 'angle': 90}, f)
        with open(os.path.join(st.data, 'style', 'shelf', 'c3.json'), 'w') as f:
            json.dump({'kind': 'stripes', 'colors': ['#112233', 'bone'], 'scale': 8, 'angle': 33}, f)
        self.assertEqual(st.shelf_get('a1')['recipe']['seed'], 12)
        self.assertEqual(st.shelf_get('a1')['name'], 'dusk')
        self.assertEqual(st.shelf_get('b2')['recipe']['colors'], ['#112233', 'bone'])
        self.assertIsNone(st.shelf_get('c3'))
        self.assertEqual([x['id'] for x in st.shelf()], ['a1', 'b2'])

    def test_names_his_papers_carry(self):
        src = read(ROOT, 'serve.py')
        m = re.search(r"^_PAPERS_HANDS_NAME = re\.compile\(r'(.+)'\)$", src, re.M)
        rx = re.compile(m.group(1))
        st = store()
        st.apply({'wall': 'tar'}, 'him')
        st.shelf_put('p1', {'kind': 'stripes', 'colors': ['tar', 'bone'], 'scale': 24, 'angle': 0})
        base = os.path.join(st.data)
        names = []
        for d, _, files in os.walk(os.path.join(base, 'style')):
            for f in files:
                names.append(os.path.relpath(os.path.join(d, f), base).replace(os.sep, '/'))
        self.assertEqual(sorted(names), ['style/current.json', 'style/shelf/p1.json', 'style/versions.jsonl'])
        for n in names:
            self.assertTrue(rx.match(n), n)


class Discipline(unittest.TestCase):
    def test_refusals_are_keys(self):
        words = read(ROOT, 'js', 'hands_words.js')
        for k in ('style_refused_captions', 'style_refused_rate'):
            self.assertIn(k + ':', words)
        src = read(ROOT, 'hands', 'style.py')
        keys = set(re.findall(r"'(style_refused_[a-z]+)'", src))
        self.assertEqual(keys, {'style_refused_bad', 'style_refused_captions', 'style_refused_rate', 'style_refused_day',
                                'style_refused_theme', 'style_refused_held'})
        self.assertNotIn("won't take it", src, 'the words live in js/hands_words.js')

    def test_glass_alpha_matches_the_page(self):
        js = read(ROOT, 'js', 'style.js')
        self.assertEqual(float(re.search(r'export const GLASS_ALPHA = ([0-9.]+);', js).group(1)), S.GLASS_ALPHA)
        self.assertEqual(float(re.search(r'export const FLOOR_RATIO = ([0-9.]+);', js).group(1)), S.FLOOR_RATIO)
        self.assertEqual(int(re.search(r'export const CAPTION_MIN_PX = ([0-9]+);', js).group(1)), S.CAPTION_MIN_PX)
        css = read(ROOT, 'css', 'app.css')
        self.assertRegex(css, r'#caption \{[^}]*font-size: %dpx' % S.CAPTION_MIN_PX)


if __name__ == '__main__':
    unittest.main(verbosity=1)
