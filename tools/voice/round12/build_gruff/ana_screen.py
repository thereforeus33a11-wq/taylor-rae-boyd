"""Local: summarise the screen metrics per combo (refset x note) from pulled metrics_*.json files."""
import json, sys, glob, re, statistics as st
M = {}
for p in sys.argv[1:]:
    M.update(json.load(open(p)))
by = {}
for k, x in M.items():
    m = re.match(r'(screen|full)/([^/]+)/l(\d+)_t(\d+)\.wav', k)
    if not m: continue
    by.setdefault(m.group(2), []).append((int(m.group(3)), x))
K = [('f0', 'f0'), ('f0_range_st', 'rng'), ('wer', 'wer'), ('live', 'live'), ('f0_micro_jitter_cents_median', 'mj'),
     ('jitter_local_pct', 'jit'), ('shimmer_local_pct', 'shim'), ('hnr_db_mean', 'hnr'), ('cpps_db', 'cpps'),
     ('hiband_4_8k_rel_0_4k_db_voiced', 'hi'), ('dur', 'dur')]
print('%-16s %3s ' % ('combo', 'n') + ' '.join('%6s' % s for _, s in K) + '  wer>0.15  f0>165  f0<120')
for c in sorted(by):
    xs = [x for _, x in by[c]]
    med = [st.median([x[k] for x in xs if x.get(k) is not None]) for k, _ in K]
    print('%-16s %3d ' % (c, len(xs)) + ' '.join('%6.1f' % v if abs(v) >= 1 else '%6.3f' % v for v in med),
          '  %d  %d  %d' % (sum(x['wer'] > 0.15 for x in xs), sum(x['f0'] > 165 for x in xs), sum(x['f0'] < 120 for x in xs)))
