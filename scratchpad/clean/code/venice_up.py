"""Venice upscale caller for the clean-master workflow. Auth is added by the network proxy: no key is read here.
Guards: live balance check before every call (floor 25.30), job cap 0.40 over ledger rows tagged 'clean-master'.
Logs every paid call to new_body/spend.jsonl in the existing row format."""
import sys, json, time, base64, urllib.request, urllib.error, os
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
LEDGER = S + '/new_body/spend.jsonl'
FLOOR, CAP, TAG = 25.30, 0.40, 'clean-master'
API = 'https://api.venice.ai/api/v1'
def balance():
    r = urllib.request.urlopen(urllib.request.Request(API + '/api_keys/rate_limits'), timeout=60)
    j = json.loads(r.read()); return float(j.get('data', j)['balances']['USD'])
def job_spent():
    t = 0.0
    for l in open(LEDGER):
        try: r = json.loads(l)
        except Exception: continue
        if r.get('ok') and TAG in (r.get('note') or ''): t += r.get('cost', 0) or 0
    return t
def upscale(img_path, out, note, scale=2, creativity=0.0):
    cost = 0.02 if scale == 2 else 0.08
    bal = balance(); spent = job_spent()
    if bal - cost < FLOOR: sys.exit(f'REFUSED: balance {bal:.2f} - {cost} < floor {FLOOR}')
    if spent + cost > CAP: sys.exit(f'REFUSED: job spend {spent:.2f} + {cost} > cap {CAP}')
    body = {'image': base64.b64encode(open(img_path, 'rb').read()).decode(), 'scale': scale, 'creativity': creativity}
    req = urllib.request.Request(API + '/image/upscale', data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
    t = time.time(); row = {'t': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'model': 'upscaler', 'path': '/image/upscale', 'out': out, 'note': f'{TAG} {note}'}
    try:
        r = urllib.request.urlopen(req, timeout=600); data = r.read(); h = {k.lower(): v for k, v in r.headers.items()}
        b = h.get('x-venice-balance-usd')
        row.update(ok=True, cost=cost, secs=round(time.time() - t, 1), balance=float(b) if b else None,
                   blurred=h.get('x-venice-is-blurred'), violation=h.get('x-venice-is-content-violation'), ctype=h.get('content-type'))
        if (h.get('content-type') or '').startswith('image'): open(out, 'wb').write(data)
        else: row.update(ok=False, err=data[:300].decode('utf8', 'replace'))
    except urllib.error.HTTPError as e:
        row.update(ok=False, cost=0, code=e.code, err=e.read()[:500].decode('utf8', 'replace'))
    except Exception as e:
        row.update(ok=False, cost=0, err=str(e)[:300])
    if row.get('balance') is None:
        try: row['balance'] = balance()
        except Exception: pass
    open(LEDGER, 'a').write(json.dumps(row) + '\n'); print(json.dumps(row)); return row
if __name__ == '__main__':
    print(json.dumps({'balance': balance(), 'job_spent': job_spent()}))
