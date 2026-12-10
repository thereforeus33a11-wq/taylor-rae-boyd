"""Fit the youth meter on the calibration set and report its accuracy.

Components are 0-10 points per measure, linear between an "old" anchor (median of older women + the user's "old" set)
and a "young" anchor (median of labelled 20-24 / twenties women). Weights = non-negative logistic-regression
coefficients on the points (young vs old), normalised to sum 1, so the score is a weighted mean of points (0-10).
Accuracy: leave-one-identity-out (anchors, weights and threshold refit without the held-out speaker).

Usage: python -I calibrate.py manifest.json feats.jsonl dnn.jsonl out.json"""
import sys, json, collections, os
import numpy as np
from sklearn.linear_model import LogisticRegression

man = json.load(open(sys.argv[1]))
F = {}
for l in open(sys.argv[2]):
    d = json.loads(l)
    if 'error' not in d:
        F[d['file']] = d
for l in open(sys.argv[3]):
    d = json.loads(l)
    if 'error' not in d and d['file'] in F:
        F[d['file']].update(d)
OUT = sys.argv[4]

SETS = {
    'dnn': {'dnn_age': 'dnn_age_years', 'clear': 'hnr_db_central', 'light': 'h1h2_db_central', 'pitch_floor': 'f0_p20'},
    'acoustic': {'clear': 'hnr_db_central', 'light': 'h1h2_db_central', 'pitch_floor': 'f0_p20', 'smooth': 'shimmer_apq3_central'},
}
NEG_W = 4.0  # the user's own verdict counts more than one population speaker
# Fixed anchors for the age model: 0 points at an estimate of 40 years (the user's "old" voices measure 39-52),
# 10 points at 24 years (labelled 20-24-year-olds measure about 20-25).
FIXED = {'dnn_age': {'old': 40.0, 'young': 24.0}}
ONLY_DNN_IDS = len(sys.argv) > 5 and sys.argv[5] == 'dnn_only'


def grp(r):
    g = r['group']
    return {'pos_vctk': 'Y', 'pos_globe': 'Y', 'mid_vctk': 'M', 'mid_globe': 'M', 'old_globe': 'O', 'neg_user': 'N',
            'neg_src': 'N'}.get(g, 'U')


rows = [dict(r, G=grp(r)) for r in man if r['file'] in F and (not ONLY_DNN_IDS or 'dnn_age_years' in F[r['file']])]
ids = sorted({r['id'] for r in rows})
G = {r['id']: r['G'] for r in rows}
# Label cleanup: population speakers whom the age model hears as male (median p_female < 0.5) are probably mislabelled
# in GLOBE; they are dropped from calibration (the meter is for women's voices). The user's own set is always kept.
_pf = {i: np.median([F[r['file']].get('dnn_p_female', 1.0) for r in rows if r['id'] == i]) for i in ids}
DROPPED = sorted(i for i in ids if G[i] in ('Y', 'M', 'O') and _pf[i] < 0.5)
print('dropped as probably male (p_female < 0.5):', DROPPED)
ids = [i for i in ids if i not in DROPPED]
rows = [r for r in rows if r['id'] in ids]


def idmed(i, m):
    v = [F[r['file']].get(m) for r in rows if r['id'] == i]
    v = [x for x in v if isinstance(x, (int, float)) and np.isfinite(x)]
    return float(np.median(v)) if v else np.nan


IDM = {i: {m: idmed(i, m) for s in SETS.values() for m in s.values()} for i in ids}


def anchors(train_ids, comps):
    A = {}
    for c, m in comps.items():
        y = [IDM[i][m] for i in train_ids if G[i] == 'Y']
        o = [IDM[i][m] for i in train_ids if G[i] in ('O', 'N')]
        A[c] = {'measure': m, 'young': float(np.nanmedian(y)), 'old': float(np.nanmedian(o))}
        if c in FIXED:
            A[c].update(FIXED[c])
    return A


def points(vals, A):
    P = []
    for c, a in A.items():
        v = vals.get(a['measure'])
        if v is None or not np.isfinite(v):
            P.append(np.nan)
        else:
            P.append(float(np.clip(10 * (v - a['old']) / (a['young'] - a['old']), 0, 10)))
    return np.array(P)


