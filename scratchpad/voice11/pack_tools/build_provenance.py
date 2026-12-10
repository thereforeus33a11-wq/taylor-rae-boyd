"""Write voice11/listen/PROVENANCE.json from the round's records (python3 -I; json/hashlib only).
User-facing: no model identifiers, no local paths, neutral variant labels (A, B, C; others X1-X9; round10_A)."""
import datetime, hashlib, json, re

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
V = f'{S}/voice11'
J = json.load(open(f'{V}/judge/JUDGE.json'))
PR = json.load(open(f'{V}/pack_work/pack_report.json'))
P10 = json.load(open(f'{S}/voice10/listen/PROVENANCE.json'))
P2 = json.load(open(f'{V}/partner2/PROVENANCE.json'))
L10 = json.load(open(f'{V}/lines10_him.json'))
M9 = json.load(open(f'{S}/voice9/data/manifest.json'))
G1 = json.load(open(f'{V}/judge/res/g1.json'))

LABEL = {'MX6': 'A', 'MX8': 'B', 'r10_C': 'C', 'r10_A': 'round10_A',
         'lhC2_q3f97': 'X1', 'lhC_q3f94': 'X2', 'lhC4_q3f97': 'X3', 'MX7': 'X4', 'lhC3_q3f97': 'X5',
         'MX2': 'X6', 'MX3': 'X7', 'lhC2_q2f97': 'X8', 'lhC_q2f94': 'X9'}
GATE_NAME = {'g1_distinct': '1 distinct', 'g2_adult': '2 adult', 'g3_natural': '3 natural', 'g4_ambiguous': '4 ambiguous',
             'g5_low_gruff': '5 low (pitch)', 'g6_accent': '6 accent', 'g7_words': '7 words'}


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def who(x):
    return {'HER': 'her (the source speaker)', 'P345': 'partner 1', 'P301': 'partner 2'}.get(x, 'a stranger')


