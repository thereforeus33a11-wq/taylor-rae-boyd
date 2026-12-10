#!/usr/bin/env python3
"""What he feels through the phone (A3, review M12, M13): the burst classifier on canned bursts, light, near, power and
heat edges, the owner's switch per sense (an off sense never runs its command), nothing with nobody holding his mind,
the camera and mic only closed and never with Eyes or Ears off or paused, the age read first on a camera still, place as
a salted hash (no coordinates anywhere), and the clipboard read by the fixed line and the privacy item first.

    python3 -B tests/unit/alive/test_senses.py
"""
import json
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402
from kit import TS  # noqa: E402

setUpModule, tearDownModule = kit.setUpModule, kit.tearDownModule
from alive import senses as SN  # noqa: E402

MIN = 60_000
UP = [[0.01, 0.02, 9.81], [0.0, 0.01, 9.80], [0.02, 0.0, 9.82], [0.01, 0.01, 9.81]]
DOWN = [[0.01, 0.02, -9.81], [0.0, 0.01, -9.80], [0.02, 0.0, -9.82], [0.01, 0.01, -9.81]]
WALK = [[1.0, 2.0, 9.0], [3.0, -1.0, 11.0], [-2.0, 1.5, 8.0], [2.5, 0.5, 12.0], [0.0, -2.0, 7.5]]
SHAKE = [[20.0, 15.0, 9.0], [-25.0, 3.0, 2.0], [18.0, -20.0, 30.0], [1.0, 1.0, 9.0]]


def sensor_out(acc=(), lux=(), near=()):
    out = []
    for a in acc:
        out.append(json.dumps({'LSM6DSO Accelerometer': {'values': list(a)}}))
    for v in lux:
        out.append(json.dumps({'TMD4910 Light': {'values': [v]}}))
    for v in near:
        out.append(json.dumps({'TMD4910 Proximity': {'values': [v]}}))
    return '\n'.join(out)


class TestClassifier(unittest.TestCase):
    def test_canned_bursts(self):
        self.assertEqual(SN.classify(UP[:2]), {'ok': False})
        c = SN.classify(UP)
        self.assertEqual((c['still'], c['orient'], c['moving'], c['shaken']), (True, 'up', False, False))
        self.assertEqual(SN.classify(DOWN)['orient'], 'down')
        w = SN.classify(WALK)
        self.assertEqual((w['still'], w['moving'], w['shaken']), (False, True, False))
        self.assertTrue(SN.classify(SHAKE)['shaken'])
        p = SN.parse_sensor(sensor_out(UP, [5, 6, 7], [0, 0, 0]) + 'garbage{')
        self.assertEqual((len(p['acc']), p['light'], p['near']), (4, [5.0, 6.0, 7.0], [0.0, 0.0, 0.0]))

    def test_picked_up_set_down_carried_shaken(self):
        T, t = SN.Tracker(), 0
        kinds = lambda evs: [k for k, _, _ in evs]  # noqa: E731
        self.assertEqual(T.motion(SN.classify(UP), t), [])
        t += 25 * MIN
        evs = T.motion(SN.classify(WALK), t)
        self.assertEqual(evs, [('picked', 'Phone: they picked you up.', True)])        # after 20 min still: earned
        self.assertEqual(kinds(T.motion(SN.classify(WALK), t + 10_000)), [])
        evs = T.motion(SN.classify(WALK), t + 20_000)
        self.assertEqual(kinds(evs), ['carried'])
        self.assertIn('being carried, walking pace', evs[0][1])
        evs = T.motion(SN.classify(DOWN), t + 30_000)
        self.assertEqual(evs, [('down', 'Phone: set down, face-down.', False)])
        self.assertEqual(kinds(T.motion(SN.classify(SHAKE), t + 40_000)), ['shaken'])
        self.assertEqual(kinds(T.motion(SN.classify(SHAKE), t + 50_000)), [])
        # a short sit isn't a pickup
        T2 = SN.Tracker()
        T2.motion(SN.classify(UP), 0)
        self.assertEqual(kinds(T2.motion(SN.classify(WALK), 60_000)), [])

    def test_light_bands_only_on_change_and_the_pocket(self):
        T = SN.Tracker()
        self.assertEqual(T.light_near(500, None, 0), [('light', 'Phone: bright light.', False)])
        self.assertEqual(T.light_near(600, None, 1), [])
        self.assertEqual(T.light_near(50, None, 2), [('light', 'Phone: dim light.', False)])
        self.assertEqual(T.light_near(3, True, 3)[1][0], 'pocket')
        self.assertEqual(T.light_near(3, True, 3 + 10 * MIN), [])
        evs = T.light_near(3, True, 3 + 31 * MIN)
        self.assertEqual((evs[0][0], evs[0][2]), ('pocket', True))

    def test_battery_bands_plug_edges_and_heat(self):
        T = SN.Tracker()
        b = lambda lvl, plugged=False, temp=30: {'level': lvl, 'plugged': plugged, 'charging': plugged, 'temperature': temp}  # noqa: E731
        self.assertEqual(T.power(b(50)), [])
        self.assertEqual(T.power(b(15)), [('power', "Phone: battery's at 15%.", False)])
        self.assertEqual(T.power(b(14)), [])
        self.assertEqual(T.power(b(10)), [('power', "Phone: battery's at 10%.", True)])
        self.assertEqual(T.power(b(10, True)), [('power', 'Phone: plugged in.', False)])
        self.assertEqual(T.power(b(100, True)), [('power', 'Phone: full.', False)])
        self.assertEqual(T.power(b(100, False)), [('power', 'Phone: unplugged.', False)])
        self.assertEqual(T.power(b(90, temp=41)), [('heat', 'Phone: running hot, 41 C.', True)])
        self.assertEqual(T.power(b(90, temp=44)), [('heat', 'Phone: really hot, 44 C.', True)])
        self.assertEqual(T.power(b(90, temp=38)), [])
        self.assertEqual(T.power(b(90, temp=37)), [('heat', 'Phone: cooled down.', False)])

    def test_clip_words(self):
        self.assertEqual(SN.clip_words('https://www.example.com/a?b=1'), 'Their clipboard: a link to www.example.com.')
        self.assertIsNone(SN.clip_words('Xk9#pq72Lm'))
        self.assertEqual(SN.clip_words('pick up eggs'), 'Their clipboard: "pick up eggs"')


