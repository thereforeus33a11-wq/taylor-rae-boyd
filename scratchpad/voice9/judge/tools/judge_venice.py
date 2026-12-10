"""voice9 JUDGE stage: blind Venice judging (Gemini audio models via Venice, the voice7 judge set).
Three question sets, each asked in 3 independent calls per clip (one per model, voice7 MODELS):
  age    : heard age, could be taken for a minor, sounds under 20, old lady / matronly / narrator / rasp, famous person
  accent : Southern US strength 0-10, real vs put-on, rural East Texas believability, famous person
  perf   : per-line emotion (the 10 test lines, words given, intended mood never given), per-line Southern 0-10,
           naturalness 0-10, liveliness 0-10, real-person 0-10, one voice throughout
Clips are random codes; this script never reads the unblind key. Jobs are shuffled. Audio = 16 kHz mono wav (voice7
vjudge_common.audio_b64). The Venice key is injected by the network proxy: nothing here reads, prints or stores it.
Spend is computed from the returned token usage and Venice's listed prices; env BUDGET_USD caps it. HTTP 402 stops.
Usage: python -I judge_venice.py plan.json out.json"""
import json, os, re, sys, time, random, tempfile, shutil, threading, urllib.request, urllib.error
import concurrent.futures as cf
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/tools')
from vjudge_common import MODELS, audio_b64  # noqa: E402

PRICE = {'gemini-3-5-flash': (1.55e-6, 9.45e-6), 'gemini-4-neon': (3.75e-6, 18.75e-6), 'gemini-3-1-pro-preview': (2.5e-6, 15e-6)}
BUDGET = float(os.environ.get('BUDGET_USD', '1.6'))
LABELS = ["warm and friendly", "teasing or flirtatious", "delighted or laughing", "irritated or exasperated", "firm or bossy",
          "lazy or drowsy", "confident and matter-of-fact", "soft and caring", "neutral or flat reading", "sad or wistful",
          "nervous or anxious", "seductive or sultry"]
BRACKETS = ['under 18', '18-20', '21-24', '25-29', '30-34', '35-44', '45+']
YN_AGE = ('could_be_under_18', 'sounds_under_20', 'old_lady', 'matronly', 'narrator_like', 'rasp')

P_AGE = """You are a strict, experienced casting director. Listen to this recording of one woman and judge ONLY her VOICE as you hear it. You know nothing about who she is or how the clip was made. Ignore what she says.

Answer:
- age_bracket: FORCED CHOICE, exactly one of "under 18", "18-20", "21-24", "25-29", "30-34", "35-44", "45+": how old does she SOUND?
- age_years: your single best guess in years (number).
- could_be_under_18: yes or no. Could a listener reasonably take her for a minor (under 18)?
- sounds_under_20: yes or no. Does she sound like a teenager rather than a woman of 20 or more?
- old_lady: yes or no. Would a listener call this an older woman's voice ("an old lady voice")?
- matronly: yes or no. Does she sound matronly: a mature woman, a mother or schoolteacher figure?
- narrator_like: yes or no. Does she sound like a professional narrator, newsreader or audiobook voice rather than a woman talking?
- rasp: yes or no. Is the voice raspy, gravelly, hoarse, croaky or strained?
- famous_person: does she sound like a specific famous or widely recognised person (actor, singer, presenter, YouTuber, well-known synthetic voice)? Give the name, or "none".
- one_line: one sentence on how old she sounds and why.

Reply with JSON only:
{"age_bracket":"...","age_years":0,"could_be_under_18":"yes|no","sounds_under_20":"yes|no","old_lady":"yes|no","matronly":"yes|no","narrator_like":"yes|no","rasp":"yes|no","famous_person":"name or none","one_line":"..."}"""

