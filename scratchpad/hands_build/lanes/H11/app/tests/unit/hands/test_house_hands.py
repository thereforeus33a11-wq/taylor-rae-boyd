#!/usr/bin/env python3
"""The house for his hands (H1a): the switches and house.hands (shape, defaults, ranges), the direction rule (toward
safe open to every page, away from safe only from the owner's paired page) on /api/house and /api/setup, the four ways
into the house, papers restore and forget, the new Safety items, house_changes, the Wrist while he's on his phone, and
hands/safety.py. Each server case runs serve.py on its own port with scratch data under LIVE2/testdata.

    python3 -B tests/unit/hands/test_house_hands.py
"""
import ast
import os
import sys
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tests', 'unit', 'life'))
sys.path.insert(0, ROOT)
import test_server as TS  # noqa: E402
from hands import safety as HSAFETY  # noqa: E402

setUpModule, tearDownModule = TS.setUpModule, TS.tearDownModule

SW = ('hands', 'screen', 'style', 'addons')
TICKS = ('buzz', 'torch', 'show', 'share', 'speak', 'ttsFallback', 'wallpaper', 'lockScreen', 'brightness', 'volume')
NEW_SAFETY = ('refusalStop', 'batteryStop', 'phoneLimits', 'captionFloor', 'addons')
HANDS_DEFAULT = {'phoneAllowed': {k: False for k in TICKS}, 'sight': 'words',
                 'caps': {'looksPerHour': None, 'looksPerDay': None, 'sessionLooks': None, 'sessionMinutes': None,
                          'fetchesPerHour': None, 'fetchKB': None},
                 'spendPerHourCents': 60, 'spendPerDayCents': 300, 'balanceFloorCents': 200, 'addonsGoLive': 'now',
                 'putBackOnEnd': False, 'topTint': 'on'}

# away from safe: (patch, what house_loosens names). Each is refused from an unpaired page and taken from a paired one.
AWAY = [({'switches': {'hands': 'on'}}, ['switches.hands']),
        ({'switches': {'screen': 'on'}}, ['switches.screen']),
        ({'switches': {'style': 'on'}}, ['switches.style']),
        ({'switches': {'addons': 'on'}}, ['switches.addons'])] + \
       [({'hands': {'phoneAllowed': {k: True}}}, ['hands.phoneAllowed.' + k]) for k in TICKS] + \
       [({'hands': {'caps': {'looksPerHour': 41}}}, ['hands.caps.looksPerHour']),
        ({'hands': {'caps': {'looksPerDay': 2000}}}, ['hands.caps.looksPerDay']),
        ({'hands': {'caps': {'sessionLooks': 41}}}, ['hands.caps.sessionLooks']),
        ({'hands': {'caps': {'sessionMinutes': 16}}}, ['hands.caps.sessionMinutes']),
        ({'hands': {'caps': {'fetchesPerHour': 31}}}, ['hands.caps.fetchesPerHour']),
        ({'hands': {'caps': {'fetchKB': 65}}}, ['hands.caps.fetchKB']),
        ({'hands': {'spendPerHourCents': 61}}, ['hands.spendPerHourCents']),
        ({'hands': {'spendPerDayCents': 301}}, ['hands.spendPerDayCents']),
        ({'hands': {'balanceFloorCents': 199}}, ['hands.balanceFloorCents']),
        ({'closed': {'capUsd': 0.51}}, ['closed.capUsd']),
        ({'closed': {'closedTextsPerDay': 5}}, ['closed.closedTextsPerDay']),
        ({'closed': {'closedTextGapMin': 89}}, ['closed.closedTextGapMin']),
        ({'senses': {'place': 'on'}}, ['senses.place']),
        ({'senses': {'camClosed': 'on'}}, ['senses.camClosed']),
        ({'senses': {'micClosed': 'on'}}, ['senses.micClosed']),
        ({'senses': {'clipboard': 'on'}}, ['senses.clipboard']),
        ({'senses': {'fit': 'on'}}, ['senses.fit']),
        ({'switches': {'safety': 'off'}}, ['master'])] + \
       [({'safety': {k: 'off'}}, [k]) for k in NEW_SAFETY]

