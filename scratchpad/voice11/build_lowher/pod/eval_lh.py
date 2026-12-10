"""Measure takes (help venv, GPU). Writes res/eval_<NAME>.json.
Per clip: faster-whisper large-v3 WER (dialect spellings normalised as in voice9 screen_light.py); F0 (Praat ac, 10 ms,
60-500 Hz): mean, median, p5, p95, range; a modal mean without frames under 0.6 x median (fry / octave-down errors);
warble = |semitone step| between consecutive voiced 10 ms frames (median, p95, share of jumps > 3 st);
HNR (Praat cc, mean over voiced frames); a no-reference quality estimate (torchaudio SQUIM objective: STOI, PESQ, SI-SDR);
edge silence, longest inner pause, clipping.
Per set (gate 1, voice7 method): ECAPA and WavLM-base-plus-SV 10-clip centroid of the set (one take per line drawn first)
vs a random 10-clip centroid of each person, 200 draws, mean cosine per person. People = HER + the 57 round-10 strangers
(people_v10.json). z is computed over STRANGERS ONLY (her own score is not in the mean or sd). Also vs the VCTK partner
(not used in this recipe; reported only) and a gender read from ECAPA: cos to the male-voiced strangers' anchor minus cos
to the female-voiced strangers' anchor (gender_check.json voice_reads; > 0 leans male).
Usage: run11.sh help build_lowher/pod/eval_shift.py NAME 'set=glob;set=glob'"""
import glob, json, os, random, re, subprocess, sys, time
import numpy as np, soundfile as sf, parselmouth, librosa, jiwer, torch
sys.path.insert(0, '/workspace/taylor/voice11/build_lowher/pod'); sys.path.insert(0, '/workspace/taylor/voice11/tools')
from bl import RES, LINES
from svemb import embed

t0 = time.time()
while int(subprocess.run(['nvidia-smi', '--query-gpu=memory.free', '--format=csv,noheader,nounits'], capture_output=True, text=True).stdout.split()[0]) < 30000:
    print('GPU busy, waiting', flush=True); time.sleep(30)
    if time.time() - t0 > 3600: sys.exit('GPU-WAIT-TIMEOUT')

SUB = [(r"\bin'(?=\s|$)", 'in'), (r"(\w)in'(?=\s|$)", r'\1ing'), (r'\bya\b', 'you'), (r'\bye\b', 'you'), (r'\byer\b', 'your'),
       (r"'em\b", 'them'), (r"\b'?til+\b", 'until'), (r'\bon+n\b', 'on'), (r'\bwelp\b', 'well'),
       (r'\bgotta\b', 'got to'), (r'\bwanna\b', 'want to'), (r'\bgonna\b', 'going to'), (r'\bfixin\b', 'fixing'),
       (r'\bok\b', 'okay'), (r'\bain\'t\b', 'aint'), (r'\byall\b', "y'all"), (r'\bdarlin\b', 'darling'), (r'\bnothin\b', 'nothing')]


def norm(t):
    t = re.sub(r'\[[^\]]*\]|\([^)]*\)', ' ', t.lower())
    t = t.replace('’', "'").replace('-', ' ')
    t = re.sub(r"[^a-z0-9' ]", ' ', t)
    t = ' ' + re.sub(r'\s+', ' ', t).strip() + ' '
    for a, b in SUB: t = re.sub(a, b, t)
    t = re.sub(r"(?<!\w)'|'(?!\w)", ' ', t)
    return ' '.join(w for w in t.split() if not re.fullmatch(r'(ha)+|ah+|oh+h|hm+|mm+|uh+|um+|hah+', w))


def edges(w, sr):
    fr = int(0.02 * sr); n = len(w) // fr
    e = 10 * np.log10(np.mean(w[:n * fr].reshape(n, fr) ** 2, 1) + 1e-10)
    on = e > max(e.max() - 40, -55); idx = np.where(on)[0]
    if not len(idx): return n * 0.02, n * 0.02, 0.0
    gaps = np.diff(idx) - 1
    return idx[0] * 0.02, (n - 1 - idx[-1]) * 0.02, float(gaps.max() * 0.02) if len(gaps) else 0.0


