"""Smoke: helper venv. Whisper large-v3 WER of each smoke output, ECAPA/WavLM cosine to the reference (or VC target),
Praat median F0, pyworld round trip. Usage: run11.sh help tools/smoke_help.py"""
import glob, json, os, re, sys
import numpy as np
sys.path.insert(0, '/workspace/taylor/voice11/tools')
from smk11 import REF, LINE, OUT, RES, save
from svemb import embed, cos, f0_median
from faster_whisper import WhisperModel
import jiwer
asr = WhisperModel('large-v3', device='cuda', compute_type='float16')


def norm(s):
    s = s.lower().replace("’", "'")
    s = re.sub(r"[^a-z0-9' ]+", ' ', s)
    return ' '.join(s.split())


def wer(ref, hyp): return round(jiwer.wer(norm(ref), norm(hyp)), 3)


tgt = {}
try: tgt = json.load(open(f'{RES}/cbx.json')).get('vc_target')
except Exception: pass
eref = embed(REF); res = {'line': LINE, 'outputs': {}}
for f in sorted(glob.glob(f'{OUT}/*.wav')):
    b = os.path.basename(f)
    if b.startswith('ref'): continue
    segs, _ = asr.transcribe(f, language='en', beam_size=5)
    hyp = ' '.join(s.text.strip() for s in segs)
    line = LINE.replace('one bit.', 'one bit.') if 'turbo' not in b else LINE
    e = embed(f); o = {'asr': hyp, 'wer': wer(line, hyp), 'ecapa_ref': round(cos(e['ecapa'], eref['ecapa']), 3),
                       'wavlm_ref': round(cos(e['wavlm'], eref['wavlm']), 3), 'f0_median': round(f0_median(f), 1)}
    if b == 'cbx_vc.wav' and tgt and os.path.exists(tgt):
        et = embed(tgt); o['ecapa_vc_target'] = round(cos(e['ecapa'], et['ecapa']), 3); o['wavlm_vc_target'] = round(cos(e['wavlm'], et['wavlm']), 3)
        o['f0_median_target'] = round(f0_median(tgt), 1)
    res['outputs'][b] = o
import pyworld, soundfile as sf
w, sr = sf.read(REF); w = np.ascontiguousarray(w.astype(np.float64))
f0, t = pyworld.harvest(w, sr); sp = pyworld.cheaptrick(w, f0, t, sr); ap = pyworld.d4c(w, f0, t, sr)
y = pyworld.synthesize(f0, sp, ap, sr); res['pyworld_roundtrip_ok'] = bool(np.isfinite(y).all() and len(y) > 0)
save('help', res); print('SMOKE-HELP-DONE', flush=True)
