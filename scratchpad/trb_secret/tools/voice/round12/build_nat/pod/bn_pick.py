"""Pick the best take per line and pack one variant (help venv, CPU).
Usage: run12.sh help -I build_nat/scripts/bn_pick.py VID METRICS_NAME DIR [F0LO,F0HI]
  DIR = build_nat/p24/takes/<COND>/<label> (24 kHz takes l<i>_t<k>.wav, measured in res/m_<METRICS_NAME>.json)
Order (task rule): 1) WER bucket (<=0.05, <=0.10, <=0.15, fail), 2) F0 median inside the 120-165 Hz window,
  3) other defects (clipping, internal pause > 1.2 s, edge silence > 1.5 s, pitch-jump warble > round-11 bar 0.2269),
  4) artifact-proxy breaches (micro-jitter > 25 cents, shimmer > 10 %, 4-8 kHz < -36 dB rel 0-4 kHz: PREP's screen),
  5) naturalness estimate = liveliness/100 + (ECAPA cosine to the variant's own take centroid - median) - 0.5*WER
     - 0.02*(micro-jitter over 25 c) - 0.05*(shimmer over 10 %).
Pack: build_nat/pack/VID/l<i>.wav (24 kHz, -20 LUFS integrated, peak <= -1 dBFS), montage_all10.wav (0.6 s gaps),
half_1to5.wav, half_6to10.wav, pick.json."""
import glob, json, os, re, sys
sys.path.insert(0, '/workspace/taylor/voice12/build_nat/scripts')
from bn12 import *
import numpy as np, soundfile as sf, pyloudnorm as pyln
VID, MN, DIR = sys.argv[1], sys.argv[2], sys.argv[3].rstrip('/')
LO, HI = (map(float, sys.argv[4].split(',')) if len(sys.argv) > 4 else F0_WIN)
JB = 0.2269
M = json.load(open(f'{BN}/res/m_{MN}.json'))
keys = sorted(k for k in M if os.path.dirname(k) == DIR)
assert keys, 'no measured takes in ' + DIR
for k in keys:   # flattened takes inherit ASR / speaker metrics of the same take's 'raw' version (same words); the packed
    if 'wer' not in M[k]:   # lines are re-measured afterwards (measure pack_<VID>)
        r = re.sub(r'/[a-z0-9]+/(l\d+_t\d+\.wav)$', r'/raw/\1', k)
        for f in ('wer', 'asr', 'ecapa_vec', 'ecapa_her1', 'wavlm_her1'): M[k][f] = M[r][f]
        M[k]['from_raw'] = True


def wb(w): return 0 if w <= 0.05 else 1 if w <= 0.10 else 2 if w <= 0.15 else 3
def f0(x): return x.get('pr_f0_median_hz') or 0.0
def defects(x):
    d = []
    if (x.get('clip_runs') or 0) > 0: d.append('clip')
    if (x.get('max_pause') or 0) > 1.2: d.append('pause')
    if (x.get('lead') or 0) > 1.5 or (x.get('trail') or 0) > 1.5: d.append('edge_silence')
    if (x.get('jump') or 0) > JB: d.append('warble')
    return d
def proxies(x):
    b = []
    if (x.get('f0_micro_jitter_cents_median') or 0) > 25: b.append('micro_jitter')
    if (x.get('shimmer_local_pct') or 0) > 10: b.append('shimmer')
    if (x.get('hiband_4_8k_rel_0_4k_db_voiced') or -99) < -36: b.append('hiband')
    return b


C = np.mean([M[k]['ecapa_vec'] for k in keys], 0); C /= np.linalg.norm(C)
cs = {k: float(np.dot(np.asarray(M[k]['ecapa_vec']) / np.linalg.norm(M[k]['ecapa_vec']), C)) for k in keys}
med = float(np.median(list(cs.values())))


def nat(k):
    x = M[k]
    return (x.get('live', 0) / 100 + (cs[k] - med) - 0.5 * x['wer'] - 0.02 * max(0, (x.get('f0_micro_jitter_cents_median') or 0) - 25)
            - 0.05 * max(0, (x.get('shimmer_local_pct') or 0) - 10))


def rank(k):
    x = M[k]
    return (wb(x['wer']), 0 if LO <= f0(x) <= HI else 1, len(defects(x)), len(proxies(x)), -nat(k))


