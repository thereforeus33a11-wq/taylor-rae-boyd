"""Aggregate per-utterance mic2 measures from fetch.json files into a per-speaker table."""
import json, glob, sys
import numpy as np
K = ['f0_med', 'f0_p5', 'f0_p95', 'f0_sd_st', 'f0_range_st', 'hnr', 'jitter', 'shimmer', 'centroid', 'alpha_db', 'hf_db', 'F1', 'F2', 'F3', 'floor_dbfs', 'lf60_pct']
res = {}
for f in sorted(glob.glob(sys.argv[1] + '/p*/fetch.json')):
    d = json.load(open(f))
    m2 = [r for r in d['rows'] if r['mic'] == 'mic2' and 'f0_med' in r]
    r0 = m2[0]
    row = {'age': r0['age'], 'accent': r0['accent'], 'region': r0['region'], 'n_utt': len(m2), 'dur_s': round(sum(r['dur'] for r in m2), 1)}
    for k in K:
        v = [r[k] for r in m2 if r.get(k) is not None and np.isfinite(r[k])]
        row[k] = round(float(np.median(v)), 4 if k in ('jitter', 'shimmer') else 1)
    res[d['spk']] = row
json.dump(res, open(sys.argv[2], 'w'), indent=1)
hdr = ['spk', 'age', 'region', 'n_utt'] + K
print(' '.join(f'{h[:8]:>8}' for h in hdr))
for s, r in res.items():
    print(' '.join(f'{str(x)[:8]:>8}' for x in [s, r['age'], r['region'] or '-', r['n_utt']] + [r[k] for k in K]))