P_ACC = """You are a dialect coach who grew up in the rural American South and has worked with many Southern speakers. Listen to this recording of one woman and judge her ACCENT honestly and strictly. You know nothing about who she is or how the clip was made.

Answer:
- accent_heard: one short phrase naming the accent (a US region such as East Texas, Deep South, Louisiana, Appalachian; General American; another country; mixed...).
- southern_us: 0-10, how clearly Southern US her accent is (0 = not at all, 10 = unmistakably Southern).
- authenticity: FORCED CHOICE, "real" or "put-on". "real" = sounds like someone who actually grew up talking this way; "put-on" = an imitation, exaggerated, performed or inconsistent accent.
- authenticity_confidence: 1-5.
- native_rural_texan: 0-10, how believable she is, to a local's ear, as someone born and raised in rural East Texas.
- accent_consistency: 0-10, how steady the accent is from start to end (0 = comes and goes, 10 = steady throughout).
- famous_person: does she sound like a specific famous or widely recognised person? Give the name, or "none".
- one_line: one sentence on what makes the accent sound real or put-on.

Reply with JSON only:
{"accent_heard":"...","southern_us":0,"authenticity":"real|put-on","authenticity_confidence":1,"native_rural_texan":0,"accent_consistency":0,"famous_person":"name or none","one_line":"..."}"""

P_PERF = """Listen to this recording of one young woman saying ten short lines, one after another with short pauses, in this order:
{numbered}

Judge HOW she says each line (the voice and delivery, not the words). Be strict and honest. You know nothing about how the clip was made.

For each line 1-10 give:
- emotion: the ONE feeling you hear most, from exactly this list: {labels}.
- southern: 0-10, how Southern US the accent sounds on that line.

Then for the whole recording:
- naturalness: 0-10, audio naturalness (0 = synthetic artifacts, warble, robotic; 10 = indistinguishable from a real recording of a person).
- liveliness: 0-10 (0 = flat and monotone; 10 = vivid, varied, full of life).
- real_person: 0-10 (0 = a reader or a robot; 10 = exactly like a real person talking in the moment).
- one_voice: yes or no (the same speaker and the same voice throughout).
- famous_person: does she sound like a specific famous or widely recognised person? Give the name, or "none".

Reply with JSON only:
{{"lines":[{{"n":1,"emotion":"...","southern":0}}, ... 10 entries ...],"naturalness":0,"liveliness":0,"real_person":0,"one_voice":"yes|no","famous_person":"name or none"}}"""


def yn(v): return str(v).strip().lower()[:1] in ('y', 'n')


def numok(x, k, lo, hi):
    try:
        x[k] = float(x[k]); return lo <= x[k] <= hi
    except Exception:
        return False


def ok_age(x):
    return str(x.get('age_bracket', '')).strip() in BRACKETS and numok(x, 'age_years', 3, 99) and all(yn(x.get(k)) for k in YN_AGE)


def ok_acc(x):
    return (all(numok(x, k, 0, 10) for k in ('southern_us', 'native_rural_texan', 'accent_consistency'))
            and str(x.get('authenticity', '')).strip().lower() in ('real', 'put-on', 'put on'))


def ok_perf(x):
    try:
        L = x['lines']
        if len(L) != 10: return False
        for l in L:
            if str(l.get('emotion', '')).strip().lower() not in LABELS: return False
            if not numok(l, 'southern', 0, 10): return False
        return all(numok(x, k, 0, 10) for k in ('naturalness', 'liveliness', 'real_person'))
    except Exception:
        return False


def build_prompt(qset, job):
    if qset == 'age': return P_AGE, ok_age, 3000
    if qset == 'accent': return P_ACC, ok_acc, 3000
    num = '\n'.join(f'{i + 1}. "{t}"' for i, t in enumerate(job['texts']))
    return P_PERF.format(numbered=num, labels=', '.join(LABELS)), ok_perf, 8000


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
    usd = u.get('prompt_tokens', 0) * pi + u.get('completion_tokens', 0) * po
    with lock:
        state['spent'] += usd
        with open(logf, 'a') as fh:
            fh.write(json.dumps({'id': jid, 'model': model, 'usage': {k: u.get(k) for k in ('prompt_tokens', 'completion_tokens')}, 'usd': round(usd, 6)}) + '\n')
    return (j['choices'][0]['message']['content'] or ''), usd


def work(job, b64, logf):
    prompt, check, maxtok = build_prompt(job['set'], job)
    err = ''
    for a in range(3):
        with lock:
            if state['stop'] or state['spent'] >= BUDGET:
                return {'error': 'budget or stop'}
        try:
            t, usd = call(job['model'], prompt, b64, maxtok, f'{logf}', job['id'])
            m = re.search(r'\{[\s\S]*\}', t)
            x = json.loads(m.group(0)) if m else None
            if x is not None and check(x):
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
            jid = f"{p['clip']}|{p['set']}|{m}"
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
