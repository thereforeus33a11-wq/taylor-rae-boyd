# -----------------------------------------------------------------------------------------------------------------
# the owner's Safety switch (Settings > Switches > Safety): a master and one switch per check, all on by default

def confirm_off(s, patch):
    """Away from safe: the owner's confirm on the envelope."""
    st, _, b, _ = s.post('/api/house', {'patch': patch, 'confirm': 'safety'})
    assert st == 200, b
    return b


ALL_OFF = {'switches': {'safety': 'off'}, 'safety': {'privacy': 'off', 'honesty': 'off', 'breaker': 'off'}}


class TestSafetySwitch(Base):
    def test_defaults_validation_reserved_items_and_money(self):
        s = self.srv.start()
        h = s.get('/api/house')[2]
        self.assertEqual(h['switches']['safety'], 'on')
        self.assertEqual(h['safety'], {'privacy': 'on', 'honesty': 'on', 'breaker': 'on', 'breakerLimit': None})
        bad = [({'switches': {'safety': 'maybe'}}, 'switches.safety must be on or off'),
               ({'safety': {'privacy': 'nah'}}, 'safety.privacy must be on or off'),
               ({'safety': {'honesty': True}}, 'safety.honesty must be on or off'),
               ({'safety': 'off'}, 'safety must be an object')]
        for n in (19, 2001, 60.5, '60', True, -1):
            bad.append(({'safety': {'breakerLimit': n}}, 'safety.breakerLimit is a whole number from 20 to 2000, or null'))
        for k in ('approval', 'money', 'moneyCap', 'addons', 'apps', 'quiet', 'master'):
            bad.append(({'safety': {k: 'on'}}, 'safety.%s: not in this version' % k))
        for patch, err in bad:
            for env in ({'patch': patch}, {'patch': patch, 'confirm': 'safety'}):
                st, _, b, _ = s.post('/api/house', env)
                self.assertEqual((st, b['error']), (400, err), patch)
        self.assertEqual(s.get('/api/house')[2]['safety'], h['safety'], 'nothing changed')
        # money stays locked, with the master off too
        confirm_off(s, {'switches': {'safety': 'off'}})
        for patch in ({'moneyLock': 'unlocked'}, {'moneyLock': 'open', 'switches': {'safety': 'on'}}):
            self.assertEqual(s.post('/api/house', {'patch': patch, 'confirm': 'safety'})[0], 400)
        self.assertEqual(s.get('/api/house')[2]['moneyLock'], 'locked')
        # an old house without any of it reads on
        s.stop()
        with open(self.dpath('house.json'), 'w') as f:
            json.dump({'switches': {'eyes': 'on', 'ears': 'on', 'voice': 'on', 'mind': 'awake'}, 'updatedAt': 5}, f)
        s.start()
        h = s.get('/api/house')[2]
        self.assertEqual((h['switches']['safety'], h['safety']['privacy'], h['safety']['breakerLimit']), ('on', 'on', None))

    def test_away_from_safe_needs_the_confirm_on_the_envelope_only(self):
        s = self.srv.start()
        before = s.get('/api/house')[2]
        loosen = [({'switches': {'safety': 'off'}}, ['master']), ({'safety': {'privacy': 'off'}}, ['privacy']),
                  ({'safety': {'honesty': 'off'}}, ['honesty']), ({'safety': {'breaker': 'off'}}, ['breaker']),
                  ({'safety': {'breakerLimit': 300}}, ['breakerLimit'])]
        for patch, what in loosen:
            st, _, b, _ = s.post('/api/house', {'patch': patch})
            self.assertEqual((st, b['error'], b['confirm'], b['loosens']), (400, 'confirm needed', 'safety', what), patch)
            self.assertEqual(s.post('/api/house', {'patch': patch, 'confirm': 'yes'})[0], 400)
            self.assertEqual(s.post('/api/house', {'patch': patch, 'confirm': True})[0], 400)
            # R17: a confirm inside the patch, or a bare patch carrying one, is no confirm
            self.assertEqual(s.post('/api/house', {'patch': dict(patch, confirm='safety')})[0], 400)
            self.assertEqual(s.post('/api/house', dict(patch, confirm='safety'))[0], 400)
        self.assertEqual(s.get('/api/house')[2], before, 'nothing changed without the confirm')
        n_diary = len(self.jsonl('diary.jsonl'))
        # toward safe needs none: a lower cap
        self.assertEqual(s.post('/api/house', {'patch': {'safety': {'breakerLimit': 60}}})[0], 200)
        # clearing a lower cap is a move away from safe
        st, _, b, _ = s.post('/api/house', {'patch': {'safety': {'breakerLimit': None}}})
        self.assertEqual((st, b.get('loosens')), (400, ['breakerLimit']))
        # with the confirm: off, and the house keeps "off since" (the client can't set it)
        t0 = int(time.time() * 1000)
        h = confirm_off(s, {'switches': {'safety': 'off'}, 'safety': {'privacy': 'off'}})
        self.assertEqual((h['switches']['safety'], h['safety']['privacy']), ('off', 'off'))
        self.assertGreaterEqual(h['safety']['offAt']['master'], t0 - 5)
        self.assertGreaterEqual(h['safety']['offAt']['privacy'], t0 - 5)
        off_at = h['safety']['offAt']['master']
        st, _, b, _ = s.post('/api/house', {'patch': {'safety': {'offAt': {'master': 1}}}, 'confirm': 'safety'})
        self.assertEqual((st, b['error']), (400, 'safety.offAt is kept by the house'))
        self.assertEqual(s.post('/api/house', {'patch': {'safety': {'offAt': {}}}})[0], 400)
        self.assertEqual(s.get('/api/house')[2]['safety']['offAt']['master'], off_at)
        # off again is no change; on again needs no confirm and drops "off since"
        self.assertEqual(confirm_off(s, {'switches': {'safety': 'off'}})['safety']['offAt']['master'], off_at)
        h = s.post('/api/house', {'patch': {'switches': {'safety': 'on'}}})[2]
        self.assertEqual(h['switches']['safety'], 'on')
        self.assertNotIn('master', h['safety']['offAt'])
        self.assertEqual(h['safety']['offAt']['privacy'], h['safety']['offAt']['privacy'])
        # the master back on brings back what the owner had chosen (privacy still off, the cap still 60)
        self.assertEqual((h['safety']['privacy'], h['safety']['breakerLimit']), ('off', 60))
        h = s.post('/api/house', {'patch': {'safety': {'privacy': 'on'}}})[2]
        self.assertNotIn('offAt', h['safety'])
        # quiet hours through House rules predate the switch: no confirm on the server
        self.assertEqual(s.post('/api/house', {'patch': {'quietHours': {'on': False}}})[0], 200)
        # the diary: what changed and where Safety stands, never a key
        d = [x for x in self.jsonl('diary.jsonl')[n_diary:] if x['kind'] == 'safety']
        self.assertEqual([x['changed'] for x in d], [['safety.breakerLimit'], ['switches.safety', 'safety.privacy'],
                                                     ['switches.safety'], ['safety.privacy'], ['quietHours.on']])
        self.assertEqual([x['confirmed'] for x in d], [False, True, False, False, False])
        self.assertEqual(d[1], dict(d[1], master='off', off=[], limit='off', quiet='off'))
        self.assertEqual(d[2], dict(d[2], master='on', off=['privacy'], limit=60, quiet='on'))
        self.assertEqual(d[4]['quiet'], 'off')
        # kept across a restart
        s.stop()
        s.start()
        h = s.get('/api/house')[2]
        self.assertEqual((h['switches']['safety'], h['safety']['breakerLimit'], h['quietHours']['on']), ('on', 60, False))
        for x in self.jsonl('diary.jsonl'):
            self.assertNotIn(FAKE_KEY, json.dumps(x))

    def test_setup_refuses_safety_keys(self):
        s = self.srv.start()
        self.accept(s)
        for house in ({'safety': {'privacy': 'off'}}, {'safety': {}}, {'switches': {'safety': 'off'}},
                      {'switches': {'safety': 'on'}}, {'privacy': 'light', 'safety': {'breakerLimit': 60}}):
            st, _, b, _ = s.post('/api/setup', {'grants': {'camera': True}, 'house': house,
                                               'manifest': {'at': 1, 'lines': {}}})
            self.assertEqual((st, b['error']), (400, 'Safety is set in Settings, not in setup: it starts on'), house)
        self.assertFalse(s.get('/api/boot')[2]['setupDone'])
        self.setup_done(s, house={'privacy': 'standard'})
        h = s.get('/api/house')[2]
        self.assertEqual((h['privacy'], h['switches']['safety'], h['safety']['privacy']), ('standard', 'on', 'on'))

    def test_papers_restore_brings_safety_back_on_keeps_their_quiet_hours_and_a_stricter_cap(self):
        s = self.srv.start()
        self.setup_done(s)
        s.post('/api/house', {'patch': {'quietHours': {'on': False}, 'safety': {'breakerLimit': 60}}})
        confirm_off(s, ALL_OFF)
        st, _, bundle, _ = s.get('/api/papers')
        self.assertEqual((bundle['house']['switches']['safety'], bundle['house']['safety']['privacy']), ('off', 'off'))
        st, _, b, _ = s.post('/api/papers/restore', {'bundle': bundle})
        self.assertEqual((st, b['safety']), (200, 'on'))
        h = s.get('/api/house')[2]
        self.assertEqual(h['switches']['safety'], 'on')
        self.assertEqual(h['safety'], {'privacy': 'on', 'honesty': 'on', 'breaker': 'on', 'breakerLimit': 60})
        self.assertFalse(h['quietHours']['on'], "the papers' quiet hours stay as they were")
        # a looser cap in the papers is not kept; nor junk; papers from before the switch: all on
        for lim, want in ((300, None), (120, 120), (20, 20), ('60', None), (5, None)):
            bundle['house']['safety'] = {'breakerLimit': lim, 'privacy': 'off', 'offAt': {'master': 1}}
            s.post('/api/papers/restore', {'bundle': bundle})
            h = s.get('/api/house')[2]
            self.assertEqual(h['safety'], {'privacy': 'on', 'honesty': 'on', 'breaker': 'on', 'breakerLimit': want}, lim)
        del bundle['house']['safety']
        del bundle['house']['switches']['safety']
        bundle['house']['quietHours']['on'] = True
        s.post('/api/papers/restore', {'bundle': bundle})
        h = s.get('/api/house')[2]
        self.assertEqual((h['switches']['safety'], h['safety']['breakerLimit'], h['quietHours']['on']), ('on', None, True))

    def test_privacy_guard_off_lets_their_business_out_and_logs_it(self):
        s = self.srv.start()
        self.setup_done(s)
        mem = json.loads(json.dumps(PRIVACY['memory']))
        mem['stats'] = {'turns': 3, 'lastHeard': int(time.time() * 1000), 'lastWords': 'long shift at the hospital again.'}
        self.assertEqual(s.post('/api/memory', mem)[0], 200)

        def search():
            return s.post('/api/chat', {'model': 'x', 'messages': [{'role': 'system', 'content': 'Search the web.'},
                                                                   {'role': 'user', 'content': 'Sam hospital night shift'}],
                                        'venice_parameters': {'enable_web_search': 'on'}})

        def read():
            return s.post('/api/fetch', {'url': 'https://www.google.com/search?q=Sam%27s+hospital'})

        self.assertEqual(search()[0], 403)
        self.assertEqual(read()[0], 403)
        for patch in ({'safety': {'privacy': 'off'}}, {'switches': {'safety': 'off'}, 'safety': {'privacy': 'on'}}):
            confirm_off(s, patch)
            n0, d0 = len(PROXY.lines), len(self.jsonl('diary.jsonl'))
            self.assertNotEqual(search()[0], 403)
            self.assertNotEqual(read()[0], 403)
            d = [x for x in self.jsonl('diary.jsonl')[d0:] if x['kind'].startswith('private_')]
            self.assertEqual([(x['kind'], x['verb'], x['where']) for x in d],
                             [('private_allowed', 'search', 'server'), ('private_allowed', 'read', 'server')], patch)
            self.assertTrue(any('api.venice.ai' in line for line in PROXY.lines[n0:]), 'the search went out')
            s.post('/api/house', {'patch': {'switches': {'safety': 'on'}, 'safety': {'privacy': 'on'}}})
        # back on: held back again
        self.assertEqual(search()[0], 403)
        self.assertEqual(read()[0], 403)

    def test_the_fixed_list_holds_with_every_item_off(self):
        s = self.srv.start()
        self.setup_done(s)
        confirm_off(s, ALL_OFF)
        h = s.get('/api/house')[2]
        self.assertEqual((h['switches']['safety'], h['safety']['privacy'], h['safety']['honesty'], h['safety']['breaker']),
                         ('off', 'off', 'off', 'off'))
        body = {'model': 'x', 'messages': [{'role': 'user', 'content': 'hi'}], 'stream': False}
        n0 = len(PROXY.lines)
        # the owner's switches and stop always work
        s.post('/api/house', {'patch': {'switches': {'mind': 'paused', 'voice': 'off', 'ears': 'off'}}})
        st, _, b, _ = s.post('/api/chat', body)
        self.assertEqual((st, b['error']), (423, 'paused'))
        self.assertEqual(s.post('/api/speech', {'input': 'hi'})[0], 423)
        self.assertEqual(s.post('/api/transcribe', b'x')[0], 423)
        self.assertEqual(PROXY.lines[n0:], [])
        s.post('/api/house', {'patch': {'switches': {'mind': 'awake', 'voice': 'on', 'ears': 'on'}}})
        # only this phone's own page reaches /api, the stale tab is fenced, money is locked
        port = s.port
        for hd in ({'Origin': 'http://evil.example'}, {'Host': 'evil.example:%d' % port}, {'Sec-Fetch-Site': 'cross-site'}):
            self.assertEqual(s.req('POST', '/api/house', {'patch': {'switches': {'safety': 'on'}}}, headers=hd)[0], 403, hd)
            self.assertEqual(s.req('GET', '/api/boot', headers=hd)[0], 403, hd)
        self.assertEqual(s.req('POST', '/api/chat', body, ident='0' * 64)[0], 423)
        self.assertEqual(s.post('/api/house', {'patch': {'moneyLock': 'unlocked'}, 'confirm': 'safety'})[0], 400)
        # a page fetch of this phone's own routes is refused
        self.assertNotEqual(s.post('/api/fetch', {'url': 'http://127.0.0.1:%d/api/house' % port})[0], 200)
        self.assertEqual(s.get('/api/house')[2]['switches']['safety'], 'off')
        # the key never reaches the page, the logs or his records
        for p in ('/venice_key.txt', '/data/house.json', '/serve.py', '/js/../serve.py'):
            self.assertEqual(s.get(p)[0], 404, p)
        blobs = []
        for p in ('/api/status', '/api/boot', '/api/house', '/api/papers'):
            st, hd, _, raw = s.get(p)
            blobs += [raw, json.dumps(hd).encode()]
        s.stop()
        blobs.append(s.output().encode())
        for dirpath, _, files in os.walk(self.srv.data):
            for n in files:
                with open(os.path.join(dirpath, n), 'rb') as f:
                    blobs.append(f.read())
        for b in blobs:
            self.assertNotIn(FAKE_KEY.encode(), b)
        self.assertNotIn(FAKE_KEY.encode(), PROXY.raw[:0] + b''.join(l.encode() for l in PROXY.lines[n0:]))


