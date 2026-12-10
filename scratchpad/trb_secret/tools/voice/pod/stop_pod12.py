"""Stop the pod named in TAYLOR_POD_FILE, one of his pods (8qzmd1xtpmuebs, 30uguitjn0lb2h, mcqzj38h4ilxc9). Stop, not
terminate: the pod and its volume stay. Pods outside his list (2xflndcnslwqgy and others) belong to another project.
Prints short status."""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import podio
P = open(os.environ.get('TAYLOR_POD_FILE') or sys.exit('set TAYLOR_POD_FILE')).read().strip()
assert P in ('8qzmd1xtpmuebs', '30uguitjn0lb2h', 'mcqzj38h4ilxc9'), 'not one of his pods (other pods belong to another project)'
t = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
r = podio.call('POST', f'/pods/{P}/action', {'action': 'stop'}, tries=4)
print('STOP_SENT_UTC', t, P)
print(json.dumps({k: r.get(k) for k in ('id', 'name', 'desiredStatus')} if isinstance(r, dict) else str(r)[:100]))
