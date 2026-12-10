"""From screen.json: (1) delete Ming takes of the deliverable variants that failed for clipping (they are re-rendered with
the quieter cut, same seed and settings); (2) write fill.json with the lines that have < 2 passing takes (cbx, vox now;
ming after its re-render). Usage: mkfill.py <teachers> <out.json> [delete_ming_clip]"""
import json, os, sys, re
sys.path.insert(0, '/workspace/taylor/voice7/build/pod')
from b7 import RES, TK
DELIV = ['hmod2', 'gmod2', 'ghblend', 'ghcblend', 'mixmod']
s = json.load(open(f'{RES}/screen.json')); T = sys.argv[1].split(','); out = {}
for v in DELIV:
    for t in T:
        r = s['variants'][v][t]
        if len(sys.argv) > 3 and t == 'ming':
            for k, f in r['fail_reasons'].items():
                if 'clip' in f and os.path.exists(f'{TK}/{k}'): os.remove(f'{TK}/{k}'); print('removed', k)
        else:
            if r['short_lines']: out.setdefault(v, {})[t] = r['short_lines']
json.dump(out, open(sys.argv[2], 'w'), indent=1); print(json.dumps(out))
