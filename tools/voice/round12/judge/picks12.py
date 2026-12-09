"""voice12 JUDGE: write picks12.json (picks, verdict, per-judge pattern, method, listen paths) from summary.json for final_json12.py."""
import json
from collections import Counter
import os, sys
S = os.environ.get('TAYLOR_WORK') or sys.exit('set TAYLOR_WORK to the folder that holds the voice round folders (voice11/, voice12/ ...)')
J = f'{S}/voice12/judge'
sm = json.load(open(f'{J}/summary.json'))
V = sm['voices']
listen = {}
for v in V:
    if v == 'MX6': listen[v] = f'{S}/voice11/build_mix/MX6/montage.wav'
    elif v == 'r10_C': listen[v] = f'{S}/voice10/listen/Taylor_him_C_did_not_pass.mp3'
    elif v in ('nGl', 'nG', 'nBf', 'nP'): listen[v] = f'{S}/voice12/build_nat/{v}/montage_all10.wav'
    else: listen[v] = f'{S}/voice12/build_gruff/{v}/montage_all10.wav'

NAMES = {'g1_distinct': 'gate 1 (distinct)', 'g2_adult': 'gate 2 (adult)', 'g3_natural': 'gate 3 (natural)', 'g4_ambiguous': 'gate 4 (ambiguous)',
         'g5_low_gruff': 'gate 5 (low pitch)', 'g7_words': 'gate 7 (words)'}


def brief(v):
    d = V[v]; g = d['gates']; g4 = g['g4_ambiguous']; dr = d['delivery_read']
    return {'id': v, 'eligible': d['eligible'], 'missed': [NAMES[k] for k in d['failed_gates']],
            'bets_man_woman': [g4['bets_man'], g4['bets_woman']], 'sure_mean': g4['sure_mean'], 'open_answers': g4['open_answers'],
            'naturalness': d['naturalness_mean'], 'robotic_h1_h2': g['g3_natural']['yes_counts_h1_h2']['robotic'],
            'processed_h1_h2': g['g3_natural']['yes_counts_h1_h2']['processed'], 'f0_hz': g['g5_low_gruff']['f0_median_hz'],
            'low_gruff': [g['g5_low_gruff']['low_deep_mean'], g['g5_low_gruff']['gruff_mean']],
            'delivery_read_gruff_smooth_performed': [dr['gruff_mean'], dr['smooth_mean'], dr['performed_mean']],
            'delivery_match': dr['match_score'], 'reads_as_claimed': dr['reads_as_claimed'],
            'southern_real': [g['g6_accent']['southern_mean'], g['g6_accent']['real']], 'wer_max': g['g7_words']['wer_max'],
            'listen': listen[v]}


judge = {}
for v in sm['ranked_all_new']:
    for h in ('h1', 'h2'):
        for j, a in V[v]['gates']['g4_ambiguous']['by_judge'][h].items():
            judge.setdefault(j, Counter())['bet ' + a[1]] += 1
            judge[j]['first ' + a[0]] += 1
extra = json.load(open(f'{J}/picks_text.json'))
out = {'verdict': extra['verdict'],
       'picks': {k: dict(brief(p['best']), group=k, ranked=p['ranked'], why=extra['why'][k]) for k, p in sm['picks'].items()},
       'per_judge_pattern': {j: dict(c) for j, c in judge.items()} | {'note': extra['judge_note']},
       'listen': listen, 'method': extra['method'], 'balance_before': extra['balance_before'], 'balance_after': extra['balance_after'],
       'builders_usd': extra['builders_usd'], 'pod': extra['pod']}
json.dump(out, open(f'{J}/picks12.json', 'w'), indent=1)
print(json.dumps({k: (p['id'], p['eligible'], p['missed']) for k, p in out['picks'].items()}))
print(json.dumps(out['per_judge_pattern']))
