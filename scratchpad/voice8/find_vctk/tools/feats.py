"""Local voice measurements (youth / rasp / brightness proxies)."""
import numpy as np, parselmouth
from parselmouth.praat import call

def measure(y, sr):
    y = np.asarray(y, dtype=np.float64)
    if y.ndim > 1: y = y.mean(axis=1)
    snd = parselmouth.Sound(y, sampling_frequency=sr)
    pitch = snd.to_pitch_ac(time_step=0.01, pitch_floor=100, pitch_ceiling=600)
    f0 = pitch.selected_array['frequency']; f0 = f0[f0 > 0]
    out = {'dur': len(y) / sr}
    if len(f0) < 20:
        return out
    st = 12 * np.log2(f0 / 100.0)
    out.update(f0_med=float(np.median(f0)), f0_p5=float(np.percentile(f0, 5)), f0_p95=float(np.percentile(f0, 95)),
               f0_sd_st=float(np.std(st)), f0_range_st=float(np.percentile(st, 95) - np.percentile(st, 5)),
               voiced_frac=float(len(f0) / max(1, pitch.get_number_of_frames())))
    harm = snd.to_harmonicity_cc(time_step=0.01, minimum_pitch=100)
    h = harm.values[harm.values > -199]
    out['hnr'] = float(np.mean(h)) if len(h) else None
    pp = call(snd, 'To PointProcess (periodic, cc)', 100, 600)
    out['jitter'] = float(call(pp, 'Get jitter (local)', 0, 0, 0.0001, 0.02, 1.3))
    out['shimmer'] = float(call([snd, pp], 'Get shimmer (local)', 0, 0, 0.0001, 0.02, 1.3, 1.6))
    # spectral: frames with energy (speech), centroid + band ratios
    n = int(0.032 * sr); hop = int(0.01 * sr)
    win = np.hanning(n)
    frames = np.lib.stride_tricks.sliding_window_view(y, n)[::hop] * win
    spec = np.abs(np.fft.rfft(frames, axis=1)) ** 2
    freqs = np.fft.rfftfreq(n, 1 / sr)
    e = spec.sum(axis=1); thr = np.percentile(e, 60)
    sp = spec[e >= thr]
    tot = sp.sum(axis=1) + 1e-12
    out['centroid'] = float(np.mean((sp * freqs).sum(axis=1) / tot))
    lo = sp[:, (freqs >= 50) & (freqs < 1000)].sum(axis=1); hi = sp[:, (freqs >= 1000) & (freqs < 5000)].sum(axis=1)
    out['alpha_db'] = float(np.mean(10 * np.log10((hi + 1e-12) / (lo + 1e-12))))
    out['hf_db'] = float(np.mean(10 * np.log10((sp[:, (freqs >= 5000) & (freqs < 10000)].sum(axis=1) + 1e-12) / tot)))
    # noise floor: quietest 10% frames vs loudest 10%
    edb = 10 * np.log10(e + 1e-12)
    out['snr_est'] = float(np.percentile(edb, 95) - np.percentile(edb, 5))
    # formants (speech frames only, voiced)
    try:
        fm = snd.to_formant_burg(time_step=0.01, max_number_of_formants=5, maximum_formant=5500)
        ts = [pitch.get_time_from_frame_number(i + 1) for i in range(pitch.get_number_of_frames())]
        vf = pitch.selected_array['frequency'] > 0
        F1 = []; F2 = []; F3 = []
        for t, v in zip(ts, vf):
            if not v: continue
            a = fm.get_value_at_time(1, t); b = fm.get_value_at_time(2, t); c = fm.get_value_at_time(3, t)
            if a == a and b == b and c == c: F1.append(a); F2.append(b); F3.append(c)
        out['F1'] = float(np.median(F1)); out['F2'] = float(np.median(F2)); out['F3'] = float(np.median(F3))
    except Exception:
        pass
    return out
