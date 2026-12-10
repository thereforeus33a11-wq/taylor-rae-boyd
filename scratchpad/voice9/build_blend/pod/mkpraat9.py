"""Light Praat touch on converted references (help venv; run with -I). Praat "Change gender" per clip:
formant shift ratio F (<= 1.04), new pitch median = clip median * 2^(ST/12) (ST <= 1), pitch range factor 1.0, duration 1.0.
Only references are changed; the engine re-performs from them. Usage: mkpraat9.py b55 1.04 1.0 [suffix=p]  -> refs_blend/b55p/"""
import json, os, shutil, sys
sys.path.insert(0, '/workspace/taylor/voice9/build_blend/scripts')
from c9 import RB, REF_IDS
import numpy as np, parselmouth, soundfile as sf
from parselmouth.praat import call
cfg, F, ST = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
OUT = sys.argv[4] if len(sys.argv) > 4 else 'p'
assert F <= 1.04 and ST <= 1.0
src = f'{RB}/{cfg}'; dst = f'{RB}/{cfg}{OUT}'; os.makedirs(dst, exist_ok=True)


def median_f0(snd):
    p = snd.to_pitch_ac(time_step=0.01, pitch_floor=75, pitch_ceiling=600)
    f = p.selected_array['frequency']; f = f[f > 0]
    return float(np.median(f))


meta = json.load(open(f'{src}/meta.json'))
meta.update(cfg=f'{cfg}{OUT}', praat={'tool': 'praat-parselmouth, Change gender', 'formant': F, 'pitch_st': ST, 'range': 1.0,
            'duration': 1.0, 'pitch_floor': 75, 'pitch_ceiling': 600}, f0={})
shutil.copy(f'{src}/blend.pt', f'{dst}/blend.pt')
for rid in REF_IDS:
    snd = parselmouth.Sound(f'{src}/{rid}.wav'); med = median_f0(snd)
    out = call(snd, 'Change gender', 75, 600, F, med * 2 ** (ST / 12), 1.0, 1.0)
    w = out.values.reshape(-1); pk = float(np.abs(w).max())
    if pk > 0.95: w = w * (0.95 / pk)
    sf.write(f'{dst}/{rid}.wav', w, int(out.sampling_frequency), subtype='PCM_16')
    meta['f0'][rid] = {'before': round(med, 1), 'after': round(median_f0(parselmouth.Sound(f'{dst}/{rid}.wav')), 1)}
json.dump(meta, open(f'{dst}/meta.json', 'w'), indent=1)
print('PRAAT-DONE', dst, flush=True)
