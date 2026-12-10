"""Canon pod queue runner + idle watchdog (ONE background process) and the tracks' client.

Run once, in the background (W2 starts it; it needs no workflow alive):
  nohup setsid python3 -I podq.py daemon >> queue/daemon.log 2>&1 &
Tracks use:
  python3 -I podq.py submit A|B <track> '<shell command run on the pod>' [timeout_s]   -> prints the job id
  python3 -I podq.py status [job_id]       # queue and pod states
  python3 -I podq.py hold A|B <track> <minutes>   # keep a pod up for direct podio work (max 120 min)
  python3 -I podq.py release A|B <track>
On the pod a job runs as:  cd /root/art && bash -c '<cmd>'  with its log at /root/art/jobs/logs/<id>.log and exit code
at /root/art/jobs/done/<id>.rc. Big inputs go up first with podio.py; job commands stay short (under ~3500 chars).

The daemon, every 30 s:
  - starts a pod that has pending jobs (or a live hold) and is not running; runs /root/art/setup/boot.sh once per boot;
  - dispatches pending jobs (one at a time per pod by default), and collects finished ones;
  - stops a pod after IDLE_S (600 s) with no busy signal. Busy = a pending or running job, a live hold, a setup script
    still running on the pod, a touch of /root/art/jobs/hold within 10 min on the pod, or GPU use above 10 %;
  - counts canon pod time itself (running seconds x $/h, kept in queue/podcost.json) and stops everything, refusing
    starts, when canon pod spend reaches CAP_USD; reads the account balance every 30 min for the ledger;
  - keeps a server-side stop deadline (the pod's stopAt) about 20 min ahead on every running canon pod, so if this
    daemon ever dies the pods still stop by themselves within 20 min.
It only ever acts on the two pod ids in PODS.json, never on the forbidden pods. The key file is read by podio, never
printed. Events go to canon/ledger.md; the heartbeat to queue/state.json."""
import fcntl, json, os, shlex, sys, time, uuid
sys.path.insert(0, '/home/user/kyoko-agent/taylor/voice_pod')
import podio

C = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/canon'
Q = f'{C}/pods/queue'
LEDGER = f'{C}/ledger.md'
PODS = json.load(open(f'{C}/pods/PODS.json'))
FORBID = {'2xflndcnslwqgy', 'xtwd3p8rp74p0b', '30uguitjn0lb2h', 'mcqzj38h4ilxc9', '8qzmd1xtpmuebs'}
IDLE_S = 600
LOOP_S = 30
CAP_USD = 215.0             # canon-pass pod cap (DECISIONS FM, was 130 then 185); takes effect when the daemon restarts
START_BAL = 122.47          # read at W2 start (ledger), before any canon pod existed
RATE = 2.69                 # $/h per canon pod (GPU; art disk extra is about $0.01-0.02/h running)
DEADMAN_S = 1200            # server-side stopAt kept this far ahead while the daemon lives
MAX_PAR = {'A': 1, 'B': 1}
for r, p in PODS.items():
    assert p['id'] not in FORBID, 'forbidden pod in PODS.json'


def now():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


def ledger(msg):
    with open(LEDGER, 'a') as f:
        f.write(f'- {now()} {msg}\n')


def dirs(role):
    d = {k: f'{Q}/{role}/{k}' for k in ('pending', 'running', 'done', 'holds')}
    for v in d.values():
        os.makedirs(v, exist_ok=True)
    return d


def sh(pid, cmd, timeout=25):
    try:
        return podio.sh(pid, cmd, timeout)
    except Exception as e:
        return {'exitCode': -1, 'stdout': '', 'stderr': str(e)[:200]}


def pod_status(pid):
    try:
        p = podio.call('GET', f'/pods/{pid}', tries=3)
        return p.get('desiredStatus') or p.get('status')
    except Exception as e:
        return 'ERR ' + str(e)[:80]


def balance():
    try:
        return float(podio.call('GET', '/billing/balance', tries=3)['balanceAmount'])
    except Exception:
        return None