class TestSenses(kit.AliveCase):
    def setUp(self):
        super().setUp()
        self.S = self.A.senses

    def run_cmds(self):
        return sorted({c['cmd'] for c in self.calls()} - {'termux-notification', 'termux-notification-list',
                                                            'termux-notification-remove', 'termux-wake-lock'})

    def test_nothing_runs_with_nobody_holding_him(self):
        self.start()
        self.assertEqual(self.S.step(now_s=1000), [])
        self.assertEqual(self.run_cmds(), [])

    def test_each_switch_off_never_runs_its_command(self):
        self.start({'senses': {k: 'off' for k in ('motion', 'light', 'near', 'battery', 'heat', 'place')}})
        self.claim('runner')
        for i in range(3):
            self.S.step(now_s=1000 + i * 1000)
        self.assertEqual(self.run_cmds(), [])
        self.house({'senses': {'battery': 'on'}})
        self.S.step(now_s=5000)
        self.assertEqual(self.run_cmds(), ['termux-battery-status'])

    def test_battery_and_heat_off_nothing_reads_the_battery(self):
        # (verify fix) with both off: not the senses thread, not the background push (even with a listener), not
        # /api/phone; with the runner holding, the background push is left to the senses thread
        self.start({'senses': {k: 'off' for k in ('motion', 'light', 'near', 'battery', 'heat', 'place')}})
        e = self.claim('runner')
        q = __import__('queue').Queue(maxsize=50)
        self.mod.SSE['clients'].add(q)
        try:
            st = {'last': 0.0, 'prev': None}
            for i in range(7):                       # past 6 minutes of 5-minute pushes and 2-minute sense steps
                self.S.step(now_s=1000 + i * 60)
                self.assertFalse(self.mod.batt_push(st, every_s=0))
            s2, _, b, _ = self.srv.req('GET', '/api/phone')
            self.assertEqual((s2, b['battery']), (200, None))
            self.assertEqual(self.calls('termux-battery-status'), [])
            # the runner holds: even with battery on, the push is the senses thread's, not the background's
            self.house({'senses': {'battery': 'on'}})
            self.assertFalse(self.mod.batt_push(st, every_s=0))
            self.assertEqual(self.calls('termux-battery-status'), [])
            # a page holds him and listens: the push reads it
            self.A.lease.release(e)
            self.claim('page', visible=True)
            self.assertTrue(self.mod.batt_push(st, every_s=0))
            self.assertEqual(len(self.calls('termux-battery-status')), 1)
            # heat alone is enough to read it; both off is nothing
            self.house({'senses': {'battery': 'off', 'heat': 'on'}})
            self.assertTrue(self.mod.batt_push(st, every_s=0))
            self.house({'senses': {'battery': 'off', 'heat': 'off'}})
            self.assertFalse(self.mod.batt_push(st, every_s=0))
            self.assertEqual(len(self.calls('termux-battery-status')), 2)
        finally:
            c = self.mod.SSE['clients']
            c.discard(q)

    def test_a_pickup_comes_through_as_the_phone_kind(self):
        self.start({'senses': {'battery': 'off', 'heat': 'off'}})
        self.claim('runner')
        self.answer('termux-sensor', [{'stdout': sensor_out(UP, [200] * 3, [5] * 3)},
                                      {'stdout': sensor_out(WALK, [200] * 3, [5] * 3)}])
        self.at(kit.local_ms(12, 0))
        self.A.lease.beat(self.A.lease.state()['epoch'])
        self.S.step(now_s=1000)
        self.advance(25 * MIN)
        self.A.lease.beat(self.A.lease.state()['epoch'])
        out = self.S.step(now_s=1000 + 25 * 60)
        self.assertIn('picked', out)
        ev = [d for d in self.phone_events() if d['kind'] == 'picked'][0]
        self.assertEqual((ev['words'], ev['earn']), ('Phone: they picked you up.', True))
        args = self.calls('termux-sensor')[0]['args']
        self.assertEqual(args[:2], ['-s', 'accelerometer,light,proximity'])

    def test_paused_sends_nothing(self):
        self.start({'switches': {'mind': 'paused'}})
        self.claim('runner')
        self.answer('termux-battery-status', {'stdout': json.dumps({'percentage': 9, 'plugged': 'UNPLUGGED', 'temperature': 45})})
        self.assertEqual(self.S.step(now_s=1000), [])
        self.assertEqual(self.phone_events(), [])

    def test_camera_and_mic_never_with_eyes_or_ears_off_or_paused(self):
        self.start({'senses': {'camClosed': 'on', 'micClosed': 'on'}})
        self.claim('runner')
        os.environ['TAYLOR_MIC_WAIT_S'] = '0'
        for patch in ({'switches': {'eyes': 'off', 'ears': 'off'}}, {'switches': {'eyes': 'on', 'ears': 'on', 'mind': 'paused'}}):
            self.house(patch)
            self.S.last = {}
            self.S.on_pickup(self.mod.load_house(), self.mod.now_ms(), self.mod.now_ms() - 30 * MIN)
        self.assertEqual(self.calls('termux-camera-photo') + self.calls('termux-microphone-record'), [])
        # the open page never gets them either
        self.house({'switches': {'mind': 'awake'}})
        self.A.lease.release(self.A.lease.state()['epoch'])
        self.claim('page', visible=True)
        self.assertEqual(self.S.on_pickup(self.mod.load_house(), self.mod.now_ms(), self.mod.now_ms() - 30 * MIN), [])
        self.assertEqual(self.calls('termux-camera-photo'), [])

    def vision(self, reply, fit=False):
        self.A.api.venice_post = lambda path, body, timeout=60: (200, json.dumps({'choices': [{'message': {'content': reply}}]}).encode(), {})
        return self.S.vision('data:image/jpeg;base64,AAAA', self.mod.load_house())

    def test_the_age_read_comes_first(self):
        self.start({'senses': {'camClosed': 'on'}})
        self.claim('runner')
        self.assertEqual(self.vision('NONE\nan empty room, a lamp on'), 'an empty room, a lamp on.')
        self.assertEqual(self.vision('ADULT\nsomebody on the couch in a hoodie'), 'somebody on the couch in a hoodie.')
        self.assertFalse(self.minor_here())
        for reply in ('UNSURE\nsomebody on the couch', '', 'somebody on the couch'):
            self.assertIsNone(self.vision(reply))
            self.assertTrue(self.minor_here(), reply)
            self.mod.write_json(self.mod.dp('people.json'), {**self.people(), 'here': {}})
        self.assertIsNone(self.mod.kid_state())
        self.assertIsNone(self.vision('MINOR\nsomebody small'))
        self.assertTrue(self.minor_here())
        self.assertTrue(self.mod.kid_state())
        self.assertTrue([d for d in self.diary() if d.get('where') == 'phone'])

    def test_a_still_naming_a_child_emits_nothing(self):
        self.start({'senses': {'camClosed': 'on'}})
        self.claim('runner')
        self.assertIsNone(self.vision('ADULT\na child on the couch'))
        self.assertTrue(self.minor_here())
        self.assertEqual(self.phone_events(), [])

    def test_the_camera_still_end_to_end_keeps_the_first_line_out(self):
        self.start({'senses': {'camClosed': 'on'}})
        self.claim('runner')
        self.answer('termux-camera-photo', {'file': 'J' * 2000})
        self.A.api.venice_post = lambda path, body, timeout=60: (200, json.dumps({'choices': [{'message': {'content': 'ADULT\nsomebody reading by the window'}}]}).encode(), {})
        self.assertEqual(self.S.camera(self.mod.load_house(), self.mod.now_ms()), ['camera'])
        ev = self.phone_events()[-1]
        self.assertEqual(ev['words'], 'Phone camera, just now: somebody reading by the window.')
        self.assertNotIn('ADULT', json.dumps(self.phone_events()))
        self.assertEqual(os.listdir(self.mod.dp('tmp')), [])

    def test_place_is_a_hash_and_no_coordinates_anywhere(self):
        self.start({'senses': {'place': 'on'}})
        self.claim('runner')
        self.answer('termux-location', [{'stdout': json.dumps({'latitude': 32.123456, 'longitude': -94.654321})},
                                        {'stdout': json.dumps({'latitude': 32.223456, 'longitude': -94.654321})}])
        self.S.step(now_s=1000)
        self.advance(11 * MIN)
        self.A.lease.beat(self.A.lease.state()['epoch'])
        self.S.step(now_s=1000 + 11 * 60)
        words = [d['words'] for d in self.phone_events() if d['kind'] == 'place']
        self.assertIn("Phone: somewhere it hasn't been.", words)
        for dirpath, _, files in os.walk(self.srv.data):
            for n in files:
                with open(os.path.join(dirpath, n), 'rb') as f:
                    blob = f.read().decode('utf-8', 'replace')
                self.assertFalse(re.search(r'32\.[12]\d|94\.65', blob), n)
        self.assertFalse(re.search(r'\d+\.\d{3}', json.dumps(self.phone_events())))

    def test_the_clipboard_is_read_by_the_fixed_line_and_privacy_first(self):
        self.start({'senses': {'clipboard': 'on'}})
        e = self.claim('runner')
        self.assertEqual(self.S.clip('pick up eggs')[0], 200)
        n = len(self.phone_events())
        self.assertEqual(self.S.clip('look ' + TS.KID_HIT)[0], 451)
        self.assertEqual(len(self.phone_events()), n)
        self.mod.write_json(self.mod.dp('kid.json'), {})
        mem = json.loads(json.dumps(TS.PRIVACY['memory']))
        mem['stats'] = {'turns': 3, 'lastHeard': self.mod.now_ms(), 'lastWords': 'long shift at the hospital again. my sister says hi from Austin.'}
        st, _, b, _ = self.post('/api/memory', mem, epoch=e)
        self.assertEqual(st, 200, b)
        self.assertEqual(self.S.clip('Sam hospital Austin'), (204, None))
        self.assertEqual(len(self.phone_events()), n)
        self.assertEqual(self.S.clip("lol I'm 15")[0], 451)
        self.assertTrue(self.minor_here())
        self.assertEqual(len(self.phone_events()), n)
        self.house({'senses': {'clipboard': 'off'}})
        self.assertEqual(self.S.clip('pick up milk')[0], 423)


if __name__ == '__main__':
    unittest.main(verbosity=2)
