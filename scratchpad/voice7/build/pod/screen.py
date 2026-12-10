"""Screen every take, pick the best 2 per line per variant per teacher, and run the quick distinctness pre-check (help venv).
Usage: run7.sh help screen.py [variants]   (default: every folder in takes/)
Screen: faster-whisper large-v3 WER <= 0.25 (dialect spellings normalised), F0 median 165-260 Hz, no clipping
(flat tops: >= 3 identical samples at >= 95 % of the peak), no internal pause > 1.0 s, leading/trailing silence <= 1.5 s, no warble
(pitch-jump rate above the bar set on the sources' own clips), speaking rate 7-24 characters per second.
Pick: score = liveliness/100 (blandness.py meter) + (ECAPA cosine to the variant-teacher centroid - its median) - 0.5 * WER.
Distinctness: ECAPA / WavLM centroid of the picked takes vs each source centroid (svclips), next to the source's
half-split cosine and the plain-clone controls (ctl_H, ctl_G: the same teacher cloning the unmodified source)."""
import glob, json, os, re, sys
import numpy as np, parselmouth, soundfile as sf
sys.path.insert(0, '/workspace/taylor/voice7/build/pod')
from b7 import TK, RES, LINES, DRIVE, SV_DIRS
from svemb import embed, centroid, cos
import blandness as BL
from faster_whisper import WhisperModel
asr = WhisperModel('large-v3', device='cuda', compute_type='float16')
import jiwer

SUB = [(r"\bin'(?=\s|$)", 'in'), (r"(\w)in'(?=\s|$)", r'\1ing'), (r'\bya\b', 'you'), (r'\bye\b', 'you'), (r'\byer\b', 'your'),
       (r"'em\b", 'them'), (r"\b'?til+\b", 'until'), (r'\bon+n\b', 'on'), (r'\bwelp\b', 'well'), (r'\bsupposably\b', 'supposedly'),
       (r'\bcorn dogs\b', 'corndogs'), (r'\bcorn-dogs\b', 'corndogs'), (r'\bhiya\b', 'heya'), (r'\bhey ya\b', 'heya'),
       (r'\bgotta\b', 'got to'), (r'\bwanna\b', 'want to'), (r'\bgonna\b', 'going to'), (r'\b10\b', 'ten'), (r'\b3\b', 'three'),
       (r'\bok\b', 'okay'), (r'\bmama\b', 'momma'), (r'\bmomma\b', 'mama'), (r'\bain\'t\b', 'aint'), (r'\byall\b', "y'all")]


def norm(t):
    t = re.sub(r'\[[^\]]*\]|\([^)]*\)', ' ', t.lower())
    t = t.replace('’', "'").replace('-', ' ')
    t = re.sub(r"[^a-z0-9' ]", ' ', t)
    t = ' ' + re.sub(r'\s+', ' ', t).strip() + ' '
    for a, b in SUB: t = re.sub(a, b, t)
    t = re.sub(r"(?<!\w)'|'(?!\w)", ' ', t)
    words = [w for w in t.split() if not re.fullmatch(r'(ha)+|ah+|oh+h|hm+|mm+|uh+|um+|hah+', w)]
    return ' '.join(words)


def silence_edges(w, sr):
    fr = int(0.02 * sr); n = len(w) // fr
    if n < 3: return 0, 0
    e = 10 * np.log10(np.mean(w[:n * fr].reshape(n, fr) ** 2, 1) + 1e-10)
    on = e > max(e.max() - 40, -55)
    idx = np.where(on)[0]
    if not len(idx): return n * 0.02, n * 0.02
    return idx[0] * 0.02, (n - 1 - idx[-1]) * 0.02


def clip_runs(w):
    """Hard clipping = flat tops: runs of >= 3 identical samples at >= 95 % of the take's peak. (A natural crest that was
    peak-normalised to 0.99 has several samples near the peak, but they are not identical.)"""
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


# one cache per variant (res/tm_<variant>.json) so several screen processes can run side by side
M = {}
if os.path.exists(f'{RES}/take_metrics.json'): M.update(json.load(open(f'{RES}/take_metrics.json')))
for f in glob.glob(f'{RES}/tm_*.json'): M.update(json.load(open(f)))


