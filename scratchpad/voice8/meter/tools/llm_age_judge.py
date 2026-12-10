"""Test whether a Venice audio LLM can sort the user's "old" set from young-adult voices with a forced-choice prompt.
Usage: python -I llm_age_judge.py <key.json: {id: {"wav": path, "truth": "young|old"}}> <out.json> <mode: plain|anchored> <model>
       env MAXS (test clip seconds, default 15), ANCHOR_S (default 8)
The Venice key is injected by the network proxy: nothing here reads, prints or stores it. Stops on HTTP 402.
Records token usage per call and prices it from the Venice model list."""
import json, sys, os, re, time, shutil, tempfile, urllib.request, urllib.error
import concurrent.futures as cf
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/tools')
from vjudge_common import OutOfCredit, audio_b64

MAXS = float(os.environ.get('MAXS', '15'))
ANCHOR_S = float(os.environ.get('ANCHOR_S', '8'))
ANCHORS = json.loads(os.environ.get('ANCHORS', '[]'))  # [{"wav":..., "label": "..."}]

PLAIN = """You are a strict casting director. Listen to the woman speaking in this clip and judge how old she SOUNDS (her voice, not her words).
Pick exactly one band:
- "18-24": clearly a young adult; bright, light, fresh voice, like a college student.
- "25-34": an adult woman, not clearly young.
- "35+": a mature or older woman (warm, settled, matronly or narrator-like, any rasp or heaviness of age).
Be strict: only answer "18-24" if she clearly sounds that young. Most adult voices are NOT 18-24.
Reply with JSON only: {"band":"18-24|25-34|35+","confidence":1-5,"why":"one short sentence"}"""

ANCH = """You are a strict casting director matching ONE listener's ear for voice age.
First you hear calibration examples, then the TEST clip (the last audio). Calibration:
{anchors}
Now judge only the TEST clip (the last audio): how old does the woman SOUND (voice, not words)?
Pick exactly one band:
- "18-24": as young and fresh as the young-adult example, or younger-sounding.
- "25-34": in between.
- "35+": as mature as the "old" example, or more.
Be strict: only answer "18-24" if she clearly sounds that young.
Reply with JSON only: {{"band":"18-24|25-34|35+","confidence":1-5,"why":"one short sentence"}}"""


def price(model):
    try:
        d = json.load(urllib.request.urlopen('https://api.venice.ai/api/v1/models?type=text', timeout=60))
        for m in d['data']:
            if m['id'] == model:
                p = m['model_spec']['pricing']
                return p['input']['usd'], p['output']['usd']
    except Exception:
        pass
    return None, None


def ask_multi(model, parts, check):
    body = {'model': model, 'messages': [{'role': 'user', 'content': parts}], 'max_tokens': 3000, 'temperature': 0.3,
            'venice_parameters': {'include_venice_system_prompt': False}}
    err, usage = '', {}
    for a in range(3):
        try:
            r = urllib.request.Request('https://api.venice.ai/api/v1/chat/completions', data=json.dumps(body).encode(),
                                       headers={'Content-Type': 'application/json'})
            resp = json.load(urllib.request.urlopen(r, timeout=240))
            u = resp.get('usage') or {}
            for k in ('prompt_tokens', 'completion_tokens'):
                usage[k] = usage.get(k, 0) + int(u.get(k) or 0)
            t = resp['choices'][0]['message']['content'] or ''
            x = json.loads(re.search(r'\{[\s\S]*\}', t).group(0))
            if check(x):
                x['usage'] = usage
                return x
            err = 'bad reply: ' + t[:160]
        except urllib.error.HTTPError as e:
            if e.code == 402:
                raise OutOfCredit('HTTP 402 from Venice: out of credit')
            err = f'HTTP {e.code}'
        except Exception as e:
            err = str(e)[:160]
        time.sleep(3 + 3 * a)
    return {'error': err, 'usage': usage}


def check(x):
    return str(x.get('band')) in ('18-24', '25-34', '35+')


if __name__ == '__main__':
    KEY, OUT, MODE, MODEL = sys.argv[1:5]
    key = json.load(open(KEY))
    res = json.load(open(OUT)) if os.path.exists(OUT) else {}
    tmp = tempfile.mkdtemp(prefix='ljudge_', dir=os.path.dirname(os.path.abspath(OUT)))
    pin, pout = price(MODEL)
    stop = False
    try:
        pre = []
        if MODE == 'anchored':
            lines = []
            for i, a in enumerate(ANCHORS):
                lines.append(f'- Audio {i + 1}: {a["label"]}')
                pre.append({'type': 'input_audio', 'input_audio': {'data': audio_b64(a['wav'], tmp, f'anchor{i}', ANCHOR_S), 'format': 'wav'}})
            prompt = ANCH.format(anchors='\n'.join(lines))
        else:
            prompt = PLAIN
        jobs = {}
        with cf.ThreadPoolExecutor(4) as ex:
            for vid, d in key.items():
                k = f'{vid}|{MODE}|{MODEL}'
                if k in res and 'error' not in res[k]:
                    continue
                b64 = audio_b64(d['wav'], tmp, vid, MAXS)
                parts = [{'type': 'text', 'text': prompt}] + pre + [{'type': 'input_audio', 'input_audio': {'data': b64, 'format': 'wav'}}]
                jobs[k] = ex.submit(ask_multi, MODEL, parts, check)
            for k, f in jobs.items():
                try:
                    res[k] = f.result()
                except OutOfCredit as e:
                    res[k] = {'error': str(e)}
                    stop = True
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    n = ok = 0
    usd = 0.0
    for vid, d in key.items():
        x = res.get(f'{vid}|{MODE}|{MODEL}', {})
        u = x.get('usage', {})
        if pin is not None:
            usd += u.get('prompt_tokens', 0) / 1e6 * pin + u.get('completion_tokens', 0) / 1e6 * pout
        if 'band' in x:
            n += 1
            pred = 'young' if x['band'] == '18-24' else 'old'
            ok += pred == d['truth']
            print(f"{vid:28s} truth={d['truth']:5s} band={x['band']:6s} conf={x.get('confidence')} {str(x.get('why'))[:90]}")
        else:
            print(vid, 'ERROR', x.get('error'))
    print(f'{MODE} {MODEL}: accuracy {ok}/{n}, est. cost {usd:.4f} USD')
    res[f'summary|{MODE}|{MODEL}'] = {'accuracy': [ok, n], 'usd_est': round(usd, 4), 'price_per_M': [pin, pout],
                                      'maxs': MAXS, 'anchors': ANCHORS if MODE == 'anchored' else []}
    json.dump(res, open(OUT, 'w'), indent=1)
    if stop:
        print('STOP: out of Venice credit (HTTP 402)')
        sys.exit(2)
