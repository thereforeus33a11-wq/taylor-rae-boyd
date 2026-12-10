"""Pitch caps for the chosen variant references (help venv): per drive, if the reference's median F0 is above
PITCH_CAP[drive], write a pitch-lowered copy (Praat Change gender: formant 1.0, new median = cap, range 1.0, duration 1.0)
and its Ming cut, and point the drive at them. Recorded in meta.json under pitch_cap. Usage: capref.py dir1,dir2"""
import json, os, sys
import numpy as np, parselmouth, soundfile as sf
from parselmouth.praat import call
sys.path.insert(0, '/workspace/taylor/voice7/build/pod')
from b7 import R7, PITCH_CAP


def med(p):
    pt = parselmouth.Sound(p).to_pitch_ac(time_step=0.01, pitch_floor=75, pitch_ceiling=600)
    f = pt.selected_array['frequency']; f = f[f > 0]; return float(np.median(f))


def lower(src, dst, target):
    out = call(parselmouth.Sound(src), 'Change gender', 75, 600, 1.0, target, 1.0, 1.0)
    w = out.values.reshape(-1); pk = float(np.abs(w).max())
    if pk > 0.95: w = w * (0.95 / pk)
    sf.write(dst, w, int(out.sampling_frequency), subtype='PCM_16')


for sub in sys.argv[1].split(','):
    d = f'{R7}/{sub}'; meta = json.load(open(f'{d}/meta.json')); meta.setdefault('pitch_cap', {})
    for drive, r in meta['drives'].items():
        if '__' in r['file']: continue
        m0 = med(f"{d}/{r['file']}"); cap = PITCH_CAP[drive]
        if m0 <= cap: meta['pitch_cap'][drive] = {'file': r['file'], 'median_hz': round(m0, 1), 'cap': cap, 'changed': False}; continue
        base = r['file'][:-4]; nf = f'{base}__{drive}.wav'; nc = f'{base}__{drive}_ming.wav'
        lower(f"{d}/{r['file']}", f'{d}/{nf}', cap); lower(f"{d}/{r['ming_cut']}", f'{d}/{nc}', cap)
        meta['pitch_cap'][drive] = {'from': r['file'], 'median_hz': round(m0, 1), 'cap': cap, 'changed': True,
                                    'shift_st': round(12 * np.log2(cap / m0), 2), 'after_hz': round(med(f'{d}/{nf}'), 1)}
        r['file'], r['ming_cut'] = nf, nc
    json.dump(meta, open(f'{d}/meta.json', 'w'), indent=1)
    print(sub, {k: (v['median_hz'], v.get('after_hz')) for k, v in meta['pitch_cap'].items()}, flush=True)
print('CAP-DONE', flush=True)
