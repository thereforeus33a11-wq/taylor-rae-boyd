"""python3 -B tests/unit/hands/test_motor.py -- the motor (H4): every number in its range over 2,000 seeded plans;
latency grows with distance; misses only on small targets and never on another or a locked control; strokes curved,
minimum-jerk and never the same twice; typing rate, slip rate and what is left in (none in names); the same seed gives
the same plan; pace and mood multipliers; take-in times by way of looking and word count; the standard library only."""
import ast
import json
import math
import os
import random
import statistics
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
sys.path.insert(0, ROOT)

from hands import motor as M  # noqa: E402

N = 2000
VP = {'w': 412, 'h': 915}
SMALL = {'x': 180, 'y': 400, 'w': 36, 'h': 30, 'id': 'small'}
BIG = {'x': 30, 'y': 300, 'w': 200, 'h': 60, 'id': 'big'}
PLAN_KEYS = {'kind', 'target', 'latencyMs', 'hesitateMs', 'points', 'keys', 'missed'}
CASUAL = ('ok so the wall is that grey again and honestly it looks like a waiting room. going with oxblood this time, '
          'maybe bone for the glass. the font can stay where it is for now and the corner gets the little clock.')
CODE = 'let n = 0; function tick() { n = n + 1; draw({text: "count " + n}); } every(1000, tick);'
NAMES = ['Moon clock', 'Gulf teal room', 'hem calculator', 'TaylorRaeB', 'pines and pins', 'the porch', 'Nightshift']


def plans(fn, n=N, seed0=0):
    return [fn(random.Random(seed0 + i)) for i in range(n)]


def downs(plan):
    return [p for p in plan['points'] if p['phase'] == 'down']


def inside(x, y, b, pad=0.0):
    return b['x'] - pad <= x <= b['x'] + b['w'] + pad and b['y'] - pad <= y <= b['y'] + b['h'] + pad


def strokes(plan):
    """The plan's points split into strokes, each down ... up."""
    out, cur = [], []
    for p in plan['points']:
        cur.append(p)
        if p['phase'] == 'up':
            out.append(cur)
            cur = []
    return out


def bow(pts):
    """The largest distance of any point from the straight line between the first and the last."""
    (x0, y0), (x1, y1) = (pts[0]['x'], pts[0]['y']), (pts[-1]['x'], pts[-1]['y'])
    c = math.hypot(x1 - x0, y1 - y0) or 1.0
    return max(abs((x1 - x0) * (y0 - p['y']) - (x0 - p['x']) * (y1 - y0)) / c for p in pts)


