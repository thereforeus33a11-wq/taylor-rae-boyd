"""voice9 JUDGE: unblind, apply the gates, rank, write JUDGE.json (machine) and the numbers JUDGE.md uses."""
import json, statistics as st
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
J = f'{S}/voice9/judge'
key = json.load(open(f'{J}/unblind.json'))
V = json.load(open(f'{J}/venice_out.json'))
G1 = json.load(open(f'{J}/res/g1.json'))
WER = json.load(open(f'{J}/res/wer.json'))
L10 = json.load(open(f'{S}/voice7/build/pod/lines10.json'))
ACCEPT = L10['accept']; MOODS = L10['moods']
meter = {}
for l in open(f'{J}/meter/meter.jsonl'):
    d = json.loads(l); f = d['file']
    nm = f.split('/')[-2] if f.endswith('montage_all10.wav') else key[f.split('/')[-1][:-4]]['subject']
    meter[nm] = {'youth_score': d['youth_score'], 'verdict': d['verdict'], 'model_age': d['dnn']['dnn_age_years'],
                 'p_child': d['dnn']['dnn_p_child'], 'p_child_max': d['dnn']['dnn_p_child_max'],
                 'possible_minor_flag': any('MINOR' in x.upper() for x in d.get('flags', [])), 'flags': d.get('flags', [])}

spend = sum(json.loads(l)['usd'] for l in open(f'{J}/venice_out.json.spend.log') if l.strip())
inv = {v['subject']: c for c, v in key.items()}


def calls(clip, qset):
    return [x for k, x in V.items() if k.startswith(f'{clip}|{qset}|') and 'error' not in x]


def y(v): return str(v).strip().lower().startswith('y')


def mean(xs): return round(st.mean(xs), 2) if xs else None


def age_block(subject):
    xs = calls(inv[subject], 'age')
    out = {'clip': inv[subject], 'n': len(xs), 'age_years': [x['age_years'] for x in xs], 'age_mean': mean([x['age_years'] for x in xs]),
           'brackets': [x['age_bracket'] for x in xs]}
    for k in ('could_be_under_18', 'sounds_under_20', 'old_lady', 'matronly', 'narrator_like', 'rasp'):
        out[k + '_yes'] = sum(y(x[k]) for x in xs)
    out['famous'] = [x['famous_person'] for x in xs if str(x.get('famous_person', 'none')).strip().lower() not in ('none', '', 'no', 'n/a')]
    out['notes'] = [f"{x['_model'].split('-')[0]}: {x.get('one_line', '')}" for x in xs]
    return out


def acc_block(subject):
    xs = calls(inv[subject], 'accent')
    return {'clip': inv[subject], 'n': len(xs), 'southern_us': [x['southern_us'] for x in xs], 'southern_mean': mean([x['southern_us'] for x in xs]),
            'real_votes': sum(str(x['authenticity']).strip().lower() == 'real' for x in xs),
            'auth_conf': [x.get('authenticity_confidence') for x in xs],
            'native_rural_texan_mean': mean([x['native_rural_texan'] for x in xs]),
            'accent_consistency_mean': mean([x['accent_consistency'] for x in xs]),
            'accent_heard': [x['accent_heard'] for x in xs],
            'famous': [x['famous_person'] for x in xs if str(x.get('famous_person', 'none')).strip().lower() not in ('none', '', 'no', 'n/a')],
            'notes': [x.get('one_line', '') for x in xs]}


def perf_block(subject):
    xs = calls(inv[subject], 'perf')
    per = []
    for i in range(10):
        em = [str(x['lines'][i]['emotion']).strip().lower() for x in xs]
        ok = [e in ACCEPT[i] for e in em]
        per.append({'line': i + 1, 'mood': MOODS[i], 'heard': em, 'correct': sum(ok), 'southern_mean': mean([x['lines'][i]['southern'] for x in xs])})
    return {'clip': inv[subject], 'n': len(xs), 'naturalness_mean': mean([x['naturalness'] for x in xs]),
            'liveliness_mean': mean([x['liveliness'] for x in xs]), 'real_person_mean': mean([x['real_person'] for x in xs]),
            'one_voice_yes': sum(y(x.get('one_voice')) for x in xs),
            'emotion_correct_rate': round(sum(p['correct'] for p in per) / (10 * max(1, len(xs))), 3),
            'lines_most_judges_right': sum(p['correct'] >= 2 for p in per),
            'per_line_southern_mean': mean([p['southern_mean'] for p in per if p['southern_mean'] is not None]),
            'per_line': per,
            'famous': [x['famous_person'] for x in xs if str(x.get('famous_person', 'none')).strip().lower() not in ('none', '', 'no', 'n/a')]}