def gates(vid):
    v = J['voices'][vid]; g = v['gates']
    a, b, c, d, e, f, w = (g[k] for k in ('g1_distinct', 'g2_adult', 'g3_natural', 'g4_ambiguous', 'g5_low_gruff',
                                          'g6_accent', 'g7_words'))
    np_ = a['idcheck1_nearest_person']; ns = a['idcheck1_nearest_stranger']
    g1 = {'pass': a['pass'],
          'voice_id_check_1_vs_her_3_seeds': a['idcheck1_her_3seeds'], 'limit_check_1': 0.512,
          'her_outlier_z_check_1_3_seeds': a['idcheck1_her_z_3seeds'], 'limit_z': 3.0,
          'voice_id_check_2_vs_her_3_seeds': a['idcheck2_her_3seeds'], 'limit_check_2': 0.96,
          'her_outlier_z_check_2_3_seeds': a['idcheck2_her_z_3seeds'],
          'nearest_person_check_1': {'who': who(np_[0]), 'score': np_[1], 'z': np_[2]},
          'nearest_stranger_check_1': {'voice_read': ns[1], 'score': ns[2], 'z': ns[3]},
          'partners_blended': ['partner 1' if p == 'p345' else 'partner 2' for p in a['partners_blended']]}
    for key, name in (('p345', 'partner_1'), ('p301', 'partner_2')):
        if key in a:
            g1[name + ('' if key in a['partners_blended'] else '_not_blended_for_reference')] = {
                'voice_id_check_1_3_seeds': a[key]['idcheck1'], 'outlier_z_check_1': a[key]['idcheck1_z'],
                'voice_id_check_2_3_seeds': a[key]['idcheck2'], 'outlier_z_check_2': a[key]['idcheck2_z']}
    g2 = {'pass': b['pass'],
          'youth_meter_model_age_all10_h1_h2': [b[m]['model_age'] for m in ('meter_full', 'meter_h1', 'meter_h2')],
          'youth_meter_child_max_all10_h1_h2': [b[m]['p_child_max'] for m in ('meter_full', 'meter_h1', 'meter_h2')],
          'youth_meter_minor_flag_judge_clips': any(b[m]['possible_minor_flag'] for m in ('meter_full', 'meter_h1', 'meter_h2')),
          'builder_meter_flag': b.get('builder_meter_flag', False),
          'could_be_teen_or_minor_calls_h1_h2': [b['minor_calls']['h1'], b['minor_calls']['h2']],
          'heard_ages_h1': b['heard_ages']['h1'], 'heard_ages_h2': b['heard_ages']['h2'],
          'median_heard_age': b['median_heard_age']}
    g3 = {'pass': c['pass'], 'yes_counts_of_3_h1_h2': c['yes_counts_h1_h2']}
    g4 = {'pass': d['pass'], 'forced_bets_man_woman': [d['bets_man'], d['bets_woman']], 'split_ok_4_2': d['split_ok'],
          'first_answer_counts': d['open_answers'], 'mean_sureness_0_10': d['sure_mean'], 'limit_sureness': 6.5,
          'sureness_ok': d['sure_ok'], 'bets_by_half_judge_1_2_3': d['bets_by_half'], 'sureness_by_half': d['sure_by_half'],
          'boy_girl_or_teen_calls_by_half': d['boy_girl_teen_by_half']}
    g5 = {'pass_pitch': e['pass'], 'speaking_pitch_hz_median_of_lines': e['f0_median_hz'], 'band_hz': [120, 165],
          'pitch_per_line_hz': e['f0_per_line'], 'low_deep_mean_0_10': e['low_deep_mean'], 'gruff_husky_mean_0_10': e['gruff_mean'],
          'targets': {'low_deep': 5.0, 'gruff_husky': 3.5}, 'targets_met': e['target_met'],
          'low_deep_by_half': e['low_deep_by_half'], 'gruff_by_half': e['gruff_by_half']}
    g6 = {'southern_mean_0_10': f['southern_mean'], 'southern_by_half': f['southern_by_half'], 'heard_as_real': f['real'],
          'accent_heard': f['accent_heard'], 'her_own_clip': {'southern_mean': 1.67, 'heard_as_real': '3 of 3'}}
    g7 = {'pass': w['pass'], 'worst_line_word_error': w['wer_max'], 'limit': 0.15, 'word_error_per_line': w['wer_per_line']}
    return {'eligible': v['eligible'], 'failed': [GATE_NAME[x] for x in v['failed_gates']],
            'judged_calls': v['judged_calls'], 'complete': v['complete'],
            '1_distinct': g1, '2_adult': g2, '3_natural': g3, '4_ambiguous': g4, '5_low_gruff': g5, '6_accent': g6,
            '7_words': g7, 'naturalness_mean_0_10': v.get('naturalness_mean'), 'liveliness_mean_0_10': v.get('liveliness_mean'),
            'famous_person_named': v.get('famous') or 'none',
            'listener_one_liners': v.get('one_lines')}


# ---------- her reference clips
refs = {c['id']: c for c in M9['refs']['clips']}


def seg(ids):
    out = []
    for rid in sorted(set(ids)):
        c = refs[rid]
        now = sha256(f'{S}/voice9/data/refs/{rid}.wav')
        out.append({'ref_id': rid, 'mood_label': c['mood'], 'source_start_s': c['source_start_s'],
                    'source_end_s': c['source_end_s'], 'dur_s': c['dur_s'], 'sha256_clean_clip': c['sha256'],
                    'sha256_now': now, 'unchanged': now == c['sha256']})
    return out


PERF_G = {'sunny': 'v9r_054', 'tease': 'v9r_026', 'firm': 'v9r_033', 'flare': 'v9r_002', 'bright': 'v9r_008',
          'sleepy': 'v9r_044', 'soft': 'v9r_053'}
AB_REFS = [PERF_G[dv] for dv in L10['drive']]
C_REFS = P10['segments_used']['her_references_shift_C']['by_line']

# ---------- per-line tables
def lines_mix(vid):
    pk = json.load(open(f'{V}/build_mix/{vid}/pick.json'))['pick']
    e = J['voices'][vid]['gates']
    out = []
    for i in range(10):
        t = pk[str(i)]['take']; k = int(re.search(r'_t(\d)\.wav$', t).group(1))
        out.append({'line': i + 1, 'mood': L10['moods'][i], 'text': L10['lines'][i], 'her_ref': AB_REFS[i],
                    'take_kept': f'take {k + 1} of 3', 'word_error_judge_rerun': e['g7_words']['wer_per_line'][i],
                    'pitch_hz_judge_rerun': e['g5_low_gruff']['f0_per_line'][i]})
    return out


