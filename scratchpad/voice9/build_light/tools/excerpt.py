"""excerpt.py <variant dir>: screen excerpt for the cheap judge = lines 1, 4, 5, 10 (warm, flare, gossip laugh, soft), 0.5 s gaps."""
import sys, numpy as np, soundfile as sf
d = sys.argv[1]; parts = []
for n in ('l01', 'l04', 'l05', 'l10'):
    w, sr = sf.read(f'{d}/{n}.wav', dtype='float32'); parts += [w, np.zeros(int(0.5 * sr), np.float32)]
x = np.concatenate(parts[:-1]); sf.write(f'{d}/screen_excerpt.wav', x, sr, subtype='PCM_16'); print(d, round(len(x) / sr, 1))
