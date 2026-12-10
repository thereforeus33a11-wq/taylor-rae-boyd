"""Whisper large-v3 on every wav in the given dirs that has no entry yet in <dir>/asr.json (heard text)."""
import json, os, sys, glob, time, numpy as np, soundfile as sf, librosa
from faster_whisper import WhisperModel
t0 = time.time()
asr = WhisperModel("large-v3", device="cuda", compute_type="float16")
for d in sys.argv[1:]:
    p = f'{d}/asr.json'
    out = json.load(open(p)) if os.path.exists(p) else {}
    for f in sorted(glob.glob(f'{d}/*.wav')):
        k = os.path.basename(f)[:-4]
        if k in out: continue
        a, sr = sf.read(f, dtype='float32')
        if a.ndim > 1: a = a.mean(1)
        a = librosa.resample(a, orig_sr=sr, target_sr=16000) if sr != 16000 else a
        segs, _ = asr.transcribe(a, language='en', beam_size=5)
        out[k] = ' '.join(s.text.strip() for s in segs)
    json.dump(out, open(p, 'w'), indent=1)
    print(d, len(out), 'transcribed', round(time.time() - t0), 's', flush=True)
print('ASR-DONE', flush=True)