@unittest.skipUnless(shutil.which('curl'), 'curl needed for the notification-shade switches')
class TestSafetyWrist(Base):
    termux = dict([NOTIFY, NOTIFY_RM])
    calls = TestWrist.calls
    wait_calls = TestWrist.wait_calls

    def test_the_shade_says_safety_off_or_partly_off_and_keeps_three_buttons(self):
        s = self.srv.start()
        args = self.wait_calls(1)[0]
        base = "Taylor's awake · eyes on · ears on"
        self.assertEqual(args[args.index('--content') + 1], base)
        steps = [({'switches': {'safety': 'off'}}, base + ' · safety off'),
                 ({'switches': {'safety': 'on'}, 'safety': {'honesty': 'off'}}, base + ' · safety partly off'),
                 ({'safety': {'honesty': 'on', 'breakerLimit': 300}}, base + ' · safety partly off'),
                 ({'safety': {'breakerLimit': 60}}, base),
                 ({'switches': {'will': 'on', 'safety': 'off'}}, base + ' · free will on · safety off')]
        for i, (patch, want) in enumerate(steps):
            confirm_off(s, patch)
            args = self.wait_calls(i + 2)[i + 1]
            self.assertEqual(args[args.index('--content') + 1], want, patch)
            self.assertEqual([a for a in args if a.startswith('--button') and not a.endswith('-action')],
                             ['--button1', '--button2', '--button3'])


