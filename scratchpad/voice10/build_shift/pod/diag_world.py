"""diag_world.py IN OUT FORMANT PITCH_ST RANGE AP_GAMMA: one WORLD pass (bs.world_apply rules) on one file, for diagnostics
only (what makes the voice read as a woman: intonation range or breathiness?). help venv, CPU."""
import sys, numpy as np, soundfile as sf
sys.path.insert(0, '/workspace/taylor/voice10/build_shift/pod')
from bs import world_analyse, world_apply
i, o = sys.argv[1], sys.argv[2]
lv = {'formant': float(sys.argv[3]), 'pitch_st': float(sys.argv[4]), 'range': float(sys.argv[5]), 'ap_gamma': float(sys.argv[6])}
x, fs = sf.read(i, dtype='float64')
if x.ndim > 1: x = x.mean(1)
f0, sp, ap = world_analyse(x, fs)
y, b, a = world_apply(x, fs, f0, sp, ap, lv)
sf.write(o, y.astype(np.float32), fs, subtype='PCM_16'); print(o, lv, round(b, 1), round(a, 1))
