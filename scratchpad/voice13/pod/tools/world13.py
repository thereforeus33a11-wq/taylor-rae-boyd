"""Pitch/formant step + shelf on a set of converted files (help venv, CPU; -I). world11m.py 'auto:HZ' method: one shift
for the whole set, from the median of the files' Praat F0 medians to HZ (clamped to +-4.5 st); formant x F (0.90-1.10);
then the round-12 zero-phase high shelf (+DB, raised cosine 3->6 kHz; flat12.shelf). DB 0 = no shelf.
Usage: world13.py SRC_DIR OUT_DIR HZ F DB   (all *.wav in SRC_DIR). world.json in OUT_DIR."""
import json, os, sys, glob
sys.path.insert(0, '/workspace/taylor/voice13/tools')
from c13 import *
from flat12 import shelf
import numpy as np, soundfile as sf, librosa
src, dst, HZ, F, DB = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
assert 0.90 <= F <= 1.10
os.makedirs(dst, exist_ok=True); fs = 24000
fl = sorted(glob.glob(f'{src}/*.wav'))
m0 = float(np.median([f0_median(p)[0] for p in fl]))
ST = round(float(np.clip(12 * np.log2(HZ / m0), -4.5, 4.5)), 2)
meta = {'src': src, 'target_hz': HZ, 'set_f0_median_before': round(m0, 1), 'pitch_st': ST, 'formant': F, 'shelf_db': DB, 'files': {}}
for p in fl:
    x, _ = librosa.load(p, sr=fs)
    y = world_shift(x, fs, ST, F) if (abs(ST) > 0.01 or F != 1.0) else x.astype(np.float64)
    if DB: y = shelf(y, fs, DB, 3000, 6000)
    o = f'{dst}/{os.path.basename(p)}'; sf.write(o, y.astype(np.float32), fs, subtype='PCM_16')
    meta['files'][os.path.basename(p)] = round(f0_median(o)[0], 1)
meta['set_f0_median_after'] = round(float(np.median(list(meta['files'].values()))), 1)
json.dump(meta, open(f'{dst}/world.json', 'w'), indent=1)
print('WORLD13-DONE', dst, ST, meta['set_f0_median_after'], flush=True)