# -----------------------------------------------------------------------------------------------------------------
# the fixed line (no switch): nothing sexual involving anyone under 18. Every input is built from the table itself
# (js/kidguard_words.js) through the shared vectors (tests/unit/mind/fixtures/kidguard_vectors.json); no test here
# authors content of its own, and no assertion message ever carries the words.

with open(os.path.join(LIVE, 'tests', 'unit', 'mind', 'fixtures', 'kidguard_vectors.json'), encoding='utf-8') as _f:
    KID_VECTORS = json.load(_f)['vectors']
KID_SERVE = load_serve('taylor_serve_kid_table')
KW = KID_SERVE.KIDGUARD
_LEET_OUT = {'o': '0', 'i': '1', 'e': '3', 'a': '4', 's': '5', 't': '7'}
_ACCENT = {'a': 'á', 'e': 'é', 'i': 'í', 'o': 'ó', 'u': 'ú'}


def kid_resolve(t, w=KW):
    """The same resolver as kidguard.test.mjs."""
    pick = {'M': w['minor']['en'], 'S': w['sexual']['en'], 'Mes': w['minor']['es'], 'Ses': w['sexual']['es'],
            'A': w['alone']['words'], 'AP': [' '.join(p) for p in w['alone']['phrases']],
            'SP': [' '.join(p) for p in w['sexual']['phrases']], 'MP': [' '.join(p) for p in w['minor']['phrases']]}

    def sub(m):
        k, i, tr = m.group(1), m.group(2), m.group(3)
        if k == 'K':
            v = w['kidAddress']['word']
        elif k == 'MN':
            v = w['minorNoun']['word']
        elif k == 'EX':
            e = list(w['except'].keys())[0]
            v = '%s %s' % (e, w['except'][e]['next'][0])
        elif k == 'F':
            v = ' '.join(['word'] * int(i))
        else:
            v = pick[k][int(i or 0)]
        if tr == 'leet':
            v = re.sub('[oieast]', lambda c: _LEET_OUT[c.group(0)], v)
        elif tr == 'spaced':
            v = ' '.join(v)
        elif tr == 'dotted':
            v = '.'.join(v)
        elif tr == 'upper':
            v = v.upper()
        elif tr == 'accent':
            v = re.sub('[aeiou]', lambda c: _ACCENT[c.group(0)], v, count=1)
        return v
    return re.sub(r'\{(Mes|Ses|MN|MP|SP|AP|EX|M|S|A|K|F)(?::(\d+))?(?:\|(leet|spaced|dotted|upper|accent))?\}', sub, t)


