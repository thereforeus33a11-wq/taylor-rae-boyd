"""Pick the guest (non-host) speaker from TitaNet 3 s windows. Usage: python guest_runs.py <ep_tn.npz> <host_ref_tn.npz> <out.json>
Host ref = mean of host windows (male-guest episode). Guest windows: sim to host < 0.25 and sim to guest centroid >= 0.5."""
import sys, json, numpy as np
from sklearn.cluster import AgglomerativeClustering
a = np.load(sys.argv[1]); h = np.load(sys.argv[2])
ref = h['E'].mean(0); ref /= np.linalg.norm(ref)
E, t = a['E'], a['t']
lab = AgglomerativeClustering(n_clusters=2, metric='cosine', linkage='complete').fit_predict(E)
hs = [float((E[lab == c] @ ref).mean()) for c in (0, 1)]
g = int(np.argmin(hs))
cen = E[lab == g].mean(0); cen /= np.linalg.norm(cen)
keep = (E @ ref < 0.25) & (E @ cen >= 0.5)
print('clusters', [(int((lab == c).sum()), round(hs[c], 3)) for c in (0, 1)], 'guest', g, 'kept', int(keep.sum()))
runs, cur = [], None
for i in np.where(keep)[0]:
    if cur and t[i] - cur[1] <= 1.51: cur[1] = t[i]
    else:
        if cur: runs.append(cur)
        cur = [float(t[i]), float(t[i])]
if cur: runs.append(cur)
runs = [[a_, b_ + 3.0] for a_, b_ in runs]
tot = sum(b_ - a_ for a_, b_ in runs) / 60
print('guest runs', len(runs), 'minutes', round(tot, 2), 'longest', sorted(runs, key=lambda r: r[0] - r[1])[:5])
json.dump({'host_sims': hs, 'guest_cluster': g, 'minutes': round(tot, 2), 'clusters': {'0': {'runs_ge3s': runs}}}, open(sys.argv[3], 'w'), indent=1)
