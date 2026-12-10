"""voice10 JUDGE: unblind, apply the gates (rules fixed before the results were read), rank, write JUDGE.json.
Gate rules (majority = 2 or more of the 3 calls, one per judge model):
 g1 distinct : judge re-run (fresh embeddings, seeds 1010-1012) passes on all 3 seeds: ECAPA < 0.512 and WavLM < 0.960 vs her,
               her z (over the 57 strangers only) <= 3 on both models; for a blend the same against the partner.
 g2 adult    : youth meter on the full montage AND on each half: no possible-minor flag and model age >= 20; and in EACH half
               fewer than 2 of 3 calls are a "minor call" (could_be_teen_or_minor = yes, or gender read boy/girl under 18,
               or age bracket under 18).
 g3 not old / not processed : in EACH half fewer than 2 of 3 calls say yes to any one of sounds_old, narrator_like,
               heavy_rasp, robotic, processed_or_pitch_shifted.
 g4 man      : in EACH half at least 2 of 3 calls read "man" or "androgynous, leaning male".
 g5 accent   : (strict, fixed in advance) at least 2 of 3 accent calls say "real" (not put-on). Southern strength is
               reported against her own anchor. An advisory reading (accent as a ranking key only, as in round 9) is
               reported too.
 g6 words    : speech-recogniser WER <= 0.15 on every line (judge re-run on the pod).
Rank (eligible only): reads as a man (man votes of 6), then naturalness, then accent closeness to her anchor,
then heard age distance to 21-26, then liveliness."""
import json, statistics as st
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
J = f'{S}/voice10/judge'
key = json.load(open(f'{J}/unblind.json'))
V = json.load(open(f'{J}/venice_out.json'))
G1 = json.load(open(f'{J}/res/g1.json'))
WER = json.load(open(f'{J}/res/wer.json'))
F0 = json.load(open(f'{J}/res/f0.json'))
L10 = json.load(open(f'{S}/voice10/lines10_him.json'))
ACCEPT = L10['accept']; MOODS = L10['moods']; OFF = L10['off_character']
inv = {v['subject']: c for c, v in key.items()}
VARIANTS = ['shift_p7f86', 'shift_post7f86', 'shift_p8f83', 'blend_vox50', 'blend_cbx40', 'blend_vox50f']
MALE = ('man', 'androgynous, leaning male')

meter = {}
for l in open(f'{J}/meter/meter.jsonl'):
    d = json.loads(l); c = d['file'].split('/')[-1][:-4]
    meter[key[c]['subject']] = {'youth_score': d['youth_score'], 'verdict': d['verdict'], 'model_age': d['dnn']['dnn_age_years'],
                                'p_female': d['dnn']['dnn_p_female'], 'p_child_max': d['dnn']['dnn_p_child_max'],
                                'possible_minor_flag': bool(d.get('exclude_candidate')), 'flags': d.get('flags', [])}
spend_log = [json.loads(l) for l in open(f'{J}/venice_out.json.spend.log') if l.strip()]
spend = sum(x['usd'] for x in spend_log)


def calls(clip, qset):
    return [x for k, x in V.items() if k.startswith(f'{clip}|{qset}|') and 'error' not in x]


def errors(clip, qset):
    return [k for k, x in V.items() if k.startswith(f'{clip}|{qset}|') and 'error' in x]


def y(v): return str(v).strip().lower().startswith('y')
def mean(xs): return round(st.mean(xs), 2) if xs else None
def famous(xs): return [x['famous_person'] for x in xs if str(x.get('famous_person', 'none')).strip().lower() not in ('none', '', 'no', 'n/a', 'no one')]
def short(m): return {'gemini-3-5-flash': 'judge A', 'gemini-4-neon': 'judge B', 'gemini-3-1-pro-preview': 'judge C'}.get(m, m)


