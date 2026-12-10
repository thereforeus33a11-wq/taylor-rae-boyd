"""Local: distinctness pre-check table from the pod's screen.json + sv_sources.json -> build/TIMBRE_PRECHECK.json.
rel = (cos(variant, source) - stranger) / (clone - stranger), per model and source:
  stranger = the closest OTHER real source to that source (cross-source centroid cosine, same model)
  clone    = plain clone of that source by the same teachers (ctl_H, ctl_G); sources without a control use their own
             half-split self-similarity (an upper bound, marked)
rel <= 0: as far from the source as a different real woman is. rel >= 1: as close as a plain clone.
Verdict per variant: 'distinct' if rel < 0.5 for every source on both models, 'borderline' if the worst rel is 0.5-0.75,
'not hers' if >= 0.75."""
import json, itertools
B = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/build'
sc = json.load(open(f'{B}/_pack/screen.json')); sv = json.load(open(f'{B}/_pack/sv_sources.json'))
S = list(sv['sources'])
out = {'method': __doc__, 'models': sv['models'], 'calibration': {}, 'variants': {}}
for M in ('ecapa', 'wavlm'):
    cross = sv[f'{M}_cross_source_centroid_cos']
    cal = {}
    for s in S:
        others = [v for k, v in cross.items() if s in k.split('|')]
        ctl = {'lv_hester': 'ctl_H', 'globe:S_002191': 'ctl_G'}.get(s)
        clone = sc['variants'][ctl]['ALL'][f'{M}_to_sources'][s] if ctl else sv['sources'][s][f'{M}_half_split_cos']
        cal[s] = {'stranger': max(others), 'clone': clone, 'clone_kind': 'plain clone (same 3 teachers)' if ctl else 'half-split self-similarity (no control)',
                  'half_split': sv['sources'][s][f'{M}_half_split_cos']}
    out['calibration'][M] = cal
    out['calibration'][f'{M}_clip_pair_bar_ACCENT_3_5'] = sv[f'{M}_pairs']
for v, r in sc['variants'].items():
    if v.startswith('ctl_') or 'ALL' not in r: continue
    rec = {'all_teachers': {}, 'per_teacher': {}}
    worst = -9
    for M in ('ecapa', 'wavlm'):
        for s in S:
            c = r['ALL'][f'{M}_to_sources'][s]; cal = out['calibration'][M][s]
            rel = (c - cal['stranger']) / (cal['clone'] - cal['stranger'])
            rec['all_teachers'].setdefault(s, {})[M] = {'cos': c, 'rel': round(rel, 2)}
            worst = max(worst, rel)
        for t in ('cbx', 'vox', 'ming'):
            if t in r and f'{M}_to_sources' in r[t]:
                rec['per_teacher'].setdefault(t, {})[M] = r[t][f'{M}_to_sources']
    nearest = max(S, key=lambda s: rec['all_teachers'][s]['ecapa']['rel'])
    rec['worst_rel'] = round(worst, 2); rec['nearest_source_ecapa'] = nearest
    rec['verdict'] = 'distinct' if worst < 0.5 else 'borderline' if worst < 0.75 else 'not hers'
    out['variants'][v] = rec
json.dump(out, open(f'{B}/TIMBRE_PRECHECK.json', 'w'), indent=1)
for v, r in out['variants'].items():
    a = r['all_teachers']
    print(f"{v:9s} {r['verdict']:10s} worst_rel {r['worst_rel']:5.2f} | " + ' '.join(f"{s.split(':')[-1][-7:]} {a[s]['ecapa']['cos']:.2f}/{a[s]['wavlm']['cos']:.3f} ({a[s]['ecapa']['rel']:+.2f},{a[s]['wavlm']['rel']:+.2f})" for s in S))
print({M: {s.split(':')[-1]: (round(c['stranger'], 3), round(c['clone'], 3)) for s, c in out['calibration'][M].items()} for M in ('ecapa', 'wavlm')})
