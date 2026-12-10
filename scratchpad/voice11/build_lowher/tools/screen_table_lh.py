"""screen_table_lh.py EVAL.json METER.jsonl OUT.json: one row per grid point (screen = lines 1, 5, 9 x 2 takes)."""
import json, os, sys
ev = json.load(open(sys.argv[1]))['sets']
mt = {}
for l in open(sys.argv[2]):
    if not l.strip(): continue
    d = json.loads(l); mt[os.path.basename(d.get('path', d.get('file', '?')))[7:].rsplit('.', 1)[0]] = d
rows = {}
for c, o in ev.items():
    if 'models' not in o: continue
    m = o['summary']; e, w = o['models']['ecapa'], o['models']['wavlm']; y = mt.get(c, {}); dn = y.get('dnn', {}) or {}
    import statistics
    f0med = statistics.median([cl['f0_median'] for cl in o['clips'] if cl.get('f0_median')])
    rows[c] = {'f0_median_hz': round(f0med, 1), 'f0_mean_hz': m['f0_mean'], 'f0_range_st': m['f0_range_st'], 'wer_mean': m['wer'], 'wer_max': m['wer_max'],
               'ecapa_her': e['her_mean_k10'], 'ecapa_her_z_strangers': e['her_z_strangers_only'], 'wavlm_her': w['her_mean_k10'],
               'wavlm_her_z_strangers': w['her_z_strangers_only'], 'nearest_person_ecapa': e['nearest_person'], 'gate1_pass': o['gate1_pass'],
               'ecapa_p345_info': e['partner_mean_k10'], 'gender_axis_ecapa': o.get('gender_read_ecapa'),
               'quality_pesq_est': m['sq_pesq'], 'warble_p95_st': m['warble_p95'], 'hnr_db': m['hnr_db'], 'low_frac': m['low_frac'],
               'meter_score': y.get('youth_score'), 'meter_verdict': y.get('verdict'), 'meter_model_age': dn.get('dnn_age_years'),
               'meter_child_max': dn.get('dnn_p_child_max', dn.get('dnn_p_child')), 'meter_p_female': dn.get('dnn_p_female'),
               'meter_minor_flag': any('MINOR' in f for f in y.get('flags', []))}
json.dump({'note': 'screen: lines 1, 5, 9 x 2 takes each, speech engine 2 continuation clone from her WORLD-lowered husky refs; s* = split (refs -2 st x0.95, rest on the output); C_* = controllable clone with a style note', 'rows': rows},
          open(sys.argv[3], 'w'), indent=1)
print(f"{'cfg':9s} {'F0med':>6s} {'ECh':>5s} {'zE':>5s} {'WLh':>5s} {'zW':>5s} {'G1':>3s} {'gax':>6s} {'age':>5s} {'pfem':>5s} {'child':>5s} {'pesq':>5s} {'warb':>5s} {'hnr':>5s} {'werM':>5s}")
for c, r in rows.items():
    f = lambda v, fmt: (fmt % v) if isinstance(v, (int, float)) else str(v)
    print(f"{c:9s} {r['f0_median_hz']:6.1f} {r['ecapa_her']:5.3f} {r['ecapa_her_z_strangers']:5.2f} {r['wavlm_her']:5.3f} {r['wavlm_her_z_strangers']:5.2f} {'Y' if r['gate1_pass'] else 'n':>3s} "
          f"{f(r['gender_axis_ecapa'], '%6.3f')} {f(r['meter_model_age'], '%5.1f')} {f(r['meter_p_female'], '%5.2f')} {f(r['meter_child_max'], '%5.3f')} {f(r['quality_pesq_est'], '%5.2f')} "
          f"{f(r['warble_p95_st'], '%5.2f')} {f(r['hnr_db'], '%5.1f')} {r['wer_max']:5.3f}")
