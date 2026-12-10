"""Compute vfeat features for every manifest file (cached in feats.jsonl). Usage: python -I run_feats.py manifest.json feats.jsonl [workers]"""
import sys, os, json
import multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import vfeat
def job(p):
    try: return p, vfeat.features(p)
    except Exception as e: return p, {'error': str(e)[:200]}
if __name__ == '__main__':
    man = json.load(open(sys.argv[1])); out = sys.argv[2]; nw = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    have = {}
    if os.path.exists(out):
        for l in open(out):
            d = json.loads(l); have[d['file']] = d
    todo = [r['file'] for r in man if r['file'] not in have or 'error' in have[r['file']]]
    print('todo', len(todo), flush=True)
    with mp.Pool(nw) as pool, open(out, 'a') as fo:
        for i, (p, f) in enumerate(pool.imap_unordered(job, todo)):
            fo.write(json.dumps({'file': p, **f}) + '\n'); fo.flush()
            if i % 20 == 0: print(i, os.path.basename(p), f.get('f0_median'), f.get('error'), flush=True)
