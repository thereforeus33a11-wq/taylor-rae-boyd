#!/usr/bin/env python3
"""The phone's settings in his reach (H9), against serve.py's own house, Safety and quiet hours, with the stub
Termux:API commands (tests/stubs) logging every argument list to $TAYLOR_STUB_DIR/calls.jsonl: the allowlist, the
ranges, the brightness floor with every Safety item off, the limits on and off, quiet hours, unticked rows, refused
without originals, a file outside data/phone/render/ refused, put back one and all (and on session end), his why
reaching the phone as one plain argument, a 20 MB original taken and a 21 MB one refused without a 413.

When serve.py mounts hands/ (H1b) the cases run on its own PhoneSet; before that on one built here from serve.py's
functions, the same names H1b's ctx carries.

    python3 -B tests/unit/hands/test_phoneset.py
"""
import base64
import json
import os
import shutil
import sys
import unittest
from types import SimpleNamespace

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tests', 'unit', 'alive'))
sys.path.insert(0, ROOT)
import kit  # noqa: E402
from hands import phoneset as PS  # noqa: E402
from hands import patterns as PAT  # noqa: E402

setUpModule, tearDownModule = kit.setUpModule, kit.tearDownModule

MIN = 60_000
TICKS_ON = {'wallpaper': True, 'brightness': True, 'volume': True}
SAFETY_OFF = {'privacy': 'off', 'honesty': 'off', 'breaker': 'off', 'handsLimits': 'off', 'refusalStop': 'off',
              'batteryStop': 'off', 'phoneLimits': 'off', 'captionFloor': 'off', 'addons': 'off'}
PNG = b'\x89PNG\r\n\x1a\n'


class PhoneCase(kit.AliveCase):
    def setUp(self):
        super().setUp()
        self.start()
        self.at(kit.local_ms(12, 0))
        m = self.mod
        hands = getattr(m, 'HANDS', None)
        ps = getattr(hands, 'phoneset', None) if hands is not None else None
        if ps is not None and hasattr(ps, 'set'):
            self.P = ps
        else:
            ctx = SimpleNamespace(load_house=m.load_house, safety_on=m.safety_on, quiet_now=lambda: m.quiet_now(),
                                  now_ms=m.now_ms, dp=m.dp, diary=lambda o: m.diary(o),
                                  broadcast=lambda e, d: m.broadcast(e, d), add_events=lambda e: m.add_events(e),
                                  termux_env=m.termux_env)
            self.P = PS.init(ctx)
        self.shelf('pines', 'pines at dusk', {'kind': 'stripes', 'colors': ['#1f3a2e', '#e8d9b0'], 'scale': 30})
        self.shelf('gulf', 'gulf gingham', {'kind': 'gingham', 'colors': ['#ffffff', '#1d6f74']})
        self.shelf('cat', 'cat spots', {'kind': 'leopard'})

    # --- helpers ------------------------------------------------------------------------------------------------
    def shelf(self, sid, name, recipe):
        d = self.mod.dp('style', 'shelf')
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, sid + '.json'), 'w') as f:
            json.dump({'name': name, 'recipe': recipe}, f)

    def allow(self, ticks=None, **more):
        patch = {'switches': {'hands': 'on'}, 'hands': {'phoneAllowed': dict(TICKS_ON if ticks is None else ticks)}}
        for k, v in more.items():
            patch.setdefault(k, {}).update(v) if isinstance(v, dict) else patch.__setitem__(k, v)
        self.house(patch)

    def originals(self, wallpaper=True, lock=False, **more):
        body = {'op': 'originals'}
        if wallpaper:
            body['wallpaper'] = {'data': base64.b64encode(PNG + b'their own picture').decode()}
        if lock:
            body['lock'] = {'data': base64.b64encode(b'\xff\xd8\xff' + b'their lock picture').decode()}
        body.update(more)
        st, v = self.P.owner(body)
        self.assertEqual(st, 200, v)
        return v

    def set(self, what, value, why='because'):
        st, v = self.P.set(what, value, why)
        self.assertEqual(st, 200)
        return v

    def applied(self, what, value, why='because'):
        v = self.set(what, value, why)
        self.assertTrue(v.get('applied'), v)
        self.assertEqual(v['fact']['key'], 'phone_set')
        return v

    def refused(self, what, value, why_key):
        v = self.set(what, value)
        self.assertTrue(v.get('refused'), v)
        self.assertEqual(v['fact']['key'], 'phone_refused')
        self.assertEqual(v['fact']['fills']['why'], why_key, v)
        self.assertIn(why_key, PS.WHY_KEYS)
        return v

    def args(self, cmd):
        return [c['args'] for c in self.calls(cmd)]

    def phonesets(self):
        return [d for e, d in self.bc if e == 'phoneset']


