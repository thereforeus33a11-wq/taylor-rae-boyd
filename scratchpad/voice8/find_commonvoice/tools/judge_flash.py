"""One blind call per sample to gemini-3-5-flash via Venice, with the voice7 screen_judge PROMPT, for the
possibly-minor and famous-person checks (age guesses are logged but NOT trusted). Uses voice7/tools/vjudge_common.py
(the Venice key is injected by the proxy; nothing here reads, prints or stores it). Stops on HTTP 402.
python -I -B judge_flash.py <key.json: id -> {"wav": path}> <out.json>"""
import sys, os, json, shutil, tempfile
T7 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/tools'
sys.path.insert(0, T7)
from vjudge_common import audio_b64, ask, OutOfCredit
import screen_judge as sj
KEY, OUT = sys.argv[1], sys.argv[2]
key = json.load(open(KEY)); res = json.load(open(OUT)) if os.path.exists(OUT) else {}
tmp = tempfile.mkdtemp(prefix='fj_', dir=os.path.dirname(os.path.abspath(OUT)))
n = 0
try:
    for vid, d in key.items():
        k = f'{vid}|gemini-3-5-flash|0'
        if k in res and 'error' not in res[k]: continue
        b64 = audio_b64(d['wav'], tmp, vid, 45)
        try:
            res[k] = ask('gemini-3-5-flash', sj.PROMPT, b64, sj.check); n += 1
        except OutOfCredit as e:
            res[k] = {'error': str(e)}; break
        finally:
            for f in os.listdir(tmp): os.remove(os.path.join(tmp, f))
        print(vid, json.dumps({x: res[k].get(x) for x in ('speakers', 'gender', 'age', 'accent_heard', 'southern_us', 'liveliness',
                                                          'natural_talking', 'recording_quality', 'girlish', 'famous_person', 'voice_description', 'error')}), flush=True)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
json.dump(res, open(OUT, 'w'), indent=1)
print('calls made', n)
