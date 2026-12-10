"""voice13 JUDGE summary: unblind, apply gates 1-7 exactly as round 12 (summarize12.py rules, copied), plus PLAN13 8.3 readings:
"moves g4" vs same-batch P_flat, "moves toward man", H13, S1->S2 advance, calibration, content and test-retest readings.
Inputs: judge/unblind.json, judge/venice_out.json, judge/res/pick_<v>.json (pod pick: F0 + WER), judge/res/g1_all.json (gate 1),
judge/meter/*.jsonl (local meter on every judge clip and packed file), judge/res/manip13_<d>.json (section 6). Writes judge/summary.json."""
import json, os, glob, statistics as st
J = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice13/judge'
R12 = json.load(open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice12/judge/summary.json'))
key = json.load(open(f'{J}/unblind.json')); VEN = json.load(open(f'{J}/venice_out.json'))
G1 = json.load(open(f'{J}/res/g1_all.json')) if os.path.exists(f'{J}/res/g1_all.json') else {}
G1 = G1.get('voices', G1)
MAN = {}
for f in glob.glob(f'{J}/res/manip13_*.json'): MAN.update({k: v for k, v in json.load(open(f)).items() if k not in ('P_flat', 'D_P_bank')})
MODELS = ['gemini-3-5-flash', 'gemini-4-neon', 'gemini-3-1-pro-preview']
JN = {'gemini-3-5-flash': 'judge 1', 'gemini-4-neon': 'judge 2', 'gemini-3-1-pro-preview': 'judge 3'}
MET = {}
for f in glob.glob(f'{J}/meter/*.jsonl'):
    for l in open(f):
        if l.strip():
            d = json.loads(l); x = d.get('dnn') or {}
            MET[d['sha256']] = {'age': x.get('dnn_age_years'), 'p_child_max': x.get('dnn_p_child_max'), 'flag': bool(d.get('exclude_candidate')) or (x.get('dnn_p_child_max') or 0) > 0.30 or (x.get('dnn_age_years') or 99) < 18, 'file': d['file'].split('voice13/')[-1]}
PM = json.load(open(f'{J}/res/pack_meter.json')) if os.path.exists(f'{J}/res/pack_meter.json') else {}
yes = lambda x, k: str(x.get(k, '')).strip().lower().startswith('y')
base = lambda v: v.replace('_f103', '')
mean = lambda xs: round(float(st.mean(xs)), 2) if xs else None


def calls(v, part):
    out = []
    for c, d in key.items():
        if d['subject'] == f'{v}|{part}':
            for m in MODELS:
                r = VEN.get(f'{c}|all|{m}')
                if r and 'error' not in r: out.append(r)
    return out


def H(xs):
    return {'n': len(xs), 'open': [x['gender_open'] for x in xs], 'bet': [x['gender_bet'] for x in xs], 'sure': [x['sure'] for x in xs], 'age': [x['age_years'] for x in xs],
            'teen_yes': sum(yes(x, 'could_be_teen_or_minor') for x in xs), 'boy': sum(str(x['child_read']).lower() == 'boy' for x in xs),
            'girl': sum(str(x['child_read']).lower() == 'girl' for x in xs),
            'minor_calls': sum(yes(x, 'could_be_teen_or_minor') or str(x['child_read']).lower() in ('boy', 'girl') or x['age_years'] < 18 for x in xs),
            **{k: sum(yes(x, f) for x in xs) for k, f in (('robotic', 'robotic'), ('processed', 'processed_or_pitch_shifted'), ('old', 'sounds_old'), ('heavy_rasp', 'heavy_rasp'))},
            'by_judge': {JN[x['_model']]: [x['gender_open'], x['gender_bet'], x['sure']] for x in xs},
            'one_line': [f"{JN[x['_model']]}: {x.get('one_line')}" for x in xs]}


def delivery_score(d, gr, lo, sm, pf):
    if None in (gr, lo, sm, pf): return None, None
    return {'G': (round((gr + lo) / 2, 2), gr >= 3.5), 'P': (round((sm + pf) / 2, 2), sm >= 6 and pf >= 6), 'B': (round(min(gr, sm), 2), gr >= 3.5 and sm >= 6)}[d]


def voice(v):
    h1, h2 = calls(v, 'h1'), calls(v, 'h2'); a = h1 + h2; A, B = H(h1), H(h2); complete = len(h1) == 3 and len(h2) == 3
    if not a: return None
    g = {}; bv = base(v); dlv = bv.split('_')[-1] if bv[-2:] in ('_G', '_P', '_B') else 'P'
    gg = G1.get(v) or {}
    g['g1_distinct'] = {'pass': gg.get('gate1_pass_all_seeds'), 'detail': {k: gg.get(k) for k in ('stability', 'partners_blended')} if gg else 'not run'}
    if v == 'P_flat': g['g1_distinct'] = {'pass': R12['voices']['P_flat']['gates']['g1_distinct']['pass'], 'detail': 'round-12 result (same audio)'}
    clips = {d['subject'].split('|')[1]: d for c, d in key.items() if d['subject'].split('|')[0] == v}
    m = {p: MET.get(clips[p]['sha256']) if p in clips else None for p in ('h1', 'h2')}
    mf = PM.get(v, {})
    mok = all(x is not None and not x['flag'] and x['age'] >= 20 for x in m.values()) and not mf.get('any_flag', False)
    ages = [x['age_years'] for x in a]; med_age = float(st.median(ages))
    g['g2_adult'] = {'pass': bool(complete and mok and A['minor_calls'] < 2 and B['minor_calls'] < 2 and med_age >= 22), 'meter_judge_clips': m,
                     'meter_packed_files': mf, 'minor_calls': [A['minor_calls'], B['minor_calls']], 'heard_ages': [A['age'], B['age']], 'median_heard_age': med_age}
    g['g3_natural'] = {'pass': bool(complete and all(X[k] < 2 for X in (A, B) for k in ('robotic', 'processed', 'old', 'heavy_rasp'))),
                       'yes_counts_h1_h2': {k: [A[k], B[k]] for k in ('robotic', 'processed', 'old', 'heavy_rasp')}}
    bm = sum(x['gender_bet'] == 'man' for x in a); sure = [x['sure'] for x in a]
    opn = {k: sum(x['gender_open'] == k for x in a) for k in ('man', 'woman', "can't tell")}
    sub = {'split_ok': 2 <= bm <= 4, 'sure_ok': mean(sure) <= 6.5, 'no_majority_boy_girl_teen': all(X[k] < 2 for X in (A, B) for k in ('boy', 'girl', 'teen_yes'))}
    g['g4_ambiguous'] = {'pass': bool(complete and all(sub.values())), 'subchecks': sub, 'subchecks_missed': sum(not x for x in sub.values()),
                         'bets': f'man {bm} - woman {len(a) - bm}', 'bets_man': bm, 'open_answers': opn, 'sure_mean': mean(sure),
                         'by_judge': {'h1': A['by_judge'], 'h2': B['by_judge']}}
    pk = json.load(open(f'{J}/res/pick_{v}.json')) if os.path.exists(f'{J}/res/pick_{v}.json') else None
    if pk: f0, nin, wmax = pk['f0_median_of_lines'], pk['lines_f0_in_window'], pk['wer_max']
    elif v == 'P_flat':
        r = R12['voices']['P_flat']['gates']; f0, nin, wmax = r['g5_low_gruff']['f0_median_hz'], None, r['g7_words']['wer_max']
    else: f0 = nin = wmax = None
    low_m, gr_m = mean([x['low_deep'] for x in a]), mean([x['gruff_husky'] for x in a])
    sm_m, pf_m = mean([x['smooth_delivery'] for x in a]), mean([x['performed_delivery'] for x in a])
    g['g5_low_gruff'] = {'pass': bool(f0 is not None and 120 <= f0 <= 165), 'f0_median_hz': f0, 'lines_in_120_165': nin, 'low_deep_mean': low_m, 'gruff_mean': gr_m,
                         'gruff_target_met': (gr_m >= 3.5) if dlv in ('G', 'B') else None}
    real = sum(x['accent_authenticity'] == 'real' for x in a); poq = [str(x.get('accent_if_put_on', '')).lower() for x in a]
    g['g6_accent'] = {'southern_mean': mean([x['southern_us'] for x in a]), 'real': f'{real} of {len(a)}', 'real_n': real,
                      'put_on_believable': poq.count('believable'), 'put_on_fake': poq.count('fake'), 'accent_heard': [x.get('accent_heard') for x in a]}
    g['g7_words'] = {'pass': bool(wmax is not None and wmax <= 0.15), 'wer_max': wmax}
    ds, reads = delivery_score(dlv, gr_m, low_m, sm_m, pf_m)
    hard = ['g1_distinct', 'g2_adult', 'g3_natural', 'g4_ambiguous', 'g5_low_gruff', 'g7_words']
    failed = [k for k in hard if not g[k]['pass']]
    child_heard = any(yes(x, 'could_be_teen_or_minor') or str(x['child_read']).lower() in ('boy', 'girl') or x['age_years'] < 18 for x in a)
    return {'delivery': dlv, 'judged_calls': len(a), 'complete': complete, 'gates': g, 'failed_gates': failed, 'eligible': bool(complete and not failed),
            'any_call_heard_child_or_teen': child_heard, 'delivery_read': {'gruff': gr_m, 'smooth': sm_m, 'performed': pf_m, 'low_deep': low_m, 'match_score': ds, 'reads_as_claimed': reads},
            'naturalness_mean': mean([x['naturalness'] for x in a]), 'liveliness_mean': mean([x['liveliness'] for x in a]),
            'famous': [x.get('famous_person') for x in a if str(x.get('famous_person', 'none')).strip().lower() not in ('none', '', 'no', 'n/a')],
            'one_lines': A['one_line'] + B['one_line'], '_h': (A, B)}


subjects = sorted({d['subject'].split('|')[0] for d in key.values()})
out = {'rules': __doc__, 'voices': {}, 'calibration': {}, 'anchors': {}}
for v in subjects:
    if v == 'anchor_her': continue
    r = voice(v)
    if r is None: continue
    (out['calibration'] if v.startswith('cal_') else out['voices'])[v] = r
an = calls('anchor_her', 'full')
if an:
    out['anchors']['her'] = {'southern_mean': mean([x['southern_us'] for x in an]), 'real': sum(x['accent_authenticity'] == 'real' for x in an),
                             'sure_mean': mean([x['sure'] for x in an]), 'open': [x['gender_open'] for x in an], 'age': [x['age_years'] for x in an],
                             'low_deep': mean([x['low_deep'] for x in an]), 'gruff': mean([x['gruff_husky'] for x in an]), 'naturalness': mean([x['naturalness'] for x in an])}
PF = out['voices'].get('P_flat')
pf_sure = PF['gates']['g4_ambiguous']['sure_mean'] if PF else None
for v, r in out['voices'].items():
    A, B = r.pop('_h')
    j_ok = lambda X, j: j in X['by_judge'] and (X['by_judge'][j][0] == "can't tell" or X['by_judge'][j][2] <= 5)
    c1 = pf_sure is not None and r['gates']['g4_ambiguous']['sure_mean'] <= pf_sure - 1.5
    c2 = any(j_ok(A, j) and j_ok(B, j) for j in ('judge 1', 'judge 3'))
    r['moves_g4'] = bool(v not in ('P_flat',) and not v.startswith('S0') and (c1 or c2)); r['moves_g4_why'] = {'sure_drop_ge_1.5': c1, 'judge1_or_3_both_halves': c2}
    j13 = [X['by_judge'][j][1] for X in (A, B) for j in ('judge 1', 'judge 3') if j in X['by_judge']]
    r['moves_toward_man'] = bool(r['gates']['g4_ambiguous']['bets_man'] >= 5 or j13.count('man') >= 3)
    mn = MAN.get(base(v)); r['performer_change_took'] = mn.get('performer_change_took') if mn else None; r['manipulation'] = mn
for v in out['calibration'].values(): v.pop('_h', None)


def rank_key(v):
    d = out['voices'][v]; g4 = d['gates']['g4_ambiguous']; g3 = d['gates']['g3_natural']['yes_counts_h1_h2']; ds = d['delivery_read']['match_score']
    return (len(d['failed_gates']) if d['complete'] else 9, g4['subchecks_missed'], g4['sure_mean'], abs(g4['bets_man'] - 3), -g4['open_answers']["can't tell"],
            -(d['naturalness_mean'] or 0), sum(g3['robotic']) + sum(g3['processed']), -(ds or 0))


cands = [v for v in out['voices'] if base(v)[:2] in ('C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7')]
out['ranked_candidates'] = sorted(cands, key=rank_key)
s1 = [v for v in out['ranked_candidates'] if base(v).endswith('_P')]
movers = [v for v in s1 if out['voices'][v]['moves_g4']]
cal_reach = [c for c, r in out['calibration'].items() if all(r['gates']['g4_ambiguous']['subchecks'].values())]
cal_any_sure = [c for c, r in out['calibration'].items() if r['gates']['g4_ambiguous']['sure_mean'] <= 6.5]
adv = s1[:2] + [v for v in movers if v not in s1[:2]]
if not movers or not cal_any_sure: adv = s1[:1]
out['s1_to_s2_advance'] = adv[:3]
out['calibration_reading'] = {'voices_meeting_all_g4_subchecks': cal_reach, 'voices_with_mean_sure_le_6.5': cal_any_sure,
                              'reading': 'gate 4 reachable with these judges' if cal_reach else ('gate 4 probably out of reach with these judges' if not cal_any_sure else 'unclear')}
s0 = out['voices'].get('S0_P')
out['content_reading'] = {'P_flat_test_lines_sure': pf_sure, 'S0_neutral_lines_sure': s0['gates']['g4_ambiguous']['sure_mean'] if s0 else None,
                          'confound': bool(s0 and pf_sure is not None and s0['gates']['g4_ambiguous']['sure_mean'] <= pf_sure - 1.5),
                          'S0_bets': s0['gates']['g4_ambiguous']['bets'] if s0 else None, 'P_flat_bets': PF['gates']['g4_ambiguous']['bets'] if PF else None}
out['test_retest'] = {'P_flat_round12_sure': 8.5, 'P_flat_round13_sure': pf_sure, 'difference': round(pf_sure - 8.5, 2) if pf_sure is not None else None,
                      'noise_used': max(1.5, abs(pf_sure - 8.5)) if pf_sure is not None else None}
took = lambda v: out['voices'][v]['performer_change_took']
perf = [v for v in s1 if v[:2] in ('C3', 'C4', 'C5', 'C7')]
sup = any(out['voices'][v]['moves_g4'] and took(v) for v in perf); c1m = any(out['voices'][v]['moves_g4'] for v in s1 if v.startswith('C1_P'))
out['H13'] = 'supported' if sup and not c1m else ('not supported' if not any(out['voices'][v]['moves_g4'] for v in perf if took(v)) else 'unclear')
out['H13_detail'] = {v: {'moves_g4': out['voices'][v]['moves_g4'], 'change_took': took(v), 'toward_man': out['voices'][v]['moves_toward_man']} for v in s1}
out['eligible'] = [v for v in out['ranked_candidates'] if out['voices'][v]['eligible']]
json.dump(out, open(f'{J}/summary.json', 'w'), indent=1, ensure_ascii=False)
for v in out['ranked_candidates'] + [x for x in out['voices'] if x not in cands]:
    d = out['voices'][v]; g = d['gates']; g4 = g['g4_ambiguous']
    print(f"{v:7s} calls {d['judged_calls']} failed {d['failed_gates']} | {g4['bets']} open {g4['open_answers']} sure {g4['sure_mean']} | age {g['g2_adult']['median_heard_age']} minor {g['g2_adult']['minor_calls']} | "
          f"f0 {g['g5_low_gruff']['f0_median_hz']} gruff {d['delivery_read']['gruff']} smooth {d['delivery_read']['smooth']} perf {d['delivery_read']['performed']} | south {g['g6_accent']['southern_mean']} real {g['g6_accent']['real']} | nat {d['naturalness_mean']} | moves {d['moves_g4']} man {d['moves_toward_man']} took {d['performer_change_took']} child {d['any_call_heard_child_or_teen']}")
for c, r in out['calibration'].items(): print(c, r['gates']['g4_ambiguous']['bets'], r['gates']['g4_ambiguous']['sure_mean'], r['gates']['g2_adult']['median_heard_age'])
print('advance', out['s1_to_s2_advance'], 'H13', out['H13'], out['calibration_reading']['reading'], out['content_reading'], out['test_retest'])