def clip_runs(w):
    pk = float(np.abs(w).max()) if len(w) else 0.0
    if pk <= 0: return 0
    hi = np.abs(w) >= 0.95 * pk
    same = np.concatenate([[False], (w[1:] == w[:-1]) & hi[1:] & hi[:-1]])
    d = np.diff(np.concatenate([[0], same.astype(int), [0]]))
    s, e = np.where(d == 1)[0], np.where(d == -1)[0]
    return int(((e - s) >= 2).sum())


def f0stats(p):
    snd = parselmouth.Sound(p)
    f = snd.to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=500).selected_array['frequency']
    v = f[f > 0]
    o = {}
    if len(v) < 10: return {'f0_mean': 0.0, 'f0_median': 0.0}
    med = float(np.median(v)); mod = v[v >= 0.6 * med]
    o.update(f0_mean=round(float(v.mean()), 1), f0_median=round(med, 1), f0_p5=round(float(np.percentile(v, 5)), 1),
             f0_p95=round(float(np.percentile(v, 95)), 1), f0_range_st=round(float(12 * np.log2(np.percentile(v, 95) / np.percentile(v, 5))), 2),
             f0_modal_mean=round(float(mod.mean()), 1), low_frac=round(float(1 - len(mod) / len(v)), 3))
    st = 12 * np.log2(np.where(f > 0, f, np.nan) / 100.0)
    d = np.abs(np.diff(st)); d = d[~np.isnan(d)]
    if len(d):
        o.update(warble_med=round(float(np.median(d)), 3), warble_p95=round(float(np.percentile(d, 95)), 3), jump3_frac=round(float(np.mean(d > 3)), 4))
    h = snd.to_harmonicity_cc(time_step=0.01, minimum_pitch=60).values.reshape(-1)
    h = h[h > -100]
    o['hnr_db'] = round(float(h.mean()), 2) if len(h) else 0.0
    return o


from faster_whisper import WhisperModel
asr = WhisperModel('large-v3', device='cuda', compute_type='float16')
try:
    import torchaudio
    SQ = torchaudio.pipelines.SQUIM_OBJECTIVE.get_model().cuda().eval()
except Exception as e:
    print('SQUIM unavailable:', str(e)[:200], flush=True); SQ = None


def squim(p):
    if SQ is None: return {}
    w, _ = librosa.load(p, sr=16000, mono=True)
    w = w[:16000 * 20]
    with torch.no_grad():
        s, q, r = SQ(torch.tensor(w)[None].cuda())
    return {'sq_stoi': round(float(s), 3), 'sq_pesq': round(float(q), 3), 'sq_sisdr': round(float(r), 2)}


CC = f'{RES}/clipcache.json'
C = json.load(open(CC)) if os.path.exists(CC) else {}


def measure(p, i):
    k = f'{p}|{int(os.path.getmtime(p))}'
    if k in C: return C[k]
    w, sr = sf.read(p, dtype='float32')
    if w.ndim > 1: w = w.mean(1)
    if i is not None:
        seg, _ = asr.transcribe(p, language='en', beam_size=5)
        hyp = ' '.join(s.text for s in seg).strip()
        r, h = norm(LINES[i]), norm(hyp)
        wer = jiwer.wer(r, h) if h else 1.0
    else:
        hyp, wer = None, None
    lead, trail, gap = edges(w, sr)
    m = {'file': p, 'line': i, 'dur': round(len(w) / sr, 2), 'asr': hyp, 'wer': None if wer is None else round(wer, 3),
         **f0stats(p), **squim(p), 'lead': round(lead, 2), 'trail': round(trail, 2), 'max_pause': round(gap, 2), 'clip_runs': clip_runs(w)}
    C[k] = m
    return m


