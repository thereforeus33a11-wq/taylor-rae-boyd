"""Verbatim re-transcription of exported clips (keeps fillers) with word timings, to set final transcripts and
catch clipped edges. Usage: run9.sh help -I tools/verify_c2.py <data dir> <manifest in> <out jsonl>"""
import json, re, sys
import numpy as np, soundfile as sf
from faster_whisper import WhisperModel
D, MIN, OUT = sys.argv[1:4]
rows = [json.loads(l) for l in open(MIN)]
m = WhisperModel('large-v3', device='cuda', compute_type='float16')
PROMPT = "Umm, so, uh, I was like, you know, we did it. Yeah, um, it's like, hmm, okay."
for r in rows:
    x, sr = sf.read(f"{D}/{r['file']}", dtype='float32')
    r['dur_check_s'] = round(len(x) / sr, 3)
    segs, _ = m.transcribe(f"{D}/{r['file']}", language='en', beam_size=5, word_timestamps=True, condition_on_previous_text=False,
                           initial_prompt=PROMPT)
    segs = list(segs)
    words = [w for s in segs for w in (s.words or [])]
    r['text_verbatim'] = ' '.join(s.text.strip() for s in segs).strip()
    r['first_word_start_s'] = round(words[0].start, 3) if words else None
    r['last_word_end_s'] = round(words[-1].end, 3) if words else None
    r['word_prob_min'] = round(min(w.probability for w in words), 3) if words else None
    r['word_prob_mean'] = round(float(np.mean([w.probability for w in words])), 3) if words else None
    r['vlogprob'] = round(float(np.mean([s.avg_logprob for s in segs])), 3) if segs else None
with open(OUT, 'w') as fo:
    for r in rows:
        fo.write(json.dumps(r) + '\n')
print('VERIFY-DONE', len(rows), flush=True)
