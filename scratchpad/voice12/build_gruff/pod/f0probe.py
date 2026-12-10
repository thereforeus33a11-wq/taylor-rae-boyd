"""Quick F0 probe (help venv, CPU): Praat F0 median and p10-p90 range per screen take, grouped by combo."""
import glob, os, sys
import numpy as np, parselmouth
from collections import defaultdict
G = '/workspace/taylor/voice12/build_gruff'
by = defaultdict(list)
for p in sorted(glob.glob(f'{G}/{sys.argv[1] if len(sys.argv) > 1 else "screen"}/*/l*_t*.wav')):
    f = parselmouth.Sound(p).to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=500).selected_array['frequency']; f = f[f > 0]
    if len(f) < 10: continue
    by[p.split('/')[-2]].append((os.path.basename(p)[:-4], round(float(np.median(f))), round(float(12 * np.log2(np.percentile(f, 90) / np.percentile(f, 10))), 1)))
for c, xs in sorted(by.items()):
    print(c, 'med', round(float(np.median([x[1] for x in xs]))), 'rng', round(float(np.median([x[2] for x in xs])), 1), ' '.join(f'{a}:{b}/{r}' for a, b, r in xs))
