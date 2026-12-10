import sys, json, subprocess
import numpy as np
from faster_whisper import WhisperModel
m = WhisperModel('base.en', device='cpu', compute_type='int8', cpu_threads=2)
for p in sys.argv[1:]:
    raw = subprocess.run(['ffmpeg', '-v', 'quiet', '-i', p, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    segs, _ = m.transcribe(x, beam_size=1, vad_filter=False)
    print(json.dumps({'file': p.split('/')[-1], 'text': ' '.join(s.text.strip() for s in segs)}), flush=True)
