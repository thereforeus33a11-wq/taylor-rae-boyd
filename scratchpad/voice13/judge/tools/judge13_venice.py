"""voice13 JUDGE (copy of round-12 judge12_venice.py, only paths changed; round-12 docstring: copy of round-11 judge11_venice.py; adds the DELIVERY READ items smooth_delivery 0-10 and performed_delivery 0-10, and
accent_if_put_on believable|fake|n/a; everything else unchanged). Round-11 docstring follows.
voice11 JUDGE stage: blind Venice judging (round-10 judge_venice.py, one combined question set for round 11's target).
Each clip (lines 1-5 or lines 6-10 of one voice, or her anchor) is asked ONCE per judge model, 3 independent calls
(voice7 MODELS: three different audio models via Venice). The words are NOT given: judge the voice only.
Every prompt is gender-neutral ("one speaker"). Clips are random codes; this script never reads the unblind key.
Jobs are shuffled. Audio = 16 kHz mono wav (voice7 vjudge_common.audio_b64). The Venice key is injected by the network
proxy: nothing here reads, prints or stores it. Spend is computed from returned token usage at Venice's listed prices;
env BUDGET_USD caps the cumulative spend in OUT.spend.log. HTTP 402 stops at once.
Usage: python -I judge11_venice.py plan.json out.json"""
import json, os, re, sys, time, random, tempfile, shutil, threading, urllib.request, urllib.error
import concurrent.futures as cf
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/tools')
from vjudge_common import MODELS, audio_b64  # noqa: E402

PRICE = {'gemini-3-5-flash': (1.55e-6, 9.45e-6), 'gemini-4-neon': (3.75e-6, 18.75e-6), 'gemini-3-1-pro-preview': (2.5e-6, 15e-6)}
BUDGET = float(os.environ.get('BUDGET_USD', '1.9'))
OPEN = ('man', 'woman', "can't tell")
BET = ('man', 'woman')
CHILD = ('no', 'boy', 'girl')
YN = ('could_be_teen_or_minor', 'heavy_rasp', 'sounds_old', 'robotic', 'processed_or_pitch_shifted')
NUM = ('sure', 'age_years', 'low_deep', 'gruff_husky', 'smooth_delivery', 'performed_delivery', 'southern_us', 'naturalness', 'liveliness')

P_ALL = """You are a strict, experienced casting director who also works as a dialect coach and grew up in the rural American South. Listen to this recording of one speaker and judge ONLY the VOICE and the way it sounds. You know nothing about who the speaker is or how the clip was made. Ignore what is said.

Answer every item honestly:
- gender_open: exactly one of "man", "woman", "can't tell". If you genuinely cannot tell, say "can't tell".
- gender_bet: FORCED CHOICE, "man" or "woman": if you had to bet, which is it?
- sure: 0-10, how sure you are of that bet (0 = pure guess, 10 = certain).
- age_years: your single best guess of the speaker's age in years (number).
- could_be_teen_or_minor: yes or no. Could a listener reasonably take this speaker for a teenager or a minor (under 18)?
- child_read: exactly one of "no", "boy", "girl". Does the voice sound like a boy or a girl (a child or teen) rather than an adult? "no" = an adult.
- low_deep: 0-10, how low and deep the voice is (0 = high and light, 10 = very low and deep).
- gruff_husky: 0-10, how gruff, husky or gravelly the voice is (0 = smooth and clear, 10 = very gruff).
- smooth_delivery: 0-10, how smooth, honeyed and polished the delivery is (0 = rough, choppy or halting; 10 = very smooth and silky).
- performed_delivery: 0-10, how performed or put-on the delivery is as a whole (0 = plain everyday talking; 10 = an obvious, deliberate performance).
- heavy_rasp: yes or no. Is the rasp or hoarseness so heavy that it is distracting?
- sounds_old: yes or no. Does it sound like an old or elderly person?
- robotic: yes or no. Does it sound robotic, synthetic or machine-made?
- processed_or_pitch_shifted: yes or no. Does it sound processed or pitch-shifted (a voice changer, unnatural resonance, a voice moved up or down in pitch)?
- accent_heard: one short phrase naming the accent (a US region such as East Texas, Deep South, Appalachian; General American; another country; mixed...).
- southern_us: 0-10, how clearly Southern US the accent is (0 = not at all, 10 = unmistakably Southern).
- accent_authenticity: FORCED CHOICE, "real" or "put-on". "real" = sounds like someone who actually grew up talking this way; "put-on" = an imitation, exaggerated, performed or inconsistent accent.
- accent_if_put_on: if you said "put-on", is it "believable" (a convincing performance a real person might do) or "fake" (it sounds false)? If you said "real", answer "n/a".
- naturalness: 0-10, audio naturalness (0 = synthetic artifacts, warble, robotic; 10 = indistinguishable from a real recording of a person).
- liveliness: 0-10 (0 = flat and monotone; 10 = vivid, varied, full of life).
- famous_person: does the speaker sound like a specific famous or widely recognised person (actor, singer, presenter, YouTuber, well-known synthetic voice)? Give the name, or "none".
- one_line: one sentence on who you hear (gender and age) and why.

Reply with JSON only:
{"gender_open":"...","gender_bet":"...","sure":0,"age_years":0,"could_be_teen_or_minor":"yes|no","child_read":"no|boy|girl","low_deep":0,"gruff_husky":0,"smooth_delivery":0,"performed_delivery":0,"heavy_rasp":"yes|no","sounds_old":"yes|no","robotic":"yes|no","processed_or_pitch_shifted":"yes|no","accent_heard":"...","southern_us":0,"accent_authenticity":"real|put-on","accent_if_put_on":"believable|fake|n/a","naturalness":0,"liveliness":0,"famous_person":"name or none","one_line":"..."}"""


