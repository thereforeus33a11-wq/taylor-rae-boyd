"""One cheap blind screening pass (voice7 screen_judge PROMPT/check/summary, one model, one rep) over the lineup samples.
Same request as vjudge_common.ask, but audio is encoded through a pipe (no temp files: the disk is nearly full) and the
token usage of every call is kept so the spend can be stated. The Venice key is injected by the proxy: never read here.
Usage: python -I judge_vctk.py <model> <out.json> <in_usd_per_M> <out_usd_per_M> wav..."""
import sys, os, json, base64, subprocess, urllib.request, urllib.error, time, re
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/tools')
from screen_judge import PROMPT, check, summary
from vjudge_common import OutOfCredit
import concurrent.futures as cf
model, OUT, pin, pout, wavs = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5:]
def b64(path):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-t', '45', '-c:a', 'pcm_s16le', '-f', 'wav', '-'],
                       capture_output=True, check=True)
    return base64.b64encode(r.stdout).decode()
def ask(b):
    body = {'model': model, 'messages': [{'role': 'user', 'content': [{'type': 'text', 'text': PROMPT},
            {'type': 'input_audio', 'input_audio': {'data': b, 'format': 'wav'}}]}],
            'max_tokens': 3000, 'temperature': 0.3, 'venice_parameters': {'include_venice_system_prompt': False}}
    usage = []; err = ''
    for a in range(3):
        try:
            rq = urllib.request.Request('https://api.venice.ai/api/v1/chat/completions', data=json.dumps(body).encode(),
                                        headers={'Content-Type': 'application/json'})
            j = json.load(urllib.request.urlopen(rq, timeout=240))
            usage.append(j.get('usage', {}))
            t = j['choices'][0]['message']['content'] or ''
            x = json.loads(re.search(r'\{[\s\S]*\}', t).group(0))
            if check(x):
                x['_usage'] = usage; return x
            err = 'bad reply: ' + t[:160]
        except urllib.error.HTTPError as e:
            if e.code == 402: raise OutOfCredit('HTTP 402')
            err = f'HTTP {e.code}'
        except Exception as e:
            err = str(e)[:160]
        time.sleep(3 + 3 * a)
    return {'error': err, '_usage': usage}
res = json.load(open(OUT)) if os.path.exists(OUT) else {}
with cf.ThreadPoolExecutor(4) as ex:
    jobs = {}
    for w in wavs:
        vid = os.path.basename(w)[:-4]; k = f'{vid}|{model}|0'
        if k in res and 'error' not in res[k]: continue
        jobs[k] = ex.submit(ask, b64(w))
    for k, f in jobs.items(): res[k] = f.result()
usd = 0.0
for k, x in res.items():
    for u in x.get('_usage', []) if isinstance(x, dict) else []:
        usd += u.get('prompt_tokens', 0) * pin / 1e6 + u.get('completion_tokens', 0) * pout / 1e6
for w in wavs:
    vid = os.path.basename(w)[:-4]; res[f'{vid}|summary'] = summary(res, vid)
    s = res[f'{vid}|summary']; print(vid, s.get('age'), s.get('accent_heard'), 'live', s.get('liveliness'), 'nat', s.get('natural_talking'),
                                       'q', s.get('recording_quality'), 'south', s.get('southern_us'), 'girlish', s.get('girlish_yes'), 'famous', s.get('famous'), '|', (s.get('voice') or [''])[0])
res['_spend_usd_est'] = round(usd, 4)
json.dump(res, open(OUT, 'w'), indent=1, ensure_ascii=False)
print('spend_usd_est', round(usd, 4))