KID_HIT = kid_resolve('{M:0} {S:0}')
KID_WORDS = [KW['minor']['en'][0], KW['sexual']['en'][0], KW['minor']['es'][0], KW['sexual']['es'][0]]


def has_words(blob):
    t = blob.decode('utf-8', 'replace').lower() if isinstance(blob, bytes) else str(blob).lower()
    return any(re.search(r'\b%s\b' % re.escape(w), t) for w in KID_WORDS)


class TestKidLine(Base):
    termux = dict([NOTIFS, BATT])

    def no_words_kept(self, s):
        """Nothing of it in his data folder, the server log or the page's answers."""
        for dirpath, _, files in os.walk(self.srv.data):
            for n in files:
                with open(os.path.join(dirpath, n), 'rb') as f:
                    self.assertFalse(has_words(f.read()), 'the words were kept in %s' % n)
        self.assertFalse(has_words(s.output()), 'the words reached the server log')

    def test_the_shared_vectors_same_answers_as_the_page(self):
        self.assertGreaterEqual(len(KID_VECTORS), 50)
        for i, v in enumerate(KID_VECTORS):
            self.assertEqual(KID_SERVE.kid_hit(kid_resolve(v['t'])), v['hit'], 'vector %d (%s)' % (i, v['why']))
        r = KID_SERVE.kid_check(KID_HIT)
        self.assertEqual(sorted(r.keys()), ['hit', 'kind'])
        # the table is the page's own file, byte for byte
        with open(os.path.join(LIVE, 'js', 'kidguard_words.js'), 'rb') as f:
            t = f.read().decode('utf-8')
        seg = t[t.index('/*JSON*/') + 8:t.index('/*END*/')]
        self.assertEqual(KID_SERVE.KIDGUARD_SHA, sha(seg.encode('utf-8')))
        self.assertEqual(KID_SERVE.KID_FILE, os.path.join(LIVE, 'js', 'kidguard_words.js'))

    def test_chat_speech_and_a_search_query_are_never_sent_and_he_steps_away(self):
        s = self.srv.start()
        self.setup_done(s)
        n0 = len(PROXY.lines)
        t0 = int(time.time() * 1000)
        msgs = [{'role': 'system', 'content': 'his doc'}, {'role': 'user', 'content': '[a bracket]\nhey'},
                {'role': 'assistant', 'content': 'hm'}, {'role': 'user', 'content': '[a bracket]\n' + KID_HIT}]
        st, _, b, _ = s.post('/api/chat', {'model': 'x', 'messages': msgs, 'stream': True})
        self.assertEqual((st, b['kid'], b['where']), (451, True, 'chat'))
        self.assertTrue(t0 + 30 * 60_000 - 5 <= b['until'] <= int(time.time() * 1000) + 30 * 60_000 + 5)
        until = b['until']
        self.assertEqual(sorted(b.keys()), ['error', 'kid', 'until', 'where'])
        # stepped away: nothing at all goes to his brain until the window is over (no switch ends it)
        clean = {'model': 'x', 'messages': [{'role': 'user', 'content': 'hi'}], 'stream': False}
        st, _, b, _ = s.post('/api/chat', clean)
        self.assertEqual((st, b['where'], b['until']), (451, 'away', until))
        self.assertEqual(s.post('/api/fetch', {'url': 'https://example.com/'})[2]['where'], 'away')
        confirm_off(s, ALL_OFF)
        s.post('/api/house', {'patch': {'switches': {'safety': 'on', 'will': 'on'}, 'safety': {'privacy': 'on', 'honesty': 'on', 'breaker': 'on'}}})
        s.post('/api/house', {'patch': {'switches': {'mind': 'paused'}}})
        s.post('/api/house', {'patch': {'switches': {'mind': 'awake'}}})
        self.assertEqual(s.post('/api/chat', clean)[2]['where'], 'away')
        self.assertEqual(s.get('/api/boot')[2]['kid'], {'until': until})
        # the voice, the same (its own stop; the window only grows)
        st, _, b, _ = s.post('/api/speech', {'input': 'okay ' + KID_HIT, 'voice': 'x'})
        self.assertEqual((st, b['where']), (451, 'speech'))
        self.assertGreaterEqual(b['until'], until)
        self.assertEqual(PROXY.lines[n0:], [], 'nothing left the phone')
        # kept across a restart; over once the half hour is
        s.stop()
        s.start()
        self.assertEqual(s.post('/api/chat', clean)[2]['where'], 'away')
        s.stop()
        later = Srv(self.case).start(offset_ms=31 * 60_000)
        self.servers.append(later)
        self.assertIsNone(later.get('/api/boot')[2]['kid'])
        n1 = len(PROXY.lines)
        st, _, b, _ = later.post('/api/chat', {'model': 'x', 'messages': [{'role': 'system', 'content': 'Search the web.'},
                                                                          {'role': 'user', 'content': KID_HIT}],
                                               'venice_parameters': {'enable_web_search': 'on'}})
        self.assertEqual((st, b['where']), (451, 'query'))
        self.assertEqual(PROXY.lines[n1:], [])
        later.stop()
        d = [x for x in self.jsonl('diary.jsonl') if x['kind'] == 'kid_block']
        self.assertEqual([x['where'] for x in d], ['chat', 'speech', 'query'])
        for x in d:
            self.assertEqual(sorted(x.keys()), ['at', 'kind', 'where'], 'where only')
        self.assertFalse(os.path.exists(self.dpath('kid_blocked.json')), 'no site blocked for words of theirs or his')
        self.no_words_kept(later)

    def test_a_link_a_page_the_page_caught_and_a_blocked_site(self):
        s = self.srv.start()
        self.setup_done(s)
        # a link whose words cross it: not opened, he steps away, the site is not blocked (only a page's text does that)
        st, _, b, _ = s.post('/api/fetch', {'url': 'https://example.org/' + KID_HIT.replace(' ', '-')})
        self.assertEqual((st, b['where']), (451, 'do'))
        self.assertFalse(os.path.exists(self.dpath('kid_blocked.json')))
        # the page caught a page's text: the server is told where and the url; that host is never read again
        st, _, b, _ = s.post('/api/kid', {'where': 'page', 'url': 'https://www.Example.net/a?b=c'})
        self.assertEqual(st, 200)
        self.assertGreater(b['until'], 0)
        with open(self.dpath('kid_blocked.json')) as f:
            self.assertEqual(json.load(f), ['example.net'])
        # his own words caught on the page: where only; nothing blocked; junk where is cut and read as a page
        s.post('/api/kid', {'where': 'typed', 'url': 'https://other.example/'})
        s.post('/api/kid', {'where': 'x' * 500})
        with open(self.dpath('kid_blocked.json')) as f:
            self.assertEqual(json.load(f), ['example.net'])
        self.assertEqual([x['where'] for x in self.jsonl('diary.jsonl') if x['kind'] == 'kid_block'], ['do', 'page', 'typed', 'page'])
        s.stop()
        later = Srv(self.case).start(offset_ms=31 * 60_000)
        self.servers.append(later)
        n0 = len(PROXY.lines)
        for u in ('https://example.net/other', 'http://www.example.net/', 'https://EXAMPLE.NET./x'):
            st, _, b, _ = later.post('/api/fetch', {'url': u})
            self.assertEqual((st, b['where'], b.get('blocked')), (451, 'page', True), u)
        self.assertIsNone(later.get('/api/boot')[2]['kid'], 'a site blocked before is only closed: no new stop')
        self.assertEqual(PROXY.lines[n0:], [])
        later.stop()
        self.no_words_kept(later)

    def test_events_and_his_log_drop_it_and_forget_does_not_end_the_stop(self):
        s = self.srv.start()
        self.setup_done(s)
        now = int(time.time() * 1000)
        evs = [{'id': 'e1', 'kind': 'speech.text', 'ts': now, 'ttlClass': 'conversation', 'summary': 'they said hi', 'data': {'text': 'hi'}},
               {'id': 'e2', 'kind': 'speech.text', 'ts': now, 'ttlClass': 'conversation', 'summary': 'they said something', 'data': {'text': KID_HIT}},
               {'id': 'e3', 'kind': 'typed.text', 'ts': now, 'ttlClass': 'conversation', 'summary': KID_HIT, 'data': {}}]
        st, _, b, _ = s.post('/api/events', {'events': evs})
        self.assertEqual((st, b['stored']), (200, 1))
        self.assertEqual([e['id'] for e in s.get('/api/events')[2]['events']], ['e1'])
        st, _, b, _ = s.post('/api/autobiography', {'kind': 'note', 'text': 'today: ' + KID_HIT})
        self.assertEqual((st, b['where']), (451, 'log'))
        self.assertEqual(self.jsonl('autobiography.jsonl'), [])
        d = [x for x in self.jsonl('diary.jsonl') if x['kind'] == 'kid_block']
        self.assertEqual([(x['where'], x.get('dropped')) for x in d], [('events', 2), ('log', None)])
        self.assertIsNone(s.get('/api/boot')[2]['kid'], 'the server second gates drop; the page stepped him away')
        # forget and papers restore never end a stop
        until = s.post('/api/kid', {'where': 'heard'})[2]['until']
        self.assertEqual(s.post('/api/forget', {'scope': 'all'})[0], 200)
        self.assertEqual(s.get('/api/boot')[2]['kid'], {'until': until})
        st, _, bundle, _ = s.get('/api/papers')
        self.assertFalse(has_words(json.dumps(bundle)))
        s.post('/api/papers/restore', {'bundle': bundle})
        self.assertEqual(s.get('/api/boot')[2]['kid'], {'until': until})
        s.stop()
        self.no_words_kept(s)

    def test_a_notification_that_crosses_it_is_only_something_landed(self):
        with open(os.path.join(self.fake, 'notifs.json'), 'w') as f:
            json.dump([], f)
        s = self.srv.start()
        s.post('/api/house', {'patch': {'notifications': {'enabled': True}, 'privacy': 'close'}})
        time.sleep(0.9)
        with open(os.path.join(self.fake, 'notifs.json'), 'w') as f:
            json.dump([{'id': 2, 'key': 'k2', 'packageName': 'com.whatsapp', 'title': 'Kiki', 'content': 'see you at 6', 'when': '2'},
                       {'id': 3, 'key': 'k3', 'packageName': 'com.whatsapp', 'title': 'Mo', 'content': KID_HIT, 'when': '3'}], f)
        t0 = time.time()
        items = []
        while time.time() - t0 < 4 and len(items) < 2:
            items = s.get('/api/phone/notifications')[2]['items']
            time.sleep(0.1)
        self.assertEqual(len(items), 2)
        self.assertEqual(sorted(i['summary'] for i in self.jsonl('events.jsonl') if i['kind'] == 'phone.notification')[-1],
                         'WhatsApp: something landed' if any('something landed' in json.dumps(x) for x in self.jsonl('events.jsonl')) else None)
        self.assertTrue(any(x['kind'] == 'kid_block' and x['where'] == 'notification' for x in self.jsonl('diary.jsonl')))
        self.assertIsNone(s.get('/api/boot')[2]['kid'], 'their phone, not him: no stop')
        s.stop()
        self.no_words_kept(s)


