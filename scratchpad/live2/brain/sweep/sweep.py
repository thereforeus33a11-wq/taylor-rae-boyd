#!/usr/bin/env python3
"""Sampling sweep for the chosen brain: same harness as ../run.py (app settings), only temperature/top_p changed.
  python3 sweep.py OUT.json REPS MODEL TEMP TOP_P
"""
import json, os, sys, concurrent.futures as cf
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import run

out_path, reps, model, temp, top_p = sys.argv[1], int(sys.argv[2]), sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
_orig = run.body_for
def body_for(m, p, prefill=False):
    b = _orig(m, p, prefill); b['temperature'] = temp; b['top_p'] = top_p; return b
run.body_for = body_for
jobs = [(p, r) for p in run.PROMPTS for r in range(reps)]
res = json.load(open(out_path)) if os.path.exists(out_path) else {}
todo = [(p, r) for p, r in jobs if f"{model}|{p['id']}|{r}" not in res or res[f"{model}|{p['id']}|{r}"].get('error')]
with cf.ThreadPoolExecutor(8) as ex:
    futs = {ex.submit(run.call, model, p): (p, r) for p, r in todo}
    for f in cf.as_completed(futs):
        p, r = futs[f]; res[f"{model}|{p['id']}|{r}"] = f.result()
json.dump(res, open(out_path, 'w'), indent=1, ensure_ascii=False)
print(out_path, len(res), 'errors', sum(1 for v in res.values() if v.get('error')))
