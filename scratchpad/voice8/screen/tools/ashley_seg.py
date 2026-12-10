"""Locate any non-guest voice inside the ia_es_ashleyf sample segments (CAM++ 1.5 s windows, 0.25 s hop).
References: host = podcast intro (first 40 s, hosts only per the episode format), guest = the finder's guest runs.
Usage: python -I ashley_seg.py src.mp3"""
import sys, subprocess, numpy as np, sherpa_onnx, json
M = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/find_acting/models/wespeaker_en_voxceleb_CAM++.onnx'
SR = 16000
src = sys.argv[1]
def seg(a, d):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(d), '-i', src, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()
ext = sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=M, num_threads=2))
def emb(x):
    s = ext.create_stream(); s.accept_waveform(SR, x); s.input_finished(); e = np.array(ext.compute(s)); return e / np.linalg.norm(e)
host = emb(seg(5, 35)); 
segs = [[367.7, 5.6], [402.2, 10.1], [1204.7, 11.0]]
guest = emb(np.concatenate([seg(a, d) for a, d in segs]))
print('host-vs-guest cos', round(float(host @ guest), 3))
for a, d in segs:
    x = seg(a, d); w = int(1.5 * SR); h = int(0.25 * SR)
    out = []
    for i in range(0, len(x) - w + 1, h):
        y = x[i:i + w]
        if np.sqrt(np.mean(y ** 2)) < 0.003: continue
        e = emb(y); out.append((round(a + i / SR, 2), round(float(e @ guest), 2), round(float(e @ host), 2)))
    print(a, d, [o for o in out])
