"""voice12 VERIFY2: PROVENANCE not_in_pack numbers vs JUDGE.json, plus ranking / verdict mentions of voice labels.
Usage: python -I notinpack_vs_judge12b.py out.json"""
import json, sys
import os, sys
S = os.environ.get('TAYLOR_WORK') or sys.exit('set TAYLOR_WORK to the folder that holds the voice round folders (voice11/, voice12/ ...)')
J = json.load(open(f'{S}/voice12/judge/JUDGE.json'))['voices']
P = json.load(open(f'{S}/voice12/listen/PROVENANCE.json'))
MAP = {'gruff_withheld': 'nG', 'gruff_2': 'nGl', 'gruff_4': 'G_flat', 'blend_2': 'B_flat', 'smooth_2': 'nP', 'round10_C': 'r10_C'}
bad, ok = [], 0
def eq(a, b, what):
    global ok
    same = (abs(float(a) - float(b)) < 1e-6) if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool) else a == b
    if same: ok += 1
    else: bad.append({'what': what, 'provenance': a, 'judge': b})
for k, vid in MAP.items():
    p, j = P['not_in_pack'][k], J[vid]; g = j['gates']
    eq(sorted(int(x.split()[0]) for x in p['failed']), sorted(int(x[1]) for x in j['failed_gates']), f'{k} failed')
    eq(p['bets_man_woman'], [g['g4_ambiguous']['bets_man'], g['g4_ambiguous']['bets_woman']], f'{k} bets')
    eq(p['first_answers'], g['g4_ambiguous']['open_answers'], f'{k} open')
    eq(p['mean_sureness'], g['g4_ambiguous']['sure_mean'], f'{k} sure')
    eq(p['pitch_hz'], g['g5_low_gruff']['f0_median_hz'], f'{k} pitch')
    eq(p['low_deep_gruff'], [g['g5_low_gruff']['low_deep_mean'], g['g5_low_gruff']['gruff_mean']], f'{k} low gruff')
    eq(p['smooth_performed'], [j['delivery_read']['smooth_mean'], j['delivery_read']['performed_mean']], f'{k} smooth perf')
    eq(p['southern_real'], [g['g6_accent']['southern_mean'], g['g6_accent']['real']], f'{k} southern')
    eq(p['natural_lively'], [j['naturalness_mean'], j['liveliness_mean']], f'{k} nat live')
    eq(p['her_check_1_and_z'], [g['g1_distinct']['idcheck1_her_3seeds'][0], g['g1_distinct']['idcheck1_her_z_3seeds'][0]], f'{k} her check')
    eq(p['minor_calls_h1_h2'], [g['g2_adult']['minor_calls']['h1'], g['g2_adult']['minor_calls']['h2']], f'{k} minor calls')
    eq(p['worst_word_error'], g['g7_words']['wer_max'], f'{k} wer')
print('OK', ok, 'BAD', len(bad))
for b in bad: print('MISMATCH', b)
print('ranking', json.dumps(P['ranking'])[:3000])
print('verdict', json.dumps(P['verdict'])[:2000])
print('why_none', json.dumps(P['why_none'])[:1500])
print('files', json.dumps(P['files'])[:2500])
print('note_on_internal_labels', P['note_on_internal_labels'])
print('note_on_names', P['note_on_names'])
print('built_not_judged', json.dumps(P['built_not_judged'])[:1500])
json.dump({'ok': ok, 'mismatches': bad}, open(sys.argv[1], 'w'), indent=1)
