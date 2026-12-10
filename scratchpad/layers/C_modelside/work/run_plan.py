"""Run a plan of Venice calls sequentially with this study's guards.
Guards: vimg status before EVERY call; stop if last_balance < 25; stop if this study's own spend + est > 2.00 USD.
Skips calls whose output exists. Appends each vimg result row to C_modelside/tests/costs.jsonl."""
import json, subprocess, sys, os
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
V = S + 'venice_help/turnaround/tools/vimg.py'
C = S + 'layers/C_modelside/'
LED = C + 'tests/costs.jsonl'
CAP = 2.00; FLOOR = 25.0
PRICE = {'seedream-v5-5-edit': {'1K': 0.0255, '2K': 0.051}, 'qwen-edit-uncensored': 0.04, 'wai-Illustrious': 0.01}
def est(m, extra):
    p = PRICE.get(m, 0.12)
    return p.get(extra.get('resolution', '1K'), 0.051) if isinstance(p, dict) else p
def mine():
    if not os.path.exists(LED): return 0.0
    return sum(json.loads(l).get('cost', 0) for l in open(LED) if l.strip() and json.loads(l).get('ok'))
def status():
    r = subprocess.run(['python3', V, 'status'], capture_output=True, text=True); return json.loads(r.stdout)
plan = json.load(open(sys.argv[1]))
for c in plan:
    if os.path.exists(c['out']): print('skip (exists)', c['id']); continue
    st = status(); bal = st.get('last_balance') or 0
    cost = est(c['model'], c.get('extra', {})); sp = mine()
    print(f"[{c['id']}] balance {bal:.2f}  study spend {sp:.3f}  next est {cost:.3f}", flush=True)
    if bal < FLOOR: print('STOP: balance below 25'); break
    if sp + cost > CAP: print('STOP: study cap 2.00'); break
    cmd = ['python3', V, c.get('cmd', 'edit'), '--model', c['model'], '--prompt-file', c['prompt'], '--out', c['out'], '--note', 'layers study C (NOT CANON): ' + c['id'], '--extra', json.dumps(c.get('extra', {}))]
    for im in c.get('images', []): cmd += ['--image', im]
    if c.get('neg'): cmd += ['--neg-file', c['neg']]
    r = subprocess.run(cmd, capture_output=True, text=True)
    lines = [l for l in r.stdout.splitlines() if l.startswith('{')]
    row = json.loads(lines[-1]) if lines else {'ok': False, 'err': (r.stdout + r.stderr)[-400:], 'cost': 0}
    row['id'] = c['id']; open(LED, 'a').write(json.dumps(row) + '\n')
    print(json.dumps({k: row.get(k) for k in ('id', 'ok', 'cost', 'secs', 'balance', 'blurred', 'violation', 'code', 'err')}), flush=True)
print('study spend now', round(mine(), 4))
