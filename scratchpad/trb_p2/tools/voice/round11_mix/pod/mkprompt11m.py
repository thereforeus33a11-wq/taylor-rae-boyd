"""p301 prompt audio for the S3Gen (voice-conversion) prompt (help venv, -I). Round-10 mkprompt10.py method on partner 2:
p301's own read sentences (VCTK p301, mic2, 24 kHz, >= 2.0 s, sentence 025 on), ranked by median F0 (Praat, 60-400 Hz);
her 12 LOWEST-pitched sentences joined with 80 ms gaps to 10 s -> refs/prompts/p301_lo_raw.wav (selection only), then a
WORLD pitch touch of ST semitones (spectral envelope and aperiodicity unchanged) -> p301_lo_w<ST*10>.wav.
Usage: mkprompt11m.py -2.0"""
import json, os, sys
sys.path.insert(0, '/workspace/taylor/voice11/build_mix/scripts')
from c11m import RB, P2MAN
import numpy as np, parselmouth, soundfile as sf, librosa, pyworld as pw
ST = float(sys.argv[1]); assert abs(ST) <= 3.0
SR = 24000; out = f'{RB}/prompts'; os.makedirs(out, exist_ok=True)
rows = []
for s in P2MAN['sents']:
    if s['dur_s'] < 2.0 or int(s['id'].split('_')[1]) < 25: continue
    f = parselmouth.Sound(s['file']).to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=400).selected_array['frequency']
    f = f[f > 0]
    if len(f) < 50: continue
    rows.append({'id': s['id'], 'file': s['file'], 'text': s['text'], 'dur': s['dur_s'], 'f0_median': round(float(np.median(f)), 1)})
rows.sort(key=lambda r: r['f0_median'])
gap = np.zeros(int(0.08 * SR), dtype=np.float32)
lo = rows[:12]
raw = np.concatenate(sum([[librosa.load(r['file'], sr=SR)[0], gap] for r in lo], []))[:10 * SR].astype(np.float32)
sf.write(f'{out}/p301_lo_raw.wav', raw, SR, subtype='PCM_16')
x = np.ascontiguousarray(raw.astype(np.float64))
f0, t = pw.harvest(x, SR, f0_floor=60.0, f0_ceil=400.0, frame_period=5.0)
sp = pw.cheaptrick(x, f0, t, SR); ap = pw.d4c(x, f0, t, SR)
v = f0 > 0; f02 = f0.copy(); f02[v] = f0[v] * 2 ** (ST / 12)
y = pw.synthesize(np.ascontiguousarray(f02), sp, ap, SR, frame_period=5.0)
pk = float(np.abs(y).max()); y = y * (0.95 / pk) if pk > 0.95 else y
tag = f'p301_lo_w{int(round(ST * 10))}'
sf.write(f'{out}/{tag}.wav', y.astype(np.float32), SR, subtype='PCM_16')
med = lambda p: float(np.median([q for q in parselmouth.Sound(p).to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=400).selected_array['frequency'] if q > 0]))
info = {'speaker': 'p301', 'n_sents_ranked': len(rows), 'f0_median_all_sents': round(float(np.median([r['f0_median'] for r in rows])), 1),
        'lo_sents': lo, 'world_st': ST, 'files': {n: round(med(f'{out}/{n}.wav'), 1) for n in ('p301_lo_raw', tag)}}
json.dump(info, open(f'{out}/prompts_p301.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in info.items() if k != 'lo_sents'}), [r['f0_median'] for r in lo])
print('PROMPT-DONE')
