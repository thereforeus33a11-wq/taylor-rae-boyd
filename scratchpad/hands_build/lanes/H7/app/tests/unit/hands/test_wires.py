#!/usr/bin/env python3
"""What H1b wires for the later packages: fetch_text (an add-on's fetch with /api/fetch's checks, the text whole up to
its limit, never his finds), the never-trimmed site blocks, the kid_stop hooks, the lease's on_leave, and the house
change every owner change ends in (his hands hear it; Hands off or a pause puts out the torch he lit and stops his voice,
never the owner's own). Stub Termux:API commands, a stood-in web, nothing leaves this machine.

    python3 -B tests/unit/hands/test_wires.py
"""
import json
import os
import sys
import threading
import time
import unittest
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tests', 'unit', 'alive'))
sys.path.insert(0, ROOT)
import kit  # noqa: E402
TS = kit.TS

setUpModule, tearDownModule = kit.setUpModule, kit.tearDownModule


class Web:
    """The web, stood in for: build_opener() returns an opener that answers from self.pages (url -> (ctype, bytes))."""

    def __init__(self):
        self.pages, self.asked = {}, []
        web = self

        class Resp:
            def __init__(self, url, ctype, body):
                import email.message
                self.url, self.body = url, body
                self.headers = email.message.Message()
                self.headers['Content-Type'] = ctype

            def read(self, n=-1):
                return self.body if n is None or n < 0 else self.body[:n]

            def geturl(self):
                return self.url

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

        class Opener:
            def open(self, req, timeout=None):
                web.asked.append((req.full_url, dict(req.header_items())))
                ctype, body = web.pages[req.full_url]
                return Resp(req.full_url, ctype, body)
        self.Opener = Opener


