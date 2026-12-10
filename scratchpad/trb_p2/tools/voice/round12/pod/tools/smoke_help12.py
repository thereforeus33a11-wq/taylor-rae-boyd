"""voice12 PREP smoke (help venv, GPU for Whisper and the speaker models). After smoke_vox12.py.
 1. round-10 C post step: WORLD -5 st / formants x0.925 (24 kHz, soxr) on (a) the stored 'lite' take l1_t0 and (b) the
    re-rendered one, compared with the stored post take (is C's post step reproducible?)
 2. MELODY FLATTENING (flat12.py) on one rendered line: MX6's judged line 2 (pack l1.wav) and the C_B style-note take;
    keep 1.0 (WORLD round trip only), 0.7, 0.6, 0.5 ('all') and 0.6 'slow'; F0 range before/after in semitones
 3. gentle high shelf (+3 dB, 3->6 kHz) on the keep-0.6 file; 4-8 kHz band before/after
 4. Whisper large-v3 WER (round-11 dialect normaliser) on every smoke file
 5. artifact proxies (round-11 verify acoustics: F0 micro-jitter cents, jitter %, shimmer %, HNR, CPPS, 4-8 kHz rel.
    0-4 kHz, 4-8 kHz flatness) on every smoke file + her clean ref of the same drive + C's judged line 2 for scale
 6. ECAPA / WavLM-SV single-file cosine to her 69-clip centroid (info only; the gate itself = sv12.py)
Writes smoke/flat/*.wav, smoke/res/help.json. Usage: run12.sh help -I tools/smoke_help12.py"""
import glob, json, os, re, sys, time
sys.path.insert(0, '/workspace/taylor/voice12/tools')
from c12 import *
import numpy as np, soundfile as sf, librosa
from flat12 import flatten, shelf, f0_stats
import acoustics12 as AC
t0 = time.time()
OUT = f'{V12}/smoke/out'; REP = f'{V12}/smoke/repro'; FL = f'{V12}/smoke/flat'; RS = f'{V12}/smoke/res'
os.makedirs(FL, exist_ok=True)
res = {'c10_post': {}, 'flatten': {}, 'shelf': {}, 'wer': {}, 'proxies': {}, 'spk_single': {}}


def corr(a, b):
    n = min(len(a), len(b))
    return round(float(np.corrcoef(a[:n], b[:n])[0, 1]), 5), round(float(np.abs(a[:n] - b[:n]).max()), 5), [len(a), len(b)]


# 1. C post step
def post(p):
    x, sr = sf.read(p, dtype='float64')
    if x.ndim > 1: x = x.mean(1)
    if sr != 24000: x = librosa.resample(x, orig_sr=sr, target_sr=24000, res_type='soxr_vhq'); sr = 24000
    f0, sp, ap = world_analyse(x, sr)
    y, b, a = world_apply(x, sr, f0, sp, ap, C10_POST)
    return y.astype(np.float32), b, a


stored_post, _ = sf.read(f'{C10_TK_POST}/l1_t0.wav', dtype='float32')
for lab, src in (('stored_lite', f'{C10_TK_LITE}/l1_t0.wav'), ('rerendered_lite', f'{REP}/C10lite_l1_t0.wav')):
    if not os.path.exists(src): res['c10_post'][lab] = 'missing'; continue
    y, b, a = post(src)
    o = f'{REP}/C10post_from_{lab}_l1_t0.wav'; sf.write(o, y, 24000, subtype='PCM_16')
    y16, _ = sf.read(o, dtype='float32')
    c, mx, ln = corr(y16, stored_post)
    res['c10_post'][lab] = {'out': o, 'f0_before': round(b, 1), 'f0_after': round(a, 1), 'corr_vs_stored_post': c, 'max_abs_diff': mx, 'len': ln,
                            'identical': bool(len(y16) == len(stored_post) and np.array_equal(y16, stored_post))}
print('C10 post', json.dumps(res['c10_post']), flush=True)

# 2-3. flattening + shelf
srcs = {'MX6l1': f'{V11}/build_mix/pack/MX6/l1.wav', 'CB': f'{OUT}/C_B.wav'}
for sn, sp in srcs.items():
    if not os.path.exists(sp): continue
    x, fs = sf.read(sp, dtype='float64')
    if x.ndim > 1: x = x.mean(1)
    res['flatten'][sn] = {'src': sp, 'sr': fs, 'before': f0_stats(sp), 'out': {}}
    for keep, mode in ((1.0, 'all'), (0.7, 'all'), (0.6, 'all'), (0.5, 'all'), (0.6, 'slow')):
        y, info = flatten(x, fs, keep, mode)
        o = f'{FL}/{sn}_k{int(round(keep * 100)):03d}_{mode}.wav'; sf.write(o, y.astype(np.float32), fs, subtype='PCM_16')
        info['after_praat'] = f0_stats(o); res['flatten'][sn]['out'][os.path.basename(o)] = info
        print('FLAT', sn, keep, mode, json.dumps(info), flush=True)
    o6 = f'{FL}/{sn}_k060_all.wav'; y6, _ = sf.read(o6, dtype='float64')
    o = f'{FL}/{sn}_k060_all_sh3.wav'; sf.write(o, shelf(y6, fs, 3.0, 3000, 6000).astype(np.float32), fs, subtype='PCM_16')
    res['shelf'][sn] = {'in': o6, 'out': o, 'gain_db': 3.0, 'ramp_hz': [3000, 6000]}