class TestAllowlist(unittest.TestCase):
    def test_the_only_commands(self):
        self.assertEqual(PS.command('wallpaper', '/x/a.png'), ['termux-wallpaper', '-f', '/x/a.png'])
        self.assertEqual(PS.command('wallpaper', '/x/a.png', lock=True), ['termux-wallpaper', '-l', '-f', '/x/a.png'])
        self.assertEqual(PS.command('brightness', 25), ['termux-brightness', '25'])
        self.assertEqual(PS.command('brightness', 'auto'), ['termux-brightness', 'auto'])
        self.assertEqual(PS.command('volume', 9), ['termux-volume', 'music', '9'])
        for what, v in (('brightness', 24), ('brightness', 256), ('brightness', '120'), ('brightness', True),
                        ('volume', -1), ('volume', '5'), ('wallpaper', ''), ('wallpaper', '-u'), ('wallpaper', None),
                        ('ring', 3)):
            with self.assertRaises(ValueError, msg=(what, v)):
                PS.command(what, v)
        for a in (['termux-wallpaper', '-u', 'https://x'], ['termux-wallpaper', '-f'], ['termux-wallpaper', '-l', '-u', 'x'],
                  ['termux-brightness', '24'], ['termux-brightness', '0'], ['termux-volume', 'ring', '3'],
                  ['termux-volume', 'music', '3', 'x'], ['termux-torch', 'on'], ['sh', '-c', 'x'], [], 'termux-volume'):
            self.assertFalse(PS.allowed(a), a)
        for a in (PS.command('wallpaper', 'f'), PS.command('wallpaper', 'f', True), PS.command('brightness', 255),
                  PS.command('brightness', 'auto'), PS.command('volume', 0)):
            self.assertTrue(PS.allowed(a), a)
        # the routes: his set needs the pairing, Hands, Awake and a write token; the owner's needs the pairing
        r = {(m, p): o for m, p, _, o in PS.ROUTES}
        self.assertEqual(r[('POST', '/api/phoneset/set')], {'pair': True, 'switches': ['hands'], 'awake': True,
                                                            'writeToken': True, 'max': PS.SET_MAX})
        self.assertEqual(r[('POST', '/api/phoneset/owner')], {'pair': True, 'max': 28 * 1024 * 1024})
        self.assertLess(PS.B64_MAX, 28 * 1024 * 1024)
        self.assertLess(28 * 1024 * 1024, 32 * 1024 * 1024)


