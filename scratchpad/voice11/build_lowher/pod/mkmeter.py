"""mkmeter.py OUT.flac 'glob' [gap_s]: montage for the youth meter (help venv): each clip -18 LUFS, peak <= -1 dBFS,
16 kHz mono FLAC (small for download; the meter works at 16 kHz)."""
import glob, sys, numpy as np, soundfile as sf, librosa, pyloudnorm
out, pat = sys.argv[1], sys.argv[2]; gap = float(sys.argv[3]) if len(sys.argv) > 3 else 0.4
mt = pyloudnorm.Meter(16000); parts = []
for p in sorted(glob.glob(pat)):
    w, sr = sf.read(p, dtype='float32')
    if w.ndim > 1: w = w.mean(1)
    if sr != 16000: w = librosa.resample(w, orig_sr=sr, target_sr=16000, res_type='soxr_vhq')
    w = w * 10 ** ((-18 - mt.integrated_loudness(w)) / 20); pk = np.abs(w).max()
    if pk > 0.891: w = w * (0.891 / pk)
    parts += [w, np.zeros(int(gap * 16000), np.float32)]
sf.write(out, np.concatenate(parts[:-1]), 16000, format='FLAC', subtype='PCM_16'); print(out, len(parts) // 2)
