"""mkexc.py OUT.wav take1 take2 ...: 24 kHz excerpt, each take -18 LUFS, 0.5 s gaps (help venv)."""
import sys, numpy as np, soundfile as sf, librosa, pyloudnorm
mt = pyloudnorm.Meter(24000); parts = []
for p in sys.argv[2:]:
    w, sr = sf.read(p, dtype='float32'); w = w.mean(1) if w.ndim > 1 else w
    if sr != 24000: w = librosa.resample(w, orig_sr=sr, target_sr=24000, res_type='soxr_vhq')
    w = w * 10 ** ((-18 - mt.integrated_loudness(w)) / 20); pk = np.abs(w).max(); w = w * (0.891 / pk) if pk > 0.891 else w
    parts += [w, np.zeros(12000, np.float32)]
sf.write(sys.argv[1], np.concatenate(parts[:-1]), 24000, subtype='PCM_16'); print('ok')