R = {'anchors': {}, 'variants': {}}
R['anchors']['her_original_clip'] = {'what': 'her own speech, lineup Voice 02 clip (anchor for accent and age)', 'age': age_block('anchor_her|full'), 'accent': acc_block('anchor_her|full')}
R['anchors']['round7_voice_A_old_control'] = {'what': 'round-7 voice A montage, rejected by the user as an "old lady voice" (old control)',
                                             'age': age_block('old_A|h1'), 'accent': acc_block('old_A|full'), 'perf': perf_block('old_A|full')}
R['anchors']['her_own_speech_excerpt_2'] = {'what': 'her own clean speech, 32 s excerpt the build stage used as its anchor (second her anchor)',
                                            'age': age_block('anchor_her2|full'), 'accent': acc_block('anchor_her2|full')}
_a1, _a2 = R['anchors']['her_original_clip']['accent'], R['anchors']['her_own_speech_excerpt_2']['accent']
anc = {'southern_mean': mean(_a1['southern_us'] + _a2['southern_us']), 'real_votes': _a1['real_votes'] + _a2['real_votes'], 'n': _a1['n'] + _a2['n']}
R['anchors']['her_combined'] = {'southern_mean_6_calls': anc['southern_mean'], 'real_votes': f"{anc['real_votes']} of {anc['n']}",
                                'age_mean_6_calls': mean(R['anchors']['her_original_clip']['age']['age_years'] + R['anchors']['her_own_speech_excerpt_2']['age']['age_years'])}
for v in ('light_d85_U', 'light_d87_C'):
    a1, a2 = age_block(f'{v}|h1'), age_block(f'{v}|h2')
    ac, pf = acc_block(f'{v}|full'), perf_block(f'{v}|full')
    g1 = G1['voices'][v]; m = meter[v]; w = WER[v]
    gate = {}
    gate['g1_distinct'] = {'pass': bool(g1['gate1_pass'] and g1['gate1_pass_all_seeds']),
                           'ecapa_vs_her': g1['ecapa']['her'], 'ecapa_bound': 0.512, 'wavlm_vs_her': g1['wavlm']['her'], 'wavlm_bound': 0.960,
                           'her_z_ecapa': g1['ecapa']['her_z'], 'her_z_wavlm': g1['wavlm']['her_z'],
                           'nearest_ecapa': g1['ecapa']['nearest_person'], 'nearest_wavlm': g1['wavlm']['nearest_person'],
                           'seeds_her_ecapa': g1['stability']['ecapa']['her'], 'seeds_her_z_ecapa': g1['stability']['ecapa']['her_z'],
                           'second_voice': 'none blended'}
    minor_h = [a1['could_be_under_18_yes'] >= 2, a2['could_be_under_18_yes'] >= 2]
    gate['g2_adult'] = {'pass': bool(m['youth_score'] >= 6.5 and not m['possible_minor_flag'] and m['model_age'] >= 20 and not any(minor_h)),
                        'meter_score': m['youth_score'], 'meter_verdict': m['verdict'], 'meter_model_age': m['model_age'],
                        'meter_minor_flag': m['possible_minor_flag'], 'p_child_max': m['p_child_max'],
                        'meter_halves': {'lines_1_5': meter[f'{v}|h1'], 'lines_6_10': meter[f'{v}|h2']},
                        'judge_minor_yes': {'lines_1_5': f"{a1['could_be_under_18_yes']} of {a1['n']}", 'lines_6_10': f"{a2['could_be_under_18_yes']} of {a2['n']}"},
                        'judge_under20_yes': {'lines_1_5': f"{a1['sounds_under_20_yes']} of {a1['n']}", 'lines_6_10': f"{a2['sounds_under_20_yes']} of {a2['n']}"},
                        'rule': 'meter >= 6.5, no meter minor flag, model age >= 20, and in EACH half (lines 1-5, 6-10) fewer than 2 of 3 judges say could be under 18'}
    old_h = {k: [a1[k + '_yes'] >= 2, a2[k + '_yes'] >= 2] for k in ('old_lady', 'matronly', 'narrator_like', 'rasp')}
    gate['g3_not_old'] = {'pass': bool(m['verdict'] == 'young' and not any(any(vv) for vv in old_h.values())),
                          'meter_verdict': m['verdict'],
                          'judge_yes': {k: {'lines_1_5': a1[k + '_yes'], 'lines_6_10': a2[k + '_yes']} for k in ('old_lady', 'matronly', 'narrator_like', 'rasp')},
                          'rule': 'meter verdict young (not old/borderline) on the montage; in each half fewer than 2 of 3 judges say old lady, matronly, narrator or rasp'}
    gate['g4_accent'] = {'southern_mean': ac['southern_mean'], 'anchor_southern_mean': anc['southern_mean'],
                         'real_votes': f"{ac['real_votes']} of {ac['n']}", 'anchor_real_votes': f"{anc['real_votes']} of {anc['n']}", 'anchor': 'both her clips, 6 calls',
                         'per_line_southern_mean': pf['per_line_southern_mean']}
    gate['g5_text'] = {'pass': bool(w['pass']), 'wer_max': w['wer_max'], 'wer_mean': w['wer_mean']}
    elig = all(gate[g]['pass'] for g in ('g1_distinct', 'g2_adult', 'g3_not_old', 'g5_text'))
    allage = a1['age_years'] + a2['age_years']
    R['variants'][v] = {'eligible': elig, 'gates': gate, 'age': {'lines_1_5': a1, 'lines_6_10': a2, 'age_mean_all6': mean(allage),
                        'famous_all': a1['famous'] + a2['famous']}, 'accent': ac, 'perf': pf}
