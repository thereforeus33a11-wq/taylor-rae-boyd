"""Cross-episode run-level clustering of female-pitch speech.
Usage: python xep_runs.py <out.json> <k> <ep1.npz> [<ep2.npz> ...]
Runs = contiguous female-pitch windows, split where adjacent-window similarity < 0.55; runs >= 4 s kept.
Run embedding = mean of window embeddings. Agglomerative (cosine, average) with k clusters; prints per-cluster minutes per episode."""
import sys, json, numpy as np, os
from sklearn.cluster import AgglomerativeClustering
out, K, eps = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
R, meta = [], []
for ep in eps:
    d = np.load(ep); E, t, f0 = d['E'], d['t'], d['f0']
    name = os.path.basename(ep)[:-4]
    cur = []
    def flush():
        if len(cur) >= 5:
            v = E[cur].mean(0); R.append(v / np.linalg.norm(v))
            meta.append({'ep': name, 'start': float(t[cur[0]]), 'end': float(t[cur[-1]] + 1.5), 'n': len(cur)})
    for i in range(len(t)):
        ok = f0[i] >= 165
        if ok and cur and (t[i] - t[cur[-1]] <= 0.76) and float(E[i] @ E[cur[-1]]) >= 0.55:
            cur.append(i)
        else:
            flush(); cur = [i] if ok else []
    flush()
R = np.stack(R)
lab = AgglomerativeClustering(n_clusters=K, metric='cosine', linkage='average').fit_predict(R)
res = {'clusters': {}}
for c in range(K):
    idx = np.where(lab == c)[0]
    cen = R[idx].mean(0); cen /= np.linalg.norm(cen)
    per = {}
    for i in idx:
        per.setdefault(meta[i]['ep'], 0); per[meta[i]['ep']] += (meta[i]['end'] - meta[i]['start']) / 60
    res['clusters'][str(c)] = {'runs': [dict(meta[i], sim=round(float(R[i] @ cen), 3)) for i in idx],
                               'minutes_per_ep': {k: round(v, 2) for k, v in per.items()}}
    print(c, len(idx), {k[:14]: round(v, 1) for k, v in per.items()})
json.dump(res, open(out, 'w'), indent=1)