# ---------------- speaker embeddings ----------------
SD = '/workspace/taylor/voice10/strangers'
P = json.load(open(f'{SD}/people_v10.json'))
PART = json.load(open(f'{SD}/partner_people.json'))['partner_sents_used']
GC = json.load(open(f'{SD}/gender_check.json'))
z = np.load(f'{SD}/emb_cache.npz')
E = {}
for i, k in enumerate(z['keys']): E[str(k).rsplit('|', 1)[0]] = {'ecapa': z['ecapa'][i], 'wavlm': z['wavlm'][i]}
EC = f'{RES}/emb_shift.npz'
if os.path.exists(EC):
    zz = np.load(EC)
    for i, k in enumerate(zz['keys']): E[str(k)] = {'ecapa': zz['ecapa'][i], 'wavlm': zz['wavlm'][i]}
MINE = set(str(k) for k in (np.load(EC)['keys'] if os.path.exists(EC) else []))


def ekey(p): return f'{p}|{int(os.path.getmtime(p))}'


def emb(p):
    if p in E and not p.startswith('/workspace/taylor/voice11/build_lowher'): return E[p]
    k = ekey(p)
    if k not in E: E[k] = embed(p); MINE.add(k)
    return E[k]


def save_emb():
    ks = sorted(MINE)
    if ks: np.savez(EC, keys=np.array(ks), ecapa=np.stack([E[k]['ecapa'] for k in ks]), wavlm=np.stack([E[k]['wavlm'] for k in ks]))


for s, ps in list(P.items()) + [('PARTNER', PART)]:
    for p in ps: emb(p)
BOUND = {'ecapa': 0.512, 'wavlm': 0.960}
K, R = 10, 200


def unit(x): return x / np.linalg.norm(x)


XP = {M: {s: np.stack([emb(p)[M] for p in ps]) for s, ps in list(P.items()) + [('PARTNER', PART)]} for M in ('ecapa', 'wavlm')}
FULL = {s: unit(XP['ecapa'][s].mean(0)) for s in XP['ecapa']}
male_s = [s for s in P if s != 'HER' and GC.get(s, {}).get('voice_reads') == 'male']
fem_s = [s for s in P if s != 'HER' and GC.get(s, {}).get('voice_reads') == 'female']
AM, AF = unit(np.mean([FULL[s] for s in male_s], 0)), unit(np.mean([FULL[s] for s in fem_s], 0))
gref = {'n_male_voiced_strangers': len(male_s), 'n_female_voiced_strangers': len(fem_s),
        'her': round(float(FULL['HER'] @ AM - FULL['HER'] @ AF), 3), 'partner': round(float(FULL['PARTNER'] @ AM - FULL['PARTNER'] @ AF), 3),
        'male_strangers_median': round(float(np.median([FULL[s] @ AM - FULL[s] @ AF for s in male_s])), 3),
        'female_strangers_median': round(float(np.median([FULL[s] @ AM - FULL[s] @ AF for s in fem_s])), 3)}

name, spec = sys.argv[1], sys.argv[2]
rng = random.Random(20261208)


def pcent(M, s, k):
    X = XP[M][s]; idx = rng.sample(range(len(X)), min(k, len(X)))
    return unit(X[idx].mean(0))


res = {'name': name, 'method': __doc__, 'bounds': BOUND, 'k': K, 'draws': R, 'n_strangers': len(P) - 1,
       'n_male_voiced_strangers': len(male_s), 'gender_read_reference': gref, 'sets': {}}
