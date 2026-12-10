"""Make the two halves (lines 1-5, lines 6-10) of a pack, 0.6 s gaps, 24 kHz, from the packed per-line wavs.
Usage: python -I halves.py PACK_DIR   -> PACK_DIR/half_1to5.wav, half_6to10.wav"""
import sys, numpy as np, soundfile as sf
d = sys.argv[1]
for name, ls in (('half_1to5', range(0, 5)), ('half_6to10', range(5, 10))):
    parts = []
    for i in ls:
        w, sr = sf.read(f'{d}/l{i}.wav', dtype='float32'); assert sr == 24000
        parts += [w, np.zeros(int(0.6 * sr), dtype=np.float32)]
    sf.write(f'{d}/{name}.wav', np.concatenate(parts[:-1]), 24000, subtype='PCM_16')
print('halves ok', d)
