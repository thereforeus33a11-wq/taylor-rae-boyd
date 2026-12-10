"""voice12 restart smoke (help venv): ONE flat12.py pass (keep 0.6, 'all') on smoke2/out/C_B.wav, ONE Whisper large-v3
WER (round-11 normaliser) on the raw and flattened files, ONE ECAPA (+ WavLM-SV, same embed call) single-file cosine to her
69-clip centroid. Writes smoke2/flat/CB_k060_all.wav and smoke2/res/help.json. Usage: run12.sh help -I tools/smoke2_help12.py"""
import json, os, re, sys, time
sys.path.insert(0, '/workspace/taylor/voice12/tools')
from c12 import *
import numpy as np, soundfile as sf
from flat12 import flatten, f0_stats
t0 = time.time()
OUT = f'{V12}/smoke2/out'; FL = f'{V12}/smoke2/flat'; RS = f'{V12}/smoke2/res'
os.makedirs(FL, exist_ok=True)
src = f'{OUT}/C_B.wav'; res = {'src': src}
x, fs = sf.read(src, dtype='float64')
if x.ndim > 1: x = x.mean(1)
y, info = flatten(x, fs, 0.6, 'all')
fo = f'{FL}/CB_k060_all.wav'; sf.write(fo, y.astype(np.float32), fs, subtype='PCM_16')
info['before_praat'] = f0_stats(src); info['after_praat'] = f0_stats(fo)
res['flatten'] = info
print('FLAT', json.dumps(info), flush=True)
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


t1 = time.time()
asr = WhisperModel('large-v3', device='cuda', compute_type='float16')
res['whisper_load_s'] = round(time.time() - t1, 1); res['wer'] = {}
for lab, f in (('raw', src), ('flat_k060', fo)):
    segs, _ = asr.transcribe(f, language='en', beam_size=5)
    hyp = ' '.join(s.text.strip() for s in segs)
    res['wer'][lab] = {'asr': hyp, 'wer': round(jiwer.wer(norm(LINES[1]), norm(hyp)), 3)}
print('WER', json.dumps(res['wer']), flush=True)
del asr
sys.path.insert(0, '/workspace/taylor/voice10/tools')
from svemb import embed, cos
E = {}
z = np.load(f'{V10}/strangers/emb_cache.npz')
for i, k in enumerate(z['keys']): E[str(k)] = {'ecapa': z['ecapa'][i], 'wavlm': z['wavlm'][i]}
her = {'ecapa': [], 'wavlm': []}; cached = 0
for p in HER_WAVS:
    e = E.get(f'{p}|{int(os.path.getmtime(p))}')
    if e is None: e = embed(p)
    else: cached += 1
    for M in her: her[M].append(e[M])
hc = {M: np.mean(her[M], 0) / np.linalg.norm(np.mean(her[M], 0)) for M in her}
t1 = time.time()
res['spk_single'] = {'her_clips': len(HER_WAVS), 'her_clips_cached': cached}
for lab, f in (('raw', src), ('flat_k060', fo)):
    e = embed(f); res['spk_single'][lab] = {M: round(cos(e[M], hc[M]), 4) for M in hc}
res['spk_s'] = round(time.time() - t1, 1)
print('SPK', json.dumps(res['spk_single']), flush=True)
res['elapsed_s'] = round(time.time() - t0)
json.dump(res, open(f'{RS}/help.json', 'w'), indent=1)
print('SMOKE2-HELP12-DONE', res['elapsed_s'], flush=True)