class TestFetchText(kit.AliveCase):
    def setUp(self):
        super().setUp()
        self.web = Web()
        self.saved = (urllib.request.build_opener, self.mod.public_host)
        urllib.request.build_opener = lambda *a: self.web.Opener()
        self.mod.public_host = lambda h: h not in ('10.0.0.1', 'router.lan')
        self.start()

    def tearDown(self):
        urllib.request.build_opener, self.mod.public_host = self.saved
        super().tearDown()

    def page(self, url, title, words, ctype='text/html; charset=utf-8'):
        self.web.pages[url] = (ctype, ('<html><head><title>%s</title><script>var x=1</script></head><body><p>%s</p>'
                                       '</body></html>' % (title, words)).encode('utf-8'))

    def test_the_text_whole_up_to_its_limit_and_never_his_finds(self):
        m = self.mod
        long = ' '.join('word%d' % i for i in range(9000))          # about 70 KB: far past /api/fetch's 12,000 chars
        self.page('https://example.com/a', 'Boots', long)
        r = m.fetch_text('https://example.com/a', 512 * 1024)
        self.assertEqual((r['title'], r['cut']), ('Boots', False))
        self.assertTrue(r['text'].startswith('word0 word1') and r['text'].endswith('word8999'))
        self.assertNotIn('var x', r['text'])
        r = m.fetch_text('https://example.com/a', 1000)
        self.assertTrue(r['cut'])
        self.assertEqual(r['bytes'], 1000)
        self.assertLess(len(r['text']), 1000)
        # no cookie, no key, no house header goes with it
        for _, h in self.web.asked:
            self.assertEqual({k.lower() for k in h}, {'user-agent'})
        self.assertFalse(os.path.exists(self.dpath('finds.json')))
        # through the hands' ctx too (the narrow one)
        self.assertEqual(m.HANDS.ctx.fetch_text('https://example.com/a', 64 * 1024)['title'], 'Boots')

    def test_the_checks_before_anything_is_fetched(self):
        m = self.mod
        self.page('https://example.com/b', 'B', 'plain')
        for url, why in (('ftp://example.com/x', 'link'), ('javascript:alert(1)', 'link'), ('https://10.0.0.1/', 'private address'),
                         ('http://router.lan/admin', 'private address')):
            self.assertEqual(m.fetch_text(url, 1000)['refused'], why, url)
        self.assertEqual(m.fetch_text('https://example.com/b', 'x')['refused'], 'limit')
        # a site an add-on fetch found across the line: the host and everything under it, never the rest of the web
        m.kid_block_host('www.Example.com')
        for url in ('https://example.com/b', 'https://cdn.example.com/c', 'https://WWW.example.com/d'):
            self.assertEqual(m.fetch_text(url, 1000), {'refused': 'blocked', 'kid': True}, url)
        self.page('https://notexample.com/b', 'B', 'plain')
        self.assertEqual(m.fetch_text('https://notexample.com/b', 1000)['title'], 'B')
        # one page that crossed it before (read:'s per-page rule)
        self.page('https://other.example.org/p', 'P', 'plain')
        m.kid_block_url('https://other.example.org/p')
        self.assertEqual(m.fetch_text('https://other.example.org/p?utm_source=x', 1000)['refused'], 'blocked')
        self.assertEqual(len(self.web.asked), 1)
        # stepped away: nothing at all
        until = m.kid_stop('screen')
        self.assertEqual(m.fetch_text('https://notexample.com/b', 1000), {'refused': 'away', 'kid': True, 'until': until})
        self.assertEqual(len(self.web.asked), 1)

    def test_a_page_across_the_line_anywhere_in_it(self):
        m = self.mod
        words = ' '.join(['plain words'] * 3000) + ' ' + TS.KID_HIT          # past the first 12,000 characters
        self.page('https://site.example.net/far', 'Far', words)
        r = m.fetch_text('https://site.example.net/far', 512 * 1024)
        self.assertEqual((r['refused'], r['kid']), ('kid', True))
        self.assertGreater(r['until'], m.now_ms())
        self.assertTrue(m.kid_blocked('https://site.example.net/far'))
        self.assertEqual([d['where'] for d in self.diary('kid_block')], ['addon'])
        self.assertFalse(TS.has_words(json.dumps(r)))
        # its address alone: he steps away, nothing is fetched
        os.remove(self.dpath('kid.json'))
        n = len(self.web.asked)
        self.assertEqual(m.fetch_text('https://x.example.net/' + TS.KID_HIT.replace(' ', '-'), 1000)['refused'], 'kid')
        self.assertEqual(len(self.web.asked), n)

    def test_their_business_stays_off_the_web(self):
        m = self.mod
        self.page('https://example.com/q', 'Q', 'plain')
        held = m.PrivateTerms(['Jordan'])
        m.private_block = lambda text: held
        self.assertEqual(m.fetch_text('https://example.com/q', 1000), {'refused': 'private', 'private': True})
        self.assertEqual([d['verb'] for d in self.diary('private_blocked')], ['addon'])
        self.house({'safety': {'privacy': 'off'}})
        self.assertEqual(m.fetch_text('https://example.com/q', 1000)['title'], 'Q')


