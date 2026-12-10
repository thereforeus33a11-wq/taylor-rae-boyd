"""Gate 5 re-check on the pack's own MP3 decode: faster-whisper (CPU, int8) per line, judge_g1.py normaliser, word-level WER.
Usage: python -I v_wer.py MODEL  (e.g. small, medium.en, large-v3)"""
import json, re, sys, wave
import numpy as np
def rd(p):
    w = wave.open(p); assert w.getframerate() == 16000 and w.getnchannels() == 1
    return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.0
from faster_whisper import WhisperModel
V='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice9/verify'
V7='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7'
L10=json.load(open(f'{V7}/build/pod/lines10.json'))['lines']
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
def wer(r, h):
    r, h = r.split(), h.split()
    d = list(range(len(h)+1))
    for i in range(1, len(r)+1):
        p, d[0] = d[0], i
        for j in range(1, len(h)+1):
            c = min(d[j]+1, d[j-1]+1, p + (r[i-1] != h[j-1]))
            p, d[j] = d[j], c
    return d[len(h)] / max(1, len(r))
m = sys.argv[1]
asr = WhisperModel(m, device='cpu', compute_type='int8', cpu_threads=4)
out = {'asr_model_size': m, 'per_line': []}
for i in range(10):
    f = f'{V}/work/cuts/A_l{i+1:02d}_16k.wav'
    segs, info = asr.transcribe(rd(f), language='en', beam_size=5, vad_filter=False)
    hyp = ' '.join(s.text.strip() for s in segs)
    r, h = norm(L10[i]), norm(hyp)
    out['per_line'].append({'line': i+1, 'wer': round(wer(r, h) if h else 1.0, 3), 'asr': hyp, 'ref_norm': r, 'hyp_norm': h})
    print(i+1, out['per_line'][-1]['wer'], hyp, flush=True)
out['wer_max'] = max(p['wer'] for p in out['per_line']); out['wer_mean'] = round(sum(p['wer'] for p in out['per_line'])/10, 3)
out['lines_over_015'] = [p['line'] for p in out['per_line'] if p['wer'] > 0.15]
for name in ('Starting_point_Voice02_16k',):
    segs, _ = asr.transcribe(rd(f'{V}/work/{name}.wav'), language='en', beam_size=5, vad_filter=False, word_timestamps=False)
    out[name] = [[round(s.start,2), round(s.end,2), s.text.strip()] for s in segs]
    print(name, out[name], flush=True)
json.dump(out, open(f'{V}/wer_{m}.json', 'w'), indent=1)
print('max', out['wer_max'], 'mean', out['wer_mean'], 'over', out['lines_over_015'])