def live_holds(role):
    d = dirs(role)['holds']; out = []
    for f in os.listdir(d):
        try:
            h = json.load(open(f'{d}/{f}'))
            if h['until'] > time.time():
                out.append(h['track'])
            else:
                os.remove(f'{d}/{f}')
        except Exception:
            pass
    return out


# ---------------- client ----------------
def submit(role, track, cmd, timeout_s=3600):
    assert role in PODS, 'role must be A or B'
    jid = time.strftime('%m%d%H%M%S') + '_' + track + '_' + uuid.uuid4().hex[:6]
    j = dict(id=jid, role=role, track=track, cmd=cmd, timeout_s=int(timeout_s), submitted=now())
    p = dirs(role)['pending']
    json.dump(j, open(f'{p}/{jid}.json.tmp', 'w')); os.rename(f'{p}/{jid}.json.tmp', f'{p}/{jid}.json')
    print(jid)


def hold(role, track, minutes):
    minutes = min(float(minutes), 120)
    json.dump(dict(track=track, until=time.time() + 60 * minutes, set=now()), open(f"{dirs(role)['holds']}/{track}.json", 'w'))
    print(f'hold {role} {track} {minutes:.0f} min')


def release(role, track):
    try:
        os.remove(f"{dirs(role)['holds']}/{track}.json")
    except FileNotFoundError:
        pass
    print('released')


def status(jid=None):
    for role in PODS:
        d = dirs(role)
        for k in ('pending', 'running', 'done'):
            for f in sorted(os.listdir(d[k])):
                if jid and not f.startswith(jid):
                    continue
                j = json.load(open(f'{d[k]}/{f}'))
                print(role, k, j['id'], j['track'], j.get('rc', ''), j.get('started', ''), j.get('ended', ''))
    try:
        print(open(f'{Q}/state.json').read())
    except FileNotFoundError:
        print('no daemon state yet')


# ---------------- daemon ----------------
def ensure_up(role, st):
    pid = PODS[role]['id']
    s = pod_status(pid)
    if s != 'RUNNING':
        if st.get('capped'):
            return False
        try:
            # fresh server-side deadline first, so an old past stopAt cannot stop the pod right after it starts
            try:   # the API refuses stopAt on a stopped pod (HTTP 409); deadman() sets it once the pod runs
                podio.call('PATCH', f'/pods/{pid}', {'stopAt': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(time.time() + DEADMAN_S))}, tries=1)
            except Exception:
                pass
            podio.call('POST', f'/pods/{pid}/action', {'action': 'start'}, tries=3)
            ledger(f'watchdog: START pod {role} {pid} (work waiting)')
            st['started_at'][role] = time.time(); st['booted'][role] = False
        except Exception as e:
            if time.time() - st['start_fail_logged'].get(role, 0) > 900:
                ledger(f'watchdog: start pod {role} {pid} FAILED: {str(e)[:150]}')
                st['start_fail_logged'][role] = time.time()
            return False
    r = sh(pid, 'echo up')
    if r.get('exitCode') != 0:
        return False
    if not st['booted'].get(role):
        r = sh(pid, 'test -f /tmp/canon_booted || (nohup bash /root/art/setup/boot.sh > /root/art/logs/boot.log 2>&1; touch /tmp/canon_booted) >/dev/null 2>&1 & echo ok')
        st['booted'][role] = True
    return True


