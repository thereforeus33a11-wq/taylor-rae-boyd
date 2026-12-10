#!/usr/bin/env python3
"""His hands on the phone (A4, review M1, M14): off by default; the owner's tick per move; the exact argv per move; the
torch off by itself after a minute; the hourly limits (the Safety item handsLimits), quiet hours for a sound or a
light, links only from his own finds of the last 24 h on a public host, and the fixed line on every word and link.

    python3 -B tests/unit/alive/test_hands.py
"""
import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402
from kit import TS  # noqa: E402

setUpModule, tearDownModule = kit.setUpModule, kit.tearDownModule

ALL = {'buzz': True, 'torch': True, 'show': True, 'share': True, 'speak': True, 'ttsFallback': False}


class TestHands(kit.AliveCase):
    def ready(self, extra=None):
        self.start()
        # example.com stands for a public site without a DNS lookup here; an address is still checked for real
        real = self.A.api.public_host
        self.A.api.public_host = lambda host: host.endswith('example.com') or real(host)
        self.at(kit.local_ms(15, 0))
        self.house({'switches': {'hands': 'on'}, 'hands': {'phoneAllowed': ALL}, **(extra or {})})
        self.e = self.claim('runner')

    def hand(self, what, arg=None):
        self.A.lease.beat(self.e)
        st, _, b, _ = self.post('/api/hand', {'what': what, 'arg': arg}, epoch=self.e)
        return st, b

    def speak(self, text):
        self.A.lease.beat(self.e)
        st, _, b, _ = self.post('/api/speak-closed', {'text': text}, epoch=self.e)
        return st, b

    def test_off_by_default_and_per_move(self):
        self.start()
        self.at(kit.local_ms(15, 0))     # mid-afternoon on the phone's clock: the default quiet hours never answer here
        e = self.claim('runner')
        self.e = e
        self.assertEqual(self.hand('buzz'), (423, {'error': 'hands off', 'why': 'off'}))
        self.house({'switches': {'hands': 'on'}})
        self.assertEqual(self.hand('buzz')[0], 423)          # the move's own tick is off
        self.house({'hands': {'phoneAllowed': {'buzz': True}}})
        self.assertEqual(self.hand('buzz')[0], 200)
        self.assertEqual(self.hand('torch')[0], 423)
        self.assertEqual(self.hand('dance')[0], 400)

    def test_the_ten_ticks_and_the_owners_pairing(self):
        # (hands slice 1) one phoneAllowed: his six moves on their phone and the four phone settings, all off; the moves
        # are the same six; only the owner's paired page turns the master or a tick on, any page turns them off
        self.start()
        h = self.mod.load_house()
        self.assertEqual(self.mod.HAND_MOVES, ('buzz', 'torch', 'show', 'share', 'speak', 'ttsFallback'))
        self.assertEqual(h['hands']['phoneAllowed'], {k: False for k in self.mod.HAND_MOVES + (
            'wallpaper', 'lockScreen', 'brightness', 'volume')})
        self.assertEqual(h['switches']['hands'], 'off')
        for patch in ({'switches': {'hands': 'on'}}, {'hands': {'phoneAllowed': {'buzz': True}}},
                      {'hands': {'phoneAllowed': {'volume': True}}}):
            with self.assertRaises(self.mod.PairNeeded):
                self.house(patch, owner=False)
        self.assertEqual(self.mod.load_house()['hands']['phoneAllowed'], h['hands']['phoneAllowed'])
        self.house({'switches': {'hands': 'on'}, 'hands': {'phoneAllowed': {'buzz': True, 'volume': True}}})
        h = self.house({'switches': {'hands': 'off'}, 'hands': {'phoneAllowed': {'buzz': False, 'volume': False}}},
                       owner=False)
        self.assertEqual((h['switches']['hands'], h['hands']['phoneAllowed']['buzz'], h['hands']['phoneAllowed']['volume']),
                         ('off', False, False))

    def test_each_move_gets_the_right_argv(self):
        self.ready()
        self.A.phonehands.record_find('https://www.example.com/boots', 'Boots on sale', 'black boots')
        self.assertEqual(self.hand('buzz')[0], 200)
        self.assertEqual(self.hand('buzz', 'long')[0], 200)
        self.assertEqual(self.hand('buzz', 'twice')[0], 200)
        self.assertEqual([c['args'] for c in self.calls('termux-vibrate')], [['-d', '120'], ['-d', '450'], ['-d', '120'], ['-d', '120']])
        self.assertEqual(self.hand('torch')[0], 200)
        self.assertEqual(self.hand('torch', 'off')[0], 200)
        self.assertEqual([c['args'] for c in self.calls('termux-torch')], [['on'], ['off']])
        self.assertEqual(self.hand('show', 'https://www.example.com/boots')[0], 200)
        self.assertEqual(self.calls('termux-open-url')[0]['args'], ['https://www.example.com/boots'])
        self.assertEqual(self.hand('share', 'that song from the truck, look it up')[0], 200)
        c = self.calls('termux-share')[0]
        self.assertEqual((c['args'], c['stdin']), (['-a', 'send'], 'that song from the truck, look it up'))

    def test_the_torch_goes_off_by_itself(self):
        os.environ['TAYLOR_TORCH_S'] = '0.3'
        self.ready()
        self.assertEqual(self.hand('torch')[0], 200)
        time.sleep(1.5)
        self.assertEqual([c['args'] for c in self.calls('termux-torch')], [['on'], ['off']])

    def test_hands_limits_cap_each_move_per_hour_and_off_means_no_cap(self):
        self.ready()
        for i in range(6):
            self.assertEqual(self.hand('buzz')[0], 200, i)
        st, b = self.hand('buzz')
        self.assertEqual((st, b['why'], b['perHour']), (429, 'limit', 6))
        self.advance(61 * 60_000)
        self.assertEqual(self.hand('buzz')[0], 200)
        self.house({'safety': {'handsLimits': 'off'}})
        for i in range(10):
            self.assertEqual(self.hand('buzz')[0], 200, i)
        # and the torch stays on until he (or they) turn it off
        os.environ['TAYLOR_TORCH_S'] = '0.2'
        self.assertEqual(self.hand('torch')[0], 200)
        time.sleep(0.8)
        self.assertEqual([c['args'] for c in self.calls('termux-torch')], [['on']])

    def test_quiet_hours_for_buzz_torch_and_speak(self):
        self.ready({'quietHours': {'on': True, 'start': '23:00', 'end': '07:00'}})
        self.A.api.venice_post = lambda path, body, timeout=60: (200, b'ID3fake', {})
        self.at(kit.local_ms(23, 30))
        for what in ('buzz', 'torch'):
            self.assertEqual(self.hand(what), (423, {'error': 'quiet', 'why': 'quiet'}), what)
        self.assertEqual(self.speak('you up?')[0], 423)
        self.at(kit.local_ms(15, 0))
        for what in ('buzz', 'torch'):
            self.assertEqual(self.hand(what)[0], 200, what)
        self.assertEqual(self.speak('you up?'), (200, {'ok': True}))
        self.assertEqual(self.calls('termux-media-player')[0]['args'][0], 'play')
        # voice off: never
        self.house({'switches': {'voice': 'off'}})
        self.assertEqual(self.speak('hey')[0], 423)

    def test_show_only_his_fresh_public_finds(self):
        self.ready()
        H = self.A.phonehands
        st, b = self.hand('show', 'https://www.example.com/never-fetched')
        self.assertEqual((st, b['why']), (403, 'not his find'))
        H.record_find('http://192.168.1.5/admin', 'router', '')
        self.assertEqual(self.hand('show', 'http://192.168.1.5/admin'), (403, {'error': 'not a public address', 'why': 'private'}))
        H.record_find('https://www.example.com/fresh', 'A good read', 'nothing much')
        self.assertEqual(self.hand('show', 'https://www.example.com/fresh')[0], 200)
        self.advance(25 * 3_600_000)
        self.assertEqual(self.hand('show', 'https://www.example.com/fresh')[0], 403)

    def test_the_fixed_line_on_links_and_words(self):
        self.ready()
        H = self.A.phonehands
        H.record_find('https://www.example.com/a', TS.KID_HIT, '')
        st, b = self.hand('show', 'https://www.example.com/a')
        self.assertEqual((st, b['kid'], b['where']), (451, True, 'hand'))
        self.assertTrue([d for d in self.diary('kid_block') if d.get('where') == 'hand'])
        self.assertEqual(self.calls('termux-open-url'), [])
        os.remove(self.dpath('kid.json'))
        self.mod.kid_block_url('https://www.example.com/b')
        H.record_find('https://www.example.com/b', 'fine', 'fine')
        self.assertEqual(self.hand('show', 'https://www.example.com/b')[0], 451)
        os.remove(self.dpath('kid.json'))
        self.assertEqual(self.hand('share', 'look ' + TS.KID_HIT)[0], 451)
        self.assertEqual(self.calls('termux-share'), [])
        self.no_words_kept()

    def test_share_holds_their_business(self):
        self.ready()
        import json
        mem = json.loads(json.dumps(TS.PRIVACY['memory']))
        mem['stats'] = {'turns': 3, 'lastHeard': self.mod.now_ms(), 'lastWords': 'long shift at the hospital again. my sister says hi from Austin.'}
        self.assertEqual(self.post('/api/memory', mem, epoch=self.e)[0], 200)
        st, b = self.hand('share', 'Sam at the hospital in Austin')
        self.assertEqual((st, b['why']), (403, 'private'))
        self.assertEqual(self.calls('termux-share'), [])


if __name__ == '__main__':
    unittest.main(verbosity=2)