class Shape(unittest.TestCase):
    def test_plans_have_the_contract_shape_and_are_json(self):
        r = random.Random(3)
        for plan in (M.plan_tap(BIG, None, None, r), M.plan_hold(BIG, None, None, r), M.plan_scroll('down', None, None, VP, None, r),
                     M.plan_swipe(BIG, 'left', None, r), M.plan_slider(BIG, 0.2, 0.8, None, r), M.plan_back(None, r),
                     M.plan_type('hey', 'casual', None, r), M.plan_none()):
            self.assertLessEqual(PLAN_KEYS, set(plan), plan)
            self.assertIn(plan['kind'], ('tap', 'hold', 'stroke', 'keys', 'back', 'none'))
            json.loads(json.dumps(plan))
            for p in plan['points']:
                self.assertIn(p['phase'], ('down', 'move', 'up'))
                self.assertIsInstance(p['t'], int)
            ts = [p['t'] for p in plan['points']] or [k['t'] for k in plan['keys']]
            self.assertEqual(ts, sorted(ts), plan['kind'])
            if ts:
                self.assertEqual(ts[0], 0, plan['kind'])
        self.assertEqual(M.plan_tap(BIG, None, None, r)['target'], 'big')

    def test_stdlib_only_and_no_routes(self):
        with open(os.path.join(ROOT, 'hands', 'motor.py')) as fh:
            tree = ast.parse(fh.read())
        mods = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                mods.update(a.name.split('.')[0] for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                self.assertEqual(node.level, 0, 'no relative import')
                mods.add(node.module.split('.')[0])
        self.assertTrue(mods)
        for m in mods:
            self.assertIn(m, sys.stdlib_module_names, m)
        self.assertEqual(M.ROUTES, ())
        self.assertIsInstance(M.init(object()), M.Motor)


class Taps(unittest.TestCase):
    def test_tap_numbers_in_range(self):
        for plan in plans(lambda r: M.plan_tap(BIG, {'x': 300, 'y': 800}, None, r)):
            self.assertEqual(plan['kind'], 'tap')
            self.assertTrue(250 <= plan['latencyMs'] <= 1400, plan['latencyMs'])
            down, up = plan['points']
            self.assertTrue(60 <= up['t'] - down['t'] <= 150, up['t'])
            self.assertEqual((down['x'], down['y']), (up['x'], up['y']))
            self.assertFalse(plan['missed'])            # a big target is never missed
            self.assertTrue(inside(down['x'], down['y'], BIG))
            self.assertEqual(plan['hesitateMs'], 0)

    def test_landing_off_centre_and_low(self):
        box = {'x': 100, 'y': 300, 'w': 200, 'h': 200, 'id': 'b'}
        pts = [downs(p)[0] for p in plans(lambda r: M.plan_tap(box, None, None, r))]
        dx = [p['x'] - 200 for p in pts]
        dy = [p['y'] - 400 for p in pts]
        self.assertAlmostEqual(statistics.mean(dy), 9.5, delta=1.0)    # 1.5 mm low
        self.assertAlmostEqual(statistics.mean(dx), 0, delta=1.0)
        self.assertAlmostEqual(statistics.pstdev(dx), 7.6, delta=0.8)  # 1.2 mm spread
        self.assertAlmostEqual(statistics.pstdev(dy), 7.6, delta=0.8)
        self.assertGreater(len({(p['x'], p['y']) for p in pts}), N * 0.9)

    def test_hold_numbers_in_range(self):
        for plan in plans(lambda r: M.plan_hold(BIG, None, None, r)):
            self.assertEqual(plan['kind'], 'hold')
            down, up = plan['points']
            self.assertTrue(600 <= up['t'] - down['t'] <= 900)
            self.assertTrue(250 <= plan['latencyMs'] <= 1400)

    def test_latency_grows_with_distance(self):
        size = 44
        base = [M.tap_latency(d, size) for d in (0, 20, 60, 150, 300, 600, 900)]
        self.assertEqual(base, sorted(base))
        self.assertLess(base[0], base[-1])
        self.assertEqual(M.tap_latency(0, 44), 300)
        self.assertEqual(M.tap_latency(44, 44), 450)       # 300 + 150 x log2(2)
        self.assertEqual(M.tap_latency(10 ** 6, 1), 1400)  # kept within 1,400
        near = [M.plan_tap(BIG, {'x': 130, 'y': 335}, None, random.Random(i))['latencyMs'] for i in range(N)]
        far = [M.plan_tap(BIG, {'x': 400, 'y': 900}, None, random.Random(i))['latencyMs'] for i in range(N)]
        self.assertLess(statistics.mean(near) + 50, statistics.mean(far))
        for v in near + far:
            self.assertTrue(250 <= v <= 1400)
        # plus or minus 20%
        r = [M.tap_latency(300, 44, None, random.Random(i)) / M.tap_latency(300, 44) for i in range(N)]
        self.assertTrue(0.79 <= min(r) and max(r) <= 1.21)
        self.assertLess(min(r), 0.85)
        self.assertGreater(max(r), 1.15)

    def test_misses_only_on_small_targets_never_on_another_or_locked(self):
        crowd = [{'x': 180, 'y': 436, 'w': 36, 'h': 30, 'id': 'below'},              # right under it
                 {'x': 130, 'y': 400, 'w': 44, 'h': 30, 'id': 'left', 'locked': 'money'},
                 {'x': 222, 'y': 395, 'w': 60, 'h': 40, 'id': 'right'}]
        missed = 0
        for plan in plans(lambda r: M.plan_tap(SMALL, None, None, r, others=crowd + [SMALL])):
            d = downs(plan)[0]
            for o in crowd:
                self.assertFalse(inside(d['x'], d['y'], o), (plan, o['id']))
            self.assertTrue(0 <= d['x'] <= 412 and 0 <= d['y'] <= 915)
            if plan['missed']:
                missed += 1
                self.assertFalse(inside(d['x'], d['y'], SMALL), plan)
                self.assertLess(min(abs(d['x'] - SMALL['x']), abs(d['x'] - SMALL['x'] - SMALL['w']),
                                    abs(d['y'] - SMALL['y']), abs(d['y'] - SMALL['y'] - SMALL['h'])), 14)
            else:
                self.assertTrue(inside(d['x'], d['y'], SMALL), plan)
        self.assertTrue(0.025 * N <= missed <= 0.055 * N, missed)    # about 4%
        free = sum(M.plan_tap(SMALL, None, None, random.Random(i))['missed'] for i in range(N))
        self.assertTrue(0.025 * N <= free <= 0.055 * N, free)
        # 44 px and over is never missed, at any pace
        edge = {'x': 100, 'y': 100, 'w': 44, 'h': 44, 'id': 'e'}
        slow = M.pace('slow', {'face': 'angry', 'ageMs': 0}, 120)
        self.assertFalse(any(M.plan_tap(edge, None, slow, random.Random(i))['missed'] for i in range(N)))
        # boxed in on every side: no dead space, so no miss, and the press stays on the target
        walls = [{'x': 160, 'y': 380, 'w': 76, 'h': 20}, {'x': 160, 'y': 430, 'w': 76, 'h': 20},
                 {'x': 160, 'y': 380, 'w': 20, 'h': 70}, {'x': 216, 'y': 380, 'w': 20, 'h': 70}]
        for plan in plans(lambda r: M.plan_tap(SMALL, None, None, r, others=walls), n=500):
            self.assertFalse(plan['missed'])
            d = downs(plan)[0]
            self.assertTrue(inside(d['x'], d['y'], SMALL))

    def test_a_tap_never_lands_on_an_overlapping_control(self):
        over = {'x': 180, 'y': 418, 'w': 36, 'h': 12, 'id': 'over', 'locked': 'style held'}   # covers its lower part
        for plan in plans(lambda r: M.plan_tap(SMALL, None, None, r, others=[over])):
            d = downs(plan)[0]
            self.assertFalse(inside(d['x'], d['y'], over), plan)

    def test_hover_and_hesitation(self):
        hov = sum('hover' in M.plan_tap(BIG, None, None, random.Random(i)) for i in range(N))
        self.assertTrue(N / 40 * 0.5 <= hov <= N / 40 * 1.6, hov)    # 1 in 40
        for i in range(N):
            h = M.hesitation(True, None, random.Random(i))
            self.assertTrue(500 <= h <= 2000)
        self.assertEqual(M.hesitation(False, None, random.Random(1)), 0)
        p = M.plan_tap(BIG, None, None, random.Random(5), weighty=True)
        self.assertTrue(500 <= p['hesitateMs'] <= 2000)
        for w in ('Apply', 'Set as wallpaper', 'Run', 'Save', 'Put up', 'save  ', 'Put up in your corner'):
            self.assertTrue(M.is_weighty(w), w)
        for w in ('Walls', 'oxblood', 'Saved', 'Running man', '', None):
            self.assertFalse(M.is_weighty(w), w)


class Strokes(unittest.TestCase):
    def test_flick_numbers_in_range(self):
        for plan in plans(lambda r: M.plan_scroll('down', 'a lot', 'quick', VP, None, r)):
            self.assertEqual(plan['gesture'], 'flick')
            (s,) = strokes(plan)[:1] if not plan['overshoot'] else strokes(plan)[:1]
            self.assertTrue(100 <= plan['durationMs'] <= 250, plan['durationMs'])
            self.assertEqual(s[-1]['t'] - s[0]['t'], plan['durationMs'])
            self.assertTrue(450 <= plan['settleMs'] <= 900)
            self.assertEqual(plan['restMs'], 0)
            travel = s[0]['y'] - s[-1]['y']
            self.assertGreater(travel, 0)        # scrolling down: the thumb moves up
            if not plan['overshoot'] and not plan['short']:
                self.assertTrue(0.55 * 915 - 1 <= travel <= 0.9 * 915 + 1, travel)
            # let go while moving
            self.assertLess(plan['releaseV'][1], -0.5)
            for p in plan['points']:
                self.assertTrue(0 <= p['x'] <= 412 and 0 <= p['y'] <= 915)

    def test_drag_numbers_in_range(self):
        for plan in plans(lambda r: M.plan_scroll('up', 'a bit', 'slow', VP, None, r)):
            self.assertEqual(plan['gesture'], 'drag')
            s = strokes(plan)[0]
            self.assertTrue(300 <= plan['durationMs'] <= 600)
            self.assertTrue(80 <= plan['restMs'] <= 200)
            self.assertEqual(plan['settleMs'], 0)
            # the rest: still before the lift
            self.assertEqual((s[-1]['x'], s[-1]['y']), (s[-2]['x'], s[-2]['y']))
            self.assertAlmostEqual(s[-1]['t'] - s[-2]['t'], plan['restMs'], delta=1)
            self.assertGreater(s[-1]['y'] - s[0]['y'], 0)   # scrolling up: the thumb moves down
            self.assertEqual(plan['releaseV'], [0.0, 0.0])

    def test_strokes_curved_minimum_jerk_and_never_identical(self):
        seen = set()
        for plan in plans(lambda r: M.plan_scroll('down', 'a bit', 'slow', VP, None, r)):
            s = strokes(plan)[0]
            moving = s[:-1]   # without the rest
            self.assertGreater(bow(moving), 1.5, 'a thumb arc, never a ruler line')
            seen.add(tuple((p['t'], p['x'], p['y']) for p in plan['points']))
            # minimum-jerk: slow at both ends, fastest in the middle
            sp = [math.hypot(b['x'] - a['x'], b['y'] - a['y']) / max(1, b['t'] - a['t']) for a, b in zip(moving, moving[1:])]
            mid = max(sp)
            self.assertLess(sp[0], mid * 0.35)
            self.assertLess(sp[-1], mid * 0.35)
            k = sp.index(mid)
            self.assertTrue(len(sp) * 0.25 <= k <= len(sp) * 0.75, (k, len(sp)))
        self.assertEqual(len(seen), N)
        flicks = {tuple((p['x'], p['y']) for p in M.plan_scroll('down', 'a lot', 'quick', VP, None, random.Random(i))['points'])
                  for i in range(N)}
        self.assertEqual(len(flicks), N)
        self.assertAlmostEqual(M.min_jerk(0.5), 0.5)
        self.assertEqual(M.min_jerk(0), 0)
        self.assertEqual(M.min_jerk(1), 1)

    def test_overshoot_and_short_rates(self):
        ps = [M.plan_scroll('down', None, None, VP, None, random.Random(i)) for i in range(4 * N)]
        over = [p for p in ps if p['overshoot']]
        short = [p for p in ps if p['short']]
        self.assertTrue(4 * N / 25 * 0.7 <= len(over) <= 4 * N / 25 * 1.3, len(over))    # 1 in 25
        self.assertTrue(4 * N / 30 * 0.7 <= len(short) <= 4 * N / 30 * 1.3, len(short))  # 1 in 30
        self.assertFalse(any(p['overshoot'] and p['short'] for p in ps))
        for p in over:
            a, b = strokes(p)
            self.assertGreater(b[0]['t'], a[-1]['t'])
            self.assertGreater(b[-1]['y'] - b[0]['y'], 0)    # comes back a bit: the other way
            self.assertLess(b[-1]['y'] - b[0]['y'], p['distancePx'] * 0.3)
        for p in ps:
            if not p['overshoot']:
                self.assertEqual(len(strokes(p)), 1)

    def test_swipe_slider_back(self):
        car = {'x': 20, 'y': 200, 'w': 372, 'h': 220, 'id': 'car'}
        for plan in plans(lambda r: M.plan_swipe(car, 'left', None, r)):
            s = plan['points']
            self.assertTrue(150 <= plan['durationMs'] <= 300)
            self.assertLess(s[-1]['x'], s[0]['x'])
            self.assertGreater(s[0]['x'] - s[-1]['x'], car['w'] * 0.35)
            for p in s:
                self.assertTrue(car['y'] - 10 <= p['y'] <= car['y'] + car['h'] + 10)
            self.assertNotEqual(plan['releaseV'][0], 0)
        right = M.plan_swipe(car, 'right', None, random.Random(1))['points']
        self.assertGreater(right[-1]['x'], right[0]['x'])
        track = {'x': 40, 'y': 500, 'w': 300, 'h': 32, 'id': 'bright'}
        vals = []
        for plan in plans(lambda r: M.plan_slider(track, 0.2, 0.7, None, r)):
            self.assertTrue(300 <= plan['durationMs'] <= 600)
            self.assertTrue(80 <= plan['restMs'] <= 200)
            self.assertAlmostEqual(plan['points'][0]['x'], 40 + 0.2 * 300, delta=10)
            self.assertAlmostEqual(plan['points'][-1]['x'], 40 + 0.7 * 300, delta=10)
            vals.append(plan['value'])
        self.assertAlmostEqual(statistics.mean(vals), 0.7, delta=0.01)
        self.assertGreater(len(set(vals)), 100)
        for plan in plans(lambda r: M.plan_back(None, r)):
            s = plan['points']
            self.assertEqual(plan['kind'], 'back')
            self.assertTrue(150 <= plan['durationMs'] <= 250)
            self.assertLessEqual(s[0]['x'], 6.5)               # from the left edge
            self.assertGreater(s[-1]['x'] - s[0]['x'], 100)
            self.assertGreater(plan['releaseV'][0], 0)


class Typing(unittest.TestCase):
    def test_rate_and_timings(self):
        rates, gaps_in, bs = [], [], []
        for i in range(400):
            plan = M.plan_type(CASUAL, 'casual', None, random.Random(i))
            keys = plan['keys']
            self.assertEqual(plan['kind'], 'keys')
            self.assertEqual(keys[0]['t'], 0)
            self.assertTrue(500 <= plan['latencyMs'] <= 2000)     # before a sentence
            ts = [k['t'] for k in keys]
            self.assertEqual(ts, sorted(ts))
            rates.append(len(CASUAL) / ((ts[-1] + plan['latencyMs']) / 1000))
            for a, b in zip(keys, keys[1:]):
                if b['key'] == 'Backspace':
                    bs.append(b['t'] - a['t'])
        self.assertAlmostEqual(statistics.mean(rates), 3.0, delta=0.6)   # about three letters a second
        self.assertTrue(bs)
        for g in bs:
            self.assertTrue(119 <= g <= 181, g)
        # in a word 180-260; a word start 150-400 more; a sentence start 0.5-2 s; a digit about 250 more
        plain = 'abc defg hij. klm'
        lo = {'in': 10 ** 9, 'word': 10 ** 9, 'sent': 10 ** 9}
        hi = {'in': 0, 'word': 0, 'sent': 0}
        for i in range(N):
            plan = M.plan_type(plain, 'name', None, random.Random(i))
            ks = plan['keys']
            if any(k.get('slip') for k in ks):
                continue
            t = [k['t'] for k in ks]
            for idx, kind in ((1, 'in'), (4, 'word'), (14, 'sent')):
                g = t[idx] - t[idx - 1]
                lo[kind], hi[kind] = min(lo[kind], g), max(hi[kind], g)
        self.assertTrue(179 <= lo['in'] and hi['in'] <= 261, (lo, hi))
        self.assertTrue(329 <= lo['word'] and hi['word'] <= 661, (lo, hi))
        self.assertTrue(499 <= lo['sent'] and hi['sent'] <= 2001, (lo, hi))
        d = [M.plan_type('a1', 'name', None, random.Random(i))['keys'] for i in range(N)]
        d = [k[1]['t'] - k[0]['t'] for k in d if len(k) == 2]
        self.assertTrue(180 + 200 <= min(d) and max(d) <= 260 + 300, (min(d), max(d)))

    def test_slip_rate_quick_fixes_and_left_in(self):
        letters = sum(1 for c in CASUAL if c.lower() in M.NEIGHBOURS)
        words = len(CASUAL.split())
        slips = left = 0
        fixes = {'quick': 0, 'late': 0, 'left': 0}
        for i in range(N):
            plan = M.plan_type(CASUAL, 'casual', None, random.Random(i))
            slips += plan['slips']
            left += plan['leftIn']
            ks = plan['keys']
            for j, k in enumerate(ks):
                if not k.get('slip'):
                    continue
                fixes[k['fix']] += 1
                self.assertNotEqual(k['key'], ' ')
                after = [x['key'] for x in ks[j + 1:]]
                if k['fix'] == 'quick':      # seen within one to three letters: a backspace among the next three keys
                    self.assertIn('Backspace', after[:3])
                elif k['fix'] == 'left':
                    self.assertNotIn('Backspace', after[:1])
        self.assertEqual(sum(fixes.values()), slips)
        quick = fixes['quick']
        rate = slips / (letters * N)
        self.assertAlmostEqual(rate, 1 / 35, delta=0.006)             # about once in 35 letters
        self.assertAlmostEqual(quick / slips, 0.7, delta=0.05)         # 70% seen within one to three letters
        self.assertAlmostEqual(left / (words * N), 0.02, delta=0.006)  # about 2% of words in casual text
        # code and addresses: at most 1% of words; names: none, ever, at any pace
        cl = sum(M.plan_type(CODE, 'code', None, random.Random(i))['leftIn'] for i in range(N))
        self.assertLessEqual(cl / (len(CODE.split()) * N), 0.01)
        slow = M.pace('slow', {'face': 'annoyed', 'ageMs': 5}, 60)
        cl = sum(M.plan_type(CODE, 'address', slow, random.Random(i))['leftIn'] for i in range(N))
        self.assertLessEqual(cl / (len(CODE.split()) * N), 0.01)
        for name in NAMES:
            for i in range(N // 4):
                for p in (None, slow):
                    plan = M.plan_type(name, 'name', p, random.Random(i))
                    self.assertEqual(plan['typed'], name)
                    self.assertEqual(plan['leftIn'], 0)
        named = sum(M.plan_type(n, 'handle', slow, random.Random(i))['slips'] for n in NAMES for i in range(200))
        self.assertGreater(named, 0)   # he still slips on names; he just always fixes them

    def test_typed_is_the_text_but_for_the_slips_left_in(self):
        for i in range(N):
            plan = M.plan_type(CASUAL, 'casual', None, random.Random(i))
            typed = plan['typed']
            self.assertEqual(len(typed), len(CASUAL))
            diffs = [j for j, (a, b) in enumerate(zip(typed, CASUAL)) if a != b]
            if plan['leftIn'] == 0:
                self.assertEqual(typed, CASUAL)
            for j in diffs:
                self.assertIn(typed[j].lower(), M.NEIGHBOURS[CASUAL[j].lower()])
        multi = 'line one\nline two\tend'
        plan = M.plan_type(multi, 'code', None, random.Random(2))
        self.assertIn('Enter', [k['key'] for k in plan['keys']])
        self.assertIn('Tab', [k['key'] for k in plan['keys']])
        self.assertEqual(M.plan_type('', 'casual', None, random.Random(1))['keys'], [])
        self.assertEqual(M.field_kind('Handle'), 'name')
        self.assertEqual(M.field_kind('url'), 'code')
        self.assertEqual(M.field_kind('whatever'), 'casual')

    def test_neighbours_are_qwerty(self):
        self.assertEqual(set(M.NEIGHBOURS['s']), set('adwezx'))
        self.assertEqual(set(M.NEIGHBOURS['q']), set('w12a'))
        self.assertIsNone(M.neighbour('!', random.Random(1)))
        self.assertTrue(M.neighbour('G', random.Random(1)).isupper())


class Seeds(unittest.TestCase):
    def test_same_seed_same_plan_other_seed_other_plan(self):
        calls = [
            lambda r: M.plan_tap(SMALL, {'x': 10, 'y': 10}, None, r, others=[BIG]),
            lambda r: M.plan_hold(BIG, None, None, r),
            lambda r: M.plan_scroll('down', 'a lot', 'quick', VP, None, r),
            lambda r: M.plan_swipe(BIG, 'right', None, r),
            lambda r: M.plan_slider(BIG, 0, 1, None, r),
            lambda r: M.plan_back(None, r),
            lambda r: M.plan_type(CASUAL, 'casual', None, r),
            lambda r: M.take_in_ms('glance', 0, True, None, r),
        ]
        for fn in calls:
            self.assertEqual(fn(random.Random(42)), fn(random.Random(42)))
            self.assertNotEqual(fn(random.Random(42)), fn(random.Random(43)))
        a, b = M.Motor.rng('s4', 6), M.Motor.rng('s4', 6)
        self.assertEqual(M.plan_tap(BIG, None, None, a), M.plan_tap(BIG, None, None, b))
        self.assertNotEqual(M.Motor.rng('s4', 6).random(), M.Motor.rng('s4', 7).random())
        m = M.init(None)
        self.assertEqual(m.plan_back(None, M.Motor.rng(1)), M.plan_back(None, M.Motor.rng(1)))


class Pace(unittest.TestCase):
    def test_bands(self):
        for band, (dur, slip) in {'sharp': (0.85, 0.7), 'fine': (1.0, 1.0), 'low': (1.2, 1.3), 'slow': (1.45, 1.6)}.items():
            p = M.pace(band)
            self.assertAlmostEqual(p['dur'], dur)
            self.assertAlmostEqual(p['read'], dur)
            self.assertAlmostEqual(p['slip'], slip)
            self.assertAlmostEqual(p['over'], slip)
            self.assertEqual(p['band'], band)
        self.assertEqual(M.pace('wide awake')['band'], 'sharp')    # life.js's own names
        self.assertEqual(M.pace('sleepy')['band'], 'slow')
        self.assertEqual(M.pace('nonsense')['band'], 'fine')
        self.assertEqual(M.pace(None), M.FINE)

    def test_mood_while_fresh(self):
        f = lambda face, age=1000: M.pace('fine', {'face': face, 'ageMs': age})  # noqa: E731
        for face in ('annoyed', 'angry'):
            self.assertAlmostEqual(f(face)['dur'], 0.85)
            self.assertAlmostEqual(f(face)['over'], 1.5)
            self.assertAlmostEqual(f(face)['slip'], 1.0)
        for face in ('grin', 'smile', 'surprised', 'think'):
            self.assertAlmostEqual(f(face)['dur'], 1.0)
            self.assertAlmostEqual(f(face)['read'], 1.15)
        for face in ('sad', 'worried'):
            self.assertAlmostEqual(f(face)['dur'], 1.2)
        self.assertEqual(f('annoyed', 60000), M.FINE)        # stale at 60 s
        self.assertEqual(f('annoyed', 59999)['face'], 'annoyed')
        self.assertEqual(M.pace('fine', {'face': 'annoyed'}), M.FINE)   # no age: not fresh
        self.assertEqual(f('neutral'), M.FINE)
        self.assertAlmostEqual(M.pace('fine', 'angry')['dur'], 0.85)
        self.assertAlmostEqual(M.pace('low', {'name': 'annoyed', 'ageMs': 0})['dur'], 1.2 * 0.85)
        self.assertAlmostEqual(M.pace('slow', {'face': 'annoyed', 'ageMs': 0})['over'], 1.6 * 1.5)

    def test_fatigue_ten_phone_minutes_count_as_twenty_of_talk(self):
        # life.js: fatigue +2 per 10 minutes of talk, capped at 20: ten minutes on his phone take 4 off his energy
        self.assertAlmostEqual(M.pace('fine', None, 10)['energy'], 65 - 4)
        self.assertAlmostEqual(M.pace('fine', None, 50)['energy'], 65 - 20)
        self.assertAlmostEqual(M.pace('fine', None, 500)['energy'], 65 - 20)
        durs = [M.pace('sharp', None, m)['dur'] for m in range(0, 80, 5)]
        self.assertEqual(durs, sorted(durs))
        self.assertGreater(durs[-1], 0.85)
        self.assertLessEqual(max(M.pace(b, None, 600)['dur'] for b in M.BANDS), 1.45)
        self.assertAlmostEqual(M.pace('slow', None, 60)['dur'], 1.45)
        self.assertGreater(M.pace('fine', None, 30)['slip'], 1.0)
        self.assertEqual(M.pace('fine', None, -5), M.FINE)
        self.assertEqual(M.pace('fine', None, 'x'), M.FINE)

    def test_pace_multiplies_the_numbers(self):
        slow, sharp = M.pace('slow'), M.pace('sharp')
        for i in range(N):
            r = random.Random(i)
            self.assertTrue(60 * 1.45 - 1 <= M.plan_tap(BIG, None, slow, r)['points'][1]['t'] <= 150 * 1.45 + 1)
            self.assertTrue(100 * 0.85 - 1 <= M.plan_scroll('down', 'a lot', 'quick', VP, sharp, r)['durationMs'] <= 250 * 0.85 + 1)
            self.assertTrue(500 * 1.45 - 1 <= M.hesitation(True, slow, r) <= 2000 * 1.45 + 1)
        ts = statistics.mean(M.plan_type(CASUAL, 'casual', slow, random.Random(i))['keys'][-1]['t'] for i in range(200))
        tf = statistics.mean(M.plan_type(CASUAL, 'casual', None, random.Random(i))['keys'][-1]['t'] for i in range(200))
        self.assertGreater(ts, tf * 1.3)
        miss_slow = sum(M.plan_tap(SMALL, None, slow, random.Random(i))['missed'] for i in range(4 * N))
        miss_sharp = sum(M.plan_tap(SMALL, None, sharp, random.Random(i))['missed'] for i in range(4 * N))
        self.assertGreater(miss_slow, miss_sharp * 1.6)
        over_mad = sum(M.plan_scroll('down', None, None, VP, M.pace('fine', 'annoyed'), random.Random(i))['overshoot']
                       for i in range(4 * N))
        self.assertAlmostEqual(over_mad / (4 * N), 1.5 / 25, delta=0.015)


class TakeIn(unittest.TestCase):
    def test_by_mode_and_word_count(self):
        for i in range(N):
            r = random.Random(i)
            self.assertTrue(1200 <= M.take_in_ms('glance', 40, False, None, r) <= 2500)
            self.assertTrue(2000 <= M.take_in_ms('glance', 40, True, None, r) <= 4000)
            self.assertTrue(2000 <= M.take_in_ms('closer', 40, False, None, r) <= 6000)
            self.assertTrue(2000 <= M.take_in_ms('look closer', 0, False, None, r) <= 6000)
            self.assertTrue(800 <= M.take_in_ms('glance', 0, False, M.pace('sharp', 'annoyed'), r))
        # skim: words x 0.3 at 220 a minute, at least 2 s
        self.assertEqual(M.take_in_ms('skim', 10), 2000)
        self.assertEqual(M.take_in_ms('skim', 1000), round(1000 * 0.3 / 220 * 60000))
        # read: words at 220 a minute, 3 to 90 s
        self.assertEqual(M.take_in_ms('read', 5), 3000)
        self.assertEqual(M.take_in_ms('read', 220), 60000)
        self.assertEqual(M.take_in_ms('read', 110), 30000)
        self.assertEqual(M.take_in_ms('read', 5000), 90000)
        reads = [M.take_in_ms('read', n) for n in range(0, 400, 10)]
        self.assertEqual(reads, sorted(reads))
        self.assertLess(M.take_in_ms('skim', 250), M.take_in_ms('read', 250))
        # his pace multiplies every take-in time, reading moods included
        self.assertEqual(M.take_in_ms('read', 220, False, M.pace('slow')), round(60000 * 1.45))
        self.assertEqual(M.take_in_ms('read', 220, False, M.pace('fine', {'face': 'grin', 'ageMs': 10})), round(60000 * 1.15))
        self.assertEqual(M.take_in_ms('glance', 0, False), round(1850))
        with self.assertRaises(ValueError):
            M.take_in_ms('stare', 10)

    def test_at_most_90_s_a_screenful_after_his_pace(self):
        # design 3.2: a long page read at his slowest, saddest, most tired pace still holds a screenful 90 s at most
        slowest = M.pace('slow', {'face': 'sad', 'ageMs': 0}, 600)
        self.assertGreater(slowest['read'], 1.6)
        self.assertEqual(M.take_in_ms('read', 5000, False, slowest), 90000)
        self.assertEqual(M.take_in_ms('read', 300, False, slowest), 90000)      # 81.8 s of words, past 90 s at this pace
        self.assertEqual(M.take_in_ms('skim', 20000, False, None), 90000)       # a skim of a huge screenful too
        for i in range(N):
            r = random.Random(i)
            for mode, words in (('glance', 0), ('skim', 9000), ('read', 9000), ('closer', 0)):
                self.assertLessEqual(M.take_in_ms(mode, words, True, slowest, r), 90000, mode)
        # under the ceiling his pace still multiplies
        self.assertEqual(M.take_in_ms('read', 110, False, M.pace('slow')), round(30000 * 1.45))
        self.assertEqual(M.take_in_ms('read', 5000, False, M.pace('sharp')), round(90000 * 0.85))


if __name__ == '__main__':
    unittest.main(verbosity=1)