def dispatch(role, st):
    pid = PODS[role]['id']; d = dirs(role)
    running = sorted(os.listdir(d['running']))
    # collect finished
    if running:
        names = ' '.join(f[:-5] for f in running)
        r = sh(pid, f'cd /root/art/jobs/done 2>/dev/null && for j in {names}; do [ -f $j.rc ] && echo $j $(cat $j.rc); done; true')
        finished = dict(l.split()[:2] for l in r.get('stdout', '').splitlines() if len(l.split()) >= 2)
        for f in running:
            j = json.load(open(f'{d["running"]}/{f}')); jid = j['id']
            if jid in finished or time.time() - j.get('t0', time.time()) > j['timeout_s'] + 120:
                j['rc'] = finished.get(jid, 'timeout'); j['ended'] = now()
                if j['rc'] == 'timeout':
                    sh(pid, f'pkill -f "jobs/ru[n]/{jid}.sh" ; echo 124 > /root/art/jobs/done/{jid}.rc')
                json.dump(j, open(f'{d["done"]}/{f}', 'w')); os.remove(f'{d["running"]}/{f}')
                ledger(f'queue: job {jid} ({j["track"]}) on pod {role} ended rc={j["rc"]} in {time.time() - j.get("t0", time.time()):.0f}s')
        running = sorted(os.listdir(d['running']))
    # start new
    pending = sorted(os.listdir(d['pending']))
    while pending and len(running) < MAX_PAR[role]:
        f = pending.pop(0); j = json.load(open(f'{d["pending"]}/{f}')); jid = j['id']
        script = f"cd /root/art && timeout {j['timeout_s']} bash -c {shlex.quote(j['cmd'])}"
        wr = ("import sys,os;os.makedirs('/root/art/jobs/run',exist_ok=True);os.makedirs('/root/art/jobs/logs',exist_ok=True);"
              "os.makedirs('/root/art/jobs/done',exist_ok=True);open(sys.argv[1],'w').write(sys.argv[2])")
        r = podio.run(pid, ['python3', '-c', wr, f'/root/art/jobs/run/{jid}.sh', script + '\n'])
        if r.get('exitCode') != 0:
            ledger(f'queue: job {jid} could not be written on pod {role}: {str(r)[:120]}'); break
        r = sh(pid, f'cd /root/art && (nohup bash jobs/run/{jid}.sh > jobs/logs/{jid}.log 2>&1; echo $? > jobs/done/{jid}.rc) >/dev/null 2>&1 & echo started')
        if 'started' not in r.get('stdout', ''):
            ledger(f'queue: job {jid} start failed on pod {role}: {str(r)[:120]}'); break
        j['t0'] = time.time(); j['started'] = now()
        json.dump(j, open(f'{d["running"]}/{f}', 'w')); os.remove(f'{d["pending"]}/{f}')
        ledger(f'queue: job {jid} ({j["track"]}) started on pod {role}')
        running.append(f)


def pod_busy(role):
    """Pod-side busy signals: a setup script running, a recent touch of /root/art/jobs/hold, or GPU use above 10 %."""
    pid = PODS[role]['id']
    r = sh(pid, "a=$(pgrep -fc 'setup_[AB][.]sh|jobs/ru[n]/' || true); "
                "h=$(find /root/art/jobs/hold -mmin -10 2>/dev/null | wc -l); "
                "g=$(nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader,nounits 2>/dev/null | head -1); "
                "echo $a $h ${g:-0}")
    if r.get('exitCode') != 0:
        return None
    try:
        a, h, g = (int(x) for x in r['stdout'].split()[:3])
    except Exception:
        return None
    return {'procs': a, 'hold_touch': h, 'gpu': g, 'busy': a > 0 or h > 0 or g > 10}


def pod_info(pid):
    try:
        return podio.call('GET', f'/pods/{pid}', tries=3)
    except Exception:
        return {}


def deadman(pid, info):
    """Keep the pod's stopAt about DEADMAN_S ahead; refresh only when under 2/3 of that remains."""
    want = time.time() + DEADMAN_S
    cur = info.get('stopAt')
    try:
        left = (time.mktime(time.strptime(cur[:19], '%Y-%m-%dT%H:%M:%S')) - time.timezone) - time.time() if cur else -1
    except Exception:
        left = -1
    if left < DEADMAN_S * 2 / 3:
        try:
            podio.call('PATCH', f'/pods/{pid}', {'stopAt': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(want))}, tries=3)
        except Exception as e:
            print(now(), 'stopAt refresh failed', pid, str(e)[:150], flush=True)


def cost_tick(st, role, running):
    f = f'{Q}/podcost.json'
    try:
        c = json.load(open(f))
    except Exception:
        c = {'usd': 0.0, 'seconds': {}}
    t = time.time(); last = st['cost_t'].get(role, t); st['cost_t'][role] = t
    if running:
        dt = min(t - last, 300)
        c['seconds'][role] = c['seconds'].get(role, 0) + dt
        c['usd'] = round(c['usd'] + dt / 3600 * RATE, 4)
        json.dump(c, open(f, 'w'))
    return c['usd']


