"""voice11 JUDGE: write JUDGE.json (machine) and the tables for JUDGE.md from summary.json. No model identifiers in user files."""
import json, os, collections, hashlib
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
J = f'{S}/voice11/judge'
s = json.load(open(f'{J}/summary.json'))
key = json.load(open(f'{J}/unblind.json'))
spend = [json.loads(l) for l in open(f'{J}/venice_out.json.spend.log') if l.strip()]
TOK = round(sum(x['usd'] for x in spend), 4)
BAL_BEFORE, BAL_AFTER = 44.05218987, float(open(f'{J}/res/balance_after.txt').read().strip())
V = s['voices']
order = s['eligible_ranked'] + s['near_miss_ranked'] + s['incomplete']

# per-judge bet tally on built voices
tally = collections.defaultdict(lambda: collections.Counter())
for v, d in V.items():
    for h in ('h1', 'h2'):
        js = [l.split(':')[0] for l in d['one_lines'][h]]
        for j, b in zip(js, d['gates']['g4_ambiguous']['bets_by_half'][h]): tally[j][b] += 1


def gate_row(v):
    d = V[v]; g = d['gates']
    g1, g2, g3, g4, g5, g6, g7 = (g[k] for k in ('g1_distinct', 'g2_adult', 'g3_natural', 'g4_ambiguous', 'g5_low_gruff', 'g6_accent', 'g7_words'))
    return {
        'voice': v, 'complete': d['complete'], 'eligible': d['eligible'], 'failed': d['failed_gates'],
        'g1': f"{'pass' if g1['pass'] else 'FAIL'}: check 1 {g1['ecapa_her_3seeds'][0]:.3f} (z {g1['ecapa_her_z_3seeds'][0]:.2f}), check 2 {g1['wavlm_her_3seeds'][0]:.3f}",
        'g2': (f"{'pass' if g2['pass'] else 'FAIL'}: meter ages {', '.join(str(round(m['model_age'], 1)) if m else 'n/a' for m in (g2['meter_full'], g2['meter_h1'], g2['meter_h2']))}"
               f"{' FLAG' if any(m and m['possible_minor_flag'] for m in (g2['meter_full'], g2['meter_h1'], g2['meter_h2'])) or g2['builder_meter_flag'] else ''}; "
               f"teen-calls {g2['minor_calls']['h1']} / {g2['minor_calls']['h2']}; median heard age {g2['median_heard_age']}"),
        'g3': f"{'pass' if g3['pass'] else 'FAIL'}: " + ', '.join(f"{k} {a}/{b}" for k, (a, b) in g3['yes_counts_h1_h2'].items()),
        'g4': f"{'pass' if g4['pass'] else 'FAIL'}: bets {g4['bets']}; open {g4['open_answers']}; sure {g4['sure_mean']}",
        'g5': f"{'pass' if g5['pass'] else 'FAIL'}: {g5['f0_median_hz']} Hz; low {g5['low_deep_mean']}, gruff {g5['gruff_mean']} (target {'met' if g5['target_met'] else 'missed'})",
        'g6': f"Southern {g6['southern_mean']}, real {g6['real']}",
        'g7': f"{'pass' if g7['pass'] else 'FAIL'}: worst line {g7['wer_max']}",
        'nat_live': [d['naturalness_mean'], d['liveliness_mean']]}


rows = {v: gate_row(v) for v in order}
out = {
    'stage': 'voice11 JUDGE (blind)', 'written_utc': None,
    'eligible_count': len(s['eligible_ranked']), 'eligible_ranked': s['eligible_ranked'],
    'near_miss_ranked': s['near_miss_ranked'], 'near_miss_ranked_same_way_as_eligible': s['near_miss_ranked_same_way'],
    'not_fully_judged': s['incomplete'],
    'gate_rules': s['rules'],
    'per_judge_bets_on_built_voices': {j: dict(c) for j, c in sorted(tally.items())},
    'rows': rows, 'voices': V, 'anchor_her': s['anchors']['her'],
    'meter_files': s['meter_files'], 'meter_disagreements_between_runs': s['meter_disagreements_between_runs'],
    'venice': {'usd_token_priced_this_stage': TOK, 'calls_logged': len(spend), 'cap_usd': 2.0,
               'balance_before_usd': round(BAL_BEFORE, 2), 'balance_after_usd': round(BAL_AFTER, 2),
               'balance_drop_usd': round(BAL_BEFORE - BAL_AFTER, 4),
               'note': ('the balance drop also includes another job spending on images in the same window, and up to 6 calls that '
                        'were in flight when the first run was stopped (stopped to stay under the cap; their cost is not in the log)')},
    'files': {'clips_dir': f'{J}/clips', 'unblind_key': f'{J}/unblind.json', 'venice_raw': f'{J}/venice_out.json',
              'g1': f'{J}/res/g1.json', 'f0': f'{J}/res/f0.json', 'wer': f'{J}/res/wer.json', 'summary': f'{J}/summary.json',
              'local_line_sha256': f'{J}/res/local_sha.json', 'pod_line_sha256': f'{J}/res/pod_sha.txt'},
}
json.dump(out, open(f'{J}/JUDGE_draft.json', 'w'), indent=1)
for v in order:
    r = rows[v]; print(v, r['failed'], '|', r['g2'], '|', r['g3'], '|', r['g4'], '|', r['g5'], '|', r['g6'], '|', r['nat_live'])
