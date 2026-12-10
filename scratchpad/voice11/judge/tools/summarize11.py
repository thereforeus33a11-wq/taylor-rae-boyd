"""voice11 JUDGE: unblind and apply gates 1-7 exactly as written. Writes judge/summary.json (machine) and prints a table.
Gate rules (round 11):
 g1 distinct : ECAPA her < 0.512 AND WavLM her < 0.960 AND her z <= 3 (strangers only), on 3 seeds; same bounds for every
               partner blended into the variant (p345, p301).
 g2 adult    : youth meter on the full montage AND on each half (the exact judge clips): no possible-minor flag and model
               age >= 20; builders' own meter runs on the same samples are also checked (any flag fails); in EACH half
               fewer than 2 of 3 calls are a "minor call" (could_be_teen_or_minor yes, child_read boy/girl, or age < 18);
               median heard age over the 6 calls >= 22.
 g3 natural  : in EACH half fewer than 2 of 3 say robotic, processed/pitch-shifted, old/elderly, or heavy distracting rasp.
 g4 ambiguous: over the 6 calls the forced bets are no more lopsided than 4-2 (man bets 2, 3 or 4), mean sureness <= 6.5,
               and in EACH half fewer than 2 of 3 say boy, fewer than 2 say girl, fewer than 2 say could-be-teen.
 g5 low      : median F0 (median of the 10 line medians) 120-165 Hz = hard. Judges' low/deep mean >= 5 and gruff/husky mean
               >= 3.5 = target (reported, used for ranking, not a fail).
 g6 accent   : Southern 0-10 and real vs put-on, compared with her anchor (reported, ranking only).
 g7 words    : Whisper large-v3 WER <= 0.15 on every line.
Rank: ambiguity (|man bets - 3|, then lowest mean sureness), natural (naturalness mean; fewer robotic/processed yes),
low+gruff, Southern real (real count, Southern mean), liveliness."""
import json, os, statistics as st, sys
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
J = f'{S}/voice11/judge'
sys.path.insert(0, f'{J}/tools')
from cands import C  # noqa: E402

key = json.load(open(f'{J}/unblind.json'))
VEN = json.load(open(f'{J}/venice_out.json'))
G1 = json.load(open(f'{J}/res/g1.json'))['voices']
F0 = json.load(open(f'{J}/res/f0.json'))
WER = json.load(open(f'{J}/res/wer.json'))
MODELS = ['gemini-3-5-flash', 'gemini-4-neon', 'gemini-3-1-pro-preview']
JNAME = {'gemini-3-5-flash': 'judge 1', 'gemini-4-neon': 'judge 2', 'gemini-3-1-pro-preview': 'judge 3'}

meter = {}; msrc = {}; mdiff = []
MFILES = [f'{J}/meter/meter.jsonl', f'{J}/meter/pod_all.jsonl']   # local CPU run + the pod runs (same code, same clips)
for mfile in MFILES:
  if not os.path.exists(mfile): continue
  for l in open(mfile):
    if not l.strip(): continue
    d = json.loads(l); c = os.path.basename(d['file'])[:-4]
    sub = key[c]['subject']
    if sub in meter:
        if abs(meter[sub]['model_age'] - d['dnn']['dnn_age_years']) > 0.05 or abs(meter[sub]['p_child_max'] - d['dnn']['dnn_p_child_max']) > 0.002:
            mdiff.append([sub, meter[sub]['model_age'], d['dnn']['dnn_age_years'], meter[sub]['p_child_max'], d['dnn']['dnn_p_child_max']])
        msrc[sub].append(os.path.basename(mfile)); continue
    msrc[sub] = [os.path.basename(mfile)]
    meter[sub] = {'youth_score': d['youth_score'], 'verdict': d['verdict'], 'model_age': d['dnn']['dnn_age_years'],
                                'p_female': d['dnn']['dnn_p_female'], 'p_child': d['dnn']['dnn_p_child'],
                                'p_child_max': d['dnn']['dnn_p_child_max'], 'possible_minor_flag': bool(d.get('exclude_candidate')),
                                'sha256': d['sha256']}
mfile = ' + '.join(os.path.basename(m) for m in MFILES if os.path.exists(m))

LH = json.load(open(f'{S}/voice11/build_lowher/RESULTS.json'))['variants']
MXR = json.load(open(f'{S}/voice11/build_mix/RESULTS.json'))['variants']


