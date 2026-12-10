#!/usr/bin/env python3
"""What he costs (A2, review M10, M11): prices from js/brains.js, cached tokens at the cache price, an estimate when no
usage comes back, the runner's host from the lease, the owner's closed cap (runner calls only), the day turning over at
the phone's midnight, and the owner's lane past the cap. The meter (hands slice 1, H5): two lanes, his own lane's
ceilings (calls, spend an hour and a day, the balance floor), the owner's lane never stopped below 200 calls an hour,
the ids that make a call the owner's, the Hourly cost breaker turning every ceiling off, and its two routes.

    python3 -B tests/unit/alive/test_spend.py
"""
import http.server
import json
import os
import re
import socketserver
import sys
import threading
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402
from kit import TS  # noqa: E402

setUpModule, tearDownModule = kit.setUpModule, kit.tearDownModule
from alive import spend as SP  # noqa: E402

MODEL = 'deepseek-v4-1-flash-1017-uncensored'


def brains_prices():
    with open(os.path.join(kit.LIVE, 'js', 'brains.js'), encoding='utf-8') as f:
        t = f.read()
    j = json.loads(t[t.index('/*JSON*/') + 8:t.index('/*END*/')])
    return {b['id']: b for b in j}


class TestPrices(unittest.TestCase):
    def test_cached_and_uncached_from_brains_js(self):
        P, _ = SP.read_prices(kit.LIVE)
        B = brains_prices()
        p = B[MODEL]
        self.assertEqual(P[MODEL], {'in': p['in'], 'out': p['out'], 'cacheRead': p['cacheRead']})
        u = {'prompt_tokens': 10_000, 'completion_tokens': 300, 'prompt_tokens_details': {'cached_tokens': 9_000}}
        usd, est = SP.chat_cost(P, MODEL, u)
        self.assertFalse(est)
        self.assertAlmostEqual(usd, (1000 * p['in'] + 9000 * p['cacheRead'] + 300 * p['out']) / 1e6, places=12)
        usd2, _ = SP.chat_cost(P, MODEL, {'prompt_tokens': 10_000, 'completion_tokens': 300})
        self.assertAlmostEqual(usd2, (10_000 * p['in'] + 300 * p['out']) / 1e6, places=12)
        self.assertLess(usd, usd2)
        # no usage: an estimate from characters
        usd3, est3 = SP.chat_cost(P, MODEL, None, chars_in=4090, chars_out=400)
        self.assertTrue(est3)
        self.assertAlmostEqual(usd3, (1000 * p['in'] + 100 * p['out']) / 1e6, places=9)

    def test_the_stream_meter_reads_the_usage_chunk(self):
        m = SP.StreamMeter()
        m.feed(b'data: {"choices":[{"delta":{"content":"hey "}}]}\n\ndata: {"choices":[{"delta":{"content":"you"}}]}\n')
        m.feed(b'\ndata: {"choices":[],"usage":{"prompt_tokens":5,"completion_tokens":2}}\n\ndata: [DONE]\n\n')
        self.assertEqual((m.chars, m.text, m.usage), (7, 'hey you', {'prompt_tokens': 5, 'completion_tokens': 2}))


