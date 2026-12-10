#!/usr/bin/env python3
"""What he costs (A2, review M10, M11): prices from js/brains.js, cached tokens at the cache price, an estimate when no
usage comes back, the runner's host from the lease, the owner's closed cap (runner calls only), the day turning over at
the phone's midnight, and the owner's lane past the cap.

    python3 -B tests/unit/alive/test_spend.py
"""
import json
import os
import sys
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


if __name__ == '__main__':
    unittest.main(verbosity=2)
