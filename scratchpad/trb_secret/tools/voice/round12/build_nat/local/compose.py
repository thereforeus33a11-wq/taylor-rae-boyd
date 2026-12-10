"""Write variant.json per built variant and BUILD_NAT.json (local). No engine/model identifiers in these files."""
import json, os, hashlib, statistics as st
import os, sys
B = os.path.join(os.environ.get('TAYLOR_WORK') or sys.exit('set TAYLOR_WORK to the folder that holds the voice round folders (voice11/, voice12/ ...)'), 'voice12', 'build_nat'); L = B + '/local'; PB = '/workspace/taylor/voice12/build_nat'
NOTES = {'G': 'low, rough, a little hoarse, unhurried', 'P': 'smooth, honeyed, deliberate, a performed Southern drawl, playful',
         'B': 'low and a little rough, smooth and deliberate delivery'}
DELIV = {'G': 'GRUFF/LOW: low, rough, a little hoarse, unhurried', 'P': 'SMOOTH/PUT-ON: smooth, honeyed, deliberate, performed drawl, playful',
         'B': 'BLEND: low and a little rough in tone, smooth and deliberate in delivery'}
V = {'nG': ('G', 'G_r6', 'raw', 0.0, 'auto 160->150'), 'nGf': ('G', 'G_r6', 'k070', 0.7, 'auto 160->150'), 'nGl': ('G', 'G_r6_lo', 'k070', 0.7, 'auto 140->135'),
     'nB': ('B', 'B_r6', 'raw', 0.0, 'auto 160->150'), 'nBf': ('B', 'B_r6', 'k060', 0.6, 'auto 160->150'),
     'nP': ('P', 'P_r0', 'raw', 0.0, 'auto 160->150'), 'nPf': ('P', 'P_r0', 'k060', 0.6, 'auto 160->150')}
KEPT = ['nGl', 'nG', 'nBf', 'nP']
meter = {}
for f in ('meter.jsonl', 'meter_nGl.jsonl'):
    for l in open(f'{L}/{f}'):
        r = json.loads(l); d = r.get('dnn', {}); v = r['file'].split('/')[-2]; nm = r['file'].split('/')[-1]
        meter[(v, nm)] = {'youth_score': r.get('youth_score'), 'verdict': r.get('verdict'), 'model_age': d.get('dnn_age_years'), 'p_child': d.get('dnn_p_child'),
                          'p_child_max': d.get('dnn_p_child_max'), 'p_female': d.get('dnn_p_female'),
                          'possible_minor_flag': any(str(x).startswith('POSSIBLE MINOR') for x in r.get('flags', []))}
mlines = {}
for l in open(f'{L}/meter_lines.jsonl'):
    r = json.loads(l); d = r.get('dnn', {}); mlines.setdefault(r['file'].split('/')[-2], {})[r['file'].split('/')[-1]] = {'model_age': d.get('dnn_age_years'), 'p_child': d.get('dnn_p_child')}
