"""Transcribe short windows of a recording with faster-whisper (local cache, CPU) to verify a stated age.
Usage: python asr_check.py <audio> <start_s> <dur_s> [<start_s> <dur_s> ...]
Prints JSON lines {start, dur, text}.
"""
import sys, json, subprocess, numpy as np
from faster_whisper import WhisperModel
aud = sys.argv[1]
spans = [(float(sys.argv[i]), float(sys.argv[i + 1])) for i in range(2, len(sys.argv), 2)]
m = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=4)
for s, d in spans:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(s), '-t', str(d), '-i', aud, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32).copy()
    segs, _ = m.transcribe(x, language='en', beam_size=3, vad_filter=False)
    print(json.dumps({'start': s, 'dur': d, 'text': ' '.join(z.text.strip() for z in segs)}), flush=True)