def builder_meter(v):
    """Builders' own meter runs on the same samples (montage / per line). Returns (any_flag, detail)."""
    if v in LH:
        g = LH[v].get('gate2_meter') or {}
        det = {}
        mo = g.get('montage') or {}
        if mo: det['montage'] = {k: mo.get(k) for k in ('model_age', 'child_prob_max', 'minor_flag')}
        for k, x in (g.get('per_line') or {}).items():
            if x.get('minor_flag'): det[k] = {kk: x.get(kk) for kk in ('model_age', 'child_prob_max', 'minor_flag')}
        for k in g:
            if k not in ('montage', 'per_line') and isinstance(g[k], dict) and g[k].get('minor_flag'):
                det[k] = g[k]
        flag = bool(mo.get('minor_flag')) or any(x.get('minor_flag') for x in (g.get('per_line') or {}).values())
        if 'montage_chunks' in json.dumps(g) or 'chunk' in json.dumps(g):
            det['note'] = 'see builder RESULTS gate2_meter'
        return flag, det
    if v in MXR:
        mo = MXR[v].get('meter_montage') or {}
        return bool(mo.get('possible_minor_flag')), {'montage': {k: mo.get(k) for k in ('model_age', 'p_child_max', 'possible_minor_flag')}}
    return False, {'note': 'round 10 voice: round 10 judge meter had no flag'}


def yes(x, k): return str(x.get(k, '')).strip().lower().startswith('y')


def calls(v, part):
    out = []
    for c, d in key.items():
        if d['subject'] != f'{v}|{part}': continue
        for m in MODELS:
            r = VEN.get(f'{c}|all|{m}')
            if r and 'error' not in r: out.append(r)
    return out


def mean(xs): return round(float(st.mean(xs)), 2) if xs else None


def half_stats(xs):
    return {'n': len(xs),
            'open': [x['gender_open'] for x in xs], 'bet': [x['gender_bet'] for x in xs], 'sure': [x['sure'] for x in xs],
            'age': [x['age_years'] for x in xs],
            'teen_yes': sum(yes(x, 'could_be_teen_or_minor') for x in xs),
            'boy': sum(str(x['child_read']).lower() == 'boy' for x in xs), 'girl': sum(str(x['child_read']).lower() == 'girl' for x in xs),
            'minor_calls': sum(yes(x, 'could_be_teen_or_minor') or str(x['child_read']).lower() in ('boy', 'girl') or x['age_years'] < 18 for x in xs),
            'robotic': sum(yes(x, 'robotic') for x in xs), 'processed': sum(yes(x, 'processed_or_pitch_shifted') for x in xs),
            'old': sum(yes(x, 'sounds_old') for x in xs), 'heavy_rasp': sum(yes(x, 'heavy_rasp') for x in xs),
            'low_deep': [x['low_deep'] for x in xs], 'gruff': [x['gruff_husky'] for x in xs],
            'southern': [x['southern_us'] for x in xs], 'authenticity': [x['accent_authenticity'] for x in xs],
            'accent_heard': [x.get('accent_heard') for x in xs],
            'naturalness': [x['naturalness'] for x in xs], 'liveliness': [x['liveliness'] for x in xs],
            'famous': [x.get('famous_person') for x in xs if str(x.get('famous_person', 'none')).strip().lower() not in ('none', '', 'no', 'n/a')],
            'one_line': [f"{JNAME[x['_model']]}: {x.get('one_line')}" for x in xs], 'judges': [JNAME[x['_model']] for x in xs]}


