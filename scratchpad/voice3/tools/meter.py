"""Run voice2/blandness.py (as a module) on each audition's 7 per-line wavs; print and save BLAND, SPREAD, median F0.
Usage: <voice2 venv python> meter.py   -> voice3/meter.json, and adds 'meter' into unblind.json"""
import json, glob, sys
V2 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice2'
V3 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice3'
sys.path.insert(0, V2)
import blandness as b, parselmouth, numpy as np
unb = json.load(open(f'{V3}/unblind.json')); out = {}
for bid, u in sorted(unb.items(), key=lambda kv: kv[1]['audition']):
    fs = [f'{V3}/blind/{bid}_l{k}.wav' for k in range(7)]
    r = b.voice_report(bid, [parselmouth.Sound(f).convert_to_mono() for f in fs])
    g = r['agg']
    out[bid] = {'audition': u['audition'], 'f0_median_hz': round(g['f0_median_hz'], 1),
                'blandness': round(r['blandness'], 1), 'spread': round(r['spread'], 1),
                'per_line_f0_hz': [round(l['f0_median_hz']) for l in r['lines']],
                'taylor_out_of_band': {k: v for k, v in b.taylor_check(g).items() if v != 'ok'}}
    u['meter'] = out[bid]
    print(f"{bid} {u['audition']:<34} F0 {g['f0_median_hz']:5.0f} Hz  BLAND {r['blandness']:5.1f}  SPREAD {r['spread']:5.1f}  "
          f"lines {out[bid]['per_line_f0_hz']}", flush=True)
json.dump(out, open(f'{V3}/meter.json', 'w'), indent=1)
json.dump(unb, open(f'{V3}/unblind.json', 'w'), indent=1, ensure_ascii=False)
