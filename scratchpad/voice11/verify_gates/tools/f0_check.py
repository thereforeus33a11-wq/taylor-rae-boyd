"""voice11 VERIFY: median F0 per line on the lines cut from the packed MP3s, the judge's settings
(Praat autocorrelation, 10 ms, 60-500 Hz, median of voiced frames); overall = median of the 10 line medians
(and median of all voiced frames). Compared with the judge's pod run (judge/res/f0.json) and PROVENANCE.
Also a 75-600 Hz run and octave-error guard (share of voiced frames above 2x or below 0.5x the line median).
Usage: python -I f0_check.py work_dir judge_f0.json provenance.json out.json"""
import json, sys
import numpy as np
import parselmouth

W, JF, PV, OUT = sys.argv[1:5]
jf = json.load(open(JF)); pv = json.load(open(PV))['voices_in_pack']
MAP = {'A': ('MX6', 'Taylor_v11_A_did_not_pass.mp3'), 'B': ('MX8', 'Taylor_v11_B_did_not_pass.mp3'),
       'C': ('r10_C', 'Taylor_v11_C_did_not_pass.mp3')}


def f0(p, lo, hi):
    f = parselmouth.Sound(p).to_pitch_ac(time_step=0.01, pitch_floor=lo, pitch_ceiling=hi).selected_array['frequency']
    return f[f > 0]


res = {}
for L, (vid, fn) in MAP.items():
    per, per2, allv, octs = [], [], [], []
    for i in range(1, 11):
        p = f'{W}/{L}_l{i:02d}_44k.wav'
        v = f0(p, 60, 500); m = float(np.median(v)); per.append(round(m, 1)); allv.append(v)
        per2.append(round(float(np.median(f0(p, 75, 600))), 1))
        octs.append(round(float(np.mean((v > 1.9 * m) | (v < 0.53 * m))), 3))
    av = np.concatenate(allv)
    j = jf[vid]['per_line']
    pvl = pv[fn]['gates']['5_low_gruff']
    res[L] = {'id': vid, 'per_line_hz': per, 'per_line_hz_75_600': per2,
              'median_of_line_medians': round(float(np.median(per)), 1),
              'median_all_voiced_frames': round(float(np.median(av)), 1),
              'h1_median': round(float(np.median(per[:5])), 1), 'h2_median': round(float(np.median(per[5:])), 1),
              'lines_outside_120_165': [i + 1 for i, x in enumerate(per) if not 120 <= x <= 165],
              'octave_suspect_share_per_line': octs,
              'judge_per_line': j, 'judge_median': jf[vid]['median_of_line_medians'],
              'max_abs_diff_vs_judge_hz': round(float(np.max(np.abs(np.array(per) - np.array(j)))), 2),
              'provenance_median': pvl['speaking_pitch_hz_median_of_lines'], 'provenance_per_line': pvl['pitch_per_line_hz'],
              'gate5_pitch_pass': bool(120 <= float(np.median(per)) <= 165)}
    print(L, vid, res[L]['median_of_line_medians'], per, 'judge', res[L]['judge_median'], 'maxdiff', res[L]['max_abs_diff_vs_judge_hz'],
          'prov', res[L]['provenance_median'], 'outside', res[L]['lines_outside_120_165'], 'oct', max(octs), flush=True)
json.dump(res, open(OUT, 'w'), indent=1)
