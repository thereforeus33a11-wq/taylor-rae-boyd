"""CAM++ speaker embeddings (wespeaker voxceleb CAM++, Apache-2.0, ONNX via sherpa-onnx) for manifest files.
Measurement only. Mean of L2-normalised embeddings over 3 s voiced windows. Usage: python -I run_emb.py manifest.json out.npz"""
import sys, json, subprocess, numpy as np, sherpa_onnx, os
MODEL = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/find_acting/models/wespeaker_en_voxceleb_CAM++.onnx'
SR = 16000
def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-t', '240', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()
def embed(ext, x):
    n = 3 * SR; h = int(1.5 * SR)
    rms = np.array([np.sqrt(np.mean(x[i:i + n] ** 2) + 1e-12) for i in range(0, max(1, len(x) - n + 1), h)])
    thr = rms.max() * 10 ** (-20 / 20)
    E = []
    for j, i in enumerate(range(0, max(1, len(x) - n + 1), h)):
        if rms[j] < thr: continue
        s = ext.create_stream(); s.accept_waveform(SR, x[i:i + n]); s.input_finished()
        e = np.array(ext.compute(s)); E.append(e / (np.linalg.norm(e) + 1e-9))
    if not E:
        s = ext.create_stream(); s.accept_waveform(SR, x); s.input_finished()
        e = np.array(ext.compute(s)); E.append(e / (np.linalg.norm(e) + 1e-9))
    m = np.mean(E, axis=0); return m / np.linalg.norm(m)
if __name__ == '__main__':
    man = json.load(open(sys.argv[1])); out = sys.argv[2]
    ext = sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=MODEL, num_threads=1))
    old = dict(np.load(out, allow_pickle=True)) if os.path.exists(out) else {}
    files = list(old.get('files', [])); embs = list(old.get('E', []))
    for r in man:
        if r['file'] in files: continue
        files.append(r['file']); embs.append(embed(ext, load(r['file'])))
    np.savez(out, files=np.array(files), E=np.array(embs))
    print('emb', len(files))
