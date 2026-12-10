"""voice10 JUDGE stage: independent re-run of gate 1 (distinctness) and gate 6 (WER) on the exact files the user hears.
Fresh embeddings for EVERY clip (no builder cache is read): ECAPA (speechbrain spkrec-ecapa-voxceleb) and WavLM-base-plus-SV
via voice10/tools/svemb.py.
Method (voice7): 10-clip centroid of the voice (one clip per line, the 10 picked lines) vs a random 10-clip centroid of each
person, 200 draws, mean cosine per person. Bounds ECAPA 0.512, WavLM 0.960.
z = (score - mean over the 57 STRANGERS ONLY) / sd over strangers only; HER and the PARTNER are never in the mean or sd.
Pass per model: her < bound and z_her <= 3; for a blend variant also partner < bound and z_partner <= 3.
Seeds differ from the builders' (main 1010, stability 1011, 1012).
Controls: a plain clone of her (round 9 raw takes) must FAIL; the real partner's own sentences are scored for reference.
Usage: run10.sh help -I judge/pod/judge_g1.py  -> judge/res/g1.json, judge/res/wer.json, judge/res/f0.json"""
import glob, json, os, random, re, sys, hashlib
import numpy as np
sys.path.insert(0, '/workspace/taylor/voice10/tools')
from svemb import embed, f0_median  # noqa: E402

V9, V10 = '/workspace/taylor/voice9', '/workspace/taylor/voice10'
J = f'{V10}/judge'; RES = f'{J}/res'; os.makedirs(RES, exist_ok=True)
BOUND = {'ecapa': 0.512, 'wavlm': 0.960}
K, R = 10, 200


def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()


people = json.load(open(f'{V10}/strangers/people_v10.json'))
P = {s: ps for s, ps in people.items()}
PARTNER = json.load(open(f'{V10}/strangers/partner_people.json'))['partner_sents_used']
P['PARTNER'] = PARTNER
STRANGERS = [s for s in P if s not in ('HER', 'PARTNER')]
print('persons', len(P), 'her', len(P['HER']), 'partner', len(PARTNER), 'strangers', len(STRANGERS), flush=True)

SH, BL = f'{V10}/build_shift/pack', f'{V10}/build_blend/pack'
VO = {
    'shift_p7f86': [f'{SH}/shift_p7f86/l{i:02d}.wav' for i in range(1, 11)],
    'shift_post7f86': [f'{SH}/shift_post7f86/l{i:02d}.wav' for i in range(1, 11)],
    'shift_p8f83': [f'{SH}/shift_p8f83/l{i:02d}.wav' for i in range(1, 11)],
    'blend_vox50': [f'{BL}/Vum50u5lo/l{i}.wav' for i in range(10)],
    'blend_cbx40': [f'{BL}/Nm40u5lo/l{i}.wav' for i in range(10)],
    'blend_vox50f': [f'{BL}/Vum50f5lo/l{i}.wav' for i in range(10)],
    'ctl_plain_clone_of_her': sorted(glob.glob(f'{V9}/build_light/takes/raw/vox_full/l*_t0.wav'))[:10],
    'ctl_partner_own_sentences': PARTNER[-10:],
}
BLENDED = {'blend_vox50', 'blend_cbx40', 'blend_vox50f'}
for v, fs in VO.items():
    miss = [f for f in fs if not os.path.exists(f)]
    print(v, len(fs), 'missing', miss, flush=True)
    assert not miss and len(fs) == 10, v

allp = sorted({p for ps in P.values() for p in ps} | {p for fs in VO.values() for p in fs})
print('embedding (fresh)', len(allp), flush=True)
E = {}
for i, p in enumerate(allp):
    E[p] = embed(p)
    if i % 250 == 0: print(' ', i, flush=True)


def unit(x): return x / np.linalg.norm(x)


