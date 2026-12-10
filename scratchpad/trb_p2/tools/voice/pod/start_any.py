"""Try to start (resume) his pods in order 8qzmd1xtpmuebs (taylor-voice-4, his main pod), then 30uguitjn0lb2h, then
mcqzj38h4ilxc9, every ~60 s until one starts or the deadline (argv[1] s) passes. Stops at the first success, so at most
one pod is started. It starts existing pods only; a new pod costs money and needs the user's OK. Pods outside his list
belong to another project. Writes the started pod id to TAYLOR_POD_FILE. Prints short status."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import podio
PODS = ('8qzmd1xtpmuebs', '30uguitjn0lb2h', 'mcqzj38h4ilxc9')
OUT = os.environ.get('TAYLOR_POD_FILE') or sys.exit('set TAYLOR_POD_FILE to the file that holds the current pod id')
end = time.time() + float(sys.argv[1])
while True:
    for P in PODS:
        try:
            r = podio.call('POST', f'/pods/{P}/action', {'action': 'start'}, tries=2)
            print(time.strftime('%H:%M:%S'), P, 'STARTED', str({k: r.get(k) for k in ('id', 'name', 'desiredStatus')} if isinstance(r, dict) else '')[:200], flush=True)
            open(OUT, 'w').write(P + '\n')
            sys.exit(0)
        except Exception as e:
            print(time.strftime('%H:%M:%S'), P, 'fail', str(e)[-110:], flush=True)
        time.sleep(8)
    if time.time() + 60 > end:
        print('GAVE-UP', flush=True); sys.exit(1)
    time.sleep(45)
