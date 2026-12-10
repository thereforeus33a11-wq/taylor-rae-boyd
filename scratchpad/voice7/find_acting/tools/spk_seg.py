"""Rough speaker segmentation of a long recording (CPU): 1.5 s windows -> CAM++ embeddings + F0 -> clusters.
Usage: python spk_seg.py <audio> <out.json> [n_clusters (0 = auto)]
Prints each cluster's share, median F0 (Hz) and minutes; saves contiguous runs per cluster."""
import sys, json, subprocess, numpy as np, sherpa_onnx, parselmouth
from sklearn.cluster import AgglomerativeClustering
from sklearn.metrics import silhouette_score

AUD, OUT = sys.argv[1], sys.argv[2]
K = int(sys.argv[3]) if len(sys.argv) > 3 else 0
SR, WIN, HOP = 16000, 1.5, 0.75
MODEL = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/find_acting/models/wespeaker_en_voxceleb_CAM++.onnx'

raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', AUD, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                     capture_output=True, check=True).stdout
x = np.frombuffer(raw, dtype=np.float32).copy()
cfg = sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=MODEL, num_threads=4)
ext = sherpa_onnx.SpeakerEmbeddingExtractor(cfg)
n, h = int(WIN * SR), int(HOP * SR)
rms_all = np.array([np.sqrt(np.mean(x[i:i + n] ** 2) + 1e-12) for i in range(0, len(x) - n, h)])
thr = np.percentile(rms_all, 95) * 10 ** (-28 / 20)
embs, meta = [], []
for j, i in enumerate(range(0, len(x) - n, h)):
    if rms_all[j] < thr: continue
    seg = x[i:i + n]
    snd = parselmouth.Sound(seg.astype(np.float64), SR)
    f0 = snd.to_pitch(pitch_floor=70, pitch_ceiling=500).selected_array['frequency']
    v = f0[f0 > 0]
    if len(v) < 0.3 * len(f0): continue
    s = ext.create_stream(); s.accept_waveform(SR, seg); s.input_finished()
    e = np.array(ext.compute(s)); e /= np.linalg.norm(e) + 1e-9
    embs.append(e); meta.append((i / SR, float(np.median(v))))
E = np.stack(embs)
np.savez(OUT.replace('.json', '.npz'), E=E, t=np.array([m[0] for m in meta]), f0=np.array([m[1] for m in meta]))
best = None
for k in ([K] if K else range(2, 7)):
    lab = AgglomerativeClustering(n_clusters=k, metric='cosine', linkage='average').fit_predict(E)
    sc = silhouette_score(E, lab, metric='cosine')
    if best is None or sc > best[0]: best = (sc, k, lab)
sc, k, lab = best
res = {'audio': AUD, 'k': int(k), 'silhouette': round(float(sc), 3), 'clusters': {}}
for c in range(k):
    idx = np.where(lab == c)[0]
    t = [meta[i][0] for i in idx]
    runs, cur = [], None
    for i in idx:
        st = meta[i][0]
        if cur and st - cur[1] <= HOP + 1e-6: cur[1] = st + HOP
        else:
            if cur: runs.append(cur)
            cur = [st, st + HOP]
    if cur: runs.append(cur)
    runs = [[round(a, 2), round(b + WIN - HOP, 2)] for a, b in runs]
    res['clusters'][str(c)] = {'windows': int(len(idx)), 'share': round(len(idx) / len(lab), 3),
                               'f0_median': round(float(np.median([meta[i][1] for i in idx])), 1),
                               'minutes': round(len(idx) * HOP / 60, 2),
                               'runs_ge3s': [r for r in runs if r[1] - r[0] >= 3.0]}
    cc = res['clusters'][str(c)]
    print(f"cluster {c}: share {cc['share']}, F0 {cc['f0_median']} Hz, {cc['minutes']} min, runs>=3s {len(cc['runs_ge3s'])}, "
          f"longest {max([r[1]-r[0] for r in runs] or [0]):.1f}s")
print('k', k, 'silhouette', round(float(sc), 3))
json.dump(res, open(OUT, 'w'), indent=1)
