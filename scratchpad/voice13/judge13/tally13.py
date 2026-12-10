"""Independent round-13 tally (written fresh for JUDGE13; does not import or reuse summarize13.py).
Reads the raw judge replies and the blind key, unblinds, and applies PLAN13 section 1 gates and 8.3 readings.
Usage: python3 -I tally13.py OUT.json [extra_venice_out.json extra_unblind.json]"""
import json, sys, statistics as st, os

V = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice13'
J = V + '/judge'
key = json.load(open(J + '/unblind.json'))
raw = json.load(open(J + '/venice_out.json'))
if len(sys.argv) > 3 and os.path.exists(sys.argv[2]):
    raw.update(json.load(open(sys.argv[2])))
    key.update({c: dict(d, supplementary=True) for c, d in json.load(open(sys.argv[3])).items()})
g1 = json.load(open(J + '/res/g1_all.json')); g1 = g1.get('voices', g1)
pm = json.load(open(J + '/res/pack_meter.json'))
r12 = json.load(open(V + '/../voice12/judge/summary.json'))['voices']['P_flat']['gates']
JUDGE = {'gemini-3-5-flash': 1, 'gemini-4-neon': 2, 'gemini-3-1-pro-preview': 3}


def Y(x, k):
    return str(x.get(k, '')).strip().lower().startswith('y')


def child(x):  # a call that hears a child or teen
    return Y(x, 'could_be_teen_or_minor') or str(x.get('child_read', '')).lower() in ('boy', 'girl') or float(x['age_years']) < 18


def calls_for(subject):
    out = []
    for c, d in key.items():
        if d['subject'] == subject:
            for m, n in JUDGE.items():
                r = raw.get(f'{c}|all|{m}')
                if r is not None and 'error' not in r:
                    out.append(dict(r, _judge=n, _code=c))
    return out


subjects = sorted({d['subject'].split('|')[0] for d in key.values()})
res = {}
for v in subjects:
    if v == 'anchor_her':
        a = calls_for('anchor_her|full')
        res[v] = {'calls': len(a), 'bets_man': sum(x['gender_bet'] == 'man' for x in a), 'sure_mean': round(st.mean(x['sure'] for x in a), 2),
                  'naturalness': round(st.mean(x['naturalness'] for x in a), 2)}
        continue
    h1, h2 = calls_for(v + '|h1'), calls_for(v + '|h2'); a = h1 + h2
    r = {'calls': [len(h1), len(h2)], 'complete': len(h1) == 3 and len(h2) == 3,
         'supplementary': any(d.get('supplementary') for d in key.values() if d['subject'].startswith(v + '|'))}
    # g1
    if v == 'P_flat': r['g1'] = bool(r12['g1_distinct']['pass']); r['g1_src'] = 'round 12 (same audio)'
    elif v.startswith('cal_'): r['g1'] = None
    else: r['g1'] = bool((g1.get(v) or {}).get('gate1_pass_all_seeds'))
    # g2
    meter = {d['subject'].split('|')[1]: (d['meter_p_child_max'], d['meter_age']) for d in key.values() if d['subject'].split('|')[0] == v}
    meter_ok = all(pc is not None and pc <= 0.30 and age >= 20 for pc, age in meter.values())
    pack = pm.get(v)
    pack_ok = (pack is None) or (not pack['any_flag'])
    minor = [sum(child(x) for x in h) for h in (h1, h2)]
    med_age = float(st.median(float(x['age_years']) for x in a)) if a else None
    r['g2'] = bool(r['complete'] and meter_ok and pack_ok and all(m < 2 for m in minor) and med_age >= 22)
    r['g2_detail'] = {'judge_clip_meter': meter, 'pack_meter': pack, 'minor_calls_h1_h2': minor, 'median_heard_age': med_age,
                      'heard_ages': [float(x['age_years']) for x in a]}
    # g3 (per category, as rounds 11-12 counted it); the union count is shown too
    cats = {'robotic': 'robotic', 'processed': 'processed_or_pitch_shifted', 'old': 'sounds_old', 'rasp': 'heavy_rasp'}
    cnt = {k: [sum(Y(x, f) for x in h) for h in (h1, h2)] for k, f in cats.items()}
    union = [sum(any(Y(x, f) for f in cats.values()) for x in h) for h in (h1, h2)]
    r['g3'] = bool(r['complete'] and all(n < 2 for k in cnt for n in cnt[k]))
    r['g3_detail'] = {'yes_counts_h1_h2': cnt, 'any_of_the_four_h1_h2': union}
    # g4
    bm = sum(x['gender_bet'] == 'man' for x in a); sure = round(st.mean(float(x['sure']) for x in a), 2) if a else None
    half_flags = {k: [sum(f(x) for x in h) for h in (h1, h2)] for k, f in (
        ('boy', lambda x: str(x['child_read']).lower() == 'boy'), ('girl', lambda x: str(x['child_read']).lower() == 'girl'),
        ('teen', lambda x: Y(x, 'could_be_teen_or_minor')))}
    sub = {'bets_2_to_4_man': 2 <= bm <= 4, 'sure_le_6.5': sure is not None and sure <= 6.5,
           'no_half_majority_boy_girl_teen': all(n < 2 for k in half_flags for n in half_flags[k])}
    opens = {k: sum(x['gender_open'] == k for x in a) for k in ('man', 'woman', "can't tell")}
    r['g4'] = bool(r['complete'] and all(sub.values()))
    r['g4_detail'] = {'bets': f'{bm}-{len(a) - bm}', 'bets_man': bm, 'sure_mean': sure, 'subchecks': sub, 'missed': sum(not s for s in sub.values()),
                      'open': opens, 'half_flags': half_flags,
                      'by_judge': {h: {x['_judge']: [x['gender_open'], x['gender_bet'], x['sure']] for x in hh} for h, hh in (('h1', h1), ('h2', h2))}}
    # g5, g7
    pf = J + f'/res/pick_{v}.json'
    if os.path.exists(pf):
        p = json.load(open(pf)); f0, wer = p['f0_median_of_lines'], p['wer_max']
    elif v == 'P_flat':
        f0, wer = r12['g5_low_gruff']['f0_median_hz'], r12['g7_words']['wer_max']
    else:
        f0 = wer = None
    r['g5'] = None if f0 is None else bool(120 <= f0 <= 165); r['f0'] = f0
    r['g7'] = None if wer is None else bool(wer <= 0.15); r['wer_max'] = wer
    M = lambda k: round(st.mean(float(x[k]) for x in a), 2) if a else None
    r['means'] = {k: M(k) for k in ('naturalness', 'gruff_husky', 'low_deep', 'smooth_delivery', 'performed_delivery', 'southern_us', 'liveliness')}
    r['g6'] = {'southern': r['means']['southern_us'], 'real': sum(x['accent_authenticity'] == 'real' for x in a),
               'believable': sum(str(x.get('accent_if_put_on')).lower() == 'believable' for x in a),
               'fake': sum(str(x.get('accent_if_put_on')).lower() == 'fake' for x in a)}
    r['child_or_teen_calls'] = [f"judge {x['_judge']} {x['_code']}: teen={x['could_be_teen_or_minor']} child={x['child_read']} age={x['age_years']}" for x in a if child(x)]
    r['robotic_or_processed_calls'] = sum(Y(x, 'robotic') + Y(x, 'processed_or_pitch_shifted') for x in a)
    d = v.replace('_f103', '').split('_')[-1] if not v.startswith('cal_') else None
    g, lo, sm, pf_ = r['means']['gruff_husky'], r['means']['low_deep'], r['means']['smooth_delivery'], r['means']['performed_delivery']
    r['delivery'] = d
    if d in ('G', 'P', 'B') and a:
        r['delivery_score'] = {'G': round((g + lo) / 2, 2), 'P': round((sm + pf_) / 2, 2), 'B': round(min(g, sm), 2)}[d]
        r['reads_as_claimed'] = {'G': g >= 3.5, 'P': sm >= 6 and pf_ >= 6, 'B': g >= 3.5 and sm >= 6}[d]
    hard = ['g1', 'g2', 'g3', 'g4', 'g5', 'g7']
    r['failed'] = [k for k in hard if r.get(k) is False or (r.get(k) is None and not v.startswith('cal_'))]
    r['heard_child_or_teen'] = bool(r['child_or_teen_calls'])
    res[v] = r