class TestSet(PhoneCase):
    def test_brightness_volume_and_wallpaper_with_the_exact_argument_lists(self):
        self.allow()
        self.originals()
        v = self.applied('brightness', 120)
        self.assertEqual(v['fact']['fills'], {'what': 'their brightness', 'value': '120 of 255'})
        self.assertEqual(self.args('termux-brightness'), [['120']])
        self.assertEqual(self.args('settings')[-1], ['get', 'system', 'screen_brightness'])
        self.applied('brightness', 'auto')
        self.assertEqual(self.args('termux-brightness')[-1], ['auto'])
        v = self.applied('volume', 40)
        self.assertEqual(v['fact']['fills'], {'what': 'their music volume', 'value': '40%'})
        self.assertEqual(self.args('termux-volume'), [[], ['music', '6']])      # read first, then 40% of 15
        v = self.applied('wallpaper', 'pines')
        self.assertEqual(v['fact']['fills'], {'what': 'their wallpaper', 'value': "his 'pines at dusk'"})
        f = self.args('termux-wallpaper')
        self.assertEqual(len(f), 1)
        self.assertEqual(f[0][0], '-f')
        self.assertTrue(f[0][1].startswith(os.path.realpath(self.mod.dp('phone', 'render')) + os.sep))
        with open(f[0][1], 'rb') as fh:
            self.assertEqual(PAT.png_info(fh.read())[:2], (1080, 2400))
        for c in self.calls():
            if c['cmd'] in ('termux-wallpaper', 'termux-brightness'):
                self.assertNotIn('-u', c['args'])
        # what the pages hear, the record and the diary
        ch = self.phonesets()[-1]['change']
        self.assertEqual((ch['what'], ch['value'], ch['by']), ('wallpaper', {'shelf': 'pines', 'name': 'pines at dusk'}, 'him'))
        self.assertEqual(ch['toast'], "Taylor set your wallpaper to his 'pines at dusk'.")
        self.assertEqual([j['what'] for j in self.P.recent(10 * MIN)], ['brightness', 'brightness', 'volume', 'wallpaper'])
        self.assertEqual(len([d for d in self.diary('phoneset') if 'what' in d]), 4)
        self.assertEqual(self.P.state()['last']['volume']['value'], 40)

    def test_the_lock_screen_too_only_with_its_tick_and_its_original(self):
        self.allow(dict(TICKS_ON, lockScreen=True))
        self.originals()
        self.refused('wallpaper', 'gulf', 'originals')
        self.assertEqual(self.args('termux-wallpaper'), [])
        self.originals(wallpaper=False, lock=True)
        v = self.applied('wallpaper', 'gulf')
        self.assertEqual(v['fact']['fills']['what'], 'their wallpaper and lock screen')
        a = self.args('termux-wallpaper')
        self.assertEqual([x[:-1] for x in a], [['-f'], ['-l', '-f']])
        self.assertEqual(a[0][-1], a[1][-1])

    def test_the_brightness_floor_holds_with_every_safety_item_off(self):
        self.allow()
        self.house({'switches': {'safety': 'off'}, 'safety': SAFETY_OFF})
        self.assertFalse(self.mod.safety_on(self.mod.load_house(), 'phoneLimits'))
        for low in (24, 1, 0):
            v = self.refused('brightness', low, 'floor')
            self.assertEqual(v['fact']['fills']['min'], 25)
        self.applied('brightness', 25)
        self.assertEqual(self.args('termux-brightness'), [['25']])
        # put back holds it too: a phone that read 3 goes back to 25, not 3
        self.answer('settings', {'stdout': '3\n'})
        self.P.owner({'op': 'putback', 'what': 'brightness'})
        self.applied('brightness', 200)
        self.P.owner({'op': 'putback', 'what': 'brightness'})
        self.assertEqual(self.args('termux-brightness')[-1], ['25'])

    def test_ranges(self):
        self.allow()
        self.originals()
        for what, v in (('brightness', 256), ('brightness', '120'), ('brightness', None), ('volume', 101),
                        ('volume', -1), ('volume', 5.5), ('volume', True), ('ring', 3), (None, None)):
            self.refused(what, v, 'range')
        for sid in ('../../house', 'nope', '', None, 7, 'a/b'):
            self.refused('wallpaper', sid, 'not_shelf')
        self.shelf('broken', 'broken', {'kind': 'paisley'})
        self.refused('wallpaper', 'broken', 'not_shelf')
        self.assertEqual(self.calls('termux-wallpaper') + self.calls('termux-brightness'), [])

    def test_limits_on(self):
        self.allow()
        self.originals()
        v = self.refused('volume', 71, 'volume_cap')
        self.assertEqual(v['fact']['fills']['pct'], 70)
        self.applied('volume', 70)
        self.assertEqual(self.args('termux-volume')[-1], ['music', '10'])    # 70% of 15, never over
        self.applied('wallpaper', 'pines')
        self.applied('wallpaper', 'gulf')
        self.refused('wallpaper', 'cat', 'wallpapers_day')
        for b in (100, 110, 120):
            self.applied('brightness', b)
        v = self.refused('brightness', 130, 'changes_hour')                 # the 7th in an hour
        self.assertEqual(v['fact']['fills']['n'], 6)
        self.advance(61 * MIN)
        self.applied('brightness', 130)
        self.refused('wallpaper', 'cat', 'wallpapers_day')                  # still today
        self.at(kit.local_ms(9, 0, day_offset=1))
        self.applied('wallpaper', 'cat')

    def test_limits_off(self):
        self.allow()
        self.originals()
        self.house({'safety': {'phoneLimits': 'off'}})
        self.applied('volume', 100)
        self.assertEqual(self.args('termux-volume')[-1], ['music', '15'])
        for sid in ('pines', 'gulf', 'cat'):
            self.applied('wallpaper', sid)
        for b in (30, 40, 50, 60, 70, 80):
            self.applied('brightness', b)
        self.assertEqual(len(self.P.recent(60 * MIN)), 10)
        # back on: the cap and the hour's count again
        self.house({'safety': {'phoneLimits': 'on'}})
        self.refused('volume', 80, 'volume_cap')
        self.refused('brightness', 90, 'changes_hour')

    def test_quiet_hours_unticked_hands_off_and_paused(self):
        self.allow({'wallpaper': True, 'brightness': False, 'volume': True})
        self.originals()
        self.refused('brightness', 120, 'not_yours')
        self.house({'quietHours': {'on': True, 'start': '11:00', 'end': '13:00'}})
        self.refused('volume', 20, 'quiet')
        self.refused('wallpaper', 'pines', 'quiet')
        self.at(kit.local_ms(13, 5))
        self.applied('volume', 20)
        self.house({'switches': {'mind': 'paused'}})
        self.refused('volume', 30, 'paused')
        self.house({'switches': {'mind': 'awake', 'hands': 'off'}})
        self.refused('volume', 30, 'hands')
        self.assertEqual(self.args('termux-volume'), [[], ['music', '3']])
        self.assertEqual(self.calls('termux-brightness'), [])

    def test_refused_without_originals(self):
        self.allow()
        self.refused('wallpaper', 'pines', 'originals')
        self.answer('settings', {'code': 1})
        self.refused('brightness', 100, 'originals')
        self.answer('termux-volume', {'stdout': '[{"stream": "ring", "volume": 2, "max_volume": 7}]'})
        self.refused('volume', 30, 'originals')
        self.assertEqual(self.calls('termux-wallpaper') + self.calls('termux-brightness'), [])
        self.assertEqual(self.args('termux-volume'), [[]])
        # the owner's level stands in when the phone won't say
        self.originals(wallpaper=False, brightness='auto')
        self.applied('brightness', 100)
        org = self.P.originals()['brightness']
        self.assertEqual((org['value'], org['from']), ('auto', 'owner'))
        self.P.owner({'op': 'putback', 'what': 'brightness'})
        self.assertEqual(self.args('termux-brightness')[-1], ['auto'])

    def test_a_file_outside_render_is_refused(self):
        self.allow()
        self.originals()
        self.applied('wallpaper', 'pines')
        f = self.args('termux-wallpaper')[0][1]
        self.assertTrue(self.P.rendered_ok(f))
        outside = os.path.join(self.case, os.path.basename(f))
        shutil.copy(f, outside)
        self.assertFalse(self.P.rendered_ok(outside))
        self.assertFalse(self.P.rendered_ok(self.mod.dp('phone', 'render', '..', 'original_wallpaper.png')))
        self.assertFalse(self.P.rendered_ok(self.mod.dp('phone', 'original_wallpaper.png')))
        link = self.mod.dp('phone', 'render', '0123456789abcdef.png')
        os.symlink(outside, link)
        self.assertFalse(self.P.rendered_ok(link))
        with open(f, 'ab') as fh:                       # changed after the house drew it
            fh.write(b'x')
        self.assertFalse(self.P.rendered_ok(f))
        for bad in (None, '', 5):
            self.assertFalse(self.P.rendered_ok(bad))

    def test_put_back_one_and_all(self):
        self.allow()
        self.originals()
        self.applied('brightness', 200)
        self.applied('volume', 50)
        self.applied('wallpaper', 'gulf')
        st, v = self.P.owner({'op': 'putback', 'what': 'brightness'})
        self.assertEqual((st, v['back'], v['fact']), (200, ['brightness'], {'key': 'phone_back', 'fills': {'what': 'brightness'}}))
        self.assertEqual(self.args('termux-brightness'), [['200'], ['128']])
        self.assertNotIn('brightness', v['last'])
        st, v = self.P.owner({'op': 'putbackAll'})
        self.assertEqual((st, sorted(v['back']), v['failed'], v['fact']['key']), (200, ['volume', 'wallpaper'], [], 'phone_all_back'))
        self.assertEqual(self.args('termux-volume')[-1], ['music', '9'])
        self.assertEqual(self.args('termux-wallpaper')[-1], ['-f', self.mod.dp('phone', 'original_wallpaper.png')])
        self.assertEqual(self.P.changed(), {})
        # nothing changed: nothing run
        n = len(self.calls())
        st, v = self.P.owner({'op': 'putbackAll'})
        self.assertEqual((v['back'], v['fact']), ([], None))
        self.assertEqual(len(self.calls()), n)
        # what he and the pages are told
        self.assertEqual([c['change']['op'] for c in self.phonesets() if 'op' in c['change']], ['putback', 'putbackAll'])
        evs = [e for e in self.mod.read_jsonl(self.mod.dp('events.jsonl')) if e.get('kind') == 'phoneset_back']
        self.assertEqual([e['data']['fact']['key'] for e in evs], ['phone_back', 'phone_all_back'])
        self.assertEqual(self.P.owner({'op': 'nope'})[0], 400)
        # his next change reads the phone again (the original is what it is now)
        self.answer('settings', {'stdout': '77\n'})
        self.applied('brightness', 90)
        self.assertEqual(self.P.originals()['brightness']['value'], 77)

    def test_put_back_on_session_end(self):
        self.allow()
        self.originals()
        self.applied('volume', 20)
        self.assertEqual(self.P.session_ended(), [])            # off by default
        self.assertIn('volume', self.P.changed())
        self.house({'hands': {'putBackOnEnd': True}})
        self.assertEqual(self.P.session_ended(), ['volume'])
        self.assertEqual(self.args('termux-volume')[-1], ['music', '9'])
        self.assertEqual(self.P.changed(), {})
        self.assertEqual(self.P.log()[-1]['by'], 'session')

    def test_his_why_reaches_the_phone_as_one_plain_argument(self):
        self.allow()
        self.originals()
        why = 'it was $(rm -rf ~) too `id` bright; echo hi && reboot | cat > /x'
        self.applied('brightness', 60, why)
        n = self.calls('termux-notification')[-1]['args']
        i = n.index('--content')
        self.assertEqual(n[i + 1], 'Taylor set your brightness to 60 of 255. "%s"' % why)
        self.assertEqual(len(n), i + 2)
        self.assertEqual(self.args('termux-brightness'), [['60']])
        self.assertEqual(self.P.log()[-1]['why'], why)
        self.assertEqual(self.phonesets()[-1]['change']['why'], why)
        # control and direction characters never reach it; a long why is cut
        self.applied('brightness', 61, 'a‮b\nc' + 'x' * 900)
        w = self.P.log()[-1]['why']
        self.assertTrue(w.startswith('a b c'))
        self.assertEqual(len(w), PS.WHY_MAX)