def measure(p, text):
    w, sr = sf.read(p, dtype='float32')
    if w.ndim > 1: w = w.mean(1)
    dur = len(w) / sr
    seg, _ = asr.transcribe(p, language='en', beam_size=5)
    hyp = ' '.join(s.text for s in seg).strip()
    r, h = norm(text), norm(hyp)
    wer = jiwer.wer(r, h) if h else 1.0
    snd = parselmouth.Sound(p)
    rep = BL.voice_report('x', [snd])
    ls = rep['lines'][0] if rep.get('lines') else {}
    lead, trail = silence_edges(w, sr)
    e = embed(p)
    return {'dur': round(dur, 2), 'asr': hyp, 'wer': round(wer, 3), 'f0': round(ls.get('f0_median_hz', 0.0), 1),
            'live': round(rep.get('liveliness', 0.0), 1) if np.isfinite(rep.get('liveliness', np.nan)) else 0.0,
            'f0_range_st': round(ls.get('f0_range_st', 0.0), 2), 'max_pause': round(max(ls.get('pause_s', [0]) or [0]), 2),
            'lead': round(lead, 2), 'trail': round(trail, 2), 'clip_runs': clip_runs(w), 'jump': round(jump_rate(snd), 4),
            'cps': round(len(re.sub(r'\[[^\]]*\]', '', text)) / max(0.1, dur - lead - trail), 1),
            'ecapa': e['ecapa'].tolist(), 'wavlm': e['wavlm'].tolist()}


# warble bar from the sources' own clips (unmodified shortlist refs, ctl folders)
if 'JUMP_BAR' not in M:
    js = [jump_rate(parselmouth.Sound(f)) for f in glob.glob('/workspace/taylor/voice7/build/refs7/ctl_*@raw/*.wav') if '_ming' not in f]
    M['JUMP_BAR'] = round(max(0.04, 3 * float(np.median(js))), 4); M['JUMP_SRC'] = [round(x, 4) for x in js]
JB = M['JUMP_BAR']

vs = sys.argv[1].split(',') if len(sys.argv) > 1 else sorted(os.path.basename(d) for d in glob.glob(f'{TK}/*'))
if os.environ.get('MEASURE_ONLY'):
    for v in vs:
        for t in sorted(os.listdir(f'{TK}/{v}')):
            for p in sorted(glob.glob(f'{TK}/{v}/{t}/l*_t*.wav')):
                key = p.replace(TK + '/', '')
                if key in M and M[key].get('mtime') == os.path.getmtime(p): continue
                i = int(re.search(r'/l(\d+)_t', p).group(1))
                M[key] = measure(p, LINES[i]); M[key]['mtime'] = os.path.getmtime(p)
            json.dump({k: x for k, x in M.items() if k.startswith(v + '/')}, open(f'{RES}/tm_{v}.json', 'w'))
            print(v, t, 'measured', flush=True)
    print('MEASURE-DONE', flush=True); sys.exit(0)
for v in vs:
    for t in sorted(os.listdir(f'{TK}/{v}')):
        for p in sorted(glob.glob(f'{TK}/{v}/{t}/l*_t*.wav')):
            key = p.replace(TK + '/', '')
            if key in M and M[key].get('mtime') == os.path.getmtime(p): continue
            i = int(re.search(r'/l(\d+)_t', p).group(1))
            M[key] = measure(p, LINES[i]); M[key]['mtime'] = os.path.getmtime(p)
            x = M[key]
            print(key, 'wer', x['wer'], 'f0', x['f0'], 'live', x['live'], 'jump', x['jump'], 'pause', x['max_pause'], flush=True)
        json.dump({k: x for k, x in M.items() if k.startswith(v + '/')}, open(f'{RES}/tm_{v}.json', 'w'))
    json.dump({k: M[k] for k in ('JUMP_BAR', 'JUMP_SRC')}, open(f'{RES}/tm_JUMP.json', 'w'))


# re-check clipping on every take with the flat-top rule (cheap; replaces the first, too strict rule)
for k in [k for k in M if '/' in k and os.path.exists(f'{TK}/{k}')]:
    if M[k].get('clip_rule') != 'flat-top':
        try:
            w, _ = sf.read(f'{TK}/{k}', dtype='float32'); M[k]['clip_runs'] = clip_runs(w if w.ndim == 1 else w.mean(1)); M[k]['clip_rule'] = 'flat-top'
        except Exception as e:
            print('clip recheck failed', k, e)


def fails(x):
    f = []
    if x['wer'] > 0.25: f.append('wer')
    if not 165 <= x['f0'] <= 260: f.append('f0')
    if x['clip_runs'] > 0: f.append('clip')
    if x['max_pause'] > 1.0: f.append('pause')
    if x['lead'] > 1.5 or x['trail'] > 1.5: f.append('edge_silence')
    if x['jump'] > JB: f.append('warble')
    if not 7 <= x['cps'] <= 24: f.append('rate')
    return f