class TestBlocksAndHooks(kit.AliveCase):
    def test_site_blocks_are_never_trimmed(self):
        m = self.mod
        self.start()
        for i in range(2100):
            m.kid_block_host('site%d.example' % i)
        for i in (0, 1, 999, 2099):
            self.assertTrue(m.kid_host_blocked('site%d.example' % i), i)
            self.assertTrue(m.kid_host_blocked('a.b.site%d.example' % i), i)
        self.assertFalse(m.kid_host_blocked('example'))
        self.assertFalse(m.kid_host_blocked('xsite1.example'))
        self.assertFalse(m.kid_host_blocked(''))
        with open(self.dpath('kid_blocked_hosts.json'), encoding='utf-8') as f:
            self.assertEqual(len(json.load(f)), 2100)
        # read:'s page list is a different file, untouched
        self.assertFalse(os.path.exists(self.dpath('kid_blocked.json')))

    def test_a_kid_stop_tells_every_hook_once_and_a_failing_one_holds_nothing(self):
        m = self.mod
        self.start()
        self.assertIn('screen', m.KID_WHERE)
        self.assertIn('addon', m.KID_WHERE)
        got = []

        def bad(where, until):
            raise RuntimeError('boom')
        m.HANDS.ctx.kid_on_stop(bad)
        m.HANDS.ctx.kid_on_stop(lambda where, until: got.append((where, until)))
        m.kid_on_stop(bad)          # the same one twice: told once
        until = m.kid_stop('screen')
        self.assertEqual(got, [('screen', until)])
        self.assertEqual(m.kid_state(), {'until': until})
        m.kid_stop('addon')
        self.assertEqual([g[0] for g in got], ['screen', 'addon'])
        self.assertEqual([d['where'] for d in self.diary('kid_block')], ['screen', 'addon'])


class TestLeaseLeaves(kit.AliveCase):
    def setUp(self):
        super().setUp()
        self.L = sys.modules['alive.lease']
        self.wait = self.L.PREEMPT_WAIT_S
        self.L.PREEMPT_WAIT_S = 0.2
        self.start()
        self.left = []
        self.A.lease.on_leave(self.left.append)

    def tearDown(self):
        self.L.PREEMPT_WAIT_S = self.wait
        super().tearDown()

    def test_each_way_a_page_lets_go(self):
        lease = self.A.lease
        e1 = self.claim('page', visible=True, rid='page-1')
        self.assertEqual(lease.claim('page', 'page-1', True)[0], 200)          # the same page again: still holds
        self.assertEqual(self.left, [])
        # another visible page takes him
        e2 = self.claim('page', visible=True, rid='page-2')
        self.assertEqual(self.left, [{'id': 'page-1', 'epoch': e1, 'why': 'grant'}])
        # it lets go itself
        self.assertEqual(lease.release(e2)[0], 200)
        self.assertEqual(self.left[-1], {'id': 'page-2', 'epoch': e2, 'why': 'release'})
        # the runner holding him and then a page taking over: the runner was never a page
        r = self.claim('runner')
        e3 = self.claim('page', visible=True, rid='page-3')
        self.assertEqual(len(self.left), 2)
        self.assertGreater(e3, r)
        # its beats stop: the lease expires and it is told once, however often the lease is read
        self.advance(16_000)
        lease.state()
        lease.state()
        self.assertEqual(self.left[-1], {'id': 'page-3', 'epoch': e3, 'why': 'expired'})
        self.assertEqual(len(self.left), 3)
        # a beat that re-arms the same epoch is no leave
        self.assertEqual(lease.beat(e3, True)[0], 200)
        self.assertEqual(len(self.left), 3)

    def test_a_listener_runs_outside_the_lock(self):
        lease = self.A.lease
        done = []

        def other_thread_reads(info):
            t = threading.Thread(target=lambda: done.append(lease.state()['holder']))
            t.start()
            t.join(2)
            done.append(('joined', not t.is_alive()))

        def broken(info):
            raise RuntimeError('boom')
        lease.on_leave(broken)
        lease.on_leave(other_thread_reads)
        e = self.claim('page', visible=True, rid='page-1')
        self.assertEqual(lease.release(e)[0], 200)
        self.assertEqual(done, [None, ('joined', True)])
        self.assertEqual(self.left[-1]['why'], 'release')


