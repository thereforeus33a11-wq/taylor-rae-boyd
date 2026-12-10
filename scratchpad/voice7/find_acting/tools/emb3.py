"""Re-embed female-pitch regions with 3 s windows (hop 1.5 s) using a chosen sherpa-onnx speaker model.
Usage: python emb3.py <audio> <seg.npz from spk_seg> <model.onnx> <out.npz>"""
import sys, subprocess, numpy as np, sherpa_onnx
aud, segnpz, model, out = sys.argv[1:5]
SR = 16000
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', aud, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
x = np.frombuffer(raw, dtype=np.float32).copy()
d = np.load(segnpz); t, f0 = d['t'], d['f0']
fem = set(np.round(t[f0 >= 165] / 0.75).astype(int))
ext = sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=model, num_threads=6))
E, T = [], []
st = 0.0
while st + 3.0 < len(x) / SR:
    k = int(round(st / 0.75))
    if all((k + j) in fem for j in range(3)):  # windows at st, st+0.75, st+1.5 all female-pitch
        seg = x[int(st * SR):int((st + 3.0) * SR)]
        s = ext.create_stream(); s.accept_waveform(SR, seg); s.input_finished()
        e = np.array(ext.compute(s)); E.append(e / (np.linalg.norm(e) + 1e-9)); T.append(st)
    st += 1.5
np.savez(out, E=np.stack(E), t=np.array(T))
print(out, len(T), 'windows')