def fit(train_ids, comps):
    A = anchors(train_ids, comps)
    tr = [i for i in train_ids if G[i] in ('Y', 'O', 'N')]
    X = np.array([points(IDM[i], A) for i in tr])
    X = np.where(np.isfinite(X), X, 5.0)
    y = np.array([1 if G[i] == 'Y' else 0 for i in tr])
    w = np.array([NEG_W if G[i] == 'N' else 1.0 for i in tr])
    w = w * np.where(y == 1, 0.5 / w[y == 1].sum(), 0.5 / w[y == 0].sum()) * len(tr)
    keep = list(range(X.shape[1]))
    for _ in range(X.shape[1]):
        lr = LogisticRegression(C=1.0, max_iter=5000).fit(X[:, keep], y, sample_weight=w)
        co = lr.coef_[0]
        if (co > 0).all():
            break
        keep = [k for k, c in zip(keep, co) if c > 0]
    names = list(A)
    W = {names[k]: float(c) for k, c in zip(keep, lr.coef_[0])}
    s = sum(W.values())
    Wn = {k: v / s for k, v in W.items()}
    thr = float(-lr.intercept_[0] / s)  # weighted-mean score where p(young) = 0.5
    return A, Wn, thr


def score(vals, A, W):
    P = dict(zip(A, points(vals, A)))
    num = sum(W[k] * P[k] for k in W if np.isfinite(P[k]))
    den = sum(W[k] for k in W if np.isfinite(P[k]))
    return num / den if den else np.nan


res = {}
for setname, comps in SETS.items():
    A, W, thr = fit(ids, comps)
    # leave-one-identity-out
    loo = {}
    for i in ids:
        if G[i] == 'U':
            continue
        Ai, Wi, ti = fit([j for j in ids if j != i], comps)
        loo[i] = (score(IDM[i], Ai, Wi), ti)
    full = {i: score(IDM[i], A, W) for i in ids}
    # file-level scores with the full fit
    files = {r['file']: (r['id'], G[r['id']], score(F[r['file']], A, W)) for r in rows}
    res[setname] = {'anchors': A, 'weights': W, 'thr_p50': thr, 'loo': loo, 'full': full, 'files': files, 'dropped': DROPPED, 'groups': G}
    print(f'=== {setname}: weights', {k: round(v, 3) for k, v in W.items()}, 'p50 threshold', round(thr, 2))
    for c, a in A.items():
        print(f"   {c:12s} {a['measure']:22s} old {a['old']:8.2f} -> young {a['young']:8.2f}")
    for g in 'YMONU':
        v = np.array([full[i] for i in ids if G[i] == g])
        print(f'   {g}: n={len(v):3d} score p10 {np.nanpercentile(v, 10):5.2f} med {np.nanmedian(v):5.2f} p90 {np.nanpercentile(v, 90):5.2f}')
    print('   N ids:', {i: round(full[i], 2) for i in ids if G[i] == 'N'})
    print('   N ids LOO:', {i: round(loo[i][0], 2) for i in ids if G[i] == 'N'})
    yl = np.array([loo[i][0] for i in loo if G[i] == 'Y']); ol = np.array([loo[i][0] for i in loo if G[i] in ('O', 'N')])
    tl_y = np.array([loo[i][1] for i in loo if G[i] == 'Y']); tl_o = np.array([loo[i][1] for i in loo if G[i] in ('O', 'N')])
    print(f'   LOO accuracy at p50 threshold: young {np.mean(yl >= tl_y):.3f}  old {np.mean(ol < tl_o):.3f}')
    ml = np.array([loo[i][0] for i in loo if G[i] == 'M'])
    nl = np.array([loo[i][0] for i in loo if G[i] == 'N'])
    print('   LOO share of identities scoring >= T:   T   Y(20s)  M(30s)  O(40+)  N(user old)')
    for T in np.arange(3.0, 8.01, 0.5):
        print(f'                                        {T:4.1f}  {np.mean(yl >= T):5.2f}  {np.mean(ml >= T):5.2f}  '
              f'{np.mean(np.array([loo[i][0] for i in loo if G[i] == "O"]) >= T):5.2f}  {np.mean(nl >= T):5.2f}')
    nf = sorted((os.path.basename(f)[:40], round(t[2], 2)) for f, t in files.items() if t[1] == 'N')
    print('   N files (full fit):', nf)
    res[setname]['loo_y'] = yl.tolist(); res[setname]['loo_old'] = ol.tolist(); res[setname]['loo_mid'] = ml.tolist()
json.dump({k: {kk: (vv if kk != 'files' else {f: list(t) for f, t in vv.items()}) for kk, vv in v.items()} for k, v in res.items()},
          open(OUT, 'w'), indent=1, default=float)
