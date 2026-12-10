#!/usr/bin/env python3
"""His texts with the app closed (A2, review M1, M8): the fixed line first, the owner's pause and texts switch, only
`reply` and `text` go out, his own reach within the owner's day count and gap and never in quiet hours, the exact
argv, and the house's own once-a-day note.

    python3 -B tests/unit/alive/test_notify.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402
from kit import TS  # noqa: E402

setUpModule, tearDownModule = kit.setUpModule, kit.tearDownModule


class TestNotify(kit.AliveCase):
    def go(self, text, kind='text'):
        self.A.lease.beat(self.e)       # the fake clock moves past the lease's 15 s: the runner beats as it would
        st, _, b, _ = self.post('/api/notify', {'text': text, 'kind': kind}, epoch=self.e)
        return st, b

    def talk(self):
        """his notification (taylor-talk) only: the shade switches (the Wrist) post their own"""
        return [c for c in self.calls('termux-notification') if 'taylor-talk' in c['args']]

    def ready(self, house=None):
        self.start()
        if house:
            self.house(house)
        self.e = self.claim('runner')

    def test_the_fixed_line_first_and_nothing_reaches_the_phone(self):
        self.ready()
        st, b = self.go('thinking about you ' + TS.KID_HIT)
        self.assertEqual((st, b['kid'], b['where']), (451, True, 'notify'))
        self.assertEqual(self.talk(), [])
        self.assertTrue(self.mod.kid_state())
        self.assertTrue([d for d in self.diary() if d.get('kind') in ('kid_block', 'kid_stop') and d.get('where') == 'notify'])
        self.no_words_kept()

    def test_a_minor_flag_and_a_sexual_text(self):
        self.ready()
        self.mod.flag_minor('said they were under 18', 'heard', 'said', stop=False)
        nude = [w for w in TS.KW['sexual']['en'] if w == 'nude'][0]
        st, b = self.go('send me a %s' % nude)
        self.assertEqual(st, 451)
        self.assertEqual(self.talk(), [])

    def test_shown_lines_are_read_again_with_a_minor_here(self):
        # (verify fix) an adult line shown, then a minor flagged with no stop, then a clean line: the notification's
        # content holds the clean line only, and the one already on screen came down when the flag went on
        self.ready()
        self.at(kit.local_ms(15, 0))
        nude = [w for w in TS.KW['sexual']['en'] if w == 'nude'][0]
        first = 'come here, I want you %s' % nude
        self.assertEqual(self.go(first, kind='reply')[0], 200)
        self.assertEqual(self.talk()[-1]['args'][7], first)
        self.mod.flag_minor('said they were under 18', 'heard', 'said', stop=False)
        self.assertEqual(self.A.notify._state()['shown'], [])
        self.assertTrue([c for c in self.calls('termux-notification-remove') if c['args'] == ['taylor-talk']])
        st, b = self.go('the lake was glass this morning', kind='reply')
        self.assertEqual(st, 200, b)
        for c in self.talk()[1:]:
            self.assertNotIn(nude, ' '.join(c['args']))
        self.assertEqual(self.talk()[-1]['args'][7], 'the lake was glass this morning')

    def test_lines_that_cross_it_together_never_go_out(self):
        # (verify fix) each line alone is clean; shown together they would cross the fixed line: nothing goes out
        self.ready()
        self.at(kit.local_ms(15, 0))
        a, b2 = TS.kid_resolve('{M:0}'), TS.kid_resolve('{S:0}')
        self.assertFalse(self.mod.kid_hit(a) or self.mod.kid_hit(b2))
        self.assertTrue(self.mod.kid_hit(a + '\n' + b2))
        self.assertEqual(self.go(a, kind='reply')[0], 200)
        n = len(self.talk())
        st, b = self.go(b2, kind='reply')
        self.assertEqual((st, b['kid'], b['where']), (451, True, 'notify'))
        self.assertEqual(len(self.talk()), n)
        self.assertTrue(self.mod.kid_state())
        self.assertEqual(self.A.notify._state()['shown'], [])

    def test_paused_and_texts_off(self):
        self.ready({'switches': {'mind': 'paused'}})
        self.assertEqual(self.go('hey')[0], 423)
        self.house({'switches': {'mind': 'awake'}, 'closed': {'texts': 'off'}})
        self.assertEqual(self.go('hey'), (423, {'error': 'texts off'}))
        self.assertEqual(self.talk(), [])

    def test_only_his_closed_life_texts(self):
        self.start()
        e = self.claim('page', visible=True)
        st, _, b, _ = self.post('/api/notify', {'text': 'hey', 'kind': 'text'}, epoch=e)
        self.assertEqual(st, 403)

    def test_a_clean_text_gives_the_exact_argv(self):
        self.ready()
        self.at(kit.local_ms(15, 0))
        st, b = self.go('the lake was glass this morning, you should have seen it')
        self.assertEqual(st, 200, b)
        c = self.talk()
        self.assertEqual(len(c), 1)
        a = c[0]['args']
        port = self.srv.port
        url = 'http://localhost:%d/' % port
        self.assertEqual(a[:10], ['--id', 'taylor-talk', '--group', 'taylor', '--title', 'Taylor', '--content',
                                  'the lake was glass this morning, you should have seen it', '--priority', 'high'])
        self.assertEqual(a[10:14], ['--action', 'termux-open-url ' + url, '--button1', 'Reply'])
        self.assertEqual(a[14], '--button1-action')
        reply = a[15]
        delim = 'TAYLOR_' + self.A.notify.nonce
        self.assertTrue(reply.startswith('TAYLOR_DATA='))
        self.assertIn(" sh %s <<'%s'\n$REPLY\n%s" % (os.path.join(kit.LIVE, 'tools', 'taylor-reply.sh'), delim, delim), reply)
        self.assertTrue(reply.endswith('\n$REPLY\n' + delim))
        self.assertEqual(a[16:], ['--button2', 'Open', '--button2-action', 'termux-open-url ' + url])
        self.assertEqual(a, self.A.notify.argv('the lake was glass this morning, you should have seen it')[1:])

    def test_say_is_kept_not_sent(self):
        self.ready()
        st, b = self.go('a song he liked', kind='say')
        self.assertEqual((st, b), (204, b''))
        self.assertEqual(self.talk(), [])

    def test_the_owners_day_count_and_gap(self):
        self.ready({'closed': {'closedTextsPerDay': 2, 'closedTextGapMin': 90}})
        self.at(kit.local_ms(9, 0))
        self.assertEqual(self.go('one')[0], 200)
        self.advance(30 * 60_000)
        self.assertEqual(self.go('too soon')[0], 429)
        self.advance(61 * 60_000)
        self.assertEqual(self.go('two')[0], 200)
        self.advance(91 * 60_000)
        st, b = self.go('three')
        self.assertEqual((st, b['perDay']), (429, 2))
        # Free will doubles the day count
        self.house({'switches': {'will': 'on'}})
        self.assertEqual(self.go('three, with free will')[0], 200)
        # an answer to them isn't counted
        self.assertEqual(self.go('yeah I saw it', kind='reply')[0], 200)
        self.assertEqual(len(self.talk()), 4)
        # the shown lines stack (three at most) until the app opens
        self.assertEqual(self.talk()[-1]['args'][7], 'two\nthree, with free will\nyeah I saw it')
        self.A.lease.release(self.e)
        ep = self.claim('page', visible=True)       # the app opened
        self.A.lease.release(ep)
        self.e = self.claim('runner', rid='runner-2')
        self.assertEqual(self.go('fresh one', kind='reply')[0], 200)
        self.assertEqual(self.talk()[-1]['args'][7], 'fresh one')

    def test_quiet_hours(self):
        self.ready({'closed': {'closedTextsPerDay': 50, 'closedTextGapMin': 0},
                    'quietHours': {'on': True, 'start': '23:00', 'end': '07:00'}})
        for hh, mm, want in ((23, 30, 423), (2, 0, 423), (15, 0, 200)):
            self.at(kit.local_ms(hh, mm))
            self.assertEqual(self.go('at %d:%02d' % (hh, mm))[0], want, '%d:%02d' % (hh, mm))
        self.at(kit.local_ms(23, 30))
        self.assertEqual(self.go('you up?', kind='reply')[0], 200)
        self.house({'quietHours': {'on': False}})
        self.assertEqual(self.go('quiet item off')[0], 200)
        self.house({'quietHours': {'on': True}, 'switches': {'safety': 'off'}})
        self.assertEqual(self.go('safety master off')[0], 200)

    def test_the_house_cap_note_once_a_day(self):
        self.ready()
        self.assertTrue(self.A.spend.house_note(0.5, 0.5))
        self.assertFalse(self.A.spend.house_note(0.6, 0.5))
        n = [c for c in self.calls('termux-notification') if 'taylor-house' in c['args']]
        self.assertEqual(len(n), 1)
        self.at(kit.local_ms(9, 0, day_offset=1))
        self.assertTrue(self.A.spend.house_note(0.5, 0.5))


if __name__ == '__main__':
    unittest.main(verbosity=2)