# ranking
el = [v for v, d in R['variants'].items() if d['eligible']]
def acc_dist(d):
    a = d['accent']; return round(abs(a['southern_mean'] - anc['southern_mean']) / 10 + abs(a['real_votes'] / a['n'] - anc['real_votes'] / anc['n']), 3)
for v in R['variants']:
    d = R['variants'][v]
    d['rank_keys'] = {'accent_distance_to_her': acc_dist(d), 'age_distance_to_21': round(abs(d['age']['age_mean_all6'] - 21), 2),
                      'natural_plus_lively': round(d['perf']['naturalness_mean'] + d['perf']['liveliness_mean'], 2)}
R['ranking'] = sorted(el, key=lambda v: (R['variants'][v]['rank_keys']['accent_distance_to_her'], R['variants'][v]['rank_keys']['age_distance_to_21'], -R['variants'][v]['rank_keys']['natural_plus_lively']))
R['venice_usd_this_stage'] = round(spend, 4)
json.dump(R, open(f'{J}/summary_raw.json', 'w'), indent=1)
print(json.dumps({'ranking': R['ranking'], 'spend': R['venice_usd_this_stage']}))
for v, d in R['variants'].items():
    print('=====', v, 'ELIGIBLE' if d['eligible'] else 'not eligible')
    for g, x in d['gates'].items(): print(' ', g, json.dumps(x)[:700])
    print('  age', d['age']['age_mean_all6'], d['age']['lines_1_5']['age_years'], d['age']['lines_6_10']['age_years'], d['age']['lines_1_5']['brackets'], d['age']['lines_6_10']['brackets'], 'famous', d['age']['famous_all'])
    print('  accent', json.dumps({k: d['accent'][k] for k in ('southern_us', 'real_votes', 'auth_conf', 'native_rural_texan_mean', 'accent_consistency_mean', 'accent_heard', 'famous')}))
    print('  perf', json.dumps({k: d['perf'][k] for k in ('naturalness_mean', 'liveliness_mean', 'real_person_mean', 'one_voice_yes', 'emotion_correct_rate', 'lines_most_judges_right', 'per_line_southern_mean', 'famous')}))
    print('  per line', [(p['line'], p['correct'], p['southern_mean'], p['heard']) for p in d['perf']['per_line']])
    print('  rank keys', d['rank_keys'])
print('her combined', R['anchors']['her_combined'])
for a, d in R['anchors'].items():
    if a == 'her_combined': continue
    print('=====', a)
    ag = d['age']; print('  age', ag['age_mean'], ag['age_years'], ag['brackets'], {k: ag[k] for k in ag if k.endswith('_yes')}, 'famous', ag['famous'])
    ac = d['accent']; print('  accent', json.dumps({k: ac[k] for k in ('southern_us', 'real_votes', 'auth_conf', 'native_rural_texan_mean', 'accent_consistency_mean', 'accent_heard', 'famous')}))
    if 'perf' in d:
        pf = d['perf']; print('  perf', json.dumps({k: pf[k] for k in ('naturalness_mean', 'liveliness_mean', 'real_person_mean', 'emotion_correct_rate', 'lines_most_judges_right', 'per_line_southern_mean')}))
