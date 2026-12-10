"""Cheap one-speaker check for a GLOBE_V2 id: per-clip median F0 (Praat) over all downloaded clips.
A single speaker keeps clip medians close (a few semitones); a mixed id (several people under one id) spreads widely.
venv/bin/python -I tools/onespk.py <dl_dir> <spk> [...]  -> prints JSON per id."""
import sys, os, json
import numpy as np, soundfile as sf, parselmouth
DL = sys.argv[1]
for spk in sys.argv[2:]:
    clips = json.load(open(f'{DL}/{spk}/meta.json'))['clips']; med = []
    for c in clips:
        a, r = sf.read(f"{DL}/{spk}/{c['file']}", dtype='float64')
        if a.ndim > 1: a = a.mean(1)
        p = parselmouth.Sound(a, sampling_frequency=r).to_pitch(time_step=0.01, pitch_floor=70, pitch_ceiling=500)
        f = p.selected_array['frequency']; f = f[f > 0]
        if len(f) > 20: med.append(float(np.median(f)))
    med = np.array(med); st = 12 * np.log2(med / np.median(med))
    print(json.dumps({'spk': spk, 'clips': len(med), 'f0_median_of_clips': round(float(np.median(med)), 1),
                      'iqr_st': round(float(np.percentile(st, 75) - np.percentile(st, 25)), 2),
                      'share_off_4st': round(float(np.mean(np.abs(st) > 4)), 3)}), flush=True)
