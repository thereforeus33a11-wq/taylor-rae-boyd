"""Local: write variant.json for each built variant (recipe + every measured gate number; no model identifiers),
plus build_gruff/RESULTS.json (all six built variants, kept or not)."""
import json, os, sys, statistics as st
B = os.path.join(os.environ.get('TAYLOR_WORK') or sys.exit('set TAYLOR_WORK to the folder that holds the voice round folders (voice11/, voice12/ ...)'), 'voice12', 'build_gruff')
NOTES = {'G': 'low, rough, a little hoarse, unhurried',
         'P': 'smooth, honeyed, deliberate, a performed Southern drawl, playful',
         'B': 'low and a little rough, smooth and deliberate delivery'}
DELIV = {'G': 'GRUFF/LOW', 'P': 'SMOOTH/PUT-ON', 'B': 'BLEND'}
KEPT = sys.argv[1].split(',')
ALL = ['G_noflat', 'G_flat', 'B_noflat', 'B_flat', 'P_noflat', 'P_flat']

# meter
meter = {}
import glob
for l in [l for _f in sorted(glob.glob(f'{B}/meter/meter_*.jsonl')) for l in open(_f)]:
    if not l.strip(): continue
    j = json.loads(l); p = j['file']; v = p.split('/')[-2]; part = os.path.basename(p)[:-4]
    dn = j.get('dnn') or {}; dnn = dn.get('dnn_age_years')
    meter.setdefault(v, {})[part] = {'model_age_years': round(dnn, 1) if dnn is not None else None,
                                     'possible_minor_flag': any('minor' in f.lower() for f in j.get('flags', [])),
                                     'flags': j.get('flags', []), 'youth_score': j.get('youth_score'), 'verdict': j.get('verdict'),
                                     'p_child': dn.get('dnn_p_child'), 'p_child_max': dn.get('dnn_p_child_max'), 'p_female': dn.get('dnn_p_female')}
# self-screen
ss = json.load(open(f'{B}/selfscreen/venice_screen.json')); key = json.load(open(f'{B}/selfscreen/key.json'))
spend = sum(json.loads(l)['usd'] for l in open(f'{B}/selfscreen/venice_screen.json.spend.log') if l.strip())
selfs = {}
for jid, x in ss.items():
    c, _, m = jid.split('|')
    selfs.setdefault(key[c], []).append({'judge': 'judge A' if 'flash' in m else 'judge B',
                                         **{k: x.get(k) for k in ('gender_open', 'gender_bet', 'sure', 'age_years', 'could_be_teen_or_minor',
                                                                  'child_read', 'low_deep', 'gruff_husky', 'heavy_rasp', 'sounds_old',
                                                                  'robotic', 'processed_or_pitch_shifted', 'southern_us',
                                                                  'accent_authenticity', 'naturalness', 'liveliness', 'one_line')}})
