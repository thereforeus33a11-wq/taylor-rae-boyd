"""Rank pre-screened GLOBE_V2 speakers by Southern features. venv/bin/python -I tools/rank_pre.py [N_top] [N_controls]
Score = z(-PRICE median dF2) + z(PRICE share flat) + 0.5 * z(-(F1 PEN - F1 PIN)); needs at least 6 PRICE tokens.
Filters first: median F0 >= F0MIN (default 165 Hz; GLOBE gender labels are often wrong) and the one-speaker check
(work/onespk.jsonl: clip-median F0 IQR <= 3 st and <= 15 % of clips more than 4 st off), because some GLOBE ids mix people.
Writes work/rank.tsv and work/pick.json (top N plus the N_controls lowest, as a check that the pre-screen means something)."""
import json, os, sys
import numpy as np
N = int(sys.argv[1]) if len(sys.argv) > 1 else 40; NC = int(sys.argv[2]) if len(sys.argv) > 2 else 4
idx = json.load(open('work/index.json')); tagged = set(json.load(open('work/want_tagged.json')))
F0MIN = float(os.environ.get('F0MIN', '165'))
one = {}
for fn in ('work/onespk.jsonl', 'work/onespk2.jsonl'):
    if os.path.exists(fn):
        for l in open(fn):
            if l.strip(): d = json.loads(l); one[d['spk']] = d
judged = set()
for f in os.listdir('work'):
    if f.startswith(('judge_', 'triage_')) and f.endswith('.json'): judged |= {k.split('|')[0] for k in json.load(open('work/' + f))}
rows = []
for f in sorted(os.listdir('work/pre')):
    s = json.load(open(f'work/pre/{f}'))['summary']
    if 'error' in s or s['spk'] in tagged or (s.get('price_n') or 0) < int(os.environ.get('MINTOK', '6')): continue
    o = one.get(s['spk'])
    if o is None or o['iqr_st'] > 3 or o['share_off_4st'] > 0.15: continue
    if (s.get('f0_median') or 0) < F0MIN: continue
    s['onespk_iqr_st'] = o['iqr_st']; s['judged'] = s['spk'] in judged
    rows.append(s)
def z(v):
    v = np.array(v, float); m = np.nanmean(v); sd = np.nanstd(v) or 1
    return np.nan_to_num((v - m) / sd)
z1 = z([-r['price_median_dF2'] for r in rows]); z2 = z([r['price_share_flat'] for r in rows])
z3 = z([np.nan if r['pen_minus_pin_F1'] is None else -r['pen_minus_pin_F1'] for r in rows])
for r, a, b, c in zip(rows, z1, z2, z3):
    r['pre_score'] = round(float(a + b + 0.5 * c), 3)
    d = idx[r['spk']]; r['min_total'] = round(d['dur'] / 60, 1); r['age'] = d['age'][0]; r['gender'] = d['gender'][0]
rows.sort(key=lambda r: -r['pre_score'])
cols = ['spk', 'pre_score', 'price_n', 'price_median_dF2', 'price_share_flat', 'pen_n', 'pin_n', 'pen_minus_pin_F1', 'f0_median',
        'f0_sd_st', 'f0_range_st', 'min_total', 'age', 'gender', 'onespk_iqr_st', 'judged']
with open('work/rank.tsv', 'w') as o:
    o.write('\t'.join(cols) + '\n')
    for r in rows: o.write('\t'.join(str(r[c]) for c in cols) + '\n')
pick = [r['spk'] for r in rows[:N]] + [r['spk'] for r in rows[-NC:]] if NC else [r['spk'] for r in rows[:N]]
json.dump({'top': [r['spk'] for r in rows[:N]], 'controls': [r['spk'] for r in rows[-NC:]] if NC else []},
          open('work/pick.json', 'w'), indent=1)
print('ranked', len(rows))
for r in rows[:N + 2]: print('\t'.join(str(r[c]) for c in cols))