for item in spec.split(';'):
    sname, pat = item.split('=', 1)
    fs = sorted(glob.glob(pat))
    vs = [(f, int(re.search(r'/l(\d+)_', f).group(1)) if re.search(r'/l(\d+)_', f) else None) for f in fs]
    if not vs: print('skip', sname); continue
    clips = [measure(f, l) for f, l in vs]
    json.dump(C, open(CC + '.tmp', 'w')); os.replace(CC + '.tmp', CC)
    o = {'glob': pat, 'n_clips': len(vs), 'clips': clips}
    def agg(k):
        v = [c[k] for c in clips if c.get(k) is not None]
        return round(float(np.mean(v)), 3) if v else None
    o['summary'] = {k: agg(k) for k in ('wer', 'f0_mean', 'f0_median', 'f0_modal_mean', 'f0_range_st', 'low_frac', 'warble_med', 'warble_p95',
                                        'jump3_frac', 'hnr_db', 'sq_stoi', 'sq_pesq', 'sq_sisdr', 'max_pause')}
    o['summary']['wer_max'] = max((c['wer'] for c in clips if c.get('wer') is not None), default=None)
    if len(vs) >= 2:
        for f, _ in vs: emb(f)
        o['models'] = {}
        for M in ('ecapa', 'wavlm'):
            by = {}
            for j, (f, l) in enumerate(vs): by.setdefault(l if l is not None else j, []).append(f)
            sc = {s: [] for s in list(P) + ['PARTNER']}
            for r in range(R):
                pick = [rng.choice(ps) for ps in by.values()]
                rest = [f for f, _ in vs if f not in pick]; rng.shuffle(rest)
                cv = unit(np.mean([E[ekey(p)][M] for p in (pick + rest)[:max(K, len(pick))]], 0))
                for s in sc: sc[s].append(float(cv @ pcent(M, s, K)))
            mean = {s: float(np.mean(v)) for s, v in sc.items()}
            st = {s: v for s, v in mean.items() if s not in ('HER', 'PARTNER')}
            sv = np.array(list(st.values())); mu, sd = float(sv.mean()), float(sv.std() + 1e-9)
            ns = max(st, key=st.get); her = mean['HER']
            ppl = {s: v for s, v in mean.items() if s != 'PARTNER'}
            nn = max(ppl, key=ppl.get)
            o['models'][M] = {'her_mean_k10': round(her, 4), 'her_z_strangers_only': round((her - mu) / sd, 2),
                              'her_frac_draws_ge_bound': round(float(np.mean(np.array(sc['HER']) >= BOUND[M])), 3),
                              'nearest_person': nn, 'nearest_stranger': ns, 'nearest_stranger_mean_k10': round(st[ns], 4),
                              'nearest_stranger_z': round((st[ns] - mu) / sd, 2), 'strangers_mean': round(mu, 4), 'strangers_sd': round(sd, 4),
                              'partner_mean_k10': round(mean['PARTNER'], 4),
                              'top5': [[s, round(ppl[s], 4)] for s in sorted(ppl, key=ppl.get, reverse=True)[:5]],
                              'pass_bound': bool(her < BOUND[M]), 'pass_z': bool((her - mu) / sd <= 3.0)}
        fc = unit(np.mean([E[ekey(f)]['ecapa'] for f, _ in vs], 0))
        o['gender_read_ecapa'] = round(float(fc @ AM - fc @ AF), 3)
        o['gate1_pass'] = all(o['models'][M]['pass_bound'] and o['models'][M]['pass_z'] for M in ('ecapa', 'wavlm'))
        e, w = o['models']['ecapa'], o['models']['wavlm']
        print(f"{sname:24s} n={len(vs):2d} F0 {o['summary']['f0_mean']} wer {o['summary']['wer']} | ECAPA her {e['her_mean_k10']:.3f} z {e['her_z_strangers_only']:.2f} "
              f"nn {e['nearest_person']} | WavLM her {w['her_mean_k10']:.3f} z {w['her_z_strangers_only']:.2f} | part {e['partner_mean_k10']:.3f} | "
              f"g {o['gender_read_ecapa']} pesq {o['summary']['sq_pesq']} warb {o['summary']['warble_p95']} | G1 {o['gate1_pass']}", flush=True)
    res['sets'][sname] = o
    save_emb()
save_emb()
json.dump(res, open(f'{RES}/eval_{name}.json', 'w'), indent=1)
print('gender ref', gref)
print('EVAL-DONE', flush=True)