def daemon():
    os.makedirs(Q, exist_ok=True)
    lock = open(f'{Q}/daemon.lock', 'w')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print('another daemon holds the lock; exiting'); return
    open(f'{Q}/daemon.pid', 'w').write(str(os.getpid()))
    ledger(f'watchdog: daemon started pid {os.getpid()} (idle stop after {IDLE_S // 60} min; pods {", ".join(r + "=" + p["id"] for r, p in PODS.items())})')
    st = dict(last_busy={r: time.time() for r in PODS}, started_at={}, booted={}, start_fail_logged={}, capped=False,
              last_bal=0, status={}, cost_t={})
    while True:
        try:
            for role in PODS:
                pid = PODS[role]['id']; d = dirs(role)
                info = pod_info(pid); is_run = (info.get('desiredStatus') or info.get('status')) == 'RUNNING'
                spent = cost_tick(st, role, is_run)
                if is_run:
                    deadman(pid, info)
                if spent >= CAP_USD and not st['capped']:
                    st['capped'] = True
                    for r2 in PODS:
                        podio.call('POST', f'/pods/{PODS[r2]["id"]}/action', {'action': 'stop'}, tries=4)
                    ledger(f'watchdog: POD CAP reached (canon pod spend {spent:.2f} >= {CAP_USD:.0f}): all canon pods stopped; no more starts')
                want = bool(os.listdir(d['pending']) or os.listdir(d['running']) or live_holds(role))
                if want:
                    if ensure_up(role, st):
                        dispatch(role, st)
                    st['last_busy'][role] = time.time()
                    st['status'][role] = 'work'
                    continue
                s = pod_status(pid); st['status'][role] = s
                if s != 'RUNNING':
                    st['last_busy'][role] = time.time()
                    continue
                b = pod_busy(role)
                if b is None or b['busy']:
                    st['last_busy'][role] = time.time()
                    st['status'][role] = f'RUNNING busy {b}'
                    continue
                idle = time.time() - st['last_busy'][role]
                st['status'][role] = f'RUNNING idle {idle:.0f}s'
                if idle >= IDLE_S:
                    podio.call('POST', f'/pods/{pid}/action', {'action': 'stop'}, tries=4)
                    ledger(f'watchdog: STOP pod {role} {pid} after {idle / 60:.1f} min with no job')
                    st['last_busy'][role] = time.time(); st['booted'][role] = False
            if time.time() - st['last_bal'] > 1800:
                bal = balance(); st['last_bal'] = time.time()
                if bal is not None:
                    try:
                        c = json.load(open(f'{Q}/podcost.json'))
                    except Exception:
                        c = {'usd': 0, 'seconds': {}}
                    hrs = {r: round(v / 3600, 2) for r, v in c['seconds'].items()}
                    ledger(f'balance: account {bal:.2f} USD; canon pod time so far {hrs} h = about ${c["usd"]:.2f} of the ${CAP_USD:.0f} cap')
                    if bal < 5 and not st['capped']:
                        st['capped'] = True
                        for role in PODS:
                            podio.call('POST', f'/pods/{PODS[role]["id"]}/action', {'action': 'stop'}, tries=4)
                        ledger('watchdog: account balance under $5: all canon pods stopped; no more starts')
            json.dump(dict(t=now(), pid=os.getpid(), status=st['status'],
                           idle_s={r: round(time.time() - st['last_busy'][r]) for r in PODS}, capped=st['capped'],
                           canon_pod_usd=cost_tick(st, 'none', False)),
                      open(f'{Q}/state.json', 'w'), indent=1)
        except Exception as e:
            print(now(), 'loop error', str(e)[:200], flush=True)
        time.sleep(LOOP_S)


if __name__ == '__main__':
    op = sys.argv[1]
    if op == 'daemon':
        daemon()
    elif op == 'submit':
        submit(sys.argv[2], sys.argv[3], sys.argv[4], *(sys.argv[5:6]))
    elif op == 'hold':
        hold(sys.argv[2], sys.argv[3], sys.argv[4])
    elif op == 'release':
        release(sys.argv[2], sys.argv[3])
    elif op == 'status':
        status(*(sys.argv[2:3]))