# 4. Whisper WER
sys.path.insert(1, '/workspace/taylor/voice10/build_blend/scripts')
from faster_whisper import WhisperModel
import jiwer
SUB = [(r"\bin'(?=\s|$)", 'in'), (r"(\w)in'(?=\s|$)", r'\1ing'), (r'\bya\b', 'you'), (r'\bye\b', 'you'), (r'\byer\b', 'your'),
       (r"'em\b", 'them'), (r"\b'?til+\b", 'until'), (r'\bon+n\b', 'on'), (r'\bwelp\b', 'well'),
       (r'\bgotta\b', 'got to'), (r'\bwanna\b', 'want to'), (r'\bgonna\b', 'going to'), (r'\bfixin\b', 'fixing'),
       (r'\bok\b', 'okay'), (r'\bain\'t\b', 'aint'), (r'\byall\b', "y'all"), (r'\bya all\b', "y'all"), (r'\byou all\b', "y'all"),
       (r'\blookin\b', 'looking'), (r'\blooking is\b', "looking's"), (r'\banswer is\b', "answer's")]


def norm(t):   # screen11m.py norm(), unchanged
    t = re.sub(r'\[[^\]]*\]|\([^)]*\)', ' ', t.lower())
    t = t.replace('’', "'").replace('-', ' ')
    t = re.sub(r"[^a-z0-9' ]", ' ', t)
    t = ' ' + re.sub(r'\s+', ' ', t).strip() + ' '
    for a, b in SUB: t = re.sub(a, b, t)
    t = re.sub(r"(?<!\w)'|'(?!\w)", ' ', t)
    return ' '.join(w for w in t.split() if not re.fullmatch(r'(ha)+|ah+|oh+h|hm+|mm+|uh+|um+|hah+', w))


asr = WhisperModel('large-v3', device='cuda', compute_type='float16')
files = sorted(glob.glob(f'{OUT}/*.wav')) + sorted(glob.glob(f'{REP}/*.wav')) + sorted(glob.glob(f'{FL}/*.wav')) + [srcs['MX6l1']]
for f in files:
    segs, _ = asr.transcribe(f, language='en', beam_size=5)
    hyp = ' '.join(s.text.strip() for s in segs)
    res['wer'][os.path.relpath(f, V12) if f.startswith(V12) else f] = {'asr': hyp, 'wer': round(jiwer.wer(norm(LINES[1]), norm(hyp)), 3)}
print('WER', json.dumps({k: v['wer'] for k, v in res['wer'].items()}), flush=True)

# 5. proxies
scale = {'her_ref_tease_v9r_026': f'{REFS}/v9r_026.wav', 'C10_judged_l02': f'{V10}/build_shift/pack/shift_post7f86/l02.wav'}
for lab, f in list(scale.items()) + [(os.path.relpath(f, V12) if f.startswith(V12) else 'MX6_judged_l1', f) for f in files]:
    try: res['proxies'][lab] = AC.measure(f)
    except Exception as e: res['proxies'][lab] = {'error': repr(e)[:200]}
KEYS = ['f0_median_hz', 'f0_range_st_p10_p90', 'f0_micro_jitter_cents_median', 'jitter_local_pct', 'shimmer_local_pct', 'hnr_db_mean',
        'cpps_db', 'hiband_4_8k_rel_0_4k_db_voiced', 'flatness_4_8k_voiced']
for lab, o in res['proxies'].items():
    print('PROXY', lab, json.dumps({k: o.get(k) for k in KEYS}), flush=True)

# 6. single-file speaker cosine to her centroid
sys.path.insert(0, '/workspace/taylor/voice10/tools')
from svemb import embed, cos
E = {}
z = np.load(f'{V10}/strangers/emb_cache.npz')
for i, k in enumerate(z['keys']): E[str(k)] = {'ecapa': z['ecapa'][i], 'wavlm': z['wavlm'][i]}
her = {'ecapa': [], 'wavlm': []}; cached = 0
for p in HER_WAVS:
    k = f'{p}|{int(os.path.getmtime(p))}'
    e = E.get(k)
    if e is None: e = embed(p)
    else: cached += 1
    for M in her: her[M].append(e[M])
hc = {M: np.mean(her[M], 0) / np.linalg.norm(np.mean(her[M], 0)) for M in her}
res['spk_single']['her_clips_cached'] = cached
for f in [f for f in files if '/flat/' not in f] + [f'{FL}/MX6l1_k060_all.wav', f'{FL}/CB_k060_all.wav']:
    if not os.path.exists(f): continue
    e = embed(f)
    res['spk_single'][os.path.basename(f)] = {M: round(cos(e[M], hc[M]), 4) for M in hc}
print('SPK', json.dumps(res['spk_single']), flush=True)
res['elapsed_s'] = round(time.time() - t0)
json.dump(res, open(f'{RS}/help.json', 'w'), indent=1)
print('SMOKE-HELP12-DONE', res['elapsed_s'], flush=True)
