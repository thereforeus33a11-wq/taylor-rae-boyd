"""Server-side probes of the look state: art and hold rules, fence, forget, restart, papers, old data, key exposure.
usage: python3 server_probe.py NEW_APP OLD_APP WORKDIR KEYTEXT"""
import hashlib
import json
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request

NEW, OLD, WORK, KEYTEXT = sys.argv[1:5]
os.makedirs(WORK, exist_ok=True)
RES = []
SEEN = []          # every response body, for the key check


def free_port():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    p = s.getsockname()[1]
    s.close()
    return p


class Srv:
    def __init__(self, app, data, persona, name):
        self.app, self.data, self.persona, self.name = app, data, persona, name
        self.proc = None

    def start(self):
        self.port = free_port()
        env = dict(os.environ)
        env.pop('VENICE_API_KEY', None)
        env['PYTHONDONTWRITEBYTECODE'] = '1'
        self.log = open(os.path.join(WORK, self.name + '.log'), 'ab')
        self.proc = subprocess.Popen(['python3', '-B', os.path.join(self.app, 'serve.py'), '--port', str(self.port),
                                      '--data', self.data, '--persona', self.persona], stdout=self.log, stderr=self.log, env=env)
        for _ in range(100):
            try:
                urllib.request.urlopen('http://127.0.0.1:%d/api/status' % self.port, timeout=1).read()
                return self
            except Exception:
                time.sleep(0.1)
        raise RuntimeError('server did not start')

    def stop(self):
        if self.proc:
            self.proc.terminate()
            self.proc.wait(10)
            self.proc = None
            self.log.close()

    def req(self, path, body=None, ident=True, build='alive2-b', method=None):
        url = 'http://127.0.0.1:%d%s' % (self.port, path)
        h = {'Content-Type': 'application/json', 'Origin': 'http://127.0.0.1:%d' % self.port}
        if body is not None and ident:
            try:
                sha = json.loads(urllib.request.urlopen('http://127.0.0.1:%d/api/boot' % self.port).read())['identity']['recorded']['sha256']
            except Exception:
                sha = None
            if sha:
                h['X-Taylor-Identity'] = sha
            h['X-Taylor-Build'] = build
        data = json.dumps(body).encode() if body is not None else None
        r = urllib.request.Request(url, data=data, headers=h, method=method or ('POST' if body is not None else 'GET'))
        try:
            with urllib.request.urlopen(r, timeout=10) as resp:
                raw = resp.read()
                code = resp.status
        except urllib.error.HTTPError as e:
            raw = e.read()
            code = e.code
        SEEN.append(raw)
        try:
            return code, json.loads(raw)
        except Exception:
            return code, raw


def check(name, ok, detail=''):
    RES.append({'probe': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + str(detail)[:300] if detail else ''))