pick = {}
for i in range(len(LINES)):
    ks = [k for k in keys if re.search(rf'/l{i}_t\d+\.wav$', k)]
    if not ks: continue
    best = min(ks, key=rank); x = M[best]
    pick[i] = {'take': os.path.basename(best), 'src': best, 'wer': x['wer'], 'asr': x['asr'], 'f0': f0(x), 'f0_in_window': LO <= f0(x) <= HI,
               'f0_range_st_p10_p90': x.get('pr_range_st_p10_p90'), 'defects': defects(x), 'proxy_breaches': proxies(x),
               'micro_jitter_cents': x.get('f0_micro_jitter_cents_median'), 'jitter_pct': x.get('jitter_local_pct'),
               'shimmer_pct': x.get('shimmer_local_pct'), 'hnr_db': x.get('hnr_db_mean'), 'cpps_db': x.get('cpps_db'),
               'hiband_4_8k_db': x.get('hiband_4_8k_rel_0_4k_db_voiced'), 'live': x.get('live'), 'nat': round(nat(best), 4),
               'ecapa_her1': x.get('ecapa_her1'), 'wavlm_her1': x.get('wavlm_her1'), 'n_takes': len(ks),
               'takes': {os.path.basename(k): {'wer': M[k]['wer'], 'f0': f0(M[k]), 'mj': M[k].get('f0_micro_jitter_cents_median'),
                                               'shim': M[k].get('shimmer_local_pct'), 'hib': M[k].get('hiband_4_8k_rel_0_4k_db_voiced'),
                                               'live': M[k].get('live'), 'defects': defects(M[k]), 'nat': round(nat(k), 4)} for k in ks}}
P = list(pick.values())
def mdn(k): v = [p[k] for p in P if p.get(k) is not None]; return round(float(np.median(v)), 2) if v else None
s = {'variant': VID, 'src_dir': DIR, 'f0_window_hz': [LO, HI], 'wer_max': max(p['wer'] for p in P), 'wer_mean': round(float(np.mean([p['wer'] for p in P])), 3),
     'lines_wer_over_015': [i for i, p in pick.items() if p['wer'] > 0.15], 'f0_median_of_lines': mdn('f0'),
     'f0_lines_in_window': sum(p['f0_in_window'] for p in P), 'f0_range_st_median': mdn('f0_range_st_p10_p90'),
     'micro_jitter_median': mdn('micro_jitter_cents'), 'jitter_pct_median': mdn('jitter_pct'), 'shimmer_pct_median': mdn('shimmer_pct'),
     'hnr_median': mdn('hnr_db'), 'cpps_median': mdn('cpps_db'), 'hiband_median': mdn('hiband_4_8k_db'), 'live_mean': round(float(np.mean([p['live'] for p in P])), 1),
     'ecapa_her1_median': mdn('ecapa_her1'), 'wavlm_her1_median': mdn('wavlm_her1'),
     'lines_with_defects': [i for i, p in pick.items() if p['defects']], 'pick': pick}
d = f'{BN}/pack/{VID}'; os.makedirs(d, exist_ok=True)
meter = pyln.Meter(24000); mont = []; halves = {0: [], 1: []}
gap = np.zeros(int(0.6 * 24000), dtype=np.float32)
for i in sorted(pick):
    w, sr = sf.read(pick[i]['src'], dtype='float32'); assert sr == 24000
    g = -20.0 - meter.integrated_loudness(w); w = w * 10 ** (g / 20)
    pk = float(np.abs(w).max()); w = w * (0.891 / pk) if pk > 0.891 else w
    sf.write(f'{d}/l{i}.wav', w, 24000, subtype='PCM_16'); pick[i]['pack_file'] = f'l{i}.wav'; pick[i]['gain_db'] = round(g, 2)
    mont += [w, gap]; halves[0 if i < 5 else 1] += [w, gap]
sf.write(f'{d}/montage_all10.wav', np.concatenate(mont[:-1]), 24000, subtype='PCM_16')
sf.write(f'{d}/half_1to5.wav', np.concatenate(halves[0][:-1]), 24000, subtype='PCM_16')
sf.write(f'{d}/half_6to10.wav', np.concatenate(halves[1][:-1]), 24000, subtype='PCM_16')
json.dump(s, open(f'{d}/pick.json', 'w'), indent=1)
print('PICK', VID, json.dumps({k: v for k, v in s.items() if k != 'pick'}), flush=True)