def lines_c():
    old = P10['voices_in_pack']['Taylor_him_C_did_not_pass.mp3']['lines']
    e = J['voices']['r10_C']['gates']
    out = []
    for i, l in enumerate(old):
        k = int(re.search(r'_t(\d)\.wav$', l['take_kept']).group(1))
        out.append({'line': i + 1, 'mood': l['mood'], 'text': l['text'], 'her_ref': l['her_ref'],
                    'take_kept': f'take {k + 1} of 3', 'word_error_judge_rerun': e['g7_words']['wer_per_line'][i],
                    'pitch_hz_judge_rerun': e['g5_low_gruff']['f0_per_line'][i]})
    return out


VC_ENGINE = {'what': 'open-weights voice-conversion engine (re-voices speech from a target speaker prompt and speaker vector)',
             'licence': 'MIT'}
TTS_ENGINE = {'what': 'open-weights speech engine with voice prompting', 'licence': 'Apache-2.0'}
VOCODER = 'WORLD signal-processing vocoder (pitch, spectral envelope, aperiodicity; no learned model), 5 ms frames, 24 kHz'


def mix_processing(vid):
    r = json.load(open(f'{V}/build_mix/{vid}/recipe.json'))
    w = r['world_on_refs']
    target = 145 if w['pitch_st'] >= 4.0 else 130
    return [
        {'step': 1, 'what': "her 20 clean mood reference clips (round 9 data, unchanged); per line one clip chosen by mood, "
                            "with three moods moved to her huskiest clips (husky ranking from the prep stage) and the bright mood "
                            "moved to a clip that did not jump into her register"},
        {'step': 2, 'what': 'voice conversion of her 20 reference clips toward a three-way speaker mix',
         'tool': VC_ENGINE,
         'params': {'speaker_vector': 'weighted mean of three unit speaker vectors: her 0.50, partner 1 (man, 22) 0.25, partner 2 (woman, 23, North Carolina) 0.25, re-normalised',
                    'prompt': "partner 1's 12 highest-pitched read sentences joined to 10 s with a +2 semitone vocoder pitch touch (round 10 A's prompt)",
                    'kept_from_her': 'her words, timing, melody and phrasing (her performance is re-voiced, not re-written)'}},
        {'step': 3, 'what': 'light vocoder touch on the converted references',
         'tool': VOCODER,
         'params': {'pitch_shift_semitones': w['pitch_st'],
                    'pitch_rule': f'one shift for the whole set, from the set median (about 108 Hz) toward {target} Hz, capped at 4.5 semitones'
                                  + (' (cap reached)' if w['pitch_st'] >= 4.5 else ''),
                    'formant_scale': w['formant'], 'pitch_range_scale': 1.0, 'aperiodicity': 'unchanged'}},
        {'step': 4, 'what': 'speech generation of his 10 lines from the converted reference of each line mood',
         'engine': dict(TTS_ENGINE, mode='prompt continuation: the reference clip and its own words are given as the start, so the reference cadence and inflection carry over',
                        params={'guidance': 2.0, 'steps': 10, 'packed_at_hz': 24000}),
         'takes_per_line': 3},
        {'step': 5, 'what': 'take choice',
         'rule': 'word error 0.15 or less and no defect first (pitch outside 90-170 Hz, clipping, long pause, warble); then median pitch in 125-150 Hz; then the most natural (quality estimate)'},
        {'step': 6, 'what': 'per-line level match by the builder (-20 LUFS, peak at most -1 dBFS); these are the exact files the judges heard'}]


def pack_steps(fn):
    return PR['files'][fn]['steps']


now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
c10 = P10['voices_in_pack']['Taylor_him_C_did_not_pass.mp3']

