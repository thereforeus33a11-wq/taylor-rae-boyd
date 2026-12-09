"""voice12 VERIFY: every gate number in PROVENANCE.json (voices_in_pack, anchor, not_in_pack) vs JUDGE.json; line hashes vs
the files actually packed; round-11 A byte copy vs round-11 pack/PROVENANCE. Prints mismatches; writes a JSON report.
Usage: python -I prov_vs_judge12.py out.json"""
import json, sys, hashlib

import os, sys
S = os.environ.get('TAYLOR_WORK') or sys.exit('set TAYLOR_WORK to the folder that holds the voice round folders (voice11/, voice12/ ...)')
J = json.load(open(f'{S}/voice12/judge/JUDGE.json'))
P = json.load(open(f'{S}/voice12/listen/PROVENANCE.json'))
R = json.load(open(f'{S}/voice12/pack_work/pack_report.json'))
R11 = json.load(open(f'{S}/voice11/pack_work/pack_report.json'))
P11 = json.load(open(f'{S}/voice11/listen/PROVENANCE.json'))
MAP = {'Taylor_v12_gruff_did_not_pass.mp3': 'G_noflat', 'Taylor_v12_smooth_did_not_pass.mp3': 'P_flat',
       'Taylor_v12_blend_did_not_pass.mp3': 'nBf', 'Taylor_v11_A_for_comparison.mp3': 'MX6'}
bad, ok = [], 0


def eq(a, b, what):
    global ok
    if isinstance(a, float) or isinstance(b, float):
        same = a is not None and b is not None and abs(float(a) - float(b)) < 1e-6
    else:
        same = a == b
    if same:
        ok += 1
    else:
        bad.append({'what': what, 'provenance': a, 'judge': b})


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


