"""Start ONE named pod (argv[1], only 30uguitjn0lb2h or mcqzj38h4ilxc9), retrying every 90 s until a deadline (argv[2] s). Prints short status only."""
import sys, time
sys.path.insert(0, '/home/user/kyoko-agent/taylor/voice_pod')
import podio
P = sys.argv[1]
assert P in ('30uguitjn0lb2h', 'mcqzj38h4ilxc9'), 'pod not allowed'
end = time.time() + (float(sys.argv[2]) if len(sys.argv) > 2 else 600)
while True:
    try:
        r = podio.call('POST', f'/pods/{P}/action', {'action': 'start'}, tries=2)
        print(time.strftime('%H:%M:%S'), P, 'STARTED', str({k: r.get(k) for k in ('id', 'name', 'desiredStatus', 'status')} if isinstance(r, dict) else '')[:200], flush=True)
        break
    except Exception as e:
        print(time.strftime('%H:%M:%S'), P, 'fail', str(e)[:200], flush=True)
    if time.time() + 90 > end:
        print('GAVE-UP', flush=True); break
    time.sleep(90)
