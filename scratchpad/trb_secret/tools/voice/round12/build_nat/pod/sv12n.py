"""build_nat copy of voice12 tools/sv12.py: results in build_nat/res/sv_<name>.json, cache build_nat/res/emb_cache_nat.npz.
(The other voice12 builder shares voice12/res; this avoids two jobs writing one cache.) Original docstring follows."""
"""voice12 copy of round-11 sv11m.py (paths -> voice12; voice11 build_mix embedding cache read only; draw seed from env SV_SEED,
default 20261208 = round 11; results res/sv_<name>.json, own cache res/emb_cache12.npz under voice12).
voice11 build_mix copy of round-10 sv10.py: adds PARTNER2 (VCTK p301, 60 sentences 025+, c11m.P2SENTS) as a gate-1
person (never in the stranger mean/sd); pass = her, p345 and p301 all under the bounds with z <= 3 (pass_her/pass_p345/
pass_p301 reported separately). Round-10 docstring follows.
Gate 1 distinctness (help venv; run with -I). voice7 method: ECAPA (speechbrain) and WavLM-base-plus-SV; 10-clip centroid
of the voice vs 10-clip centroid of each person, 200 random draws, mean reported.
Persons: HER (voice9/data/wavs, 69), PARTNER (VCTK p345, the 60 sentences in strangers/partner_people.json) and the
round-10 stranger set (strangers/people_v10.json minus HER: 57 people, 30 of them men by voice).
z = (score - mean over STRANGERS ONLY) / sd over strangers only (her and the partner are never in the mean or sd).
Pass (each model): her < bound, partner < bound, z_her <= 3, z_partner <= 3. Bounds: ECAPA 0.512, WavLM 0.960.
Usage: run10.sh help -I build_blend/scripts/sv10.py name=glob [name=glob ...]  (takes named l<i>_t<k>.wav count as lines:
one take per line in each draw)
Writes res/sv_<name>.json. Embeddings of stranger clips come from strangers/emb_cache.npz (read only); new clips are
cached in res/emb_cache_blend.npz."""
import glob, json, os, re, sys, random
sys.path.insert(0, '/workspace/taylor/voice12/tools')
from c12 import B, V10, HER_WAVS, PSENTS, P2SENTS, wait_gpu
RES = '/workspace/taylor/voice12/build_nat/res'   # build_nat copy: own results dir and own embedding cache (only change)
import numpy as np
print('gpu free', wait_gpu(8), flush=True)
sys.path.insert(0, '/workspace/taylor/voice10/tools')
from svemb import embed
K, R = 10, 200
BOUND = {'ecapa': 0.512, 'wavlm': 0.960}
MARGIN = 0.015
people = json.load(open(f'{V10}/strangers/people_v10.json'))
spk = {'HER': HER_WAVS, 'PARTNER': PSENTS, 'PARTNER2': P2SENTS}
for s, ps in people.items():
    if s != 'HER': spk[s] = ps
STR = [s for s in spk if s not in ('HER', 'PARTNER', 'PARTNER2')]
cands = {}
for a in sys.argv[1:]:
    n, g = a.split('=', 1)
    cands[n] = sorted(os.path.abspath(x) for x in glob.glob(g))


def key(p): return f'{p}|{int(os.path.getmtime(p))}'


E = {}
z = np.load(f'{V10}/strangers/emb_cache.npz')
for i, k in enumerate(z['keys']): E[str(k)] = {'ecapa': z['ecapa'][i], 'wavlm': z['wavlm'][i]}
v11c = '/workspace/taylor/voice11/build_mix/res/emb_cache_blend.npz'   # read only
if os.path.exists(v11c):
    z = np.load(v11c)
    for i, k in enumerate(z['keys']): E[str(k)] = {'ecapa': z['ecapa'][i], 'wavlm': z['wavlm'][i]}
own = f'{RES}/emb_cache_nat.npz'
if os.path.exists(own):
    z = np.load(own)
    for i, k in enumerate(z['keys']): E[str(k)] = {'ecapa': z['ecapa'][i], 'wavlm': z['wavlm'][i]}
allp = sorted({p for ps in spk.values() for p in ps} | {p for ps in cands.values() for p in ps})
new = 0
for p in allp:
    if key(p) in E: continue
    E[key(p)] = embed(p); new += 1
    if new % 100 == 0: print('embedded', new, flush=True)
mine = sorted(k for k in E if k.startswith(B) or k.startswith('/workspace/taylor/voice11/partner2/'))
if new:
    np.savez(own, keys=np.array(mine), ecapa=np.stack([E[k]['ecapa'] for k in mine]), wavlm=np.stack([E[k]['wavlm'] for k in mine]))
print('persons', len(spk), 'strangers', len(STR), 'new embeddings', new, flush=True)
rng = random.Random(int(os.environ.get('SV_SEED', '20261208')))


