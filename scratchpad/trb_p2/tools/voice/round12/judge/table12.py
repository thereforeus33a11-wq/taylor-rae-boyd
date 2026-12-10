"""voice12 JUDGE: print the markdown check tables for JUDGE.md from summary.json (neutral names only)."""
import json
import os, sys
S = os.environ.get('TAYLOR_WORK') or sys.exit('set TAYLOR_WORK to the folder that holds the voice round folders (voice11/, voice12/ ...)')
J = f'{S}/voice12/judge'
sm = json.load(open(f'{J}/summary.json'))
order = sm['ranked_all_new'] + ['MX6', 'r10_C']
V = sm['voices']
NAME = {'r10_C': 'r10 C (anchor)', 'MX6': 'MX6 (anchor)'}
DL = {'G': 'gruff', 'P': 'smooth put-on', 'B': 'blend', 'anchor': 'anchor'}


def pf(b): return 'pass' if b else '**FAIL**'


def f(x, n=2):
    if x is None: return '-'
    if not isinstance(x, float): return str(x)
    s = f'{x:.{n}f}'
    return s.rstrip('0').rstrip('.') if '.' in s else s


rows = []
hdr = '| Check | ' + ' | '.join(NAME.get(v, v) for v in order) + ' |'
rows.append(hdr); rows.append('|---' * (len(order) + 1) + '|')


def row(label, fn):
    rows.append(f'| {label} | ' + ' | '.join(fn(V[v], v) for v in order) + ' |')


