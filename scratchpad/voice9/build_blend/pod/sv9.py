"""Gate 1 distinctness (help venv; run with -I). voice7 method (judge/tools/tc_local.py): ECAPA (speechbrain) and
WavLM-base-plus-SV; 10-clip centroid of the voice vs 10-clip centroid of each person, 200 random draws, mean reported.
Bounds (voice7 calibration, 99th pct of two different real women at the 10-clip level): ECAPA 0.512, WavLM 0.960.
Persons: HER (voice9/data/wavs), FEE060 (blend partner), and the voice7 stranger set (5 voice7 sources + 33 GLOBE women,
11 mixed GLOBE ids excluded as in voice7). z = (score - mean over all persons) / std; her z must be <= 3.
Usage: run9.sh help -I sv9.py name=glob [name=glob ...]   (glob of wavs; takes named l<i>_t<k>.wav count as lines)
Writes res/sv_<name>.json and prints a summary line per candidate. Embeddings cached in res/emb_cache.npz."""
import glob, json, os, re, sys, random
sys.path.insert(0, '/workspace/taylor/voice9/build_blend/scripts')
from c9 import B, HER_WAVS, FEE, RES, wait_gpu
import numpy as np
print('gpu free', wait_gpu(20), flush=True)
sys.path.insert(0, '/workspace/taylor/voice7/build/pod')
from svemb import embed
V7 = '/workspace/taylor/voice7'
EXCL = {'S_000711', 'S_003541', 'S_005883', 'S_006461', 'S_009216', 'S_010937', 'S_011738', 'S_012305', 'S_015923', 'S_022025', 'S_022787'}
K, R = 10, 200
BOUND = {'ecapa': 0.512, 'wavlm': 0.960}
MARGIN = 0.015
spk = {'HER': HER_WAVS, 'FEE060': sorted(glob.glob(f'{FEE}/*.wav'))}
for d in ['lv_hester', 'globe_S_002191', 'globe_S_007685', 'lv_castille', 'lv_hendren']:
    spk['v7src:' + d] = sorted(glob.glob(f'{V7}/build/in/svclips/{d}/*.flac'))
