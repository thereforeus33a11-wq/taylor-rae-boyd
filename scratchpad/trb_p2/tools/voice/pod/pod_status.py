"""Print only id, name, desiredStatus, costPerHr for the account's pods (short status; the key is not printed).
The Runpod key file comes from RUNPOD_KEY_FILE (set in the build container)."""
import json, os, sys, time, urllib.request
if not os.environ.get("RUNPOD_KEY_FILE"):
    sys.exit("set RUNPOD_KEY_FILE to the file that holds the Runpod key")
KEY = open(os.environ["RUNPOD_KEY_FILE"]).read().strip()
q = {'query': 'query { myself { pods { id name desiredStatus costPerHr } } }'}
req = urllib.request.Request('https://api.runpod.io/graphql', data=json.dumps(q).encode(), method='POST',
                             headers={'Authorization': f'Bearer {KEY}', 'Content-Type': 'application/json'})
with urllib.request.urlopen(req, timeout=60) as r:
    j = json.loads(r.read())
pods = [{k: p.get(k) for k in ('id', 'name', 'desiredStatus', 'costPerHr')} for p in j['data']['myself']['pods']]
print(json.dumps({'checked_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'pods': pods}))
