"""Score each clip in <test_dir> against the centroid of <ref_dir> with one sherpa-onnx model.
Usage: python -I clipscore.py <model.onnx> <ref_dir> <test_dir>"""
import sys, os, subprocess, numpy as np, sherpa_onnx
def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()
ext = sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=sys.argv[1], num_threads=6))
def emb(p):
    s = ext.create_stream(); s.accept_waveform(16000, load(p)); s.input_finished()
    e = np.array(ext.compute(s)); return e / np.linalg.norm(e)
ref = [emb(os.path.join(sys.argv[2], f)) for f in sorted(os.listdir(sys.argv[2])) if f.endswith('.flac')]
c = np.sum(ref, 0); c /= np.linalg.norm(c)
for f in sorted(os.listdir(sys.argv[3])):
    if f.endswith('.flac'): print(f, round(float(emb(os.path.join(sys.argv[3], f)) @ c), 3))
