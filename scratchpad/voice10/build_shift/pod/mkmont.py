"""Quick 24 kHz montage (help venv): mkmont.py OUT.wav 'glob' [gap_s] -> each clip -18 LUFS, peak <= -1 dBFS, gaps between."""
import glob, sys, numpy as np, soundfile as sf, librosa, pyloudnorm
out, pat = sys.argv[1], sys.argv[2]; gap = float(sys.argv[3]) if len(sys.argv) > 3 else 0.6
mt = pyloudnorm.Meter(24000); parts = []
for p in sorted(glob.glob(pat)):
    w, sr = sf.read(p, dtype='float32')
    if w.ndim > 1: w = w.mean(1)
    if sr != 24000: w = librosa.resample(w, orig_sr=sr, target_sr=24000, res_type='soxr_vhq')
    w = w * 10 ** ((-18 - mt.integrated_loudness(w)) / 20); pk = np.abs(w).max()
    if pk > 0.891: w = w * (0.891 / pk)
    parts += [w, np.zeros(int(gap * 24000), np.float32)]
sf.write(out, np.concatenate(parts[:-1]), 24000, subtype='PCM_16'); print(out, len(parts) // 2)
