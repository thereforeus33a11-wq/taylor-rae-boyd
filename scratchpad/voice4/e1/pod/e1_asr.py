"""faster-whisper large-v3 with word timestamps on every E1 draw (qwen-env via qpy.sh). Writes e1/asr_words.json.
Usage: e1_asr.py [dir]  (only wavs whose recipe .json exists; incremental)"""
import json, os, sys, glob, time, soundfile as sf, librosa
from faster_whisper import WhisperModel
D = sys.argv[1] if len(sys.argv) > 1 else '/workspace/taylor/accent/e1/raw'
OUT = os.path.join(os.path.dirname(D.rstrip('/')), 'asr_words.json')
res = json.load(open(OUT)) if os.path.exists(OUT) else {}
asr = WhisperModel('large-v3', device='cuda', compute_type='float16'); t0 = time.time()
for f in sorted(glob.glob(f'{D}/*.wav')):
    k = os.path.basename(f)[:-4]
    if k in res or not os.path.exists(f[:-4] + '.json'): continue
    a, sr = sf.read(f, dtype='float32')
    if a.ndim > 1: a = a.mean(1)
    a16 = librosa.resample(a, orig_sr=sr, target_sr=16000) if sr != 16000 else a
    segs, _ = asr.transcribe(a16, language='en', beam_size=5, word_timestamps=True)
    res[k] = [[w.word.strip(), round(w.start, 3), round(w.end, 3)] for s in segs for w in s.words]
json.dump(res, open(OUT, 'w'), indent=0)
print('ASR-DONE', len(res), round(time.time() - t0), 's', flush=True)
