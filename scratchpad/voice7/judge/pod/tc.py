"""Judge-step timbre check (ACCENT.md 3.5), two speaker-verification models: ECAPA (speechbrain, Apache-2.0) and
WavLM-base-plus-SV. Calibrates the same-person bar at BOTH levels it is used at:
  clip level  (k=1):  single clip vs single clip           -> used for the ONE-voice check
  centroid level (k=10): centroid of 10 clips vs centroid of 10 clips -> used for the distinctness test
bar = max(EER threshold, 1st percentile of same-speaker); stranger bound = 99th percentile of different-speaker.
Calibration speakers: the 5 sources (their clean clips) + 30 GLOBE_V2 women (CC0; US English, twenties/thirties).
Usage: help-env python tc.py   (writes /workspace/taylor/voice7/judge/res/TIMBRE_CHECK.json + emb.npz)"""
import glob, json, os, sys, itertools, random
import numpy as np
sys.path.insert(0, '/workspace/taylor/voice7/build/pod')
from svemb import embed

ROOT = '/workspace/taylor/voice7'
RES = f'{ROOT}/judge/res'; os.makedirs(RES, exist_ok=True)
DRIVE = ['sunny', 'tease', 'firm', 'flare', 'bright', 'sleepy', 'sunny', 'bright', 'flare', 'soft']
VARIANTS = ['mixmod', 'ghcblend', 'hmod2', 'gmod2', 'ghblend']
TEACHERS = ['cbx', 'vox', 'ming']
SRC = {'lv_hester': 'lv_hester', 'globe:S_002191': 'globe_S_002191', 'globe:S_007685': 'globe_S_007685',
       'lv_castille': 'lv_castille', 'lv_hendren': 'lv_hendren'}
K = 10
rng = random.Random(20261205); nrng = np.random.default_rng(20261205)

# ---------- collect clips ----------
spk_clips = {}
for sid, d in SRC.items():
    spk_clips[sid] = sorted(glob.glob(f'{ROOT}/build/in/svclips/{d}/*.flac'))