print({j: dict(c) for j, c in sorted(tally.items())}, TOK, len(spend))

# ---------- markdown tables for JUDGE.md ----------
full = [v for v in order if V[v]['complete']]
def cell(ok): return 'pass' if ok else '**FAIL**'
L = []
L.append('| Check | ' + ' | '.join(full) + ' |')
L.append('|---|' + '---|' * len(full))
def row(name, f): L.append(f'| {name} | ' + ' | '.join(f(V[v]['gates'], V[v]) for v in full) + ' |')
row('1. Voice-ID check 1 vs her (under 0.512)', lambda g, d: f"{g['g1_distinct']['ecapa_her_3seeds'][0]:.3f}")
row('1. Voice-ID check 2 vs her (under 0.960)', lambda g, d: f"{g['g1_distinct']['wavlm_her_3seeds'][0]:.3f}")
row('1. Her outlier score, check 1 (3 or less)', lambda g, d: f"{g['g1_distinct']['ecapa_her_z_3seeds'][0]:.2f}")
row('1. Partners blended: check 1 / outlier', lambda g, d: '; '.join(f"{p} {g['g1_distinct'][p]['ecapa'][0]:.3f} / {g['g1_distinct'][p]['ecapa_z'][0]:.2f}" for p in g['g1_distinct']['partners_blended']) or 'none')
row('**1. Distinct**', lambda g, d: cell(g['g1_distinct']['pass']))
row('2. Meter model age: all 10 / 1-5 / 6-10', lambda g, d: ' / '.join(str(round(m['model_age'])) if m else 'n/a' for m in (g['g2_adult']['meter_full'], g['g2_adult']['meter_h1'], g['g2_adult']['meter_h2'])))
row('2. Meter minor flag (judge clips; builder runs)', lambda g, d: ('FLAG' if any(m and m['possible_minor_flag'] for m in (g['g2_adult']['meter_full'], g['g2_adult']['meter_h1'], g['g2_adult']['meter_h2'])) else 'none') + '; ' + ('FLAG' if g['g2_adult']['builder_meter_flag'] else 'none'))
row('2. "Could be a teenager" calls (1-5 / 6-10)', lambda g, d: f"{g['g2_adult']['minor_calls']['h1'].replace(' of ', '/')} / {g['g2_adult']['minor_calls']['h2'].replace(' of ', '/')}")
row('2. Median heard age (22 or more)', lambda g, d: f"{g['g2_adult']['median_heard_age']:g}")
row('**2. Adult**', lambda g, d: cell(g['g2_adult']['pass']))
row('3. Robotic (1-5 / 6-10, of 3)', lambda g, d: '{0}/{1}'.format(*g['g3_natural']['yes_counts_h1_h2']['robotic']))
row('3. Processed (1-5 / 6-10)', lambda g, d: '{0}/{1}'.format(*g['g3_natural']['yes_counts_h1_h2']['processed']))
row('3. Old / heavy rasp (both halves)', lambda g, d: f"{sum(g['g3_natural']['yes_counts_h1_h2']['old'])} / {sum(g['g3_natural']['yes_counts_h1_h2']['heavy_rasp'])}")
row('**3. Natural**', lambda g, d: cell(g['g3_natural']['pass']))
row('4. Bets man - woman (of 6; 4-2 either way is OK)', lambda g, d: f"{g['g4_ambiguous']['bets_man']} - {g['g4_ambiguous']['bets_woman']}")
row('4. First answer man / woman / can\'t tell', lambda g, d: f"{g['g4_ambiguous']['open_answers']['man']} / {g['g4_ambiguous']['open_answers']['woman']} / {g['g4_ambiguous']['open_answers'][chr(99)+'an'+chr(39)+'t tell']}")
row('4. Mean sureness (6.5 or less)', lambda g, d: f"{g['g4_ambiguous']['sure_mean']}")
row('**4. Ambiguous**', lambda g, d: cell(g['g4_ambiguous']['pass']))
row('5. Speaking pitch, median of lines (120-165 Hz)', lambda g, d: f"{g['g5_low_gruff']['f0_median_hz']:g}")
row('5. Low/deep mean (target 5) / gruff mean (target 3.5)', lambda g, d: f"{g['g5_low_gruff']['low_deep_mean']} / {g['g5_low_gruff']['gruff_mean']}")
row('**5. Low (pitch)**', lambda g, d: cell(g['g5_low_gruff']['pass']))
row('6. Southern 0-10 (her clip: {:.1f})'.format(s['anchors']['her']['southern_mean']), lambda g, d: f"{g['g6_accent']['southern_mean']}")
row('6. Real vs put-on (her clip: real {})'.format(s['anchors']['her']['real']), lambda g, d: f"real {g['g6_accent']['real']}")
row('7. Worst line word error (0.15 or less)', lambda g, d: f"{g['g7_words']['wer_max']:.3f}")
row('**7. Words**', lambda g, d: cell(g['g7_words']['pass']))
row('Naturalness / liveliness (0-10)', lambda g, d: f"{d['naturalness_mean']} / {d['liveliness_mean']}")
row('**All gates**', lambda g, d: 'yes' if d['eligible'] else 'no')
open(f'{J}/table_draft.md', 'w').write('\n'.join(L) + '\n')
print('table written', len(full), 'columns')