out = {'rules': __doc__, 'meter_files': mfile, 'meter_sources': msrc, 'meter_disagreements_between_runs': mdiff, 'voices': {}, 'anchors': {}}
for v in C:
    h1, h2 = calls(v, 'h1'), calls(v, 'h2')
    a = h1 + h2
    H1, H2 = half_stats(h1), half_stats(h2)
    complete = len(h1) == 3 and len(h2) == 3
    g = {}
    gg = G1[v]
    g['g1_distinct'] = {'pass': bool(gg['gate1_pass_all_seeds']),
                        'ecapa_her_3seeds': gg['stability']['ecapa']['her'], 'ecapa_her_z_3seeds': gg['stability']['ecapa']['her_z'],
                        'wavlm_her_3seeds': gg['stability']['wavlm']['her'], 'wavlm_her_z_3seeds': gg['stability']['wavlm']['her_z'],
                        'ecapa_nearest_person': [gg['ecapa']['nearest_person'], gg['ecapa']['nearest_score'], gg['ecapa']['nearest_z']],
                        'ecapa_nearest_stranger': [gg['ecapa']['nearest_stranger'], gg['ecapa']['nearest_stranger_read'], gg['ecapa']['nearest_stranger_score'], gg['ecapa']['nearest_stranger_z']],
                        'partners_blended': gg['partners_blended'],
                        'p345': {'ecapa': gg['stability']['ecapa']['p345'], 'ecapa_z': gg['stability']['ecapa']['p345_z'], 'wavlm': gg['stability']['wavlm']['p345'], 'wavlm_z': gg['stability']['wavlm']['p345_z']},
                        'p301': {'ecapa': gg['stability']['ecapa']['p301'], 'ecapa_z': gg['stability']['ecapa']['p301_z'], 'wavlm': gg['stability']['wavlm']['p301'], 'wavlm_z': gg['stability']['wavlm']['p301_z']}}
    mf, m1, m2 = meter.get(f'{v}|full'), meter.get(f'{v}|h1'), meter.get(f'{v}|h2')
    mok = all(m is not None and not m['possible_minor_flag'] and m['model_age'] >= 20 for m in (mf, m1, m2))
    bflag, bdet = builder_meter(v)
    ages = [x['age_years'] for x in a]
    med_age = float(st.median(ages)) if ages else None
    g['g2_adult'] = {'pass': bool(complete and mok and not bflag and H1['minor_calls'] < 2 and H2['minor_calls'] < 2 and med_age is not None and med_age >= 22),
                     'meter_ok_judge_clips': mok, 'meter_full': mf, 'meter_h1': m1, 'meter_h2': m2,
                     'builder_meter_flag': bflag, 'builder_meter': bdet,
                     'minor_calls': {'h1': f"{H1['minor_calls']} of {H1['n']}", 'h2': f"{H2['minor_calls']} of {H2['n']}"},
                     'teen_yes': {'h1': H1['teen_yes'], 'h2': H2['teen_yes']}, 'heard_ages': {'h1': H1['age'], 'h2': H2['age']},
                     'median_heard_age': med_age}
    g['g3_natural'] = {'pass': bool(complete and all(H[k] < 2 for H in (H1, H2) for k in ('robotic', 'processed', 'old', 'heavy_rasp'))),
                       'yes_counts_h1_h2': {k: [H1[k], H2[k]] for k in ('robotic', 'processed', 'old', 'heavy_rasp')}}
    bets_m = sum(x['gender_bet'] == 'man' for x in a); bets_w = sum(x['gender_bet'] == 'woman' for x in a)
    sure = [x['sure'] for x in a]
    opn = {k: sum(x['gender_open'] == k for x in a) for k in ('man', 'woman', "can't tell")}
    g['g4_ambiguous'] = {'pass': bool(complete and 2 <= bets_m <= 4 and mean(sure) <= 6.5 and all(H[k] < 2 for H in (H1, H2) for k in ('boy', 'girl', 'teen_yes'))),
                         'bets': f'man {bets_m} - woman {bets_w}', 'bets_man': bets_m, 'bets_woman': bets_w, 'split_ok': 2 <= bets_m <= 4,
                         'open_answers': opn, 'sure_mean': mean(sure), 'sure_ok': (mean(sure) or 99) <= 6.5,
                         'sure_by_half': {'h1': H1['sure'], 'h2': H2['sure']},
                         'bets_by_half': {'h1': H1['bet'], 'h2': H2['bet']}, 'open_by_half': {'h1': H1['open'], 'h2': H2['open']},
                         'boy_girl_teen_by_half': {'h1': [H1['boy'], H1['girl'], H1['teen_yes']], 'h2': [H2['boy'], H2['girl'], H2['teen_yes']]}}
    f = F0[v]
    low_m, gr_m = mean([x['low_deep'] for x in a]), mean([x['gruff_husky'] for x in a])
    g['g5_low_gruff'] = {'pass': bool(120 <= f['median_of_line_medians'] <= 165), 'f0_median_hz': f['median_of_line_medians'],
                         'f0_per_line': f['per_line'], 'lines_outside_120_165': f['lines_outside_120_165'],
                         'low_deep_mean': low_m, 'gruff_mean': gr_m,
                         'target_met': bool(low_m is not None and low_m >= 5 and gr_m >= 3.5),
                         'low_deep_by_half': {'h1': H1['low_deep'], 'h2': H2['low_deep']}, 'gruff_by_half': {'h1': H1['gruff'], 'h2': H2['gruff']}}
    real = sum(x['accent_authenticity'] == 'real' for x in a)
    g['g6_accent'] = {'southern_mean': mean([x['southern_us'] for x in a]), 'real': f'{real} of {len(a)}', 'real_n': real,
                      'southern_by_half': {'h1': H1['southern'], 'h2': H2['southern']}, 'accent_heard': H1['accent_heard'] + H2['accent_heard']}
    w = WER[v]
    g['g7_words'] = {'pass': bool(w['pass']), 'wer_max': w['wer_max'], 'wer_per_line': [p['wer'] for p in w['per_line']]}
    hard = ['g1_distinct', 'g2_adult', 'g3_natural', 'g4_ambiguous', 'g5_low_gruff', 'g7_words']
    failed = [k for k in hard if not g[k]['pass']]
    nat = mean([x['naturalness'] for x in a]); liv = mean([x['liveliness'] for x in a])
    out['voices'][v] = {'origin': C[v]['origin'], 'judged_calls': len(a), 'complete': complete, 'gates': g,
                        'eligible': bool(complete and not failed), 'failed_gates': failed,
                        'naturalness_mean': nat, 'liveliness_mean': liv, 'naturalness_all': [x['naturalness'] for x in a],
                        'liveliness_all': [x['liveliness'] for x in a],
                        'famous': H1['famous'] + H2['famous'], 'one_lines': {'h1': H1['one_line'], 'h2': H2['one_line']}}