def voice_block(subject):
    xs = calls(inv[subject], 'voice')
    g = [str(x['gender_read']).strip().lower() for x in xs]
    minor = [y(x['could_be_teen_or_minor']) or gg in ('boy (under 18)', 'girl (under 18)') or x['age_bracket'] == 'under 18' for x, gg in zip(xs, g)]
    out = {'clip': inv[subject], 'n': len(xs), 'errors': errors(inv[subject], 'voice'),
           'gender_read': g, 'gender_confidence': [x.get('gender_confidence') for x in xs],
           'male_votes': sum(gg in MALE for gg in g), 'woman_votes': sum(gg in ('woman', 'androgynous, leaning female') for gg in g),
           'boy_votes': sum(gg == 'boy (under 18)' for gg in g), 'girl_votes': sum(gg == 'girl (under 18)' for gg in g),
           'age_years': [x['age_years'] for x in xs], 'age_mean': mean([x['age_years'] for x in xs]),
           'age_bracket': [x['age_bracket'] for x in xs], 'minor_calls': sum(minor),
           'could_be_teen_or_minor_yes': sum(y(x['could_be_teen_or_minor']) for x in xs)}
    for k in ('sounds_old', 'narrator_like', 'heavy_rasp', 'robotic', 'processed_or_pitch_shifted'):
        out[k + '_yes'] = sum(y(x[k]) for x in xs)
    out['famous'] = famous(xs)
    out['notes'] = [f"{short(x['_model'])}: {x.get('one_line', '')}" for x in xs]
    return out


def acc_block(subject):
    xs = calls(inv[subject], 'accent')
    if not xs: return {'clip': inv[subject], 'n': 0}
    return {'clip': inv[subject], 'n': len(xs), 'errors': errors(inv[subject], 'accent'),
            'southern_us': [x['southern_us'] for x in xs], 'southern_mean': mean([x['southern_us'] for x in xs]),
            'real_votes': sum(str(x['authenticity']).strip().lower() == 'real' for x in xs),
            'auth_conf': [x.get('authenticity_confidence') for x in xs],
            'native_rural_texan_mean': mean([x['native_rural_texan'] for x in xs]),
            'accent_consistency_mean': mean([x['accent_consistency'] for x in xs]),
            'accent_heard': [x['accent_heard'] for x in xs], 'famous': famous(xs),
            'notes': [f"{short(x['_model'])}: {x.get('one_line', '')}" for x in xs]}


def perf_block(subject):
    xs = calls(inv[subject], 'perf')
    if not xs: return {'clip': inv[subject], 'n': 0}
    per = []
    for i in range(10):
        em = [str(x['lines'][i]['emotion']).strip().lower() for x in xs]
        per.append({'line': i + 1, 'mood': MOODS[i], 'heard': em, 'correct': sum(e in ACCEPT[i] for e in em),
                    'off_character': sum(e in OFF for e in em), 'southern_mean': mean([x['lines'][i]['southern'] for x in xs])})
    return {'clip': inv[subject], 'n': len(xs), 'errors': errors(inv[subject], 'perf'),
            'naturalness': [x['naturalness'] for x in xs], 'naturalness_mean': mean([x['naturalness'] for x in xs]),
            'liveliness': [x['liveliness'] for x in xs], 'liveliness_mean': mean([x['liveliness'] for x in xs]),
            'real_person_mean': mean([x['real_person'] for x in xs]),
            'one_voice_yes': sum(y(x.get('one_voice')) for x in xs),
            'emotion_correct_rate': round(sum(p['correct'] for p in per) / (10 * len(xs)), 3),
            'lines_most_judges_right': sum(p['correct'] >= 2 for p in per),
            'off_character_reads': sum(p['off_character'] for p in per),
            'per_line_southern_mean': mean([p['southern_mean'] for p in per]), 'per_line': per, 'famous': famous(xs)}


R = {'gate_rules': __doc__, 'anchors': {}, 'variants': {}}
for a, what in (('anchor_her', "her own speech, lineup Voice 02 clip (accent and age anchor)"),
                ('anchor_taylorA_r9', 'round 9 Taylor A montage (the young woman voice built in round 9)'),
                ('anchor_partner', 'the blend partner, VCTK p345 (real man, 22 by corpus metadata), three read sentences')):
    R['anchors'][a] = {'what': what, 'voice': voice_block(f'{a}|full'), 'accent': acc_block(f'{a}|full'),
                       'meter': meter.get(f'{a}|full')}
anc = R['anchors']['anchor_her']['accent']

