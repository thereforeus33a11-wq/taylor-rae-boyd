"""Re-add any missing meta.json entries (spoken text, seed, info) for takes that exist, from their job lists (after the
round-13 parallel-writer race in log_meta, fixed with a file lock). Usage: fixmeta13.py JOBS.json [...]"""
import json, os, sys
sys.path.insert(0, '/workspace/taylor/voice13/tools')
from c13 import *
n = 0
for jf in sys.argv[1:]:
    for j in json.load(open(jf)):
        if not os.path.exists(j['out']): continue
        d, k = os.path.dirname(j['out']), os.path.basename(j['out'])[:-4]
        m = json.load(open(f'{d}/meta.json')) if os.path.exists(f'{d}/meta.json') else {}
        if k not in m:
            rec = {a: b for a, b in j.items() if a != 'out'}; rec['meta_restored_from_job'] = True
            log_meta(d, k, rec); n += 1
print('FIXMETA-DONE', n, flush=True)
