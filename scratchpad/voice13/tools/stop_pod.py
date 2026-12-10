"""Stop the voice12 pod named in voice13/POD.txt (must be one of OUR pods 8qzmd1xtpmuebs, 30uguitjn0lb2h, mcqzj38h4ilxc9).
Never terminates, never touches 2xflndcnslwqgy or any other pod. Prints short status only; key never printed."""
import sys, time, json
sys.path.insert(0, '/home/user/kyoko-agent/taylor/voice_pod')
import podio
P = open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice13/POD.txt').read().strip()
assert P in ('8qzmd1xtpmuebs', '30uguitjn0lb2h', 'mcqzj38h4ilxc9'), 'pod not allowed'
t = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
r = podio.call('POST', f'/pods/{P}/action', {'action': 'stop'}, tries=4)
print('STOP_SENT_UTC', t, P)
print(json.dumps({k: r.get(k) for k in ('id', 'name', 'desiredStatus')} if isinstance(r, dict) else str(r)[:100]))
