"""Cheap one-model PRE-screen (decides only what goes to the full 3-model screen_judge.py).
Usage: python prescreen_lite.py <key.json: id -> {"wav": path}> <out.json>   (env MODEL default gemini-3-5-flash-lite, MAXS 20)
Tracks real cost from the reply's usage block and Venice list prices. The Venice key is injected by the proxy:
nothing here reads, prints or stores it. HTTP 402 stops the run."""
import json, sys, os, re, time, base64, subprocess, tempfile, shutil, urllib.request, urllib.error
import concurrent.futures as cf

MODEL = os.environ.get('MODEL', 'gemini-3-5-flash-lite')
MAXS = float(os.environ.get('MAXS', '20'))
PRICE = {'gemini-3-5-flash-lite': (0.375, 3.125), 'gemini-3-flash-preview': (0.7, 3.75), 'gemini-3-5-flash': (1.55, 9.45)}
PROMPT = """You are a dialect coach. Listen to this recording and describe the main speaker's voice honestly. Reply with JSON only:
{"speakers": number of different people speaking, "gender": "female|male|unclear", "age": estimated years,
 "accent_heard": "short phrase (US region such as Texas, Deep South, Appalachian; General American; another country; put-on)",
 "southern_us": 1-10 (how clearly Southern US the accent is; 1 = not at all), "liveliness": 1-10 (1 = flat monotone, 10 = vivid)}"""


class OutOfCredit(Exception):
    pass


def b64(path, tmp, name):
    out = os.path.join(tmp, re.sub(r'[^\w.-]', '_', name) + '.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-ac', '1', '-ar', '16000', '-t', str(MAXS), out], check=True)
    return base64.b64encode(open(out, 'rb').read()).decode()


def ask(data):
    body = {'model': MODEL, 'messages': [{'role': 'user', 'content': [{'type': 'text', 'text': PROMPT},
            {'type': 'input_audio', 'input_audio': {'data': data, 'format': 'wav'}}]}],
            'max_tokens': 1500, 'temperature': 0.2, 'venice_parameters': {'include_venice_system_prompt': False}}
    err, cost = '', 0.0
    for a in range(3):
        try:
            r = urllib.request.Request('https://api.venice.ai/api/v1/chat/completions', data=json.dumps(body).encode(),
                                       headers={'Content-Type': 'application/json'})
            j = json.load(urllib.request.urlopen(r, timeout=180))
            u = j.get('usage', {}); pi, po = PRICE.get(MODEL, (2, 10))
            cost += (u.get('prompt_tokens', 0) * pi + u.get('completion_tokens', 0) * po) / 1e6
            t = j['choices'][0]['message']['content'] or ''
            x = json.loads(re.search(r'\{[\s\S]*\}', t).group(0))
            x['southern_us'] = float(x['southern_us']); x['liveliness'] = float(x['liveliness'])
            x['_cost'] = round(cost, 6)
            return x
        except urllib.error.HTTPError as e:
            if e.code == 402: raise OutOfCredit('HTTP 402')
            err = f'HTTP {e.code}'
        except Exception as e:
            err = str(e)[:160]
        time.sleep(2 + 2 * a)
    return {'error': err, '_cost': round(cost, 6)}


if __name__ == '__main__':
    key = json.load(open(sys.argv[1])); outp = sys.argv[2]
    res = json.load(open(outp)) if os.path.exists(outp) else {}
    tmp = tempfile.mkdtemp(prefix='pre_', dir=os.path.dirname(os.path.abspath(outp)))
    stop = False
    try:
        with cf.ThreadPoolExecutor(8) as ex:
            jobs = {k: ex.submit(ask, b64(d['wav'], tmp, k)) for k, d in key.items() if k not in res or 'error' in res[k]}
            for k, f in jobs.items():
                try: res[k] = f.result()
                except OutOfCredit:
                    res[k] = {'error': 'HTTP 402'}; stop = True
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    json.dump(res, open(outp, 'w'), indent=1)
    tot = sum(v.get('_cost', 0) for v in res.values())
    for k in key:
        v = res.get(k, {})
        print(k, v.get('gender'), v.get('age'), v.get('southern_us'), v.get('liveliness'), v.get('speakers'), str(v.get('accent_heard'))[:40], v.get('error', ''))
    print('TOTAL_COST_USD', round(tot, 4), 'calls', len(res))
    if stop: print('STOP: HTTP 402'); sys.exit(2)
