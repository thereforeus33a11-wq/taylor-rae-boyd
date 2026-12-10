"""Summarise build_nat metrics files (local). Usage: python3 -I ana.py m_*.json [--lines 1,4,8]"""
import json, sys, re, os, statistics as st
args = sys.argv[1:]; lines = None
if '--lines' in args:
    i = args.index('--lines'); lines = set(map(int, args[i + 1].split(','))); args = args[:i] + args[i + 2:]
rows = {}
for f in args:
    M = json.load(open(f))
    for p, x in M.items():
        m = re.search(r'/p24/(\w+)/(\w+)/(\w+)/l(\d+)_t(\d+)\.wav$', p)
        if not m: continue
        sub, c, lab, li, tk = m.groups()
        if lines and int(li) not in lines: continue
        rows.setdefault((c, lab), []).append(x)
K = [('n', None), ('f0', 'pr_f0_median_hz'), ('rng', 'pr_range_st_p10_p90'), ('wer', 'wer'), ('mj', 'f0_micro_jitter_cents_median'), ('jit', 'jitter_local_pct'),
     ('shim', 'shimmer_local_pct'), ('hnr', 'hnr_db_mean'), ('hib', 'hiband_4_8k_rel_0_4k_db_voiced'), ('live', 'live'), ('ecH', 'ecapa_her1'), ('wlH', 'wavlm_her1')]
print('cond     label  ' + ' '.join(f'{k:>6}' for k, _ in K) + '  werMax nWER>.15 nF0in')
for (c, lab) in sorted(rows):
    xs = rows[(c, lab)]
    vals = []
    for k, kk in K:
        if kk is None: vals.append(f'{len(xs):>6}'); continue
        v = [x.get(kk) for x in xs if isinstance(x.get(kk), (int, float))]
        vals.append(f'{st.median(v):>6.2f}' if v else '     -')
    ws = [x['wer'] for x in xs if 'wer' in x] or [-1]; wm = max(ws); nb = sum(w > 0.15 for w in ws); nin = sum(120 <= (x.get('pr_f0_median_hz') or 0) <= 165 for x in xs)
    print(f'{c:8} {lab:6} ' + ' '.join(vals) + f'  {wm:.3f} {nb:>3} {nin:>3}')