class TestSpend(kit.AliveCase):
    def chat(self, epoch, stream=False, search=False, headers=None, model=MODEL):
        body = {'model': model, 'stream': stream, 'messages': [{'role': 'user', 'content': 'what is new at the lake'}]}
        if search:
            body['venice_parameters'] = {'enable_web_search': 'on'}
        h = {'X-Taylor-Mind': str(epoch)}
        h.update(headers or {})
        return self.srv.req('POST', '/api/chat', body, headers=h)

    def test_the_host_is_the_leases_not_the_header(self):
        self.start(brain=True)
        e = self.claim('page', visible=True)
        st, _, b, _ = self.chat(e, headers={'X-Taylor-Host': 'runner'})
        self.assertEqual(st, 200, b)
        self.assertGreater(self.A.spend.today('page'), 0)
        self.assertEqual(self.A.spend.today('runner'), 0)
        self.assertEqual(self.brain.reqs[-1]['headers'].get('X-Taylor-Host'), 'page')

    def test_a_streamed_call_asks_for_usage_and_settles_cached_tokens(self):
        self.start(brain=True)
        p = brains_prices()[MODEL]
        self.brain.usage = {'prompt_tokens': 20_000, 'completion_tokens': 100, 'prompt_tokens_details': {'cached_tokens': 18_000}}
        e = self.claim('runner')
        st, _, raw, _ = self.chat(e, stream=True)
        self.assertEqual(st, 200)
        sent = self.brain.reqs[-1]['body']
        self.assertEqual(sent['stream_options'], {'include_usage': True})
        want = (2000 * p['in'] + 18_000 * p['cacheRead'] + 100 * p['out']) / 1e6
        self.assertAlmostEqual(self.A.spend.today('runner'), round(want, 8), places=8)
        self.assertFalse(self.A.spend.view()['est'])

    def test_a_search_call_adds_the_search_price(self):
        self.start(brain=True)
        p = brains_prices()[MODEL]
        e = self.claim('runner')
        st, _, b, _ = self.chat(e, search=True)
        self.assertEqual(st, 200, b)
        want = (1000 * p['in'] + 50 * p['out']) / 1e6 + 0.01
        self.assertAlmostEqual(self.A.spend.today('runner'), want, places=7)

    def test_the_cap_stops_runner_calls_only(self):
        self.start(brain=True)
        self.house({'closed': {'capUsd': 0.0001}})
        e = self.claim('runner')
        self.assertEqual(self.chat(e)[0], 200)
        n = len(self.brain.reqs)
        st, _, b, _ = self.chat(e)
        self.assertEqual((st, b['error']), (429, 'closed cap'))
        self.assertEqual(len(self.brain.reqs), n)
        # the house says so once a day
        self.chat(e)
        notes = [c for c in self.calls('termux-notification') if 'taylor-house' in c['args']]
        self.assertEqual(len(notes), 1)
        self.assertIn('done for today', ' '.join(notes[0]['args']))
        # the page's calls are never capped
        self.assertIsNone(self.A.spend.gate('page', {}, self.mod.load_house()))

    def test_the_house_says_it_when_a_runner_call_crosses_the_cap(self):
        # (verify should-fix 6) no refused call needed: the settle that crosses the cap posts the note, once
        self.start(brain=True)
        self.house({'closed': {'capUsd': 0.0001}})
        e = self.claim('runner')
        self.assertEqual(self.chat(e)[0], 200)
        notes = lambda: [c for c in self.calls('termux-notification') if 'taylor-house' in c['args']]  # noqa: E731
        self.assertEqual(len(notes()), 1)
        self.assertIn('done for today', ' '.join(notes()[0]['args']))
        self.assertEqual(self.chat(e)[0], 429)
        self.assertEqual(len(notes()), 1)
        # the page's own spend never posts it
        self.at(kit.local_ms(9, 0, day_offset=1))
        self.A.spend.add('page', 5.0)
        self.assertEqual(len(notes()), 1)

    def test_cap_zero_refuses_the_runners_first_call(self):
        self.start(brain=True)
        self.house({'closed': {'capUsd': 0}})
        e = self.claim('runner')
        st, _, b, _ = self.chat(e)
        self.assertEqual((st, b['error'], b['cap']), (429, 'closed cap', 0.0))
        self.assertEqual(self.brain.reqs, [])

    def test_the_day_turns_over_at_the_phones_midnight(self):
        self.start()
        self.at(kit.local_ms(23, 58))
        self.A.spend.add('runner', 0.3)
        self.assertAlmostEqual(self.A.spend.today('runner'), 0.3)
        self.at(kit.local_ms(0, 1, day_offset=1))
        self.assertEqual(self.A.spend.today('runner'), 0)

    def test_the_owners_lane_past_the_cap(self):
        self.start()
        self.at(kit.local_ms(15, 0))     # the 31 minutes below stay in one day on the phone's clock (the cap is a day's)
        self.house({'closed': {'capUsd': 0.01}})
        self.A.spend.add('runner', 0.05)
        st, b = self.A.notify.reply('you still up?')
        self.assertEqual(st, 200, b)
        rid = b['id']
        h = self.mod.load_house()
        for _ in range(3):
            self.assertIsNone(self.A.spend.gate('runner', {'X-Taylor-Input': rid}, h))
        self.assertEqual(self.A.spend.gate('runner', {'X-Taylor-Input': rid}, h)['error'], 'closed cap')
        self.assertEqual(self.A.spend.gate('runner', {'X-Taylor-Input': 'in_000000000000'}, h)['error'], 'closed cap')
        st, b = self.A.notify.reply('and now?')
        self.advance(31 * 60_000)
        self.assertEqual(self.A.spend.gate('runner', {'X-Taylor-Input': b['id']}, h)['error'], 'closed cap')


# --- the meter (H5) --------------------------------------------------------------------------------------------------
USAGE = {'prompt_tokens': 1000, 'completion_tokens': 50}