class TestOriginals(PhoneCase):
    def test_a_20_mb_original_is_taken_and_a_21_mb_one_refused_without_a_413(self):
        big = PNG + b'\0' * (20 * 1024 * 1024 - len(PNG))
        b64 = base64.b64encode(big).decode()
        self.assertLess(len(b64), 28 * 1024 * 1024)
        st, v = self.P.owner({'op': 'originals', 'wallpaper': {'data': b64}})
        self.assertEqual(st, 200, v)
        self.assertTrue(v['originals']['wallpaper'])
        self.assertEqual(os.path.getsize(self.mod.dp('phone', 'original_wallpaper.png')), 20 * 1024 * 1024)
        over = base64.b64encode(PNG + b'\0' * (21 * 1024 * 1024)).decode()
        st, v = self.P.owner({'op': 'originals', 'lock': {'data': over}})
        self.assertEqual((st, v['error'], v['tooBig']), (400, "That picture's over 20 MB: pick a smaller copy", True))
        self.assertFalse(self.P.state()['originals']['lock'])
        # just over 20 MB decoded, still under the base64 bound: the decoded check catches it
        edge = base64.b64encode(PNG + b'\0' * (20 * 1024 * 1024 - len(PNG) + 1)).decode()
        self.assertEqual(self.P.owner({'op': 'originals', 'lock': {'data': edge}})[0], 400)

    def test_what_the_owner_can_send(self):
        st, v = self.P.owner({'op': 'originals', 'wallpaper': {'data': 'data:image/jpeg;base64,' +
                                                               base64.b64encode(b'\xff\xd8\xff rest').decode()}})
        self.assertEqual(st, 200)
        self.assertTrue(os.path.exists(self.mod.dp('phone', 'original_wallpaper.jpg')))
        # a new pick replaces the old one, whatever its type
        self.originals()
        self.assertEqual(sorted(x for x in os.listdir(self.mod.dp('phone')) if x.startswith('original_')),
                         ['original_wallpaper.png'])
        for body, word in (({'wallpaper': {'data': base64.b64encode(b'<svg/>').decode()}}, 'not a picture'),
                           ({'wallpaper': {'data': '!!!'}}, "didn't come through"),
                           ({'wallpaper': {'data': ''}}, 'empty'),
                           ({'brightness': 300}, 'brightness'), ({'brightness': True}, 'brightness')):
            st, v = self.P.owner(dict(body, op='originals'))
            self.assertEqual(st, 400, body)
            self.assertIn(word, v['error'])
        self.assertEqual(self.P.owner({'op': 'originals', 'brightness': 140})[1]['originals']['brightness'], 140)
        self.assertEqual(self.P.owner({'op': 'originals', 'brightness': None})[1]['originals']['brightness'], None)

    def test_the_state_the_pages_read(self):
        s = self.P.r_state(None, {})[1]
        self.assertEqual(s['rows'], {'wallpaper': False, 'brightness': False, 'volume': False, 'lockScreen': False})
        self.assertEqual((s['limits'], s['putBackOnEnd'], s['last']), (True, False, {}))
        self.assertTrue(s['originals']['brightnessReads'])
        self.allow({'volume': True, 'lockScreen': True})
        s = self.P.state()
        self.assertEqual(s['rows'], {'wallpaper': False, 'brightness': False, 'volume': True, 'lockScreen': True})


if __name__ == '__main__':
    unittest.main(verbosity=2)
