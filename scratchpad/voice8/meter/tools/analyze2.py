"""Feature screen on the calibration set, with the DNN age estimate. Identity-level and file-level AUCs.
Usage: python -I analyze2.py manifest.json feats.jsonl dnn.jsonl"""
import sys, json, collections, os
import numpy as np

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

FEATS = ['dnn_age_years', 'dnn_p_child', 'dnn_p_female', 'f0_p10', 'f0_p20', 'f0_median', 'f0_mean', 'hnr_db', 'hnr_db_central',
         'h1h2_db', 'h1h2_db_central', 'h1a3_db', 'shimmer_apq3', 'shimmer_apq3_central', 'jitter_local_central', 'cpps_db',
         'alpha_ratio_db', 'hammarberg_db', 'centroid_hz', 'creak_frac', 'f0_range_st', 'artic_rate_syl_s', 'F1_median', 'vtl_cm']


def grp_of(r):
    g = r['group']
    if g in ('pos_vctk', 'pos_globe'): return 'Y'
    if g in ('mid_vctk', 'mid_globe'): return 'M'
    if g == 'old_globe': return 'O'
    if g in ('neg_user', 'neg_src'): return 'N'
    return 'U'


by = collections.defaultdict(list)
for r in man:
    if r['file'] in F:
        by[r['id']].append(r)
ID = {}
for i, rs in by.items():
    d = {'g': grp_of(rs[0]), 'age': rs[0].get('age')}
    for f in FEATS:
        v = [F[r['file']].get(f) for r in rs]
        v = [x for x in v if isinstance(x, (int, float)) and np.isfinite(x)]
        d[f] = float(np.median(v)) if v else np.nan
    ID[i] = d


def auc(a, b):
    a = np.asarray([x for x in a if np.isfinite(x)]); b = np.asarray([x for x in b if np.isfinite(x)])
    if not len(a) or not len(b): return np.nan
    return float(np.mean((a[:, None] > b[None, :]) + 0.5 * (a[:, None] == b[None, :])))


DROP = [i for i, d in ID.items() if d['g'] in ('Y', 'M', 'O') and d['dnn_p_female'] < 0.5]
print('dropped (age model hears male):', DROPPED := sorted(DROP))
for i in DROP:
    ID.pop(i)
G = collections.defaultdict(list)
for i, d in ID.items():
    G[d['g']].append(d)
G['Yv'] = [d for i, d in ID.items() if d['g'] == 'Y' and i.startswith('vctk')]
G['Yg'] = [d for i, d in ID.items() if d['g'] == 'Y' and i.startswith('globe')]
for k in ('Yv', 'Yg', 'Y', 'M', 'O'):
    v = [d['dnn_age_years'] for d in G[k]]
    print(f'dnn_age {k}: n={len(v)} median {np.median(v):.1f} p10 {np.percentile(v, 10):.1f} p90 {np.percentile(v, 90):.1f}')
print({k: len(v) for k, v in G.items()})
print(f"{'feature':22s} {'Y p10/med/p90':>24s} {'M med':>7s} {'O med':>7s} | AUC Y>O  Y>N  Y>M | N values (A B C srcG srcH srcC)")
for f in FEATS:
    y = np.array([d[f] for d in G['Y']])
    s = f"{f:22s} {np.nanpercentile(y, 10):7.2f} {np.nanmedian(y):7.2f} {np.nanpercentile(y, 90):7.2f} "
    s += f"{np.nanmedian([d[f] for d in G['M']]):7.2f} {np.nanmedian([d[f] for d in G['O']]):7.2f} | "
    s += f"{auc(y, [d[f] for d in G['O']]):5.2f} {auc(y, [d[f] for d in G['N']]):5.2f} {auc(y, [d[f] for d in G['M']]):5.2f} | "
    s += ' '.join(f"{ID[i][f]:.2f}" for i in ('r7_A', 'r7_B', 'r7_C', 'src_globe_S_002191', 'src_lv_hester', 'src_lv_castille') if i in ID)
    print(s)
# DNN age vs labelled age
ages = [(d['age'], d['dnn_age_years']) for d in ID.values() if d['age'] and np.isfinite(d['dnn_age_years'])]
if ages:
    a = np.array(ages)
    print('corr(label age, dnn age) =', round(float(np.corrcoef(a[:, 0], a[:, 1])[0, 1]), 3), 'n =', len(a))
    for lab in sorted(set(a[:, 0])):
        v = a[a[:, 0] == lab, 1]
        print(f'  label {lab:4.0f}: n={len(v):3d} dnn median {np.median(v):5.1f} p10 {np.percentile(v, 10):5.1f} p90 {np.percentile(v, 90):5.1f}')
print('unheard:', ' '.join(f"{i}:{d['dnn_age_years']:.0f}" for i, d in sorted(ID.items()) if d['g'] == 'U'))
print('low p_female ids:', [(i, round(d['dnn_p_female'], 2)) for i, d in ID.items() if d['dnn_p_female'] < 0.5])
print('p_child > 0.1 ids:', [(i, round(d['dnn_p_child'], 2)) for i, d in ID.items() if d['dnn_p_child'] > 0.1])