prov = {
 'title': 'Taylor voice round 11 (low, gruff, androgynous Southern): listening pack provenance',
 'built_utc': now,
 'user_request': "8 Dec: an androgynous voice, or a lower gruff voice that could be a Southern woman but you can't tell",
 'verdict': 'No voice passed every gate (0 eligible of 13 candidates; 9 fully judged, 4 partly judged because of the judging budget). '
            "The pack holds the judge's three closest misses, each labelled did not pass, for listening only. Nothing has been trained.",
 'why_none': 'Gate 4 (ambiguous) fails for all 9 fully judged voices on sureness: the listeners were sure (mean 8.5-9.5 of 10, limit 6.5) '
             'but disagreed with each other. Judge 2 bet "man" on every fully judged built half (18 of 18); judges 1 and 3 bet "woman" on 31 of 36. '
             'Only 2 of 54 first answers were "can\'t tell". 8 of 9 also fail gate 3 (2 of 3 heard robotic or processed in at least one half). '
             'No voice reached the low/gruff target (low 2.8-4.5 of 10, target 5; gruff 1.7-3.5, target 3.5).',
 'attribution': [
     'Source recordings: Everyday Superhumans podcast (2016), Internet Archive, CC BY.',
     'Partner voice: VCTK Corpus (CC BY 4.0), modified. Contains speech from the CSTR VCTK Corpus (version 0.92), Christophe Veaux, '
     'Junichi Yamagishi, Kirsten MacDonald, Centre for Speech Technology Research, University of Edinburgh, '
     'https://doi.org/10.7488/ds/2645, licensed CC BY 4.0. Modified. (voices A and B only)'],
 'note_on_names': 'The source speaker is a real private person and is not named in this pack; the archive item id and file name are kept '
                  'only in the internal data manifest. No model identifiers or local paths appear in this file; engines are described generically.',
 'source': P10['source'],
 'source_data_reused': 'round 9 clean dataset of her speech (69 clips, 9.42 min; sha256 re-checked on the GPU server this round: 0 mismatches) '
                       'and its 20 mood reference clips; not re-fetched',
 'segments_used': {
     'her_references_A_B': {'rule': 'per line, her reference clip for the line mood', 'by_line': AB_REFS, 'clips': seg(AB_REFS),
                            'also': 'all 20 references were converted; only the ones above were used for the packed lines'},
     'her_references_C': {'rule': 'per line, one mood-matched reference (round 10, unchanged)', 'by_line': C_REFS, 'clips': seg(C_REFS)}},
 'partners': {
     'partner_1': {
         'role': 'timbre partner (voice quality only), used in A and B at weight 0.25 and as the conversion prompt; the same distinctness bounds apply against him',
         'speaker': P10['partner']['speaker'],
         'corpus': {k: P10['partner']['corpus'][k] for k in ('name', 'publisher', 'landing_page', 'doi', 'archive_url', 'archive_file',
                                                              'archive_md5_listed_by_datashare', 'how_fetched')},
         'licence': P10['partner']['licence'],
         'licence_files_sha256': P10['partner']['licence_files_sha256'],
         'files_sha256': {k: v for k, v in P10['partner']['files_sha256'].items() if 'local' not in k and 'pod' not in k},
         'mic': 'mic2',
         'verified': 'round 10 (speaker-info.txt from the archive itself); not re-fetched this round'},
     'partner_2': {
         'role': 'second timbre partner (voice quality only), used in A and B at weight 0.25 in the speaker vector; not used as a prompt; the same distinctness bounds apply against her',
         'speaker': P2['speaker'],
         'why_chosen': {k: P2['why_chosen'][k] for k in ('screen', 'rule', 'result', 'pick', 'honest_read')},
         'corpus': {k: v for k, v in P2['corpus'].items() if 'local' not in k and 'pod' not in k},
         'licence': P2['licence'],
         'partner_clips': {'mic': 'mic2', 'sr': 24000, 'n_sentences': P2['partner_clips']['n_sentences'],
                           'processing': P2['partner_clips']['processing'],
                           'clips_sha256': {c['id']: c['sha256'] for c in P2['partner_clips']['clips']}},
         'youth_meter_note': 'the youth meter put her own read speech at 19-21 years (listed age 23; no minor flag), so her weight was kept low and every blend was metered'}},
 'test_lines': {'version': L10['version'], 'speaker': L10['speaker'], 'style_rules': L10['style_rules'], 'lines': L10['lines'],
                'moods': L10['moods']},
 'voices_in_pack': {
     'Taylor_v11_A_did_not_pass.mp3': {
         'letter': 'A', 'recipe': 'mix: her performance re-voiced with a three-way voice mix (her 50 %, partner 1 25 %, partner 2 25 %), raised to about 145 Hz, formants x1.02',
         'passed_all_gates': False, 'partner_voices_blended': True, 'processing': mix_processing('MX6'),
         'no_other_processing': 'no EQ, no denoise, no reverb, no pitch-range stretch, no added breath',
         'pack_steps': pack_steps('Taylor_v11_A_did_not_pass.mp3'),
         'judged_line_files_sha256': [l['sha256'] for l in PR['files']['Taylor_v11_A_did_not_pass.mp3']['inputs_in_order']],
         'gates': gates('MX6'), 'lines': lines_mix('MX6')},
     'Taylor_v11_B_did_not_pass.mp3': {
         'letter': 'B', 'recipe': 'mix: as A, but raised only to about 130 Hz and formants unchanged (x1.00)',
         'passed_all_gates': False, 'partner_voices_blended': True, 'processing': mix_processing('MX8'),
         'no_other_processing': 'no EQ, no denoise, no reverb, no pitch-range stretch, no added breath',
         'pack_steps': pack_steps('Taylor_v11_B_did_not_pass.mp3'),
         'judged_line_files_sha256': [l['sha256'] for l in PR['files']['Taylor_v11_B_did_not_pass.mp3']['inputs_in_order']],
         'gates': gates('MX8'), 'lines': lines_mix('MX8')},
     'Taylor_v11_C_did_not_pass.mp3': {
         'letter': 'C', 'recipe': "round 10's C, unchanged: her voice alone, 7 semitones lower, formants about 14 % lower; re-judged blind this round",
         'passed_all_gates': False, 'partner_voices_blended': False,
         'processing': [dict(s, engine=dict(TTS_ENGINE, mode=s['engine']['mode'], params=s['engine']['params'])) if 'engine' in s
                        else dict(s, tool=VOCODER) if 'tool' in s
                        else s for s in c10['processing']],
         'no_other_processing': c10['no_other_processing'],
         'pack_steps': ['round 10 MP3 reused: stream copy (no decode, no re-encode), old tags removed, new title and album tags; '
                        'decodes to exactly the same samples as the round 10 file',
                        'round 10 pack steps: ' + '; '.join(c10['pack_steps'])],
         'reused_round10_file_sha256': PR['files']['Taylor_v11_C_did_not_pass.mp3']['reused_sha256'],
         'gates': gates('r10_C'), 'lines': lines_c()}},
 'comparison_files': {'Starting_point_Voice02.mp3': {'what': 'byte copy of lineup Voice 02 (her own speech, the source you chose); no processing in this stage',
                                                     'sha256': 'a4b7cf73b3dfd811dc19c368228305ce764600db1c35a0fd01713ac5041f82b6'}},
 'anchor_her_judged_blind': {'what': 'her own speech (lineup Voice 02), judged blind with the voices',
                             'first_answer': J['anchor_her']['stats']['open'], 'sureness': J['anchor_her']['stats']['sure'],
                             'heard_ages': J['anchor_her']['stats']['age'], 'low_deep_mean': J['anchor_her']['low_deep_mean'],
                             'gruff_mean': J['anchor_her']['gruff_mean'], 'southern_mean': J['anchor_her']['southern_mean'],
                             'heard_as_real': J['anchor_her']['real'], 'accent_heard': J['anchor_her']['stats']['accent_heard'],
                             'naturalness': J['anchor_her']['stats']['naturalness'],
                             'youth_meter': {k: J['anchor_her']['meter'][k] for k in ('model_age', 'p_female', 'possible_minor_flag')},
                             'speaking_pitch_hz': 'about 200'},
 'not_in_pack': {},
 'ranking': {'near_miss_order': [LABEL[x] for x in J['near_miss_ranked']],
             'rule': 'fewest gates missed, then most ambiguous (bets closest to 3-3, then lowest sureness), then most natural',
             'strict_ambiguity_first_order': [LABEL[x] for x in J['near_miss_ranked_same_way_as_eligible']]},
 'method': {
     'gate_1': 'fresh speaker embeddings for every judged file; two speaker-verification embedding models (voice-ID check 1 and 2); '
               '10-clip mean vs 10-clip mean, 200 random draws, 3 new seeds; her and each partner outlier z computed over the strangers only '
               '(their own scores never in the mean or sd); the same bounds apply to every partner blended into a voice; '
               'control: a plain clone of her fails (check 1 0.90, z 8.97)',
     'stranger_set': {'n': G1['n_strangers'], 'voice_reads': G1['stranger_voice_reads'],
                      'by_metadata': '38 women, 19 men', 'licences': P10['method']['stranger_set']['licences']},
     'gate_2': 'youth meter (built on women\'s voices; a guide, not a verdict) on the exact judge clips (all 10 lines, lines 1-5, lines 6-10) '
               'plus the builders\' own runs on the same samples; listener teen/boy/girl/age questions per half',
     'gate_5_and_7': 'pitch: median of voiced frames per line (10 ms autocorrelation), median over the 10 lines; words: a speech recogniser '
                     '(large multilingual model) on every line, dialect spellings normalised',
     'listeners': J['method']['listeners'],
     'questions': J['method']['questions'],
     'gate_rules': {'1 distinct': 'check 1 < 0.512, check 2 < 0.960, her outlier z <= 3 (strangers only), on 3 seeds; same for each partner blended',
                    '2 adult': 'no meter minor flag and meter age >= 20; in each half fewer than 2 of 3 teen/minor calls; median heard age >= 22',
                    '3 natural': 'in each half fewer than 2 of 3 say robotic, processed, old, or heavy distracting rasp',
                    '4 ambiguous': 'forced bets no more lopsided than 4-2; mean sureness <= 6.5; no majority boy, girl or teen in either half',
                    '5 low and gruff': 'median pitch 120-165 Hz (hard); low/deep mean >= 5 and gruff mean >= 3.5 (target, reported)',
                    '6 accent': 'Southern 0-10 and real vs put-on, compared with her own clip (reported, used for ranking)',
                    '7 words': 'word error <= 0.15 on every line'},
     'budget_handling': 'the first judging run was stopped at 0.93 USD when it showed 0.083 USD per voice-half, over budget for all 13; '
                        'the 9 priority voices (both round 10 baselines, the builders\' 6 kept voices, and X3 which needed one more call) '
                        'were completed; X6, X7, X8 and X9 stay partly judged'},
 'judge_spend_usd': {'prep': 0.0, 'build_lowher': 0.3316, 'build_mix': 0.2781, 'judge_token_priced': 1.7825,
                     'judge_balance_drop_same_window': 2.0605,
                     'judge_note': 'the balance drop also covers another job spending on images and up to 6 calls cut off when the first judge run was stopped (not logged); at most about 1.95 USD for the judge stage if all were billed',
                     'pack': 0.0, 'total_logged': 2.3922, 'cap': 3.0, 'balance_after_judge': 41.99},
 'gpu': {},
 'files': [],
 'note_on_internal_labels': 'A, B and C are the packed voices; round10_A is round 10\'s A re-judged; X1-X9 are other voices built and judged this round. '
                            'Engines: "speech engine" (open-weights, Apache-2.0) and "voice-conversion engine" (open-weights, MIT); the exact builds '
                            'are recorded only in the internal build files.'}