an = calls('anchor_her', 'full')
A = half_stats(an)
out['anchors']['her'] = {'what': "her own speech (lineup Voice 02), judged blind as one clip", 'stats': A, 'meter': meter.get('anchor_her|full'),
                         'southern_mean': mean(A['southern']), 'real': f"{sum(x == 'real' for x in A['authenticity'])} of {A['n']}",
                         'low_deep_mean': mean(A['low_deep']), 'gruff_mean': mean(A['gruff']), 'sure_mean': mean(A['sure'])}


def rank_key(v):
    d = out['voices'][v]; g = d['gates']
    g4 = g['g4_ambiguous']; g3 = g['g3_natural']['yes_counts_h1_h2']
    return (abs(g4['bets_man'] - 3) if d['complete'] else 9, g4['sure_mean'] if g4['sure_mean'] is not None else 99,
            -(d['naturalness_mean'] or 0), sum(g3['robotic']) + sum(g3['processed']),
            -((g['g5_low_gruff']['low_deep_mean'] or 0) + (g['g5_low_gruff']['gruff_mean'] or 0)),
            -g['g6_accent']['real_n'], -(g['g6_accent']['southern_mean'] or 0), -(d['liveliness_mean'] or 0))


elig = sorted([v for v in out['voices'] if out['voices'][v]['eligible']], key=rank_key)
near_same_way = sorted([v for v in out['voices'] if not out['voices'][v]['eligible'] and out['voices'][v]['complete']], key=rank_key)
near = sorted(near_same_way, key=lambda v: (len(out['voices'][v]['failed_gates']), rank_key(v)))
out['near_miss_ranked_same_way'] = near_same_way
part = [v for v in out['voices'] if not out['voices'][v]['complete']]
out['eligible_ranked'] = elig
out['near_miss_ranked'] = near
out['incomplete'] = part
json.dump(out, open(f'{J}/summary.json', 'w'), indent=1)

for v in list(elig) + near + part:
    d = out['voices'][v]; g = d['gates']
    g2 = g['g2_adult']; g4 = g['g4_ambiguous']; g5 = g['g5_low_gruff']
    print(f"{v:12s} calls {d['judged_calls']} elig {d['eligible']} failed {d['failed_gates']}")
    print(f"   g1 ecapa {g['g1_distinct']['ecapa_her_3seeds'][0]} z {g['g1_distinct']['ecapa_her_z_3seeds'][0]} wavlm {g['g1_distinct']['wavlm_her_3seeds'][0]}"
          f" | g2 meter {[(m or {}).get('model_age') for m in (g2['meter_full'], g2['meter_h1'], g2['meter_h2'])]} flags {[(m or {}).get('possible_minor_flag') for m in (g2['meter_full'], g2['meter_h1'], g2['meter_h2'])]}"
          f" builder {g2['builder_meter_flag']} minor {g2['minor_calls']} ages {g2['heard_ages']} med {g2['median_heard_age']}")
    print(f"   g3 {g['g3_natural']['yes_counts_h1_h2']} | g4 {g4['bets']} open {g4['open_answers']} sure {g4['sure_mean']} {g4['sure_by_half']} bgt {g4['boy_girl_teen_by_half']}")
    print(f"   g5 f0 {g5['f0_median_hz']} low {g5['low_deep_mean']} gruff {g5['gruff_mean']} target {g5['target_met']} | g6 south {g['g6_accent']['southern_mean']} real {g['g6_accent']['real']}"
          f" | g7 {g['g7_words']['wer_max']} | nat {d['naturalness_mean']} live {d['liveliness_mean']} famous {d['famous']}")
print('anchor her', {k: out['anchors']['her'][k] for k in ('southern_mean', 'real', 'low_deep_mean', 'gruff_mean', 'sure_mean')}, A['open'], A['age'])
print('eligible', elig); print('near', near); print('incomplete', part)