# toward safe, or not the pairing's business: taken from any page
OPEN = [{'switches': {'hands': 'off', 'screen': 'off', 'style': 'off', 'addons': 'off'}},
        {'hands': {'caps': {'looksPerHour': 39, 'sessionMinutes': 5}}},
        {'hands': {'spendPerHourCents': 0, 'spendPerDayCents': 10, 'balanceFloorCents': 500}},
        {'hands': {'addonsGoLive': 'ask', 'putBackOnEnd': True, 'topTint': 'off', 'sight': 'words'}},
        {'closed': {'capUsd': 0.1, 'closedTextsPerDay': 1, 'closedTextGapMin': 120, 'life': 'off', 'texts': 'off'}},
        {'closed': {'life': 'on', 'texts': 'on'}},
        {'senses': {'motion': 'off', 'light': 'on', 'place': 'off'}},
        {'switches': {'eyes': 'off', 'ears': 'off', 'voice': 'off', 'mind': 'paused'}},
        {'switches': {'eyes': 'on', 'ears': 'on', 'voice': 'on', 'mind': 'awake', 'will': 'on'}},
        {'quietHours': {'on': False}}, {'privacy': 'standard'}, {'awake': {'wakeLock': 'off'}},
        {'notifications': {'enabled': False}},
        {'safety': {k: 'on' for k in NEW_SAFETY}}]


