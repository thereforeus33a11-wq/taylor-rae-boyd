"""Build the keep-level screen job: for each delivery's cond, lines 1,4,8: best 'raw' take (WER bucket, F0 window, proxies,
liveliness) -> the same take at raw / k070 / k060 / k050 -> one clip per (delivery, level). Writes job.json (pod paths)
and blind_map.json. Usage: python3 -I keepjob.py OUTDIR D:COND [D:COND ...]"""
import json, sys, os, re, random
L = os.path.dirname(os.path.abspath(__file__)); BN = '/workspace/taylor/voice12/build_nat'
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
rng = random.Random(1208); job = {}; bmap = {}
def wb(w): return 0 if w <= 0.05 else 1 if w <= 0.10 else 2 if w <= 0.15 else 3
for dc in sys.argv[2:]:
    d, c = dc.split(':')
    M = json.load(open(f'{L}/pulled/res/m_takes_{c}.json'))
    picks = []
    for i in (1, 4, 8):
        ks = [k for k in M if re.search(rf'/p24/takes/{c}/raw/l{i}_t\d+\.wav$', k)]
        def r(k):
            x = M[k]; f = x.get('pr_f0_median_hz') or 0
            pb = ((x.get('f0_micro_jitter_cents_median') or 0) > 25) + ((x.get('shimmer_local_pct') or 0) > 10)
            return (wb(x['wer']), 0 if 120 <= f <= 165 else 1, pb, -(x.get('live') or 0))
        picks.append(os.path.basename(min(ks, key=r)))
    for lab in ('raw', 'k070', 'k060', 'k050'):
        bid = 'k' + ''.join(rng.choice('abcdefghjkmnpqrstuvwxyz23456789') for _ in range(5))
        job[bid] = [f'{BN}/p24/takes/{c}/{lab}/{p}' for p in picks]; bmap[bid] = {'delivery': d, 'cond': c, 'level': lab, 'takes': picks}
json.dump(job, open(f'{out}/job.json', 'w'), indent=1); json.dump(bmap, open(f'{out}/blind_map.json', 'w'), indent=1)
print(json.dumps(bmap, indent=0))
