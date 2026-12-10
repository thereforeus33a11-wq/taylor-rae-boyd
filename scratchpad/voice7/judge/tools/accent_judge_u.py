"""(judge-step copy: identical prompt and models; also stores the response token usage under _usage)\nAccent-only blind judge (modelled on voicepick/judge3.py's ask() and audio_b64()).
Usage: python accent_judge.py <key.json: blind id -> {"wav": path, "lines": [exact text, ...]}> <out.json>   (REPS env, default 1)
Each clip goes as 16 kHz mono wav to 3 Gemini audio models via Venice. The judge is told the exact words spoken and
nothing about how the clip was made. The Venice key is injected by the network proxy; nothing here reads or stores it.
Stops on HTTP 402 (out of credit) without retrying."""
import json, base64, urllib.request, urllib.error, time, re, sys, os, shutil, subprocess, tempfile
import concurrent.futures as cf

MODELS = ['gemini-3-5-flash', 'gemini-4-neon', 'gemini-3-1-pro-preview']
REPS = int(os.environ.get('REPS', '1'))
FEATS = ['Ah for I', "-in' for -ing", 'pin/pen merger', 'drawl glides/breaking', 'none']

PROMPT = """You are a dialect coach with a trained ear for American regional accents. Judge the ACCENT of the speaker in this clip, and only the accent (not the acting or the recording quality). Be strict and honest: report what you actually hear, not what the words suggest.

The speaker says exactly these lines, in order, about half a second apart:
{lines}

Answer:
- accent_heard: one short phrase naming the accent you actually hear (a US region, General American, another country, mixed, put-on...).
- native_rural_texan: 1-10, how believable this speaker is, to a local's ear, as someone born and raised in rural East Texas who talks the way she grew up talking (1 = clearly not: General American, another region, or a fake/put-on accent; 10 = unmistakably a native rural East Texan).
- features: which of these you actually hear in the clip (any number): "Ah for I" (I, my, time, ride said like Ah, mah, tahm, rahd), "-in' for -ing", "pin/pen merger" (ten said like tin), "drawl glides/breaking" (stressed vowels stretched into two-part glides, bad said like bay-ad), or "none".
- pitch: low, low-mid, mid, mid-high or high.
- girlish: yes or no (little-girl, childlike or giggly).
- cartoon: yes or no (an exaggerated, put-on or caricature accent).
- breathy: yes or no.
- age: your estimate of the speaker's age in years.
- famous_person: does the voice sound like a specific famous person? Their name, or "none".
- note: one sentence on what makes the accent sound native or not.

Reply with JSON only:
{{"accent_heard":"...","native_rural_texan":1-10,"features":["..."],"pitch":"low|low-mid|mid|mid-high|high","girlish":"yes|no","cartoon":"yes|no","breathy":"yes|no","age":0,"famous_person":"name or none","note":"..."}}"""


class OutOfCredit(Exception):
    pass


def audio_b64(path, tmp, name):
    out = os.path.join(tmp, re.sub(r'[^\w.-]', '_', name) + '_16000.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le', out],
                   check=True)
    return base64.b64encode(open(out, 'rb').read()).decode()


def ask(model, prompt, b64):
    body = {'model': model, 'messages': [{'role': 'user', 'content': [{'type': 'text', 'text': prompt},
            {'type': 'input_audio', 'input_audio': {'data': b64, 'format': 'wav'}}]}],
            'max_tokens': 3000, 'temperature': 0.3, 'venice_parameters': {'include_venice_system_prompt': False}}
    err = ''
    for a in range(3):
        try:
            r = urllib.request.Request('https://api.venice.ai/api/v1/chat/completions', data=json.dumps(body).encode(),
                                       headers={'Content-Type': 'application/json'})
            resp = json.load(urllib.request.urlopen(r, timeout=240))
            t = resp['choices'][0]['message']['content'] or ''
            x = json.loads(re.search(r'\{[\s\S]*\}', t).group(0))
            x['_usage'] = resp.get('usage')
            try: x['native_rural_texan'] = float(x['native_rural_texan'])
            except (KeyError, TypeError, ValueError): pass
            if isinstance(x.get('native_rural_texan'), float) and 1 <= x['native_rural_texan'] <= 10:
                return x
            err = 'bad score: ' + t[:120]
        except urllib.error.HTTPError as e:
            if e.code == 402:
                raise OutOfCredit('HTTP 402 from Venice: out of credit')
            err = f'HTTP {e.code}'
        except Exception as e:
            err = str(e)[:160]
        time.sleep(3 + 3 * a)
    return {'error': err}


def yes(v):
    return str(v).strip().lower().startswith('y')


def summary(res, vid):
    xs = [x for k, x in res.items() if k.startswith(vid + '|') and 'native_rural_texan' in x]
    if not xs: return {'n': 0}
    return {'n': len(xs), 'accent_avg': round(sum(x['native_rural_texan'] for x in xs) / len(xs), 2),
            'scores': [x['native_rural_texan'] for x in xs], 'cartoon_yes': sum(yes(x.get('cartoon')) for x in xs),
            'girlish_yes': sum(yes(x.get('girlish')) for x in xs), 'breathy_yes': sum(yes(x.get('breathy')) for x in xs),
            'famous': [x.get('famous_person') for x in xs if str(x.get('famous_person', 'none')).strip().lower() not in ('none', '', 'no')],
            'accent_heard': [x.get('accent_heard') for x in xs], 'features': [x.get('features') for x in xs],
            'pitch': [x.get('pitch') for x in xs], 'age': [x.get('age') for x in xs]}


if __name__ == '__main__':
    KEY, OUT = sys.argv[1], sys.argv[2]
    key = json.load(open(KEY))
    res = json.load(open(OUT)) if os.path.exists(OUT) else {}
    tmp = tempfile.mkdtemp(prefix='ajudge_', dir=os.path.dirname(os.path.abspath(OUT)))
    try:
        jobs = {}
        with cf.ThreadPoolExecutor(6) as ex:
            for vid, d in key.items():
                prompt = PROMPT.format(lines='\n'.join(f'{i + 1}. "{l}"' for i, l in enumerate(d['lines'])))
                b64 = audio_b64(d['wav'], tmp, vid)
                for m in MODELS:
                    for rep in range(REPS):
                        k = f'{vid}|{m}|{rep}'
                        if k in res and 'error' not in res[k]: continue
                        jobs[k] = ex.submit(ask, m, prompt, b64)
            for k, f in jobs.items():
                try:
                    res[k] = f.result()
                except OutOfCredit as e:
                    res[k] = {'error': str(e)}
                    print('STOP:', e)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for vid in key:
        res[f'{vid}|summary'] = summary(res, vid)
        print(vid, json.dumps(res[f'{vid}|summary'], ensure_ascii=False))
    json.dump(res, open(OUT, 'w'), indent=1, ensure_ascii=False)
