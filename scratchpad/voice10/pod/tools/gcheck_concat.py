"""Concatenate 4 clips per listed person (16 kHz mono) for an age/gender-model check. Usage: python -I gcheck_concat.py OUT_DIR id1 id2 ..."""
import json, os, sys
import numpy as np, soundfile as sf, soxr
P = json.load(open('/workspace/taylor/voice10/strangers/people_v10.json'))
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
for s in sys.argv[2:]:
    xs = []
    for p in P[s][:4]:
        x, sr = sf.read(p, dtype='float64')
        if x.ndim > 1: x = x.mean(1)
        xs += [soxr.resample(x, sr, 16000), np.zeros(4800)]
    y = np.concatenate(xs); y = 0.5 * y / (np.abs(y).max() + 1e-9)
    sf.write(f"{OUT}/{s.replace(':', '_')}.wav", y.astype(np.float32), 16000, subtype='PCM_16')
    print(s, round(len(y) / 16000, 1))
