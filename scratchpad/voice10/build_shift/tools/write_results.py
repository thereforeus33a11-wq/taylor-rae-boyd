"""write_results.py: variant.json per variant + RESULTS.json for the build_shift stage (local)."""
import json, os, glob
B = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice10/build_shift'
PODB = '/workspace/taylor/voice10/build_shift'
ev_all = json.load(open(f'{B}/res/eval_full1.json'))['sets']
ev_pk = json.load(open(f'{B}/res/eval_picked1.json'))
gref = ev_pk['gender_read_reference']; ev_pk = ev_pk['sets']


def meter(d):
    out = {}
    for l in open(f'{d}/meter.jsonl'):
        x = json.loads(l); dn = x.get('dnn', {})
        out[os.path.basename(x['file'])] = {'youth_score': x['youth_score'], 'verdict': x['verdict'], 'model_age': dn.get('dnn_age_years'),
                                            'child_prob_max': dn.get('dnn_p_child_max'), 'p_female': dn.get('dnn_p_female'),
                                            'minor_flag': any('MINOR' in f for f in x.get('flags', []))}
    return out


def screen(path, unblind):
    r = json.load(open(path)); ub = json.load(open(unblind)); o = {}
    for k, v in r.items():
        cid = k.split('|')[0]; o.setdefault(ub[cid], []).append(v)
    res = {}
    for name, calls in o.items():
        ok = [c for c in calls if 'error' not in c]
        res[name] = {'n_calls': len(ok), 'gender_read': [c['gender_read'] for c in ok],
                     'man_or_androgynous_leaning_male': sum(c['gender_read'] in ('man', 'androgynous, leaning male') for c in ok),
                     'woman': sum(c['gender_read'] == 'woman' for c in ok), 'boy': sum(c['gender_read'].startswith('boy') for c in ok),
                     'could_be_teenage_boy_yes': sum(str(c['could_be_teenage_boy']).lower().startswith('y') for c in ok),
                     'age_years': [c['age_years'] for c in ok], 'one_line': [c['one_line'] for c in ok]}
    return res


J = {}
for n in (1, 2, 3, 4, 5): J.update(screen(f'{B}/judge/screen{n}.json', f'{B}/judge/unblind{n}.json'))
spend = 0.0
for f in glob.glob(f'{B}/judge/screen*.json.spend.log'):
    spend += sum(json.loads(l)['usd'] for l in open(f) if l.strip())
spend = round(spend, 4)

V = {'shift_p6f83': {'cfg': 'p6f83', 'pitch_st': -6, 'formant': 0.83, 'post': None, 'dir': f'{B}/dropped/shift_p6f83'},
     'shift_p7f86': {'cfg': 'p7f86', 'pitch_st': -7, 'formant': 0.86, 'post': None, 'dir': f'{B}/shift_p7f86'},
     'shift_p8f83': {'cfg': 'p8f83', 'pitch_st': -8, 'formant': 0.83, 'post': None, 'dir': f'{B}/shift_p8f83'},
     'shift_post7f86': {'cfg': 'lite + post', 'pitch_st': -7, 'formant': 0.86, 'post': {'refs': 'pitch -2 st, formants x0.93', 'output': 'pitch -5 st, formants x0.925'},
                        'dir': f'{B}/shift_post7f86'}}