res = {}
for v in ALL:
    d, flat = v.split('_')[0], v.endswith('_flat')
    pk = json.load(open(f'{B}/pulled/picks/pick_{v}.json'))
    sv = json.load(open(f'{B}/pulled/picks/sv_gr_{v}.json'))
    e, w = sv['models']['ecapa'], sv['models']['wavlm']
    lines = {int(i): {'take': p['take'], 'wer': p['wer'], 'f0_median_hz': p['f0'], 'f0_range_st_p10_p90': p['f0_range_st_p10_p90'],
                      'micro_jitter_cents': p['proxies']['f0_micro_jitter_cents_median'], 'jitter_pct': p['proxies']['jitter_local_pct'],
                      'shimmer_pct': p['proxies']['shimmer_local_pct'], 'hnr_db': p['proxies']['hnr_db_mean'],
                      'hiband_4_8k_db': p['proxies']['hiband_4_8k_rel_0_4k_db_voiced'], 'liveliness': p['live'],
                      'proxy_flags': p['proxy_flags'], 'heard_words': p['asr']} for i, p in pk['pick'].items()}
    m = meter.get(v, {})
    ages = [x['model_age_years'] for x in m.values() if x.get('model_age_years') is not None]
    g2 = {'montage_all10': m.get('montage_all10'), 'lines_1_5': m.get('half_1to5'), 'lines_6_10': m.get('half_6to10'),
          'any_possible_minor_flag': any(x['possible_minor_flag'] for x in m.values()) if m else None,
          'min_model_age': min(ages) if ages else None,
          'meter_pass': (not any(x['possible_minor_flag'] for x in m.values()) and min(ages) >= 20) if ages else None}
    o = {'id': v, 'kept_for_judge': v in KEPT, 'delivery': DELIV[d], 'delivery_note': NOTES[d],
         'melody_flattening': {'keep': 0.6, 'mode': 'all (every voiced frame\'s log-F0 deviation from the line median x 0.6; median, envelope and aperiodicity kept; same takes as the unflattened twin)'} if flat else None,
         'recipe': {
             'base': 'round-11 MX8: her 0.5 / VCTK p345 0.25 / VCTK p301 0.25 mixed through the voice-conversion engine, then WORLD +3.12 st (formants x1.00) on the references',
             'reference_change': 'zero-phase high shelf +6 dB (raised cosine 3->6 kHz) on the MX8 references BEFORE rendering (fights the conversion step\'s dull top end; picks gain about +6 dB in the 4-8 kHz band vs unshelved refs)',
             'engine': 'speech engine 2, controllable clone: text = "(" + delivery note + ")" + line, reference = one shelved MX8 reference per drive (round-11 map g), cfg 2.0, 10 steps, 48 kHz; the note is never in prompt-continuation mode',
             'seeds': '100000 + 1000*(500 + sum(map(ord, "a130s6_<G|B|P>")) % 97) + 10*line + take',
             'takes': '3 per line (t0-t2); rescue takes t3-t5 for lines whose best take failed a check or left 120-165 Hz: G lines 4 and 7, B line 4, P lines 0, 1, 4',
             'pick_rule': 'per line: no defects (WER > 0.15, F0 outside 100-175 Hz, clipping, pause > 1.2 s, edge silence > 1.5 s, warble) -> WER tier (<= 0.05) -> F0 median in 120-165 Hz -> fewest artifact flags (micro-jitter > 25 cents, shimmer > 10 %, 4-8 kHz < -36 dB) -> naturalness estimate (liveliness - WER - excess micro-jitter - excess shimmer)',
             'pack': '24 kHz, -20 LUFS per line, peak <= -1 dBFS; montage_all10 and halves with 0.6 s gaps',
             'pod_dir': f'/workspace/taylor/voice12/build_gruff/{v}'},
         'gates_measured': {
             'gate1_distinct': {'speaker_model_1_vs_her': e['her'], 'speaker_model_2_vs_her': w['her'], 'bounds': [0.512, 0.960],
                                'her_z_vs_57_strangers': {'model_1': e['z_her'], 'model_2': w['z_her']},
                                'p345': {'model_1': e['partner'], 'z1': e['z_partner'], 'model_2': w['partner'], 'z2': w['z_partner']},
                                'p301': {'model_1': e['partner2'], 'z1': e['z_partner2'], 'model_2': w['partner2'], 'z2': w['z_partner2']},
                                'pass': sv['gate1_pass'], 'pass_with_0.015_margin': sv['gate1_pass_margin'],
                                'method': '10-clip mean vs 10-clip mean, 200 random draws; z over strangers only'},
             'gate2_adult_meter': g2,
             'gate5_low': {'f0_median_of_lines_hz': pk['f0_median_of_lines'], 'lines_in_120_165': pk['lines_f0_in_window'],
                           'per_line_hz': [lines[i]['f0_median_hz'] for i in sorted(lines)], 'pass_pitch': 120 <= pk['f0_median_of_lines'] <= 165},
             'gate7_words': {'wer_max': pk['wer_max'], 'wer_mean': pk['wer_mean'], 'per_line': [lines[i]['wer'] for i in sorted(lines)],
                             'pass': pk['wer_max'] <= 0.15},
             'not_measured_here': 'gates 2 (judge part), 3, 4, 6 and the delivery read need the blind judges'},
         'artifact_proxies_median_of_lines': {'f0_range_st_p10_p90': pk['f0_range_st_median_of_lines'], 'micro_jitter_cents': pk['micro_jitter_median'],
                                              'jitter_pct': pk['jitter_pct_median'], 'shimmer_pct': pk['shimmer_pct_median'],
                                              'hnr_db': pk['hnr_median'], 'hiband_4_8k_db': pk['hiband_median'], 'liveliness': pk['live_mean'],
                                              'reference_points': {'her_lineup': {'micro_jitter_cents': 17.2, 'jitter_pct': 2.15, 'shimmer_pct': 8.16, 'hiband_4_8k_db': -26.7},
                                                                   'round11_MX8_pack': {'micro_jitter_cents': 27.6, 'jitter_pct': 2.44, 'shimmer_pct': 11.22, 'hiband_4_8k_db': -40.9},
                                                                   'round10_C_pack': {'micro_jitter_cents': 22.7, 'jitter_pct': 2.22, 'shimmer_pct': 9.15, 'hiband_4_8k_db': -29.8}}},
         'self_screen_lines_1_5': {'calls': selfs.get(v, []), 'note': 'builder self-screen: 2 blind calls (two different judge models) on lines 1-5 only; a hint, not the gate'},
         'lines': lines}
    res[v] = o
    if os.path.isdir(f'{B}/{v}'):
        json.dump(o, open(f'{B}/{v}/variant.json', 'w'), indent=1, ensure_ascii=False)
json.dump({'stage': 'voice12 BUILD_GRUFF (base MX8)', 'kept_for_judge': KEPT, 'venice_selfscreen_usd': round(spend, 4), 'variants': res},
          open(f'{B}/RESULTS.json', 'w'), indent=1, ensure_ascii=False)
print('written', len(res), 'spend', round(spend, 4))
