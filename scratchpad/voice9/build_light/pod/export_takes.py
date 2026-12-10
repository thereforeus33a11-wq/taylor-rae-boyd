"""export_takes.py CFG VID: every full take at 24 kHz, -18 LUFS, peak <= -1 dBFS -> export/VID/l<i>_t<k>.wav + tar (help venv)."""
import glob, os, sys, subprocess, numpy as np, soundfile as sf, librosa, pyloudnorm
B = '/workspace/taylor/voice9/build_light'; cfg, vid = sys.argv[1], sys.argv[2]
out = f'{B}/export/{vid}'; os.makedirs(out, exist_ok=True); mt = pyloudnorm.Meter(24000)
for p in sorted(glob.glob(f'{B}/takes/{cfg}/vox_full/l*_t*.wav')):
    w, sr = sf.read(p, dtype='float32')
    if w.ndim > 1: w = w.mean(1)
    if sr != 24000: w = librosa.resample(w, orig_sr=sr, target_sr=24000, res_type='soxr_vhq')
    w = w * 10 ** ((-18 - mt.integrated_loudness(w)) / 20); pk = np.abs(w).max()
    if pk > 0.891: w = w * (0.891 / pk)
    sf.write(f'{out}/{os.path.basename(p)}', w.astype(np.float32), 24000, subtype='PCM_16')
subprocess.run(f'cd {B}/export && tar cf {B}/export_{vid}.tar {vid}', shell=True, check=True); print('EXPORT-DONE', vid)
