"""Light WORLD timbre change of her reference clips (help venv, CPU). Same rules as voice7 world_mod.py:
harvest F0 (75-600 Hz), CheapTrick envelope, D4C aperiodicity, frame period 5 ms, at the clip's own 24 kHz rate;
envelope frequency axis scaled by 'formant'; log-F0 + pitch_st (range 1.0 = no stretch); aperiodicity untouched
(ap_gamma 1.0 = no added breath). Usage: run9.sh help build_light/pod/mkrefs_light.py [cfg,cfg]"""
import json, os, sys
import numpy as np, pyworld as pw, soundfile as sf
sys.path.insert(0, '/workspace/taylor/voice9/build_light/pod')
from bl import LEVELS, REF_IDS, REFS_IN, RL, REFTXT


def world(src, dst, lv):
    x, fs = sf.read(src, dtype='float64')
    if x.ndim > 1: x = x.mean(1)
    x = np.ascontiguousarray(x)
    f0, t = pw.harvest(x, fs, f0_floor=75.0, f0_ceil=600.0, frame_period=5.0)
    sp = pw.cheaptrick(x, f0, t, fs); ap = pw.d4c(x, f0, t, fs)
    n = sp.shape[1]; k = np.arange(n)
    src_k = np.clip(k / lv['formant'], 0, n - 1)
    sp2 = np.ascontiguousarray(np.stack([np.interp(src_k, k, row) for row in sp]))
    v = f0 > 0; med = np.median(f0[v])
    f02 = f0.copy()
    f02[v] = np.exp(np.log(med) + lv['range'] * (np.log(f0[v]) - np.log(med)) + lv['pitch_st'] * np.log(2) / 12)
    ap2 = np.ascontiguousarray(np.clip(ap, 1e-6, 1.0) ** lv['ap_gamma'])
    y = pw.synthesize(np.ascontiguousarray(f02), sp2, ap2, fs, frame_period=5.0)
    y = y[:len(x)]
    # keep the clip's own level (WORLD resynthesis changes it a little)
    rx, ry = np.sqrt(np.mean(x ** 2)), np.sqrt(np.mean(y ** 2))
    if ry > 0: y = y * (rx / ry)
    pk = float(np.abs(y).max()); y = y * (0.95 / pk) if pk > 0.95 else y
    sf.write(dst, y.astype(np.float32), fs, subtype='PCM_16')
    return round(float(med), 1), round(float(np.median(f02[v])), 1)


def praat(src, dst, lv):
    import parselmouth
    from parselmouth.praat import call
    snd = parselmouth.Sound(src)
    def med(s):
        f = s.to_pitch_ac(time_step=0.01, pitch_floor=75, pitch_ceiling=600).selected_array['frequency']; return float(np.median(f[f > 0]))
    m0 = med(snd); out = call(snd, 'Change gender', 75, 600, lv['formant'], m0 * 2 ** (lv['pitch_st'] / 12), lv['range'], 1.0)
    y = out.values.reshape(-1); pk = float(np.abs(y).max())
    if pk > 0.95: y = y * (0.95 / pk)
    sf.write(dst, y.astype(np.float32), int(out.sampling_frequency), subtype='PCM_16')
    return round(m0, 1), round(med(parselmouth.Sound(dst)), 1)


cfgs = sys.argv[1].split(',') if len(sys.argv) > 1 else [c for c in LEVELS if c != 'raw']
for cfg in cfgs:
    lv = LEVELS[cfg]; d = f'{RL}/{cfg}'; os.makedirs(d, exist_ok=True)
    tool = 'praat-parselmouth 0.4.7, Change gender (PSOLA), pitch floor 75 / ceiling 600, duration 1.0' if lv.get('tool') == 'praat' else 'pyworld 0.3.5 (WORLD: harvest, CheapTrick, D4C, synthesize), frame period 5 ms, 24 kHz'
    meta = {'cfg': cfg, 'mod': {'tool': tool, **lv,
                                'formant_rule': 'spectral envelope frequency axis scaled by formant',
                                'pitch_rule': 'log-F0: median + range*(lf0 - median) + pitch_st', 'ap_rule': 'aperiodicity ** ap_gamma (1.0 = unchanged)',
                                'level_rule': 'output RMS matched to the input clip'}, 'refs': {}}
    for rid in REF_IDS:
        b, a = (praat if lv.get('tool') == 'praat' else world)(f'{REFS_IN}/{rid}.wav', f'{d}/{rid}.wav', lv)
        meta['refs'][rid] = {'file': f'{rid}.wav', 'text': REFTXT[rid]['text'], 'mood': REFTXT[rid]['mood'], 'f0_before': b, 'f0_after': a}
    json.dump(meta, open(f'{d}/meta.json', 'w'), indent=1)
    print('built', cfg, flush=True)
print('REFS-DONE', flush=True)
