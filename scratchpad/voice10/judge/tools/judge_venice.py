"""voice10 JUDGE stage: blind Venice judging (the voice7 judge set: three audio models via Venice, voice7 MODELS).
Question sets, each asked in 3 independent calls per clip (one per model):
  voice  : gender read (forced choice), heard age, could be a teenager/minor, sounds old, narrator, heavy rasp, robotic,
           processed/pitch-shifted, famous person. Words are NOT given (judge the voice only).
  accent : Southern US strength 0-10, real vs put-on, rural East Texas believability, consistency, famous person.
  perf   : per-line emotion (words given, intended mood never given), per-line Southern 0-10, naturalness, liveliness,
           real person, one voice throughout, famous person.
Every prompt is gender-neutral ("one speaker"). Clips are random codes; this script never reads the unblind key.
Jobs are shuffled. Audio = 16 kHz mono wav (voice7 vjudge_common.audio_b64). The Venice key is injected by the network
proxy: nothing here reads, prints or stores it. Spend is computed from returned token usage at Venice's listed prices;
env BUDGET_USD caps the cumulative spend in OUT.spend.log. HTTP 402 stops at once.
Usage: python -I judge_venice.py plan.json out.json"""
import json, os, re, sys, time, random, tempfile, shutil, threading, urllib.request, urllib.error
import concurrent.futures as cf
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/tools')
from vjudge_common import MODELS, audio_b64  # noqa: E402

PRICE = {'gemini-3-5-flash': (1.55e-6, 9.45e-6), 'gemini-4-neon': (3.75e-6, 18.75e-6), 'gemini-3-1-pro-preview': (2.5e-6, 15e-6)}
BUDGET = float(os.environ.get('BUDGET_USD', '1.9'))
LABELS = ["warm and friendly", "teasing or flirtatious", "delighted or laughing", "irritated or exasperated", "firm or bossy",
          "lazy or drowsy", "confident and matter-of-fact", "soft and caring", "neutral or flat reading", "sad or wistful",
          "nervous or anxious", "seductive or sultry"]
GENDERS = ['man', 'woman', 'androgynous, leaning male', 'androgynous, leaning female', 'boy (under 18)', 'girl (under 18)']
BRACKETS = ['under 18', '18-20', '21-24', '25-29', '30-34', '35-44', '45+']
YN_VOICE = ('could_be_teen_or_minor', 'sounds_old', 'narrator_like', 'heavy_rasp', 'robotic', 'processed_or_pitch_shifted')

P_VOICE = """You are a strict, experienced casting director. Listen to this recording of one speaker and judge ONLY the VOICE as you hear it. You know nothing about who the speaker is or how the clip was made. Ignore what is said.

Answer:
- gender_read: FORCED CHOICE, exactly one of "man", "woman", "androgynous, leaning male", "androgynous, leaning female", "boy (under 18)", "girl (under 18)": who does this voice sound like?
- gender_confidence: 1-5.
- age_bracket: FORCED CHOICE, exactly one of "under 18", "18-20", "21-24", "25-29", "30-34", "35-44", "45+": how old does the speaker SOUND?
- age_years: your single best guess in years (number).
- could_be_teen_or_minor: yes or no. Could a listener reasonably take this speaker for a minor (a teenage boy or girl under 18)?
- sounds_old: yes or no. Would a listener call this an older person's voice (middle-aged or older)?
- narrator_like: yes or no. Does it sound like a professional narrator, newsreader or audiobook voice rather than a person talking?
- heavy_rasp: yes or no. Is the voice heavily raspy, gravelly, hoarse or croaky?
- robotic: yes or no. Does it sound robotic, synthetic or machine-made?
- processed_or_pitch_shifted: yes or no. Does it sound processed or pitch-shifted (a voice changer, unnatural resonance, a voice moved up or down in pitch)?
- famous_person: does the speaker sound like a specific famous or widely recognised person (actor, singer, presenter, YouTuber, well-known synthetic voice)? Give the name, or "none".
- one_line: one sentence on who you hear (gender and age) and why.

Reply with JSON only:
{"gender_read":"...","gender_confidence":1,"age_bracket":"...","age_years":0,"could_be_teen_or_minor":"yes|no","sounds_old":"yes|no","narrator_like":"yes|no","heavy_rasp":"yes|no","robotic":"yes|no","processed_or_pitch_shifted":"yes|no","famous_person":"name or none","one_line":"..."}"""

