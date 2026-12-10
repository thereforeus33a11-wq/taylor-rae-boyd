"""voice11 build_mix copy of round-10 screen10.py (only paths changed; target band 125-150 Hz from c11m, register guard
100-175 Hz, env REG_LO/REG_HI/F0_BAND override). Round-10 docstring follows.
Screen every take and pack the best take per line (help venv; run with -I).
Usage: run10.sh help -I build_blend/scripts/screen10.py VAR[,VAR...] [--pack]
Per take: faster-whisper large-v3 WER (dialect spellings normalised, voice7/round-9 rules), F0 median (Praat, 60-500 Hz)
and range, liveliness (voice7 blandness meter), longest internal pause, edge silence, flat-top clipping, pitch-jump
(warble) rate, ECAPA.
Pick per line (WER first, then F0 in target, then the most natural):
  1. candidates = takes with WER <= 0.15 and no defect (F0 median outside his register 90-170 Hz, clipping, internal
     pause > 1.2 s, edge silence > 1.5 s, warble); if none, fewest defects, then lowest WER, then F0 closest to the band
  2. among them prefer F0 median in 125-165 Hz (his target)
  3. then the highest naturalness score = liveliness/100 - 0.5*WER + (ECAPA cosine to the variant's own centroid - median)
--pack: writes pack/<VAR>/l<i>.wav (24 kHz, gain to -20 LUFS, peak <= -1 dBFS) and montage.wav (0.6 s gaps), pick.json."""
import glob, json, os, re, sys
sys.path.insert(0, '/workspace/taylor/voice11/build_mix/scripts'); sys.path.insert(1, '/workspace/taylor/voice10/build_blend/scripts')
from c11m import B, TK, RES, PK, LINES, DRIVE, REFS, F0_LO, F0_HI, wait_gpu
import numpy as np, parselmouth, soundfile as sf, librosa, pyloudnorm as pyln
print('gpu free', wait_gpu(12), flush=True)
sys.path.insert(0, '/workspace/taylor/voice10/tools')
from svemb import embed
import blandness as BL
from faster_whisper import WhisperModel
import jiwer
asr = WhisperModel('large-v3', device='cuda', compute_type='float16')
SUB = [(r"\bin'(?=\s|$)", 'in'), (r"(\w)in'(?=\s|$)", r'\1ing'), (r'\bya\b', 'you'), (r'\bye\b', 'you'), (r'\byer\b', 'your'),
       (r"'em\b", 'them'), (r"\b'?til+\b", 'until'), (r'\bon+n\b', 'on'), (r'\bwelp\b', 'well'),
       (r'\bgotta\b', 'got to'), (r'\bwanna\b', 'want to'), (r'\bgonna\b', 'going to'), (r'\bfixin\b', 'fixing'),
       (r'\bok\b', 'okay'), (r'\bain\'t\b', 'aint'), (r'\byall\b', "y'all"), (r'\bya all\b', "y'all"), (r'\byou all\b', "y'all"),
       (r'\blookin\b', 'looking'), (r'\blooking is\b', "looking's"), (r'\banswer is\b', "answer's")]


def norm(t):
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


def f0_stats(snd):
    pt = snd.to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=500)
    f = pt.selected_array['frequency']; f = f[f > 0]
    if len(f) < 10: return 0.0, 0.0
    return float(np.median(f)), float(12 * np.log2(np.percentile(f, 95) / np.percentile(f, 5)))


def measure(p, text):
    w, sr = sf.read(p, dtype='float32')
    if w.ndim > 1: w = w.mean(1)
    dur = len(w) / sr
    seg, _ = asr.transcribe(p, language='en', beam_size=5)
    hyp = ' '.join(s.text for s in seg).strip()
    r, h = norm(text), norm(hyp)
    wer = jiwer.wer(r, h) if h else 1.0
    snd = parselmouth.Sound(p)
    rep = BL.voice_report('x', [snd]); ls = rep['lines'][0] if rep.get('lines') else {}
    f0m, f0r = f0_stats(snd)
    lead, trail = silence_edges(w, sr)
    e = embed(p)
    lv = rep.get('liveliness', 0.0)
    return {'dur': round(dur, 2), 'asr': hyp, 'wer': round(wer, 3), 'f0': round(f0m, 1), 'f0_range_st': round(f0r, 2),
            'live': round(lv, 1) if np.isfinite(lv) else 0.0,
            'max_pause': round(max(ls.get('pause_s', [0]) or [0]), 2), 'lead': round(lead, 2), 'trail': round(trail, 2),
            'clip_runs': clip_runs(w), 'jump': round(jump_rate(snd), 4), 'ecapa': e['ecapa'].tolist(), 'mtime': os.path.getmtime(p)}


cache_p = f'{RES}/take_metrics.json'
M = json.load(open(cache_p)) if os.path.exists(cache_p) else {}
if 'JUMP_BAR' not in M:
    js = [jump_rate(parselmouth.Sound(f)) for f in sorted(glob.glob(f'{REFS}/*.wav'))]
    M['JUMP_BAR'] = round(max(0.04, 3 * float(np.median(js))), 4); M['JUMP_SRC_MEDIAN'] = round(float(np.median(js)), 4)
JB = M['JUMP_BAR']


REG_LO, REG_HI = float(os.environ.get('REG_LO', '100')), float(os.environ.get('REG_HI', '175'))   # register guard: a line whose F0 median leaves his range reads as a woman (or flips register)
if os.environ.get('F0_BAND'): F0_LO, F0_HI = map(float, os.environ['F0_BAND'].split(','))   # man-leaning re-pick (env), default 125-165
TAG = os.environ.get('TAG', '')


