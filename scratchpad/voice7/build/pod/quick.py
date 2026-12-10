"""Quick summary of take_metrics.json so far: per variant/teacher pass counts, F0, WER, centroid cos to sources."""
import json, sys, numpy as np, re
sys.path.insert(0, '/workspace/taylor/voice7/build/pod')
from b7 import RES
import glob as _g
M = {}
for _f in [f'{RES}/take_metrics.json'] + _g.glob(f'{RES}/tm_*.json'):
    try: M.update(json.load(open(_f)))
    except Exception: pass
C = {Mo: {k: np.array(v) for k, v in np.load(f'{RES}/cents_{Mo}.npy', allow_pickle=True).item().items()} for Mo in ('ecapa', 'wavlm')}
S = list(C['ecapa'])
groups = {}
for k, x in M.items():
    if '/' not in k: continue
    v, t, _ = k.split('/'); groups.setdefault((v, t), []).append((k, x))
def cen(es):
    c = np.mean(es, 0); return c / np.linalg.norm(c)
print('%-18s %4s %5s %5s %5s | ecapa: %s | wavlm' % ('group', 'n', 'wer', 'f0', 'live', ' '.join(s[-7:] for s in S)))
for (v, t), xs in sorted(groups.items()):
    f0 = [x['f0'] for _, x in xs]; wer = [x['wer'] for _, x in xs]
    ok = [x for _, x in xs if x['wer'] <= 0.25 and 165 <= x['f0'] <= 260]
    e = cen([np.array(x['ecapa']) for _, x in xs]); w = cen([np.array(x['wavlm']) for _, x in xs])
    print('%-18s %4d %5.2f %5.0f %5.0f | %s | %s  okF0+WER %d  f0range %d-%d' % (f'{v}/{t}', len(xs), np.mean(wer), np.median(f0), np.mean([x['live'] for _, x in xs]),
          ' '.join('%7.3f' % float(e @ C['ecapa'][s]) for s in S), ' '.join('%6.3f' % float(w @ C['wavlm'][s]) for s in S), len(ok), min(f0), max(f0)))