C = {Mo: {k: np.array(v) for k, v in np.load(f'{RES}/cents_{Mo}.npy', allow_pickle=True).item().items()} for Mo in ('ecapa', 'wavlm')}
SVS = json.load(open(f'{RES}/sv_sources.json'))
out = {'jump_bar': JB, 'variants': {}, 'picks': {}, 'rules': {'wer_max': 0.25, 'f0_median_hz': [165, 260], 'clip': 'flat tops: >= 3 identical samples in a row at >= 95% of the take peak',
       'max_internal_pause_s': 1.0, 'max_edge_silence_s': 1.5, 'warble_jump_rate_max': JB, 'chars_per_s': [7, 24],
       'pick_score': 'liveliness/100 + (ECAPA cos to variant-teacher centroid - median) - 0.5*WER; best 2 passing takes per line'}}
for v in vs:
    out['variants'][v] = {}
    allpick = {'ecapa': [], 'wavlm': []}
    for t in sorted(os.listdir(f'{TK}/{v}')):
        keys = sorted(k for k in M if k.startswith(f'{v}/{t}/') and os.path.exists(f'{TK}/{k}'))
        if not keys: continue
        ok = [k for k in keys if not fails(M[k])]
        cen = centroid([np.array(M[k]['ecapa']) for k in (ok or keys)])
        cons = {k: cos(np.array(M[k]['ecapa']), cen) for k in keys}
        med = float(np.median([cons[k] for k in (ok or keys)]))
        sc = {k: M[k]['live'] / 100 + (cons[k] - med) - 0.5 * M[k]['wer'] for k in keys}
        picks = {}
        for i in sorted({int(re.search(r'/l(\d+)_t', k).group(1)) for k in keys}):
            cand = sorted([k for k in ok if f'/l{i}_t' in k], key=lambda k: -sc[k])
            picks[i] = cand[:2]
        pk = [k for ks in picks.values() for k in ks]
        rec = {'n_takes': len(keys), 'n_pass': len(ok), 'fail_reasons': {k: fails(M[k]) for k in keys if fails(M[k])},
               'picks': {str(i): ks for i, ks in picks.items()}, 'short_lines': [i for i, ks in picks.items() if len(ks) < 2],
               'mean_wer_picked': round(float(np.mean([M[k]['wer'] for k in pk])), 3) if pk else None,
               'mean_live_picked': round(float(np.mean([M[k]['live'] for k in pk])), 1) if pk else None,
               'f0_picked': [M[k]['f0'] for k in pk], 'cons_picked': [round(cons[k], 3) for k in pk],
               'score': {k: round(sc[k], 3) for k in keys}}
        for Mo in ('ecapa', 'wavlm'):
            if pk:
                c = centroid([np.array(M[k][Mo]) for k in pk]); allpick[Mo] += [np.array(M[k][Mo]) for k in pk]
                rec[f'{Mo}_to_sources'] = {s: round(cos(c, C[Mo][s]), 4) for s in C[Mo]}
        out['variants'][v][t] = rec
        out['picks'].setdefault(v, {})[t] = rec['picks']
    if allpick['ecapa']:
        out['variants'][v]['ALL'] = {f'{Mo}_to_sources': {s: round(cos(centroid(allpick[Mo]), C[Mo][s]), 4) for s in C[Mo]} for Mo in ('ecapa', 'wavlm')}
out['source_half_split'] = {s: {Mo: SVS['sources'][s][f'{Mo}_half_split_cos'] for Mo in ('ecapa', 'wavlm')} for s in SVS['sources']}
out['cross_source'] = {Mo: SVS[f'{Mo}_cross_source_centroid_cos'] for Mo in ('ecapa', 'wavlm')}
json.dump(out, open(f'{RES}/screen.json', 'w'), indent=1)
for v in out['variants']:
    for t, r in out['variants'][v].items():
        if t == 'ALL':
            print(f'{v:10s} ALL  ecapa', r['ecapa_to_sources'], ' wavlm', r['wavlm_to_sources']); continue
        print(f"{v:10s} {t:5s} pass {r['n_pass']}/{r['n_takes']} short {r['short_lines']} wer {r['mean_wer_picked']} live {r['mean_live_picked']}"
              f"\n      ecapa {r.get('ecapa_to_sources')}\n      wavlm {r.get('wavlm_to_sources')}")
print('half-split:', out['source_half_split'])
print('SCREEN-DONE', flush=True)
