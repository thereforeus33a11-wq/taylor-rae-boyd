"""Measure every take in the given folders (help venv, GPU Whisper; run with -I).
Per take: Whisper large-v3 WER (round-11 screen11m dialect normaliser), Praat F0 median and p10-p90 / p5-p95 range,
liveliness (voice7/round-10 blandness meter), longest internal pause, edge silence, flat-top clipping, pitch-jump (warble)
rate vs round 11's bar, and the round-11 verify artifact proxies (acoustics12: F0 micro-jitter cents, jitter %, shimmer %,
HNR, CPPS, 4-8 kHz rel. 0-4 kHz, 4-8 kHz flatness, clicks).
Usage: run12.sh help -I build_gruff/scripts/gmeasure.py DIR [DIR ...]   (DIR relative to build_gruff, e.g. screen/a130_G)
Cache: build_gruff/res/metrics_<env TAG>.json (one file per parallel process; key = path relative to build_gruff; re-measured when the file changes)."""
import glob, json, os, re, sys, time
sys.path.insert(0, '/workspace/taylor/voice12/build_gruff/scripts')
from g12 import *
import numpy as np, soundfile as sf, parselmouth
sys.path.insert(1, '/workspace/taylor/voice10/build_blend/scripts')
import blandness as BL
import acoustics12 as AC
print('gpu free', wait_gpu(6), flush=True)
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


def silence_edges(w, sr):
    fr = int(0.02 * sr); n = len(w) // fr
    if n < 3: return 0, 0
    e = 10 * np.log10(np.mean(w[:n * fr].reshape(n, fr) ** 2, 1) + 1e-10)
    idx = np.where(e > max(e.max() - 40, -55))[0]
    if not len(idx): return n * 0.02, n * 0.02
    return idx[0] * 0.02, (n - 1 - idx[-1]) * 0.02


def clip_runs(w):
    pk = float(np.abs(w).max()) if len(w) else 0.0
    if pk <= 0: return 0
    hi = np.abs(w) >= 0.95 * pk
    same = np.concatenate([[False], (w[1:] == w[:-1]) & hi[1:] & hi[:-1]])
    d = np.diff(np.concatenate([[0], same.astype(int), [0]]))
    s, e = np.where(d == 1)[0], np.where(d == -1)[0]
    return int(((e - s) >= 2).sum())


def jump_rate(snd):
    t, f0 = BL.pitch_track(snd)
    if t is None: return 1.0
    st = 12 * np.log2(np.maximum(f0, 1) / 100.0); v = f0 > 0
    pairs = v[1:] & v[:-1]
    if pairs.sum() < 10: return 1.0
    return float((np.abs(np.diff(st))[pairs] > 1.5).mean())


def f0s(snd):
    f = snd.to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=500).selected_array['frequency']; f = f[f > 0]
    if len(f) < 10: return 0.0, 0.0, 0.0
    return (float(np.median(f)), float(12 * np.log2(np.percentile(f, 90) / np.percentile(f, 10))),
            float(12 * np.log2(np.percentile(f, 95) / np.percentile(f, 5))))


AK = ['f0_micro_jitter_cents_median', 'jitter_local_pct', 'shimmer_local_pct', 'hnr_db_mean', 'cpps_db',
      'hiband_4_8k_rel_0_4k_db_voiced', 'flatness_4_8k_voiced', 'clicks', 'f0_mod_4_12hz_share']
JB = json.load(open('/workspace/taylor/voice11/build_mix/res/take_metrics.json'))['JUMP_BAR']   # round-11 warble bar (read only)


def measure(p, text):
    w, sr = sf.read(p, dtype='float32')
    if w.ndim > 1: w = w.mean(1)
    seg, _ = asr.transcribe(p, language='en', beam_size=5)
    hyp = ' '.join(s.text for s in seg).strip()
    r, h = norm(text), norm(hyp)
    wer = jiwer.wer(r, h) if h else 1.0
    snd = parselmouth.Sound(p)
    rep = BL.voice_report('x', [snd]); ls = rep['lines'][0] if rep.get('lines') else {}
    f0m, r1090, r595 = f0s(snd)
    lead, trail = silence_edges(w, sr)
    lv = rep.get('liveliness', 0.0)
    a = AC.measure(p)
    o = {'dur': round(len(w) / sr, 2), 'asr': hyp, 'wer': round(wer, 3), 'f0': round(f0m, 1), 'f0_range_st': round(r1090, 2),
         'f0_range_st_p5_p95': round(r595, 2), 'live': round(lv, 1) if np.isfinite(lv) else 0.0,
         'max_pause': round(max(ls.get('pause_s', [0]) or [0]), 2), 'lead': round(lead, 2), 'trail': round(trail, 2),
         'clip_runs': clip_runs(w), 'jump': round(jump_rate(snd), 4), 'mtime': os.path.getmtime(p)}
    o.update({k: a.get(k) for k in AK})
    return o


asr = WhisperModel('large-v3', device='cuda', compute_type='float16')
cp = f"{G}/res/metrics_{os.environ.get('TAG', 'main')}.json"; os.makedirs(f'{G}/res', exist_ok=True)
M = json.load(open(cp)) if os.path.exists(cp) else {}
SEEN = {}
for _p in glob.glob(f'{G}/res/metrics_*.json'):
    try: SEEN.update(json.load(open(_p)))
    except Exception: pass
SEEN.update(M)
t0 = time.time(); n = 0
for d in sys.argv[1:]:
    for p in sorted(glob.glob(f'{G}/{d}/l*_t*.wav')):
        key = os.path.relpath(p, G)
        if key in SEEN and abs(SEEN[key].get('mtime', 0) - os.path.getmtime(p)) < 1e-3: continue
        i = int(re.search(r'/l(\d+)_t', p).group(1))
        M[key] = measure(p, LINES[i]); n += 1
        x = M[key]
        print(key, 'wer', x['wer'], 'f0', x['f0'], 'rng', x['f0_range_st'], 'live', x['live'], 'mj', x['f0_micro_jitter_cents_median'],
              'shim', x['shimmer_local_pct'], 'hi', x['hiband_4_8k_rel_0_4k_db_voiced'], flush=True)
        if n % 20 == 0:
            json.dump(M, open(cp + '.tmp', 'w')); os.replace(cp + '.tmp', cp)
json.dump(M, open(cp + '.tmp', 'w')); os.replace(cp + '.tmp', cp)
print('GMEASURE-DONE', n, round(time.time() - t0), flush=True)
