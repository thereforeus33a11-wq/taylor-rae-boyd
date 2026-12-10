"""voice11 build_lowher CHEAP SCREEN (not the full judging): REPS independent blind calls per clip to one Venice audio
model, asking only: man, woman or can't tell (plus the forced bet), how sure 0-10, and could the speaker be a teenager.
Copied from round 10's build_shift/tools/gender_screen.py; only the questions changed.
Same request shape and audio encoding as voice9 judge_light.py (vjudge_common.audio_b64: 16 kHz mono wav, first MAXS s).
The Venice key is injected by the network proxy: nothing here reads, prints or stores it.
HTTP 402 stops the run without retrying. Env BUDGET_USD caps the spend (default 0.2).
Usage: python -I lh_screen.py key.json out.json    (key.json: {blind_id: audio_path})"""
import json, os, re, sys, time, tempfile, shutil, urllib.request, urllib.error

sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/tools')
from vjudge_common import audio_b64  # noqa: E402

MODEL = 'gemini-3-5-flash'
PRICE_IN, PRICE_OUT = 1.55e-6, 9.45e-6   # as voice9 judge_light.py
BUDGET = float(os.environ.get('BUDGET_USD', '0.2'))
REPS = int(os.environ.get('REPS', '3'))
MAXS = 30
GENDERS = ['man', 'woman', "can't tell"]
PROMPT = """You are a careful casting assistant. Listen to this clip of one speaker and judge ONLY the voice you hear. You know nothing about who the speaker is. Ignore the words and the quality of the reading.

Answer:
- gender_read: exactly one of "man", "woman", "can't tell": how does the speaker's voice read to a typical listener?
- bet: if you had to bet, "man" or "woman"?
- sure: how sure are you of that bet, 0-10 (0 = a pure guess, 10 = certain)?
- could_be_teenager: yes or no (could a listener reasonably take this speaker for a teenager, under 18?).
- one_line: one sentence on why.

Reply with JSON only:
{"gender_read":"...","bet":"man|woman","sure":0,"could_be_teenager":"yes|no","one_line":"..."}"""


def ok(x):
    try:
        g = str(x.get('gender_read', '')).strip().lower().replace('cannot tell', "can't tell").replace('can’t tell', "can't tell")
        if g not in GENDERS: return False
        x['gender_read'] = g
        if str(x.get('bet', '')).strip().lower() not in ('man', 'woman'): return False
        x['bet'] = str(x['bet']).strip().lower(); x['sure'] = float(x['sure'])
        if not 0 <= x['sure'] <= 10: return False
        return str(x.get('could_be_teenager', '')).strip().lower()[:1] in ('y', 'n')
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
    tmp = tempfile.mkdtemp(prefix='gs_', dir=os.path.dirname(os.path.abspath(OUT)))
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
                            r = x; r['_usd'] = round(usd, 5)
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
                print(vid, json.dumps(r)[:300], flush=True)
                json.dump(res, open(OUT, 'w'), indent=1)
                if stop: break
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('spent_usd', round(spent, 4))
    if stop: print('STOP: HTTP 402'); sys.exit(2)
