"""vguard.py: job spend guard around vimg.py (Venice image helper).

usage: python3 vguard.py --vimg PATH/vimg.py --ledger B2/spend.jsonl [--cap 6.00] [--floor 25.00] -- <vimg args>
Refuses the call when this job's spend (sum of ok rows in --ledger) plus the estimate (vimg's price table plus
0.0102 per input image) would pass --cap, or when the last balance vimg saw minus the estimate would go under
--floor. Appends vimg's result row to --ledger. 'status' prints the job's spend and the last balance."""
import argparse, json, os, subprocess, sys, importlib.util

ap = argparse.ArgumentParser()
ap.add_argument('--vimg', required=True)
ap.add_argument('--ledger', required=True)
ap.add_argument('--cap', type=float, default=6.00)
ap.add_argument('--floor', type=float, default=25.00)
ap.add_argument('rest', nargs=argparse.REMAINDER)
a = ap.parse_args()
rest = a.rest[1:] if a.rest and a.rest[0] == '--' else a.rest

spec = importlib.util.spec_from_file_location('vimg', a.vimg)
vimg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vimg)


def job_rows():
    rows = []
    if os.path.exists(a.ledger):
        for l in open(a.ledger):
            try:
                rows.append(json.loads(l))
            except Exception:
                pass
    return rows


spent = sum(r.get('cost', 0) for r in job_rows() if r.get('ok'))
bal = next((r['balance'] for r in reversed(vimg.ledger()) if r.get('balance') is not None), None)
if not rest or rest[0] == 'status':
    print(json.dumps(dict(job_spent=round(spent, 4), cap=a.cap, last_balance=bal, floor=a.floor)))
    sys.exit(0)
p = argparse.ArgumentParser()
p.add_argument('cmd'); p.add_argument('--model'); p.add_argument('--image', action='append', default=[])
p.add_argument('--extra', default='{}'); p.add_argument('--scale', type=int, default=2)
known, _ = p.parse_known_args(rest)
extra = json.loads(known.extra)
if known.cmd == 'upscale':
    est = 0.02 if known.scale == 2 else 0.08
else:
    est = vimg.est(known.model, extra)
est += 0.0102 * len(known.image)
if spent + est > a.cap:
    sys.exit(f'REFUSED: job spend {spent:.4f} + {est:.4f} would pass {a.cap:.2f}')
if bal is not None and bal - est < a.floor:
    sys.exit(f'REFUSED: balance {bal:.2f} - {est:.4f} would go under {a.floor:.2f}')
r = subprocess.run([sys.executable, a.vimg] + rest, capture_output=True, text=True)
print(r.stdout.strip())
if r.stderr.strip():
    print(r.stderr.strip(), file=sys.stderr)
row = None
for line in r.stdout.splitlines():
    try:
        row = json.loads(line)
    except Exception:
        pass
if row is not None:
    row['est_with_inputs'] = round(est, 4)
    if row.get('ok'):
        row['cost'] = round(est, 4)
    open(a.ledger, 'a').write(json.dumps(row) + '\n')
sys.exit(r.returncode)
