"""PLAN13 section 6 manipulation check measures (help venv, CPU; -I). From each set's timing files (align13 output) and audio:
 1. melody range = median over lines of the Praat F0 p10-p90 range (st)
 2. articulation rate = phone units per second of phone time (space/punctuation units, which hold the pauses, excluded)
 3. /s/ centroid = median over all /s/ units of the spectral centroid (Hz) of that segment
Then for each candidate: share of the way from P_flat toward D's P bank (pre-conversion) per measure; "took" = >= 0.40 on >= 2.
Usage: manip13.py OUT.json NAME=TIMING_GLOB [...]   (NAME 'P_flat' and 'D_P_bank' are the two ends)"""
import json, sys, glob
import numpy as np, soundfile as sf, parselmouth
R = {}
for a in sys.argv[2:]:
    name, g = a.split('=', 1); rng, rate, cen = [], [], []
    for tf in sorted(glob.glob(g)):
        T = json.load(open(tf)); wav = T['audio']['path']
        f = parselmouth.Sound(wav).to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=500).selected_array['frequency']; f = f[f > 0]
        if len(f) > 20: rng.append(12 * np.log2(np.percentile(f, 90) / np.percentile(f, 10)))
        ph = [p for p in T['phonemes'] if p['kind'] == 'ph']
        if ph: rate.append(len(ph) / sum(p['t1'] - p['t0'] for p in ph))
        x, sr = sf.read(wav, dtype='float64')
        if x.ndim > 1: x = x.mean(1)
        for p in T['phonemes']:
            if p['ph'] == 's' and p['t1'] - p['t0'] >= 0.02:
                seg = x[int(p['t0'] * sr):int(p['t1'] * sr)]
                S = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2; fr = np.fft.rfftfreq(len(seg), 1 / sr)
                if S.sum() > 0: cen.append(float((S * fr).sum() / S.sum()))
    R[name] = {'n_lines': len(rate), 'melody_range_st': round(float(np.median(rng)), 2) if rng else None,
               'artic_rate_phones_s': round(float(np.median(rate)), 2) if rate else None,
               's_centroid_hz': round(float(np.median(cen)), 0) if cen else None, 'n_s_segments': len(cen)}
    print(name, R[name], flush=True)
K = ('melody_range_st', 'artic_rate_phones_s', 's_centroid_hz')
if 'P_flat' in R and 'D_P_bank' in R:
    for n, r in R.items():
        if n in ('P_flat', 'D_P_bank'): continue
        sh = {}
        for k in K:
            a, b, c = R['P_flat'][k], R['D_P_bank'][k], r[k]
            sh[k] = round((c - a) / (b - a), 3) if None not in (a, b, c) and b != a else None
        r['share_toward_donor'] = sh
        r['performer_change_took'] = sum(1 for v in sh.values() if v is not None and v >= 0.40) >= 2
json.dump(R, open(sys.argv[1], 'w'), indent=1); print('MANIP13-DONE', flush=True)
