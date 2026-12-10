import hashlib, http.client, json, os, re, shutil, socket, subprocess, sys, time
LIVE = '/home/user/kyoko-agent/taylor/live'
L2 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2'
OLD = open(os.path.join(L2, 'zips_before_idswap', 'Taylor_ID.old-f40c3bc3.txt'), 'rb').read()
NEW = open(os.path.join(LIVE, 'persona', 'Taylor_ID.txt'), 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
EXP = re.search(r"expectedSha256: '([0-9a-f]{64})'", open(os.path.join(LIVE, 'js', 'config.js')).read()).group(1)
assert EXP == sha(NEW), 'config.js expects the new file'
assert sha(OLD).startswith('f40c3bc3')
RUN = os.path.join(L2, 'testdata', 'idswap_%d' % int(time.time()))

def port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p

class Srv:
    def __init__(self, name, doc):
        self.dir = os.path.join(RUN, name); self.data = os.path.join(self.dir, 'data'); self.persona = os.path.join(self.dir, 'persona', 'Taylor_ID.txt')
        os.makedirs(os.path.dirname(self.persona), exist_ok=True)
        open(self.persona, 'wb').write(doc)
    def start(self):
        self.port = port()
        env = dict(os.environ, PYTHONPYCACHEPREFIX=os.path.join(L2, 'pycache')); env.pop('VENICE_API_KEY', None)
        self.p = subprocess.Popen([sys.executable, '-B', os.path.join(LIVE, 'serve.py'), '--port', str(self.port), '--data', self.data, '--persona', self.persona],
                                  env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        self.out = []
        while True:
            line = self.p.stdout.readline()
            if not line: raise SystemExit('server died: ' + ''.join(self.out))
            self.out.append(line)
            if line.startswith('Taylor is at'): break
        return [l.strip() for l in self.out if l.startswith('Identity:')][0]
    def stop(self):
        self.p.terminate(); self.p.wait(10)
    def req(self, method, path, body=None):
        c = http.client.HTTPConnection('127.0.0.1', self.port, timeout=10)
        c.request(method, path, body=None if body is None else json.dumps(body), headers={'Content-Type': 'application/json'} if body is not None else {})
        r = c.getresponse(); raw = r.read(); c.close()
        try: data = json.loads(raw)
        except Exception: data = raw
        return r.status, data, dict(r.getheaders())

def show_ident(tag, b):
    i = b['identity']
    rec = i['recorded']; cur = i['current']
    print('  %s: status=%s recorded=%s current=%s bytes=%s saved=%s' % (tag, i['status'], rec and rec['sha256'][:8], cur and cur['sha256'][:8], cur and cur['bytes'],
          [s['sha256'][:8] for s in i['saved']]))

print('A. fresh first setup with the new file')
a = Srv('fresh', NEW); print('  start-up:', a.start())
st, b, _ = a.req('GET', '/api/boot'); show_ident('boot', b); assert b['identity']['status'] == 'setup' and b['identity']['current']['sha256'] == EXP
st, raw, h = a.req('GET', '/api/identity/doc'); assert st == 200 and raw == NEW and h['X-Identity-Sha256'] == EXP; print('  /api/identity/doc 200, %d bytes, header sha = expected' % len(raw))
st, b, _ = a.req('POST', '/api/identity/accept', {'sha256': EXP}); assert st == 200; show_ident('accept', b); assert b['identity']['status'] == 'ok'
me = json.load(open(os.path.join(a.data, 'self.json')))['identity']
print('  self.json identity:', me['sha256'][:8], me['bytes'], [(h['how'], h['replaces']) for h in me['history']])
assert open(os.path.join(a.data, 'identity', EXP + '.txt'), 'rb').read() == NEW
a.stop(); print('  restart:', a.start()); a.stop()

print('B. existing install: old file accepted, then the app is updated with the new file')
u = Srv('upgrade', OLD); print('  start-up:', u.start())
st, b, _ = u.req('POST', '/api/identity/accept', {'sha256': sha(OLD)}); assert st == 200 and b['identity']['status'] == 'ok'; show_ident('old accepted', b)
u.stop()
open(u.persona, 'wb').write(NEW)                       # what unzipping the new build over the old install does
print('  start-up after update:', u.start())
st, b, _ = u.req('GET', '/api/boot'); show_ident('boot', b); assert b['identity']['status'] == 'mismatch'
print('  recorded how/at:', b['identity']['recorded']['how'], b['identity']['recorded']['at'])
st, d, _ = u.req('GET', '/api/identity/doc'); print('  /api/identity/doc ->', st, d); assert st == 423
st, d, _ = u.req('POST', '/api/chat', {'messages': []}); print('  /api/chat ->', st, d); assert st == 423
st, d, _ = u.req('POST', '/api/identity/accept', {'sha256': sha(OLD)}); print('  accept with the old sha ->', st, d.get('error')); assert st == 409
st, b, _ = u.req('POST', '/api/identity/accept', {'sha256': EXP}); assert st == 200; show_ident('accept new', b); assert b['identity']['status'] == 'ok'
me = json.load(open(os.path.join(u.data, 'self.json')))['identity']
for h in me['history']: print('   history:', h['how'], h['sha256'][:8], h['bytes'], 'replaces', h['replaces'] and (h['replaces'].get('name'), (h['replaces'].get('sha256') or '')[:8]))
st, raw, _ = u.req('GET', '/api/identity/doc'); assert st == 200 and raw == NEW
diary = [json.loads(l) for l in open(os.path.join(u.data, 'diary.jsonl')) if '"identity"' in l]
print('  diary identity entries:', [(x.get('how'), x.get('sha256', '')[:8], (x.get('replaces') or {}).get('sha256', '')[:8] if x.get('replaces') else None) for x in diary])
# the owner can still put the old one back (and then the new one again)
st, b, _ = u.req('POST', '/api/identity/restore', {'sha256': sha(OLD)}); assert st == 200 and b['identity']['status'] == 'ok'
assert open(u.persona, 'rb').read() == OLD; show_ident('restore old', b)
print('  archived:', os.listdir(os.path.join(os.path.dirname(u.persona), 'archive')))
st, b, _ = u.req('POST', '/api/identity/restore', {'sha256': EXP}); assert st == 200 and open(u.persona, 'rb').read() == NEW; show_ident('restore new', b)
u.stop()

print('C. update while she is awake (server running, file replaced underneath)')
w = Srv('awake', OLD); w.start(); w.req('POST', '/api/identity/accept', {'sha256': sha(OLD)})
open(w.persona, 'wb').write(NEW)
st, d, _ = w.req('POST', '/api/chat', {'messages': []}); print('  next thought /api/chat ->', st, d); assert st == 423 and d['status'] == 'mismatch'
w.stop()
print('ALL FLOW CHECKS PASSED; scratch at', RUN)
