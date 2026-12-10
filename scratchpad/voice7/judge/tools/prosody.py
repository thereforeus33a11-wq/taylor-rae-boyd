"""Local pre-pass + prosody meter for the judge step.
1. best.json: for each voice (variant/teacher) and line, the kept take with the highest build pick_score
   (liveliness/100 + ECAPA consistency - 0.5*WER; build/RESULT.md). This is the take every judge hears.
2. prosody.json: blandness.py on the 7 mood lines (sunny l0, tease l1, firm l2, flare l3, bright l4, sleepy l5, soft l9):
   liveliness, spread, pitch contrast across the 7 moods (max-min of per-line mean F0 in st re the voice median),
   flare/bright minus sleepy. Anchor H_l1 is measured the same way (its lines 0-6 = the 7 audition lines).
Run with voice2/venv/bin/python -I (parselmouth)."""
import json, os, sys, glob
V = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
sys.path.insert(0, f'{V}/voice2')
import numpy as np, parselmouth
from blandness import voice_report

B = f'{V}/voice7/build'; J = f'{V}/voice7/judge'
VARIANTS = ['mixmod', 'ghcblend', 'hmod2', 'gmod2', 'ghblend']; TEACHERS = ['cbx', 'vox', 'ming']
best = {}
for v in VARIANTS:
    for t in TEACHERS:
        r = json.load(open(f'{B}/{v}/{t}/recipe.json'))
        by = {}
        for k, x in r['takes'].items():
            if x['line'] not in by or x['pick_score'] > by[x['line']][1]:
                by[x['line']] = (k, x['pick_score'])
        best[f'{v}/{t}'] = {str(l): f'{B}/{v}/{t}/{k}.wav' for l, (k, s) in sorted(by.items())}
json.dump(best, open(f'{J}/work/best.json', 'w'), indent=1)

MOOD7 = [(0, 'sunny'), (1, 'tease'), (2, 'firm'), (3, 'flare'), (4, 'bright'), (5, 'sleepy'), (9, 'soft')]


def measure(name, files):  # files: list of (mood, path or None)
    have = [(m, p) for m, p in files if p]
    rep = voice_report(name, [parselmouth.Sound(p).convert_to_mono() for _, p in have])
    if len(rep['lines']) != len(have):
        return {'error': 'a line had no voiced speech'}
    st = {m: l['f0_mean_st'] for (m, _), l in zip(have, rep['lines'])}
    hz = {m: round(l['f0_median_hz'], 1) for (m, _), l in zip(have, rep['lines'])}
    o = {'liveliness': round(rep['liveliness'], 1), 'spread': round(rep['spread'], 1),
         'f0_median_hz': round(rep['agg']['f0_median_hz'], 1), 'line_f0_mean_st': {m: round(x, 2) for m, x in st.items()},
         'line_f0_median_hz': hz, 'contrast_st': round(max(st.values()) - min(st.values()), 2), 'missing': [m for m, p in files if not p]}
    if 'sleepy' in st:
        hi = [st[m] for m in ('flare', 'bright') if m in st]
        o['flare_bright_minus_sleepy_st'] = round(float(np.mean(hi)) - st['sleepy'], 2) if hi else None
        o['flare_above_sleepy'] = bool(st.get('flare', -99) > st['sleepy'])
        o['bright_above_sleepy'] = bool(st.get('bright', -99) > st['sleepy'])
    o['meets_plan_target'] = bool(o['contrast_st'] >= 4 and (o.get('flare_bright_minus_sleepy_st') or -9) >= 3)
    return o


out = {}
H = f'{V}/voice4/e2b/aud'
out['ANCHOR flat B (b22 H_l1)'] = measure('H_l1', [('sunny', f'{H}/H_l1_l0.wav'), ('tease', f'{H}/H_l1_l1.wav'), ('firm', f'{H}/H_l1_l2.wav'),
                                                  ('flare', f'{H}/H_l1_l3.wav'), ('bright', f'{H}/H_l1_l4.wav'), ('sleepy', f'{H}/H_l1_l5.wav')])
for vt, lines in best.items():
    out[vt] = measure(vt, [(m, lines.get(str(i))) for i, m in MOOD7])
    print(vt, json.dumps({k: out[vt][k] for k in ('liveliness', 'contrast_st', 'flare_bright_minus_sleepy_st', 'flare_above_sleepy', 'bright_above_sleepy', 'meets_plan_target') if k in out[vt]}))
print('ANCHOR', json.dumps(out['ANCHOR flat B (b22 H_l1)']))
json.dump(out, open(f'{J}/prosody.json', 'w'), indent=1)
