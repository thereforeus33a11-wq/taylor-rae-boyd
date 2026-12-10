"""Run one vimg.py call (this job's copy: cap $4, floor $25, ledger chest_restore/spend.jsonl) and mirror the
ledger row into new_body/spend.jsonl, as the earlier builds did. Pre-checks the newest known balance in both ledgers."""
import sys, json, subprocess, os
CR = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/chest_restore/'
NB = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/spend.jsonl'
mine = CR + 'spend.jsonl'
def rows(p):
    out = []
    if os.path.exists(p):
        for l in open(p):
            try: out.append(json.loads(l))
            except Exception: pass
    return out
allr = [r for r in rows(NB) + rows(mine) if r.get('balance') is not None]
allr.sort(key=lambda r: r['t'])
bal = allr[-1]['balance'] if allr else None
spent = sum(r.get('cost', 0) for r in rows(mine) if r.get('ok'))
print('known balance', bal, 'this job spent', round(spent, 3))
if bal is not None and bal < 25.5: sys.exit('STOP: balance near floor')
n0 = len(rows(mine))
subprocess.run([sys.executable, CR + 'code/vimg.py'] + sys.argv[1:], check=False)
new = rows(mine)[n0:]
with open(NB, 'a') as f:
    for r in new:
        r = dict(r); r['job'] = 'chest_restore'; f.write(json.dumps(r) + '\n')
