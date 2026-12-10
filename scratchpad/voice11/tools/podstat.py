"""Print only id, name, desiredStatus, costPerHr for the account's pods (GraphQL). Key never printed."""
import json, urllib.request
KEY = open('/tmp/claude-0/secret/rp_key').read().strip()
q = {'query': 'query { myself { pods { id name desiredStatus costPerHr } } }'}
req = urllib.request.Request('https://api.runpod.io/graphql', data=json.dumps(q).encode(), method='POST',
                             headers={'Authorization': f'Bearer {KEY}', 'Content-Type': 'application/json'})
with urllib.request.urlopen(req, timeout=60) as r:
    d = json.loads(r.read())
for p in (d.get('data') or {}).get('myself', {}).get('pods', []) or []:
    print(json.dumps({k: p.get(k) for k in ('id', 'name', 'desiredStatus', 'costPerHr')}))
if d.get('errors'):
    print('errors', str(d['errors'])[:200])
