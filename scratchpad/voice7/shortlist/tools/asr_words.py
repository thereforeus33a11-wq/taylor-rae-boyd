"""Transcribe with word timestamps (faster-whisper, CPU int8).
Usage: python -I asr_words.py <model> <audio> <out.json> [start_s] [dur_s]
Writes {"file","start","segments":[{"start","end","text","words":[[w,s,e,p],...]}]} with absolute times."""
import sys, json, subprocess, tempfile, os, wave
import numpy as np
from faster_whisper import WhisperModel
model, p, out = sys.argv[1], sys.argv[2], sys.argv[3]
st = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
du = sys.argv[5] if len(sys.argv) > 5 else '100000'
tmp = tempfile.mktemp(suffix='.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(st), '-t', du, '-i', p, '-ac', '1', '-ar', '16000', tmp], check=True)
w = wave.open(tmp); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; w.close(); os.remove(tmp)
m = WhisperModel(model, device='cpu', compute_type='int8', cpu_threads=int(os.environ.get('THREADS', '3')))
segs, info = m.transcribe(a, beam_size=int(os.environ.get('BEAM', '1')), vad_filter=False, word_timestamps=True, condition_on_previous_text=True)
res = []
for s in segs:
    res.append({'start': round(s.start + st, 2), 'end': round(s.end + st, 2), 'text': s.text.strip(),
                'words': [[x.word, round(x.start + st, 2), round(x.end + st, 2), round(x.probability, 3)] for x in (s.words or [])]})
json.dump({'file': p, 'start': st, 'model': model, 'segments': res}, open(out, 'w'), indent=0)
print('ok', out, len(res))
