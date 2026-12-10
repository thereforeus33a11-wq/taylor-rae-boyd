"""Pooled F0 of a montage (Praat autocorrelation, 10 ms, 60-500 Hz): mean, median, p5, p95 in Hz. Usage: f0_montage.py a.wav ..."""
import sys, json, numpy as np, parselmouth
for p in sys.argv[1:]:
    f = parselmouth.Sound(p).to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=500).selected_array['frequency']; f = f[f > 0]
    print(json.dumps({'file': p, 'f0_mean_hz': round(float(f.mean()), 1), 'f0_median_hz': round(float(np.median(f)), 1),
                      'p5_hz': round(float(np.percentile(f, 5)), 1), 'p95_hz': round(float(np.percentile(f, 95)), 1)}))
