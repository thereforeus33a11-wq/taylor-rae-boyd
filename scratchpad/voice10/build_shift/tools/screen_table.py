"""screen_table.py: one row per grid point (screen = lines 1, 5, 9 x 2 takes) from res/eval_screen.json + res/meter_screen.jsonl."""
import json, os
B = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice10/build_shift'
ev = json.load(open(f'{B}/res/eval_screen.json'))['sets']
mt = {}
for l in open(f'{B}/res/meter_screen.jsonl'):
    d = json.loads(l); mt[os.path.basename(d['file'])[7:-4]] = d
rows = {}
for c, o in ev.items():
    if c.startswith('her_') or c.startswith('ref_'): continue
    m = o['summary']; e, w = o['models']['ecapa'], o['models']['wavlm']; y = mt.get(c, {}); dn = y.get('dnn', {})
    rows[c] = {'f0_mean_hz': m['f0_mean'], 'f0_range_st': m['f0_range_st'], 'wer_mean': m['wer'], 'wer_max': m['wer_max'],
               'ecapa_her': e['her_mean_k10'], 'ecapa_her_z_strangers': e['her_z_strangers_only'], 'wavlm_her': w['her_mean_k10'],
               'wavlm_her_z_strangers': w['her_z_strangers_only'], 'nearest_person_ecapa': e['nearest_person'], 'gate1_pass': o['gate1_pass'],
               'ecapa_partner': e['partner_mean_k10'], 'quality_pesq_est': m['sq_pesq'], 'warble_p95_st': m['warble_p95'], 'hnr_db': m['hnr_db'],
               'meter_score': y.get('youth_score'), 'meter_verdict': y.get('verdict'), 'meter_model_age': dn.get('dnn_age_years'),
               'meter_child_max': dn.get('dnn_p_child_max'), 'meter_p_female': dn.get('dnn_p_female'),
               'meter_minor_flag': any('MINOR' in f for f in y.get('flags', []))}
json.dump({'note': 'screen: lines 1, 5, 9, 2 takes each (VoxCPM2 ultimate clone from WORLD-shifted refs); raw = plain clone of her unmodified refs (control)', 'rows': rows},
          open(f'{B}/res/SCREEN_TABLE.json', 'w'), indent=1)
print(f"{'cfg':6s} {'F0':>6s} {'ECh':>5s} {'zE':>5s} {'WLh':>5s} {'zW':>5s} {'age':>5s} {'pfem':>5s} {'child':>5s} {'pesq':>5s} {'werM':>5s}")
for c, r in rows.items():
    print(f"{c:6s} {r['f0_mean_hz']:6.1f} {r['ecapa_her']:5.3f} {r['ecapa_her_z_strangers']:5.2f} {r['wavlm_her']:5.3f} {r['wavlm_her_z_strangers']:5.2f} "
          f"{r['meter_model_age']:5.1f} {r['meter_p_female']:5.2f} {r['meter_child_max']:5.3f} {r['quality_pesq_est']:5.2f} {r['wer_max']:5.3f}")