# not in pack
for vid in J['near_miss_ranked'] + J['not_fully_judged']:
    if vid in ('MX6', 'MX8', 'r10_C'):
        continue
    lab = LABEL[vid]
    if vid in J['voices'] and J['voices'][vid].get('complete'):
        g = gates(vid)
        short = {'failed': g['failed'], 'bets_man_woman': g['4_ambiguous']['forced_bets_man_woman'],
                 'mean_sureness': g['4_ambiguous']['mean_sureness_0_10'],
                 'pitch_hz': g['5_low_gruff']['speaking_pitch_hz_median_of_lines'],
                 'low_deep_gruff': [g['5_low_gruff']['low_deep_mean_0_10'], g['5_low_gruff']['gruff_husky_mean_0_10']],
                 'southern_real': [g['6_accent']['southern_mean_0_10'], g['6_accent']['heard_as_real']],
                 'natural_lively': [g['naturalness_mean_0_10'], g['liveliness_mean_0_10']],
                 'her_check_1_and_z': [g['1_distinct']['voice_id_check_1_vs_her_3_seeds'][0], g['1_distinct']['her_outlier_z_check_1_3_seeds'][0]],
                 'worst_word_error': g['7_words']['worst_line_word_error']}
    else:
        short = {'judged': 'partly', 'determined': J['not_fully_judged_detail'][vid]['determined']}
    if vid == 'r10_A':
        what = "round 10's A (her performance re-voiced, half her and half partner 1, formants +5 %)"
    elif vid.startswith('MX'):
        r = json.load(open(f'{V}/build_mix/RESULTS.json'))['variants'][vid]
        w = r['world_on_refs']
        what = (f"mix like A and B: her 0.5, partner 1 0.25, partner 2 0.25; references raised {w['pitch_st']} semitones, formants x{w['formant']}"
                + (', extra breathiness 0.2 on the references' if w.get('breath_H') else ''))
    else:
        r = json.load(open(f'{V}/build_lowher/RESULTS.json'))['variants'][vid]
        m = re.search(r'pitch -(\d) st, formants x([\d.]*\d) \(pitch range kept\).*?output: pitch -(\d) st, formants x([\d.]*\d)', r['change_applied'])
        what = ('her voice alone: references lowered %s semitones (formants x%s), the speech engine guided by a short style note ("%s") '
                'instead of continuing her clip, then the output lowered %s semitones (formants x%s)' % (m.group(1), m.group(2), r['style_note'],
                                                                                                    m.group(3), m.group(4)))
    prov['not_in_pack'][lab] = dict(what=what, **short)
