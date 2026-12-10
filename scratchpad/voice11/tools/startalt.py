"""Alternate start tries on the two allowed pods (30uguitjn0lb2h first, then mcqzj38h4ilxc9), every ~90 s, until one
starts or the deadline (argv[1] s) passes. Stops at the FIRST success, so at most one pod is started. Writes the started
pod id to voice11/POD.txt. Prints short status only; the key is never printed."""
import sys, time
sys.path.insert(0, '/home/user/kyoko-agent/taylor/voice_pod')
import podio
PODS = ('30uguitjn0lb2h', 'mcqzj38h4ilxc9')
OUT = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice11/POD.txt'
end = time.time() + float(sys.argv[1])
while True:
    for P in PODS:
        try:
            r = podio.call('POST', f'/pods/{P}/action', {'action': 'start'}, tries=2)
            print(time.strftime('%H:%M:%S'), P, 'STARTED', str({k: r.get(k) for k in ('id', 'name', 'desiredStatus')} if isinstance(r, dict) else '')[:200], flush=True)
            open(OUT, 'w').write(P + '\n')
            sys.exit(0)
        except Exception as e:
            print(time.strftime('%H:%M:%S'), P, 'fail', str(e)[:140], flush=True)
        time.sleep(20)
    if time.time() + 70 > end:
        print('GAVE-UP', flush=True); sys.exit(1)
    time.sleep(70)