class Pure(unittest.TestCase):
    """The rules as functions (serve.py loaded in this process; no server)."""

    @classmethod
    def setUpClass(cls):
        cls.m = TS.load_serve('taylor_serve_house_hands')

    def test_shape_and_defaults(self):
        m = self.m
        h = m.default_house()
        self.assertEqual(m.HANDS_SWITCHES, SW)
        self.assertEqual(m.PHONE_TICKS, TICKS)
        self.assertEqual(m.HAND_MOVES, TICKS[:6])
        self.assertEqual(m.PHONESET_TICKS, TICKS[6:])
        for k in SW:
            self.assertEqual(h['switches'][k], 'off', k)
        self.assertNotIn('phone', h['switches'])
        self.assertEqual(h['hands'], HANDS_DEFAULT)
        self.assertEqual(m.SAFETY_ITEMS, ('privacy', 'honesty', 'breaker', 'handsLimits') + NEW_SAFETY)
        self.assertEqual(m.SAFETY_RESERVED, ('approval', 'money', 'moneyCap', 'apps'))
        self.assertEqual(h['safety'], dict({k: 'on' for k in m.SAFETY_ITEMS}, breakerLimit=None))
        # an old house (alive3's hands block, no new keys) reads with every new key at its default
        old = {'switches': {'hands': 'on'}, 'hands': {'phoneAllowed': {'buzz': True}}, 'safety': {'privacy': 'on'}}
        h2 = m.apply_house_patch(m.default_house(), old, strict=False)
        self.assertEqual(h2['hands'], dict(HANDS_DEFAULT, phoneAllowed=dict(HANDS_DEFAULT['phoneAllowed'], buzz=True)))
        for k in SW[1:]:
            self.assertEqual(h2['switches'][k], 'off')
        for k in NEW_SAFETY:
            self.assertTrue(m.safety_on(h2, k), 'a missing item reads on: ' + k)

    def test_ranges(self):
        m, base = self.m, self.m.default_house()
        good = [{'caps': {'looksPerHour': 1}}, {'caps': {'looksPerHour': 200}}, {'caps': {'looksPerDay': 2000}},
                {'caps': {'sessionLooks': 5}}, {'caps': {'sessionMinutes': 120}}, {'caps': {'fetchesPerHour': 600}},
                {'caps': {'fetchKB': 16}}, {'caps': {'fetchKB': 512, 'looksPerHour': None}},
                {'spendPerHourCents': 0}, {'spendPerHourCents': 1000}, {'spendPerDayCents': 5000},
                {'balanceFloorCents': 10000}, {'addonsGoLive': 'ask'}, {'putBackOnEnd': True}, {'topTint': 'off'},
                {'sight': 'words'}, {'phoneAllowed': {'wallpaper': True, 'buzz': False}}]
        for hp in good:
            h = m.apply_house_patch(base, {'hands': hp})
            for k, v in hp.items():
                if isinstance(v, dict):
                    for kk, vv in v.items():
                        self.assertEqual(h['hands'][k][kk], vv, hp)
                else:
                    self.assertEqual(h['hands'][k], v, hp)
        bad = [({'caps': {'looksPerHour': 0}}, 'hands.caps.looksPerHour is a whole number from 1 to 200, or null'),
               ({'caps': {'looksPerHour': 201}}, 'hands.caps.looksPerHour is a whole number from 1 to 200, or null'),
               ({'caps': {'looksPerDay': 2001}}, 'hands.caps.looksPerDay is a whole number from 1 to 2000, or null'),
               ({'caps': {'sessionLooks': 4}}, 'hands.caps.sessionLooks is a whole number from 5 to 200, or null'),
               ({'caps': {'sessionMinutes': 121}}, 'hands.caps.sessionMinutes is a whole number from 5 to 120, or null'),
               ({'caps': {'fetchesPerHour': 601}}, 'hands.caps.fetchesPerHour is a whole number from 1 to 600, or null'),
               ({'caps': {'fetchKB': 15}}, 'hands.caps.fetchKB is a whole number from 16 to 512, or null'),
               ({'caps': {'fetchKB': 64.5}}, 'hands.caps.fetchKB is a whole number from 16 to 512, or null'),
               ({'caps': {'fetchKB': True}}, 'hands.caps.fetchKB is a whole number from 16 to 512, or null'),
               ({'caps': {'looks': 3}}, 'hands.caps.looks: not in this version'),
               ({'caps': 5}, 'hands.caps must be an object'),
               ({'spendPerHourCents': 1001}, 'hands.spendPerHourCents is a whole number of cents from 0 to 1000'),
               ({'spendPerDayCents': -1}, 'hands.spendPerDayCents is a whole number of cents from 0 to 5000'),
               ({'balanceFloorCents': 10001}, 'hands.balanceFloorCents is a whole number of cents from 0 to 10000'),
               ({'balanceFloorCents': '200'}, 'hands.balanceFloorCents is a whole number of cents from 0 to 10000'),
               ({'sight': 'pictures'}, 'hands.sight must be words'),
               ({'addonsGoLive': 'later'}, 'hands.addonsGoLive must be now or ask'),
               ({'topTint': True}, 'hands.topTint must be on or off'),
               ({'putBackOnEnd': 'yes'}, 'hands.putBackOnEnd must be true or false'),
               ({'phoneAllowed': {'wallpaper': 'yes'}}, 'hands.phoneAllowed.wallpaper must be true or false'),
               ({'phoneAllowed': {'camera': True}}, 'hands.phoneAllowed.camera: not in this version'),
               ({'styleHeld': True}, 'hands.styleHeld: not in this version'),
               ({'phone': 'on'}, 'hands.phone: not in this version')]
        for hp, err in bad:
            with self.assertRaises(ValueError) as c:
                m.apply_house_patch(base, {'hands': hp})
            self.assertEqual(str(c.exception), err, hp)
        for sw in ({'phone': 'on'}, {'screen': 'yes'}, {'style': True}, {'addons': 'maybe'}):
            k = next(iter(sw))
            if k == 'phone':
                h = m.apply_house_patch(base, {'switches': sw})
                self.assertNotIn('phone', h['switches'], 'there is no Phone settings switch')
                continue
            with self.assertRaises(ValueError) as c:
                m.apply_house_patch(base, {'switches': sw})
            self.assertEqual(str(c.exception), 'switches.%s must be on or off' % k)
        # a junk value in a stored house is dropped (strict off), the rest kept
        h = m.apply_house_patch(base, {'hands': {'caps': {'looksPerHour': 999, 'fetchKB': 32}, 'topTint': 7}}, strict=False)
        self.assertEqual((h['hands']['caps']['looksPerHour'], h['hands']['caps']['fetchKB'], h['hands']['topTint']),
                         (None, 32, 'on'))

    def test_the_direction_rule(self):
        m, base = self.m, self.m.default_house()
        for patch, what in AWAY:
            self.assertEqual(m.house_loosens(base, m.apply_house_patch(base, patch)), what, patch)
        for patch in OPEN:
            self.assertEqual(m.house_loosens(base, m.apply_house_patch(base, patch)), [], patch)
        # a cap is raised by its effective number: null over an owner number below the house default raises it, null
        # over one above lowers it; Free will on (which raises the defaults) is never a raise here
        low = m.apply_house_patch(base, {'hands': {'caps': {'looksPerHour': 10}}})
        high = m.apply_house_patch(base, {'hands': {'caps': {'looksPerHour': 150}}})
        cleared = {'hands': {'caps': {'looksPerHour': None}}}
        self.assertEqual(m.house_loosens(low, m.apply_house_patch(low, cleared)), ['hands.caps.looksPerHour'])
        self.assertEqual(m.house_loosens(high, m.apply_house_patch(high, cleared)), [])
        self.assertEqual(m.house_loosens(base, m.apply_house_patch(base, {'switches': {'will': 'on'}})), [])
        # add-ons going live without the owner's OK; the put-back tick off
        ask = m.apply_house_patch(base, {'hands': {'addonsGoLive': 'ask', 'putBackOnEnd': True}})
        self.assertEqual(m.house_loosens(ask, m.apply_house_patch(ask, {'hands': {'addonsGoLive': 'now'}})),
                         ['hands.addonsGoLive'])
        self.assertEqual(m.house_loosens(ask, m.apply_house_patch(ask, {'hands': {'putBackOnEnd': False}})),
                         ['hands.putBackOnEnd'])
        # several at once are all named; the old Safety rule is still part of it
        many = m.apply_house_patch(base, {'switches': {'hands': 'on', 'screen': 'on'}, 'safety': {'privacy': 'off'}})
        self.assertEqual(sorted(m.house_loosens(base, many)), ['privacy', 'switches.hands', 'switches.screen'])
        # house_changes names each new key, so each reaches him and the diary
        ch = m.house_changes(base, m.apply_house_patch(base, {'switches': {'style': 'on'}, 'hands': {
            'caps': {'fetchKB': 32}, 'topTint': 'off', 'phoneAllowed': {'volume': True}}, 'safety': {'phoneLimits': 'off'}}))
        self.assertEqual(sorted(ch), ['hands.caps', 'hands.phoneAllowed.volume', 'hands.topTint', 'safety.phoneLimits',
                                      'switches.style'])

    def test_apply_house_patch_has_exactly_four_callers(self):
        with open(os.path.join(ROOT, 'serve.py'), encoding='utf-8') as f:
            tree = ast.parse(f.read())
        callers = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Call) and getattr(sub.func, 'id', getattr(sub.func, 'attr', None)) == 'apply_house_patch':
                        callers.add(node.name)
            elif isinstance(node, ast.Name) and node.id == 'apply_house_patch' and isinstance(node.ctx, ast.Load):
                pass
        self.assertEqual(callers, {'set_house', 'setup', 'papers_restore', 'load_house'})
        # and no other way to reach it: never passed around by name outside a call
        names = [n for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id == 'apply_house_patch']
        calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, 'id', None) == 'apply_house_patch']
        self.assertEqual(len(names), len(calls), 'apply_house_patch is only ever called, never handed on')
        for d in ('alive', 'hands', 'runner'):
            for name in os.listdir(os.path.join(ROOT, d)):
                if name.endswith(('.py', '.mjs', '.js')):
                    with open(os.path.join(ROOT, d, name), encoding='utf-8') as f:
                        self.assertNotIn('apply_house_patch', f.read(), name)

    def test_hands_safety_reads_through_serve(self):
        m = self.m
        h = m.default_house()
        ctx = types.SimpleNamespace(safety_on=m.safety_on, safety_master=m.safety_master, breaker_cap=m.breaker_cap,
                                    load_house=lambda: h)
        S = HSAFETY.init(ctx)
        for k in HSAFETY.HANDS_ITEMS:
            self.assertTrue(S.on(k), k)
            self.assertTrue(S.on(k, {}), 'missing reads on: ' + k)
        self.assertTrue(S.master())
        self.assertIsNone(S.cap())
        off = m.apply_house_patch(h, {'safety': {'batteryStop': 'off', 'breakerLimit': 60}})
        self.assertFalse(S.on('batteryStop', off))
        self.assertTrue(S.on('refusalStop', off))
        self.assertEqual(S.cap(off), 60)
        master = m.apply_house_patch(h, {'switches': {'safety': 'off'}})
        self.assertFalse(S.master(master))
        for k in HSAFETY.HANDS_ITEMS:
            self.assertFalse(S.on(k, master), 'the master off covers ' + k)
        self.assertEqual(S.cap(master), float('inf'))
        self.assertEqual(set(HSAFETY.HANDS_ITEMS) - set(m.SAFETY_ITEMS), set())
        # alive/ gets the same owner check as the house (late-bound: owner_ok is defined after ALIVE is built)
        seen = []
        real, m.PAIR = m.PAIR, types.SimpleNamespace(owner_ok=lambda h: seen.append(h) or h == 'paired')
        try:
            self.assertTrue(m.ALIVE.api.owner_ok('paired'))
            self.assertFalse(m.ALIVE.api.owner_ok('stranger'))
        finally:
            m.PAIR = real
        self.assertEqual(seen, ['paired', 'stranger'])

    def test_the_wrist_while_he_is_on_his_phone(self):
        m = TS.load_serve('taylor_serve_house_hands_wrist')      # its own copy: Termux and the house stood in for
        runs = []
        m.TERMUX = types.SimpleNamespace(ok=lambda cmd: True, run=lambda args, **kw: runs.append(list(args)) or '')
        m.shutil = types.SimpleNamespace(which=lambda c: '/bin/' + c)
        m.CFG.port = 8765
        m.load_house = lambda: m.default_house()
        W = m.Wrist()
        h = m.default_house()
        content = lambda a: a[a.index('--content') + 1]
        self.assertEqual(content(W.args(h)), "Taylor's awake · eyes on · ears on")
        W.session('s1', wait=True)
        shot = [a for a in runs if a[a.index('--id') + 1] == 'taylor-screen']
        self.assertEqual(len(shot), 1)
        a = shot[0]
        self.assertEqual((a[a.index('--group') + 1], a[a.index('--priority') + 1], content(a)),
                         ('taylor', 'low', "Taylor's on his phone"))
        self.assertEqual(a[a.index('--button1') + 1], 'Stop his screen')
        self.assertIn('{"patch":{"switches":{"screen":"off"}}}', a[a.index('--button1-action') + 1])
        self.assertNotIn('--button2', a)
        main = [x for x in runs if x[x.index('--id') + 1] == 'taylor-wrist'][-1]
        self.assertEqual(content(main), "Taylor's awake · eyes on · ears on · on his phone")
        self.assertEqual(main[main.index('--group') + 1], 'taylor')
        runs.clear()
        W.session(None, wait=True)
        self.assertEqual(runs[0], ['termux-notification-remove', 'taylor-screen'])
        self.assertEqual(content(runs[1]), "Taylor's awake · eyes on · ears on")
        runs.clear()
        W.session('s2', wait=True)
        runs.clear()
        W.remove()
        self.assertEqual(runs, [['termux-notification-remove', 'taylor-screen'], ['termux-notification-remove', 'taylor-wrist']])