class MeterCase(kit.AliveCase):
    def setUp(self):
        super().setUp()
        self.sp = self.A.spend
        self.fetched = []
        self.bal = None

        def fake_fetch():                  # never the network: the reading is whatever the case says
            self.fetched.append(1)
            return self.bal
        self.sp.fetch_balance = fake_fetch

    def H(self, patch=None):
        """The house as gate reads it, with house.hands numbers set in memory (their keys arrive with H1a)."""
        h = self.mod.load_house()
        for k, v in (patch or {}).items():
            h.setdefault('hands', {})[k] = v
        return h

    def call(self, house=None, iid=None, host='page', usd=None, kind=None):
        """One call through the meter: gate, then (when it goes) its settle, in this thread as in a request."""
        hd = {'X-Taylor-Input': iid} if iid else {}
        r = self.sp.gate(host, hd, house or self.mod.load_house(), kind=kind)
        if r:
            return r
        if usd is None:
            self.sp.settle(host, MODEL, USAGE)
        else:
            self.sp.add(host, usd, call=True)
        return None

    def calls_hour(self, lane):
        return self.sp.snapshot()[lane]['callsHour']

    def ids(self, n):
        return [self.sp.mint('say') for _ in range(n)]


class TestMeterLanes(MeterCase):
    def test_his_131st_call_429_while_the_owners_lane_goes_on_to_200(self):
        self.start()
        self.at(kit.local_ms(10, 0))
        h = self.mod.load_house()
        for i in range(130):
            self.assertIsNone(self.call(h), i)
        r = self.call(h)
        self.assertEqual((r['error'], r['lane'], r['why']), ('meter', 'his', 'calls'))
        self.assertEqual(r['until'], kit.local_ms(10, 0) + 61 * 60_000)   # the first minute's calls, an hour on
        self.assertEqual(self.calls_hour('his'), 130)
        # the owner's lane goes on: 3 calls an id, 200 in the hour
        n = 0
        for iid in self.ids(67):
            for _ in range(3):
                if n < 200:
                    self.assertIsNone(self.call(h, iid), n)
                    n += 1
        self.assertEqual(self.calls_hour('owner'), 200)
        iid = self.sp.mint('type')
        r = self.call(h, iid)
        self.assertEqual((r['error'], r['lane'], r['why']), ('meter', 'owner', 'calls'))
        # his lane still stopped, and an hour on both go again
        self.assertEqual(self.call(h)['lane'], 'his')
        self.advance(61 * 60_000)
        self.assertIsNone(self.call(h))
        self.assertIsNone(self.call(h, self.sp.mint('say')))

    def test_an_owner_label_without_a_valid_id_counts_as_his(self):
        self.start()
        self.at(kit.local_ms(10, 0))
        h = self.mod.load_house()
        for bad in ('p-0000000000000000', 'in_000000000000', '   ', 'x' * 300):
            self.assertIsNone(self.call(h, bad))
        self.assertEqual((self.calls_hour('his'), self.calls_hour('owner')), (4, 0))
        # an id gives 3 calls; the 4th is his
        iid = self.sp.mint('say')
        for _ in range(4):
            self.assertIsNone(self.call(h, iid))
        self.assertEqual((self.calls_hour('his'), self.calls_hour('owner')), (5, 3))
        # just under 30 minutes on, a fresh id still counts; past 30 minutes it is his
        iid = self.sp.mint('say')
        self.advance(30 * 60_000 - 10_000)
        self.call(h, iid)
        self.assertEqual(self.calls_hour('owner'), 4)
        self.advance(20_000)
        self.call(h, iid)
        self.assertEqual((self.calls_hour('his'), self.calls_hour('owner')), (6, 4))

    def test_a_message_from_the_notification_is_the_owners_lane_on_the_runner_too(self):
        self.start()
        self.at(kit.local_ms(15, 0))
        st, b = self.A.notify.reply('you up?')
        self.assertEqual(st, 200, b)
        h = self.mod.load_house()
        for _ in range(3):
            self.assertIsNone(self.call(h, b['id'], host='runner'))
        self.assertIsNone(self.call(h, b['id'], host='runner'))
        self.assertEqual((self.calls_hour('owner'), self.calls_hour('his')), (3, 1))

    def test_a_message_from_the_notification_past_30_minutes_is_his(self):
        self.start()
        self.at(kit.local_ms(15, 0))
        st, b = self.A.notify.reply('still there?')
        self.assertEqual(st, 200, b)
        h = self.mod.load_house()
        self.advance(29 * 60_000)
        self.assertTrue(self.sp.lane_ok(b['id']))                 # never used, still young: the owner's
        self.advance(2 * 60_000)                                  # 31 minutes old, the inbox still holds it
        self.assertIsNotNone(self.A.notify.inbox_item(b['id']))
        self.assertFalse(self.sp.lane_ok(b['id']))
        self.assertIsNone(self.call(h, b['id'], host='runner'))
        self.assertEqual((self.calls_hour('owner'), self.calls_hour('his')), (0, 1))

    def test_breaker_limit_60_his_71st(self):
        self.start()
        self.at(kit.local_ms(10, 0))
        self.house({'safety': {'breakerLimit': 60}})
        h = self.mod.load_house()
        for i in range(70):
            self.assertIsNone(self.call(h), i)
        self.assertEqual(self.call(h)['why'], 'calls')
        self.assertEqual(SP.lane_caps(60), (70, 200))
        self.assertEqual(SP.lane_caps(120), (130, 200))
        self.assertEqual(SP.lane_caps(150), (160, 245))          # 1.5 x 150 + 20: above the page's own ceiling
        self.assertEqual(SP.lane_caps(2000), (2010, 3020))

    def test_breaker_off_no_429(self):
        self.start()
        self.at(kit.local_ms(10, 0))
        self.house({'safety': {'breaker': 'off'}})
        h = self.H({'spendPerHourCents': 1, 'spendPerDayCents': 1})
        self.bal = 0.01
        self.sp.read_balance()
        for i in range(300):
            self.assertIsNone(self.call(h, usd=0.05), i)
        for iid in self.ids(80):
            for _ in range(3):
                self.assertIsNone(self.call(h, iid))
        snap = self.sp.snapshot(h)
        self.assertEqual((snap['breaker'], snap['his']['callsCap'], snap['owner']['callsCap']), ('off', None, None))
        # the Safety master off is the breaker off too
        self.house({'safety': {'breaker': 'on'}})
        self.assertEqual(self.call(self.mod.load_house())['lane'], 'his')
        self.house({'switches': {'safety': 'off'}})
        self.assertIsNone(self.call(self.mod.load_house()))

    def test_the_owners_lane_is_never_stopped_by_his_spend_or_the_floor(self):
        self.start()
        self.at(kit.local_ms(10, 0))
        h = self.H()
        self.sp.add('page', 2.0, lane='owner', call=True)        # the owner's talk costs what it costs
        self.assertIsNone(self.call(h))
        self.sp.add('page', 5.0, lane='his', call=True)
        self.bal = 0.5
        self.sp.read_balance()
        self.assertEqual(self.call(h)['lane'], 'his')
        self.assertIsNone(self.call(h, self.sp.mint('say')))