for d in sorted(glob.glob(f'{V7}/judge/globe/S_*') + glob.glob(f'{V7}/judge/globe2/S_*')):
    sid = os.path.basename(d)
    if sid in EXCL: continue
    meta = json.load(open(f'{d}/meta.json'))
    ok = [c for c in meta['clips'] if c['duration'] >= 2.5 and os.path.exists(f"{d}/{c['file']}")]
    ok.sort(key=lambda c: (c['shard'], c['row']))
    step = max(1, len(ok) // 24)
    spk['globe:' + sid] = [f"{d}/{c['file']}" for c in ok[::step][:24]]
cands = {}
for a in sys.argv[1:]:
    n, g = a.split('=', 1)
    cands[n] = sorted(glob.glob(g))
cache_p = f'{RES}/emb_cache.npz'
E = {}
if os.path.exists(cache_p):
    z = np.load(cache_p)
    for i, p in enumerate(z['paths']): E[str(p)] = {'ecapa': z['ecapa'][i], 'wavlm': z['wavlm'][i], 'mt': float(z['mtime'][i])}
allp = sorted({p for ps in spk.values() for p in ps} | {p for ps in cands.values() for p in ps})
new = 0
for p in allp:
    mt = os.path.getmtime(p)
    if p in E and abs(E[p]['mt'] - mt) < 1e-3: continue
    e = embed(p); E[p] = {'ecapa': e['ecapa'], 'wavlm': e['wavlm'], 'mt': mt}; new += 1
    if new % 200 == 0: print('embedded', new, flush=True)
ps = sorted(E)
np.savez(cache_p, paths=np.array(ps), ecapa=np.stack([E[p]['ecapa'] for p in ps]), wavlm=np.stack([E[p]['wavlm'] for p in ps]),
         mtime=np.array([E[p]['mt'] for p in ps]))
print('persons', len(spk), {k: len(v) for k, v in list(spk.items())[:3]}, 'new embeddings', new, flush=True)
rng = random.Random(20261208)


def unit(x): return x / np.linalg.norm(x)
def cent(M, ps): return unit(np.mean([E[p][M] for p in ps], 0))


def line_of(p):
    m = re.search(r'/l(\d+)_t\d+\.wav$', p)
    return int(m.group(1)) if m else None


def draw(vs):
    by = {}
    for p in vs:
        l = line_of(p)
        by.setdefault(l if l is not None else p, []).append(p)
    if len(by) >= K and all(line_of(p) is None for p in vs):
        return rng.sample(vs, K)
    pick = [rng.choice(x) for x in by.values()]
    rest = [p for p in vs if p not in pick]; rng.shuffle(rest)
    return (pick + rest)[:max(K, len(pick))]


# person self-consistency (sanity): her and FEE060 half-split 10-clip centroids
selfc = {}
for s in ('HER', 'FEE060'):
    selfc[s] = {M: round(float(np.mean([float(np.dot(cent(M, x[:K]), cent(M, x[K:2 * K]))) for x in
                [rng.sample(spk[s], 2 * K) for _ in range(40)]])), 4) for M in ('ecapa', 'wavlm')}
print('self', selfc, flush=True)
for n, vs in cands.items():
    if len(vs) < K: print('skip', n, len(vs)); continue
    o = {'name': n, 'n_clips': len(vs), 'k': K, 'draws': R, 'bounds': BOUND, 'margin_required': MARGIN, 'self_consistency': selfc, 'models': {}}
    for M in ('ecapa', 'wavlm'):
        sc = {s: [] for s in spk}
        for r in range(R):
            cv = cent(M, draw(vs))
            for s in spk: sc[s].append(float(np.dot(cv, cent(M, rng.sample(spk[s], K)))))
        mean = {s: float(np.mean(v)) for s, v in sc.items()}
        allv = np.array(list(mean.values())); mu, sd = float(allv.mean()), float(allv.std() + 1e-9)
        nn = max(mean, key=mean.get)
        top = sorted(mean, key=mean.get, reverse=True)[:5]
        o['models'][M] = {'her': round(mean['HER'], 4), 'fee060': round(mean['FEE060'], 4), 'z_her': round((mean['HER'] - mu) / sd, 2),
                          'z_fee060': round((mean['FEE060'] - mu) / sd, 2), 'nearest': nn, 'nearest_score': round(mean[nn], 4),
                          'nearest_z': round((mean[nn] - mu) / sd, 2), 'top5': [[s, round(mean[s], 4)] for s in top],
                          'her_frac_draws_over_bound': round(float(np.mean(np.array(sc['HER']) >= BOUND[M])), 3),
                          'margin_her': round(BOUND[M] - mean['HER'], 4), 'margin_fee060': round(BOUND[M] - mean['FEE060'], 4),
                          'max_any_person': round(max(mean.values()), 4), 'max_stranger': round(max(v for s, v in mean.items() if s not in ('HER', 'FEE060')), 4)}
        x = o['models'][M]
        x['pass'] = bool(mean['HER'] < BOUND[M] and mean['FEE060'] < BOUND[M] and x['z_her'] <= 3.0 and x['z_fee060'] <= 3.0)
        x['pass_with_margin'] = bool(x['pass'] and x['margin_her'] >= MARGIN and x['margin_fee060'] >= MARGIN)
    o['gate1_pass'] = all(o['models'][M]['pass'] for M in o['models'])
    o['gate1_pass_margin'] = all(o['models'][M]['pass_with_margin'] for M in o['models'])
    json.dump(o, open(f'{RES}/sv_{n}.json', 'w'), indent=1)
    e, w = o['models']['ecapa'], o['models']['wavlm']
    print(f"SV {n}: n={len(vs)} ECAPA her {e['her']} fee {e['fee060']} z_her {e['z_her']} nn {e['nearest']} {e['nearest_score']} z {e['nearest_z']} | "
          f"WavLM her {w['her']} fee {w['fee060']} z_her {w['z_her']} nn {w['nearest']} {w['nearest_score']} z {w['nearest_z']} | "
          f"pass {o['gate1_pass']} margin {o['gate1_pass_margin']}", flush=True)
print('SV-DONE', flush=True)
