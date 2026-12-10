"""Her side for round 13 (help venv, GPU Whisper; -I). Source: the round-9 dataset clips only (voice9/data/wavs via
dataset_manifest.jsonl; CC BY podcast, adult speaker). No folder named refs is listed or read.
1. Whisper large-v3 word timestamps on each clip; cut 4-9 s segments at word gaps >= 0.20 s (or punctuation), 40 ms pads.
2. Measures per segment: Praat F0 median and p10-p90 range, RMS dB (voiced), words/s, HNR.
3. Mood proxies: the dataset manifest carries no mood tags, so each segment gets a score per drive from z-scored measures
   (written before any render; see DRIVE_W). Picks per drive and delivery:
   P (playful, flirty) = the drive's top-3 with the widest range; G = top-3 with the lowest F0 (low or husky);
   B = the drive's top-1. Segments are re-used across drives only when needed.
Out: bank13/her/seg/<id>.wav (24 kHz) + bank13/her/segments.json (+ picks)."""
import json, os, re, sys, glob
sys.path.insert(0, '/workspace/taylor/voice13/tools')
from c13 import *
import numpy as np, soundfile as sf, librosa, parselmouth
from faster_whisper import WhisperModel
OUT = f'{BANK}/her'; os.makedirs(f'{OUT}/seg', exist_ok=True)
import hashlib
rows = [json.loads(l) for l in open(f'{SRC}/her_dataset_manifest.jsonl')]   # copy of voice9/data/dataset_manifest.jsonl (local)
bad = [r['id'] for r in rows if hashlib.sha256(open(f"{DATA}/{r['file']}", 'rb').read()).hexdigest() != r['sha256']]
print('dataset sha256 check:', len(rows) - len(bad), 'match,', len(bad), 'differ', bad, flush=True)
asr = WhisperModel('large-v3', device='cuda', compute_type='float16')
SR = 24000; segs = []
for r in rows:
    p = f"{DATA}/{r['file']}"; assert '/refs/' not in p
    x, _ = librosa.load(p, sr=SR)
    ws = []
    for s in asr.transcribe(p, language='en', beam_size=5, word_timestamps=True)[0]:
        ws += [w for w in s.words]
    i = 0
    while i < len(ws):
        j = i; best = None
        while j < len(ws) and ws[j].end - ws[i].start <= 9.0:
            d = ws[j].end - ws[i].start
            gap = (ws[j + 1].start - ws[j].end) if j + 1 < len(ws) else 1.0
            if d >= 4.0 and (gap >= 0.20 or re.search(r'[.!?,;]$', ws[j].word.strip())): best = j
            j += 1
        if best is None: i += 1; continue
        a = max(0, int((ws[i].start - 0.04) * SR)); b = min(len(x), int((ws[best].end + 0.04) * SR))
        txt = ''.join(w.word for w in ws[i:best + 1]).strip()
        sid = f"{r['id']}_{len(segs):03d}"
        y = x[a:b]; pk = float(np.abs(y).max()); y = y * (0.95 / pk) if pk > 0.95 else y
        sf.write(f'{OUT}/seg/{sid}.wav', y.astype(np.float32), SR, subtype='PCM_16')
        segs.append({'id': sid, 'clip': r['id'], 'start_s': round(a / SR, 3), 'end_s': round(b / SR, 3), 'text': txt,
                     'n_words': best + 1 - i, 'laughter': r.get('tagger_laughter_max'), 'file': f'{OUT}/seg/{sid}.wav'})
        i = best + 1
    print(r['id'], len(segs), flush=True)
for s in segs:
    snd = parselmouth.Sound(s['file'])
    f = snd.to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=500).selected_array['frequency']; v = f > 0
    x = snd.values[0]; fr = int(0.01 * SR); n = len(x) // fr
    e = 10 * np.log10(np.mean(x[:n * fr].reshape(n, fr) ** 2, 1) + 1e-10)
    vv = v[:n] if len(v) >= n else np.pad(v, (0, n - len(v)))
    hnr = snd.to_harmonicity_cc(time_step=0.01, minimum_pitch=75).values; hnr = hnr[hnr > -100]
    fv = f[v]
    s.update(f0=float(np.median(fv)) if len(fv) else 0.0,
             rng=float(12 * np.log2(np.percentile(fv, 90) / np.percentile(fv, 10))) if len(fv) > 20 else 0.0,
             rms=float(np.mean(e[vv])) if vv.any() else -60.0, rate=s['n_words'] / (s['end_s'] - s['start_s']),
             hnr=float(hnr.mean()) if len(hnr) else 0.0)
segs = [s for s in segs if s['f0'] > 0 and s['rng'] > 0]
K = ['f0', 'rng', 'rms', 'rate', 'hnr']
mu = {k: np.mean([s[k] for s in segs]) for k in K}; sd = {k: np.std([s[k] for s in segs]) + 1e-9 for k in K}
for s in segs: s['z'] = {k: round((s[k] - mu[k]) / sd[k], 3) for k in K}
DRIVE_W = {'bright': {'rng': 1, 'rms': 1, 'f0': 1}, 'flare': {'rms': 1, 'rate': 1, 'f0': 0.5},
           'sunny': {'f0': 0.7, 'rng': 0.7, 'rms': 0.3}, 'tease': {'rate': -1, 'rng': 0.7},
           'firm': {'rms': 1, 'rng': -0.7, 'rate': 0.3}, 'sleepy': {'rms': -1, 'rate': -1, 'f0': -0.5},
           'soft': {'rms': -1, 'f0': -0.7, 'rng': -0.3}}
picks = {}
for dv, W in DRIVE_W.items():
    order = sorted(segs, key=lambda s: -sum(w * s['z'][k] for k, w in W.items()))
    top = order[:3]
    picks[dv] = {'B': top[0]['id'], 'P': max(top, key=lambda s: s['rng'])['id'], 'G': min(top, key=lambda s: s['f0'])['id'],
                 'top3': [t['id'] for t in top]}
json.dump({'method': __doc__, 'drive_weights': DRIVE_W, 'n_segments': len(segs), 'segments': segs, 'picks': picks},
          open(f'{OUT}/segments.json', 'w'), indent=1)
print('picks', json.dumps(picks), flush=True)
print('HER13-DONE', len(segs), flush=True)
