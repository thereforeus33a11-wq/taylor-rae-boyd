"""Embedding age probe: logistic regression on CAM++ speaker embeddings (identity means), young-adult vs older women.
Trained on labelled population voices only (VCTK 20-24 + GLOBE twenties vs GLOBE forties+); the user's "old" set is
held out and only scored. Usage: python -I emb_probe.py manifest.json emb.npz out.json"""
import sys, json, collections
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import LeaveOneOut

man = json.load(open(sys.argv[1])); z = np.load(sys.argv[2]); OUT = sys.argv[3]
E = {f: e for f, e in zip(z['files'], z['E'])}
by = collections.defaultdict(list); grp = {}; age = {}
for r in man:
    if r['file'] in E:
        by[r['id']].append(E[r['file']]); grp[r['id']] = r['group']; age[r['id']] = r.get('age')
ids = sorted(by)
X = {i: np.mean(by[i], axis=0) / np.linalg.norm(np.mean(by[i], axis=0)) for i in ids}
young = [i for i in ids if grp[i] in ('pos_vctk', 'pos_globe')]
older = [i for i in ids if grp[i] == 'old_globe']
tr = young + older
Xtr = np.array([X[i] for i in tr]); ytr = np.array([1] * len(young) + [0] * len(older))
w = np.where(ytr == 1, len(tr) / (2 * len(young)), len(tr) / (2 * len(older)))
res = {}
for C in (0.3, 1.0, 3.0):
    pred = np.zeros(len(tr))
    for a, b in LeaveOneOut().split(Xtr):
        m = LogisticRegression(C=C, max_iter=2000).fit(Xtr[a], ytr[a], sample_weight=w[a])
        pred[b] = m.predict_proba(Xtr[b])[:, 1]
    acc_y = np.mean(pred[ytr == 1] > 0.5); acc_o = np.mean(pred[ytr == 0] <= 0.5)
    res[C] = (acc_y, acc_o, pred)
    print(f'C={C}: LOO young correct {acc_y:.2f}, older correct {acc_o:.2f}, balanced {(acc_y + acc_o) / 2:.2f}')
C = max(res, key=lambda c: res[c][0] + res[c][1])
m = LogisticRegression(C=C, max_iter=2000).fit(Xtr, ytr, sample_weight=w)
out = {'C': C, 'loo_balanced_acc': round(float((res[C][0] + res[C][1]) / 2), 3), 'scores': {}}
for i, p in zip(tr, res[C][2]):
    out['scores'][i] = {'group': grp[i], 'p_young_loo': round(float(p), 3)}
for i in ids:
    if i not in tr:
        out['scores'][i] = {'group': grp[i], 'p_young': round(float(m.predict_proba(X[i][None])[0, 1]), 3)}
print('chosen C', C)
for g in ('neg_user', 'neg_src', 'mid_vctk', 'mid_globe', 'unheard'):
    xs = [(i, out['scores'][i]['p_young']) for i in ids if grp[i] == g]
    print(g, ' '.join(f'{i}:{p:.2f}' for i, p in xs))
json.dump(out, open(OUT, 'w'), indent=1)
