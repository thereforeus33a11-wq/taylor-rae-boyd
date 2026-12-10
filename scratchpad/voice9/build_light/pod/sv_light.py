"""Gate 1, distinctness (help venv, GPU). The voice7 method (judge/pod/tc.py, tools/tc_local.py):
ECAPA (speechbrain spkrec-ecapa-voxceleb) and WavLM-base-plus-SV; a 10-clip centroid of the voice (one take per line drawn
first) against a random 10-clip centroid of each person, 200 draws, mean cosine per person.
People = HER (69 clean clips, voice9/data/wavs) + the voice7 stranger set (5 voice7 sources + GLOBE women, 24 clips each,
minus the 11 GLOBE ids voice7 dropped as not one person). Bounds (voice7, 10-clip centroid level, stranger 99th pct):
ECAPA 0.512, WavLM 0.960. Outlier rule: nearest person's z over all people <= 3.
Usage: run9.sh help build_light/pod/sv_light.py OUTNAME 'name=glob;name=glob'  -> res/sv_<OUTNAME>.json"""
import glob, json, os, random, re, sys
import numpy as np
sys.path.insert(0, '/workspace/taylor/voice9/build_light/pod')
from bl import RES, HER
from svemb import embed

V7 = '/workspace/taylor/voice7'
EXCL = ['S_003541', 'S_005883', 'S_006461', 'S_009216', 'S_010937', 'S_012305', 'S_015923', 'S_022787', 'S_000711', 'S_011738', 'S_022025']
BOUND = {'ecapa': 0.512, 'wavlm': 0.960}
K, R = 10, 200


