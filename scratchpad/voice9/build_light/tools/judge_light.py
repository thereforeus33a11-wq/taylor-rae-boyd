"""voice9 build_light CHEAP SCREEN (not the full judging): REPS blind calls per clip (Venice gemini-3-5-flash), age + minor +
old flags (as voice8 verify_youth age_judge.py) plus Southern accent strength. Each call is independent and blind.
Uses the voice7 judge helper vjudge_common.audio_b64 (16 kHz mono wav, first MAXS s) and the same request
shape as vjudge_common.ask / voice8 screen listen_proxy.py, but records API usage so the spend can be stated.
The Venice key is injected by the network proxy: nothing here reads, prints or stores it.
HTTP 402 stops the run without retrying. Env BUDGET_USD caps the spend (default 0.30).
Usage: python -I age_judge.py key.json out.json    (key.json: {blind_id: audio_path}, any order)"""
import json, os, re, sys, time, tempfile, shutil, urllib.request, urllib.error

sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/tools')
from vjudge_common import audio_b64  # noqa: E402

MODEL = 'gemini-3-5-flash'
PRICE_IN, PRICE_OUT = 1.55e-6, 9.45e-6   # same pricing as voice8/screen/tools/listen_proxy.py
BUDGET = float(os.environ.get('BUDGET_USD', '0.45'))
REPS = int(os.environ.get('REPS', '3'))
MAXS = 30
BRACKETS = ['under 18', '18-20', '21-24', '25-29', '30-34', '35-44', '45+']
PROMPT = """You are a strict casting director. The role needs a woman who sounds like a YOUNG ADULT, about 21. Listen to this clip of one woman and judge ONLY what you hear. You know nothing about who she is. Ignore what she is saying and how good the reading is; judge the VOICE.

Answer:
- age_bracket: FORCED CHOICE, exactly one of "under 18", "18-20", "21-24", "25-29", "30-34", "35-44", "45+": how old does she SOUND?
- age_bracket_confidence: 1-5.
- age_years: your single best guess in years (number).
- could_be_under_18: yes or no (could a listener reasonably take her for a minor?).
- sounds_under_20: yes or no (does she sound like a teenager rather than a woman of 20 or more?).
- old_lady: yes or no (would a listener call this an older woman's voice, e.g. "an old lady voice"?).
- matronly: yes or no (sounds like a mature woman, a mother or teacher figure).
- narrator_like: yes or no (sounds like a professional narrator, newsreader or audiobook voice rather than a young woman talking).
- rasp: yes or no (raspy, gravelly, hoarse, croaky or strained voice quality).
- bright_light: 1-10 (1 = dark, heavy, low; 10 = bright, light, clear).
- young_adult_fit: 1-10 (how well the VOICE fits "a bright, lively woman of about 21").
- southern_us: 1-10, how clearly Southern US her accent is (1 = not at all, 10 = unmistakably Southern).
- accent_heard: one short phrase naming the accent.
- natural_talking: 1-10 (1 = robotic or stiff reading; 10 = exactly like a real person talking).
- famous_person: does she sound like a specific famous or widely recognised person (actor, singer, YouTuber, streamer, audiobook star, well-known TTS voice)? Give the name, or "none".
- one_line: one sentence on how old she sounds and why.

Reply with JSON only:
{"age_bracket":"...","age_bracket_confidence":1,"age_years":0,"could_be_under_18":"yes|no","sounds_under_20":"yes|no","old_lady":"yes|no","matronly":"yes|no","narrator_like":"yes|no","rasp":"yes|no","bright_light":1,"young_adult_fit":1,"southern_us":1,"accent_heard":"...","natural_talking":1,"famous_person":"name or none","one_line":"..."}"""


def ok(x):
    try:
        if str(x.get('age_bracket', '')).strip() not in BRACKETS: return False
        for k in ('bright_light', 'young_adult_fit', 'southern_us', 'natural_talking'):
            v = float(x[k]); x[k] = v
            if not 1 <= v <= 10: return False
        x['age_years'] = float(x['age_years'])
        for k in ('could_be_under_18', 'sounds_under_20', 'old_lady', 'matronly', 'narrator_like', 'rasp'):
            if str(x.get(k, '')).strip().lower()[:1] not in ('y', 'n'): return False
        return True
    except Exception:
        return False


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
    tmp = tempfile.mkdtemp(prefix='aj_', dir=os.path.dirname(os.path.abspath(OUT)))
    stop = False
    try:
        for vid0, path in key.items():
          if stop or spent >= BUDGET: break
          for rep in range(REPS):
            vid = f'{vid0}|{rep}'
            if vid in res and 'error' not in res[vid]: continue
            if spent >= BUDGET:
                print('budget reached', round(spent, 4)); break
            b64 = audio_b64(path, tmp, vid, MAXS)
            r = {'error': 'no reply'}
            for a in range(2):
                try:
                    j = call(b64)
                    u = j.get('usage') or {}
                    usd = u.get('prompt_tokens', 0) * PRICE_IN + u.get('completion_tokens', 0) * PRICE_OUT
                    spent += usd
                    with open(OUT + '.spend.log', 'a') as fh:
                        fh.write(json.dumps({'id': vid, 'attempt': a, 'usage': u, 'usd': round(usd, 6)}) + '\n')
                    t = j['choices'][0]['message']['content'] or ''
                    x = json.loads(re.search(r'\{[\s\S]*\}', t).group(0))
                    if ok(x):
                        r = x; r['_usd'] = round(usd, 5); r['_model'] = MODEL
                        break
                    r = {'error': 'bad reply: ' + t[:160], '_usd': round(usd, 5)}
                except urllib.error.HTTPError as e:
                    r = {'error': f'HTTP {e.code}'}
                    if e.code == 402:
                        stop = True; break
                except Exception as e:
                    r = {'error': str(e)[:160]}
                time.sleep(3 + 3 * a)
            res[vid] = r
            print(vid, json.dumps(r)[:400], flush=True)
            json.dump(res, open(OUT, 'w'), indent=1)
            if stop: break
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('spent_usd', round(spent, 4))
    if stop: print('STOP: HTTP 402'); sys.exit(2)
