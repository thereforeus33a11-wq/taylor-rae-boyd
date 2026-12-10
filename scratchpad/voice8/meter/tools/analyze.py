"""Which features separate young-adult women from the user's "old" set and from older women? Identity-level table.
Usage: python -I analyze.py manifest.json feats.jsonl"""
import sys, json, collections
import numpy as np

man = json.load(open(sys.argv[1]))
feats = {}
for l in open(sys.argv[2]):
    d = json.loads(l)
    if 'error' not in d:
        feats[d['file']] = d
FEATS = ['f0_mean', 'f0_median', 'f0_p05', 'f0_p95', 'f0_range_st', 'f0_sd_st', 'f0_slope_st_s', 'creak_frac', 'creak_end_frac',
         'jitter_local', 'jitter_rap', 'shimmer_local', 'shimmer_apq3', 'hnr_db', 'cpps_db', 'F1_median', 'F2_median', 'F3_median',
         'F4_median', 'formant_spacing_hz', 'vtl_cm', 'h1h2_db', 'centroid_hz', 'alpha_ratio_db', 'hammarberg_db', 'ltas_slope_db_oct',
         'hf_ratio_db', 'artic_rate_syl_s']


def ident_table(rows):
    by = collections.defaultdict(list)
    for r in rows:
        if r['file'] in feats:
            by[r['id']].append(r)
    out = {}
    for i, rs in by.items():
        out[i] = {'group': rs[0]['group'], 'age': rs[0].get('age'), 'n': len(rs)}
        for f in FEATS:
            v = [feats[r['file']].get(f) for r in rs]
            v = [x for x in v if isinstance(x, (int, float)) and np.isfinite(x)]
            out[i][f] = float(np.median(v)) if v else np.nan
    return out


def auc(a, b):
    a = np.asarray([x for x in a if np.isfinite(x)]); b = np.asarray([x for x in b if np.isfinite(x)])
    if len(a) == 0 or len(b) == 0: return np.nan
    return float(np.mean([(x > y) + 0.5 * (x == y) for x in a for y in b]))


if __name__ == '__main__':
    T = ident_table(man)
    G = collections.defaultdict(list)
    for i, d in T.items():
        g = d['group']
        if g in ('pos_vctk', 'pos_globe'): G['Y'].append(d)
        if g == 'pos_vctk': G['Yv'].append(d)
        if g == 'pos_globe': G['Yg'].append(d)
        if g in ('mid_vctk', 'mid_globe'): G['M'].append(d)
        if g == 'old_globe' and (d['age'] or 0) >= 50: G['O50'].append(d)
        if g == 'old_globe' and (d['age'] or 0) == 45: G['O40'].append(d)
        if g in ('neg_user', 'neg_src'): G['N'].append(d)
        if g == 'neg_user': G['Nu'].append(d)
    print('identities:', {k: len(v) for k, v in G.items()})
    print(f"{'feature':20s} {'Yv':>8s} {'Yg':>8s} {'M':>8s} {'O40':>8s} {'O50':>8s} {'N':>8s} | AUC(Y>O50) AUC(Y>N) AUC(Yv>N)   neg values")
    for f in FEATS:
        med = {k: np.nanmedian([d[f] for d in G[k]]) if G[k] else np.nan for k in ('Yv', 'Yg', 'M', 'O40', 'O50', 'N')}
        a1 = auc([d[f] for d in G['Y']], [d[f] for d in G['O50']])
        a2 = auc([d[f] for d in G['Y']], [d[f] for d in G['N']])
        a3 = auc([d[f] for d in G['Yv']], [d[f] for d in G['N']])
        negs = ' '.join(f"{d[f]:.3g}" for d in G['N'])
        print(f"{f:20s} " + ' '.join(f"{med[k]:8.3g}" for k in ('Yv', 'Yg', 'M', 'O40', 'O50', 'N')) + f" | {a1:8.2f} {a2:8.2f} {a3:8.2f}   {negs}")
    print('N order:', [i for i, d in T.items() if d['group'] in ('neg_user', 'neg_src')])
