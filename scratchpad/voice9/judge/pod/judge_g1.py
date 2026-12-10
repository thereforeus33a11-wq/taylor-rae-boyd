"""voice9 JUDGE stage, independent re-run of gate 1 (distinctness) and gate 5 (WER) on the exact files the user hears.
Written fresh for the judge stage; shares only the embedding models with the builders (voice7 svemb.py: ECAPA
speechbrain spkrec-ecapa-voxceleb and WavLM-base-plus-SV). All embeddings are recomputed here (no builder cache).
Method (voice7): 10-clip centroid of the voice (one clip per line) vs a random 10-clip centroid of each person, 200 draws,
mean cosine per person. Bounds ECAPA 0.512, WavLM 0.960 (two different real women, 99th pct). Outlier rule: her z over
the people pool <= 3 when she is the nearest person. Pool = HER (69 clean clips) + the voice7 stranger set (5 voice7
sources + GLOBE women minus the 11 voice7 exclusions); for a blend variant FEE060 joins the pool as a second source.
Seeds differ from the builders' (main 8128, stability 8129, 8130).
Usage: run9.sh help judge/pod/judge_g1.py  -> judge/res/g1.json, judge/res/wer.json"""
import glob, json, os, random, re, sys, hashlib
import numpy as np
sys.path.insert(0, '/workspace/taylor/voice7/build/pod')
from svemb import embed

V7, V9 = '/workspace/taylor/voice7', '/workspace/taylor/voice9'
J = f'{V9}/judge'; RES = f'{J}/res'; os.makedirs(RES, exist_ok=True)
EXCL = ['S_003541', 'S_005883', 'S_006461', 'S_009216', 'S_010937', 'S_012305', 'S_015923', 'S_022787', 'S_000711', 'S_011738', 'S_022025']
BOUND = {'ecapa': 0.512, 'wavlm': 0.960}
K, R = 10, 200


def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---------- people ----------
P = {'HER': sorted(glob.glob(f'{V9}/data/wavs/*.wav'))}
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
fm = json.load(open(f'{V9}/build_blend/fee060/meta.json'))
FEE = [f"{V9}/build_blend/fee060/clips/{c['file']}" for c in fm['clips'] if c.get('dur', 0) >= 2.5]
HER_REFS = sorted(glob.glob(f'{V9}/data/refs/v9r_*.wav'))
STRANGERS = [s for s in P if s != 'HER']
print('people', len(P), 'her', len(P['HER']), 'strangers', len(STRANGERS), 'fee060', len(FEE), 'her_refs', len(HER_REFS), flush=True)

# ---------- voices ----------
VO = {
    'light_d85_U': [f'{J}/in/light_d85_U/l{i:02d}.wav' for i in range(1, 11)],
    'light_d87_C': [f'{J}/in/light_d87_C/l{i:02d}.wav' for i in range(1, 11)],
    'blend_A30': [f'{V9}/build_blend/pack/A30/l{i}.wav' for i in range(10)],
    'blend_A35g': [f'{V9}/build_blend/pack/A35g/l{i}.wav' for i in range(10)],
    'ctl_plain_clone_of_her': sorted(glob.glob(f'{V9}/build_light/takes/raw/vox_full/l*_t0.wav')),
}
for v, fs in VO.items():
    miss = [f for f in fs if not os.path.exists(f)]
    print(v, len(fs), 'missing', miss, flush=True)

# ---------- embeddings (fresh) ----------
allp = sorted({p for ps in P.values() for p in ps} | set(FEE) | set(HER_REFS) | {p for fs in VO.values() for p in fs})
print('embedding', len(allp), flush=True)
E = {}
for i, p in enumerate(allp):
    E[p] = embed(p)
    if i % 250 == 0: print(' ', i, flush=True)
np.savez(f'{RES}/emb_judge.npz', paths=np.array(allp), ecapa=np.stack([E[p]['ecapa'] for p in allp]), wavlm=np.stack([E[p]['wavlm'] for p in allp]))


def unit(x): return x / np.linalg.norm(x)


