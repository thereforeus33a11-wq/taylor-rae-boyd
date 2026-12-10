"""Negative calibration: the same measures on the round-7 sources and outputs the user called 'old lady voices'.
Each file is cut into ~6 s pieces (as if they were clips). Prints one JSON line per file."""
import sys, os, json
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cvlib
for p in sys.argv[1:]:
    x, sr = sf.read(p, dtype='float64', always_2d=True); x = x.mean(1)
    n = int(6 * sr); rows = []
    for a in range(0, len(x) - n // 2, n):
        r = cvlib.feats(x[a:a + n], sr)
        if r: rows.append(r)
    print(json.dumps({'file': os.path.basename(p), **cvlib.aggregate(rows)}), flush=True)
