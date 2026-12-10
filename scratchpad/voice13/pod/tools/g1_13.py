"""voice13 screens (copy of round-12 judge12_g1.py; paths -> voice13/res, fresh seeds 1331/1332/1333, partners per voice from
P345, P301, P294, P227; texts per voice from cands_pod.json so the S0 neutral lines are scored right; no local sha step).
Round-11 docstring follows.
voice11 JUDGE stage: independent re-run of gate 1 (distinctness), gate 5 (F0) and gate 7 (WER) on the exact files the
user would hear (each file's sha256 is recorded and matches the local copy).
Fresh embeddings for EVERY clip (no builder cache is read): ECAPA (speechbrain spkrec-ecapa-voxceleb) and
WavLM-base-plus-SV via voice11/tools/svemb.py.
Method (voice7/voice10): 10-clip centroid of the voice (the 10 picked lines) vs a random 10-clip centroid of each person,
200 draws, mean cosine per person. Bounds ECAPA 0.512, WavLM 0.960.
z = (score - mean over the 57 STRANGERS ONLY) / sd over strangers only; HER and both PARTNERS are never in the mean or sd.
The stranger set holds women and men (gender_check.json voice reads are reported).
Pass per model: her < bound and z_her <= 3; for every partner blended into the variant also partner < bound and z <= 3.
Partners: P345 (VCTK p345, 60 sentences, round 10) and P301 (VCTK p301, 60 sentences 025+, >= 2 s; round 11 mix).
Seeds differ from all builders' (main 1111, stability 1112, 1113).
Controls: a plain clone of her (round 9 raw takes) must FAIL; each partner's own held-out sentences are scored for reference.
Usage: run11.sh help -I judge/pod/judge11_g1.py  -> judge/res/g1.json, f0.json, wer.json"""
import glob, json, os, random, re, sys, hashlib, time
import numpy as np
sys.path.insert(0, '/workspace/taylor/voice11/tools')
from svemb import embed  # noqa: E402
import parselmouth  # noqa: E402

V9, V10, V11 = '/workspace/taylor/voice9', '/workspace/taylor/voice10', '/workspace/taylor/voice11'
J = '/workspace/taylor/voice13'; RES = f'{J}/res/g1'; os.makedirs(RES, exist_ok=True)
BOUND = {'ecapa': 0.512, 'wavlm': 0.960}
K, R = 10, 200
t0 = time.time()
ONLY = set(os.environ['ONLY'].split(',')) if os.environ.get('ONLY') else None


def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()


people = json.load(open(f'{V10}/strangers/people_v10.json'))
GC = json.load(open(f'{V10}/strangers/gender_check.json'))
P = {s: ps for s, ps in people.items()}
P['P345'] = json.load(open(f'{V10}/strangers/partner_people.json'))['partner_sents_used']
p2 = json.load(open(f'{V11}/partner2/manifest.json'))
P2ALL = [s['file'] for s in p2['sents'] if int(s['id'].split('_')[1]) >= 25 and s['dur_s'] >= 2.0]
P['P301'] = P2ALL[:60]
for _s in ('p294', 'p227'):
    _r = [r['file'] for r in json.load(open(f'/workspace/taylor/voice13/sources/{_s}/manifest.json')) if r['dur_s'] >= 2.0]
    P[_s.upper()] = _r[:60]; globals()[_s.upper() + '_HELD'] = _r[60:70]
P345_HELD = sorted(glob.glob(f'{V10}/partner/sents/p345_*.wav'))
P345_HELD = [p for p in P345_HELD if p not in set(P['P345'])][:10]
if len(P345_HELD) < 10: P345_HELD = P['P345'][-10:]
P301_HELD = P2ALL[60:70] if len(P2ALL) >= 70 else P['P301'][-10:]
NOT_STR = ('HER', 'P345', 'P301', 'P294', 'P227')
STRANGERS = [s for s in P if s not in NOT_STR]
gread = {s: GC.get(s, {}).get('voice_reads', 'n/a') for s in STRANGERS}
print('persons', len(P), 'her', len(P['HER']), 'p345', len(P['P345']), 'p301', len(P['P301']), 'strangers', len(STRANGERS),
      'reads', {r: sum(1 for v in gread.values() if v == r) for r in set(gread.values())}, flush=True)

CAND = json.load(open(os.environ.get('CANDS', f'{J}/res/cands_pod.json')))   # name -> {files: [...10], partners: [...]}
VO = {n: c['files'] for n, c in CAND.items()}
PARTNERS = {n: c['partners'] for n, c in CAND.items()}
VO['ctl_plain_clone_of_her'] = sorted(glob.glob(f'{V9}/build_light/takes/raw/vox_full/l*_t0.wav'))[:10]
VO['ctl_p345_own_heldout'] = P345_HELD
VO['ctl_p301_own_heldout'] = P301_HELD
VO['ctl_p294_own_heldout'] = P294_HELD
VO['ctl_p227_own_heldout'] = P227_HELD
PARTNERS.update({'ctl_plain_clone_of_her': [], 'ctl_p345_own_heldout': [], 'ctl_p301_own_heldout': [], 'ctl_p294_own_heldout': [], 'ctl_p227_own_heldout': []})
for v, fs in VO.items():
    miss = [f for f in fs if not os.path.exists(f)]
    assert not miss and len(fs) == 10, (v, len(fs), miss)

