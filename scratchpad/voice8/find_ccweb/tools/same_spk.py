"""Cosine similarity (CAM++) between a reference clip (e.g. the lineup sample) and given spans of a recording,
using 3 s windows; reports per-span median similarity. Used to confirm the age statement is spoken by the
sampled speaker, and to compare speakers across videos.
Usage: python same_spk.py <ref.wav> <audio> <start_s> <dur_s> [...]
       python same_spk.py --pair <a.wav> <b.wav>
"""
import sys, json, subprocess, numpy as np, sherpa_onnx
MODEL = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/find_acting/models/wespeaker_en_voxceleb_CAM++.onnx'
SR = 16000
ext = sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=MODEL, num_threads=4))


def dec(p, s=None, d=None):
    cmd = ['ffmpeg', '-v', 'error'] + (['-ss', str(s), '-t', str(d)] if s is not None else []) + ['-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.float32).copy()


def embs(x, win=3.0, hop=1.5):
    out = []
    n, h = int(win * SR), int(hop * SR)
    thr = np.percentile([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, max(1, len(x) - n), h)] or [0], 90) * 10 ** (-20 / 20)
    for i in range(0, max(1, len(x) - n), h):
        seg = x[i:i + n]
        if np.sqrt(np.mean(seg ** 2)) < thr: continue
        s = ext.create_stream(); s.accept_waveform(SR, seg); s.input_finished()
        e = np.array(ext.compute(s)); out.append(e / (np.linalg.norm(e) + 1e-9))
    return np.stack(out) if out else np.zeros((0, 192))


if sys.argv[1] == '--matrix':
    # usage: --matrix label=clip.wav ...  -> mean-centred centroid cosine matrix (cohort = the clips given)
    labs, C = [], []
    for arg in sys.argv[2:]:
        lab, p = arg.split('=', 1)
        X = embs(dec(p)); c = X.mean(0); labs.append(lab); C.append(c / np.linalg.norm(c))
    C = np.stack(C); C = C - C.mean(0); C /= np.linalg.norm(C, axis=1, keepdims=True)
    M = C @ C.T
    print(json.dumps({'labels': labs, 'matrix': M.round(3).tolist()}))
    w = max(len(l) for l in labs)
    for i, l in enumerate(labs):
        print(l.ljust(w), ' '.join(f'{v:6.2f}' for v in M[i]))
    sys.exit()
if sys.argv[1] == '--pair':
    A, B = embs(dec(sys.argv[2])), embs(dec(sys.argv[3]))
    ca, cb = A.mean(0), B.mean(0)
    print(json.dumps({'a': sys.argv[2], 'b': sys.argv[3], 'centroid_cos': round(float(ca @ cb / np.linalg.norm(ca) / np.linalg.norm(cb)), 3)}))
    sys.exit()
R = embs(dec(sys.argv[1])); c = R.mean(0); c /= np.linalg.norm(c)
aud = sys.argv[2]
for i in range(3, len(sys.argv), 2):
    s, d = float(sys.argv[i]), float(sys.argv[i + 1])
    X = embs(dec(aud, s, d), 2.0, 1.0)
    sims = (X @ c).round(3).tolist() if len(X) else []
    print(json.dumps({'start': s, 'dur': d, 'median_sim': round(float(np.median(sims)), 3) if sims else None, 'sims': sims}))