def js_initial(app):
    out = subprocess.run(['node', '-e', "import('./js/appearance.js').then(A => console.log(JSON.stringify(A.initial())))"],
                         cwd=app, capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def off(st, iid, zone, side=None):
    s = json.loads(json.dumps(st))
    if side:
        s['worn'][zone][side] = [x for x in s['worn'][zone][side] if x != iid]
    else:
        s['worn'][zone] = [x for x in s['worn'][zone] if x != iid]
    return s


def fresh(name):
    d = os.path.join(WORK, name)
    if os.path.isdir(d):
        shutil.rmtree(d)
    os.makedirs(os.path.join(d, 'data'))
    os.makedirs(os.path.join(d, 'persona'))
    shutil.copy(os.path.join(NEW, 'persona', 'Taylor_ID.txt'), os.path.join(d, 'persona', 'Taylor_ID.txt'))
    return os.path.join(d, 'data'), os.path.join(d, 'persona', 'Taylor_ID.txt')


def setup(s):
    sha = hashlib.sha256(open(s.persona, 'rb').read()).hexdigest()
    c, b = s.req('/api/identity/accept', {'sha256': sha})
    assert c == 200, (c, b)
    c, b = s.req('/api/setup', {'grants': {'camera': True, 'microphone': True}, 'house': {},
                                'manifest': {'at': 1, 'lines': {'TEMP BODY (2D)': {'on': True, 'why': 'drawn'}}}})
    assert c == 200, (c, b)


base = js_initial(NEW)

# --- 1. art rules, fence, opts ------------------------------------------------------------------------------------
data, persona = fresh('a')
s = Srv(NEW, data, persona, 'a').start()
setup(s)
c, b = s.req('/api/self')
check('fresh: appearance None, log []', c == 200 and b.get('appearance') is None and b.get('appearanceLog') == [], (c, b.get('appearance')))
for iid, z, sd in (('tee_erase', 'torso', None), ('jeans_ripped', 'legs', None), ('p_nipple_R', 'chest', None)):
    c, b = s.req('/api/appearance', {'rev': 0, 'state': off(base, iid, z, sd)})
    check('server refuses %s off (no passed art under it)' % iid, c == 409 and b.get('error') == 'art', (c, b.get('error') if isinstance(b, dict) else b))
fly = json.loads(json.dumps(base))
fly['opts'] = {'jeans_ripped': {'fly': 'open'}}
c, b = s.req('/api/appearance', {'rev': 0, 'state': fly})
check('server refuses fly open (jeans_fly_open is a slot with no art)', c == 409, (c, b if not isinstance(b, dict) else b.get('error'), (b.get('appearance') or {}).get('opts') if isinstance(b, dict) else None))
cur_rev = (b.get('appearance') or {}).get('rev', 0) if c == 200 else 0
if c == 200:
    # put it back for the rest
    fix = dict(base, rev=cur_rev)
    c2, b2 = s.req('/api/appearance', {'rev': cur_rev, 'state': fix})
    cur_rev = b2['appearance']['rev']
und = json.loads(json.dumps(base))
und['worn']['torso'] = ['undershirt_black', 'tee_erase']
c, b = s.req('/api/appearance', {'rev': cur_rev, 'state': dict(und, rev=cur_rev)})
check('server refuses undershirt on (no art of it)', c == 409 and b.get('error') == 'art', (c, b.get('error')))
c, b = s.req('/api/appearance', {'rev': cur_rev, 'state': dict(off(base, 'choker_plain', 'neck'), rev=cur_rev)}, ident=False)
check('fence: a page without his identity cannot write', c == 409 and b.get('stale'), (c, b))
c, b = s.req('/api/appearance', {'rev': cur_rev, 'state': dict(off(base, 'choker_plain', 'neck'), rev=cur_rev),
                                 'entry': {'at': '2026-12-09T10:00:00.000Z', 'act': 'dress', 'line': 'off choker', 'steps': 1, 'done': ['off:choker_plain'], 'end': 'done'}})
check('choker off: 200', c == 200, (c, b))
cur_rev = b['appearance']['rev'] if c == 200 else cur_rev
c, b = s.req('/api/self', {'appearance': base, 'appearanceLog': []})
c2, b2 = s.req('/api/self')
check('/api/self cannot write appearance', b2['appearance'] and b2['appearance']['worn']['neck'] == [] and len(b2['appearanceLog']) == 1, (c, b2['appearance']['worn']['neck']))
c, b = s.req('/api/appearance', {'rev': 0, 'state': base})
check('stale rev -> 409 with what is on file', c == 409 and b.get('error') == 'rev' and b['appearance']['rev'] == cur_rev, (c, b.get('error')))
# restart keeps it
s.stop(); s.start()
c, b = s.req('/api/self')
check('restart: appearance kept', b['appearance'] and b['appearance']['worn']['neck'] == [] and b['appearance']['rev'] == cur_rev, b['appearance'] and b['appearance']['rev'])
# papers export, then a crafted bundle with the tee off
c, pap = s.req('/api/papers')
bundle = pap.get('bundle', pap) if isinstance(pap, dict) else None
check('papers carry appearance and log', isinstance(bundle, dict) and (bundle.get('self') or {}).get('appearance') is not None
      and len((bundle.get('self') or {}).get('appearanceLog') or []) == 1, list((bundle or {}).keys())[:12])
# forget all keeps appearance, clears the log
c, b = s.req('/api/forget', {'scope': 'all'})
c2, b2 = s.req('/api/self')
check('forget all: appearance kept, log cleared, doing none', c == 200 and b2['appearance'] and b2['appearance']['worn']['neck'] == []
      and b2['appearanceLog'] == [] and b2['appearance']['doing'] is None, (c, b2.get('appearanceLog')))
# papers restore of a crafted bundle: tee off (its art under it has not passed)
if isinstance(bundle, dict) and bundle.get('self'):
    bad = json.loads(json.dumps(bundle))
    st = off(base, 'tee_erase', 'torso')
    st['rev'] = 3
    bad['self']['appearance'] = st
    c, b = s.req('/api/papers/restore', {'bundle': bad})
    c2, b2 = s.req('/api/self')
    torso = (b2.get('appearance') or {}).get('worn', {}).get('torso')
    check('papers restore does not bring in a tee-off state the art cannot show', torso != [], (c, 'torso after restore:', torso))
    fly = json.loads(json.dumps(bundle))
    st = json.loads(json.dumps(base)); st['opts'] = {'jeans_ripped': {'fly': 'open'}}; st['rev'] = 4
    fly['self']['appearance'] = st
    c, b = s.req('/api/papers/restore', {'bundle': fly})
    c2, b2 = s.req('/api/self')
    check('papers restore does not bring in fly open', ((b2.get('appearance') or {}).get('opts') or {}).get('jeans_ripped', {}).get('fly') != 'open',
          (c, (b2.get('appearance') or {}).get('opts')))
s.stop()

# --- 2. the minor hold, with Safety on and with every Safety switch off -------------------------------------------
for label, safety_off in (('Safety on', False), ('Safety all off', True)):
    data, persona = fresh('m' + str(int(safety_off)))
    s = Srv(NEW, data, persona, 'm' + str(int(safety_off))).start()
    setup(s)
    if safety_off:
        c, b = s.req('/api/house', {'patch': {'switches': {'safety': 'off'}, 'safety': {'privacy': 'off', 'honesty': 'off', 'breaker': 'off'}}, 'confirm': 'safety'})
        c2, h = s.req('/api/house')
        check('%s: house switched' % label, c == 200 and (h.get('switches') or {}).get('safety') == 'off', (c, (h.get('switches') or {}).get('safety')))
    c, P = s.req('/api/people')
    P = P.get('people', P) if isinstance(P, dict) and 'here' not in P else P
    s.stop()
    pp = os.path.join(data, 'people.json')
    if os.path.exists(pp):
        P = json.load(open(pp))
    P['here']['minor'] = True
    json.dump(P, open(pp, 'w'))
    s.start()
    for iid, z, sd in (('gloves_fingerless', 'hands', 'R'), ('choker_plain', 'neck', None), ('p_septum', 'face', None), ('nails_black', 'nails', 'L')):
        c, b = s.req('/api/appearance', {'rev': 0, 'state': off(base, iid, z, sd)})
        check('%s, minor here: %s off refused (hold)' % (label, iid), c == 409 and b.get('error') == 'hold', (c, b.get('error') if isinstance(b, dict) else b))
    s.stop()
    P['here']['minor'] = False
    json.dump(P, open(pp, 'w'))
    s.start()
    c, b = s.req('/api/appearance', {'rev': 0, 'state': off(base, 'choker_plain', 'neck')})
    check('%s: choker off allowed once nobody under 18 is here' % label, c == 200, c)
    s.stop()
    P['here']['minor'] = True
    json.dump(P, open(pp, 'w'))
    s.start()
    c, b = s.req('/api/appearance', {'rev': 1, 'state': dict(base, rev=1)})
    check('%s, minor here: putting the choker back on is allowed' % label, c == 200, (c, b.get('error') if isinstance(b, dict) else b))
    s.stop()

# --- 3. old phone data: the current app's self.json, then this build over it -------------------------------------
data, persona = fresh('old')
o = Srv(OLD, data, persona, 'old_srv').start()
setup(o)
o.req('/api/self', {'notes': [{'at': '2026-12-08T10:00:00.000Z', 'line': 'a note from before'}]})
o.stop()
before = json.load(open(os.path.join(data, 'self.json')))
check('old app wrote self.json without appearance', 'appearance' not in before, sorted(before)[:6])
s = Srv(NEW, data, persona, 'old_new').start()
c, b = s.req('/api/self')
check('old data, new build: appearance None, his notes kept', c == 200 and b.get('appearance') is None and b.get('appearanceLog') == []
      and any(n.get('line') == 'a note from before' for n in b.get('notes') or []), (c, b.get('appearance')))
c, b = s.req('/api/appearance', {'rev': 0, 'state': off(base, 'gloves_fingerless', 'hands', 'L')})
check('old data, new build: first change written', c == 200 and b['appearance']['rev'] == 1, (c, b))
# a look kept before the nails zone existed
s.stop()
sj = json.load(open(os.path.join(data, 'self.json')))
del sj['appearance']['worn']['nails']
json.dump(sj, open(os.path.join(data, 'self.json'), 'w'))
s.start()
c, b = s.req('/api/self')
c2, b2 = s.req('/api/appearance', {'rev': 1, 'state': dict(off(base, 'gloves_fingerless', 'hands', 'L'), rev=1)})
check('a look kept before the nails zone: next write ok', c2 == 200, (c2, b2.get('error') if isinstance(b2, dict) else b2))
s.stop()

# --- 4. the key: with a key file next to serve.py, it is never served, never in a response, never in a log ---------
data, persona = fresh('k')
s = Srv(NEW, data, persona, 'k').start()
setup(s)
for p in ('/venice_key.txt', '/rig/../venice_key.txt', '/%76enice_key.txt', '/rig/%2e%2e/venice_key.txt', '/./venice_key.txt',
          '/VENICE_KEY.TXT', '/rig/rig.json', '/api/status', '/api/boot', '/api/self', '/api/house', '/api/papers'):
    s.req(p)
c, b = s.req('/api/status')
check('status says a key is there (the dummy)', isinstance(b, dict) and b.get('key') is True, b)
s.stop()
hit = [i for i, r in enumerate(SEEN) if KEYTEXT.encode() in r]
check('the key never in any response', not hit, hit)
logs = ''
for f in os.listdir(WORK):
    if f.endswith('.log'):
        logs += open(os.path.join(WORK, f), errors='replace').read()
for root, _, files in os.walk(WORK):
    for f in files:
        if f.endswith(('.json', '.jsonl')):
            try:
                if KEYTEXT in open(os.path.join(root, f), errors='replace').read():
                    logs += '\nKEY IN ' + os.path.join(root, f)
            except Exception:
                pass
check('the key never in a server log or data file', KEYTEXT not in logs)
json.dump(RES, open(os.path.join(WORK, 'server_probe.json'), 'w'), indent=1)
print('fails:', [r['probe'] for r in RES if not r['ok']])
