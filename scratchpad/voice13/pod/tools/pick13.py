"""voice13 take pick and pack (help venv, CPU; -I). Round-12 gpick.py rule unchanged (defects -> WER tier -> F0 window
-> artifact proxies -> naturalness), plus for C5 the style-switch defect (an F0 step > 4 st between neighbouring 0.3 s
medians inside one phrase). Usage: pick13.py ID=DIR[:FLATDIR] [...] [--pack]  (DIR relative to voice13; pack ->
build/<ID>/l0..l9.wav 24 kHz -20 LUFS peak <= -1 dBFS, montage_all10.wav, half_1to5.wav, half_6to10.wav, pick.json)."""
import json, os, re, sys
sys.path.insert(0, '/workspace/taylor/voice13/tools')
from c13 import *
G = V13
import numpy as np, soundfile as sf, librosa, pyloudnorm as pyln, parselmouth
import glob
M = {}
for _p in sorted(glob.glob(f'{G}/res/metrics_*.json')): M.update(json.load(open(_p)))
JB = json.load(open('/workspace/taylor/voice11/build_mix/res/take_metrics.json'))['JUMP_BAR']
F0_LO, F0_HI = map(float, os.environ.get('F0_BAND', '120,165').split(','))
SW = {}
EXCL = set(json.load(open(f'{G}/res/meter_exclude.json'))) if os.path.exists(f'{G}/res/meter_exclude.json') else set()   # takes over the youth bar


def style_switch(path):
    if path in SW: return SW[path]
    snd = parselmouth.Sound(f'{G}/{path}')
    f = snd.to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=500).selected_array['frequency']
    st = np.where(f > 0, 12 * np.log2(np.maximum(f, 1) / 100.0), np.nan)
    meds = [np.nanmedian(st[a:a + 30]) if np.sum(~np.isnan(st[a:a + 30])) >= 10 else np.nan for a in range(0, len(st) - 30, 10)]
    bad = False
    for a in range(len(meds) - 3):
        x, y = meds[a], meds[a + 3]
        if x == x and y == y and all(m == m for m in meds[a:a + 4]) and abs(y - x) > 4: bad = True; break
    SW[path] = bad
    return bad


def defects(x, key=None):
    f = []
    if x['wer'] > 0.15: f.append('wer')
    if not 100 <= x['f0'] <= 175: f.append('f0_register')
    if x['clip_runs'] > 0: f.append('clip')
    if x['max_pause'] > 1.2: f.append('pause')
    if x['lead'] > 1.5 or x['trail'] > 1.5: f.append('edge_silence')
    if x['jump'] > JB: f.append('warble')
    if key and '/C5_' in '/' + key and style_switch(key): f.append('style_switch')
    return f
def pflags(x):
    f = []
    if (x.get('f0_micro_jitter_cents_median') or 99) > 25: f.append('micro_jitter')
    if (x.get('shimmer_local_pct') or 99) > 10: f.append('shimmer')
    if (x.get('hiband_4_8k_rel_0_4k_db_voiced') or -99) < -36: f.append('dull_top')
    return f


def nat(x):
    return (x['live'] / 100 - 0.5 * x['wer'] - 0.01 * max(0, (x.get('f0_micro_jitter_cents_median') or 40) - 20)
            - 0.01 * max(0, (x.get('shimmer_local_pct') or 15) - 8))


def rank_key(x, key=None):
    return (len(defects(x, key)), 0 if x['wer'] <= 0.05 else 1, x['wer'] if defects(x, key) else 0, 0 if F0_LO <= x['f0'] <= F0_HI else 1,
            max(F0_LO - x['f0'], x['f0'] - F0_HI, 0), len(pflags(x)), -nat(x))


def slim(x):
    return {k: x.get(k) for k in ('wer', 'asr', 'f0', 'f0_range_st', 'live', 'f0_micro_jitter_cents_median', 'jitter_local_pct',
                                  'shimmer_local_pct', 'hnr_db_mean', 'cpps_db', 'hiband_4_8k_rel_0_4k_db_voiced', 'dur')}