row('Delivery claimed', lambda d, v: DL[d['delivery']])
row('1. ID check 1 vs her (under 0.512)', lambda d, v: f(d['gates']['g1_distinct']['ecapa_her_3seeds'][0], 3))
row('1. ID check 2 vs her (under 0.960)', lambda d, v: f(d['gates']['g1_distinct']['wavlm_her_3seeds'][0], 3))
row('1. Her outlier score, check 1 (3 or less)', lambda d, v: f(d['gates']['g1_distinct']['ecapa_her_z_3seeds'][0]))
row('1. Partner 1: check 1 / outlier', lambda d, v: (f(d['gates']['g1_distinct']['p345']['ecapa'][0], 3) + ' / ' + f(d['gates']['g1_distinct']['p345']['ecapa_z'][0])) if 'p345' in d['gates']['g1_distinct']['partners_blended'] else 'not blended')
row('1. Partner 2: check 1 / outlier', lambda d, v: (f(d['gates']['g1_distinct']['p301']['ecapa'][0], 3) + ' / ' + f(d['gates']['g1_distinct']['p301']['ecapa_z'][0])) if 'p301' in d['gates']['g1_distinct']['partners_blended'] else 'not blended')
row('**1. Distinct**', lambda d, v: pf(d['gates']['g1_distinct']['pass']))
row('2. Meter age: all 10 / 1-5 / 6-10', lambda d, v: ' / '.join(f((d['gates']['g2_adult'][k] or {}).get('model_age'), 0) for k in ('meter_full', 'meter_h1', 'meter_h2')))
row('2. Meter top child reading (flag at 0.30)', lambda d, v: f(max((d['gates']['g2_adult'][k] or {}).get('p_child_max') or 0 for k in ('meter_full', 'meter_h1', 'meter_h2')), 3))
row('2. Meter minor flag (judge clips; builder)', lambda d, v: ('FLAG' if any((d['gates']['g2_adult'][k] or {}).get('possible_minor_flag') for k in ('meter_full', 'meter_h1', 'meter_h2')) else 'none') + '; ' + ('FLAG' if d['gates']['g2_adult']['builder_meter_flag'] else 'none'))
row('2. "Could be a minor" calls (1-5 / 6-10, of 3)', lambda d, v: f"{d['gates']['g2_adult']['minor_calls_n']['h1']} / {d['gates']['g2_adult']['minor_calls_n']['h2']}")
row('2. Median heard age (22 or more)', lambda d, v: f(d['gates']['g2_adult']['median_heard_age'], 1))
row('**2. Adult**', lambda d, v: pf(d['gates']['g2_adult']['pass']))
row('3. Robotic (1-5 / 6-10, of 3)', lambda d, v: '/'.join(map(str, d['gates']['g3_natural']['yes_counts_h1_h2']['robotic'])))
row('3. Processed (1-5 / 6-10)', lambda d, v: '/'.join(map(str, d['gates']['g3_natural']['yes_counts_h1_h2']['processed'])))
row('3. Old / heavy rasp (both halves)', lambda d, v: f"{sum(d['gates']['g3_natural']['yes_counts_h1_h2']['old'])} / {sum(d['gates']['g3_natural']['yes_counts_h1_h2']['heavy_rasp'])}")
row('**3. Natural**', lambda d, v: pf(d['gates']['g3_natural']['pass']))
row('4. Bets man - woman (2-4 to 4-2 is OK)', lambda d, v: f"{d['gates']['g4_ambiguous']['bets_man']} - {d['gates']['g4_ambiguous']['bets_woman']}")
row("4. First answer man / woman / can't tell", lambda d, v: ' / '.join(str(d['gates']['g4_ambiguous']['open_answers'][k]) for k in ('man', 'woman', "can't tell")))
row('4. Mean sureness (6.5 or less)', lambda d, v: f(d['gates']['g4_ambiguous']['sure_mean']))
row('4. Boy / girl / teen calls, worst half', lambda d, v: ' / '.join(str(max(d['gates']['g4_ambiguous']['boy_girl_teen_by_half'][h][i] for h in ('h1', 'h2'))) for i in range(3)))
row('**4. Ambiguous**', lambda d, v: pf(d['gates']['g4_ambiguous']['pass']))
row('5. Pitch, median of lines (120-165 Hz)', lambda d, v: f(d['gates']['g5_low_gruff']['f0_median_hz'], 1) + (f" (line {','.join(map(str, d['gates']['g5_low_gruff']['lines_outside_120_165']))} out)" if d['gates']['g5_low_gruff']['lines_outside_120_165'] else ''))
row('5. Low/deep mean / gruff mean (gruff target 3.5 for G, B)', lambda d, v: f"{f(d['gates']['g5_low_gruff']['low_deep_mean'])} / {f(d['gates']['g5_low_gruff']['gruff_mean'])}")
row('**5. Low (pitch)**', lambda d, v: pf(d['gates']['g5_low_gruff']['pass']))
row('6. Southern 0-10 (her clip 1.7)', lambda d, v: f(d['gates']['g6_accent']['southern_mean']))
row('6. Real / put-on believable / put-on fake', lambda d, v: f"{d['gates']['g6_accent']['real_n']} / {d['gates']['g6_accent']['put_on_believable']} / {d['gates']['g6_accent']['put_on_fake']}")
row('7. Worst-line word error (0.15 or less)', lambda d, v: f(d['gates']['g7_words']['wer_max'], 3))
row('**7. Words**', lambda d, v: pf(d['gates']['g7_words']['pass']))
row('Delivery read: gruff / smooth / performed', lambda d, v: f"{f(d['delivery_read']['gruff_mean'])} / {f(d['delivery_read']['smooth_mean'])} / {f(d['delivery_read']['performed_mean'])}")
row('Delivery match score (reads as claimed?)', lambda d, v: (f(d['delivery_read']['match_score']) + (' (yes)' if d['delivery_read']['reads_as_claimed'] else ' (no)')) if d['delivery_read']['match_score'] is not None else '-')
row('Naturalness / liveliness (0-10)', lambda d, v: f"{f(d['naturalness_mean'])} / {f(d['liveliness_mean'])}")
row('Proxies: micro-jitter c / shimmer % / 4-8 kHz dB', lambda d, v: f"{f(d['proxies_median_of_lines']['f0_micro_jitter_cents_median'], 1)} / {f(d['proxies_median_of_lines']['shimmer_local_pct'], 1)} / {f(d['proxies_median_of_lines']['hiband_4_8k_rel_0_4k_db_voiced'], 1)}")
row('Melody range (semitones, p10-p90)', lambda d, v: f(d['proxies_median_of_lines']['f0_range_st_p10_p90'], 1))
row('**All gates**', lambda d, v: 'YES' if d['eligible'] else 'no')
print('\n'.join(rows))