def run(vname, files, pool_names, seed):
    rng = random.Random(seed)
    out = {}
    for M in ('ecapa', 'wavlm'):
        X = {s: np.stack([E[p][M] for p in (FEE if s == 'FEE060' else HER_REFS if s == 'HER_refs' else P[s])]) for s in pool_names + ['HER_refs']}
        cv = unit(np.mean([E[f][M] for f in files], 0))
        sc = {s: [] for s in X}
        for r in range(R):
            for s, Xs in X.items():
                idx = rng.sample(range(len(Xs)), min(K, len(Xs)))
                sc[s].append(float(cv @ unit(Xs[idx].mean(0))))
        mean = {s: float(np.mean(v)) for s, v in sc.items()}
        pool = {s: mean[s] for s in pool_names}
        allv = np.array(list(pool.values())); mu, sd = allv.mean(), allv.std() + 1e-9
        z = {s: (v - mu) / sd for s, v in pool.items()}
        nn = max(pool, key=pool.get)
        st = {s: pool[s] for s in STRANGERS}; ns = max(st, key=st.get)
        o = {'her': round(mean['HER'], 4), 'her_z': round(float(z['HER']), 2),
             'her_frac_draws_ge_bound': round(float(np.mean(np.array(sc['HER']) >= BOUND[M])), 3),
             'her_refs_set': round(mean['HER_refs'], 4),
             'nearest_person': nn, 'nearest_score': round(pool[nn], 4), 'nearest_z': round(float(z[nn]), 2),
             'nearest_stranger': ns, 'nearest_stranger_score': round(st[ns], 4),
             'top5': [[s, round(pool[s], 4)] for s in sorted(pool, key=pool.get, reverse=True)[:5]],
             'pool_mean': round(float(mu), 4), 'pool_sd': round(float(sd), 4)}
        if 'FEE060' in pool:
            o['fee060'] = round(pool['FEE060'], 4); o['fee060_z'] = round(float(z['FEE060']), 2)
        o['pass_bound_her'] = bool(mean['HER'] < BOUND[M])
        o['pass_outlier_her'] = bool(not (nn == 'HER' and z['HER'] > 3.0))
        o['pass_bound_fee060'] = bool(pool.get('FEE060', -1) < BOUND[M])
        o['pass_outlier_fee060'] = bool(not (nn == 'FEE060' and z.get('FEE060', 0) > 3.0))
        o['strangers_all_below_bound'] = bool(st[ns] < BOUND[M])
        out[M] = o
    out['gate1_pass'] = all(out[M]['pass_bound_her'] and out[M]['pass_outlier_her'] and out[M]['pass_bound_fee060'] and out[M]['pass_outlier_fee060'] for M in ('ecapa', 'wavlm'))
    return out


res = {'method': __doc__, 'bounds': BOUND, 'k': K, 'draws': R, 'n_strangers': len(STRANGERS), 'her_clips': len(P['HER']),
       'fee060_clips': len(FEE), 'her_refs_clips': len(HER_REFS), 'voices': {}}
# same-person sanity: her own half split
hs = {}
for M in ('ecapa', 'wavlm'):
    rng = random.Random(77); X = np.stack([E[p][M] for p in P['HER']]); v = []
    for r in range(40):
        idx = list(range(len(X))); rng.shuffle(idx); v.append(float(unit(X[idx[:K]].mean(0)) @ unit(X[idx[K:2 * K]].mean(0))))
    hs[M] = round(float(np.mean(v)), 4)
