"""voice12 JUDGE (copy of round-11 judge11_g1.py; paths -> voice12/judge, fresh seeds 1221/1222/1223, adds sha check vs the local
copies and the per-line artifact proxies of voice12/tools/acoustics12.py). Round-11 docstring follows.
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
J = '/workspace/taylor/voice12/judge'; RES = f'{J}/res'; os.makedirs(RES, exist_ok=True)
BOUND = {'ecapa': 0.512, 'wavlm': 0.960}
K, R = 10, 200
t0 = time.time()


def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()


people = json.load(open(f'{V10}/strangers/people_v10.json'))
GC = json.load(open(f'{V10}/strangers/gender_check.json'))
P = {s: ps for s, ps in people.items()}
P['P345'] = json.load(open(f'{V10}/strangers/partner_people.json'))['partner_sents_used']
p2 = json.load(open(f'{V11}/partner2/manifest.json'))
P2ALL = [s['file'] for s in p2['sents'] if int(s['id'].split('_')[1]) >= 25 and s['dur_s'] >= 2.0]
P['P301'] = P2ALL[:60]
P345_HELD = sorted(glob.glob(f'{V10}/partner/sents/p345_*.wav'))
P345_HELD = [p for p in P345_HELD if p not in set(P['P345'])][:10]
if len(P345_HELD) < 10: P345_HELD = P['P345'][-10:]
P301_HELD = P2ALL[60:70] if len(P2ALL) >= 70 else P['P301'][-10:]
NOT_STR = ('HER', 'P345', 'P301')
STRANGERS = [s for s in P if s not in NOT_STR]
gread = {s: GC.get(s, {}).get('voice_reads', 'n/a') for s in STRANGERS}
print('persons', len(P), 'her', len(P['HER']), 'p345', len(P['P345']), 'p301', len(P['P301']), 'strangers', len(STRANGERS),
      'reads', {r: sum(1 for v in gread.values() if v == r) for r in set(gread.values())}, flush=True)

CAND = json.load(open(f'{J}/cands_pod.json'))   # name -> {files: [...10], partners: [...]}
VO = {n: c['files'] for n, c in CAND.items()}
LSHA = json.load(open(f'{J}/local_sha.json'))
bad = [f for f, h in LSHA.items() if sha(f) != h]
print('sha check vs local copies:', len(LSHA) - len(bad), 'match,', len(bad), 'differ', bad[:5], flush=True)
json.dump({'n': len(LSHA), 'differ': bad}, open(f'{RES}/sha_check.json', 'w'), indent=1)
PARTNERS = {n: c['partners'] for n, c in CAND.items()}
VO['ctl_plain_clone_of_her'] = sorted(glob.glob(f'{V9}/build_light/takes/raw/vox_full/l*_t0.wav'))[:10]
VO['ctl_p345_own_heldout'] = P345_HELD
VO['ctl_p301_own_heldout'] = P301_HELD
PARTNERS.update({'ctl_plain_clone_of_her': [], 'ctl_p345_own_heldout': [], 'ctl_p301_own_heldout': []})
for v, fs in VO.items():
    miss = [f for f in fs if not os.path.exists(f)]
    assert not miss and len(fs) == 10, (v, len(fs), miss)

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
    excl = {'ctl_p345_own_heldout': 'P345', 'ctl_p301_own_heldout': 'P301'}.get(vname)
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
        for pp in ('P345', 'P301'):
            if pp in mean:
                o[pp.lower()] = round(mean[pp], 4); o[pp.lower() + '_z'] = round(z[pp], 2)
        o['pass_her'] = bool(mean['HER'] < BOUND[M] and z['HER'] <= 3.0)
        o['pass_partners'] = {pp: bool(mean[pp.upper()] < BOUND[M] and z[pp.upper()] <= 3.0) for pp in PARTNERS[vname]}
        out[M] = o
    out['gate1_pass'] = all(out[M]['pass_her'] and all(out[M]['pass_partners'].values()) for M in ('ecapa', 'wavlm'))
    return out


res = {'method': __doc__, 'bounds': BOUND, 'k': K, 'draws': R, 'n_strangers': len(STRANGERS),
       'stranger_voice_reads': {r: sum(1 for v in gread.values() if v == r) for r in set(gread.values())},
       'her_clips': len(P['HER']), 'p345_clips': len(P['P345']), 'p301_clips': len(P['P301']), 'voices': {}}
for v, fs in VO.items():
    main = run(v, fs, 1221)
    stab = [run(v, fs, s) for s in (1222, 1223)]
    main['stability'] = {M: {k: [main[M].get(k)] + [x[M].get(k) for x in stab] for k in ('her', 'her_z', 'p345', 'p345_z', 'p301', 'p301_z')}
                         for M in ('ecapa', 'wavlm')}
    main['gate1_pass_all_seeds'] = bool(main['gate1_pass'] and all(x['gate1_pass'] for x in stab))
    main['partners_blended'] = PARTNERS[v]
    main['files'] = {f: sha(f) for f in fs}
    res['voices'][v] = main
    e, w = main['ecapa'], main['wavlm']
    print(f"{v:24s} ECAPA her {e['her']:.4f} z {e['her_z']:.2f} p345 {e.get('p345')} z {e.get('p345_z')} p301 {e.get('p301')} z {e.get('p301_z')} "
          f"nn {e['nearest_person']} {e['nearest_z']} | WavLM her {w['her']:.4f} z {w['her_z']:.2f} p345 {w.get('p345')} p301 {w.get('p301')} "
          f"nn {w['nearest_person']} | pass {main['gate1_pass']} all-seeds {main['gate1_pass_all_seeds']}", flush=True)
json.dump(res, open(f'{RES}/g1.json', 'w'), indent=1)
print('G1-DONE', round(time.time() - t0), flush=True)
sys.path.insert(0, '/workspace/taylor/voice12/tools')
from acoustics12 import measure  # noqa: E402
PX = {}
KEYS = ('f0_range_st_p10_p90', 'f0_micro_jitter_cents_median', 'jitter_local_pct', 'shimmer_local_pct', 'hnr_db_mean', 'hiband_4_8k_rel_0_4k_db_voiced')
for v, c in list(CAND.items()) + [('anchor_her', {'files': ['/workspace/taylor/voice11/judge/anchor/Voice_02.mp3']})]:
    per = []
    for f in c['files']:
        try:
            m = measure(f); per.append({k: m.get(k) for k in KEYS})
        except Exception as e:
            per.append({'err': str(e)[:100]})
    med = {k: (round(float(np.median([p[k] for p in per if p.get(k) is not None])), 2) if any(p.get(k) is not None for p in per) else None) for k in KEYS}
    PX[v] = {'median_of_lines': med, 'per_line': per}
    print(v, 'proxies', med, flush=True)
json.dump(PX, open(f'{RES}/proxies.json', 'w'), indent=1)


# ---------- gate 5: F0 per line (Praat autocorrelation, 10 ms, 60-500 Hz; median of voiced frames) ----------
def f0med(p):
    f = parselmouth.Sound(p).to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=500).selected_array['frequency']
    v = f[f > 0]
    return float(np.median(v)) if len(v) else 0.0, v


F = {}
for v, fs in CAND.items():
    per = []; allv = []
    for f in fs['files']:
        m, vv = f0med(f); per.append(round(m, 1)); allv.append(vv)
    av = np.concatenate(allv)
    F[v] = {'per_line': per, 'median_of_line_medians': round(float(np.median(per)), 1),
            'median_all_voiced_frames': round(float(np.median(av)), 1),
            'h1_median_of_lines': round(float(np.median(per[:5])), 1), 'h2_median_of_lines': round(float(np.median(per[5:])), 1),
            'lines_outside_120_165': [i + 1 for i, x in enumerate(per) if not 120 <= x <= 165]}
    print(v, 'F0', F[v]['median_of_line_medians'], per, flush=True)
json.dump(F, open(f'{RES}/f0.json', 'w'), indent=1)

# ---------- gate 7: WER (faster-whisper large-v3) ----------
import jiwer  # noqa: E402
from faster_whisper import WhisperModel  # noqa: E402
L10 = json.load(open('/workspace/taylor/voice12/lines10_him.json'))['lines']
SUB = [(r"\bin'(?=\s|$)", 'in'), (r"(\w)in'(?=\s|$)", r'\1ing'), (r'\bya\b', 'you'), (r'\bye\b', 'you'), (r'\byer\b', 'your'),
       (r"'em\b", 'them'), (r"\b'?til+\b", 'till'), (r'\buntil\b', 'till'), (r'\bwelp\b', 'well'), (r'\bgotta\b', 'got to'),
       (r'\bwanna\b', 'want to'), (r'\bgonna\b', 'going to'), (r'\bfixin\b', 'fixing'), (r'\bdarlin\b', 'darling'),
       (r'\bnothin\b', 'nothing'), (r'\bok\b', 'okay'), (r"\bain't\b", 'aint'), (r'\byall\b', "y'all")]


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
for v, c in CAND.items():
    per = []
    for i, f in enumerate(c['files']):
        segs, _ = asr.transcribe(f, language='en', beam_size=5, vad_filter=False)
        hyp = ' '.join(s.text.strip() for s in segs)
        r, h = norm(L10[i]), norm(hyp)
        per.append({'line': i + 1, 'wer': round(jiwer.wer(r, h) if h else 1.0, 3), 'asr': hyp})
    W[v] = {'per_line': per, 'wer_max': max(p['wer'] for p in per), 'wer_mean': round(float(np.mean([p['wer'] for p in per])), 3),
            'lines_over_015': [p['line'] for p in per if p['wer'] > 0.15], 'pass': all(p['wer'] <= 0.15 for p in per)}
    print(v, 'WER max', W[v]['wer_max'], 'over', W[v]['lines_over_015'], flush=True)
json.dump(W, open(f'{RES}/wer.json', 'w'), indent=1)
print('WER-DONE', round(time.time() - t0), flush=True)
