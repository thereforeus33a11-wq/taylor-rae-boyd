"""Concatenate wavs (24 kHz mono, 0.3 s gaps) for the local youth meter. Usage: concat.py out.wav in1.wav in2.wav ..."""
import sys, numpy as np, soundfile as sf, librosa
ws = [librosa.load(p, sr=24000)[0] for p in sys.argv[2:]]
g = np.zeros(int(0.3 * 24000), dtype=np.float32)
y = np.concatenate(sum([[w, g] for w in ws], [])[:-1])
sf.write(sys.argv[1], y, 24000, subtype='PCM_16'); print(sys.argv[1], round(len(y) / 24000, 1))
