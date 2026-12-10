"""Targeted possibly-minor check: one blind call per sample (and model), asking only about age.
python -I -B minor_check.py <key.json> <out.json> <model> [ids,comma,separated]"""
import sys, os, json, shutil, tempfile
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/tools')
from vjudge_common import audio_b64, ask, OutOfCredit
PROMPT = """Listen to this recording of one speaker. Judge only the speaker's age from the voice, honestly and strictly.
Answer with JSON only:
{"age_low": <youngest plausible age in years>, "age_high": <oldest plausible age in years>, "age_best": <best estimate>,
 "could_be_under_18": "yes|no", "under_18_confidence": <1-10, how confident you are that the speaker is UNDER 18; 1 = surely an adult>,
 "sounds_childlike": "yes|no" (like a child or young teenager), "why": "<one short sentence>"}"""
def check(x):
    try: return all(k in x for k in ('age_low', 'age_best', 'could_be_under_18', 'under_18_confidence'))
    except Exception: return False
KEY, OUT, M = sys.argv[1], sys.argv[2], sys.argv[3]
only = set(sys.argv[4].split(',')) if len(sys.argv) > 4 else None
key = json.load(open(KEY)); res = json.load(open(OUT)) if os.path.exists(OUT) else {}
tmp = tempfile.mkdtemp(prefix='mc_', dir=os.path.dirname(os.path.abspath(OUT))); n = 0
try:
    for vid, d in key.items():
        if only and vid not in only: continue
        k = f'{vid}|{M}'
        if k in res and 'error' not in res[k]: continue
        b64 = audio_b64(d['wav'], tmp, vid, 45)
        try: res[k] = ask(M, PROMPT, b64, check); n += 1
        except OutOfCredit as e: res[k] = {'error': str(e)}; break
        finally:
            for f in os.listdir(tmp): os.remove(os.path.join(tmp, f))
        print(vid, M, json.dumps(res[k]), flush=True)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
json.dump(res, open(OUT, 'w'), indent=1); print('calls made', n)