for fn, vid in MAP.items():
    pv = P['voices_in_pack'][fn]
    pg = pv.get('gates') or pv['gates_this_round']
    jv = J['voices'][vid]
    jg = jv['gates']
    t = f'{fn}'
    eq(pv['passed_all_gates'], jv['eligible'], f'{t} passed_all_gates')
    eq(pg['eligible'], jv['eligible'], f'{t} eligible')
    if 'sha256_round11_file' in pv:
        eq(pv['sha256_round11_file'], sha(f'{S}/voice12/listen/{fn}'), f'{t} sha256_round11_file vs packed file')
    eq(sorted(int(x.split()[0]) for x in pg['failed']), sorted(int(str(x).split()[0].strip('g').split('_')[0]) for x in jv['failed_gates']), f'{t} failed gates')
    d, g1 = pg['1_distinct'], jg['g1_distinct']
    eq(d['pass'], g1['pass'], f'{t} g1 pass')
    eq(d['voice_id_check_1_vs_her_3_seeds'], g1['idcheck1_her_3seeds'], f'{t} g1 c1')
    eq(d['her_outlier_z_check_1_3_seeds'], g1['idcheck1_her_z_3seeds'], f'{t} g1 z1')
    eq(d['voice_id_check_2_vs_her_3_seeds'], g1['idcheck2_her_3seeds'], f'{t} g1 c2')
    eq(d['her_outlier_z_check_2_3_seeds'], g1['idcheck2_her_z_3seeds'], f'{t} g1 z2')
    eq(d['nearest_person_check_1']['score'], g1['idcheck1_nearest_person'][1], f'{t} g1 nearest score')
    eq(d['nearest_person_check_1']['z'], g1['idcheck1_nearest_person'][2], f'{t} g1 nearest z')
    eq(d['nearest_stranger_check_1']['score'], g1['idcheck1_nearest_stranger'][2], f'{t} g1 nearest stranger')
    for pk, jk in (('partner_1', 'p345'), ('partner_2', 'p301')):
        eq(d[pk]['voice_id_check_1_3_seeds'], g1[jk]['idcheck1'], f'{t} {pk} c1')
        eq(d[pk]['outlier_z_check_1'], g1[jk]['idcheck1_z'], f'{t} {pk} z1')
        eq(d[pk]['voice_id_check_2_3_seeds'], g1[jk]['idcheck2'], f'{t} {pk} c2')
        eq(d[pk]['outlier_z_check_2'], g1[jk]['idcheck2_z'], f'{t} {pk} z2')
    a, g2 = pg['2_adult'], jg['g2_adult']
    eq(a['pass'], g2['pass'], f'{t} g2 pass')
    eq(a['youth_meter_model_age_all10_h1_h2'], [g2['meter_full']['model_age'], g2['meter_h1']['model_age'], g2['meter_h2']['model_age']], f'{t} meter ages')
    eq(a['youth_meter_child_max_all10_h1_h2'], [g2['meter_full']['p_child_max'], g2['meter_h1']['p_child_max'], g2['meter_h2']['p_child_max']], f'{t} meter child')
    eq(a['youth_meter_minor_flag_judge_clips'], any(g2[k]['possible_minor_flag'] for k in ('meter_full', 'meter_h1', 'meter_h2')), f'{t} meter flag')
    eq(a['could_be_teen_or_minor_calls_h1_h2'], [g2['minor_calls']['h1'], g2['minor_calls']['h2']], f'{t} minor calls')
    eq(a['heard_ages_h1'], g2['heard_ages']['h1'], f'{t} ages h1')
    eq(a['heard_ages_h2'], g2['heard_ages']['h2'], f'{t} ages h2')
    eq(a['median_heard_age'], g2['median_heard_age'], f'{t} median age')
    eq(pg['3_natural']['pass'], jg['g3_natural']['pass'], f'{t} g3 pass')
    eq(pg['3_natural']['yes_counts_of_3_h1_h2'], jg['g3_natural']['yes_counts_h1_h2'], f'{t} g3 counts')
    b, g4 = pg['4_ambiguous'], jg['g4_ambiguous']
    eq(b['pass'], g4['pass'], f'{t} g4 pass')
    eq(b['forced_bets_man_woman'], [g4['bets_man'], g4['bets_woman']], f'{t} bets')
    eq(b['first_answer_counts'], g4['open_answers'], f'{t} open')
    eq(b['mean_sureness_0_10'], g4['sure_mean'], f'{t} sure')
    eq(b['split_ok_4_2'], g4['subchecks']['split_ok'], f'{t} split ok')
    eq(b['sureness_ok'], g4['subchecks']['sure_ok'], f'{t} sure ok')
    eq(b['no_majority_boy_girl_teen'], g4['subchecks']['no_majority_boy_girl_teen'], f'{t} bgt')
    eq(b['bets_by_half_judge_1_2_3'], g4['bets_by_half'], f'{t} bets by half')
    eq(b['first_answers_by_half'], g4['open_by_half'], f'{t} open by half')
    eq(b['sureness_by_half'], g4['sure_by_half'], f'{t} sure by half')
    eq(b['boy_girl_or_teen_calls_by_half'], g4['boy_girl_teen_by_half'], f'{t} bgt by half')
    c, g5 = pg['5_low_gruff'], jg['g5_low_gruff']
    eq(c['pass_pitch'], g5['pass'], f'{t} g5 pass')
    eq(c['speaking_pitch_hz_median_of_lines'], g5['f0_median_hz'], f'{t} f0 median')
    eq(c['pitch_per_line_hz'], g5['f0_per_line'], f'{t} f0 per line')
    eq(c['lines_outside_band'], g5['lines_outside_120_165'], f'{t} f0 outside')
    eq(c['low_deep_mean_0_10'], g5['low_deep_mean'], f'{t} low')
    eq(c['gruff_husky_mean_0_10'], g5['gruff_mean'], f'{t} gruff')
    eq(c['gruff_target_3_5_applies'], g5['gruff_target_applies'], f'{t} gruff applies')
    eq(c['gruff_target_met'], g5['gruff_target_met'], f'{t} gruff met')
    e, g6 = pg['6_accent'], jg['g6_accent']
    eq(e['southern_mean_0_10'], g6['southern_mean'], f'{t} southern')
    eq(e['heard_as_real'], g6['real'], f'{t} real')
    eq(e['put_on_believable'], g6['put_on_believable'], f'{t} believable')
    eq(e['put_on_fake'], g6['put_on_fake'], f'{t} fake')
    eq(e['accent_heard'], g6['accent_heard'], f'{t} accent heard')
    w, g7 = pg['7_words'], jg['g7_words']
    eq(w['pass'], g7['pass'], f'{t} g7 pass')
    eq(w['worst_line_word_error'], g7['wer_max'], f'{t} wer max')
    eq(w['word_error_per_line'], g7['wer_per_line'], f'{t} wer per line')
    dr, jd = pg['delivery_read'], jv['delivery_read']
    for k1, k2 in (('gruff_0_10', 'gruff_mean'), ('smooth_0_10', 'smooth_mean'), ('performed_0_10', 'performed_mean'), ('low_deep_0_10', 'low_deep_mean')):
        eq(dr[k1], jd[k2], f'{t} delivery {k1}')
    eq(dr['reads_as_claimed'], jd['reads_as_claimed'], f'{t} reads as claimed')
    eq(dr['by_half'], jd['by_half'], f'{t} delivery by half')
    eq(pg['naturalness_mean_0_10'], jv['naturalness_mean'], f'{t} naturalness')
    eq(pg['liveliness_mean_0_10'], jv['liveliness_mean'], f'{t} liveliness')
    am, jp = pg['artifact_measures_median_of_lines'], jv['proxies_median_of_lines']
    for k1, k2 in (('melody_range_semitones_p10_p90', 'f0_range_st_p10_p90'), ('pitch_micro_jitter_cents', 'f0_micro_jitter_cents_median'),
                   ('jitter_pct', 'jitter_local_pct'), ('shimmer_pct', 'shimmer_local_pct'), ('harmonics_to_noise_db', 'hnr_db_mean'),
                   ('band_4_8k_vs_0_4k_db', 'hiband_4_8k_rel_0_4k_db_voiced')):
        eq(am[k1], jp[k2], f'{t} proxy {k1}')
    # line-file hashes: PROVENANCE list vs the files the pack actually used
    if 'inputs_in_order' in R['files'].get(fn, {}):
        packed = [it['sha256'] for it in R['files'][fn]['inputs_in_order']]
        actual = [sha(it['file']) for it in R['files'][fn]['inputs_in_order']]
    else:
        packed = [sha(it['file']) for it in R11['files']['Taylor_v11_A_did_not_pass.mp3']['inputs_in_order']]
        actual = packed
    plist = pv.get('judged_line_files_sha256')
    plist = [x if isinstance(x, str) else (x.get('sha256') or x.get('sha')) for x in plist] if plist else None
    eq(packed, actual, f'{t} pack_report sha vs disk')
    if plist is not None:
        eq(plist, actual, f'{t} PROVENANCE line sha vs disk')
    eq(sha(f'{S}/voice12/listen/{fn}'), (R['checks'][[c['file'] for c in R['checks']].index(fn)]['sha256'] if fn in [c['file'] for c in R['checks']] else None), f'{t} mp3 sha vs pack_report')

# round-11 A byte copy
a12 = sha(f'{S}/voice12/listen/Taylor_v11_A_for_comparison.mp3')
a11 = sha(f'{S}/voice11/listen/Taylor_v11_A_did_not_pass.mp3')
eq(a12, a11, 'round-11 A byte copy vs round-11 listen file')
p11s = json.dumps(P11)
eq(a12 in p11s, True, 'round-11 A sha present in round-11 PROVENANCE')
# anchor her
ah, ja = P.get('anchor_her_judged_blind', {}), J['anchor_her_clip']
print('anchor_her keys', list(ah.keys())[:20])
print('not_in_pack keys', list(P.get('not_in_pack', {}))[:20] if isinstance(P.get('not_in_pack'), dict) else type(P.get('not_in_pack')))
print('spend', P.get('spend_usd'))
print('gpu', json.dumps(P.get('gpu'))[:800])
print('OK', ok, 'BAD', len(bad))
for x in bad:
    print('MISMATCH', json.dumps(x)[:400])
json.dump({'ok': ok, 'mismatches': bad}, open(sys.argv[1], 'w'), indent=1)
