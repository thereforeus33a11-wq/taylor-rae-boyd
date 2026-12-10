"""voice12 VERIFY: median F0 per line on the lines cut from the packed MP3s, with the judge's settings
(Praat autocorrelation, 10 ms, 60-500 Hz, median of voiced frames); overall = median of the 10 line medians.
Compared with JUDGE.json (gate 5 f0_per_line) and with PROVENANCE.json. Also a 75-600 Hz run and an octave-error guard.
Usage: python -I f0_check12.py work_dir JUDGE.json PROVENANCE.json out.json"""
import json, sys
import numpy as np
import parselmouth

W, JF, PV, OUT = sys.argv[1:5]
jv = json.load(open(JF))['voices']
pv = json.load(open(PV))['voices_in_pack']
MAP = {'G': ('G_noflat', 'Taylor_v12_gruff_did_not_pass.mp3'), 'P': ('P_flat', 'Taylor_v12_smooth_did_not_pass.mp3'),
       'B': ('nBf', 'Taylor_v12_blend_did_not_pass.mp3'), 'A': ('MX6', 'Taylor_v11_A_for_comparison.mp3')}


def f0(p, lo, hi):
    f = parselmouth.Sound(p).to_pitch_ac(time_step=0.01, pitch_floor=lo, pitch_ceiling=hi).selected_array['frequency']
    return f[f > 0]


def find(d, keys):
    """first value in nested dict d whose key is in keys"""
    if isinstance(d, dict):
        for k, v in d.items():
            if k in keys:
                return v
            r = find(v, keys)
            if r is not None:
                return r
    return None


res = {}
for L, (vid, fn) in MAP.items():
    per, per2, octs = [], [], []
    for i in range(1, 11):
        p = f'{W}/{L}_l{i:02d}_44k.wav'
        v = f0(p, 60, 500); m = float(np.median(v)); per.append(round(m, 1))
        per2.append(round(float(np.median(f0(p, 75, 600))), 1))
        octs.append(round(float(np.mean((v > 1.9 * m) | (v < 0.53 * m))), 3))
    g5 = jv[vid]['gates']['g5_low_gruff']
    j = g5['f0_per_line']
    pg = pv.get(fn, {}).get('gates', {}).get('5_low_gruff', {}) if fn in pv else {}
    res[L] = {'id': vid, 'per_line_hz': per, 'per_line_hz_75_600': per2,
              'median_of_line_medians': round(float(np.median(per)), 1),
              'h1_median': round(float(np.median(per[:5])), 1), 'h2_median': round(float(np.median(per[5:])), 1),
              'lines_outside_120_165': [i + 1 for i, x in enumerate(per) if not 120 <= x <= 165],
              'octave_suspect_share_max': max(octs),
              'judge_per_line': j, 'judge_median': g5['f0_median_hz'], 'judge_outside': g5['lines_outside_120_165'],
              'max_abs_diff_vs_judge_hz': round(float(np.max(np.abs(np.array(per) - np.array(j)))), 2),
              'provenance_median': find(pg, {'speaking_pitch_hz_median_of_lines', 'f0_median_hz'}),
              'provenance_per_line': find(pg, {'pitch_per_line_hz', 'f0_per_line'}),
              'gate5_pitch_pass': bool(120 <= float(np.median(per)) <= 165)}
    print(L, vid, res[L]['median_of_line_medians'], per, 'judge', res[L]['judge_median'], 'maxdiff', res[L]['max_abs_diff_vs_judge_hz'],
          'prov', res[L]['provenance_median'], 'outside', res[L]['lines_outside_120_165'], 'judge outside', res[L]['judge_outside'],
          'oct', res[L]['octave_suspect_share_max'], flush=True)
json.dump(res, open(OUT, 'w'), indent=1)