vs = json.load(open(f'{L}/vscreen.json'))
def calls(ids): return [dict({k: vs[i][k] for k in ('gender_read', 'bet', 'sure', 'could_be_teenager', 'robotic', 'processed', 'gruff', 'smooth', 'performed', 'southern', 'one_line')}, call=i) for i in ids if i in vs]
SCREEN_MONT = {'nG': ['fhrrnv|0'], 'nGf': ['fj5mu3|0'], 'nB': ['fb8r8y|0'], 'nBf': ['fwupwk|0'], 'nP': ['f7d8dz|0'], 'nPf': ['fc7md6|0'], 'nGl': ['fq4ntk|0']}
SCREEN_3L = {'nG': ['kacxp5|0'], 'nGf': ['kspj9x|0', 'kspj9x|1'], 'nB': ['bcvf9y|0'], 'nBf': ['b642rr|0'], 'nP': ['km7bn4|0'], 'nPf': ['kgxsg9|0']}
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
summary = {}
for v, (d, c, lab, keep, auto) in V.items():
    pk = json.load(open(f'{B}/{v}/pick.json')); M = json.load(open(f'{L}/pulled/res/m_pack_{v}.json')); sv = json.load(open(f'{L}/pulled/res/sv_nat_{v}.json'))
    prep = json.load(open(f'{L}/pulled/p24/takes/{c}/' + ('prep_raw_k070.json' if c.endswith('_lo') else 'prep_raw_k070_k060_k050.json')))
    lines = {}
    for i in range(10):
        p = pk['pick'][str(i)]; m = M[f'{PB}/pack/{v}/l{i}.wav']; pf = prep['files'][p['take']]
        lines[f'l{i}'] = {'take': f"{c.replace('_lo', '')}/{p['take']}", 'engine_f0_median_hz_before_shift': pf.get('world_median_hz_in'),
                          'light_world_shift_st': pf.get('auto_shift_st', 0.0), 'processing': pf.get(lab),
                          'wer_packed': m['wer'], 'asr_packed': m['asr'], 'f0_median_hz': m['pr_f0_median_hz'], 'f0_range_st_p10_p90': m['pr_range_st_p10_p90'],
                          'micro_jitter_cents': m['f0_micro_jitter_cents_median'], 'jitter_pct': m['jitter_local_pct'], 'shimmer_pct': m['shimmer_local_pct'],
                          'hnr_db': m['hnr_db_mean'], 'hiband_4_8k_rel_0_4k_db': m['hiband_4_8k_rel_0_4k_db_voiced'], 'dur_s': m['dur'],
                          'pick_rank_inputs': {'wer_take': p['wer'], 'f0_in_window': p['f0_in_window'], 'proxy_breaches': p['proxy_breaches'], 'nat': p['nat']},
                          'meter_line': mlines.get(v, {}).get(f'l{i}.wav')}
    f0s = [x['f0_median_hz'] for x in lines.values()]; wers = [x['wer_packed'] for x in lines.values()]
    e, w = sv['models']['ecapa'], sv['models']['wavlm']
    g1 = {'pass': sv['gate1_pass'], 'pass_with_margin': sv['gate1_pass_margin'], 'method': '10-clip mean vs 10-clip mean, 200 draws, z over 57 strangers only',
          'ecapa': {'her': e['her'], 'z_her': e['z_her'], 'p345': e['partner'], 'z_p345': e['z_partner'], 'p301': e['partner2'], 'z_p301': e['z_partner2'],
                    'nearest_stranger': e['nearest_stranger'], 'bound': 0.512},
          'wavlm_sv': {'her': w['her'], 'z_her': w['z_her'], 'p345': w['partner'], 'z_p345': w['z_partner'], 'p301': w['partner2'], 'z_p301': w['z_partner2'],
                       'nearest_stranger': w['nearest_stranger'], 'bound': 0.960}}
    mt = meter.get((v, 'montage_all10.wav'), {})
    g2 = {'meter_montage': mt, 'meter_halves': {h: meter[(v, h)] for h in ('half_1to5.wav', 'half_6to10.wav') if (v, h) in meter},
          'meter_pass': bool(mt and not mt['possible_minor_flag'] and mt['model_age'] >= 20), 'judge_calls': 'pending (judge stage)'}
    g5 = {'f0_median_of_lines_hz': round(st.median(f0s), 1), 'lines_in_120_165': sum(120 <= a <= 165 for a in f0s), 'f0_min_line': min(f0s), 'f0_max_line': max(f0s),
          'median_line_range_st_p10_p90': round(st.median([x['f0_range_st_p10_p90'] for x in lines.values()]), 2),
          'pass_f0': 120 <= st.median(f0s) <= 165, 'judge_low_gruff': 'pending (judge stage)'}
    g7 = {'wer_per_line': wers, 'wer_max': max(wers), 'pass': max(wers) <= 0.15, 'note': 'large ASR model, round-11 dialect normaliser, measured on the packed 24 kHz lines'}
    prox = {k: round(st.median([x[k] for x in lines.values()]), 2) for k in ('micro_jitter_cents', 'jitter_pct', 'shimmer_pct', 'hnr_db', 'hiband_4_8k_rel_0_4k_db')}
    files = {f: sha(f'{B}/{v}/{f}') for f in sorted(os.listdir(f'{B}/{v}')) if f.endswith('.wav')}
    rec = {'id': v, 'kept_for_judge': v in KEPT, 'delivery': d, 'delivery_target': DELIV[d], 'style_note': NOTES[d],
           'base': 'round-11 MX6 (most natural of round 11): references = her 0.5 / VCTK p345 0.25 / VCTK p301 0.25 mix through the voice-conversion engine, WORLD +4.5 st, formants x1.02 (/workspace/taylor/voice11/build_mix/refs/t50_a145f102), drive map g',
           'reference_set': ('r6 = MX6 refs + zero-phase +6 dB high shelf (3->6 kHz raised cosine) before rendering (4-8 kHz band of the takes ~ -35 dB vs -41 dB unshelved)' if '_r6' in c else 'r0 = MX6 refs as stored (shelving did not apply: P screen chose r0 for register)'),
           'render': "speech engine 2, controllable clone: text '(' + note + ')' + his line, reference = the line's drive ref; no prompt continuation (the note is never spoken); cfg 2.0, 10 steps, 48 kHz; 3 takes per line" + (' (lines 4 and 7: 6 takes)' if d == 'P' else '') + '; seed = 300000 + 1000*cond_index + 10*line + take (cond order G_r0,G_r6,B_r0,B_r6,P_r0,P_r6,P2_r0,P2_r6); renders are not bit-reproducible run to run',
           'post': {'resample': '24 kHz (soxr vhq)', 'light_world_shift': {'rule': auto, 'meaning': 'a take whose WORLD median F0 is above the first value gets a WORLD pitch shift toward the second, capped at -3 st; formants and aperiodicity untouched; else no shift'},
                    'melody_flattening': ({'keep': keep, 'mode': 'all', 'what': 'WORLD: each voiced frame keeps this share of its log-F0 deviation from the line median; envelope and aperiodicity untouched; RMS matched'} if keep else 'none'),
                    'pack': '-20 LUFS integrated, peak <= -1 dBFS, 24 kHz PCM16; montage_all10 = 10 lines with 0.6 s gaps; halves 1-5 and 6-10'},
           'pick_rule': 'per line over its takes: WER bucket (<=0.05, <=0.10, <=0.15, fail) > F0 median in 120-165 Hz > defects (clip, pause > 1.2 s, edge silence, warble) > proxy breaches (micro-jitter > 25 c, shimmer > 10 %, 4-8 kHz < -36 dB) > naturalness estimate (liveliness + speaker-consistency - WER - proxy excess); flattened takes inherit the ASR result of the same raw take; packed lines re-measured',
           'gates_measured': {'1_distinct': g1, '2_adult': g2, '5_low': g5, '7_words': g7, '3_4_6_and_delivery_read': 'pending (judge stage)'},
           'artifact_proxies_median_of_lines': prox, 'per_line': lines,
           'self_screen_venice': {'note': 'single blind calls, build screen only (not the judge); montage = first 45 s', 'montage': calls(SCREEN_MONT.get(v, [])), 'three_line_keep_screen': calls(SCREEN_3L.get(v, []))},
           'files_sha256': files, 'pod_dir': f'{PB}/pack/{v}'}
    json.dump(rec, open(f'{B}/{v}/variant.json', 'w'), indent=1)
    summary[v] = {'kept': v in KEPT, 'delivery': d, 'f0': g5['f0_median_of_lines_hz'], 'lines_in_window': g5['lines_in_120_165'], 'wer_max': g7['wer_max'],
                  'gate1': g1['pass'], 'ecapa_her': e['her'], 'ecapa_z_her': e['z_her'], 'wavlm_her': w['her'], 'meter_age': mt.get('model_age'), 'meter_p_child_max': mt.get('p_child_max'),
                  'minor_flag': mt.get('possible_minor_flag'), 'proxies': prox,
                  'screen_montage': [(x['gender_read'], x['sure'], 'robotic' if x['robotic'].lower().startswith('y') else 'natural', 'gruff', x['gruff'], 'smooth', x['smooth'], 'performed', x['performed']) for x in calls(SCREEN_MONT.get(v, []))]}
json.dump(summary, open(f'{L}/summary_variants.json', 'w'), indent=1)
for v, s in summary.items(): print(v, json.dumps(s))