def people():
    P = {'HER': sorted(glob.glob(f'{HER}/*.wav'))}
    for d in ('globe_S_002191', 'globe_S_007685', 'lv_castille', 'lv_hendren', 'lv_hester'):
        P['v7src:' + d] = sorted(glob.glob(f'{V7}/build/in/svclips/{d}/*.flac'))
    for root in ('globe', 'globe2'):
        for d in sorted(glob.glob(f'{V7}/judge/{root}/S_*')):
            sid = os.path.basename(d)
            if sid in EXCL: continue
            meta = json.load(open(f'{d}/meta.json'))
            ok = [c for c in meta['clips'] if c['duration'] >= 2.5 and os.path.exists(f"{d}/{c['file']}")]
            ok.sort(key=lambda c: (c['shard'], c['row']))
            step = max(1, len(ok) // 24)
            P['globe:' + sid] = [f"{d}/{c['file']}" for c in ok[::step][:24]]
    return P


CACHE = f'{RES}/sv_emb_cache.npz'
E = {}
if os.path.exists(CACHE):
    z = np.load(CACHE)
    for i, p in enumerate(z['keys']): E[str(p)] = {'ecapa': z['ecapa'][i], 'wavlm': z['wavlm'][i]}


def key(p): return f'{p}|{int(os.path.getmtime(p))}'


def emb(p):
    k = key(p)
    if k not in E: E[k] = embed(p)
    return E[k]


def save_cache():
    ks = sorted(E)
    np.savez(CACHE, keys=np.array(ks), ecapa=np.stack([E[k]['ecapa'] for k in ks]), wavlm=np.stack([E[k]['wavlm'] for k in ks]))


P = people()
for s, ps in P.items():
    for p in ps: emb(p)
save_cache()
print('people', len(P), 'clips', sum(len(v) for v in P.values()), flush=True)


def unit(x): return x / np.linalg.norm(x)
_KEYS = {}


def kk(p):
    if p not in _KEYS: _KEYS[p] = key(p)
    return _KEYS[p]


def cent(M, ps): return unit(np.mean([E[kk(p)][M] for p in ps], 0))


XP = {M: {s: np.stack([E[kk(p)][M] for p in ps]) for s, ps in P.items()} for M in ('ecapa', 'wavlm')}


def pcent(M, s, k):
    X = XP[M][s]; idx = rng.sample(range(len(X)), min(k, len(X)))
    return unit(X[idx].mean(0))


out_name, spec = sys.argv[1], sys.argv[2]
rng = random.Random(20261208)
res = {'method': __doc__, 'bounds': BOUND, 'k': K, 'draws': R, 'n_people': len(P), 'her_clips': len(P['HER']), 'voices': {}}
# her own half-split (same-person sanity, 40 draws)
hs = {}
for M in ('ecapa', 'wavlm'):
    v = []
    for r in range(40):
        X = XP[M]['HER']; idx = list(range(len(X))); rng.shuffle(idx); v.append(float(unit(X[idx[:K]].mean(0)) @ unit(X[idx[K:2 * K]].mean(0))))
    hs[M] = round(float(np.mean(v)), 4)
res['her_half_split_k10'] = hs
for item in spec.split(';'):
    name, pat = item.split('=', 1)
    fs = sorted(glob.glob(pat))
    vs = [(f, int(re.search(r'/l(\d+)_', f).group(1)) if re.search(r'/l(\d+)_', f) else j) for j, f in enumerate(fs)]
    if len(vs) < 2: print('skip', name, len(vs)); continue
    for f, _ in vs: emb(f)
    o = {'n_clips': len(vs), 'lines': sorted({l for _, l in vs}), 'glob': pat, 'models': {}}
    for M in ('ecapa', 'wavlm'):
        by = {}
        for f, l in vs: by.setdefault(l, []).append(f)
        sc = {s: [] for s in P}
        for r in range(R):
            pick = [rng.choice(ps) for ps in by.values()]
            rest = [f for f, _ in vs if f not in pick]; rng.shuffle(rest)
            cv = cent(M, (pick + rest)[:max(K, len(pick))])
            for s in P: sc[s].append(float(cv @ pcent(M, s, K)))
        mean = {s: float(np.mean(v)) for s, v in sc.items()}
        allv = np.array(list(mean.values())); mu, sd = allv.mean(), allv.std() + 1e-9
        nn = max(mean, key=mean.get)
        strangers = {s: v for s, v in mean.items() if s != 'HER'}
        ns = max(strangers, key=strangers.get)
        her = mean['HER']
        o['models'][M] = {'her_mean_k10': round(her, 4), 'her_frac_draws_ge_bound': round(float(np.mean(np.array(sc['HER']) >= BOUND[M])), 3),
                          'her_margin_under_bound': round(BOUND[M] - her, 4), 'her_z': round(float((her - mu) / sd), 2),
                          'her_rank': int(sorted(mean.values(), reverse=True).index(her)) + 1,
                          'nearest_person': nn, 'nearest_mean_k10': round(mean[nn], 4), 'nearest_z': round(float((mean[nn] - mu) / sd), 2),
                          'nearest_stranger': ns, 'nearest_stranger_mean_k10': round(strangers[ns], 4),
                          'top5': [[s, round(mean[s], 4)] for s in sorted(mean, key=mean.get, reverse=True)[:5]],
                          'all_people_mean': round(float(mu), 4), 'all_people_sd': round(float(sd), 4)}
        mm = o['models'][M]
        mm['pass_bound'] = bool(her < BOUND[M])
        mm['pass_margin_0015'] = bool(her <= BOUND[M] - 0.015)
        mm['pass_outlier'] = bool(not (nn == 'HER' and mm['nearest_z'] > 3.0))
        mm['strangers_all_below_bound'] = bool(strangers[ns] < BOUND[M])
    o['gate1_pass'] = all(o['models'][M]['pass_bound'] and o['models'][M]['pass_outlier'] for M in ('ecapa', 'wavlm'))
    o['gate1_pass_with_margin'] = o['gate1_pass'] and all(o['models'][M]['pass_margin_0015'] for M in ('ecapa', 'wavlm'))
    res['voices'][name] = o
    e, w = o['models']['ecapa'], o['models']['wavlm']
    print(f"{name:28s} n={len(vs):2d} ECAPA her {e['her_mean_k10']:.3f} z {e['her_z']:.2f} nn {e['nearest_person']} | "
          f"WavLM her {w['her_mean_k10']:.3f} z {w['her_z']:.2f} nn {w['nearest_person']} | pass {o['gate1_pass']} margin {o['gate1_pass_with_margin']}", flush=True)
save_cache()
json.dump(res, open(f'{RES}/sv_{out_name}.json', 'w'), indent=1)
print('SV-DONE', flush=True)
