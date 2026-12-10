"""Robustness of the youth meter to recording conditions and level (all in memory; nothing written but the JSON).
For each test file: original, + white noise at 30 / 20 dB SNR, 4 kHz low-pass (phone/MP3-like), 300-3400 Hz phone band,
-12 dB gain, 24 kHz -> 16 kHz is the meter's own resampling (always applied).
Usage: python -I robust.py out.json file1 file2 ..."""
import sys, os, json
import numpy as np
from scipy.signal import butter, sosfiltfilt
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import vfeat, agemodel, youth_meter

SR = vfeat.SR
rng = np.random.default_rng(7)


def noise(x, snr):
    p = np.mean(x[np.abs(x) > 0.02] ** 2)
    return x + rng.normal(0, np.sqrt(p / 10 ** (snr / 10)), len(x))


def lp(x, fc):
    return sosfiltfilt(butter(8, fc, 'low', fs=SR, output='sos'), x)


def bp(x, lo, hi):
    return sosfiltfilt(butter(6, [lo, hi], 'band', fs=SR, output='sos'), x)


VARIANTS = {'orig': lambda x: x, 'noise30': lambda x: noise(x, 30), 'noise20': lambda x: noise(x, 20),
            'lowpass4k': lambda x: lp(x, 4000), 'phone': lambda x: bp(x, 300, 3400), 'quiet-12dB': lambda x: x * 0.25}

if __name__ == '__main__':
    out = sys.argv[1]
    m = agemodel.AgeGender()
    orig_load = vfeat.load
    res = {}
    for p in sys.argv[2:]:
        x0 = orig_load(p, 120)
        for vn, fn in VARIANTS.items():
            x = fn(x0).astype(np.float64)
            pk = np.max(np.abs(x))
            xn = x / pk * 0.9 if vn != 'quiet-12dB' else x
            vfeat.load = lambda path, max_s=None, _x=xn: _x
            f = vfeat.features(p, 120)
            d = agemodel.estimate(m, xn)
            comp, s, v, basis, _ = youth_meter.score(f, d)
            comp_a, s_a, v_a, _, _ = youth_meter.score(f, None)
            res[f'{os.path.basename(p)}|{vn}'] = {'score': s, 'verdict': v, 'score_acoustic': s_a, 'verdict_acoustic': v_a,
                                                 'dnn_age': d['dnn_age_years'], 'hnr_c': f.get('hnr_db_central'),
                                                 'h1h2_c': f.get('h1h2_db_central'), 'f0_p20': f.get('f0_p20'),
                                                 'snr': youth_meter.quality(xn)['snr_db']}
            r = res[f'{os.path.basename(p)}|{vn}']
            print(f"{os.path.basename(p)[:32]:32s} {vn:10s} score {s:5.2f} {v:10s} acoustic {s_a:5.2f} {v_a:10s} age {r['dnn_age']:5.1f} "
                  f"hnr {r['hnr_c']:5.1f} h1h2 {r['h1h2_c']:5.1f} p20 {r['f0_p20']:5.0f} snr {r['snr']}", flush=True)
        vfeat.load = orig_load
    json.dump(res, open(out, 'w'), indent=1)
