"""Validation controls for blandness.py: re-synthesise a wav with its F0 excursions scaled (PSOLA, Praat).
k = 0 -> monotone, 0.5 -> flattened, 1 -> resynthesised original, 1.8 -> exaggerated. Timing is untouched.
Usage: python controls.py <in.wav> <out_dir>"""
import os, sys
import numpy as np
import parselmouth
from parselmouth.praat import call

src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
snd = parselmouth.Sound(src).convert_to_mono()
f = snd.to_pitch_ac(time_step=0.01, pitch_floor=70, pitch_ceiling=650).selected_array['frequency']
med = float(np.median(f[f > 0]))
base = os.path.splitext(os.path.basename(src))[0]
for k in (0.0, 0.5, 1.0, 1.8):
    man = call(snd, "To Manipulation", 0.01, 70, 650)
    pt = call(man, "Extract pitch tier")
    call(pt, "Formula", f"{med} * (self / {med}) ^ {k}")
    call([pt, man], "Replace pitch tier")
    res = call(man, "Get resynthesis (overlap-add)")
    res.save(os.path.join(out, f"{base}_k{k:.1f}.wav"), "WAV")
    print(base, k)
