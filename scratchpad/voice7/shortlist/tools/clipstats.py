"""Stats for each clip listed in a GLOBE meta.json: python -I clipstats.py <dir with meta.json> [out.json]"""
import sys, json, os
import numpy as np, parselmouth
d = sys.argv[1]; m = json.load(open(os.path.join(d, 'meta.json')))
out = []
for c in m['clips']:
    p = os.path.join(d, c['file'])
    s = parselmouth.Sound(p)
    f = s.to_pitch_ac(time_step=0.01, pitch_floor=75, pitch_ceiling=600).selected_array['frequency']; v = f[f > 0]
    x = s.values[0]
    r = {'file': c['file'], 'text': c['transcript'], 'dur': round(s.duration, 2), 'peak': round(float(np.abs(x).max()), 3),
         'f0': round(float(np.median(v)), 1) if len(v) > 10 else 0, 'sd_st': round(float(np.std(12 * np.log2(v / np.median(v)))), 2) if len(v) > 10 else 0,
         'hnr': round(float(parselmouth.praat.call(s.to_harmonicity_cc(0.01, 75, 0.1, 1.0), 'Get mean', 0, 0)), 1)}
    out.append(r)
gm = np.median([r['f0'] for r in out if r['f0']])
print('median clip F0', gm)
for r in sorted(out, key=lambda r: -r['sd_st']):
    print(f"{r['dur']:5.2f} f0={r['f0']} sd={r['sd_st']} hnr={r['hnr']} pk={r['peak']} {r['file']} | {r['text']}")
if len(sys.argv) > 2: json.dump(out, open(sys.argv[2], 'w'), indent=0)