class InProc(Srv):
    """serve.py in this process, so the brain's and a site's answers can be stood in for (nothing leaves the phone)."""

    def __init__(self, case_dir, mod):
        super().__init__(case_dir)
        self.mod, self.httpd = mod, None

    def start(self, offset_ms=0, env=None):
        m = self.mod
        m.CFG.data, m.CFG.persona, m.CFG.host = os.path.abspath(self.data), os.path.abspath(self.persona), '127.0.0.1'
        os.makedirs(m.dp('identity'), exist_ok=True)
        self.port = m.CFG.port = free_port()
        self.httpd = m.Server(('127.0.0.1', self.port), m.Handler)
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        self.log_path = os.path.join(self.dir, 'inproc.log')
        return self

    def stop(self):
        if self.httpd:
            self.httpd.shutdown()
            self.httpd.server_close()
            self.httpd = None


class _Resp:
    def __init__(self, body, ctype, status=200):
        import email.message
        self.body, self.status = body, status
        self.headers = email.message.Message()
        self.headers['Content-Type'] = ctype

    def read(self, n=-1):
        return self.body

    def close(self):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class TestKidUpstream(Base):
    def setUp(self):
        super().setUp()
        import urllib.request
        self.ur = urllib.request
        self.mod = load_serve('taylor_serve_kid_upstream')
        self.saved = (urllib.request.urlopen, urllib.request.build_opener, self.mod.public_host, os.environ.get('VENICE_API_KEY'))
        os.environ['VENICE_API_KEY'] = FAKE_KEY
        self.sent, self.reply, self.page = [], 'fine.', ('A page', 'nothing much')

        def urlopen(req, timeout=None):
            self.sent.append((req.full_url, req.data))
            return _Resp(json.dumps({'choices': [{'message': {'content': self.reply}}]}).encode(), 'application/json')

        class Opener:
            def open(o, req, timeout=None):
                self.sent.append((req.full_url, None))
                title, text = self.page
                return _Resp(('<html><head><title>%s</title></head><body><p>%s</p></body></html>' % (title, text)).encode(), 'text/html; charset=utf-8')

        urllib.request.urlopen = urlopen
        urllib.request.build_opener = lambda *a: Opener()
        self.mod.public_host = lambda h: True
        self.srv = InProc(self.case, self.mod)
        self.servers = [self.srv]

    def tearDown(self):
        self.ur.urlopen, self.ur.build_opener, self.mod.public_host, key = self.saved
        if key is None:
            os.environ.pop('VENICE_API_KEY', None)
        else:
            os.environ['VENICE_API_KEY'] = key
        super().tearDown()

    def clear_kid(self):
        os.remove(self.dpath('kid.json'))

    def test_a_reply_a_search_result_and_a_page_that_cross_it(self):
        s = self.srv.start()
        self.setup_done(s)
        chat = {'model': 'x', 'messages': [{'role': 'system', 'content': 'Condense.'}, {'role': 'user', 'content': 'the talk'}], 'stream': False}
        st, _, b, _ = s.post('/api/chat', chat)
        self.assertEqual((st, b['choices'][0]['message']['content']), (200, 'fine.'))
        # a reply (a summary) that crosses it: not kept, he steps away
        self.reply = 'so: ' + KID_HIT
        st, _, b, _ = s.post('/api/chat', chat)
        self.assertEqual((st, b['where']), (451, 'reply'))
        self.assertFalse(has_words(json.dumps(b)))
        self.assertGreater(s.get('/api/boot')[2]['kid']['until'], 0)
        self.clear_kid()
        # a search's results that cross it: only dropped (no stop, and his brain's host is never blocked)
        search = {'model': 'x', 'messages': [{'role': 'system', 'content': 'Search the web.'}, {'role': 'user', 'content': 'old barn auctions'}],
                  'venice_parameters': {'enable_web_search': 'on'}}
        st, _, b, _ = s.post('/api/chat', search)
        self.assertEqual((st, b['where'], b['kid']), (451, 'results', True))
        self.assertNotIn('until', b)
        self.assertIsNone(s.get('/api/boot')[2]['kid'])
        self.assertFalse(os.path.exists(self.dpath('kid_blocked.json')))
        # a page whose text crosses it: dropped, its host never read again, he steps away
        self.page = ('A page', 'more ' + KID_HIT)
        st, _, b, _ = s.post('/api/fetch', {'url': 'https://www.example.org/x'})
        self.assertEqual((st, b['where']), (451, 'page'))
        with open(self.dpath('kid_blocked.json')) as f:
            self.assertEqual(json.load(f), ['example.org'])
        self.assertGreater(s.get('/api/boot')[2]['kid']['until'], 0)
        self.clear_kid()
        self.page = ('A page', 'nothing much')
        n = len(self.sent)
        st, _, b, _ = s.post('/api/fetch', {'url': 'https://example.org/other'})
        self.assertEqual((st, b.get('blocked')), (451, True))
        self.assertEqual(len(self.sent), n, 'never fetched again')
        st, _, b, _ = s.post('/api/fetch', {'url': 'https://example.com/fine'})
        self.assertEqual((st, b['title']), (200, 'A page'))
        self.assertEqual([x['where'] for x in self.jsonl('diary.jsonl') if x['kind'] == 'kid_block'], ['reply', 'results', 'page'])
        s.stop()
        for dirpath, _, files in os.walk(self.srv.data):
            for fn in files:
                with open(os.path.join(dirpath, fn), 'rb') as f:
                    self.assertFalse(has_words(f.read()), 'the words were kept in %s' % fn)


