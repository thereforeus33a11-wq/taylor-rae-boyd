"""One-speaker check. Usage: python spk_check.py <sample.wav> <model.onnx> <episode_tn.npz> <guest.json> <host_ref_tn.npz>"""
import sys, json, subprocess, numpy as np, sherpa_onnx
from sklearn.cluster import AgglomerativeClustering
from sklearn.metrics import silhouette_score
wav, model, eptn, gj, hostn = sys.argv[1:6]
SR = 16000
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', wav, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                 capture_output=True, check=True).stdout, dtype=np.float32).copy()
ext = sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=model, num_threads=4))
def emb(seg):
    s = ext.create_stream(); s.accept_waveform(SR, seg); s.input_finished()
    e = np.array(ext.compute(s)); return e / (np.linalg.norm(e) + 1e-9)
W, H = 3.0, 1.0
E, T = [], []
st = 0.0
while st + W <= len(x) / SR:
    E.append(emb(x[int(st*SR):int((st+W)*SR)])); T.append(st); st += H
E = np.stack(E)
whole = emb(x)
h = np.load(hostn)['E']; ref = h.mean(0); ref /= np.linalg.norm(ref)
print('sample windows', len(T))
print('sim to whole-sample emb: min %.3f median %.3f' % ((E @ whole).min(), np.median(E @ whole)))
S = E @ E.T; iu = np.triu_indices(len(T), 1)
print('pairwise: min %.3f p5 %.3f median %.3f' % (S[iu].min(), np.percentile(S[iu], 5), np.median(S[iu])))
print('sim to host(Caroline) ref: max %.3f median %.3f; whole %.3f' % ((E @ ref).max(), np.median(E @ ref), whole @ ref))
low = [(T[i], round(float((E @ whole)[i]), 3)) for i in np.argsort(E @ whole)[:6]]
print('lowest windows (start s, sim):', low)
lab = AgglomerativeClustering(n_clusters=2, metric='cosine', linkage='average').fit_predict(E)
c = [E[lab == k].mean(0) for k in (0, 1)]; c = [v / np.linalg.norm(v) for v in c]
print('sample k=2: sizes', [int((lab == k).sum()) for k in (0, 1)], 'centroid sim %.3f' % (c[0] @ c[1]),
      'silhouette %.3f' % silhouette_score(E, lab, metric='cosine'))
# whole-episode guest windows
a = np.load(eptn); EE, tt = a['E'], a['t']
runs = json.load(open(gj))['clusters']['0']['runs_ge3s']
m = np.array([any(r0 <= t0 and t0 + 3.0 <= r1 + 1e-6 for r0, r1 in runs) for t0 in tt])
G = EE[m]; gt = tt[m]
print('episode guest windows', len(G))
gc = G.mean(0); gc /= np.linalg.norm(gc)
print('sample whole vs guest centroid %.3f; vs host ref %.3f' % (whole @ gc, whole @ ref))
for k in (2, 3):
    lab = AgglomerativeClustering(n_clusters=k, metric='cosine', linkage='average').fit_predict(G)
    cs = [G[lab == j].mean(0) for j in range(k)]; cs = [v / np.linalg.norm(v) for v in cs]
    sims = [[round(float(cs[i] @ cs[j]), 3) for j in range(k)] for i in range(k)]
    print('guest k=%d sizes' % k, [int((lab == j).sum()) for j in range(k)], 'silhouette %.3f' % silhouette_score(G, lab, metric='cosine'),
          'centroid sims', sims, 'minutes of first window per cluster', [round(float(gt[lab == j].min())/60, 1) for j in range(k)])
