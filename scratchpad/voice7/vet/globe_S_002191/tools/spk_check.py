"""One-speaker check for a GLOBE id with two sherpa-onnx speaker models.
Usage: python -I spk_check.py <out.json> <subject_dir> <impostor_dir> [<impostor_dir> ...] -- <model.onnx> [<model.onnx> ...]
Each dir holds FLAC clips. Prints and writes per-model statistics."""
import sys, os, json, subprocess, numpy as np, sherpa_onnx

args = sys.argv[1:]
out = args[0]
k = args.index('--')
dirs, models = args[1:k], args[k + 1:]
SR = 16000


def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


audio = {}
for d in dirs:
    fs = sorted(f for f in os.listdir(d) if f.endswith('.flac'))
    audio[d] = [(f, load(os.path.join(d, f))) for f in fs]

res = {'subject': dirs[0], 'n_subject': len(audio[dirs[0]]), 'models': {}}
for m in models:
    ext = sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=m, num_threads=6))
    E = {}
    for d, items in audio.items():
        L = []
        for f, x in items:
            s = ext.create_stream(); s.accept_waveform(SR, x); s.input_finished()
            e = np.array(ext.compute(s)); L.append(e / (np.linalg.norm(e) + 1e-9))
        E[d] = np.stack(L)
    S = E[dirs[0]]
    n = len(S)
    tot = S.sum(0)
    loo = np.array([float(S[i] @ ((tot - S[i]) / np.linalg.norm(tot - S[i]))) for i in range(n)])
    cen = tot / np.linalg.norm(tot)
    imp = np.concatenate([E[d] @ cen for d in dirs[1:]])
    # per impostor speaker: own leave-one-out (same-speaker baseline) and cross to subject centroid
    per = {}
    for d in dirs[1:]:
        X = E[d]; t = X.sum(0)
        own = np.array([float(X[i] @ ((t - X[i]) / np.linalg.norm(t - X[i]))) for i in range(len(X))])
        per[os.path.basename(d.rstrip('/'))] = {'own_loo_median': round(float(np.median(own)), 3),
                                                 'own_loo_p5': round(float(np.percentile(own, 5)), 3),
                                                 'to_subject_median': round(float(np.median(X @ cen)), 3),
                                                 'to_subject_max': round(float(np.max(X @ cen)), 3)}
    # two-cluster test on the subject (spherical k-means, 20 restarts)
    rng = np.random.default_rng(0); best = None
    for r in range(20):
        C = S[rng.choice(n, 2, replace=False)]
        for it in range(50):
            lab = np.argmax(S @ C.T, 1)
            C = np.stack([S[lab == j].sum(0) if np.any(lab == j) else C[j] for j in range(2)])
            C = C / np.linalg.norm(C, axis=1, keepdims=True)
        sc = float(np.sum(np.max(S @ C.T, 1)))
        if best is None or sc > best[0]: best = (sc, lab.copy(), C.copy())
    _, lab, C = best
    thr = float(np.percentile(imp, 99))
    res['models'][os.path.basename(m)] = {
        'subject_loo_median': round(float(np.median(loo)), 3),
        'subject_loo_p5': round(float(np.percentile(loo, 5)), 3),
        'subject_loo_min': round(float(loo.min()), 3),
        'impostor_to_subject_median': round(float(np.median(imp)), 3),
        'impostor_to_subject_p99': round(thr, 3),
        'impostor_to_subject_max': round(float(imp.max()), 3),
        'subject_clips_below_impostor_p99': int(np.sum(loo < thr)),
        'lowest_subject_clips': [[audio[dirs[0]][i][0], round(float(loo[i]), 3)] for i in np.argsort(loo)[:5]],
        'kmeans2_sizes': [int(np.sum(lab == 0)), int(np.sum(lab == 1))],
        'kmeans2_centroid_cos': round(float(C[0] @ C[1]), 3),
        'impostor_speakers': per,
    }
    print(os.path.basename(m), json.dumps(res['models'][os.path.basename(m)], indent=1), flush=True)
json.dump(res, open(out, 'w'), indent=1)
