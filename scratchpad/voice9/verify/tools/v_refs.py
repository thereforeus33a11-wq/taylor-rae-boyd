"""Transcribe the 10 reference-clip source ranges (PROVENANCE) to check for names/self-intro; whisper small CPU.
Usage: python -I v_refs.py"""
import json, wave, numpy as np
from faster_whisper import WhisperModel
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'; V=f'{S}/voice9/verify'
w = wave.open(f'{V}/src/src_16k.wav'); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)/32768
P = json.load(open(f'{S}/voice9/listen/PROVENANCE.json'))
asr = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=4)
out = []
for c in P['segments_used']['reference_clips_for_building']['clips']:
    a, b = c['source_start_s'], c['source_end_s']
    segs, _ = asr.transcribe(x[int(a*16000):int(b*16000)], language='en', beam_size=5, vad_filter=False)
    t = ' '.join(s.text.strip() for s in segs); out.append({'ref': c['ref_id'], 'range': [a, b], 'text': t}); print(c['ref_id'], a, b, t, flush=True)
json.dump(out, open(f'{V}/refs_text.json', 'w'), indent=1)
