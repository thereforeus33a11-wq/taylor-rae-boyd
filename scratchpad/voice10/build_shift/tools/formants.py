"""formants.py files...: Praat F0 median and median F1-F3 (Burg, max formant 5000 Hz for male-range check and 5500 Hz) on voiced frames."""
import sys, numpy as np, parselmouth
for p in sys.argv[1:]:
    s = parselmouth.Sound(p)
    pt = s.to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=500)
    f0 = pt.selected_array['frequency']
    out = [p.split('/')[-2] + '/' + p.split('/')[-1], f'F0 {np.median(f0[f0 > 0]):.0f}']
    for mx in (5000, 5500):
        fm = s.to_formant_burg(time_step=0.01, max_number_of_formants=5, maximum_formant=mx)
        ts = [pt.get_time_from_frame_number(i + 1) for i in range(pt.get_number_of_frames())]
        v = [(fm.get_value_at_time(1, t), fm.get_value_at_time(2, t), fm.get_value_at_time(3, t)) for t, f in zip(ts, f0) if f > 0]
        v = np.array([x for x in v if not any(np.isnan(x))])
        out.append(f'max{mx}: F1 {np.median(v[:, 0]):.0f} F2 {np.median(v[:, 1]):.0f} F3 {np.median(v[:, 2]):.0f}')
    print(' | '.join(out))
