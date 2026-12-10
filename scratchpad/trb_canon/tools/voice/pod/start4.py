"""Start (resume) pod 8qzmd1xtpmuebs (taylor-voice-4). Starts an existing pod only; a new pod needs the user's OK.
Prints short status."""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import podio
P = '8qzmd1xtpmuebs'
t = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
try:
    r = podio.call('POST', f'/pods/{P}/action', {'action': 'start'}, tries=3)
    print('START_SENT_UTC', t)
    print(json.dumps({k: r.get(k) for k in ('id', 'name', 'desiredStatus')} if isinstance(r, dict) else str(r)[:100]))
except Exception as e:
    print('START_FAIL_UTC', t, str(e)[:300])
    sys.exit(1)
