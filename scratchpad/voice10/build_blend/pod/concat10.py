"""Concatenate clips (24 kHz mono, 0.4 s gaps, -20 LUFS) for meter checks. Usage: concat10.py OUT.wav MAXS f1 f2 ..."""
import sys, numpy as np, soundfile as sf, librosa, pyloudnorm as pyln
out, maxs = sys.argv[1], float(sys.argv[2]); a = []
for p in sys.argv[3:]:
    w = librosa.load(p, sr=24000)[0]; a += [w, np.zeros(int(0.4 * 24000), dtype=np.float32)]
    if sum(len(x) for x in a) > maxs * 24000: break
x = np.concatenate(a)[:int(maxs * 24000)]
g = -20.0 - pyln.Meter(24000).integrated_loudness(x); x = x * 10 ** (g / 20); pk = float(np.abs(x).max()); x = x * (0.891 / pk) if pk > 0.891 else x
sf.write(out, x, 24000, subtype='PCM_16'); print(out, round(len(x) / 24000, 1))