def run(vname, files, seed):
    rng = random.Random(seed)
    out = {}
    pool = [s for s in P if not (vname == 'ctl_partner_own_sentences' and s == 'PARTNER')]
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
             'nearest_stranger': ns, 'nearest_stranger_score': round(mean[ns], 4), 'nearest_stranger_z': round(z[ns], 2),
             'top5': [[s, round(mean[s], 4), round(z[s], 2)] for s in sorted(mean, key=mean.get, reverse=True)[:5]],
             'strangers_mean': round(mu, 4), 'strangers_sd': round(sd, 4), 'n_strangers': len(STRANGERS)}
        if 'PARTNER' in mean:
            o['partner'] = round(mean['PARTNER'], 4); o['partner_z'] = round(z['PARTNER'], 2)
        o['pass_her'] = bool(mean['HER'] < BOUND[M] and z['HER'] <= 3.0)
        o['pass_partner'] = bool(vname not in BLENDED or (mean['PARTNER'] < BOUND[M] and z['PARTNER'] <= 3.0))
        out[M] = o
    out['gate1_pass'] = all(out[M]['pass_her'] and out[M]['pass_partner'] for M in ('ecapa', 'wavlm'))
    return out


res = {'method': __doc__, 'bounds': BOUND, 'k': K, 'draws': R, 'n_strangers': len(STRANGERS), 'her_clips': len(P['HER']),
       'partner_clips': len(PARTNER), 'voices': {}}
for v, fs in VO.items():
    main = run(v, fs, 1010)
    stab = [run(v, fs, s) for s in (1011, 1012)]
    main['stability'] = {M: {'her': [main[M]['her']] + [x[M]['her'] for x in stab], 'her_z': [main[M]['her_z']] + [x[M]['her_z'] for x in stab],
                             'partner': [main[M].get('partner')] + [x[M].get('partner') for x in stab],
                             'partner_z': [main[M].get('partner_z')] + [x[M].get('partner_z') for x in stab]} for M in ('ecapa', 'wavlm')}
    main['gate1_pass_all_seeds'] = bool(main['gate1_pass'] and all(x['gate1_pass'] for x in stab))
    main['partner_blended'] = v in BLENDED
    main['files'] = {f: sha(f) for f in fs}
    res['voices'][v] = main
    e, w = main['ecapa'], main['wavlm']
    print(f"{v:26s} ECAPA her {e['her']:.4f} z {e['her_z']:.2f} partner {e.get('partner')} z {e.get('partner_z')} nn {e['nearest_person']} {e['nearest_z']} | "
          f"WavLM her {w['her']:.4f} z {w['her_z']:.2f} partner {w.get('partner')} z {w.get('partner_z')} nn {w['nearest_person']} | pass {main['gate1_pass']} all-seeds {main['gate1_pass_all_seeds']}", flush=True)
json.dump(res, open(f'{RES}/g1.json', 'w'), indent=1)
print('G1-DONE', flush=True)

# ---------- F0 per line (Praat, voice10/tools/svemb.f0_median) ----------
F = {v: {os.path.basename(f): round(f0_median(f), 1) for f in fs} for v, fs in VO.items() if not v.startswith('ctl')}
json.dump(F, open(f'{RES}/f0.json', 'w'), indent=1)

# ---------- gate 6: WER (faster-whisper large-v3) ----------
import jiwer  # noqa: E402
from faster_whisper import WhisperModel  # noqa: E402
L10 = json.load(open(f'{V10}/lines10_him.json'))['lines']
SUB = [(r"\bin'(?=\s|$)", 'in'), (r"(\w)in'(?=\s|$)", r'\1ing'), (r'\bya\b', 'you'), (r"'em\b", 'them'), (r"\b'?til+\b", 'till'),
       (r'\buntil\b', 'till'), (r'\bwelp\b', 'well'), (r'\bgotta\b', 'got to'), (r'\bwanna\b', 'want to'), (r'\bgonna\b', 'going to'),
       (r'\bok\b', 'okay'), (r"\bain't\b", 'aint'), (r'\byall\b', "y'all"), (r"\byou've\b", "you've")]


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
