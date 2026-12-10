"""Second-pass transcripts for clips: python -I asr_clips.py <model> <out.json> <wav> [<wav> ...] (beam 5, CPU int8)"""
import sys, json, subprocess, tempfile, os, wave
import numpy as np
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[1], device='cpu', compute_type='int8', cpu_threads=4)
res = {}
for p in sys.argv[3:]:
    tmp = tempfile.mktemp(suffix='.wav')
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', p, '-ac', '1', '-ar', '16000', tmp], check=True)
    w = wave.open(tmp); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; w.close(); os.remove(tmp)
    segs, info = m.transcribe(a, beam_size=5, language='en', vad_filter=False)
    res[p] = ' '.join(s.text.strip() for s in segs); print(os.path.basename(os.path.dirname(p)), os.path.basename(p), '|', res[p], flush=True)
json.dump(res, open(sys.argv[2], 'w'), indent=1)