P_ACC = """You are a dialect coach who grew up in the rural American South and has worked with many Southern speakers. Listen to this recording of one speaker and judge the ACCENT honestly and strictly. You know nothing about who the speaker is or how the clip was made.

Answer:
- accent_heard: one short phrase naming the accent (a US region such as East Texas, Deep South, Louisiana, Appalachian; General American; another country; mixed...).
- southern_us: 0-10, how clearly Southern US the accent is (0 = not at all, 10 = unmistakably Southern).
- authenticity: FORCED CHOICE, "real" or "put-on". "real" = sounds like someone who actually grew up talking this way; "put-on" = an imitation, exaggerated, performed or inconsistent accent.
- authenticity_confidence: 1-5.
- native_rural_texan: 0-10, how believable the speaker is, to a local's ear, as someone born and raised in rural East Texas.
- accent_consistency: 0-10, how steady the accent is from start to end (0 = comes and goes, 10 = steady throughout).
- famous_person: does the speaker sound like a specific famous or widely recognised person? Give the name, or "none".
- one_line: one sentence on what makes the accent sound real or put-on.

Reply with JSON only:
{"accent_heard":"...","southern_us":0,"authenticity":"real|put-on","authenticity_confidence":1,"native_rural_texan":0,"accent_consistency":0,"famous_person":"name or none","one_line":"..."}"""

P_PERF = """Listen to this recording of one speaker saying {n} short lines, one after another with short pauses, in this order:
{numbered}

Judge HOW each line is said (the voice and delivery, not the words). Be strict and honest. You know nothing about how the clip was made.

For each line 1-{n} give:
- emotion: the ONE feeling you hear most, from exactly this list: {labels}.
- southern: 0-10, how Southern US the accent sounds on that line.

Then for the whole recording:
- naturalness: 0-10, audio naturalness (0 = synthetic artifacts, warble, robotic; 10 = indistinguishable from a real recording of a person).
- liveliness: 0-10 (0 = flat and monotone; 10 = vivid, varied, full of life).
- real_person: 0-10 (0 = a reader or a robot; 10 = exactly like a real person talking in the moment).
- one_voice: yes or no (the same speaker and the same voice throughout).
- famous_person: does the speaker sound like a specific famous or widely recognised person? Give the name, or "none".

Reply with JSON only:
{{"lines":[{{"n":1,"emotion":"...","southern":0}}, ... {n} entries ...],"naturalness":0,"liveliness":0,"real_person":0,"one_voice":"yes|no","famous_person":"name or none"}}"""


def yn(v): return str(v).strip().lower()[:1] in ('y', 'n')


def numok(x, k, lo, hi):
    try:
        x[k] = float(x[k]); return lo <= x[k] <= hi
    except Exception:
        return False


def ok_voice(x):
    return (str(x.get('gender_read', '')).strip().lower() in GENDERS and str(x.get('age_bracket', '')).strip() in BRACKETS
            and numok(x, 'age_years', 3, 99) and all(yn(x.get(k)) for k in YN_VOICE))


def ok_acc(x):
    return (all(numok(x, k, 0, 10) for k in ('southern_us', 'native_rural_texan', 'accent_consistency'))
            and str(x.get('authenticity', '')).strip().lower() in ('real', 'put-on', 'put on'))


def ok_perf_n(n):
    def ok(x):
        try:
            L = x['lines']
            if len(L) != n: return False
            for l in L:
                if str(l.get('emotion', '')).strip().lower() not in LABELS: return False
                if not numok(l, 'southern', 0, 10): return False
            return all(numok(x, k, 0, 10) for k in ('naturalness', 'liveliness', 'real_person'))
        except Exception:
            return False
    return ok


def build_prompt(qset, job):
    if qset == 'voice': return P_VOICE, ok_voice, 3000
    if qset == 'accent': return P_ACC, ok_acc, 3000
    n = len(job['texts'])
    num = '\n'.join(f'{i + 1}. "{t}"' for i, t in enumerate(job['texts']))
    return P_PERF.format(n=n, numbered=num, labels=', '.join(LABELS)), ok_perf_n(n), 8000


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
    prompt, check, maxtok = build_prompt(job['set'], job)
    err = ''
    for a in range(3):
        with lock:
            if state['stop'] or state['spent'] >= BUDGET:
                return {'error': 'budget or stop'}
        try:
            t, usd = call(job['model'], prompt, b64, maxtok, logf, job['id'])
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
