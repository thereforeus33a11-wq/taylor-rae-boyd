"""Transcribe with timestamps: venv/bin/python -I asr.py <audio> [start_s] [dur_s]  (faster-whisper base.en, CPU, int8)"""
import sys, subprocess, tempfile, os
from faster_whisper import WhisperModel
p = sys.argv[1]; st = sys.argv[2] if len(sys.argv) > 2 else '0'; du = sys.argv[3] if len(sys.argv) > 3 else '100000'
tmp = tempfile.mktemp(suffix='.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', st, '-t', du, '-i', p, '-ac', '1', '-ar', '16000', tmp], check=True)
m = WhisperModel('base.en', device='cpu', compute_type='int8', cpu_threads=4)
import wave, numpy as np
w = wave.open(tmp); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
segs, info = m.transcribe(a, beam_size=1, vad_filter=False)
for s in segs:
    print(f"{s.start + float(st):7.1f} {s.end + float(st):7.1f} {s.text.strip()}", flush=True)
os.remove(tmp)
