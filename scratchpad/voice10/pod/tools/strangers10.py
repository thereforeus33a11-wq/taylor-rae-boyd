"""Round-10 stranger set for the distinctness gate (help venv, GPU).
Existing set (round 9 sv_light.py people()): HER + 5 voice7 sources + GLOBE women (globe, globe2, minus 11 shared ids).
Added: adult men, licensed and anonymous: GLOBE_V2 (CC0, Common Voice ids, 'United States English', age twenties/thirties)
and VCTK 0.92 (CC BY 4.0, age >= 21 in speaker-info.txt, mic2 files, sentences 025+; the partner is NOT a stranger). 24 clips >= 2.5 s per person.
Same-person check for each added id: ECAPA 10-clip half-split cosine (40 draws) must be >= 0.85, else dropped as maybe not one person.
Duplicate check: an added id whose full-centroid ECAPA cosine to anyone already kept is > 0.75 is dropped (one person, two ids);
an added man whose median F0 is above 165 Hz is dropped (not clearly a man's voice).
Writes /workspace/taylor/voice10/strangers/{people_v10.json, emb_cache.npz, STRANGERS.json}.
Usage: run10.sh help tools/strangers10.py PARTNER_SPK VCTK_MEN(comma list) [partner_dir]"""
import glob, json, os, random, sys
import numpy as np
sys.path.insert(0, '/workspace/taylor/voice10/tools')
from svemb import embed
import soundfile as sf
V7 = '/workspace/taylor/voice7'; V10 = '/workspace/taylor/voice10'; OUTD = f'{V10}/strangers'
HER = '/workspace/taylor/voice9/data/wavs'
EXCL = ['S_003541', 'S_005883', 'S_006461', 'S_009216', 'S_010937', 'S_012305', 'S_015923', 'S_022787', 'S_000711', 'S_011738', 'S_022025']
PARTNER = sys.argv[1]; VMEN = [s for s in sys.argv[2].split(',') if s]
PDIR = sys.argv[3] if len(sys.argv) > 3 else f'{V10}/partner'
K = 10; rng = random.Random(20261208)
info = {}


