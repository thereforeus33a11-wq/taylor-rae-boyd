"""Stop ONLY pod 8qzmd1xtpmuebs (taylor-voice-4). Never terminate. Prints short status only; key never printed."""
import sys, time, json
sys.path.insert(0, '/home/user/kyoko-agent/taylor/voice_pod')
import podio
P = '8qzmd1xtpmuebs'
assert P == '8qzmd1xtpmuebs'
t = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
r = podio.call('POST', f'/pods/{P}/action', {'action': 'stop'}, tries=4)
print('STOP_SENT_UTC', t)
print(json.dumps({k: r.get(k) for k in ('id', 'name', 'desiredStatus')} if isinstance(r, dict) else str(r)[:100]))
