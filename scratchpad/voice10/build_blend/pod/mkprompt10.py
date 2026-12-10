"""Partner prompt audio for the S3Gen blend prompt (help venv, -I). The partner's own read sentences (VCTK p345, mic2,
24 kHz, >= 2.0 s, from sentence 025 on), ranked by median F0 (Praat, 60-400 Hz); his 12 highest-pitched sentences are
joined with 80 ms gaps to 10 s (no processing: selection only) -> refs_blend/prompts/p_hi_raw.wav. A light WORLD pitch
touch of +ST semitones (spectral envelope and aperiodicity unchanged) -> p_hi_w<ST*10>.wav. Also p_typ_raw.wav = clips
c01-c03 (his typical register) for comparison. Usage: mkprompt10.py 2.0"""
import json, os, sys, glob
sys.path.insert(0, '/workspace/taylor/voice10/build_blend/scripts')
from c10 import RB, V10, PCLIPS
import numpy as np, parselmouth, soundfile as sf, librosa, pyworld as pw
ST = float(sys.argv[1]); assert abs(ST) <= 2.0
SR = 24000; out = f'{RB}/prompts'; os.makedirs(out, exist_ok=True)
man = json.load(open(f'{V10}/partner/manifest.json'))
rows = []
for s in man['sents']:
    if s['dur_s'] < 2.0 or int(s['id'].split('_')[1]) < 25: continue
    snd = parselmouth.Sound(s['file']); f = snd.to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=400).selected_array['frequency']
    f = f[f > 0]
    if len(f) < 50: continue
    rows.append({'id': s['id'], 'file': s['file'], 'text': s['text'], 'dur': s['dur_s'], 'f0_median': round(float(np.median(f)), 1)})
rows.sort(key=lambda r: -r['f0_median'])
gap = np.zeros(int(0.08 * SR), dtype=np.float32)
def join(files):
    a = np.concatenate(sum([[librosa.load(p, sr=SR)[0], gap] for p in files], []))
    return a[:10 * SR].astype(np.float32)
hi = rows[:12]
raw = join([r['file'] for r in hi]); sf.write(f'{out}/p_hi_raw.wav', raw, SR, subtype='PCM_16')
typ = join(PCLIPS[:3]); sf.write(f'{out}/p_typ_raw.wav', typ, SR, subtype='PCM_16')
x = np.ascontiguousarray(raw.astype(np.float64))
f0, t = pw.harvest(x, SR, f0_floor=60.0, f0_ceil=400.0, frame_period=5.0)
sp = pw.cheaptrick(x, f0, t, SR); ap = pw.d4c(x, f0, t, SR)
v = f0 > 0; f02 = f0.copy(); f02[v] = f0[v] * 2 ** (ST / 12)
y = pw.synthesize(np.ascontiguousarray(f02), sp, ap, SR, frame_period=5.0)
pk = float(np.abs(y).max()); y = y * (0.95 / pk) if pk > 0.95 else y
tag = f'p_hi_w{int(round(ST * 10))}'
sf.write(f'{out}/{tag}.wav', y.astype(np.float32), SR, subtype='PCM_16')
med = lambda p: float(np.median([q for q in parselmouth.Sound(p).to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=400).selected_array['frequency'] if q > 0]))
info = {'n_sents_ranked': len(rows), 'f0_median_all_sents': round(float(np.median([r['f0_median'] for r in rows])), 1),
        'hi_sents': hi, 'world_st': ST, 'files': {n: round(med(f'{out}/{n}.wav'), 1) for n in ('p_hi_raw', tag, 'p_typ_raw')}}
json.dump(info, open(f'{out}/prompts.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in info.items() if k != 'hi_sents'}), [r['f0_median'] for r in hi])
print('PROMPT-DONE')
