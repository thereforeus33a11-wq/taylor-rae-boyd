"""Merge the screen (acoustic + DNN age) with the Common Voice self-report check and rank.
python -I rank.py <screen jsonl ...> --age <agecheck.json or -> --out <rank.json>"""
import sys, json
args = sys.argv[1:]
age_f = args[args.index('--age') + 1]; out_f = args[args.index('--out') + 1]
files = [a for a in args if a.endswith('.jsonl')]
S = {}
for f in files:
    for l in open(f):
        try: d = json.loads(l)
        except Exception: continue
        if 'error' not in d: S[d['spk']] = d
A = json.load(open(age_f))['speakers'] if age_f != '-' else {}
R = {}
for s, d in S.items():
    a = A.get(s, {})
    cva = {k: v for k, v in a.get('cv_age', {}).items() if k not in ('None', 'nan', '')}
    cvg = {k: v for k, v in a.get('cv_gender', {}).items() if k not in ('None', 'nan', '')}
    flags = []
    if A:
        if not a or not a.get('v3_matched_rows'): flags.append('no V3 match')
        elif not cva: flags.append('no self-reported age (GLOBE label is a model guess)')
        elif set(cva) != {'twenties'}: flags.append(f'self-reported ages {cva}')
        if cvg and not all(k.startswith('female') for k in cvg): flags.append(f'self-reported gender {cvg}')
    if d['dnn_p_child'] >= 0.15 or d['dnn_age_years'] < 18: flags.append(f"possibly-minor sound (DNN {d['dnn_age_years']}, p_child {d['dnn_p_child']})")
    if d['dnn_age_years'] > 31: flags.append(f"sounds older (DNN {d['dnn_age_years']})")
    if d['clipf0_iqr_st'] > 3 or d['share_off_4st'] > 0.15: flags.append('two voices under one id?')
    if d['f0_med'] < 165: flags.append(f"low pitch {d['f0_med']:.0f} Hz")
    if d['dnn_p_female'] < 0.5: flags.append('DNN hears male')
    youth = -(d['dnn_age_years'] - 25) / 4 + (d['f0_med'] - 200) / 25 + (d['hnr'] - 15) / 2 - (d['shimmer'] - 0.024) / 0.004
    live = (d['f0_range_st'] - 9) / 1.5 + (d['f0_vel'] - 19) / 3
    R[s] = {'spk': s, 'minutes_globe': d['minutes'], 'accent': d['accent'], 'globe_age_label': d['age'],
            'cv_self_age': a.get('cv_age'), 'cv_self_gender': a.get('cv_gender'), 'cv_accents': a.get('cv_accents'),
            'v3_rows': a.get('v3_matched_rows'), 'v3_runs': a.get('v3_runs'), 'pred_age': a.get('pred_age'),
            'dnn_age': d['dnn_age_years'], 'dnn_p_child': d['dnn_p_child'], 'dnn_p_female': d['dnn_p_female'],
            'f0_med': round(d['f0_med'], 1), 'f0_range_st': round(d['f0_range_st'], 2), 'f0_vel': round(d['f0_vel'], 1),
            'hnr': round(d['hnr'], 2), 'jitter': round(d['jitter'], 4), 'shimmer': round(d['shimmer'], 4),
            'low_frac': round(d['low_frac'], 3), 'snr_db': round(d['snr_db'], 1), 'alpha_db': round(d['alpha_db'], 2),
            'clipf0_iqr_st': round(d['clipf0_iqr_st'], 2), 'youth_score': round(youth, 2), 'live_score': round(live, 2),
            'flags': flags}
items = list(R.values())
for i, x in enumerate(items):   # overlapping GLOBE_V3 runs = the same recordings under two ids
    for y in items[i + 1:]:
        if any(r1[0] == r2[0] and r1[1] <= r2[2] and r2[1] <= r1[2] for r1 in x['v3_runs'] or [] for r2 in y['v3_runs'] or []):
            x.setdefault('dupes', []).append(y['spk']); y.setdefault('dupes', []).append(x['spk'])
rank = sorted(items, key=lambda x: (len(x['flags']) > 0, -(x['youth_score'] + 0.5 * x['live_score'])))
json.dump(rank, open(out_f, 'w'), indent=0)
print(f"{'spk':9s} {'min':>5s} {'dnn':>5s} {'pch':>5s} {'f0':>4s} {'rng':>5s} {'vel':>5s} {'hnr':>5s} {'shim':>6s} {'snr':>4s} {'youth':>6s} {'live':>5s}  cv_age / flags")
for x in rank:
    print(f"{x['spk']:9s} {x['minutes_globe']:5.1f} {x['dnn_age']:5.1f} {x['dnn_p_child']:5.2f} {x['f0_med']:4.0f} {x['f0_range_st']:5.1f} {x['f0_vel']:5.1f} {x['hnr']:5.1f} "
          f"{x['shimmer']:6.3f} {x['snr_db']:4.0f} {x['youth_score']:6.2f} {x['live_score']:5.2f}  {x['cv_self_age']} {x.get('dupes', '')} {'; '.join(x['flags'])}")
