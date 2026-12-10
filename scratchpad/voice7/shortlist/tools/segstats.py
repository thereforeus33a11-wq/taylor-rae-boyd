"""Per-ASR-segment F0 stats: python -I segstats.py <asr.json> [out.json]  (prints one line per segment)"""
import sys, json, subprocess, tempfile, os
import numpy as np, parselmouth
d = json.load(open(sys.argv[1]))
tmp = tempfile.mktemp(suffix='.wav')
st0 = d.get('start', 0)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', d['file'], '-ac', '1', '-ar', '16000', tmp], check=True)
snd = parselmouth.Sound(tmp); os.remove(tmp)
P = snd.to_pitch_ac(time_step=0.01, pitch_floor=75, pitch_ceiling=600)
f = P.selected_array['frequency']; t = P.xs()
I = snd.to_intensity(time_step=0.01); it = I.xs(); iv = I.values[0]
allv = f[(f > 0)]
gmed = float(np.median(allv))
out = []
for s in d['segments']:
    m = (t >= s['start']) & (t <= s['end']); v = f[m]; v = v[v > 0]
    mi = (it >= s['start']) & (it <= s['end'])
    r = {'start': s['start'], 'end': s['end'], 'dur': round(s['end'] - s['start'], 2), 'text': s['text']}
    if len(v) > 10:
        r.update({'f0': round(float(np.median(v)), 1), 'rel_st': round(float(12 * np.log2(np.median(v) / gmed)), 1),
                  'sd_st': round(float(np.std(12 * np.log2(v / np.median(v)))), 2), 'db': round(float(np.percentile(iv[mi], 90)), 1),
                  'minp': round(min([w[3] for w in s['words']] or [0]), 2)})
    out.append(r)
print('global median F0', round(gmed, 1))
for r in out:
    print(f"{r['start']:7.1f} {r['dur']:5.1f} f0={r.get('f0','-')} rel={r.get('rel_st','-')} sd={r.get('sd_st','-')} db={r.get('db','-')} p={r.get('minp','-')} | {r['text']}")
if len(sys.argv) > 2: json.dump({'global_f0': gmed, 'segs': out}, open(sys.argv[2], 'w'), indent=0)
