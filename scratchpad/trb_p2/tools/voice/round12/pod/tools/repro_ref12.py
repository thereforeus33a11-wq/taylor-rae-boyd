"""voice12 PREP: the re-made t50 ref (repro_cbx12.py) vs the stored one, then the MX6 WORLD step (world11m.py exactly:
harvest 60-500 Hz, formant x1.02, +ST from refs/t50_a145f102/meta.json) on it vs the stored t50_a145f102 ref.
Compared by ECAPA / WavLM cosine and Praat F0 median (help venv). Usage: run12.sh help -I tools/repro_ref12.py v9r_026"""
import json, os, sys
sys.path.insert(0, '/workspace/taylor/voice12/tools'); sys.path.insert(0, '/workspace/taylor/voice10/tools')
from c12 import *
import numpy as np, soundfile as sf, librosa, pyworld as pw
from svemb import embed, cos, f0_median
rid = sys.argv[1]; d = f'{V12}/smoke/repro'; fs = 24000
mw = json.load(open(f'{MX_RB}/t50_a145f102/meta.json'))['world']; ST, F = mw['pitch_st'], mw['formant']
x, _ = librosa.load(f'{d}/t50_{rid}.wav', sr=fs); x = np.ascontiguousarray(x.astype(np.float64))
f0, t = pw.harvest(x, fs, f0_floor=60.0, f0_ceil=500.0, frame_period=5.0)
sp = pw.cheaptrick(x, f0, t, fs); ap = pw.d4c(x, f0, t, fs)
n = sp.shape[1]; k = np.arange(n); src_k = np.clip(k / F, 0, n - 1)
sp = np.ascontiguousarray(np.stack([np.interp(src_k, k, row) for row in sp]))
v = f0 > 0; f02 = f0.copy(); f02[v] = f0[v] * 2 ** (ST / 12)
y = pw.synthesize(np.ascontiguousarray(f02), sp, np.ascontiguousarray(ap), fs, frame_period=5.0)
pk = float(np.abs(y).max()); y = y * (0.95 / pk) if pk > 0.95 else y
sf.write(f'{d}/t50_a145f102_{rid}.wav', y.astype(np.float32), fs, subtype='PCM_16')
r = {'world_from_meta': {'pitch_st': ST, 'formant': F}}
for lab, a, b in (('t50', f'{d}/t50_{rid}.wav', f'{MX_RB}/t50/{rid}.wav'), ('t50_a145f102', f'{d}/t50_a145f102_{rid}.wav', f'{MX_RB}/t50_a145f102/{rid}.wav')):
    ea, eb = embed(a), embed(b)
    r[lab] = {'ecapa_remade_vs_stored': round(cos(ea['ecapa'], eb['ecapa']), 4), 'wavlm_remade_vs_stored': round(cos(ea['wavlm'], eb['wavlm']), 4),
              'f0_remade': round(f0_median(a), 1), 'f0_stored': round(f0_median(b), 1),
              'dur_remade': round(sf.info(a).duration, 2), 'dur_stored': round(sf.info(b).duration, 2)}
json.dump(r, open(f'{V12}/smoke/res/ref_repro.json', 'w'), indent=1)
print('REPRO-REF', json.dumps(r), flush=True)