class TestMeterSpend(MeterCase):
    def test_spend_ceilings_per_hour_and_day_across_hours_reset_at_midnight(self):
        self.start()
        self.at(kit.local_ms(9, 0))
        h = self.H()
        self.assertIsNone(self.call(h, usd=0.30))
        self.advance(10 * 60_000)
        self.assertIsNone(self.call(h, usd=0.30))
        r = self.call(h)
        self.assertEqual((r['lane'], r['why'], r['until']), ('his', 'hour', kit.local_ms(9, 0) + 61 * 60_000))
        self.assertEqual(self.sp.snapshot(h)['his']['spendHourCents'], 60.0)
        # the owner's own spend in the hour doesn't count for him
        self.sp.add('page', 1.0, lane='owner')
        self.advance(51 * 60_000)        # 10:01: the 9:00 half is out of the hour, the 9:10 half isn't
        self.assertIsNone(self.call(h, usd=0.40))
        self.assertEqual(self.call(h)['why'], 'hour')
        # 50 cents an hour on, across the hours, to 300 cents in the day (100 so far)
        t = kit.local_ms(11, 0)
        while self.sp.snapshot(h)['his']['spendDayCents'] < 299.99:
            self.at(t)
            self.assertIsNone(self.call(h, usd=0.50))
            t += 70 * 60_000
        self.at(t)
        r = self.call(h)
        self.assertEqual((r['why'], r['until']), ('day', kit.local_ms(0, 0, day_offset=1)))
        self.assertEqual(self.sp.snapshot(h)['his']['spendDayCents'], 300.0)
        # the phone's midnight turns the day
        self.at(kit.local_ms(0, 1, day_offset=1))
        self.assertIsNone(self.call(h))
        self.assertEqual(self.sp.snapshot(h)['owner']['spendDayCents'], 0.0)

    def test_the_hour_runs_across_midnight(self):
        self.start()
        self.at(kit.local_ms(23, 40))
        h = self.H()
        self.assertIsNone(self.call(h, usd=0.60))
        self.at(kit.local_ms(0, 10, day_offset=1))
        self.assertEqual(self.call(h)['why'], 'hour')

    def test_an_hour_is_never_shorter_than_60_minutes(self):
        self.start()
        t0 = kit.local_ms(10, 0)
        self.at(t0 + 59_000)                                      # late in minute 0
        self.assertIsNone(self.call())
        self.assertEqual(self.calls_hour('his'), 1)
        self.at(t0 + 60 * 60_000 + 30_000)                        # 60:30, 59 min 31 s after the call
        self.assertEqual(self.calls_hour('his'), 1)
        self.at(t0 + 60 * 60_000 + 58_000)                        # 60:58, 59 min 59 s after it
        self.assertEqual(self.calls_hour('his'), 1)
        self.at(t0 + 61 * 60_000)                                 # 61:00, the row's hour is over
        self.assertEqual(self.calls_hour('his'), 0)

    def test_the_owners_numbers_in_house_hands(self):
        self.start()
        self.at(kit.local_ms(10, 0))
        h = self.H({'spendPerHourCents': 10, 'spendPerDayCents': 5000})
        self.assertIsNone(self.call(h, usd=0.09))
        self.assertIsNone(self.call(h, usd=0.01))
        self.assertEqual(self.call(h)['why'], 'hour')
        # 0 stops his lane; out of range or not a whole number reads as the house default
        self.assertEqual(self.call(self.H({'spendPerHourCents': 0}))['why'], 'hour')
        for bad in (-1, 1001, 0.5, True, '60', None):
            self.assertEqual(SP.hands_money(self.H({'spendPerHourCents': bad}), 'spendPerHourCents'), 60, bad)
        self.assertEqual(SP.hands_money({}, 'spendPerDayCents'), 300)
        self.assertEqual(SP.hands_money({}, 'balanceFloorCents'), 200)
        self.assertEqual(SP.hands_money(self.H({'balanceFloorCents': 10000}), 'balanceFloorCents'), 10000)
        snap = self.sp.snapshot(self.H({'spendPerHourCents': 10}))
        self.assertEqual((snap['his']['spendHourCapCents'], snap['his']['spendDayCapCents']), (10, 300))

    def test_voice_and_ears_are_counted_never_stopped(self):
        self.start()
        self.at(kit.local_ms(10, 0))
        h = self.H({'spendPerHourCents': 0})
        self.assertEqual(self.call(h)['why'], 'hour')
        self.assertIsNone(self.sp.gate('page', {}, h, kind='speech'))
        self.sp.settle_speech('page', 1000)
        self.assertIsNone(self.sp.gate('page', {}, h, kind='transcribe'))
        self.sp.settle_transcribe('page', 60)
        snap = self.sp.snapshot(h)
        self.assertEqual(snap['his']['callsHour'], 0)             # brain calls only
        self.assertGreater(snap['his']['spendHourCents'], 0)

    def test_one_diary_line_a_refusal_window(self):
        self.start()
        self.at(kit.local_ms(10, 0))
        h = self.H({'spendPerHourCents': 0})
        for _ in range(3):
            self.call(h)
        lines = self.diary('meter')
        self.assertEqual(len(lines), 1)
        self.assertEqual((lines[0]['lane'], lines[0]['why']), ('his', 'hour'))
        self.assertNotIn('text', lines[0])