def unit(x): return x / np.linalg.norm(x)
def cent(M, ps): return unit(np.mean([E[key(p)][M] for p in ps], 0))
ARR = {M: {s: np.stack([E[key(p)][M] for p in ps]) for s, ps in spk.items()} for M in ('ecapa', 'wavlm')}
def pcent(M, s): A = ARR[M][s]; return unit(A[rng.sample(range(len(A)), K)].mean(0))


def line_of(p):
    m = re.search(r'/l(\d+)_t\d+\.wav$', p)
    return int(m.group(1)) if m else None


def draw(vs):
    by = {}
    for p in vs:
        l = line_of(p)
        by.setdefault(l if l is not None else p, []).append(p)
    if all(line_of(p) is None for p in vs):
        return rng.sample(vs, min(K, len(vs)))
    pick = [rng.choice(x) for x in by.values()]
    rest = [p for p in vs if p not in pick]; rng.shuffle(rest)
    return (pick + rest)[:max(K, len(pick))]


for n, vs in cands.items():
    if len(vs) < K: print('skip', n, len(vs)); continue
    o = {'name': n, 'n_clips': len(vs), 'k': K, 'draws': R, 'bounds': BOUND, 'margin_required': MARGIN,
         'n_strangers': len(STR), 'z_over': 'strangers only', 'models': {}}
    for M in ('ecapa', 'wavlm'):
        sc = {s: [] for s in spk}
        for r in range(R):
            cv = cent(M, draw(vs))
            for s in spk: sc[s].append(float(np.dot(cv, pcent(M, s))))
        mean = {s: float(np.mean(v)) for s, v in sc.items()}
        st = np.array([mean[s] for s in STR]); mu, sd = float(st.mean()), float(st.std() + 1e-9)
        zz = {s: (mean[s] - mu) / sd for s in spk}
        nn = max(mean, key=mean.get); ns = max(STR, key=mean.get)
        top = sorted(mean, key=mean.get, reverse=True)[:5]
        x = {'her': round(mean['HER'], 4), 'partner': round(mean['PARTNER'], 4), 'z_her': round(zz['HER'], 2), 'z_partner': round(zz['PARTNER'], 2),
             'partner2': round(mean['PARTNER2'], 4), 'z_partner2': round(zz['PARTNER2'], 2),
             'nearest': nn, 'nearest_score': round(mean[nn], 4), 'nearest_z': round(zz[nn], 2),
             'nearest_stranger': [ns, round(mean[ns], 4), round(zz[ns], 2)], 'strangers_mean': round(mu, 4), 'strangers_sd': round(sd, 4),
             'top5': [[s, round(mean[s], 4), round(zz[s], 2)] for s in top],
             'her_frac_draws_over_bound': round(float(np.mean(np.array(sc['HER']) >= BOUND[M])), 3),
             'partner_frac_draws_over_bound': round(float(np.mean(np.array(sc['PARTNER']) >= BOUND[M])), 3),
             'margin_her': round(BOUND[M] - mean['HER'], 4), 'margin_partner': round(BOUND[M] - mean['PARTNER'], 4)}
        x['pass_her'] = bool(mean['HER'] < BOUND[M] and x['z_her'] <= 3.0)
        x['pass_p345'] = bool(mean['PARTNER'] < BOUND[M] and x['z_partner'] <= 3.0)
        x['pass_p301'] = bool(mean['PARTNER2'] < BOUND[M] and x['z_partner2'] <= 3.0)
        x['pass'] = bool(x['pass_her'] and x['pass_p345'] and x['pass_p301'])
        x['margin_partner2'] = round(BOUND[M] - mean['PARTNER2'], 4)
        x['pass_with_margin'] = bool(x['pass'] and x['margin_her'] >= MARGIN and x['margin_partner'] >= MARGIN and x['margin_partner2'] >= MARGIN)
        o['models'][M] = x
    o['gate1_pass'] = all(o['models'][M]['pass'] for M in o['models'])
    o['gate1_pass_margin'] = all(o['models'][M]['pass_with_margin'] for M in o['models'])
    json.dump(o, open(f'{RES}/sv_{n}.json', 'w'), indent=1)
    e, w = o['models']['ecapa'], o['models']['wavlm']
    print(f"SV {n}: n={len(vs)} ECAPA her {e['her']} z {e['z_her']} | partner {e['partner']} z {e['z_partner']} | nn {e['nearest']} {e['nearest_score']} | "
          f"near-str {e['nearest_stranger']} || WavLM her {w['her']} z {w['z_her']} | partner {w['partner']} z {w['z_partner']} | nn {w['nearest']} {w['nearest_score']} | "
          f"near-str {w['nearest_stranger']} || p301 ecapa {e['partner2']} z {e['z_partner2']} wavlm {w['partner2']} z {w['z_partner2']} || pass {o['gate1_pass']} margin {o['gate1_pass_margin']}", flush=True)
print('SV-DONE', flush=True)
