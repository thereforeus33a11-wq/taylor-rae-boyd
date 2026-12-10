"""Speaker-consistency and duplicate-person check with CAM++ (wespeaker voxceleb, Apache-2.0, sherpa-onnx).
Measurement only. Window embeddings (2 s, 1 s hop, loud windows) for every file; embeddings are centred on the
global mean of all windows (removes the large shared component that makes raw cosines all ~0.95), then:
  - per clip: each window's cosine to its own clip centroid vs. its best cosine to any OTHER clip centroid
    (a window closer to another speaker than to its own clip, or with a low own-cosine, hints at a second voice);
  - across clips: centred centroid cosine matrix (high values = possibly the same person).
Usage: python -I spk_check.py files.json out.json [extra.json: list of {"id","wav"} same-speaker reference clips]"""
import sys, json, subprocess
import numpy as np
import sherpa_onnx

MODEL = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/find_acting/models/wespeaker_en_voxceleb_CAM++.onnx'
SR = 16000


def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def wins(ext, x):
    n = 2 * SR; h = SR
    st = list(range(0, max(1, len(x) - n + 1), h))
    r = np.array([np.sqrt(np.mean(x[i:i + n] ** 2) + 1e-12) for i in st])
    keep = [i for i, v in zip(st, r) if 20 * np.log10(v) > 20 * np.log10(r.max()) - 15]
    E = []
    for i in keep:
        s = ext.create_stream(); s.accept_waveform(SR, x[i:i + n]); s.input_finished()
        E.append(np.array(ext.compute(s)))
    return np.array(keep) / SR, np.array(E)


def nrm(a):
    return a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-9)


if __name__ == '__main__':
    rows = json.load(open(sys.argv[1])); OUT = sys.argv[2]
    ext = sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=MODEL, num_threads=2))
    T, W = {}, {}
    for r in rows:
        T[r['id']], W[r['id']] = wins(ext, load(r['wav']))
        print('emb', r['id'], len(T[r['id']]), flush=True)
    ids = list(W)
    mu = np.concatenate([W[i] for i in ids]).mean(0)
    # centre raw embeddings on the global mean, then L2-normalise
    Wc = {i: nrm(W[i] - mu[None, :]) for i in ids}
    Cn = {i: nrm(Wc[i].mean(0)) for i in ids}
    M = np.array([Cn[i] for i in ids])
    per = {}
    for k, i in enumerate(ids):
        own = Wc[i] @ Cn[i]
        oth = Wc[i] @ np.delete(M, k, axis=0).T
        best_other = oth.max(1)
        bad = np.where((own < best_other) | (own < 0.25))[0]
        per[i] = {'n_win': int(len(own)), 'own_cos_med': round(float(np.median(own)), 3),
                  'own_cos_min': round(float(own.min()), 3), 'own_cos_p10': round(float(np.percentile(own, 10)), 3),
                  'best_other_cos_med': round(float(np.median(best_other)), 3),
                  'n_suspect_windows': int(len(bad)), 'suspect_window_starts_s': [round(float(T[i][j]), 1) for j in bad],
                  'suspect_frac': round(float(len(bad) / max(1, len(own))), 3)}
    C = M @ M.T
    pairs = sorted(((float(C[a, b]), ids[a], ids[b]) for a in range(len(ids)) for b in range(a + 1, len(ids))), reverse=True)
    # within-dataset different-speaker baseline: VCTK/AMI/GLOBE pairs that are known different people
    def ds(i): return i.split('_')[0]
    known_diff = [s for s, a, b in pairs if ds(a) == ds(b) and ds(a) in ('vctk', 'ami', 'globe')]
    base = {'known_different_pairs_n': len(known_diff), 'p50': round(float(np.median(known_diff)), 3),
            'p95': round(float(np.percentile(known_diff, 95)), 3), 'max': round(float(max(known_diff)), 3)}
    json.dump({'per_file': per, 'baseline_known_different_speaker_pairs': base,
               'cross_top30': [[round(s, 3), a, b] for s, a, b in pairs[:30]],
               'ids': ids, 'centroid_cos_matrix': np.round(C, 3).tolist()}, open(OUT, 'w'), indent=1)
    print('baseline', base)
    for p in pairs[:20]: print(round(p[0], 3), p[1], p[2])
