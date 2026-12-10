"""DNN age (audeering wav2vec2 age-gender, CC BY-NC-SA 4.0, measurement only, weights streamed into RAM) on files."""
import sys, os, json, time
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
from math import gcd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agemodel
t = time.time(); m = agemodel.AgeGender(); print('loaded', round(time.time() - t, 1), file=sys.stderr, flush=True)
for p in sys.argv[1:]:
    x, sr = sf.read(p, dtype='float64', always_2d=True); x = x.mean(1)
    g = gcd(sr, 16000); x = resample_poly(x, 16000 // g, sr // g)
    t = time.time(); d = agemodel.estimate(m, x[:16000 * 120])
    print(json.dumps({'file': os.path.basename(p), **d, 'secs': round(time.time() - t, 1)}), flush=True)