def globe_people(root, gender_want=None):
    P = {}
    for d in sorted(glob.glob(f'{root}/S_*')):
        sid = os.path.basename(d)
        if sid in EXCL: continue
        meta = json.load(open(f'{d}/meta.json'))
        g = sorted({c['gender'] for c in meta['clips']}); a = sorted({c['age'] for c in meta['clips']}); ac = sorted({c['accent'] for c in meta['clips']})
        if gender_want and g != [gender_want]: continue
        ok = [c for c in meta['clips'] if c['duration'] >= 2.5 and os.path.exists(f"{d}/{c['file']}")]
        ok.sort(key=lambda c: (c['shard'], c['row']))
        step = max(1, len(ok) // 24)
        P['globe:' + sid] = [f"{d}/{c['file']}" for c in ok[::step][:24]]
        info['globe:' + sid] = {'source': 'GLOBE_V2 (CC0-1.0)', 'gender': g, 'age': a, 'accent': ac, 'n_clips': len(P['globe:' + sid])}
    return P


P = {'HER': sorted(glob.glob(f'{HER}/*.wav'))}
for d in ('globe_S_002191', 'globe_S_007685', 'lv_castille', 'lv_hendren', 'lv_hester'):
    P['v7src:' + d] = sorted(glob.glob(f'{V7}/build/in/svclips/{d}/*.flac'))
    info['v7src:' + d] = {'source': 'voice7 source (GLOBE CC0 / LibriVox public domain)', 'gender': ['female'], 'n_clips': len(P['v7src:' + d])}
for root in ('globe', 'globe2'): P.update(globe_people(f'{V7}/judge/{root}'))
old = [s for s in P if s != 'HER']
men = globe_people(f'{OUTD}/globe_men', 'male')
spk_info = {}
for l in open(f'{V10}/dl/vctk/speaker-info.txt'):
    t = l.split()
    if t and t[0].startswith('p') and t[0][1:].isdigit(): spk_info[t[0]] = l.strip()
for s in VMEN:
    assert s != PARTNER
    fs = []
    for f in sorted(glob.glob(f'{V10}/dl/vctk/wav48_silence_trimmed/{s}/{s}_*_mic2.flac')):
        if int(f.split('_')[-2]) >= 25 and sf.info(f).duration >= 2.5: fs.append(f)
    men['vctk:' + s] = fs[:24]
    info['vctk:' + s] = {'source': 'VCTK Corpus 0.92 (CC BY 4.0)', 'speaker_info': spk_info.get(s), 'n_clips': len(fs[:24])}
partner = sorted(glob.glob(f'{PDIR}/sents/{PARTNER}_*.wav'))
partner = [f for f in partner if int(f.rsplit('_', 1)[1][:3]) >= 25][:60]

CACHE = f'{OUTD}/emb_cache.npz'; E = {}
if os.path.exists(CACHE):
    z = np.load(CACHE)
    for i, k in enumerate(z['keys']): E[str(k)] = {'ecapa': z['ecapa'][i], 'wavlm': z['wavlm'][i]}


_KC = {}


def key(p):
    if p not in _KC: _KC[p] = f'{p}|{int(os.path.getmtime(p))}'
    return _KC[p]


allp = [p for ps in list(P.values()) + list(men.values()) for p in ps] + partner
print('clips to embed', len(allp), 'cached', sum(key(p) in E for p in allp), flush=True)
for i, p in enumerate(allp):
    if key(p) not in E: E[key(p)] = embed(p)
    if i % 300 == 0: print(i, flush=True)
ks = sorted(E); np.savez(CACHE, keys=np.array(ks), ecapa=np.stack([E[k]['ecapa'] for k in ks]), wavlm=np.stack([E[k]['wavlm'] for k in ks]))


def unit(x): return x / np.linalg.norm(x)
_XC = {}


def X(M, ps):
    k = (M, id(ps))
    if k not in _XC: _XC[k] = np.stack([E[key(p)][M] for p in ps])
    return _XC[k]
def rc(M, ps, k=K):
    A = X(M, ps); idx = rng.sample(range(len(A)), min(k, len(A))); return unit(A[idx].mean(0))


def half_split(M, ps, n=40):
    A = X(M, ps); v = []
    for _ in range(n):
        idx = list(range(len(A))); rng.shuffle(idx); v.append(float(unit(A[idx[:K]].mean(0)) @ unit(A[idx[K:2 * K]].mean(0))))
    return round(float(np.mean(v)), 4), round(float(np.min(v)), 4)


rep = {'same_person_check': {}, 'dropped': []}
for s in list(men):
    if len(men[s]) < 20:
        rep['dropped'].append([s, f'only {len(men[s])} clips >= 2.5 s']); men.pop(s); continue
    hs = {M: half_split(M, men[s]) for M in ('ecapa', 'wavlm')}
    rep['same_person_check'][s] = hs
    if hs['ecapa'][0] < 0.85:
        rep['dropped'].append([s, f"ECAPA half-split {hs['ecapa'][0]} < 0.85: maybe not one person"]); men.pop(s)
# duplicates: Common Voice can list one person under several ids. Drop an added id whose full-centroid ECAPA cosine to any
# person already kept is > 0.75 (same-person level; stranger pairs sit below 0.65). Also drop an added "man" whose median F0
# (Praat, 10 clips) is above 165 Hz (not clearly a man's voice).
from svemb import f0_median
def fullc(ps):
    v = X('ecapa', ps).mean(0); return v / np.linalg.norm(v)
kept = {s: fullc(P[s]) for s in P}
rep['f0_median_hz'] = {}
for s in list(men):
    f0s = [f0_median(p) for p in men[s][:10]]; f0m = float(np.median([f for f in f0s if f > 0]))
    rep['f0_median_hz'][s] = round(f0m, 1)
    if f0m > 165:
        rep['dropped'].append([s, f'median F0 {f0m:.0f} Hz: not clearly a man']); men.pop(s); continue
    c = fullc(men[s]); near = max(kept, key=lambda k: float(kept[k] @ c)); v = float(kept[near] @ c)
    if v > 0.75:
        rep['dropped'].append([s, f'same person as {near} (full-centroid ECAPA {v:.3f})']); men.pop(s); continue
    kept[s] = c
ref_hs = {s: half_split('ecapa', P[s])[0] for s in old}
rep['women_half_split_ecapa_median'] = round(float(np.median(list(ref_hs.values()))), 4)
rep['women_half_split_ecapa_min'] = round(float(min(ref_hs.values())), 4)
P.update(men)
strangers = [s for s in P if s != 'HER']
# stranger-pair 10-clip centroid cosines (200 draws per pair is heavy; 20 draws per pair)
pairs = {}
for M in ('ecapa', 'wavlm'):
    allv, mm, ff, mf = [], [], [], []
    for i, a in enumerate(strangers):
        for b in strangers[i + 1:]:
            v = float(np.mean([rc(M, P[a]) @ rc(M, P[b]) for _ in range(20)]))
            allv.append(v)
            ga = 'm' if a in men else 'f'; gb = 'm' if b in men else 'f'
            (mm if ga == gb == 'm' else ff if ga == gb == 'f' else mf).append(v)
    pairs[M] = {'all_p99': round(float(np.percentile(allv, 99)), 4), 'all_max': round(float(max(allv)), 4),
                'men_men_p99': round(float(np.percentile(mm, 99)), 4) if mm else None, 'men_men_max': round(float(max(mm)), 4) if mm else None,
                'women_women_p99': round(float(np.percentile(ff, 99)), 4), 'men_women_p99': round(float(np.percentile(mf, 99)), 4) if mf else None,
                'n_pairs': len(allv)}
rep['stranger_pairs_k10'] = pairs
# her and the partner against everyone (200 draws, voice7 method); z over STRANGERS ONLY
def vs_all(ps, name):
    o = {}
    for M in ('ecapa', 'wavlm'):
        sc = {s: float(np.mean([rc(M, ps) @ rc(M, P[s]) for _ in range(200)])) for s in P if P[s] is not ps}
        st = np.array([v for s, v in sc.items() if s != 'HER']); mu, sd = st.mean(), st.std() + 1e-9
        top = sorted(sc, key=sc.get, reverse=True)[:5]
        o[M] = {'top5': [[s, round(sc[s], 4), round(float((sc[s] - mu) / sd), 2)] for s in top],
                'strangers_mean': round(float(mu), 4), 'strangers_sd': round(float(sd), 4)}
        if 'HER' in sc: o[M]['her'] = [round(sc['HER'], 4), round(float((sc['HER'] - mu) / sd), 2)]
    return o
if partner:
    rep['partner'] = {'speaker': PARTNER, 'n_clips': len(partner), 'half_split': {M: half_split(M, partner) for M in ('ecapa', 'wavlm')},
                      'vs_all_k10': vs_all(partner, 'PARTNER')}
rep['her_vs_strangers_k10'] = vs_all(P['HER'], 'HER')
comp = {'n_people_total_incl_her': len(P), 'n_strangers': len(strangers),
        'women': sum(1 for s in strangers if s not in men), 'men': sum(1 for s in strangers if s in men),
        'men_globe': sum(1 for s in men if s.startswith('globe:')), 'men_vctk': sum(1 for s in men if s.startswith('vctk:')),
        'clips_per_person': {s: len(P[s]) for s in P}}
rep['composition'] = comp
json.dump({s: P[s] for s in P}, open(f'{OUTD}/people_v10.json', 'w'), indent=1)
json.dump({'partner_sents_used': partner, 'partner_speaker': PARTNER}, open(f'{OUTD}/partner_people.json', 'w'), indent=1)
json.dump({'info': {s: info.get(s) for s in strangers}, **rep, 'method': __doc__}, open(f'{OUTD}/STRANGERS.json', 'w'), indent=1)
print(json.dumps({'composition': {k: v for k, v in comp.items() if k != 'clips_per_person'}, 'dropped': rep['dropped'],
                  'pairs': pairs, 'her': rep['her_vs_strangers_k10'], 'partner': rep.get('partner')}, indent=1))
print('STRANGERS-DONE', flush=True)