if J['near_miss_ranked'] != ['MX6', 'MX8', 'r10_C', 'lhC2_q3f97', 'lhC_q3f94', 'lhC4_q3f97', 'MX7', 'lhC3_q3f97', 'r10_A']:
    raise SystemExit('ranking changed')

pf = json.load(open(f'{V}/POD_FINAL.json'))['pods_used_this_round']['8qzmd1xtpmuebs']
prov['gpu'] = {'pod_hours_round11': pf['run_hours'], 'approx_cost_usd': pf['approx_cost_usd'], 'pod_final_status': 'EXITED',
               'note': 'one GPU server, created on request this round and stopped (not deleted) after judging; its working files stay on the network volume'}
for c in PR['checks']:
    prov['files'].append({'file': c['file'], 'sha256': c['sha256'], 'bytes': c['bytes'], 'duration_s': c['duration_s'],
                          'lufs_i': c['measure']['lufs_i'], 'true_peak_dbtp': c['measure']['true_peak_dbtp'],
                          'format': 'mp3 %d kb/s, %s Hz, %d ch' % (round(int(c['bit_rate']) / 1000), c['sample_rate'], c['channels']),
                          'decode_ok': True, 'not_silent': c['voiced_share'] > 0.4, 'under_7_mb': c['bytes'] < 7 * 1024 * 1024,
                          'checks_ok': c['ok']})
prov['files'].append({'file': 'ALL_V11_timestamps.txt', 'sha256': sha256(f'{V}/listen/ALL_V11_timestamps.txt')})

txt = json.dumps(prov, indent=1, ensure_ascii=False)
bad = [w for w in ('/tmp/', '/workspace', 'scratchpad', 'Chatterbox', 'chatterbox', 'VoxCPM', 'voxcpm', 'Whisper', 'whisper', 'ECAPA',
                   'ecapa', 'WavLM', 'wavlm', 'pyworld', 'speechbrain', 'globe:', 'MX6', 'MX8', 'lhC', 'Fontenot', 'AshleyF', 'CAMPPlus',
                   'S3Gen', 'faster-whisper', 'large-v3') if w in txt]
if bad:
    raise SystemExit('forbidden strings: %s' % bad)
open(f'{V}/listen/PROVENANCE.json', 'w').write(txt + '\n')
print('ok', len(txt), 'bytes;', 'not_in_pack', list(prov['not_in_pack']))