class TestMeterFloor(MeterCase):
    def test_the_floor_stops_his_lane_only(self):
        self.start()
        self.at(kit.local_ms(10, 0))
        h = self.H()
        # unreadable: no floor
        self.assertIsNone(self.sp.read_balance())
        self.assertIsNone(self.call(h))
        self.assertEqual(self.sp.snapshot(h)['balanceCents'], 'unreadable')
        self.bal = 1.99
        self.assertEqual(self.sp.read_balance(), 199.0)
        r = self.call(h)
        self.assertEqual((r['lane'], r['why']), ('his', 'floor'))
        self.assertAlmostEqual(r['until'], kit.local_ms(10, 10), delta=5000)    # the next reading
        self.assertIsNone(self.call(h, self.sp.mint('say')))
        self.assertEqual(self.sp.snapshot(h)['balanceCents'], 199.0)
        # the owner's floor of 0 is no floor; a lower floor lets him go
        self.assertIsNone(self.call(self.H({'balanceFloorCents': 0})))
        self.assertIsNone(self.call(self.H({'balanceFloorCents': 150})))
        # a reading older than 30 minutes is unreadable again
        self.advance(31 * 60_000)
        self.assertIsNone(self.call(h))
        self.assertEqual(self.sp.snapshot(h)['balanceCents'], 'unreadable')
        # a failed reading keeps no number
        self.bal = None
        self.assertIsNone(self.sp.read_balance())
        self.assertIsNone(self.call(h))

    def test_when_a_reading_is_wanted(self):
        self.start()
        self.at(kit.local_ms(10, 0))
        self.assertTrue(self.mod.CFG.venice.startswith('https://'))
        self.assertFalse(self.sp.balance_wanted())                # nothing of his since the last reading
        self.bal = 1.99
        self.sp.read_balance()
        self.assertTrue(self.sp.balance_wanted())                 # under the floor: wanted with no call of his
        self.assertFalse(self.sp.balance_wanted(self.H({'balanceFloorCents': 150})))
        self.bal = 2.00
        self.sp.read_balance()
        self.assertFalse(self.sp.balance_wanted())                # at the floor and nothing of his: not wanted
        self.call()
        self.assertTrue(self.sp.balance_wanted())
        self.assertFalse(self.sp.balance_wanted(self.H({'balanceFloorCents': 0})))
        self.house({'safety': {'breaker': 'off'}})
        self.assertFalse(self.sp.balance_wanted())
        self.house({'safety': {'breaker': 'on'}})
        self.mod.CFG.venice = 'http://127.0.0.1:9'                # the key never goes over plain http
        self.assertFalse(self.sp.balance_wanted())
        self.mod.CFG.venice = self.mod.VENICE
        kf = os.environ.get('TAYLOR_TEST_KEY_FILE')
        os.environ['TAYLOR_TEST_KEY_FILE'] = os.path.join(self.case, 'no_key_here.txt')
        os.environ.pop('VENICE_API_KEY', None)
        try:
            self.assertFalse(self.sp.balance_wanted())
        finally:
            if kf is None:
                os.environ.pop('TAYLOR_TEST_KEY_FILE', None)
            else:
                os.environ['TAYLOR_TEST_KEY_FILE'] = kf

    def test_the_background_reading(self):
        self.start()
        self.at(kit.local_ms(10, 0))
        self.bal = 42.5
        self.sp.balance_every_s = 0.05
        self.sp.start()
        try:
            time.sleep(0.3)
            self.assertEqual(self.fetched, [])                     # nothing of his yet: nothing read
            self.call()
            t0 = time.time()
            while not self.fetched and time.time() - t0 < 5:
                time.sleep(0.02)
            self.assertEqual(self.fetched, [1])
            self.assertEqual(self.sp.balance(), 4250.0)
            time.sleep(0.3)
            self.assertEqual(self.fetched, [1])                    # one reading per call of his, at most
        finally:
            self.sp.stop()

    def test_the_floor_holds_while_the_balance_stays_under_it(self):
        self.start()
        t0 = kit.local_ms(10, 0)
        self.at(t0)
        h = self.H()
        self.bal = 1.00                                           # $1.00, under the $2.00 floor, all hour
        self.assertIsNone(self.call(h))                           # nothing read yet: his first call goes
        self.assertEqual(self.sp.balance_tick(), 100.0)           # the loop's turn reads it
        through, whys = [], set()
        for minute in range(1, 71):                               # his lane tries once a minute for 70 minutes
            self.advance(60_000)
            if minute % 10 == 0:
                self.sp.balance_tick()                            # the loop's turn, every 10 minutes of uptime
            r = self.call(h)
            if r is None:
                through.append(minute)
                continue
            whys.add((r['lane'], r['why']))
            self.assertGreater(r['until'], self.mod.now_ms())     # the next reading, never one in the past
            self.assertLessEqual(r['until'], self.mod.now_ms() + 10 * 60_000)
        self.assertEqual(through, [])
        self.assertEqual(whys, {('his', 'floor')})
        self.assertEqual(len(self.fetched), 8)                    # a reading every 10 minutes, no call of his needed
        self.assertEqual(self.calls_hour('his'), 0)
        self.assertEqual(self.sp.snapshot(h)['balanceCents'], 100.0)
        # readings that fail leave the last one to age out; the next good one is still under: still stopped
        self.bal = None
        for _ in range(2):
            self.advance(10 * 60_000)
            self.assertIsNone(self.sp.balance_tick())
            r = self.call(h)
            self.assertEqual(r['why'], 'floor')
            self.assertGreater(r['until'], self.mod.now_ms())
        # a third failure: the kept reading is past 30 minutes (unreadable), and the loop still tries 10 minutes on
        self.advance(10 * 60_000)
        n = len(self.fetched)
        self.assertIsNone(self.sp.balance_tick())
        self.assertEqual(len(self.fetched), n + 1)
        self.assertIsNone(self.sp.balance())
        self.assertTrue(self.sp.balance_wanted())
        self.bal = 1.00
        self.advance(10 * 60_000)
        self.assertEqual(self.sp.balance_tick(), 100.0)
        self.assertEqual(self.call(h)['why'], 'floor')
        # the owner tops up: the next reading opens his lane, not the old reading ageing out
        self.bal = 25.00
        self.advance(10 * 60_000)
        self.assertEqual(self.sp.balance_tick(), 2500.0)
        self.assertIsNone(self.call(h))
        # over the floor and nothing of his since that reading: the loop reads no more
        n = len(self.fetched)
        self.assertEqual(self.sp.balance_tick(), 2500.0)          # his call above made one wanted
        self.advance(10 * 60_000)
        self.assertIsNone(self.sp.balance_tick())
        self.assertEqual(len(self.fetched), n + 1)

    def test_the_background_loop_reads_while_under_the_floor(self):
        self.start()
        self.at(kit.local_ms(10, 0))
        self.bal = 1.00
        self.assertEqual(self.sp.read_balance(), 100.0)
        self.fetched.clear()
        self.sp.balance_every_s = 0.05
        self.sp.start()
        try:
            t0 = time.time()
            while len(self.fetched) < 2 and time.time() - t0 < 5:  # no call of his: the floor alone keeps it read
                time.sleep(0.02)
            self.assertGreaterEqual(len(self.fetched), 2)
            self.assertEqual(self.call()['why'], 'floor')
            self.bal = 25.00
            n = len(self.fetched)
            t0 = time.time()
            while self.sp.balance() != 2500.0 and time.time() - t0 < 5:
                time.sleep(0.02)
            self.assertEqual(self.sp.balance(), 2500.0)
            self.assertGreater(len(self.fetched), n)
            time.sleep(0.2)
            n = len(self.fetched)
            time.sleep(0.3)
            self.assertEqual(len(self.fetched), n)                 # over the floor, nothing of his: no more readings
        finally:
            self.sp.stop()

    def test_find_usd(self):
        self.assertEqual(SP.find_usd({'data': {'balances': {'USD': '12.5', 'DIEM': 3}}}), 12.5)
        self.assertEqual(SP.find_usd({'x': [{'usd': 3}]}), 3.0)
        self.assertIsNone(SP.find_usd({'balances': {'USD': 'lots'}}))
        self.assertIsNone(SP.find_usd({'balances': {'DIEM': 3}}))

    def test_the_reading_goes_to_venice_only_and_never_follows_a_redirect(self):
        seen = {'a': [], 'b': []}

        def server(name, answer):
            class Hd(http.server.BaseHTTPRequestHandler):
                def log_message(self, *a):
                    pass

                def do_GET(self):
                    seen[name].append((self.path, self.headers.get('Authorization')))
                    code, hdrs, body = answer()
                    self.send_response(code)
                    for k, v in hdrs.items():
                        self.send_header(k, v)
                    self.send_header('Content-Length', str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)

            class Sv(socketserver.ThreadingMixIn, http.server.HTTPServer):
                daemon_threads = True
            sv = Sv(('127.0.0.1', 0), Hd)
            threading.Thread(target=sv.serve_forever, daemon=True).start()
            return sv
        b = server('b', lambda: (200, {}, b'{"USD": 99}'))
        a = server('a', lambda: (302, {'Location': 'http://127.0.0.1:%d/elsewhere' % b.server_address[1]}, b''))
        try:
            self.start()
            del self.sp.fetch_balance                                 # the real one, against these two
            self.mod.CFG.venice = 'http://127.0.0.1:%d/api/v1' % a.server_address[1]
            self.assertIsNone(self.sp.fetch_balance())
            self.assertEqual(seen['a'], [('/api/v1/api_keys/rate_limits', 'Bearer ' + TS.FAKE_KEY)])
            self.assertEqual(seen['b'], [])
            self.mod.CFG.venice = 'http://127.0.0.1:%d/api/v1' % b.server_address[1]
            self.assertEqual(self.sp.fetch_balance(), 99.0)
            kf = os.environ.get('TAYLOR_TEST_KEY_FILE')
            os.environ['TAYLOR_TEST_KEY_FILE'] = os.path.join(self.case, 'no_key_here.txt')
            os.environ.pop('VENICE_API_KEY', None)
            try:
                self.assertIsNone(self.sp.fetch_balance())             # no key: no call
            finally:
                if kf is None:
                    os.environ.pop('TAYLOR_TEST_KEY_FILE', None)
                else:
                    os.environ['TAYLOR_TEST_KEY_FILE'] = kf
            self.assertEqual(len(seen['b']), 1)
        finally:
            for sv in (a, b):
                sv.shutdown()
                sv.server_close()


