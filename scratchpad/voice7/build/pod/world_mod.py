"""Timbre change with WORLD (pyworld, MIT / modified BSD) as the push for the V-mod variants (help venv, CPU).
Per clip: harvest F0 (75-600 Hz), CheapTrick envelope, D4C aperiodicity; then
  envelope frequency axis warped by 'formant' (formants move up by that ratio),
  F0 in log domain: median + range * (log f0 - log median) + pitch_st semitones,
  aperiodicity ap ** ap_gamma (gamma < 1 = a little more breath / dry grain),
and resynthesis. These clips are only REFERENCES: the teachers re-perform from them.
Usage: world_mod.py hmod:W1,gmod:W1"""
import json, os, sys
import numpy as np, pyworld as pw, soundfile as sf, librosa
sys.path.insert(0, '/workspace/taylor/voice7/build/pod')
from b7 import R7, SRC, CANDS, src_clip, src_text
LV = {'hmod:W1': {'formant': 1.10, 'pitch_st': 0.0, 'range': 1.0, 'ap_gamma': 0.75},
      'hmod:W2': {'formant': 1.12, 'pitch_st': -0.5, 'range': 1.0, 'ap_gamma': 0.7},
      'gmod:W1': {'formant': 1.09, 'pitch_st': 2.0, 'range': 1.25, 'ap_gamma': 0.75},
      'gmod:W2': {'formant': 1.11, 'pitch_st': 2.0, 'range': 1.3, 'ap_gamma': 0.7}}


def world(src, dst, lv, fs=44100):
    x, _ = librosa.load(src, sr=fs, mono=True); x = np.ascontiguousarray(x.astype(np.float64))
    f0, t = pw.harvest(x, fs, f0_floor=75.0, f0_ceil=600.0, frame_period=5.0)
    sp = pw.cheaptrick(x, f0, t, fs); ap = pw.d4c(x, f0, t, fs)
    n = sp.shape[1]; k = np.arange(n)
    src_k = np.clip(k / lv['formant'], 0, n - 1)
    sp2 = np.ascontiguousarray(np.stack([np.interp(src_k, k, row) for row in sp]))
    v = f0 > 0; med = np.median(f0[v])
    f02 = f0.copy()
    f02[v] = np.exp(np.log(med) + lv['range'] * (np.log(f0[v]) - np.log(med)) + lv['pitch_st'] * np.log(2) / 12)
    ap2 = np.ascontiguousarray(np.clip(ap, 1e-6, 1.0) ** lv['ap_gamma'])
    y = pw.synthesize(np.ascontiguousarray(f02), sp2, ap2, fs, frame_period=5.0)
    pk = float(np.abs(y).max()); y = y * (0.95 / pk) if pk > 0.95 else y
    sf.write(dst, y.astype(np.float32), fs, subtype='PCM_16')
    return round(float(med), 1), round(float(np.median(f02[v])), 1)


for spec in sys.argv[1].split(','):
    v, lk = spec.split(':'); lv = LV[spec]; c = CANDS[v]
    sub = f'{v}@{lk}'; d = f'{R7}/{sub}'; os.makedirs(d, exist_ok=True)
    meta = {'variant': v, 'kind': c['kind'], 'dir': sub, 'drives': {}, 'f0': {},
            'mod': {'tool': 'pyworld 0.3.5 (WORLD: harvest, CheapTrick, D4C, synthesize), frame period 5 ms, 44.1 kHz', **lv,
                    'formant_rule': 'spectral envelope frequency axis scaled by formant', 'pitch_rule': 'log-F0: median + range*(lf0 - median) + pitch_st',
                    'ap_rule': 'aperiodicity ** ap_gamma'}}
    done = {}
    for drive, (skey, clip) in c['perf'].items():
        fn = f'{skey}_{clip}.wav'
        if fn not in done:
            done[fn] = world(src_clip(skey, clip), f'{d}/{fn}', lv); meta['f0'][fn] = {'before': done[fn][0], 'after': done[fn][1]}
        meta['drives'][drive] = {'file': fn, 'text': src_text(skey, clip), 'perf': [SRC[skey]['id'], clip]}
    json.dump(meta, open(f'{d}/meta.json', 'w'), indent=1)
    print('built', sub, meta['f0'], flush=True)
print('WORLD-DONE', flush=True)