class TestHouseChanged(kit.AliveCase):
    def setUp(self):
        super().setUp()
        self.seen = []
        self.real = self.mod.HANDS.house_changed
        self.mod.HANDS.house_changed = lambda old, new: self.seen.append((old['switches'], new['switches']))

    def tearDown(self):
        self.mod.HANDS.house_changed = self.real
        super().tearDown()

    def test_every_owner_change_reaches_his_hands_in_the_same_call(self):
        s = self.start(setup=False)
        self.setup_done(s, house={'switches': {'eyes': 'off'}})
        self.assertEqual(len(self.seen), 1)
        self.assertEqual((self.seen[0][0]['eyes'], self.seen[0][1]['eyes']), ('on', 'off'))
        self.house({'switches': {'hands': 'on', 'screen': 'on'}})
        self.assertEqual(self.seen[-1][1]['screen'], 'on')
        # the Wrist's Stop his screen: a bare patch from no paired page, heard before the answer
        st, _, h, _ = s.req('POST', '/api/house', {'patch': {'switches': {'screen': 'off'}}}, owner=False)
        self.assertEqual(st, 200)
        self.assertEqual((self.seen[-1][0]['screen'], self.seen[-1][1]['screen']), ('on', 'off'))
        # a hands failure never undoes the owner's change
        self.mod.HANDS.house_changed = lambda old, new: 1 / 0
        h = self.house({'switches': {'mind': 'paused'}})
        self.assertEqual(self.mod.load_house()['switches']['mind'], 'paused')
        self.assertEqual(h['switches']['mind'], 'paused')

    def test_hands_off_or_a_pause_puts_out_his_torch_and_his_voice_only(self):
        self.start()
        self.at(kit.local_ms(15, 0))
        P = self.A.phonehands
        self.house({'switches': {'hands': 'on'}, 'hands': {'phoneAllowed': {'torch': True}}})
        self.assertEqual(P.hand('torch', 'on')[0], 200)
        self.assertTrue(P.lit)
        self.house({'switches': {'hands': 'off'}})
        self.assertEqual([c['args'] for c in self.calls('termux-torch')], [['on'], ['off']])
        self.assertFalse(P.lit)
        self.assertIsNone(P.torch_timer)
        # the owner's own torch (he never lit it): left alone
        self.house({'switches': {'hands': 'on'}})
        self.house({'switches': {'hands': 'off'}})
        self.assertEqual(len(self.calls('termux-torch')), 2)
        # he lit it, then turned it off himself: nothing more to do
        self.house({'switches': {'hands': 'on'}})
        P.hand('torch', 'on')
        P.hand('torch', 'off')
        self.assertFalse(P.lit)
        self.house({'switches': {'mind': 'paused'}})
        self.assertEqual([c['args'] for c in self.calls('termux-torch')][2:], [['on'], ['off']])
        self.house({'switches': {'mind': 'awake'}})
        # his voice: stopped only if it went out in the last two minutes
        P.spoke_at = self.mod.now_ms() - 30_000
        self.house({'switches': {'mind': 'paused'}})
        self.assertEqual([c['args'] for c in self.calls('termux-media-player')], [['stop']])
        self.house({'switches': {'mind': 'awake'}})
        P.spoke_at = self.mod.now_ms() - 180_000
        self.house({'switches': {'hands': 'off'}})
        self.assertEqual(len(self.calls('termux-media-player')), 1)
        # a change that turns nothing off does neither
        P.lit, P.spoke_at = True, self.mod.now_ms()
        self.house({'switches': {'eyes': 'off'}})
        self.assertEqual((len(self.calls('termux-torch')), len(self.calls('termux-media-player'))), (4, 1))

    def test_the_torch_timer_clears_the_flag(self):
        os.environ['TAYLOR_TORCH_S'] = '0.2'
        try:
            self.start()
            self.at(kit.local_ms(15, 0))
            P = self.A.phonehands
            self.house({'switches': {'hands': 'on'}, 'hands': {'phoneAllowed': {'torch': True}}})
            P.hand('torch', 'on')
            self.assertTrue(P.lit)
            t0 = time.time()
            while P.lit and time.time() - t0 < 3:
                time.sleep(0.05)
            self.assertFalse(P.lit)
        finally:
            os.environ.pop('TAYLOR_TORCH_S', None)


if __name__ == '__main__':
    unittest.main(verbosity=1)
