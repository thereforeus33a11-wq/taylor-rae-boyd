"""Print only the Runpod balance and spend rate (GraphQL myself). Key read from file, never printed."""
import json, urllib.request
KEY = open('/tmp/claude-0/secret/rp_key').read().strip()
q = {'query': 'query { myself { clientBalance currentSpendPerHr spendLimit } }'}
req = urllib.request.Request('https://api.runpod.io/graphql', data=json.dumps(q).encode(), method='POST',
                             headers={'Authorization': f'Bearer {KEY}', 'Content-Type': 'application/json'})
with urllib.request.urlopen(req, timeout=60) as r:
    d = json.loads(r.read())
m = (d.get('data') or {}).get('myself') or {}
print(json.dumps({k: m.get(k) for k in ('clientBalance', 'currentSpendPerHr', 'spendLimit')}))
if d.get('errors'):
    print('errors', str(d['errors'])[:200])