class TestMeterRoutes(MeterCase):
    def chat(self, epoch, iid=None, stream=False):
        body = {'model': MODEL, 'stream': stream, 'messages': [{'role': 'user', 'content': 'hey'}]}
        h = {'X-Taylor-Mind': str(epoch)}
        if iid:
            h['X-Taylor-Input'] = iid
        return self.srv.req('POST', '/api/chat', body, headers=h)

    def test_owner_input_mints_an_id_for_the_page_only(self):
        self.start(brain=True)
        e = self.claim('page', visible=True)
        st, _, b, _ = self.post('/api/meter/owner-input', {'at': 1, 'kind': 'type', 'text': 'never kept'}, epoch=e)
        self.assertEqual(st, 200, b)
        self.assertRegex(b['id'], r'^p-[0-9a-f]{16}$')
        with open(self.dpath('spend.json'), encoding='utf-8') as f:
            raw = f.read()
        self.assertNotIn('never kept', raw)
        self.assertIn(b['id'], raw)
        # fenced: a page whose epoch isn't the lease's gets the lease answer
        st, _, b2, _ = self.post('/api/meter/owner-input', {'kind': 'say'}, epoch=e + 1)
        self.assertNotEqual(st, 200, b2)
        self.assertNotIn('id', b2 or {})
        self.assertEqual(self.post('/api/meter/owner-input', {'kind': 'Say it'}, epoch=e)[0], 400)
        self.assertEqual(self.post('/api/meter/owner-input', [1], epoch=e)[0], 400)
        # the runner never mints (its owner input is the inbox's id)
        self.assertEqual(self.A.lease.release(e)[0], 200)
        r = self.claim('runner')
        st, _, b3, _ = self.post('/api/meter/owner-input', {'kind': 'say'}, epoch=r)
        self.assertEqual(st, 403, b3)

    def test_the_proxy_meters_each_lane(self):
        self.start(brain=True)
        self.at(kit.local_ms(10, 0))
        e = self.claim('page', visible=True)
        iid = self.post('/api/meter/owner-input', {'kind': 'say'}, epoch=e)[2]['id']
        self.assertEqual(self.chat(e, iid)[0], 200)
        self.assertEqual(self.chat(e, iid, stream=True)[0], 200)
        self.assertEqual(self.chat(e, stream=True)[0], 200)
        snap = self.sp.snapshot()
        self.assertEqual((snap['owner']['callsHour'], snap['his']['callsHour']), (2, 1))
        self.assertGreater(snap['owner']['spendDayCents'], 0)
        # his lane full: his call never reaches the brain, the owner's does
        for _ in range(129):
            self.sp.add('page', 0, lane='his', call=True)
        n = len(self.brain.reqs)
        st, _, b, _ = self.chat(e, stream=True)
        self.assertEqual((st, b['error'], b['lane']), (429, 'meter', 'his'))
        self.assertEqual(len(self.brain.reqs), n)
        self.assertEqual(self.chat(e, iid, stream=True)[0], 200)
        self.assertEqual(len(self.brain.reqs), n + 1)

    def test_the_meter_view_needs_the_owners_pairing(self):
        self.start()
        st, _, b, _ = self.srv.req('GET', '/api/meter')
        self.assertEqual((st, b), (403, {'error': 'pair'}))
        self.A.api.owner_ok = lambda h: False
        self.assertEqual(self.srv.req('GET', '/api/meter')[0], 403)
        self.A.api.owner_ok = lambda h: True
        st, _, b, _ = self.srv.req('GET', '/api/meter')
        self.assertEqual(st, 200, b)
        for lane in ('his', 'owner'):
            self.assertEqual(set(b[lane]) >= {'callsHour', 'spendHourCents', 'spendDayCents', 'callsCap'}, True)
        self.assertEqual((b['his']['callsCap'], b['owner']['callsCap'], b['breaker']), (130, 200, 'on'))
        self.assertEqual((b['his']['spendHourCapCents'], b['his']['spendDayCapCents'], b['balanceFloorCents']), (60, 300, 200))
        self.assertEqual(b['balanceCents'], 'unreadable')
        self.assertNotIn(TS.FAKE_KEY, json.dumps(b))

    def test_parity_with_serve_and_the_house(self):
        self.start()
        self.assertEqual(SP.PAGE_CAP, self.mod.BREAKER_DEFAULT)
        dh = self.mod.default_hands()
        for k, (d, lo, hi) in SP.HANDS_MONEY.items():
            if k in dh:                                            # once H1a's default_hands carries them
                self.assertEqual(dh[k], d, k)
        self.assertEqual(SP.HANDS_MONEY, {'spendPerHourCents': (60, 0, 1000), 'spendPerDayCents': (300, 0, 5000),
                                          'balanceFloorCents': (200, 0, 10000)})
        src = open(SP.__file__, encoding='utf-8').read()
        self.assertIsNone(re.search(r'print\(|stderr|diary\([^)]*venice_key', src))


if __name__ == '__main__':
    unittest.main(verbosity=2)