for d in sorted(glob.glob(f'{ROOT}/judge/globe/S_*')):
    meta = json.load(open(f'{d}/meta.json'))
    ok = [c for c in meta['clips'] if c['duration'] >= 2.5 and os.path.exists(f"{d}/{c['file']}")]
    ok.sort(key=lambda c: (c['shard'], c['row']))
    step = max(1, len(ok) // 24)
    spk_clips['globe:' + os.path.basename(d)] = [f"{d}/{c['file']}" for c in ok[::step][:24]]
voice_clips = {}   # voice -> list of (path, line)
for v in VARIANTS:
    for t in TEACHERS:
        fs = sorted(glob.glob(f'{ROOT}/build/pack/{v}/{t}/l*_t*.flac'))
        voice_clips[f'{v}/{t}'] = [(f, int(os.path.basename(f)[1:].split('_')[0])) for f in fs]
for c in ['ctl_H', 'ctl_G']:   # positive controls: plain clones of Hester / S_002191 (all takes, pooled teachers)
    fs = sorted(glob.glob(f'{ROOT}/build/takes/{c}/*/l*_t*.wav'))
    voice_clips[f'{c}/all'] = [(f, int(os.path.basename(f)[1:].split('_')[0])) for f in fs]
emo_real = sorted(glob.glob(f'{ROOT}/judge/emo16/*.flac'))

allp = sorted({p for ps in spk_clips.values() for p in ps} | {p for vs in voice_clips.values() for p, _ in vs} | set(emo_real))
print('clips to embed', len(allp), flush=True)
E = {}
for i, p in enumerate(allp):
    E[p] = embed(p)
    if i % 200 == 0: print(i, flush=True)
np.savez(f'{RES}/emb.npz', paths=np.array(allp), ecapa=np.stack([E[p]['ecapa'] for p in allp]),
         wavlm=np.stack([E[p]['wavlm'] for p in allp]))


def unit(x): return x / np.linalg.norm(x)
def cent(M, ps): return unit(np.mean([E[p][M] for p in ps], 0))
def cosm(a, b): return float(np.dot(a, b))


def eer(same, diff):
    ths = np.linspace(-0.3, 1.0, 2601)
    frr = np.array([(same < t).mean() for t in ths]); far = np.array([(diff >= t).mean() for t in ths])
    gap = np.abs(frr - far); tot = frr + far
    best = np.where((gap <= gap.min() + 1e-12) & (tot <= tot[gap <= gap.min() + 1e-12].min() + 1e-12))[0]
    k = best[len(best) // 2]   # midpoint of the optimal run (matters when the classes separate perfectly)
    return float((frr[k] + far[k]) / 2), float(ths[k])


def stats(same, diff):
    same, diff = np.array(same), np.array(diff)
    e, t = eer(same, diff)
    return {'n_same': int(len(same)), 'n_diff': int(len(diff)), 'eer': round(e, 4), 'eer_threshold': round(t, 4),
            'same_p1': round(float(np.percentile(same, 1)), 4), 'same_p5': round(float(np.percentile(same, 5)), 4),
            'same_median': round(float(np.median(same)), 4), 'diff_median': round(float(np.median(diff)), 4),
            'diff_p99': round(float(np.percentile(diff, 99)), 4), 'diff_max': round(float(diff.max()), 4),
            'bar': round(float(max(t, np.percentile(same, 1))), 4)}


out = {'models': {'ecapa': 'speechbrain/spkrec-ecapa-voxceleb (Apache-2.0)', 'wavlm': 'microsoft/wavlm-base-plus-sv (code MIT; check only)'},
       'calibration_speakers': {s: len(ps) for s, ps in spk_clips.items()}, 'k_centroid': K, 'calibration': {}, 'voices': {},
       'one_voice_reference': {}}
spk = list(spk_clips)
for M in ('ecapa', 'wavlm'):
    # clip level
    X = {s: np.stack([E[p][M] for p in spk_clips[s]]) for s in spk}
    same1, diff1 = [], []
    for s in spk:
        S = X[s] @ X[s].T; iu = np.triu_indices(len(S), 1); same1 += S[iu].tolist()
    for a, b in itertools.combinations(spk, 2):
        diff1 += (X[a] @ X[b].T).ravel().tolist()
    c1 = stats(same1, diff1)
    # centroid level: disjoint 10-clip halves (same); 10-clip centroids of two speakers (different)
    sameK, diffK = [], []
    for s in spk:
        ps = spk_clips[s]
        for r in range(40):
            sh = ps[:]; rng.shuffle(sh)
            sameK.append(cosm(cent(M, sh[:K]), cent(M, sh[K:2 * K])))
    for a, b in itertools.combinations(spk, 2):
        for r in range(4):
            diffK.append(cosm(cent(M, rng.sample(spk_clips[a], K)), cent(M, rng.sample(spk_clips[b], K))))
    cK = stats(sameK, diffK)
    out['calibration'][M] = {'clip_level': c1, 'centroid_level': cK}
    # one-voice reference from real speakers: fraction of own clip pairs above the clip bar
    fr = {s: float(((X[s] @ X[s].T)[np.triu_indices(len(X[s]), 1)] >= c1['bar']).mean()) for s in spk}
    ref = {'own_pairs_frac_above_clip_bar': {'min': round(min(fr.values()), 3), 'median': round(float(np.median(list(fr.values()))), 3),
                                              'per_source': {s: round(fr[s], 3) for s in SRC}}}
    for sid, tag in [('lv_hester', 'lv_hester'), ('lv_castille', 'lv_castille'), ('lv_hendren', 'lv_hendren')]:
        em = [p for p in emo_real if os.path.basename(p).startswith(tag + '__')]
        if em:
            C = np.stack([E[p][M] for p in em]) @ X[sid].T
            ref[f'{sid}_emotional_snippets_vs_own_clips'] = {'n_snippets': len(em), 'frac_above_clip_bar': round(float((C >= c1['bar']).mean()), 3),
                                                            'mean': round(float(C.mean()), 4)}
    out['one_voice_reference'][M] = ref
    print(M, json.dumps(out['calibration'][M]), flush=True)


def draw_voice(vs):
    by = {}
    for p, l in vs: by.setdefault(l, []).append(p)
    pick = [rng.choice(ps) for ps in by.values()]
    rest = [p for p, _ in vs if p not in pick]
    rng.shuffle(rest)
    return (pick + rest)[:max(K, len(pick))]


for vname, vs in voice_clips.items():
    if len(vs) < K: print('skip', vname, len(vs)); continue
    o = {'n_clips': len(vs), 'lines': sorted({l for _, l in vs}), 'models': {}}
    for M in ('ecapa', 'wavlm'):
        cal = out['calibration'][M]; barK, p99K, bar1 = cal['centroid_level']['bar'], cal['centroid_level']['diff_p99'], cal['clip_level']['bar']
        R = 200; sc = {s: [] for s in spk}
        for r in range(R):
            cv = cent(M, draw_voice(vs))
            for s in spk:
                sc[s].append(cosm(cv, cent(M, rng.sample(spk_clips[s], K))))
        mean = {s: float(np.mean(v)) for s, v in sc.items()}
        full = {s: cosm(cent(M, [p for p, _ in vs]), cent(M, spk_clips[s])) for s in spk}
        allv = np.array(list(mean.values())); nn = max(mean, key=mean.get)
        z = float((mean[nn] - allv.mean()) / (allv.std() + 1e-9))
        srcs = {s: {'mean_k10': round(mean[s], 4), 'full_centroid': round(full[s], 4),
                    'frac_draws_above_bar': round(float(np.mean(np.array(sc[s]) >= barK)), 3),
                    'frac_draws_above_p99': round(float(np.mean(np.array(sc[s]) > p99K)), 3)} for s in SRC}
        nsrc = max(SRC, key=lambda s: mean[s])
        top5 = sorted(mean, key=mean.get, reverse=True)[:5]
        below_bar = all(mean[s] < barK for s in SRC)
        stranger_ok = mean[nsrc] <= p99K
        z_ok = z <= 3.0
        # ONE voice: clip pairs across different moods (drives)
        P = [(E[p][M], DRIVE[l]) for p, l in vs]
        pair = {}
        for (ea, da), (eb, db) in itertools.combinations(P, 2):
            if da == db: continue
            pair.setdefault(tuple(sorted((da, db))), []).append(cosm(ea, eb))
        allc = np.array([c for v in pair.values() for c in v])
        pm = {f'{a}|{b}': round(float(np.mean(v)), 4) for (a, b), v in pair.items()}
        one = {'n_cross_mood_pairs': int(len(allc)), 'frac_above_clip_bar': round(float((allc >= bar1).mean()), 3),
               'min_mood_pair_mean': round(min(pm.values()), 4), 'worst_mood_pair': min(pm, key=pm.get), 'mood_pair_means': pm}
        one['pass'] = bool(one['min_mood_pair_mean'] >= bar1 and one['frac_above_clip_bar'] >= 0.90)
        o['models'][M] = {'bar_k10': barK, 'stranger_p99_k10': p99K, 'clip_bar': bar1, 'sources': srcs,
                          'nearest_source': nsrc, 'nearest_source_mean_k10': round(mean[nsrc], 4),
                          'top5_nearest_all_speakers': [[s, round(mean[s], 4)] for s in top5], 'nn_z': round(z, 2),
                          'below_bar_all_sources': below_bar, 'no_closer_than_strangers': stranger_ok, 'nn_not_outlier': z_ok,
                          'distinct_pass': bool(below_bar and stranger_ok and z_ok), 'one_voice': one}
    o['distinct_pass'] = all(o['models'][M]['distinct_pass'] for M in ('ecapa', 'wavlm'))
    o['one_voice_pass'] = all(o['models'][M]['one_voice']['pass'] for M in ('ecapa', 'wavlm'))
    out['voices'][vname] = o
    print(vname, 'distinct', o['distinct_pass'], 'one', o['one_voice_pass'],
          {M: (o['models'][M]['nearest_source'], o['models'][M]['nearest_source_mean_k10']) for M in ('ecapa', 'wavlm')}, flush=True)

# pooled variants (all 3 teachers) + cross-teacher sameness
for v in VARIANTS:
    vs = [x for t in TEACHERS for x in voice_clips[f'{v}/{t}']]
    o = {'n_clips': len(vs), 'models': {}}
    for M in ('ecapa', 'wavlm'):
        cal = out['calibration'][M]; barK, p99K, bar1 = cal['centroid_level']['bar'], cal['centroid_level']['diff_p99'], cal['clip_level']['bar']
        sc = {s: [] for s in SRC}
        for r in range(200):
            cv = cent(M, rng.sample([p for p, _ in vs], K))
            for s in SRC: sc[s].append(cosm(cv, cent(M, rng.sample(spk_clips[s], K))))
        mean = {s: round(float(np.mean(x)), 4) for s, x in sc.items()}
        xt = {}
        for ta, tb in itertools.combinations(TEACHERS, 2):
            A = np.stack([E[p][M] for p, _ in voice_clips[f'{v}/{ta}']]); B = np.stack([E[p][M] for p, _ in voice_clips[f'{v}/{tb}']])
            C = A @ B.T; xt[f'{ta}|{tb}'] = {'mean': round(float(C.mean()), 4), 'frac_above_clip_bar': round(float((C >= bar1).mean()), 3)}
        o['models'][M] = {'sources_mean_k10': mean, 'nearest_source': max(mean, key=mean.get),
                          'distinct_pass': bool(max(mean.values()) < barK and max(mean.values()) <= p99K), 'cross_teacher': xt}
    o['distinct_pass'] = all(o['models'][M]['distinct_pass'] for M in ('ecapa', 'wavlm'))
    out['voices'][f'{v}/pooled'] = o
    print(v, 'pooled distinct', o['distinct_pass'], flush=True)

json.dump(out, open(f'{RES}/TIMBRE_CHECK.json', 'w'), indent=1)
print('TC-DONE', flush=True)