KEEP = ['shift_p7f86', 'shift_post7f86', 'shift_p8f83']
variants = {}
for vid, v in V.items():
    pk = ev_pk[f'{vid}_picked10']; al = ev_all[f'{vid}_all']; e, w = pk['models']['ecapa'], pk['models']['wavlm']
    pick = json.load(open(f"{v['dir']}/pick.json")); mt = meter(v['dir']); mm = mt['montage_all10.wav']
    js = J[vid]
    g1 = pk['gate1_pass']; g2m = (not any(x['minor_flag'] for x in mt.values())) and mm['model_age'] >= 20
    g6 = pick['wer_max'] <= 0.15
    g4 = js['man_or_androgynous_leaning_male'] >= 2
    rec = {'id': vid, 'kept': vid in KEEP, 'recipe': 'shift',
           'engine': 'VoxCPM2 (Apache-2.0), ultimate clone (prompt continuation from the shifted reference), cfg 2.0, 10 steps, 3 takes per line',
           'change_applied': (f"WORLD on her mood-matched reference clips: pitch {v['pitch_st']} st, formants x{v['formant']} (down), pitch range kept (x1.0), aperiodicity unchanged; the engine re-performs his lines from them"
                              if not v['post'] else "WORLD on her references: pitch -2 st, formants x0.93; engine re-performs; then WORLD on the engine output: pitch -5 st, formants x0.925 (total -7 st, x0.86)"),
           'pod_takes': f"{PODB}/takes/{'post_shift_post7f86' if v['post'] else v['cfg']}/vox_full", 'local_dir': v['dir'],
           'files': sorted(os.path.basename(p) for p in glob.glob(f"{v['dir']}/*.wav")),
           'mean_f0_hz_picked10': pk['summary']['f0_mean'], 'f0_range_st_mean_per_line': pk['summary']['f0_range_st'],
           'lines_f0_outside_125_165': pick['lines_f0_outside_target'],
           'gate1_distinct_picked10': {'ecapa_her': e['her_mean_k10'], 'ecapa_her_z_strangers_only': e['her_z_strangers_only'], 'ecapa_nearest_person': e['nearest_person'],
                                       'ecapa_nearest_stranger': [e['nearest_stranger'], e['nearest_stranger_mean_k10'], e['nearest_stranger_z']],
                                       'wavlm_her': w['her_mean_k10'], 'wavlm_her_z_strangers_only': w['her_z_strangers_only'], 'wavlm_nearest_person': w['nearest_person'],
                                       'wavlm_nearest_stranger': [w['nearest_stranger'], w['nearest_stranger_mean_k10'], w['nearest_stranger_z']],
                                       'ecapa_partner_info_only': e['partner_mean_k10'], 'wavlm_partner_info_only': w['partner_mean_k10'],
                                       'bounds': {'ecapa': 0.512, 'wavlm': 0.960, 'z': 3.0}, 'pass': g1},
           'gate1_distinct_all30': {'ecapa_her': al['models']['ecapa']['her_mean_k10'], 'ecapa_her_z_strangers_only': al['models']['ecapa']['her_z_strangers_only'],
                                    'wavlm_her': al['models']['wavlm']['her_mean_k10'], 'wavlm_her_z_strangers_only': al['models']['wavlm']['her_z_strangers_only'], 'pass': al['gate1_pass']},
           'gate2_meter': {'montage': mm, 'per_line': {k: v2 for k, v2 in mt.items() if k != 'montage_all10.wav'}, 'pass_meter': g2m},
           'gate6_wer': {'wer_max': pick['wer_max'], 'per_line': {k: b['wer'] for k, b in pick['best'].items()}, 'pass': g6},
           'cheap_venice_screen': {**js, 'excerpt': 'lines 1, 4, 5, 10 (screen_excerpt.wav, 29-30 s)', 'reads_as_man_majority': g4,
                                   'teen_majority': js['could_be_teenage_boy_yes'] >= 2},
           'quality_estimates_picked10': {'no_ref_pesq_est': pk['summary']['sq_pesq'], 'no_ref_stoi_est': pk['summary']['sq_stoi'], 'warble_p95_st': pk['summary']['warble_p95'], 'hnr_db': pk['summary']['hnr_db']},
           'ecapa_gender_axis': {'value': pk['gender_read_ecapa'], 'reference': gref},
           'passes_measured_gates': bool(g1 and g2m and g6), 'passes_cheap_gender_screen': g4,
           'verdict': 'passes gates 1, 2 (meter), 6; FAILS the gender screen: heard as a woman by 3 of 3 calls'}
    json.dump(rec, open(f"{v['dir']}/variant.json", 'w'), indent=1)
    variants[vid] = rec
scr = json.load(open(f'{B}/res/SCREEN_TABLE.json'))
alt = {}
for f, tag in (('eval_cbxscreen.json', 'chatterbox'), ('eval_voxCscreen.json', 'voxcpm2_controllable_with_male_style_note'), ('eval_comboscreen.json', 'voxcpm2_ultimate_narrow_range_less_breath')):
    d = json.load(open(f'{B}/res/{f}'))['sets']
    for s, o in d.items():
        alt[s] = {'engine_mode': tag, 'f0_mean': o['summary']['f0_mean'], 'wer_max': o['summary']['wer_max'], 'ecapa_her': o['models']['ecapa']['her_mean_k10'],
                  'ecapa_her_z': o['models']['ecapa']['her_z_strangers_only'], 'wavlm_her': o['models']['wavlm']['her_mean_k10'], 'gate1_pass': o['gate1_pass'],
                  'ecapa_gender_axis': o['gender_read_ecapa'], 'pesq_est': o['summary']['sq_pesq']}
