"""One-model blind screen of the final samples with the voice7 screen_judge prompt (Venice gemini-3-5-flash only).
Purpose: second check for one speaker only, gender, and "sounds like a famous person"; accent/liveliness as a bonus.
Age guesses are recorded but NOT trusted (METER.md). Keeps the API usage numbers so spend can be stated.
The API key is added by the proxy; this script never reads or prints one.
Usage: judge_flash.py out.json wav [wav ...]"""
import json, os, re, sys, tempfile, shutil, time, urllib.request, urllib.error
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/tools')
sys.dont_write_bytecode = True
from vjudge_common import audio_b64  # noqa: E402
from screen_judge import PROMPT  # noqa: E402

MODEL = 'gemini-3-5-flash'
out = sys.argv[1]
res = json.load(open(out)) if os.path.exists(out) else {}
tmp = tempfile.mkdtemp(prefix='jf_', dir=os.path.dirname(os.path.abspath(out)))
try:
    for w in sys.argv[2:]:
        vid = os.path.splitext(os.path.basename(w))[0]
        if vid in res and 'error' not in res[vid]:
            continue
        b64 = audio_b64(w, tmp, vid, 45)
        body = {'model': MODEL, 'messages': [{'role': 'user', 'content': [{'type': 'text', 'text': PROMPT},
                {'type': 'input_audio', 'input_audio': {'data': b64, 'format': 'wav'}}]}],
                'max_tokens': 3000, 'temperature': 0.3, 'venice_parameters': {'include_venice_system_prompt': False}}
        r = {'error': 'no reply'}
        for a in range(3):
            try:
                req = urllib.request.Request('https://api.venice.ai/api/v1/chat/completions', data=json.dumps(body).encode(),
                                             headers={'Content-Type': 'application/json'})
                j = json.load(urllib.request.urlopen(req, timeout=240))
                t = j['choices'][0]['message']['content'] or ''
                r = json.loads(re.search(r'\{[\s\S]*\}', t).group(0))
                r['_usage'] = j.get('usage')
                r['_model'] = MODEL
                break
            except urllib.error.HTTPError as e:
                r = {'error': f'HTTP {e.code}'}
                if e.code == 402:
                    break
            except Exception as e:
                r = {'error': str(e)[:160]}
            time.sleep(3 + 3 * a)
        res[vid] = r
        print(vid, json.dumps(r)[:400], flush=True)
        json.dump(res, open(out, 'w'), indent=1)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
