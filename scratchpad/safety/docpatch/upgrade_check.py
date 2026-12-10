# The owner's phone after the doc swap: recorded fd940e10, the file on disk 93b377a2. Boot shows a mismatch with no
# set-aside pending; Accept records a house-installed upgrade and moves nothing; the old file stays restorable.
import json, os, shutil, subprocess, sys, time, socket, urllib.request
LIVE, OLD, NEW, WORK = sys.argv[1:5]
OLD_SHA = 'fd940e105f91abf0830a6cf5a22a563966ed5f01ad8283f67b1a913bc326d9c1'
NEW_SHA = '93b377a2a7412730f059ffe30ec0a1c3406e96a7bab7520e8ff3635038dd2486'
HER = 'e03b7d94dbb44bb8cd8855ea05c020f8e34badb6920f3f8619a42fb4d18b8114'
def port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p
def call(base, path, body=None):
    req = urllib.request.Request(base + path, data=None if body is None else json.dumps(body).encode(), method='GET' if body is None else 'POST',
                                 headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=10) as r: return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e: return e.code, json.loads(e.read() or b'{}')
ok = True
for name, hist, aside in [('after_her_swap', [{'at': '2026-12-08T10:00:00Z', 'sha256': HER, 'how': 'setup'},
                                              {'at': '2026-12-08T16:00:00Z', 'sha256': OLD_SHA, 'how': 'house-installed upgrade'}],
                           [{'at': '2026-12-08T16:00:00Z', 'from': HER, 'to': OLD_SHA, 'era': 'her', 'folder': 'data/set_aside/x', 'moved': 3}]),
                          ('his_only', [{'at': '2026-12-08T16:00:00Z', 'sha256': OLD_SHA, 'how': 'setup'}], None)]:
    d = os.path.join(WORK, name); shutil.rmtree(d, ignore_errors=True)
    data = os.path.join(d, 'data'); os.makedirs(os.path.join(data, 'identity')); os.makedirs(os.path.join(d, 'persona'))
    shutil.copy(NEW, os.path.join(d, 'persona', 'Taylor_ID.txt'))
    shutil.copy(OLD, os.path.join(data, 'identity', OLD_SHA + '.txt'))
    s = {'version': 1, 'identity': {'file': 'persona/Taylor_ID.txt', 'sha256': OLD_SHA, 'bytes': 38883, 'recordedAt': hist[-1]['at'], 'history': hist},
         'setup': {'done': True}}
    if aside: s['setAside'] = aside
    json.dump(s, open(os.path.join(data, 'self.json'), 'w'))
    p = port(); base = 'http://127.0.0.1:%d' % p
    env = dict(os.environ); env.pop('VENICE_API_KEY', None); env['PYTHONPYCACHEPREFIX'] = os.path.join(WORK, 'pycache')
    proc = subprocess.Popen(['python3', '-B', os.path.join(LIVE, 'serve.py'), '--port', str(p), '--data', data, '--persona', os.path.join(d, 'persona', 'Taylor_ID.txt')],
                            env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    try:
        for _ in range(100):
            try: st, b = call(base, '/api/boot'); break
            except Exception: time.sleep(0.1)
        idn = b['identity']
        r1 = (idn['status'], idn['current']['sha256'], idn['recorded']['sha256'], b['pendingSetAside'], [x['sha256'][:8] for x in idn['saved']])
        st2, b2 = call(base, '/api/identity/accept', {'sha256': NEW_SHA})
        s2 = json.load(open(os.path.join(data, 'self.json')))
        last = s2['identity']['history'][-1]
        r2 = (st2, b2['identity']['status'], s2['identity']['sha256'], last['how'], (last.get('replaces') or {}).get('sha256'),
              os.path.isdir(os.path.join(data, 'set_aside')), len(s2.get('setAside') or []), [x['sha256'][:8] for x in b2['identity']['saved']])
        good = (r1[0] == 'mismatch' and r1[1] == NEW_SHA and r1[2] == OLD_SHA and r1[3] is False and 'fd940e10' in r1[4]
                and st2 == 200 and r2[1] == 'ok' and r2[2] == NEW_SHA and r2[3] == 'house-installed upgrade' and r2[4] == OLD_SHA
                and r2[5] is False and r2[6] == len(aside or []) and 'fd940e10' in r2[7] and '93b377a2' in r2[7])
        ok &= good
        print(('PASS ' if good else 'FAIL ') + name, 'boot:', r1, 'accept:', r2)
    finally:
        proc.terminate(); proc.wait(5)
sys.exit(0 if ok else 1)
