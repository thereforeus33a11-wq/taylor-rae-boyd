"""Read-only Runpod status: prints only id, name, desiredStatus, costPerHr. Key read from file, never printed."""
import json, urllib.request
k = open('/tmp/claude-0/secret/rp_key').read().strip()
q = json.dumps({'query': 'query { myself { pods { id name desiredStatus costPerHr } } }'}).encode()
req = urllib.request.Request('https://api.runpod.io/graphql', data=q, headers={'Content-Type': 'application/json', 'Authorization': 'Bearer ' + k})
del k
try:
    d = json.load(urllib.request.urlopen(req, timeout=30))
    for p in d['data']['myself']['pods']:
        print(json.dumps({x: p.get(x) for x in ('id', 'name', 'desiredStatus', 'costPerHr')}))
except Exception as e:
    print('status query failed:', type(e).__name__)
