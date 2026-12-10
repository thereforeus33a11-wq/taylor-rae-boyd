"""One-model triage with the exact screen_judge.py prompt (voice7/tools), to spend the judge budget on more speakers.
python3 tools/triage.py <key.json> <out.json> [model]   (default model gemini-3-5-flash: it flagged every Southern clip in
the first batches). Results use screen_judge.py's key format "<id>|<model>|0", so running the full screen_judge.py on the
same out.json later re-uses these calls and only asks the other two models. Stops on HTTP 402."""
import json, sys, os, shutil, tempfile
import concurrent.futures as cf
TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'tools')
sys.path.insert(0, TOOLS)
from vjudge_common import OutOfCredit, audio_b64, ask
from screen_judge import PROMPT, check, MAXS

KEY, OUT = sys.argv[1], sys.argv[2]; M = sys.argv[3] if len(sys.argv) > 3 else 'gemini-3-5-flash'
key = json.load(open(KEY)); res = json.load(open(OUT)) if os.path.exists(OUT) else {}
tmp = tempfile.mkdtemp(prefix='triage_', dir=os.path.dirname(os.path.abspath(OUT))); stop = False; ncalls = 0
try:
    jobs = {}
    with cf.ThreadPoolExecutor(6) as ex:
        for vid, d in key.items():
            k = f'{vid}|{M}|0'
            if k in res and 'error' not in res[k]: continue
            jobs[k] = ex.submit(ask, M, PROMPT, audio_b64(d['wav'], tmp, vid, MAXS), check)
        for k, f in jobs.items():
            ncalls += 1
            try: res[k] = f.result()
            except OutOfCredit as e: res[k] = {'error': str(e)}; stop = True
finally:
    shutil.rmtree(tmp, ignore_errors=True)
json.dump(res, open(OUT, 'w'), indent=1, ensure_ascii=False)
for vid in key:
    x = res.get(f'{vid}|{M}|0', {})
    print(vid, x.get('southern_us'), x.get('native_rural_texan'), x.get('gender'), x.get('age'), x.get('speakers'),
          x.get('accent_heard'), x.get('famous_person'), x.get('error', ''))
print('calls', ncalls)
if stop: print('STOP: out of Venice credit (HTTP 402)'); sys.exit(2)