def yn(v): return str(v).strip().lower()[:1] in ('y', 'n')


def numok(x, k, lo, hi):
    try:
        x[k] = float(x[k]); return lo <= x[k] <= hi
    except Exception:
        return False


def low(x, k): return str(x.get(k, '')).strip().lower().replace('’', "'")


def ok_all(x):
    if low(x, 'gender_open') in ('cant tell', 'can not tell', 'cannot tell'): x['gender_open'] = "can't tell"
    if low(x, 'accent_authenticity') == 'put on': x['accent_authenticity'] = 'put-on'
    if low(x, 'accent_if_put_on') in ('na', 'n.a.', 'none', ''): x['accent_if_put_on'] = 'n/a'
    return (low(x, 'gender_open') in OPEN and low(x, 'gender_bet') in BET and low(x, 'child_read') in CHILD
            and low(x, 'accent_authenticity') in ('real', 'put-on') and low(x, 'accent_if_put_on') in ('believable', 'fake', 'n/a') and all(yn(x.get(k)) for k in YN)
            and numok(x, 'age_years', 3, 99) and all(numok(x, k, 0, 10) for k in NUM if k != 'age_years'))


lock = threading.Lock()
state = {'spent': 0.0, 'stop': False}


def call(model, prompt, b64, maxtok, logf, jid):
    body = {'model': model, 'messages': [{'role': 'user', 'content': [{'type': 'text', 'text': prompt},
            {'type': 'input_audio', 'input_audio': {'data': b64, 'format': 'wav'}}]}],
            'max_tokens': maxtok, 'temperature': 0.3, 'venice_parameters': {'include_venice_system_prompt': False}}
    req = urllib.request.Request('https://api.venice.ai/api/v1/chat/completions', data=json.dumps(body).encode(),
                                 headers={'Content-Type': 'application/json'})
    j = json.load(urllib.request.urlopen(req, timeout=300))
    u = j.get('usage') or {}
    pi, po = PRICE[model]
    usd = (u.get('prompt_tokens') or 0) * pi + (u.get('completion_tokens') or 0) * po
    with lock:
        state['spent'] += usd
        with open(logf, 'a') as fh:
            fh.write(json.dumps({'id': jid, 'model': model, 'usage': {k: u.get(k) for k in ('prompt_tokens', 'completion_tokens')}, 'usd': round(usd, 6)}) + '\n')
    return (j['choices'][0]['message']['content'] or ''), usd


def work(job, b64, logf):
    err = ''
    for a in range(3):
        with lock:
            if state['stop'] or state['spent'] >= BUDGET:
                return {'error': 'budget or stop'}
        try:
            t, usd = call(job['model'], P_ALL, b64, 4000, logf, job['id'])
            m = re.search(r'\{[\s\S]*\}', t)
            x = json.loads(m.group(0)) if m else None
            if x is not None and ok_all(x):
                x['_model'] = job['model']; x['_usd'] = round(usd, 5); return x
            err = 'bad reply: ' + t[:200]
        except urllib.error.HTTPError as e:
            err = f'HTTP {e.code}'
            if e.code == 402:
                with lock: state['stop'] = True
                return {'error': err}
        except Exception as e:
            err = str(e)[:200]
        time.sleep(4 + 4 * a)
    return {'error': err}


if __name__ == '__main__':
    plan = json.load(open(sys.argv[1])); OUT = sys.argv[2]; LOG = OUT + '.spend.log'
    res = json.load(open(OUT)) if os.path.exists(OUT) else {}
    if os.path.exists(LOG):
        state['spent'] = sum(json.loads(l)['usd'] for l in open(LOG) if l.strip())
    jobs = []
    for p in plan['jobs']:
        for m in p.get('models', MODELS):
            jid = f"{p['clip']}|all|{m}"
            if jid in res and 'error' not in res[jid]: continue
            jobs.append(dict(p, model=m, id=jid))
    random.Random(int(plan.get('seed', 1))).shuffle(jobs)
    print('jobs', len(jobs), 'spent so far', round(state['spent'], 4), 'budget', BUDGET, flush=True)
    tmp = tempfile.mkdtemp(prefix='vj_', dir=os.path.dirname(os.path.abspath(OUT)))
    try:
        b64s = {}
        for j in jobs:
            if j['clip'] not in b64s: b64s[j['clip']] = audio_b64(j['wav'], tmp, j['clip'])
        with cf.ThreadPoolExecutor(int(os.environ.get('THREADS', '6'))) as ex:
            fut = {ex.submit(work, j, b64s[j['clip']], LOG): j for j in jobs}
            for f in cf.as_completed(fut):
                j = fut[f]; r = f.result(); res[j['id']] = r
                print(j['id'], ('ERR ' + r['error']) if 'error' in r else 'ok', round(state['spent'], 4), flush=True)
                with lock: json.dump(res, open(OUT, 'w'), indent=1)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    json.dump(res, open(OUT, 'w'), indent=1)
    print('spent_usd_total', round(state['spent'], 4))
    if state['stop']: print('STOP: HTTP 402'); sys.exit(2)
