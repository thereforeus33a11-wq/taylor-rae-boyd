"""Round-13 prompt/conditioning assembly and the vocal-tract measures (help venv, CPU; -I).
  c5c6   C5 prompts: her T1 segment (the line's drive, delivery pick) + 0.3 s + D_T1 bank sentence (mood map, same delivery)
         -> bank13/C5prompts/<d>/l<i>.wav ; C6 conditioning: T2-converted D bank sentences of that delivery, the mapped one
         first, then the others in bank order, joined (0.15 s gaps) to >= 10 s -> bank13/C6cond/<d>/l<i>.wav
  dF NAME=GLOB [...]   formant dispersion dF = mean (F4-F1)/3 over voiced, loud frames (Praat Burg, 5 formants,
         ceiling 5000 Hz for men / 5500 Hz otherwise is NOT used: one ceiling 5250 Hz for every set so they compare),
         VTL = 34300 / (2 dF) cm; /s/-band centroid (4-10 kHz centroid of unvoiced high-energy frames, a proxy without
         phone labels); -> res/acoustics13_dF.json (merged)."""
import json, os, sys, glob
sys.path.insert(0, '/workspace/taylor/voice13/tools')
from c13 import *
import numpy as np, soundfile as sf, librosa, parselmouth
SR = 24000
op = sys.argv[1]
if op == 'c5c6':
    MM = {int(k): v for k, v in json.load(open(f'{V13}/build/moodmap13.json'))['test_line_to_bank'].items()}
    HP = json.load(open(f'{BANK}/her/segments.json'))['picks']
    g3, g15 = np.zeros(int(0.3 * SR), np.float32), np.zeros(int(0.15 * SR), np.float32)
    rec = {}
    for d in ('G', 'P', 'B'):
        os.makedirs(f'{BANK}/C5prompts/{d}', exist_ok=True); os.makedirs(f'{BANK}/C6cond/{d}', exist_ok=True)
        for i in range(10):
            b = MM[i]; hs = HP[DRIVE[i]][d]
            a = librosa.load(f'{BANK}/her/conv/T1/ref/{hs}.wav', sr=SR)[0]; c = librosa.load(f'{BANK}/D_T1/{d}/ref/b{b:02d}.wav', sr=SR)[0]
            sf.write(f'{BANK}/C5prompts/{d}/l{i}.wav', np.concatenate([a, g3, c]), SR, subtype='PCM_16')
            order = [b] + [x for x in sorted(BANK13) if x != b]; parts, tot, used = [], 0.0, []
            for x in order:
                p = f'{BANK}/D_T2/{d}/ref/b{x:02d}.wav'
                if not os.path.exists(p): continue
                y = librosa.load(p, sr=SR)[0]; parts += [y, g15]; tot += len(y) / SR + 0.15; used.append(x)
                if tot >= 10.0: break
            sf.write(f'{BANK}/C6cond/{d}/l{i}.wav', np.concatenate(parts[:-1]), SR, subtype='PCM_16')
            rec[f'{d}/l{i}'] = {'c5_her_seg': hs, 'c5_bank': b, 'c6_bank_order': used, 'c6_dur': round(tot, 2)}
    json.dump(rec, open(f'{BANK}/c5c6.json', 'w'), indent=1); print('C5C6-DONE', flush=True)
elif op == 'dF':
    out = f'{RES}/acoustics13_dF.json'; R = json.load(open(out)) if os.path.exists(out) else {}
    for a in sys.argv[2:]:
        name, g = a.split('=', 1); fl = sorted(glob.glob(g))[:40]
        dfs, cents = [], []
        for p in fl:
            snd = parselmouth.Sound(p)
            fm = snd.to_formant_burg(time_step=0.01, max_number_of_formants=5, maximum_formant=5250, window_length=0.025)
            pit = snd.to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=500)
            it = snd.to_intensity(time_step=0.01)
            imax = it.values.max()
            for t in np.arange(0.03, snd.duration - 0.03, 0.01):
                if pit.get_value_at_time(t) != pit.get_value_at_time(t) or pit.get_value_at_time(t) <= 0: continue
                if it.get_value(t) < imax - 15: continue
                F = [fm.get_value_at_time(k, t) for k in (1, 2, 3, 4)]
                if any(f != f for f in F) or not (F[0] < F[1] < F[2] < F[3]): continue
                dfs.append((F[3] - F[0]) / 3)
            x, sr = sf.read(p, dtype='float64')
            if x.ndim > 1: x = x.mean(1)
            if sr >= 20000:
                S = np.abs(librosa.stft(x, n_fft=1024, hop_length=256)) ** 2; f = librosa.fft_frequencies(sr=sr, n_fft=1024)
                hb = (f >= 4000) & (f <= min(10000, sr / 2 - 1)); lb = f < 1000
                e_h, e_l = S[hb].sum(0), S[lb].sum(0)
                sel = (e_h > 3 * e_l) & (e_h > np.percentile(e_h, 70))
                if sel.any(): cents.append(float(np.median((S[hb][:, sel] * f[hb][:, None]).sum(0) / S[hb][:, sel].sum(0))))
        dF = float(np.median(dfs)) if dfs else None
        R[name] = {'n_files': len(fl), 'n_frames': len(dfs), 'dF_hz': round(dF, 1) if dF else None,
                   'vtl_cm': round(34300 / (2 * dF), 2) if dF else None, 's_centroid_hz': round(float(np.median(cents)), 0) if cents else None,
                   'glob': g}
        print(name, R[name], flush=True)
    json.dump(R, open(out, 'w'), indent=1); print('DF-DONE', flush=True)
