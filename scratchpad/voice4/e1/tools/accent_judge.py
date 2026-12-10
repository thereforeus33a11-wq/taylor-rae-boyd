"""Accent-only blind pre-screen (one judge model, one call per clip). Modelled on voicepick/judge3.py ask()/audio_b64().
Usage: python3 -I accent_judge.py <key.json: id -> {"wav": path, "text": exact text}> <out.json> [max_calls]
Env: MODEL (default gemini-4-neon), WORKERS (default 5). The judge is told the exact text, never the model or method.
HTTP 402 (out of credit) stops the run with no retry. The Venice key is injected by the network proxy; nothing here
reads or stores it."""
import json, base64, urllib.request, urllib.error, time, re, sys, os, shutil, subprocess, tempfile
import concurrent.futures as cf
MODEL = os.environ.get('MODEL', 'gemini-4-neon')
FEATS = ["Ah for I", "-in' for -ing", "pin/pen merger", "drawl glides/breaking", "none"]
PROMPT = """You are a dialectologist with a trained ear for American regional accents. Listen to this recording of one speaker. The exact text spoken is:
"{text}"

Judge only the ACCENT and the voice, not the audio quality or the acting. Be strict and honest: most speakers are not convincing natives.

Reply with JSON only:
{{"accent_heard": "one short phrase naming the accent you actually hear (e.g. General American, Midwestern, Appalachian, rural East Texas, put-on Southern...)",
"native_rural_texan": 1-10 (10 = a local from rural East Texas would never doubt she grew up there; 5 = some Southern colour but not convincing; 1 = clearly not: General American, another region, or a fake, put-on or cartoon accent),
"features": [zero or more of {feats}: only the ones you clearly hear],
"pitch": "low|low-mid|mid|mid-high|high",
"girlish": "yes|no" (little-girl, teen, bubbly or giggly),
"cartoon": "yes|no" (a put-on, exaggerated or caricatured accent: hillbilly honk, yee-haw, Southern belle),
"breathy": "yes|no" (breathy, whispery or sultry),
"gender": "female|male|unclear",
"age_estimate": a number in years,
"famous_person": "the name of a specific famous person this voice sounds like, or none",
"note": "one short sentence on what makes the accent convincing or not"}}"""
INT = ['native_rural_texan', 'age_estimate']


def audio_b64(path, tmp, name):
    out = os.path.join(tmp, re.sub(r'[^\w.-]', '_', name) + '_16000.wav')
    if subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le', out]).returncode == 0:
        path = out
    return base64.b64encode(open(path, 'rb').read()).decode()


class OutOfCredit(Exception): pass


def ask(prompt, b64):
    body = {'model': MODEL, 'messages': [{'role': 'user', 'content': [{'type': 'text', 'text': prompt},
            {'type': 'input_audio', 'input_audio': {'data': b64, 'format': 'wav'}}]}],
            'max_tokens': 3000, 'temperature': 0.3, 'venice_parameters': {'include_venice_system_prompt': False}}
    err = ''
    for a in range(3):
        try:
            r = urllib.request.Request('https://api.venice.ai/api/v1/chat/completions', data=json.dumps(body).encode(),
                                       headers={'Content-Type': 'application/json'})
            t = json.load(urllib.request.urlopen(r, timeout=240))['choices'][0]['message']['content'] or ''
            x = json.loads(re.search(r'\{[\s\S]*\}', t).group(0))
            for s in INT:
                try: x[s] = float(re.search(r'[\d.]+', str(x[s])).group(0))
                except Exception: pass
            if isinstance(x.get('native_rural_texan'), float) and 1 <= x['native_rural_texan'] <= 10:
                return x
            err = 'bad reply: ' + t[:120]
        except urllib.error.HTTPError as e:
            if e.code == 402: raise OutOfCredit('HTTP 402')
            err = f'HTTP {e.code}'
        except Exception as e:
            err = str(e)[:160]
        time.sleep(3 + 3 * a)
    return {'error': err}


def flags(x):
    return [k for k in ('girlish', 'cartoon', 'breathy') if str(x.get(k, '')).lower().startswith('y')]


def famous(x):
    f = str(x.get('famous_person', 'none')).strip().lower()
    return '' if f in ('', 'none', 'no', 'n/a', 'null', 'unknown', 'none.') or f.startswith('none') or f.startswith('no ') else x['famous_person']


if __name__ == '__main__':
    key, outp = json.load(open(sys.argv[1])), sys.argv[2]
    cap = int(sys.argv[3]) if len(sys.argv) > 3 else 30
    res = json.load(open(outp)) if os.path.exists(outp) else {}
    todo = [k for k in key if k not in res or 'error' in res[k]][:max(0, cap - sum(1 for v in res.values() if 'error' not in v))]
    tmp = tempfile.mkdtemp()
    print(f'{len(todo)} calls to {MODEL}', flush=True)
    stop = False
    with cf.ThreadPoolExecutor(int(os.environ.get('WORKERS', '5'))) as ex:
        fut = {ex.submit(ask, PROMPT.format(text=key[k]['text'], feats=json.dumps(FEATS)), audio_b64(key[k]['wav'], tmp, k)): k for k in todo}
        for f in cf.as_completed(fut):
            k = fut[f]
            try: res[k] = f.result()
            except OutOfCredit:
                print('HTTP 402: out of credit, stopping', flush=True); stop = True; ex.shutdown(cancel_futures=True); break
            x = res[k]
            print(k, x.get('native_rural_texan'), '|', x.get('accent_heard'), '|', x.get('features'), '| flags', flags(x),
                  '| pitch', x.get('pitch'), '| age', x.get('age_estimate'), '| famous', famous(x) or '-', x.get('error', ''), flush=True)
            json.dump(res, open(outp, 'w'), indent=1)
    json.dump(res, open(outp, 'w'), indent=1)
    print('ACCENT-JUDGE-DONE' + (' (402)' if stop else ''), flush=True)
