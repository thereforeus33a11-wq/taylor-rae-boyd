"""Shared helpers for the voice7 judges (modelled on voice4/e2a/tools/accent_judge.py).
Gemini audio models via Venice. The Venice key is injected by the network proxy: nothing here reads, prints or stores it.
HTTP 402 (out of credit) raises OutOfCredit and is never retried."""
import json, base64, urllib.request, urllib.error, time, re, os, subprocess

MODELS = ['gemini-3-5-flash', 'gemini-4-neon', 'gemini-3-1-pro-preview']


class OutOfCredit(Exception):
    pass


def audio_b64(path, tmp, name, max_s=None):
    out = os.path.join(tmp, re.sub(r'[^\w.-]', '_', name) + '_16000.wav')
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', path, '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le']
    if max_s: cmd += ['-t', str(max_s)]
    subprocess.run(cmd + [out], check=True)
    return base64.b64encode(open(out, 'rb').read()).decode()


def ask(model, prompt, b64, check):
    """check(dict) -> True if the reply is usable."""
    body = {'model': model, 'messages': [{'role': 'user', 'content': [{'type': 'text', 'text': prompt},
            {'type': 'input_audio', 'input_audio': {'data': b64, 'format': 'wav'}}]}],
            'max_tokens': 3000, 'temperature': 0.3, 'venice_parameters': {'include_venice_system_prompt': False}}
    err = ''
    for a in range(3):
        try:
            r = urllib.request.Request('https://api.venice.ai/api/v1/chat/completions', data=json.dumps(body).encode(),
                                       headers={'Content-Type': 'application/json'})
            t = json.load(urllib.request.urlopen(r, timeout=240))['choices'][0]['message']['content'] or ''
            x = json.loads(re.search(r'\{[\s\S]*\}', t).group(0))
            if check(x):
                return x
            err = 'bad reply: ' + t[:160]
        except urllib.error.HTTPError as e:
            if e.code == 402:
                raise OutOfCredit('HTTP 402 from Venice: out of credit')
            err = f'HTTP {e.code}'
        except Exception as e:
            err = str(e)[:160]
        time.sleep(3 + 3 * a)
    return {'error': err}


def num(x, k, lo=1, hi=10):
    try:
        x[k] = float(x[k]); return lo <= x[k] <= hi
    except (KeyError, TypeError, ValueError):
        return False


def yes(v):
    return str(v).strip().lower().startswith('y')


def famous(xs):
    return [x.get('famous_person') for x in xs
            if str(x.get('famous_person', 'none')).strip().lower() not in ('none', '', 'no', 'n/a')]


def avg(xs, k):
    v = [x[k] for x in xs if isinstance(x.get(k), (int, float))]
    return round(sum(v) / len(v), 2) if v else None
