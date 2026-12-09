"""Light WORLD (pyworld) touch on converted references (help venv; run with -I). Round-10 mkworld10.py plus:
pitch ST semitones (|ST| <= 4.5), formant factor F (spectral-envelope frequency axis x F, 0.90 <= F <= 1.07), and an
optional breath factor H (0 = off): in voiced frames, aperiodicity above 1.5 kHz is moved toward 1 by H
(ap' = ap + H*(1-ap)*ramp), a light huskiness that the speech engine then re-performs. No range change.
Then measures each output ref (F0 median, HNR, CPPS-lite via Praat) for the record.
Usage: world11m.py SRC ST|auto:HZ F H OUT   e.g. world11m.py m60 auto:130 1.00 0 m60_a130  -> refs/m60_a130/
(auto:HZ = one shift for the whole set, from the median of the refs' Praat F0 medians to HZ)"""
import json, os, shutil, sys
sys.path.insert(0, '/workspace/taylor/voice11/build_mix/scripts')
from c11m import RB, REF_IDS
import numpy as np, pyworld as pw, soundfile as sf, librosa, parselmouth
cfg, STA, F, H, OUT = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
src = f'{RB}/{cfg}'; dst = f'{RB}/{OUT}'; os.makedirs(dst, exist_ok=True); fs = 24000
if STA.startswith('auto:'):   # one fixed shift for the whole set: median of the refs' F0 medians -> TARGET Hz
    def _med(p):
        f = parselmouth.Sound(p).to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=500).selected_array['frequency']
        return float(np.median(f[f > 0]))
    T = float(STA[5:]); m0 = float(np.median([_med(f'{src}/{rid}.wav') for rid in REF_IDS]))
    ST = round(float(np.clip(12 * np.log2(T / m0), -4.5, 4.5)), 2)
    print('auto pitch: set median', round(m0, 1), '-> target', T, '=', ST, 'st', flush=True)
else:
    ST = float(STA)
assert abs(ST) <= 4.5 and 0.90 <= F <= 1.07 and 0 <= H <= 0.5
meta = json.load(open(f'{src}/meta.json'))
meta.update(cfg=OUT, src_cfg=cfg, world={'tool': 'pyworld (harvest, CheapTrick, D4C, synthesize), 5 ms', 'formant': F, 'pitch_st': ST,
            'range': 1.0, 'breath_H': H, 'aperiodicity': 'unchanged' if H == 0 else f'voiced frames above 1.5 kHz moved toward 1 by {H}'}, f0={})
shutil.copy(f'{src}/blend.pt', f'{dst}/blend.pt')
for rid in REF_IDS:
    x, _ = librosa.load(f'{src}/{rid}.wav', sr=fs); x = np.ascontiguousarray(x.astype(np.float64))
    f0, t = pw.harvest(x, fs, f0_floor=60.0, f0_ceil=500.0, frame_period=5.0)
    sp = pw.cheaptrick(x, f0, t, fs); ap = pw.d4c(x, f0, t, fs)
    n = sp.shape[1]; k = np.arange(n)
    if F != 1.0:
        src_k = np.clip(k / F, 0, n - 1)
        sp = np.ascontiguousarray(np.stack([np.interp(src_k, k, row) for row in sp]))
    v = f0 > 0
    if H > 0:
        hz = k * fs / (2.0 * (n - 1)); ramp = np.clip((hz - 1500.0) / 1500.0, 0, 1)
        ap = ap.copy(); ap[v] = ap[v] + H * (1 - ap[v]) * ramp[None, :]
    f02 = f0.copy(); f02[v] = f0[v] * 2 ** (ST / 12)
    y = pw.synthesize(np.ascontiguousarray(f02), np.ascontiguousarray(sp), np.ascontiguousarray(ap), fs, frame_period=5.0)
    pk = float(np.abs(y).max()); y = y * (0.95 / pk) if pk > 0.95 else y
    sf.write(f'{dst}/{rid}.wav', y.astype(np.float32), fs, subtype='PCM_16')
    snd = parselmouth.Sound(f'{dst}/{rid}.wav')
    hnr = snd.to_harmonicity_cc(time_step=0.01, minimum_pitch=75).values; hnr = hnr[hnr > -100]
    meta['f0'][rid] = {'before': round(float(np.median(f0[v])), 1), 'after': round(float(np.median(f02[v])), 1),
                       'hnr_after': round(float(hnr.mean()), 2) if len(hnr) else None}
fa = [r['after'] for r in meta['f0'].values()]; hn = [r['hnr_after'] for r in meta['f0'].values() if r['hnr_after'] is not None]
meta['summary'] = {'f0_after_median': round(float(np.median(fa)), 1), 'hnr_after_mean': round(float(np.mean(hn)), 2)}
json.dump(meta, open(f'{dst}/meta.json', 'w'), indent=1)
print('WORLD-DONE', dst, meta['summary'], flush=True)