res['her_half_split_k10'] = hs
base = ['HER'] + STRANGERS
for v, fs in VO.items():
    pool = base + (['FEE060'] if v.startswith('blend') else [])
    main = run(v, fs, pool, 8128)
    stab = [run(v, fs, pool, s) for s in (8129, 8130)]
    main['stability'] = {M: {'her': [main[M]['her']] + [x[M]['her'] for x in stab], 'her_z': [main[M]['her_z']] + [x[M]['her_z'] for x in stab]} for M in ('ecapa', 'wavlm')}
    main['gate1_pass_all_seeds'] = bool(main['gate1_pass'] and all(x['gate1_pass'] for x in stab))
    main['files'] = {os.path.basename(f): sha(f) for f in fs}
    res['voices'][v] = main
    e, w = main['ecapa'], main['wavlm']
    print(f"{v:24s} ECAPA her {e['her']:.4f} z {e['her_z']:.2f} nn {e['nearest_person']} {e.get('fee060','')} | WavLM her {w['her']:.4f} z {w['her_z']:.2f} nn {w['nearest_person']} {w.get('fee060','')} | pass {main['gate1_pass']} all-seeds {main['gate1_pass_all_seeds']}", flush=True)
json.dump(res, open(f'{RES}/g1.json', 'w'), indent=1)
print('G1-DONE', flush=True)

# ---------- gate 5: WER (faster-whisper large-v3, the builders' dialect normaliser) ----------
import jiwer
from faster_whisper import WhisperModel
L10 = json.load(open(f'{V7}/build/pod/lines10.json'))['lines']
SUB = [(r"\bin'(?=\s|$)", 'in'), (r"(\w)in'(?=\s|$)", r'\1ing'), (r'\bya\b', 'you'), (r'\bye\b', 'you'), (r'\byer\b', 'your'),
       (r"'em\b", 'them'), (r"\b'?til+\b", 'until'), (r'\bon+n\b', 'on'), (r'\bwelp\b', 'well'), (r'\bsupposably\b', 'supposedly'),
       (r'\bcorn dogs\b', 'corndogs'), (r'\bcorn-dogs\b', 'corndogs'), (r'\bhiya\b', 'heya'), (r'\bhey ya\b', 'heya'),
       (r'\bgotta\b', 'got to'), (r'\bwanna\b', 'want to'), (r'\bgonna\b', 'going to'), (r'\b10\b', 'ten'), (r'\b3\b', 'three'),
       (r'\bok\b', 'okay'), (r'\bmama\b', 'momma'), (r'\bmomma\b', 'mama'), (r'\bain\'t\b', 'aint'), (r'\byall\b', "y'all"),
       (r'\bhey ya\b', 'heya'), (r'\bhe ya\b', 'heya'), (r'\bhaya\b', 'heya')]


def norm(t):
    t = re.sub(r'\[[^\]]*\]|\([^)]*\)', ' ', t.lower())
    t = t.replace('’', "'").replace('-', ' ')
    t = re.sub(r"[^a-z0-9' ]", ' ', t)
    t = ' ' + re.sub(r'\s+', ' ', t).strip() + ' '
    for a, b in SUB: t = re.sub(a, b, t)
    t = re.sub(r"(?<!\w)'|'(?!\w)", ' ', t)
    return ' '.join(w for w in t.split() if not re.fullmatch(r'(ha)+|ah+|oh+h|hm+|mm+|uh+|um+|hah+', w))


asr = WhisperModel('large-v3', device='cuda', compute_type='float16')
W = {}
for v, fs in VO.items():
    if v.startswith('ctl'): continue
    per = []
    for i, f in enumerate(fs):
        segs, _ = asr.transcribe(f, language='en', beam_size=5, vad_filter=False)
        hyp = ' '.join(s.text.strip() for s in segs)
        r, h = norm(L10[i]), norm(hyp)
        per.append({'line': i + 1, 'wer': round(jiwer.wer(r, h) if h else 1.0, 3), 'asr': hyp})
    W[v] = {'per_line': per, 'wer_max': max(p['wer'] for p in per), 'wer_mean': round(float(np.mean([p['wer'] for p in per])), 3),
            'lines_over_015': [p['line'] for p in per if p['wer'] > 0.15], 'pass': all(p['wer'] <= 0.15 for p in per)}
    print(v, 'WER max', W[v]['wer_max'], 'over', W[v]['lines_over_015'], flush=True)
json.dump(W, open(f'{RES}/wer.json', 'w'), indent=1)
print('WER-DONE', flush=True)
