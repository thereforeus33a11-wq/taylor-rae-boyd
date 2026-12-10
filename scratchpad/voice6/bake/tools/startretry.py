"""Retry starting the pod until the host has a free GPU, then wait for RUNNING. Prints only status fields."""
import json, sys, time
sys.path.insert(0, '/home/user/kyoko-agent/taylor/voice_pod')
import podio
pod = sys.argv[1]; limit = float(sys.argv[2]) if len(sys.argv) > 2 else 3600
t0 = time.time(); n = 0
def st():
    p = podio.call('GET', f'/pods/{pod}')
    return p.get('status')
while time.time() - t0 < limit:
    n += 1
    try:
        r = podio.call('POST', f'/pods/{pod}/action', {'action': 'start'})
        print(time.strftime('%H:%M:%S'), 'start accepted after', n, 'tries', flush=True)
        break
    except RuntimeError as e:
        msg = str(e)
        print(time.strftime('%H:%M:%S'), 'try', n, msg[-120:], flush=True)
        if 'enough free GPUs' not in msg: time.sleep(30)
        time.sleep(90)
else:
    print('GAVE-UP', flush=True); sys.exit(1)
for _ in range(60):
    s = st(); print(time.strftime('%H:%M:%S'), 'status', s, flush=True)
    if s == 'RUNNING': print('POD-RUNNING', flush=True); break
    time.sleep(15)
