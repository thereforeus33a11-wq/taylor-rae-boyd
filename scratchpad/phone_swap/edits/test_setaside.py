

# --- D16: the earlier Taylor's era set aside when he is accepted (moved, never deleted) ----------------------------

with open(os.path.join(LIVE, 'tests', 'e2e', 'lib', 'her_era.json'), encoding='utf-8') as _f:
    HER_ERA = json.load(_f)
assert HER_ERA['herSha'] == HER_SHA
ERA_LOGS = ('autobiography.jsonl', 'project.jsonl', 'diary.jsonl', 'events.jsonl')


def tree(root):
    """{relative path: bytes} for every file under root."""
    out = {}
    for dirpath, _, filenames in os.walk(root):
        for n in filenames:
            p = os.path.join(dirpath, n)
            with open(p, 'rb') as f:
                out[os.path.relpath(p, root).replace(os.sep, '/')] = f.read()
    return out


class TestSetAside(Base):
    def setUp(self):
        super().setUp()
        for rel, text in HER_ERA['files'].items():
            p = self.dpath(*rel.split('/'))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, 'wb') as f:
                f.write(text.encode('utf-8'))

    def originals(self):
        names = ('self.json', 'memory.json') + ERA_LOGS + ('identity/%s.txt' % HER_SHA,)
        out = {}
        for n in names:
            with open(self.dpath(*n.split('/')), 'rb') as f:
                out[n] = f.read()
        return out

    def folders(self):
        root = self.dpath('set_aside')
        return sorted(os.listdir(root)) if os.path.isdir(root) else []

    def manifest(self, name):
        with open(self.dpath('set_aside', name, 'SET_ASIDE.json'), encoding='utf-8') as f:
            return json.load(f)

    def test_boot_flags_pending_set_aside(self):
        s = self.srv.start()
        b = s.get('/api/boot')[2]
        self.assertEqual(b['identity']['status'], 'mismatch')
        self.assertTrue(b['pendingSetAside'])
        self.assertIsNone(b['setAside'])
        self.assertIn(HER_SHA, [x['sha256'] for x in b['identity']['saved']])
        self.assertEqual(b['identity']['current']['sha256'], DOC_SHA)

    def test_accept_moves_her_records_and_keeps_owner_facts(self):
        s = self.srv.start()
        before = self.originals()
        b = self.accept()
        self.assertEqual(b['identity']['status'], 'ok')
        self.assertFalse(b['pendingSetAside'])
        names = self.folders()
        self.assertEqual(len(names), 1, names)
        self.assertRegex(names[0], r'^her-\d{8}-\d{6}-e03b7d94$')
        self.assertEqual(b['setAside']['folder'], 'data/set_aside/' + names[0])
        folder = self.dpath('set_aside', names[0])
        man = self.manifest(names[0])
        self.assertEqual((man['status'], man['era'], man['from'], man['to']), ('done', 'her', HER_SHA, DOC_SHA))
        # nothing deleted: every original is in the folder, byte for byte (the logs and identity moved, the two
        # record files copied), and none of her logs or identity copy is left where the app would load it
        for n, raw in before.items():
            with open(os.path.join(folder, *n.split('/')), 'rb') as f:
                self.assertEqual(f.read(), raw, n)
        for n in ERA_LOGS + ('identity/%s.txt' % HER_SHA,):
            self.assertFalse(os.path.exists(self.dpath(*n.split('/'))), n)
        moved = {m['name']: m for m in man['moved']}
        self.assertEqual(set(moved), set(ERA_LOGS) | {'identity/%s.txt' % HER_SHA})
        for n, m in moved.items():
            self.assertEqual((m['sha256'], m['bytes']), (sha(before[n]), len(before[n])), n)
        self.assertEqual({c['name']: c['sha256'] for c in man['copied']},
                         {'self.json': sha(before['self.json']), 'memory.json': sha(before['memory.json'])})
        self.assertTrue(os.path.isfile(os.path.join(folder, 'README.txt')))
        # what is about the owner stays; what was about her is held back in the folder's manifest
        with open(self.dpath('memory.json'), encoding='utf-8') as f:
            mem = json.load(f)
        self.assertEqual(mem['them']['name'], 'Sam')
        self.assertEqual(mem['them']['facts'], ['works nights at a hospital', 'her sister lives in Austin'])
        self.assertEqual(mem['people'], {'Mia': ['their sister']})
        self.assertEqual(man['heldBack'], {'facts': ['Taylor promised to fix their bike', "I'm saving for a seat"],
                                           'people': ['Taylor']})
        self.assertEqual((mem['history'], mem['summaries'], mem['gossip']), ([], [], []))
        self.assertEqual(mem['stats']['turns'], 0)
        self.assertEqual(man['kept'], {'name': True, 'facts': 2, 'people': 1})
        # self.json: the house's setup, manifest and rhythms stay; her own things start over
        me = s.get('/api/self')[2]
        her = json.loads(before['self.json'])
        for k in ('setup', 'manifest', 'rhythms'):
            self.assertEqual(me[k], her[k], k)
        self.assertIsNone(me['firstWords'])
        for k, empty in (('checklist', {}), ('prefs', {}), ('notes', []), ('bookmarks', []), ('ledger', []), ('archive', []),
                         ('featuresSeen', [])):
            self.assertEqual(me[k], empty, k)
        self.assertEqual(me['drift']['window'], [])
        self.assertEqual(len(me['setAside']), 1)
        self.assertEqual(me['setAside'][0]['from'], HER_SHA)
        self.assertEqual(me['identity']['sha256'], DOC_SHA)
        self.assertEqual(me['identity']['history'][-1]['replaces']['setAside'], 'data/set_aside/' + names[0])
        # nothing of hers is served to his page any more
        for path in ('/api/memory', '/api/self', '/api/autobiography?limit=50', '/api/project'):
            raw = s.get(path)[3]
            for marker in HER_ERA['markers']:
                self.assertNotIn(marker.encode(), raw, (path, marker))
        self.assertEqual([x['kind'] for x in self.jsonl('diary.jsonl')], ['identity', 'set-aside'])

    def test_halt_no_longer_offers_her_and_restore_refuses(self):
        s = self.srv.start()
        self.accept()
        b = s.get('/api/boot')[2]
        self.assertNotIn(HER_SHA, [x['sha256'] for x in b['identity']['saved']])
        st, _, r, _ = s.post('/api/identity/restore', {'sha256': HER_SHA})
        self.assertEqual(st, 409)
        self.assertIn('--put-back', r['error'])
        with open(self.ppath('Taylor_ID.txt'), 'rb') as f:
            self.assertEqual(f.read(), DOC)
        self.assertEqual(s.get('/api/boot')[2]['identity']['status'], 'ok')

    def test_set_aside_runs_once_and_his_to_his_does_not(self):
        s = self.srv.start()
        self.accept()
        first = self.folders()
        self.accept()
        self.assertEqual(self.folders(), first, 'accepting the same file again sets nothing aside')
        # the owner edits his doc and accepts the new one: an update of him, not a new era
        new = DOC + b'\n(a line the owner added)'
        with open(self.ppath('Taylor_ID.txt'), 'wb') as f:
            f.write(new)
        b = s.get('/api/boot')[2]
        self.assertEqual(b['identity']['status'], 'mismatch')
        self.assertFalse(b['pendingSetAside'])
        st, _, b, _ = s.post('/api/identity/accept', {'sha256': sha(new)})
        self.assertEqual(st, 200, b)
        self.assertEqual(self.folders(), first)
        self.assertEqual(len(s.get('/api/self')[2]['setAside']), 1)

    def test_fresh_install_no_set_aside(self):
        for rel in list(HER_ERA['files']):
            os.remove(self.dpath(*rel.split('/')))
        s = self.srv.start()
        b = self.accept()
        self.assertIsNone(b['setAside'])
        self.assertFalse(os.path.exists(self.dpath('set_aside')))
        self.assertNotIn('setAside', s.get('/api/self')[2])

    def test_forget_all_keeps_set_aside(self):
        s = self.srv.start()
        self.accept()
        name = self.folders()[0]
        snap = tree(self.dpath('set_aside'))
        self.assertGreater(len(snap), 7)
        st, _, _, _ = s.post('/api/forget', {'scope': 'all'})
        self.assertEqual(st, 200)
        self.assertEqual(tree(self.dpath('set_aside')), snap, 'an era set aside is never touched by forget')
        me = s.get('/api/self')[2]
        self.assertEqual([x['folder'] for x in me['setAside']], ['data/set_aside/' + name])
        self.assertEqual(s.get('/api/boot')[2]['setAside']['folder'], 'data/set_aside/' + name)

    def test_papers_of_her_refused_even_with_persona_missing(self):
        s = self.srv.start()
        os.remove(self.ppath('Taylor_ID.txt'))
        text = HER_ERA['files']['identity/%s.txt' % HER_SHA]
        her_doc = None
        p = os.path.join(LIVE2, 'Taylor_ID.txt')
        if os.path.isfile(p):
            with open(p, 'rb') as f:
                raw = f.read()
            if sha(raw) == HER_SHA:
                her_doc = raw.decode('utf-8')
        bundle = {'kind': 'taylor-papers', 'version': 1,
                  'identity': {'sha256': HER_SHA, 'text': her_doc or text, 'history': []},
                  'self': {'notes': [{'at': 1, 'line': 'hers'}]}, 'memory': json.loads(HER_ERA['files']['memory.json']),
                  'autobiography': [], 'house': {}}
        st, _, b, _ = s.post('/api/papers/restore', {'bundle': bundle})
        self.assertEqual(st, 409, b)
        self.assertIn("earlier Taylor's papers", b['error'])
        self.assertFalse(os.path.exists(self.ppath('Taylor_ID.txt')), 'no identity text written from her papers')
        self.assertTrue(os.path.isfile(self.dpath('autobiography.jsonl')), 'nothing touched')
        # and once he is on record, the same papers are still refused
        with open(self.ppath('Taylor_ID.txt'), 'wb') as f:
            f.write(DOC)
        self.accept()
        self.assertEqual(s.post('/api/papers/restore', {'bundle': bundle})[0], 409)
        self.assertEqual(s.get('/api/self')[2]['notes'], [])

    def test_stale_fence(self):
        s = self.srv.start()
        self.accept()
        with open(self.dpath('memory.json'), 'rb') as f:
            mem0 = f.read()
        body = {'version': 2, 'created': 1, 'life': None, 'them': {'name': 'X', 'facts': []}, 'people': {}, 'gossip': [],
                'history': [], 'summaries': [], 'stats': {'turns': 1}}
        st, _, b, _ = s.post('/api/memory', body, ident=False)
        self.assertEqual(st, 409)
        self.assertTrue(b['stale'])
        st, _, b, _ = s.post('/api/memory', body, ident=HER_SHA)
        self.assertEqual(st, 409)
        with open(self.dpath('memory.json'), 'rb') as f:
            self.assertEqual(f.read(), mem0, 'a stale page wrote nothing')
        for path in ('/api/self', '/api/autobiography', '/api/diary'):
            self.assertEqual(s.post(path, {'patch': {}} if path == '/api/self' else {'text': 'x'}, ident=False)[0], 409, path)
        self.assertEqual(s.post('/api/memory', body, ident=DOC_SHA)[0], 200)
        n0 = len(PROXY.lines)
        st, _, b, _ = s.post('/api/chat', {'messages': [{'role': 'user', 'content': 'hi'}]}, ident=False)
        self.assertEqual(st, 423)
        self.assertTrue(b['stale'])
        self.assertEqual(len(PROXY.lines), n0, 'no outbound call from a stale page')
        # the unfenced routes a fresh page needs (boot, the halt sheet's accept) still work
        self.assertEqual(s.get('/api/boot')[0], 200)

    def test_put_back_round_trip(self):
        s = self.srv.start()
        before = self.originals()
        self.accept()
        her_name = self.folders()[0]
        s.stop()
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', TAYLOR_TEST_NOW_OFFSET_MS='2000')
        for k in ('HTTPS_PROXY', 'https_proxy'):
            env[k] = 'http://127.0.0.1:%d' % PROXY.port
        r = subprocess.run([sys.executable, '-B', os.path.join(LIVE, 'serve.py'), '--data', self.srv.data,
                            '--persona', self.srv.persona, '--put-back', self.dpath('set_aside', her_name)],
                           capture_output=True, env=env, cwd=self.case, timeout=30)
        out = r.stdout.decode('utf-8', 'replace')
        self.assertEqual(r.returncode, 0, out + r.stderr.decode('utf-8', 'replace'))
        self.assertIn('Put back', out)
        for n in ERA_LOGS + ('identity/%s.txt' % HER_SHA,):
            with open(self.dpath(*n.split('/')), 'rb') as f:
                self.assertEqual(f.read(), before[n], n)
        with open(self.dpath('memory.json'), 'rb') as f:
            self.assertEqual(f.read(), before['memory.json'])
        with open(self.ppath('Taylor_ID.txt'), 'rb') as f:
            self.assertEqual(f.read(), before['identity/%s.txt' % HER_SHA], 'her saved identity bytes are the persona again')
        arch = [n for n in os.listdir(self.ppath('archive')) if n.startswith('Taylor_ID.replaced-' + DOC_SHA[:8])]
        self.assertEqual(len(arch), 1)
        with open(self.ppath('archive', arch[0]), 'rb') as f:
            self.assertEqual(f.read(), DOC, 'his file moved to persona/archive, not deleted')
        names = self.folders()
        him = [n for n in names if n.startswith('him-')]
        self.assertEqual(len(him), 1, names)
        self.assertEqual(self.manifest(her_name)['status'], 'put back')
        with open(self.dpath('self.json'), encoding='utf-8') as f:
            me = json.load(f)
        self.assertEqual(me['identity']['sha256'], HER_SHA)
        self.assertEqual(me['notes'], json.loads(before['self.json'])['notes'])
        # he is installed again: her era goes aside once more, and the owner's facts are the same
        with open(self.ppath('Taylor_ID.txt'), 'wb') as f:
            f.write(DOC)
        again = Srv(self.case, data=self.srv.data)
        self.servers.append(again)
        again.start()
        b = again.get('/api/boot')[2]
        self.assertTrue(b['pendingSetAside'])
        self.accept(again)
        her2 = [n for n in self.folders() if n.startswith('her-') and n != her_name]
        self.assertEqual(len(her2), 1, self.folders())
        with open(self.dpath('memory.json'), encoding='utf-8') as f:
            self.assertEqual(json.load(f)['them']['facts'], ['works nights at a hospital', 'her sister lives in Austin'])

    def test_partial_set_aside_resumes(self):
        name = 'her-20261201-000000-e03b7d94'
        folder = self.dpath('set_aside', name)
        os.makedirs(folder)
        before = self.originals()
        for fn in ('self.json', 'memory.json'):
            shutil.copyfile(self.dpath(fn), os.path.join(folder, fn))
        os.replace(self.dpath('autobiography.jsonl'), os.path.join(folder, 'autobiography.jsonl'))
        with open(os.path.join(folder, 'SET_ASIDE.json'), 'w', encoding='utf-8') as f:
            json.dump({'kind': 'taylor-set-aside', 'version': 1, 'status': 'in-progress', 'era': 'her',
                       'at': '2026-12-01T00:00:00.000Z', 'from': HER_SHA, 'to': DOC_SHA, 'copied': [], 'moved': [],
                       'kept': {}, 'heldBack': {'facts': [], 'people': []}}, f)
        self.srv.start()
        self.accept()
        self.assertEqual(self.folders(), [name], 'resumed into the same folder')
        man = self.manifest(name)
        self.assertEqual(man['status'], 'done')
        self.assertEqual(sorted(m['name'] for m in man['moved']), sorted(ERA_LOGS + ('identity/%s.txt' % HER_SHA,)))
        self.assertEqual(sorted(c['name'] for c in man['copied']), ['memory.json', 'self.json'])
        for n, raw in before.items():
            with open(os.path.join(folder, *n.split('/')), 'rb') as f:
                self.assertEqual(f.read(), raw, n)
        self.assertEqual([n for n in os.listdir(folder) if re.search(r'\.\d+$', n)], [], 'no duplicates')

    def test_project_post_retired(self):
        s = self.srv.start()
        self.accept()
        self.assertEqual(s.post('/api/project', {'kind': 'note', 'text': 'x'})[0], 410)