pack = '--pack' in sys.argv
for a in [x for x in sys.argv[1:] if not x.startswith('--')]:
    vid, rest = a.split('='); d, fd = (rest.split(':') + [None])[:2]
    pick = {}
    for i in range(10):
        ks = sorted(k for k in M if k.startswith(d + '/') and re.search(rf'/l{i}_t\d+\.wav$', k) and k not in EXCL)
        if not ks: continue
        order = sorted(ks, key=lambda k: rank_key(M[k], k))
        best = order[0]; note = ''
        use = best
        if fd:
            fk = lambda k: f'{fd}/{os.path.basename(k)}'
            good = [k for k in order if fk(k) in M and not defects(M[fk(k)], fk(k))]
            if good and good[0] != best: note = f'flattened {os.path.basename(best)} failed {defects(M[fk(best)]) if fk(best) in M else "missing"}; used next-ranked take'
            src = good[0] if good else best
            use = fk(src); best = src
        x = M[use]
        pick[i] = {'take': use, 'unflattened_take': best, 'wer': x['wer'], 'asr': x['asr'], 'f0': x['f0'], 'f0_in_window': F0_LO <= x['f0'] <= F0_HI,
                   'f0_range_st_p10_p90': x['f0_range_st'], 'live': x['live'], 'defects': defects(x, use), 'proxy_flags': pflags(x),
                   'proxies': slim(x), 'n_takes': len(ks), 'n_clean': sum(1 for k in ks if not defects(M[k], k)), 'note': note,
                   'ranked': [{'take': os.path.basename(k), 'defects': defects(M[k], k), 'wer': M[k]['wer'], 'f0': M[k]['f0'],
                               'proxy_flags': pflags(M[k]), 'nat': round(nat(M[k]), 3)} for k in order]}
    P = list(pick.values())
    s = {'variant': vid, 'takes_dir': d, 'flat_dir': fd, 'f0_window_hz': [F0_LO, F0_HI], 'jump_bar': JB,
         'wer_max': max(p['wer'] for p in P), 'wer_mean': round(float(np.mean([p['wer'] for p in P])), 3),
         'lines_with_defects': [i for i, p in pick.items() if p['defects']],
         'f0_median_of_lines': round(float(np.median([p['f0'] for p in P])), 1),
         'f0_range_st_median_of_lines': round(float(np.median([p['f0_range_st_p10_p90'] for p in P])), 2),
         'live_mean': round(float(np.mean([p['live'] for p in P])), 1),
         'micro_jitter_median': round(float(np.median([p['proxies']['f0_micro_jitter_cents_median'] for p in P])), 1),
         'jitter_pct_median': round(float(np.median([p['proxies']['jitter_local_pct'] for p in P])), 3),
         'shimmer_pct_median': round(float(np.median([p['proxies']['shimmer_local_pct'] for p in P])), 3),
         'hnr_median': round(float(np.median([p['proxies']['hnr_db_mean'] for p in P])), 2),
         'hiband_median': round(float(np.median([p['proxies']['hiband_4_8k_rel_0_4k_db_voiced'] for p in P])), 1),
         'lines_f0_in_window': sum(p['f0_in_window'] for p in P), 'pick': pick}
    print('PICK', vid, json.dumps({k: v for k, v in s.items() if k != 'pick'}), flush=True)
    if pack:
        od = f'{G}/build/{vid}'; os.makedirs(od, exist_ok=True)
        meter = pyln.Meter(24000); mont = []; halves = {0: [], 1: []}
        for i in sorted(pick):
            w, sr = sf.read(f"{G}/{pick[i]['take']}", dtype='float64')
            if w.ndim > 1: w = w.mean(1)
            if sr != 24000: w = librosa.resample(w, orig_sr=sr, target_sr=24000, res_type='soxr_vhq'); sr = 24000
            g = -20.0 - meter.integrated_loudness(w); w = w * 10 ** (g / 20)
            pk = float(np.abs(w).max()); w = w * (0.891 / pk) if pk > 0.891 else w
            w = w.astype(np.float32)
            sf.write(f'{od}/l{i}.wav', w, 24000, subtype='PCM_16'); pick[i]['pack_file'] = f'l{i}.wav'; pick[i]['gain_db'] = round(g, 2)
            gap = np.zeros(int(0.6 * 24000), dtype=np.float32)
            mont += [w, gap]; halves[0 if i < 5 else 1] += [w, gap]
        sf.write(f'{od}/montage_all10.wav', np.concatenate(mont[:-1]), 24000, subtype='PCM_16')
        sf.write(f'{od}/half_1to5.wav', np.concatenate(halves[0][:-1]), 24000, subtype='PCM_16')
        sf.write(f'{od}/half_6to10.wav', np.concatenate(halves[1][:-1]), 24000, subtype='PCM_16')
        json.dump(s, open(f'{od}/pick.json', 'w'), indent=1, ensure_ascii=False)
    os.makedirs(f'{G}/res', exist_ok=True)
    json.dump(s, open(f'{G}/res/pick_{vid}.json', 'w'), indent=1, ensure_ascii=False)
print('GPICK-DONE', flush=True)
