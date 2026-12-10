"""Run the audeering age model (numpy, measurement only) on manifest files; cache to JSONL.
Survives a full disk: results stay in memory and are appended whenever a write succeeds.
Usage: python -I run_dnn.py manifest.json out.jsonl [limit]"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import agemodel, vfeat

man = json.load(open(sys.argv[1])); out = sys.argv[2]
lim = int(sys.argv[3]) if len(sys.argv) > 3 else None
have = set()
if os.path.exists(out):
    for l in open(out):
        try:
            have.add(json.loads(l)['file'])
        except Exception:
            pass
todo = [r['file'] for r in man if r['file'] not in have][:lim]


def say(*a):
    try:
        print(*a, flush=True)
    except OSError:
        pass


pending = []


def flush_pending():
    global pending
    if not pending:
        return True
    try:
        with open(out, 'a') as fo:
            fo.write(''.join(pending))
        pending = []
        return True
    except OSError:
        return False


say('todo', len(todo))
t = time.time(); m = agemodel.AgeGender(); say('weights loaded', round(time.time() - t, 1), 's')
for i, p in enumerate(todo):
    t = time.time()
    try:
        x = vfeat.load(p, 120)
        d = agemodel.estimate(m, x)
    except Exception as e:
        d = {'error': str(e)[:200]}
    pending.append(json.dumps({'file': p, **d}) + '\n')
    flush_pending()
    say(i, os.path.basename(p), d.get('dnn_age_years'), d.get('dnn_p_child'), d.get('dnn_p_female'), round(time.time() - t, 1))
for _ in range(120):
    if flush_pending():
        break
    time.sleep(30)
say('done; unwritten', len(pending))