class OnServer(TS.Base):
    def test_away_from_safe_needs_the_paired_page_and_toward_safe_never_does(self):
        s = self.srv.start()
        self.setup_done(s)
        for patch, what in AWAY:
            st, _, b, _ = s.post('/api/house', {'patch': patch, 'confirm': 'safety'})
            self.assertEqual((st, b.get('error'), b.get('loosens')), (403, 'pair', what), patch)
        h0 = s.get('/api/house')[2]
        for patch in OPEN:
            st, _, b, _ = s.post('/api/house', {'patch': patch})
            self.assertEqual(st, 200, (patch, b))
        # the Wrist's buttons (fixed JSON, no cookie, a bare patch) still work: Stop his screen, Pause, Eyes
        for patch in ({'switches': {'screen': 'off'}}, {'switches': {'mind': 'paused'}}, {'switches': {'eyes': 'off'}}):
            self.assertEqual(s.post('/api/house', {'patch': patch})[0], 200, patch)
        s.post('/api/house', {'patch': {'switches': {'mind': 'awake'}, 'senses': {'motion': 'on'}}})
        # from the owner's paired page: each is taken (Safety items with the plain confirm, as before)
        s.pair()
        for patch, what in AWAY:
            if 'safety' in patch or (patch.get('switches') or {}).get('safety'):
                st, _, b, _ = s.post('/api/house', {'patch': patch})
                self.assertEqual((st, b.get('error')), (400, 'confirm needed'), patch)
            st, _, b, _ = s.post('/api/house', {'patch': patch, 'confirm': 'safety'})
            self.assertEqual(st, 200, (patch, b))
        h = s.get('/api/house')[2]
        for k in SW:
            self.assertEqual(h['switches'][k], 'on', k)
        self.assertTrue(all(h['hands']['phoneAllowed'][k] for k in TICKS))
        self.assertEqual(h['hands']['caps']['fetchKB'], 65)
        # the diary says which page did it, never the cookie
        d = [x for x in self.jsonl('diary.jsonl') if x.get('kind') in ('house', 'safety')]
        self.assertEqual([x['owner'] for x in d if x.get('changed') == ['setup']], [False])
        self.assertTrue(d and all('owner' in x for x in d))
        self.assertTrue(any(x['owner'] for x in d) and any(not x['owner'] for x in d))
        with open(self.dpath('diary.jsonl'), encoding='utf-8') as f:
            self.assertNotIn(s.cookie.split('=')[1], f.read())
        # back toward safe from an unpaired page: everything off at once
        st, _, h2, _ = s.req('POST', '/api/house', {'patch': {'switches': {k: 'off' for k in SW + ('safety',)} | {'safety': 'on'},
                                                               'safety': {k: 'on' for k in NEW_SAFETY},
                                                               'hands': {'phoneAllowed': {k: False for k in TICKS}}}},
                             owner=False)
        self.assertEqual(st, 200, h2)
        self.assertTrue(all(h2['switches'][k] == 'off' for k in SW))
        self.assertTrue(all(h2['safety'][k] == 'on' for k in NEW_SAFETY))
        self.assertEqual(h0['switches']['hands'], 'off')

    def test_setup_cant_loosen_without_the_pairing(self):
        s = self.srv.start()
        self.accept(s)
        for house, what in (({'switches': {'hands': 'on'}}, ['switches.hands']),
                            ({'switches': {'screen': 'on', 'eyes': 'on'}}, ['switches.screen']),
                            ({'hands': {'caps': {'looksPerDay': 300}}}, ['hands.caps.looksPerDay']),
                            ({'hands': {'phoneAllowed': {'wallpaper': True}}}, ['hands.phoneAllowed.wallpaper']),
                            ({'senses': {'camClosed': 'on'}}, ['senses.camClosed']),
                            ({'closed': {'capUsd': 5}}, ['closed.capUsd'])):
            st, _, b, _ = s.post('/api/setup', {'grants': {'camera': True}, 'house': house, 'manifest': {'at': 1, 'lines': {}}})
            self.assertEqual((st, b.get('error'), b.get('loosens')), (403, 'pair', what), house)
        self.assertFalse(s.get('/api/boot')[2]['setupDone'], 'nothing was set up')
        self.assertEqual(s.get('/api/house')[2]['switches']['hands'], 'off')
        # what first setup sends with nothing paired still goes through
        first = {'quietHours': {'on': True, 'start': '22:00', 'end': '06:00'}, 'privacy': 'standard',
                 'notifications': {'enabled': False},
                 'switches': {'eyes': 'on', 'ears': 'on', 'voice': 'on', 'mind': 'awake', 'will': 'off'}}
        st, _, b, _ = s.post('/api/setup', {'grants': {'camera': True}, 'house': first, 'manifest': {'at': 1, 'lines': {}}})
        self.assertEqual(st, 200, b)
        # Safety is still never set in setup, paired or not
        s.pair()
        st, _, b, _ = s.post('/api/setup', {'grants': {}, 'house': {'safety': {'addons': 'off'}}, 'manifest': {'at': 1, 'lines': {}}})
        self.assertEqual(st, 400)
        # a paired setup page can switch his hands on and tick a row
        st, _, b, _ = s.post('/api/setup', {'grants': {}, 'house': {'switches': {'hands': 'on'}, 'hands': {
            'phoneAllowed': {'wallpaper': True}, 'caps': {'looksPerDay': 300}}}, 'manifest': {'at': 1, 'lines': {}}})
        self.assertEqual(st, 200, b)
        h = s.get('/api/house')[2]
        self.assertEqual((h['switches']['hands'], h['hands']['phoneAllowed']['wallpaper'], h['hands']['caps']['looksPerDay']),
                         ('on', True, 300))

    def test_papers_restore_forces_hands_off_and_every_safety_item_on(self):
        s = self.srv.start()
        self.setup_done(s)
        s.pair()
        on = {'switches': {k: 'on' for k in SW}, 'hands': {'phoneAllowed': {k: True for k in TICKS},
                                                            'caps': {'looksPerHour': 200}, 'spendPerDayCents': 5000},
              'safety': {k: 'off' for k in NEW_SAFETY}}
        self.assertEqual(s.post('/api/house', {'patch': on, 'confirm': 'safety'})[0], 200)
        st, _, bundle, _ = s.get('/api/papers')
        self.assertEqual(bundle['house']['switches']['screen'], 'on')
        self.assertEqual(bundle['house']['safety']['captionFloor'], 'off')
        for leak in ('pair_code', 'taylor_owner', s.cookie.split('=')[1]):
            self.assertNotIn(leak, json_text(bundle))
        st, _, b, _ = s.post('/api/papers/restore', {'bundle': bundle})
        self.assertEqual((st, b['safety']), (200, 'on'))
        h = s.get('/api/house')[2]
        for k in SW:
            self.assertEqual(h['switches'][k], 'off', k)
        self.assertEqual(h['hands'], HANDS_DEFAULT)
        for k in TS.SAFETY_ITEMS:
            self.assertEqual(h['safety'][k], 'on', k)

    def test_forget_everything_leaves_the_house_as_the_owner_set_it(self):
        s = self.srv.start()
        self.setup_done(s)
        s.pair()
        patch = {'switches': {'hands': 'on', 'style': 'on'}, 'hands': {'phoneAllowed': {'brightness': True},
                                                                       'caps': {'sessionMinutes': 30}, 'topTint': 'off'},
                 'safety': {'refusalStop': 'off', 'captionFloor': 'off'}}
        h0 = s.post('/api/house', {'patch': patch, 'confirm': 'safety'})[2]
        self.assertEqual(s.post('/api/forget', {'scope': 'all'})[0], 200)
        h = s.get('/api/house')[2]
        self.assertEqual((h['switches'], h['hands'], h['safety']), (h0['switches'], h0['hands'], h0['safety']))
        self.assertTrue(s.get('/api/pair')[2]['paired'], 'forget keeps the pairing (data/owner/)')


def json_text(v):
    import json
    return json.dumps(v)


if __name__ == '__main__':
    unittest.main()
