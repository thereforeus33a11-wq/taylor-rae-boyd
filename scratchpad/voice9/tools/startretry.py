"""Start ONLY pod 30uguitjn0lb2h (taylor-voice-2), retrying every 90 s until a deadline. Prints short status only."""
import sys, time
sys.path.insert(0, '/home/user/kyoko-agent/taylor/voice_pod')
import podio
P = '30uguitjn0lb2h'
end = time.time() + (float(sys.argv[1]) if len(sys.argv) > 1 else 600)
while True:
    try:
        r = podio.call('POST', f'/pods/{P}/action', {'action': 'start'}, tries=2)
        print(time.strftime('%H:%M:%S'), 'STARTED', str({k: r.get(k) for k in ('id', 'name', 'desiredStatus', 'status')} if isinstance(r, dict) else '')[:200], flush=True)
        break
    except Exception as e:
        print(time.strftime('%H:%M:%S'), 'fail', str(e)[:200], flush=True)
    if time.time() + 90 > end:
        print('GAVE-UP', flush=True); break
    time.sleep(90)