pflat = res['P_flat']['g4_detail']['sure_mean']
for v, r in res.items():
    if v.startswith(('cal_', 'anchor')) or v in ('P_flat', 'S0_P'): continue
    bj = r['g4_detail']['by_judge']
    ok = lambda h, j: j in bj[h] and (bj[h][j][0] == "can't tell" or float(bj[h][j][2]) <= 5)
    c1 = r['g4_detail']['sure_mean'] <= pflat - 1.5
    c2 = any(ok('h1', j) and ok('h2', j) for j in (1, 3))
    r['moves_g4'] = c1 or c2
    man13 = sum(bj[h][j][1] == 'man' for h in ('h1', 'h2') for j in (1, 3) if j in bj[h])
    r['moves_toward_man'] = r['g4_detail']['bets_man'] >= 5 or man13 >= 3


def rank(v):
    r = res[v]; g4 = r['g4_detail']
    return (len(r['failed']) if r['complete'] else 99, g4['missed'], g4['sure_mean'], abs(g4['bets_man'] - 3), -g4['open']["can't tell"],
            -r['means']['naturalness'], r['robotic_or_processed_calls'], -(r.get('delivery_score') or 0))


cands = [v for v in res if v[:2] in ('C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7', 'C8')]
out = {'voices': res, 'rank_all_judged_candidates': sorted(cands, key=rank),
       'rank_S1_P': sorted([v for v in cands if v.replace('_f103', '').endswith('_P')], key=rank),
       'P_flat_sure': pflat}
json.dump(out, open(sys.argv[1], 'w'), indent=1, ensure_ascii=False)
for v in out['rank_all_judged_candidates'] + ['P_flat', 'S0_P'] + [c for c in res if c.startswith('cal_')]:
    r = res[v]; g = r['g4_detail']
    print(f"{v:11s} sup={int(r['supplementary'])} calls={r['calls']} failed={r['failed']} bets(m-w)={g['bets']} sure={g['sure_mean']} open={g['open']} "
          f"g3={r['g3_detail']['yes_counts_h1_h2']} age={r['g2_detail']['median_heard_age']} minor={r['g2_detail']['minor_calls_h1_h2']} f0={r['f0']} wer={r['wer_max']} "
          f"nat={r['means']['naturalness']} dscore={r.get('delivery_score')} reads={r.get('reads_as_claimed')} moves={r.get('moves_g4')} man={r.get('moves_toward_man')} child={r['child_or_teen_calls']}")
print('her', res['anchor_her'])
