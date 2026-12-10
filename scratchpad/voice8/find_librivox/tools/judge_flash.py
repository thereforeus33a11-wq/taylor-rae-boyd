"""Run the voice7 blind screen judge PROMPT with gemini-3-5-flash only (1 call per sample). Key never read/printed here.
python -I -B judge_flash.py key.json out.json"""
import sys, os, json, shutil, tempfile
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/tools')
from vjudge_common import audio_b64, ask, OutOfCredit
from screen_judge import PROMPT, check, summary
M = 'gemini-3-5-flash'
KEY, OUT = sys.argv[1], sys.argv[2]
key = json.load(open(KEY)); res = json.load(open(OUT)) if os.path.exists(OUT) else {}
tmp = tempfile.mkdtemp(prefix='jf_', dir=os.path.dirname(os.path.abspath(OUT))); n = 0
try:
    for vid, d in key.items():
        k = f'{vid}|{M}|0'
        if k in res and 'error' not in res[k]: continue
        b64 = audio_b64(d['wav'], tmp, vid, 45)
        try: res[k] = ask(M, PROMPT, b64, check); n += 1
        except OutOfCredit as e: res[k] = {'error': str(e)}; break
        finally:
            for f in os.listdir(tmp): os.remove(os.path.join(tmp, f))
        res[f'{vid}|summary'] = summary(res, vid)
        print(vid, json.dumps(res[k]), flush=True)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
json.dump(res, open(OUT, 'w'), indent=1); print('calls made', n)