for fn in ('meter_alt.jsonl', 'meter_combo.jsonl'):
    for l in open(f'{B}/res/{fn}'):
        x = json.loads(l); n = os.path.basename(x['file'])[:-4]
        key = n.replace('cbx_screen_', 'cbx_').replace('voxC_screen_', 'voxC_').replace('screen_', '')
        if key in alt: alt[key]['meter'] = {'score': x['youth_score'], 'model_age': x['dnn']['dnn_age_years'], 'p_female': x['dnn']['dnn_p_female'],
                                            'child_max': x['dnn']['dnn_p_child_max'], 'minor_flag': any('MINOR' in f for f in x['flags'])}
R = {'stage': 'voice10 BUILD, recipe shift', 'pod': 'mcqzj38h4ilxc9 (taylor-voice-3), left RUNNING for the other builder', 'pod_dir': PODB,
     'kept_variants': KEEP, 'dropped_variants': {'shift_p6f83': 'fourth full build; dropped to keep 3: least male by the age model (p_female 0.54 on the montage), heard oldest by the screen (28-32), woman 3 of 3'},
     'variants': variants, 'screen_grid': scr,
     'diagnostics': {
         'judge_calibration_real_man': J.get('control: VCTK p345 real man aged 22 (partner, licensed CC BY 4.0)'),
         'extreme_grid_point_p8f77': J.get('screen montage p8f77 (pitch -8 st, formants x0.77, lines 1,5,9)'),
         'intonation_range_x06_post': J.get('diagnostic: shift_p7f86 excerpt with intonation range x0.6 (WORLD post)'),
         'less_breath_post': J.get('diagnostic: shift_p7f86 excerpt with aperiodicity ** 2.5 (less breathy, WORLD post)'),
         'vc_to_real_male_timbre_line2': J.get('diagnostic: prep smoke cbx_vc (TTS with female prosody converted by ChatterboxVC to the VCTK partner timbre), line 2'),
         'content_neutral_sentences_p8f83': J.get('diagnostic: two content-neutral sentences, shift_p8f83 refs'),
         'content_neutral_sentences_p7f86': J.get('diagnostic: two content-neutral sentences, shift_p7f86 refs'),
         'narrow_range_less_breath_refs_p7f83r75a20': J.get('screen montage p7f83r75a20 (pitch -7 st, formants x0.83, pitch range x0.75, aperiodicity ** 2.0; lines 1,5,9)'),
         'alt_engines_and_modes_screen_unjudged_except_combo': alt},
     'venice_spend_usd_this_stage': spend, 'venice_cap_for_recipe_usd': 0.40,
     'stranger_set': {'n_strangers': 57, 'male_voiced_per_prep': 30, 'added_adult_men': 19, 'gender_axis_anchors': {'male_voiced': gref['n_male_voiced_strangers'], 'female_voiced': gref['n_female_voiced_strangers']},
                      'z_rule': 'z over the 57 strangers only (her own score excluded from mean and sd)'},
     'source': 'her clean dataset (voice9/data, CC BY, Everyday Superhumans podcast 2016, Internet Archive); refs only, no source audio in any take',
     'partner_used': 'none (recipe shift); partner cosines reported for information only'}
json.dump(R, open(f'{B}/RESULTS.json', 'w'), indent=1)
print('spend', spend)
for vid, r in variants.items():
    g = r['gate1_distinct_picked10']; m = r['gate2_meter']['montage']; c = r['cheap_venice_screen']
    print(vid, r['kept'], 'F0', r['mean_f0_hz_picked10'], 'E', g['ecapa_her'], g['ecapa_her_z_strangers_only'], 'W', g['wavlm_her'], g['wavlm_her_z_strangers_only'],
          'part', g['ecapa_partner_info_only'], 'meter', m['youth_score'], m['model_age'], m['p_female'], m['minor_flag'], 'wer', r['gate6_wer']['wer_max'],
          'screen', c['gender_read'], c['could_be_teenage_boy_yes'], c['age_years'], 'measured', r['passes_measured_gates'])