VO = {v: fs for v, fs in VO.items() if not ONLY or v in ONLY or v.startswith('ctl_')}
allp = sorted({p for ps in P.values() for p in ps} | {p for fs in VO.values() for p in fs})
print('embedding (fresh)', len(allp), flush=True)
E = {}
for i, p in enumerate(allp):
    E[p] = embed(p)
    if i % 250 == 0: print(' ', i, round(time.time() - t0), flush=True)


def unit(x): return x / np.linalg.norm(x)


def run(vname, files, seed):
    rng = random.Random(seed)
    out = {}
    excl = {'ctl_p345_own_heldout': 'P345', 'ctl_p301_own_heldout': 'P301', 'ctl_p294_own_heldout': 'P294', 'ctl_p227_own_heldout': 'P227'}.get(vname)
    pool = [s for s in P if s != excl]
    for M in ('ecapa', 'wavlm'):
        X = {s: np.stack([E[p][M] for p in P[s] if p not in files]) for s in pool}
        cv = unit(np.mean([E[f][M] for f in files], 0))
        sc = {s: [] for s in X}
        for r in range(R):
            for s, Xs in X.items():
                idx = rng.sample(range(len(Xs)), min(K, len(Xs)))
                sc[s].append(float(cv @ unit(Xs[idx].mean(0))))
        mean = {s: float(np.mean(v)) for s, v in sc.items()}
        st = np.array([mean[s] for s in STRANGERS]); mu, sd = float(st.mean()), float(st.std() + 1e-9)
        z = {s: (mean[s] - mu) / sd for s in mean}
        nn = max(mean, key=mean.get); ns = max(STRANGERS, key=mean.get)
        o = {'her': round(mean['HER'], 4), 'her_z': round(z['HER'], 2),
             'her_frac_draws_ge_bound': round(float(np.mean(np.array(sc['HER']) >= BOUND[M])), 3),
             'nearest_person': nn, 'nearest_score': round(mean[nn], 4), 'nearest_z': round(z[nn], 2),
             'nearest_stranger': ns, 'nearest_stranger_read': gread.get(ns), 'nearest_stranger_score': round(mean[ns], 4),
             'nearest_stranger_z': round(z[ns], 2),
             'top5': [[s, round(mean[s], 4), round(z[s], 2)] for s in sorted(mean, key=mean.get, reverse=True)[:5]],
             'strangers_mean': round(mu, 4), 'strangers_sd': round(sd, 4), 'n_strangers': len(STRANGERS)}
        for pp in ('P345', 'P301', 'P294', 'P227'):
            if pp in mean:
                o[pp.lower()] = round(mean[pp], 4); o[pp.lower() + '_z'] = round(z[pp], 2)
        o['pass_her'] = bool(mean['HER'] < BOUND[M] and z['HER'] <= 3.0)
        o['pass_partners'] = {pp: bool(mean[pp.upper()] < BOUND[M] and z[pp.upper()] <= 3.0) for pp in PARTNERS[vname]}
        out[M] = o
    out['gate1_pass'] = all(out[M]['pass_her'] and all(out[M]['pass_partners'].values()) for M in ('ecapa', 'wavlm'))
    return out


os.makedirs(RES, exist_ok=True)
res = {'method': __doc__, 'bounds': BOUND, 'k': K, 'draws': R, 'n_strangers': len(STRANGERS),
       'stranger_voice_reads': {r: sum(1 for v in gread.values() if v == r) for r in set(gread.values())},
       'her_clips': len(P['HER']), 'p345_clips': len(P['P345']), 'p301_clips': len(P['P301']), 'voices': {}}
for v, fs in VO.items():
    if ONLY and v not in ONLY and not v.startswith('ctl_'): continue
    SD = [int(x) for x in os.environ.get('SEEDS', '1331,1332,1333').split(',')]   # g1 fix re-check uses 3 new seeds
    main = run(v, fs, SD[0])
    stab = [run(v, fs, s) for s in SD[1:]]
    main['stability'] = {M: {k: [main[M].get(k)] + [x[M].get(k) for x in stab] for k in ('her', 'her_z', 'p345', 'p345_z', 'p301', 'p301_z', 'p294', 'p294_z', 'p227', 'p227_z')}
                         for M in ('ecapa', 'wavlm')}
    main['gate1_pass_all_seeds'] = bool(main['gate1_pass'] and all(x['gate1_pass'] for x in stab))
    main['partners_blended'] = PARTNERS[v]
    main['files'] = {f: sha(f) for f in fs}
    res['voices'][v] = main
    e, w = main['ecapa'], main['wavlm']
    print(f"{v:24s} ECAPA her {e['her']:.4f} z {e['her_z']:.2f} p345 {e.get('p345')} z {e.get('p345_z')} p301 {e.get('p301')} z {e.get('p301_z')} "
          f"nn {e['nearest_person']} {e['nearest_z']} | WavLM her {w['her']:.4f} z {w['her_z']:.2f} p345 {w.get('p345')} p301 {w.get('p301')} "
          f"nn {w['nearest_person']} | pass {main['gate1_pass']} all-seeds {main['gate1_pass_all_seeds']}", flush=True)
json.dump(res, open(f"{RES}/g1_{os.environ.get('TAG', 'all')}.json", 'w'), indent=1)
print('G1-DONE', round(time.time() - t0), flush=True)
