"""Verdict tables for the chosen thresholds, from calib_fit.json (LOO identity scores + full-fit file scores).
Usage: python -I evaluate.py calib_fit.json out.json"""
import sys, json, collections
import numpy as np

R = json.load(open(sys.argv[1]))
TH = {'dnn': {'old': 5.0, 'young': 6.5}, 'acoustic': {'old': 5.0, 'young': 7.5}}
out = {}


def verdict(s, th):
    return 'young' if s >= th['young'] else ('old' if s < th['old'] else 'borderline')


for mode, th in TH.items():
    r = R[mode]; G = r['groups']
    sub = lambda i: ('Yv' if i.startswith('vctk') else 'Yg') if G[i] == 'Y' else G[i]
    tab = collections.defaultdict(collections.Counter)
    for i, (s, _) in r['loo'].items():
        tab[sub(i)][verdict(s, th)] += 1
        if G[i] == 'Y': tab['Y'][verdict(s, th)] += 1
    print(f'=== {mode}: thresholds old < {th["old"]}, young >= {th["young"]}  (leave-one-speaker-out, identity level)')
    for g in ('Yv', 'Yg', 'Y', 'M', 'O', 'N'):
        c = tab[g]; n = sum(c.values())
        print(f'   {g:3s} n={n:3d}  young {c["young"] / n:5.2f}  borderline {c["borderline"] / n:5.2f}  old {c["old"] / n:5.2f}')
    # binary accuracy, young (Y) vs old (O+N), "not old" counts as young
    y = [s for i, (s, _) in r['loo'].items() if G[i] == 'Y']; o = [s for i, (s, _) in r['loo'].items() if G[i] in ('O', 'N')]
    acc_y = np.mean(np.array(y) >= th['old']); acc_o = np.mean(np.array(o) < th['old'])
    prec_young = sum(np.array(y) >= th['young']) / max(1, sum(np.array(y) >= th['young']) + sum(np.array(o) >= th['young']))
    print(f'   binary (not-old vs old): young correct {acc_y:.3f}, old correct {acc_o:.3f}, balanced {(acc_y + acc_o) / 2:.3f}; '
          f'"young" verdict precision vs O+N {prec_young:.3f}')
    # file level, full fit
    ft = collections.defaultdict(collections.Counter)
    nfiles = []
    for f, (i, g, s) in r['files'].items():
        if i in r['dropped'] or s is None or not np.isfinite(s):
            continue
        ft[g][verdict(s, th)] += 1
        if g == 'N':
            nfiles.append((f.split('/')[-1], i, round(s, 2), verdict(s, th)))
    print('   file level (full fit):', {g: dict(c) for g, c in ft.items()})
    for x in sorted(nfiles, key=lambda t: t[1]):
        print('     ', x)
    out[mode] = {'thresholds': th, 'loo_identity': {g: dict(c) for g, c in tab.items()}, 'binary': [acc_y, acc_o],
                 'young_precision': prec_young, 'file_level_full_fit': {g: dict(c) for g, c in ft.items()}, 'neg_files': nfiles}
    if mode == 'dnn':
        print('   O/M identities with a "young" verdict (LOO):', [(i, round(s, 2)) for i, (s, _) in r['loo'].items()
                                                                  if G[i] in ('O', 'M') and s >= th['young']])
        print('   U (unheard, no labels):', sorted(((i, round(s, 2), verdict(s, th)) for i, s in r['full'].items() if G[i] == 'U'),
                                               key=lambda t: -t[1]))
json.dump(out, open(sys.argv[2], 'w'), indent=1, default=float)
