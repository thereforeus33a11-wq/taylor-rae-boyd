"""Pick the best take per line and pack (help venv, CPU; needs gmeasure.py metrics for every take used).
Usage: run12.sh help -I build_gruff/scripts/gpick.py ID=DIR[:FLATDIR] [...]   [--pack]   env F0_BAND=120,165
  DIR      = folder of unflattened takes (relative to build_gruff), e.g. full/a130s6_G
  FLATDIR  = optional folder of the same takes after melody flattening, e.g. full/a130s6_G_k060: the pack then uses
             the SAME picked takes flattened (a clean with/without-flattening pair); if a flattened take fails a check,
             the next-ranked take whose flattened version passes is used instead (noted in pick.json)
Pick order per line (the round-12 rule):
  0. defects: WER > 0.15, F0 median outside 100-175 Hz (register guard), flat-top clipping, internal pause > 1.2 s,
     edge silence > 1.5 s, pitch-jump warble over round 11's bar. Takes without defects first (else fewest defects).
  1. WER tier (<= 0.05 before <= 0.15)
  2. F0 median inside the target window (default 120-165 Hz)
  3. fewest artifact-proxy flags: F0 micro-jitter > 25 cents, shimmer > 10 %, 4-8 kHz band < -36 dB rel. 0-4 kHz
  4. naturalness estimate = liveliness/100 - 0.5*WER - 0.01*max(0, micro-jitter - 20) - 0.01*max(0, shimmer - 8)
--pack: build_gruff/<ID>/l0..l9.wav (24 kHz, -20 LUFS, peak <= -1 dBFS), montage_all10.wav (0.6 s gaps),
        half_1to5.wav, half_6to10.wav, pick.json."""
import json, os, re, sys
sys.path.insert(0, '/workspace/taylor/voice12/build_gruff/scripts')
from g12 import *
import numpy as np, soundfile as sf, librosa, pyloudnorm as pyln
import glob
M = {}
for _p in sorted(glob.glob(f'{G}/res/metrics_*.json')): M.update(json.load(open(_p)))
JB = json.load(open('/workspace/taylor/voice11/build_mix/res/take_metrics.json'))['JUMP_BAR']
F0_LO, F0_HI = map(float, os.environ.get('F0_BAND', '120,165').split(','))


def defects(x):
    f = []
    if x['wer'] > 0.15: f.append('wer')
    if not 100 <= x['f0'] <= 175: f.append('f0_register')
    if x['clip_runs'] > 0: f.append('clip')
    if x['max_pause'] > 1.2: f.append('pause')
    if x['lead'] > 1.5 or x['trail'] > 1.5: f.append('edge_silence')
    if x['jump'] > JB: f.append('warble')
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


def rank_key(x):
    return (len(defects(x)), 0 if x['wer'] <= 0.05 else 1, x['wer'] if defects(x) else 0, 0 if F0_LO <= x['f0'] <= F0_HI else 1,
            max(F0_LO - x['f0'], x['f0'] - F0_HI, 0), len(pflags(x)), -nat(x))


def slim(x):
    return {k: x.get(k) for k in ('wer', 'asr', 'f0', 'f0_range_st', 'live', 'f0_micro_jitter_cents_median', 'jitter_local_pct',
                                  'shimmer_local_pct', 'hnr_db_mean', 'cpps_db', 'hiband_4_8k_rel_0_4k_db_voiced', 'dur')}


pack = '--pack' in sys.argv
for a in [x for x in sys.argv[1:] if not x.startswith('--')]:
    vid, rest = a.split('='); d, fd = (rest.split(':') + [None])[:2]
    pick = {}
    for i in range(len(LINES)):
        ks = sorted(k for k in M if k.startswith(d + '/') and re.search(rf'/l{i}_t\d+\.wav$', k))
        if not ks: continue
        order = sorted(ks, key=lambda k: rank_key(M[k]))
        best = order[0]; note = ''
        use = best
        if fd:
            fk = lambda k: f'{fd}/{os.path.basename(k)}'
            good = [k for k in order if fk(k) in M and not defects(M[fk(k)])]
            if good and good[0] != best: note = f'flattened {os.path.basename(best)} failed {defects(M[fk(best)]) if fk(best) in M else "missing"}; used next-ranked take'
            src = good[0] if good else best
            use = fk(src); best = src
        x = M[use]
        pick[i] = {'take': use, 'unflattened_take': best, 'wer': x['wer'], 'asr': x['asr'], 'f0': x['f0'], 'f0_in_window': F0_LO <= x['f0'] <= F0_HI,
                   'f0_range_st_p10_p90': x['f0_range_st'], 'live': x['live'], 'defects': defects(x), 'proxy_flags': pflags(x),
                   'proxies': slim(x), 'n_takes': len(ks), 'n_clean': sum(1 for k in ks if not defects(M[k])), 'note': note,
                   'ranked': [{'take': os.path.basename(k), 'defects': defects(M[k]), 'wer': M[k]['wer'], 'f0': M[k]['f0'],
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
        od = f'{G}/{vid}'; os.makedirs(od, exist_ok=True)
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