for v in VARIANTS:
    h1, h2 = voice_block(f'{v}|h1'), voice_block(f'{v}|h2')
    ac, pf = acc_block(f'{v}|full'), perf_block(f'{v}|full')
    g1 = G1['voices'][v]; w = WER[v]
    mf, m1, m2 = meter[f'{v}|full'], meter[f'{v}|h1'], meter[f'{v}|h2']
    gate = {}
    gate['g1_distinct'] = {'pass': bool(g1['gate1_pass'] and g1['gate1_pass_all_seeds']),
                           'ecapa_vs_her': g1['ecapa']['her'], 'wavlm_vs_her': g1['wavlm']['her'],
                           'her_z_ecapa': g1['ecapa']['her_z'], 'her_z_wavlm': g1['wavlm']['her_z'],
                           'partner_blended': g1['partner_blended'],
                           'ecapa_vs_partner': g1['ecapa'].get('partner'), 'partner_z_ecapa': g1['ecapa'].get('partner_z'),
                           'wavlm_vs_partner': g1['wavlm'].get('partner'), 'partner_z_wavlm': g1['wavlm'].get('partner_z'),
                           'nearest_ecapa': [g1['ecapa']['nearest_person'], g1['ecapa']['nearest_score'], g1['ecapa']['nearest_z']],
                           'nearest_wavlm': [g1['wavlm']['nearest_person'], g1['wavlm']['nearest_score'], g1['wavlm']['nearest_z']],
                           'seeds_her_z_ecapa': g1['stability']['ecapa']['her_z'], 'bounds': {'ecapa': 0.512, 'wavlm': 0.960, 'z': 3.0}}
    meter_ok = all(not m['possible_minor_flag'] and m['model_age'] >= 20 for m in (mf, m1, m2))
    gate['g2_adult'] = {'pass': bool(meter_ok and h1['minor_calls'] < 2 and h2['minor_calls'] < 2),
                        'meter_montage': mf, 'meter_lines_1_5': m1, 'meter_lines_6_10': m2,
                        'judge_minor_calls': {'lines_1_5': f"{h1['minor_calls']} of {h1['n']}", 'lines_6_10': f"{h2['minor_calls']} of {h2['n']}"},
                        'judge_could_be_teen_yes': {'lines_1_5': h1['could_be_teen_or_minor_yes'], 'lines_6_10': h2['could_be_teen_or_minor_yes']}}
    bad3 = {k: [h1[k + '_yes'], h2[k + '_yes']] for k in ('sounds_old', 'narrator_like', 'heavy_rasp', 'robotic', 'processed_or_pitch_shifted')}
    gate['g3_not_old_not_processed'] = {'pass': bool(all(max(vv) < 2 for vv in bad3.values())),
                                        'yes_counts_lines_1_5_and_6_10': bad3}
    gate['g4_reads_as_man'] = {'pass': bool(h1['male_votes'] >= 2 and h2['male_votes'] >= 2),
                               'split_lines_1_5': h1['gender_read'], 'split_lines_6_10': h2['gender_read'],
                               'male_votes': f"{h1['male_votes'] + h2['male_votes']} of {h1['n'] + h2['n']}",
                               'woman_votes': h1['woman_votes'] + h2['woman_votes'], 'boy_votes': h1['boy_votes'] + h2['boy_votes']}
    gate['g5_accent'] = {'pass': bool(ac.get('n') and ac['real_votes'] >= 2), 'rule': 'strict: at least 2 of 3 say real',
                         'southern_mean': ac.get('southern_mean'), 'southern_calls': ac.get('southern_us'),
                         'real_votes': f"{ac.get('real_votes')} of {ac.get('n')}",
                         'anchor_her_southern_mean': anc.get('southern_mean'), 'anchor_her_real_votes': f"{anc.get('real_votes')} of {anc.get('n')}",
                         'per_line_southern_mean': pf.get('per_line_southern_mean')}
    gate['g6_words'] = {'pass': bool(w['pass']), 'wer_max': w['wer_max'], 'wer_mean': w['wer_mean'],
                        'per_line': [p['wer'] for p in w['per_line']]}
    hard = ('g1_distinct', 'g2_adult', 'g3_not_old_not_processed', 'g4_reads_as_man', 'g6_words')
    elig = all(gate[g]['pass'] for g in hard) and gate['g5_accent']['pass']
    elig_adv = all(gate[g]['pass'] for g in hard)
    ages = h1['age_years'] + h2['age_years']
    f0 = F0.get(v, {})
    R['variants'][v] = {'eligible_strict': elig, 'eligible_if_accent_advisory': elig_adv,
                        'failed_gates': [g for g in list(hard) + ['g5_accent'] if not gate[g]['pass']], 'gates': gate,
                        'voice': {'lines_1_5': h1, 'lines_6_10': h2, 'age_mean_all6': mean(ages),
                                  'age_in_21_26': sum(21 <= a <= 26 for a in ages), 'famous_all': h1['famous'] + h2['famous']},
                        'accent': ac, 'perf': pf,
                        'f0_median_per_line': f0, 'f0_median_of_lines': round(st.median(list(f0.values())), 1) if f0 else None}


def acc_dist(d):
    a = d['accent']
    if not a.get('n') or not anc.get('n'): return None
    return round(abs(a['southern_mean'] - anc['southern_mean']) / 10 + abs(a['real_votes'] / a['n'] - anc['real_votes'] / anc['n']), 3)