def fails(x):
    f = []
    if x['wer'] > 0.15: f.append('wer')
    if not REG_LO <= x['f0'] <= REG_HI: f.append('f0_register')
    if x['clip_runs'] > 0: f.append('clip')
    if x['max_pause'] > 1.2: f.append('pause')
    if x['lead'] > 1.5 or x['trail'] > 1.5: f.append('edge_silence')
    if x['jump'] > JB: f.append('warble')
    return f


def in_band(x): return F0_LO <= x['f0'] <= F0_HI


vs = sys.argv[1].split(','); pack = '--pack' in sys.argv
for v in vs:
    for p in sorted(glob.glob(f'{TK}/{v}/*/l*_t*.wav')):
        key = p.replace(TK + '/', '')
        if key in M and abs(M[key].get('mtime', 0) - os.path.getmtime(p)) < 1e-3: continue
        i = int(re.search(r'/l(\d+)_t', p).group(1))
        M[key] = measure(p, LINES[i])
        x = M[key]; print(key, 'wer', x['wer'], 'f0', x['f0'], 'live', x['live'], 'range', x['f0_range_st'], 'jump', x['jump'], 'pause', x['max_pause'], fails(x), flush=True)
    json.dump(M, open(cache_p + '.tmp', 'w')); os.replace(cache_p + '.tmp', cache_p)
    keys = sorted(k for k in M if k.startswith(v + '/') and '/l' in k)
    if not keys: continue
    C = np.mean([M[k]['ecapa'] for k in keys], 0); C /= np.linalg.norm(C)
    cs = {k: float(np.dot(M[k]['ecapa'], C)) for k in keys}; med = float(np.median(list(cs.values())))
    pick = {}
    for i in range(len(LINES)):
        ks = [k for k in keys if re.search(rf'/l{i}_t\d+\.wav$', k)]
        if not ks: continue
        ok = [k for k in ks if not fails(M[k])]
        if not ok:   # fewest defects, then lowest WER, then F0 closest to his band
            nf = min(len(fails(M[k])) for k in ks); ok = [k for k in ks if len(fails(M[k])) == nf]
            wmin = min(M[k]['wer'] for k in ok); ok = [k for k in ok if M[k]['wer'] == wmin]
            dist = lambda k: max(F0_LO - M[k]['f0'], M[k]['f0'] - F0_HI, 0)
            dmin = min(dist(k) for k in ok); ok = [k for k in ok if dist(k) == dmin]
        band = [k for k in ok if in_band(M[k])]
        pool = band or ok
        sc = lambda k: M[k]['live'] / 100 - 0.5 * M[k]['wer'] + (cs[k] - med)
        best = max(pool, key=sc)
        pick[i] = {'take': best, 'wer': M[best]['wer'], 'asr': M[best]['asr'], 'f0': M[best]['f0'], 'f0_in_band': in_band(M[best]),
                   'f0_range_st': M[best]['f0_range_st'], 'live': M[best]['live'], 'fails': fails(M[best]), 'n_takes': len(ks),
                   'n_ok': len([k for k in ks if not fails(M[k])]), 'n_ok_in_band': len([k for k in ks if not fails(M[k]) and in_band(M[k])]),
                   'takes': {k: {'wer': M[k]['wer'], 'f0': M[k]['f0'], 'live': M[k]['live'], 'fails': fails(M[k])} for k in ks}}
    allf0 = [M[k]['f0'] for k in keys if M[k]['f0'] > 0]
    s = {'variant': v + TAG, 'wer_max': max(p['wer'] for p in pick.values()), 'wer_mean': round(float(np.mean([p['wer'] for p in pick.values()])), 3),
         'lines_failing': [i for i, p in pick.items() if p['fails']], 'live_mean': round(float(np.mean([p['live'] for p in pick.values()])), 1),
         'f0_median_of_lines': round(float(np.median([p['f0'] for p in pick.values()])), 1),
         'f0_mean_of_lines': round(float(np.mean([p['f0'] for p in pick.values()])), 1),
         'lines_f0_in_band': sum(p['f0_in_band'] for p in pick.values()),
         'all_takes_f0_median': round(float(np.median(allf0)), 1), 'jump_bar': JB, 'f0_band_hz': [F0_LO, F0_HI], 'pick': pick}
    print('PICK', v, 'wer_max', s['wer_max'], 'wer_mean', s['wer_mean'], 'live', s['live_mean'], 'f0', s['f0_median_of_lines'],
          'in_band', s['lines_f0_in_band'], 'all_takes_f0', s['all_takes_f0_median'], 'failing', s['lines_failing'], flush=True)
    if pack:
        d = f'{PK}/{v}{TAG}'; os.makedirs(d, exist_ok=True)
        meter = pyln.Meter(24000); mont = []
        for i in sorted(pick):
            w, sr = sf.read(f"{TK}/{pick[i]['take']}", dtype='float32')
            if sr != 24000: w = librosa.resample(w, orig_sr=sr, target_sr=24000); sr = 24000
            g = -20.0 - meter.integrated_loudness(w); w = w * 10 ** (g / 20)
            pk = float(np.abs(w).max()); w = w * (0.891 / pk) if pk > 0.891 else w
            sf.write(f'{d}/l{i}.wav', w, 24000, subtype='PCM_16'); pick[i]['pack_file'] = f'l{i}.wav'; pick[i]['gain_db'] = round(g, 2)
            mont += [w, np.zeros(int(0.6 * 24000), dtype=np.float32)]
        sf.write(f'{d}/montage.wav', np.concatenate(mont[:-1]), 24000, subtype='PCM_16')
        json.dump(s, open(f'{d}/pick.json', 'w'), indent=1)
    s['reg_hi'] = REG_HI; s['tag'] = TAG
    json.dump(s, open(f'{RES}/pick_{v}{TAG}.json', 'w'), indent=1)
print('SCREEN-DONE', flush=True)
