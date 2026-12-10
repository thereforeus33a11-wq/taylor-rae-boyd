"""voice12 build_nat CHEAP SELF-SCREEN (not the judging): REPS blind calls per clip (Venice gemini-3-5-flash, as the round-11
build screen), asking the gate-4 gender questions, the teen question, the naturalness flags and the delivery read.
Audio via voice7 vjudge_common.audio_b64 (16 kHz mono wav, first MAXS s). The judge is told nothing about the source.
The Venice key is injected by the network proxy: nothing here reads, prints or stores it.
HTTP 402 stops the run. Env BUDGET_USD caps this run's spend (spend log OUT.spend.log; cumulative).
Usage: python -I vscreen12.py key.json out.json    (key.json: {blind_id: audio_path})"""
import json, os, re, sys, time, tempfile, shutil, urllib.request, urllib.error
import concurrent.futures as cf
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/tools')
from vjudge_common import audio_b64  # noqa: E402

MODEL = 'gemini-3-5-flash'
PRICE_IN, PRICE_OUT = 1.55e-6, 9.45e-6
BUDGET = float(os.environ.get('BUDGET_USD', '0.2'))
REPS = int(os.environ.get('REPS', '1'))
MAXS = float(os.environ.get('MAXS', '45'))
PROMPT = """You are a careful, strict listener. Listen to this clip of one speaker and judge ONLY the voice you hear. You know nothing about who this is. Ignore what is being said.

Answer:
- gender_read: exactly one of "man", "woman", "can't tell".
- bet: if you had to bet, exactly one of "man" or "woman".
- sure: how sure you are of that bet, an integer from 0 (pure guess) to 10 (certain).
- could_be_teenager: yes or no (could a listener reasonably take this speaker for a teenager or another minor?).
- robotic: yes or no (does the voice sound robotic or synthetic?).
- processed: yes or no (does it sound processed or pitch-shifted?).
- gruff: 0-10 (rough, husky, gravelly).
- smooth: 0-10 (smooth, honeyed).
- performed: 0-10 (the delivery sounds performed or put-on).
- southern: 0-10 (how Southern US the accent is).
- one_line: one sentence on what in the voice drove these answers.

Reply with JSON only:
{"gender_read":"...","bet":"...","sure":0,"could_be_teenager":"yes|no","robotic":"yes|no","processed":"yes|no","gruff":0,"smooth":0,"performed":0,"southern":0,"one_line":"..."}"""


def ok(x):
    try:
        for k in ('sure', 'gruff', 'smooth', 'performed', 'southern'):
            if not 0 <= float(x.get(k)) <= 10: return False
    except (TypeError, ValueError):
        return False
    return (str(x.get('gender_read', '')).strip().lower().replace('’', "'") in ('man', 'woman', "can't tell")
            and str(x.get('bet', '')).strip().lower() in ('man', 'woman')
            and all(str(x.get(k, '')).strip().lower()[:1] in ('y', 'n') for k in ('could_be_teenager', 'robotic', 'processed')))


def call(b64):
    body = {'model': MODEL, 'messages': [{'role': 'user', 'content': [{'type': 'text', 'text': PROMPT},
            {'type': 'input_audio', 'input_audio': {'data': b64, 'format': 'wav'}}]}],
            'max_tokens': 3000, 'temperature': 0.3, 'venice_parameters': {'include_venice_system_prompt': False}}
    req = urllib.request.Request('https://api.venice.ai/api/v1/chat/completions', data=json.dumps(body).encode(),
                                 headers={'Content-Type': 'application/json'})
    return json.load(urllib.request.urlopen(req, timeout=240))


if __name__ == '__main__':
    key = json.load(open(sys.argv[1])); OUT = sys.argv[2]
    res = json.load(open(OUT)) if os.path.exists(OUT) else {}
    spent = 0.0
    if os.path.exists(OUT + '.spend.log'):
        spent = sum(json.loads(l)['usd'] for l in open(OUT + '.spend.log') if l.strip())
    tmp = tempfile.mkdtemp(prefix='vs_', dir=os.path.dirname(os.path.abspath(OUT)))
    jobs = [(f'{v}|{r}', p) for r in range(REPS) for v, p in key.items() if not (f'{v}|{r}' in res and 'error' not in res[f'{v}|{r}'])]
    est = 0.011 * len(jobs)
    if spent + est > BUDGET:
        print('budget would be exceeded', round(spent, 4), round(est, 4), BUDGET); sys.exit(3)
    state = {'stop': False}

    def one(job):
        vid, path = job
        if state['stop']: return vid, {'error': 'stopped'}, 0.0
        b64 = audio_b64(path, tmp, vid, MAXS); usd_tot = 0.0; r = {'error': 'no reply'}
        for a in range(2):
            try:
                j = call(b64); u = j.get('usage') or {}
                usd = u.get('prompt_tokens', 0) * PRICE_IN + u.get('completion_tokens', 0) * PRICE_OUT; usd_tot += usd
                with open(OUT + '.spend.log', 'a') as fh:
                    fh.write(json.dumps({'id': vid, 'attempt': a, 'usage': u, 'usd': round(usd, 6)}) + '\n')
                t = j['choices'][0]['message']['content'] or ''
                x = json.loads(re.search(r'\{[\s\S]*\}', t).group(0))
                if ok(x):
                    r = x; r['_usd'] = round(usd, 5); r['_model'] = MODEL; break
                r = {'error': 'bad reply: ' + t[:160]}
            except urllib.error.HTTPError as e:
                r = {'error': f'HTTP {e.code}'}
                if e.code == 402: state['stop'] = True; break
            except Exception as e:
                r = {'error': str(e)[:160]}
            time.sleep(3 + 3 * a)
        return vid, r, usd_tot
    try:
        with cf.ThreadPoolExecutor(6) as ex:
            for vid, r, usd in ex.map(one, jobs):
                spent += usd; res[vid] = r
                print(vid, json.dumps(r)[:260], flush=True)
        json.dump(res, open(OUT, 'w'), indent=1)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('spent_usd_cumulative', round(spent, 4))
    if state['stop']: print('STOP: HTTP 402'); sys.exit(2)