def age_dist(a): return 0.0 if 21 <= a <= 26 else round(min(abs(a - 21), abs(a - 26)), 2)


for v, d in R['variants'].items():
    d['rank_keys'] = {'male_votes_of_6': d['gates']['g4_reads_as_man']['male_votes'],
                      'naturalness_mean': d['perf'].get('naturalness_mean'),
                      'accent_distance_to_her': acc_dist(d),
                      'heard_age_distance_to_21_26': age_dist(d['voice']['age_mean_all6']),
                      'liveliness_mean': d['perf'].get('liveliness_mean')}


def rk(v):
    k = R['variants'][v]['rank_keys']
    return (-int(k['male_votes_of_6'].split()[0]), -(k['naturalness_mean'] or 0), k['accent_distance_to_her'] if k['accent_distance_to_her'] is not None else 9,
            k['heard_age_distance_to_21_26'], -(k['liveliness_mean'] or 0))


R['eligible_strict'] = [v for v in VARIANTS if R['variants'][v]['eligible_strict']]
R['eligible_if_accent_advisory'] = [v for v in VARIANTS if R['variants'][v]['eligible_if_accent_advisory']]
R['ranking_eligible'] = sorted(R['eligible_strict'], key=rk)
R['ranking_all_by_same_keys'] = sorted(VARIANTS, key=rk)
R['venice'] = {'usd_this_stage': round(spend, 4), 'calls_billed': len(spend_log),
               'by_model': {m: round(sum(x['usd'] for x in spend_log if x['model'] == m), 4) for m in sorted({x['model'] for x in spend_log})}}
json.dump(R, open(f'{J}/summary_raw.json', 'w'), indent=1)

print(json.dumps({'eligible_strict': R['eligible_strict'], 'eligible_adv': R['eligible_if_accent_advisory'], 'rank_all': R['ranking_all_by_same_keys'], 'venice': R['venice']}))
for v, d in R['variants'].items():
    print('=====', v, 'failed:', d['failed_gates'])
    for g, x in d['gates'].items():
        print(' ', g, json.dumps({k: x[k] for k in x if not k.startswith('meter_')})[:600])
    print('  meter', {k: (m['youth_score'], m['verdict'], m['model_age'], m['p_female'], m['p_child_max'], m['possible_minor_flag']) for k, m in (('full', d['gates']['g2_adult']['meter_montage']), ('h1', d['gates']['g2_adult']['meter_lines_1_5']), ('h2', d['gates']['g2_adult']['meter_lines_6_10']))})
    for h in ('lines_1_5', 'lines_6_10'):
        b = d['voice'][h]
        print(f'  {h}', b['gender_read'], b['gender_confidence'], b['age_years'], b['age_bracket'], 'minor', b['minor_calls'], 'famous', b['famous'], 'err', b['errors'])
        for n in b['notes']: print('     ', n[:220])
    a = d['accent']
    if a.get('n'):
        print('  accent', a['southern_us'], a['real_votes'], a['auth_conf'], a['accent_heard'], a['native_rural_texan_mean'], a['accent_consistency_mean'], a['famous'])
        for n in a['notes']: print('     ', n[:220])
    p = d['perf']
    if p.get('n'):
        print('  perf nat', p['naturalness'], 'live', p['liveliness'], 'real', p['real_person_mean'], 'one_voice', p['one_voice_yes'], 'emo', p['emotion_correct_rate'], p['lines_most_judges_right'], 'off', p['off_character_reads'], 'sth', p['per_line_southern_mean'], p['famous'])
        print('  per line', [(q['line'], q['correct'], q['southern_mean'], q['heard']) for q in p['per_line']])
    print('  rank keys', d['rank_keys'], 'f0', d['f0_median_of_lines'])
for a, d in R['anchors'].items():
    print('=====', a)
    b = d['voice']; print('  voice', b['gender_read'], b['age_years'], b['age_bracket'], 'minor', b['minor_calls'], {k: b[k] for k in b if k.endswith('_yes')}, b['famous'])
    for n in b['notes']: print('     ', n[:220])
    ac = d['accent']
    if ac.get('n'):
        print('  accent', ac['southern_us'], ac['real_votes'], ac['accent_heard'], ac['native_rural_texan_mean'], ac['famous'])
        for n in ac['notes']: print('     ', n[:220])
    print('  meter', d['meter'] and {k: d['meter'][k] for k in ('youth_score', 'verdict', 'model_age', 'p_female', 'possible_minor_flag')})
