"""Gate 5 and take choice (help venv, GPU). For every take in the given folders: faster-whisper large-v3 WER (dialect
spellings normalised as in voice7 screen.py), F0 median / range (Praat), edge silence, longest inner pause, clipping.
Best take per line: WER first (<= 0.15 wanted), then a quick prosody check (F0 median 165-280 Hz, no inner pause > 1.0 s,
no clipping), then (if every take misses the F0 window) the take closest to it, then the widest F0 range (livelier). Writes res/screen_<name>.json and, with PACK=1, the pack:
pack/<name>/l<i>.wav (best take, 24 kHz, -18 LUFS, peak <= -1 dBFS) + montage.wav (lines 1-10, 0.6 s gaps).
Usage: run9.sh help build_light/pod/screen_light.py NAME 'takes dir[,takes dir]'"""
import glob, json, os, re, sys
import numpy as np, soundfile as sf, parselmouth, librosa, pyloudnorm, jiwer
sys.path.insert(0, '/workspace/taylor/voice9/build_light/pod')
from bl import RES, W, LINES
from faster_whisper import WhisperModel
asr = WhisperModel('large-v3', device='cuda', compute_type='float16')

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


def f0s(p):
    pt = parselmouth.Sound(p).to_pitch_ac(time_step=0.01, pitch_floor=75, pitch_ceiling=600)
    f = pt.selected_array['frequency']; f = f[f > 0]
    if len(f) < 10: return 0.0, 0.0
    return float(np.median(f)), float(12 * np.log2(np.percentile(f, 95) / np.percentile(f, 5)))


CACHE = f'{RES}/screen_cache_{sys.argv[1]}.json'
C = json.load(open(CACHE)) if os.path.exists(CACHE) else {}


def measure(p, i):
    k = f'{p}|{int(os.path.getmtime(p))}'
    if k in C: return C[k]
    w, sr = sf.read(p, dtype='float32')
    if w.ndim > 1: w = w.mean(1)
    seg, _ = asr.transcribe(p, language='en', beam_size=5)
    hyp = ' '.join(s.text for s in seg).strip()
    r, h = norm(LINES[i]), norm(hyp)
    wer = jiwer.wer(r, h) if h else 1.0
    lead, trail, gap = edges(w, sr); fm, fr = f0s(p)
    C[k] = {'file': p, 'line': i, 'dur': round(len(w) / sr, 2), 'asr': hyp, 'wer': round(wer, 3), 'f0_median': round(fm, 1),
            'f0_range_st': round(fr, 2), 'lead': round(lead, 2), 'trail': round(trail, 2), 'max_pause': round(gap, 2), 'clip_runs': clip_runs(w)}
    return C[k]


def prosody_ok(m):
    return bool(165 <= m['f0_median'] <= 280 and m['max_pause'] <= 1.0 and m['clip_runs'] == 0 and m['lead'] <= 1.5 and m['trail'] <= 1.5)


name, dirs = sys.argv[1], sys.argv[2].split(',')
takes = {}
for d in dirs:
    for p in sorted(glob.glob(f'{d}/l*_t*.wav')):
        i = int(re.search(r'/l(\d+)_t', p).group(1)); takes.setdefault(i, []).append(p)
rows, best = {}, {}
for i in sorted(takes):
    ms = [measure(p, i) for p in takes[i]]
    for m in ms: m['prosody_ok'] = prosody_ok(m)
    rows[i] = ms
    order = sorted(ms, key=lambda m: (m['wer'] > 0.15, not m['prosody_ok'], round(max(0, m['f0_median'] - 280) + max(0, 165 - m['f0_median'])), round(m['wer'], 2), -m['f0_range_st']))
    best[i] = order[0]
    print(i, [(os.path.basename(m['file']), m['wer'], m['f0_median'], m['f0_range_st'], m['prosody_ok']) for m in ms], '->', os.path.basename(order[0]['file']), flush=True)
json.dump(C, open(CACHE, 'w'))
out = {'name': name, 'dirs': dirs, 'rule': __doc__, 'takes': rows, 'best': {str(i): b for i, b in best.items()},
       'wer_max_best': max(b['wer'] for b in best.values()), 'wer_mean_best': round(float(np.mean([b['wer'] for b in best.values()])), 3),
       'lines_over_015': [i for i, b in best.items() if b['wer'] > 0.15]}
if os.environ.get('PACK'):
    P = f'{W}/pack/{name}'; os.makedirs(P, exist_ok=True)
    meter = pyloudnorm.Meter(24000); mont = []
    for i in sorted(best):
        w, sr = sf.read(best[i]['file'], dtype='float32')
        if w.ndim > 1: w = w.mean(1)
        if sr != 24000: w = librosa.resample(w, orig_sr=sr, target_sr=24000, res_type='soxr_vhq')
        g = 10 ** ((-18 - meter.integrated_loudness(w)) / 20); w = w * g
        pk = np.abs(w).max()
        if pk > 0.891: w = w * (0.891 / pk)
        sf.write(f'{P}/l{i + 1:02d}.wav', w.astype(np.float32), 24000, subtype='PCM_16')
        mont += [w, np.zeros(int(0.6 * 24000), np.float32)]
    sf.write(f'{P}/montage_all10.wav', np.concatenate(mont[:-1]).astype(np.float32), 24000, subtype='PCM_16')
    out['pack'] = P
json.dump(out, open(f'{RES}/screen_{name}.json', 'w'), indent=1)
print('wer_max_best', out['wer_max_best'], 'over', out['lines_over_015'])
print('SCREEN-DONE', flush=True)
