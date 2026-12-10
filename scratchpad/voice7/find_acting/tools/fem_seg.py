"""Second pass on spk_seg.py output: keep windows with median F0 >= FMIN, cluster their embeddings (k=1..3).
Usage: python fem_seg.py <seg.npz> <out.json> [FMIN=165]"""
import sys, json, numpy as np
from sklearn.cluster import AgglomerativeClustering
from sklearn.metrics import silhouette_score
d = np.load(sys.argv[1]); E, t, f0 = d['E'], d['t'], d['f0']
FMIN = float(sys.argv[3]) if len(sys.argv) > 3 else 165
m = f0 >= FMIN
Ef, tf, ff = E[m], t[m], f0[m]
print('female-pitch windows', int(m.sum()), 'of', len(f0), f'({m.sum()*0.75/60:.1f} min)')
best = (0.08, 1, np.zeros(len(Ef), int))
for k in (2, 3):
    if len(Ef) < 10: break
    lab = AgglomerativeClustering(n_clusters=k, metric='cosine', linkage='ward' if False else 'complete').fit_predict(Ef)
    sc = silhouette_score(Ef, lab, metric='cosine')
    print('k', k, 'silhouette', round(sc, 3), [int((lab == c).sum()) for c in range(k)])
    if sc > best[0]: best = (sc, k, lab)
sc, k, lab = best
res = {'k': k, 'clusters': {}}
for c in range(k):
    idx = np.where(lab == c)[0]
    runs, cur = [], None
    for i in idx:
        st = tf[i]
        if cur and st - cur[1] <= 0.75 + 1e-6: cur[1] = st + 0.75
        else:
            if cur: runs.append(cur)
            cur = [st, st + 0.75]
    if cur: runs.append(cur)
    runs = [[round(float(a), 2), round(float(b) + 0.75, 2)] for a, b in runs]
    # centroid similarity of each window to its own cluster
    cen = Ef[idx].mean(0); cen /= np.linalg.norm(cen)
    sim = Ef[idx] @ cen
    res['clusters'][str(c)] = {'windows': int(len(idx)), 'minutes': round(len(idx) * 0.75 / 60, 2), 'f0_median': round(float(np.median(ff[idx])), 1),
                               'sim_to_centroid_median': round(float(np.median(sim)), 3), 'runs_ge3s': [r for r in runs if r[1] - r[0] >= 3.0]}
    cc = res['clusters'][str(c)]
    print(f"F-cluster {c}: {cc['minutes']} min, F0 {cc['f0_median']}, sim {cc['sim_to_centroid_median']}, runs>=3s {len(cc['runs_ge3s'])}, top runs {sorted(cc['runs_ge3s'], key=lambda r: r[0]-r[1])[:4]}")
json.dump(res, open(sys.argv[2], 'w'), indent=1)
