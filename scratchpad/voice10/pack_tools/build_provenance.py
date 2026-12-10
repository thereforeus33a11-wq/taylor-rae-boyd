"""Write voice10/listen/PROVENANCE.json from the round-10 records (run with python3 -I). No model names in the output."""
import datetime, hashlib, json, os, re

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
V = f'{S}/voice10'
J = json.load(open(f'{V}/judge/JUDGE.json'))
R9P = json.load(open(f'{S}/voice9/listen/PROVENANCE.json'))
D9 = json.load(open(f'{S}/voice9/data/manifest.json'))
PART = json.load(open(f'{V}/partner/PROVENANCE.json'))
BB = json.load(open(f'{V}/build_blend/RESULTS.json'))
BS = json.load(open(f'{V}/build_shift/RESULTS.json'))
L10 = json.load(open(f'{V}/lines10_him.json'))
PACKR = json.load(open(f'{V}/pack_work/pack_report.json'))
PODF = json.load(open(f'{V}/POD_FINAL.json'))
STR = json.load(open(f'{V}/strangers/STRANGERS_SUMMARY.json'))
REFS = {r['id']: r for r in D9['refs']['clips']}


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


# her performance reference per line (lines 1..10)
DRIVE = L10['drive']
PERF_BLEND = {'sunny': 'v9r_029', 'tease': 'v9r_026', 'firm': 'v9r_037', 'flare': 'v9r_002', 'bright': 'v9r_046',
              'sleepy': 'v9r_019', 'soft': 'v9r_053'}  # build_blend/pod/c10.py
REF_SHIFT = ['v9r_054', 'v9r_026', 'v9r_014', 'v9r_002', 'v9r_008', 'v9r_053', 'v9r_019', 'v9r_007', 'v9r_036',
             'v9r_041']  # build_shift/pod/bs.py
ref_blend = [PERF_BLEND[d] for d in DRIVE]

ENGINE_1 = {'what': 'open-weights text-to-speech model with voice prompting (name and version in the internal build file)',
            'licence': 'Apache-2.0',
            'mode': 'prompt continuation: the reference clip and its own words are given as the start, so the reference cadence and inflection carry over',
            'params': {'guidance': 2.0, 'steps': 10, 'output_rate_hz': 48000, 'packed_at_hz': 24000}}
ENGINE_2 = {'what': 'open-weights text-to-speech model with reference-voice conditioning and an expressiveness setting (name and version in the internal build file)',
            'licence': 'MIT', 'output_rate_hz': 24000,
            'params_per_mood_drive': json.load(open(f'{V}/build_blend/pod/drives_cbx.json'))['drives'],
            'temperature': 0.8,
            'extra_takes': '3 extra takes with the expressiveness capped at 0.7 for lines 4, 8 and 9, whose first takes jumped back to her pitch register'}
VC = {'what': 'open-weights voice-conversion model of the same family as engine 2 (re-voices speech from a target speaker prompt; name in the internal build file)',
      'licence': 'MIT'}


def ref_entry(rid):
    r = REFS[rid]
    return {'ref_id': rid, 'mood_label': r['mood'], 'source_start_s': r['source_start_s'], 'source_end_s': r['source_end_s'],
            'dur_s': r['dur_s'], 'sha256_clean_clip': r['sha256'],
            'sha256_now': sha256(r['file_local'])}


def per_line(vid):
    v = J['variants'][vid]
    wer = v['gates']['g6_words']['per_line']
    out = []
    if vid.startswith('blend'):
        pk = json.load(open(f'{V}/build_blend/{vid}/recipe.json'))['pick']['per_line']
        for i in range(10):
            p = pk[str(i)]
            out.append({'line': i + 1, 'mood': L10['moods'][i], 'text': L10['lines'][i], 'her_performance_ref': ref_blend[i],
                        'take_kept': p['take'], 'wer_judge_rerun': wer[i], 'f0_median_hz': p['f0'],
                        'file_judged': f'{V}/build_blend/{vid}/l{i}.wav'})
    else:
        pk = json.load(open(f'{V}/build_shift/{vid}/pick.json'))['best']
        for i in range(10):
            p = pk[str(i + 1)]
            out.append({'line': i + 1, 'mood': L10['moods'][i], 'text': L10['lines'][i], 'her_ref': REF_SHIFT[i],
                        'take_kept': os.path.basename(p['file']), 'wer_judge_rerun': wer[i],
                        'f0_median_hz': p['f0_median'], 'file_judged': f'{V}/build_shift/{vid}/l{i + 1:02d}.wav'})
    return out


def gates(vid):
    v = J['variants'][vid]
    g = v['gates']
    vc = v['voice_calls']
    dc = v.get('delivery_calls')
    g1 = g['g1_distinct']
    g2 = g['g2_adult']
    return {
        'eligible': v['eligible'], 'failed_gates': v['failed_gates'],
        '1_distinct': {'pass': g1['pass'],
                       'voice_id_check_1_vs_her': g1['idcheck1_vs_her'], 'voice_id_check_2_vs_her': g1['idcheck2_vs_her'],
                       'her_outlier_z_check_1': g1['her_z_idcheck1'], 'her_outlier_z_check_2': g1.get('her_z_idcheck2'),
                       'her_z_check_1_three_seeds': g1.get('her_z_idcheck1_three_seeds'),
                       'partner_blended': g1['partner_blended'],
                       'voice_id_check_1_vs_partner': g1.get('idcheck1_vs_partner'),
                       'partner_outlier_z_check_1': g1.get('partner_z_idcheck1'),
                       'voice_id_check_2_vs_partner': g1.get('idcheck2_vs_partner'),
                       'partner_outlier_z_check_2': g1.get('partner_z_idcheck2'),
                       'nearest_person_check_1': ['her' if g1['nearest_person_idcheck1'][0] == 'HER' else
                                                  'partner' if g1['nearest_person_idcheck1'][0] == 'PARTNER' else
                                                  'an anonymous stranger'] + g1['nearest_person_idcheck1'][1:],
                       'limits': {'check_1': 0.512, 'check_2': 0.96, 'z': 3.0}},
        '2_adult': {'pass': g2['pass'],
                    'meter_full': {k: g2['meter_montage'].get(k) for k in ('youth_score', 'verdict', 'model_age', 'p_female', 'possible_minor_flag')},
                    'meter_lines_1_5': {k: g2['meter_lines_1_5'].get(k) for k in ('youth_score', 'model_age', 'possible_minor_flag')},
                    'meter_lines_6_10': {k: g2['meter_lines_6_10'].get(k) for k in ('youth_score', 'model_age', 'possible_minor_flag')},
                    'meter_note': 'the meter was calibrated mostly on women; for a male voice its age and minor flag are necessary, not sufficient',
                    'judges_could_be_teen_or_minor': g2['judge_minor_calls'],
                    'heard_ages_lines_1_5': vc['lines_1_5']['age_years'], 'heard_ages_lines_6_10': vc['lines_6_10']['age_years']},
        '3_not_old_not_processed': {'pass': g['g3_not_old_not_processed']['pass'],
                                    'yes_counts_of_3_lines_1_5_and_6_10': g['g3_not_old_not_processed']['yes_counts_lines_1_5_and_6_10']},
        '4_reads_as_man': {'pass': g['g4_reads_as_man']['pass'], 'lines_1_5': g['g4_reads_as_man']['split_lines_1_5'],
                           'lines_6_10': g['g4_reads_as_man']['split_lines_6_10'], 'man_answers': g['g4_reads_as_man']['male_votes'],
                           'boy_answers': g['g4_reads_as_man']['boy_votes']},
        '5_accent': {'pass': g['g5_accent']['pass'], 'rule': g['g5_accent']['rule'],
                     'southern_0_10_calls': g['g5_accent']['southern_calls'], 'southern_mean': g['g5_accent']['southern_mean'],
                     'heard_as_real': g['g5_accent']['real_votes'], 'accent_heard': v['accent_calls'].get('accent_heard'),
                     'her_own_clip_southern_mean': g['g5_accent']['anchor_her_southern_mean'],
                     'her_own_clip_heard_as_real': g['g5_accent']['anchor_her_real_votes']},
        '6_words': {'pass': g['g6_words']['pass'], 'worst_line_wer': g['g6_words']['wer_max'],
                    'mean_wer': g['g6_words']['wer_mean'], 'limit': 0.15},
        'delivery': ({'naturalness_0_10_calls': dc['naturalness'], 'naturalness_mean': dc['naturalness_mean'],
                      'liveliness_0_10_calls': dc['liveliness'], 'liveliness_mean': dc['liveliness_mean'],
                      'mood_read_right_share': dc['emotion_correct_rate'],
                      'lines_where_most_judges_got_the_mood': dc['lines_most_judges_right']}
                     if isinstance(dc, dict) else 'not asked (judge budget; asked for the 3 most male-sounding variants only)'),
        'famous_person_named': ('1 of the answers named a well-known voice actress' if (v['accent_calls'].get('famous') or vc.get('famous_all')) else 'none'),
    }


blend_common = BB['common']
packed = {
    'Taylor_him_A_did_not_pass.mp3': ('blend_vox50f', 'A'),
    'Taylor_him_B_did_not_pass.mp3': ('blend_cbx40', 'B'),
    'Taylor_him_C_did_not_pass.mp3': ('shift_post7f86', 'C'),
}
voices = {}
for fn, (vid, letter) in packed.items():
    if vid == 'blend_vox50f':
        steps = [
            {'step': 1, 'what': 'her 20 clean mood reference clips (round 9 data, unchanged)'},
            {'step': 2, 'what': 'voice conversion of her reference clips toward the partner',
             'tool': VC, 'params': {'prompt': 'partner only: his 12 highest-pitched read sentences joined to 10 s, with a light WORLD pitch touch of +2 semitones (spectral envelope unchanged)',
                                    'speaker_vector': 'weighted mean of her and his unit speaker vectors (from 120 of his read sentences), weights her 0.5 / partner 0.5',
                                    'kept_from_her': 'her words, timing, melody and phrasing (her performance is re-voiced, not re-written)'}},
            {'step': 3, 'what': 'light timbre touch on the converted references',
             'tool': 'WORLD vocoder (pyworld 0.3.5), 5 ms frames, 24 kHz',
             'params': {'formant_scale': 1.05, 'formant_direction': 'up (a touch lighter)', 'pitch_shift_semitones': 0,
                        'why': 'smallest change found that kept both her and the partner under the outlier limit (x0.95 down moved it toward him, partner z 6.5)'}},
            {'step': 4, 'what': 'speech generation of his 10 lines from the converted, touched reference of each line mood', 'engine': ENGINE_1,
             'takes_per_line': 3},
            {'step': 5, 'what': 'take choice', 'rule': 'word error 0.15 or less and no defect first; then median pitch in the 105-140 Hz band (register guard 150 Hz); then the most natural (quality estimate)'},
            {'step': 6, 'what': 'per-line level match by the builder (one gain per line, peak guard); these are the exact files the judges heard'}]
    elif vid == 'blend_cbx40':
        steps = [
            {'step': 1, 'what': 'her 20 clean mood reference clips (round 9 data, unchanged)'},
            {'step': 2, 'what': 'voice conversion of her reference clips toward the partner',
             'tool': VC, 'params': {'prompt': 'partner only: his 12 highest-pitched read sentences joined to 10 s, with a light WORLD pitch touch of +2 semitones (spectral envelope unchanged)',
                                    'speaker_vector': 'weighted mean of her and his unit speaker vectors (from 120 of his read sentences), weights her 0.4 / partner 0.6',
                                    'kept_from_her': 'her words, timing, melody and phrasing'}},
            {'step': 3, 'what': 'light timbre touch on the converted references',
             'tool': 'WORLD vocoder (pyworld 0.3.5), 5 ms frames, 24 kHz',
             'params': {'formant_scale': 1.05, 'formant_direction': 'up (a touch lighter)', 'pitch_shift_semitones': 2.0}},
            {'step': 4, 'what': 'speech generation of his 10 lines, conditioned on the converted, touched reference of each line mood (its own speaker vectors, no pull-back to her)',
             'engine': ENGINE_2, 'takes_per_line': '3, plus 3 extra for lines 4, 8 and 9'},
            {'step': 5, 'what': 'take choice', 'rule': 'word error 0.15 or less and no defect first; then median pitch in the 105-140 Hz band (register guard 150 Hz); then the liveliest/most natural. Line 8 kept a take at 152 Hz (no take of it stayed in the band)'},
            {'step': 6, 'what': 'per-line level match by the builder (one gain per line, peak guard); these are the exact files the judges heard'}]
    else:
        steps = [
            {'step': 1, 'what': 'one of her clean mood reference clips per line (round 9 data)'},
            {'step': 2, 'what': 'timbre change of the reference clips', 'tool': 'WORLD vocoder (pyworld 0.3.5: harvest F0, CheapTrick envelope, D4C aperiodicity), 5 ms frames, 24 kHz',
             'params': {'pitch_shift_semitones': -2.0, 'formant_scale': 0.93, 'formant_direction': 'down', 'pitch_range_scale': 1.0, 'aperiodicity': 'unchanged'}},
            {'step': 3, 'what': 'speech generation of his 10 lines from the changed reference of each line', 'engine': ENGINE_1, 'takes_per_line': 3},
            {'step': 4, 'what': 'second timbre change, on the engine output', 'tool': 'WORLD vocoder (pyworld 0.3.5), 5 ms frames, 24 kHz',
             'params': {'pitch_shift_semitones': -5.0, 'formant_scale': 0.925, 'formant_direction': 'down'},
             'total': 'pitch -7 semitones, formants x0.86 (down)'},
            {'step': 5, 'what': 'take choice', 'rule': 'word error 0.15 or less; mean pitch 125-165 Hz; no inner pause over 1 s, no clipping; then the most natural (quality estimate), ties broken by less warble'},
            {'step': 6, 'what': 'per-line level match by the builder (-18 LUFS, peak at most -1 dBFS); these are the exact files the judges heard'}]
    pf = PACKR['files'][fn]
    voices[fn] = {
        'letter': letter, 'internal_id': vid, 'recipe': 'blend' if vid.startswith('blend') else 'shift',
        'passed_all_gates': False, 'failed': J['variants'][vid]['failed_gates'],
        'partner_voice_blended': vid.startswith('blend'),
        'processing': steps,
        'no_other_processing': 'no EQ, no denoise, no reverb, no pitch-range stretch, no added breath',
        'pack_steps': pf['steps'], 'pack_gain_db': pf['gain_db'], 'pack_peak_guard_applied': pf['peak_guard_applied'],
        'same_samples_as_judged_montage': pf['same_samples_as_judged_montage'],
        'speaking_pitch_median_of_lines_hz': {'blend_vox50f': 118, 'blend_cbx40': 122, 'shift_post7f86': 134}[vid],
        'lines': per_line(vid),
        'gates': gates(vid),
    }

not_in_pack = {}
for vid in ('shift_p7f86', 'shift_p8f83', 'blend_vox50'):
    not_in_pack[vid] = {'why_not_in_pack': {
        'shift_p7f86': 'shift recipe, pitch -7 st and formants x0.86 on the references only; heard as a woman 6 of 6 and robotic 2 of 3 in both halves',
        'shift_p8f83': 'shift recipe, pitch -8 st and formants x0.83; man 3 of 6 but flat: most judges got the mood on 0 of 10 lines; 1 of 3 said could be a teen in each half; meter ages up to 45 on single lines',
        'blend_vox50': 'blend recipe, her 0.5 / partner 0.5 with pitch +2 st (lighter version of A); could be a teen 3 of 3 on lines 1-5, robotic and processed 2 of 3 on lines 1-5, man 2 of 6'}[vid],
        'gates': gates(vid)}
not_in_pack['dropped_by_builders'] = {
    'shift': BS['dropped_variants'],
    'blend': {k: (v.get('why') if isinstance(v, dict) else v) for k, v in BB['dropped_or_screen_only'].items()}}

anchors = {}
for k, a in J['anchors'].items():
    vc = a.get('voice_calls', {})
    ac = a.get('accent_calls', {})
    anchors[k] = {'what': a.get('what'), 'gender_read': vc.get('gender_read'), 'heard_ages': vc.get('age_years'),
                  'could_be_teen_yes': vc.get('could_be_teen_or_minor_yes'), 'sounds_old_yes': vc.get('sounds_old_yes'),
                  'robotic_yes': vc.get('robotic_yes'),
                  'southern_0_10': ac.get('southern_us'), 'southern_mean': ac.get('southern_mean'),
                  'heard_as_real': (f"{ac.get('real_votes')} of {ac.get('n')}" if ac else 'not asked'),
                  'meter': {x: a.get('meter', {}).get(x) for x in ('youth_score', 'model_age', 'p_female', 'possible_minor_flag')}}

partner = {
    'role': PART['role'],
    'speaker': {k: PART['speaker'][k] for k in ('corpus_id', 'speaker_info_line', 'age', 'gender', 'accent', 'region', 'anonymous', 'age_evidence')},
    'corpus': {k: PART['corpus'][k] for k in ('name', 'publisher', 'landing_page', 'doi', 'archive_url', 'archive_file', 'archive_md5_listed_by_datashare', 'how_fetched')},
    'licence': {k: PART['licence'][k] for k in ('name', 'url', 'evidence', 'attribution_to_use', 'conditions')},
    'licence_files_sha256': {'README.txt': PART['licence']['readme_txt']['sha256'], 'license_text.txt': PART['licence']['license_text_txt']['sha256']},
    'files_sha256': PART['files'],
    'mic_choice': PART['mic_choice'],
    'his_audio_used': {
        'speaker_vectors': '120 of his read sentences (single sentences, 24 kHz, -20 LUFS)',
        'conversion_prompt': 'his 12 highest-pitched read sentences joined to 10 s, then a WORLD pitch touch +2 st (spectral envelope unchanged)',
        'processing_of_his_sentences': PART['partner_clips']['processing'],
        'pod_dirs': [PART['partner_clips']['pod_dir'], PART['corpus']['pod_dir']]},
    'used_in': ['Taylor_him_A_did_not_pass.mp3', 'Taylor_him_B_did_not_pass.mp3'],
    'real_man_check': J['verdict']['real_man_control'],
}

prov = {
    'title': 'Taylor voice round 10 (him): listening pack provenance',
    'built_utc': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
    'verdict': 'No built voice passed all six gates (0 eligible of 6). The pack holds the three closest misses, each labelled did not pass, for listening only. Nothing has been trained.',
    'why_none': J['verdict']['why_none'],
    'attribution': ['Source recordings: Everyday Superhumans podcast (2016), Internet Archive, CC BY.',
                    PART['licence']['attribution_to_use'] + ' (voices A and B only)'],
    'note_on_names': R9P['note_on_names'],
    'source': R9P['source'],
    'source_data_reused': 'round 9 clean dataset of her speech (69 clips, 9.42 min; pod /workspace/taylor/voice9/data, sha256 re-checked: 0 mismatches) and its 20 mood references; not re-fetched',
    'segments_used': {
        'her_references_blend_A_B': {'rule': 'per line, her reference clip for the line mood (drive)', 'by_line': ref_blend,
                                     'clips': [ref_entry(r) for r in sorted(set(ref_blend))],
                                     'also': 'all 20 references were converted; only the ones above were used for the packed lines'},
        'her_references_shift_C': {'rule': 'per line, one mood-matched reference', 'by_line': REF_SHIFT,
                                   'clips': [ref_entry(r) for r in sorted(set(REF_SHIFT))]},
        'clean_dataset_for_checks_only': {'count': 69, 'minutes': 9.42, 'use': 'her side of the distinctness check (10-clip means); not used to build the voices'},
        'excluded_time_ranges_s': R9P['segments_used']['excluded_time_ranges_s'],
    },
    'partner': partner,
    'test_lines': {'version': L10['version'], 'speaker': L10['speaker'], 'style_rules': L10['style_rules'],
                   'lines': L10['lines'], 'moods': L10['moods']},
    'voices_in_pack': voices,
    'comparison_files': {
        'Starting_point_Voice02.mp3': PACKR['files']['Starting_point_Voice02.mp3'],
        'Round9_Taylor_A_female.mp3': PACKR['files']['Round9_Taylor_A_female.mp3']},
    'anchors_judged_blind_with_the_variants': anchors,
    'not_in_pack': not_in_pack,
    'method': {
        'gate_1': 'run on the exact files in this pack: 10-clip mean vs 10-clip mean, 200 random draws, fresh embeddings, 3 seeds (1010-1012); two speaker-verification embedding models (voice-ID check 1 and 2); her and the partner outlier z computed over the strangers only (their own scores never in the mean or sd); a plain clone of her fails (check 1 0.899, z 9.0)',
        'stranger_set': {'n': STR['n_strangers'], 'male_sounding': STR['total_by_voice']['male'], 'female_sounding': STR['total_by_voice']['female'],
                         'added_this_round': f"{STR['added_men']['n']} anonymous adult men (11 from a CC0 crowd-sourced speech set, 8 from the VCTK corpus aged 21-28)",
                         'licences': STR['licences']},
        'gate_2_meter': 'our youth meter (CPU), full montage and each half; no minor flag and model age >= 20 required',
        'blind_judges': 'three different AI listening models, one call each per question set (3 calls); random clip codes, level-matched, shuffled order, gender-neutral wording ("one speaker"), told nothing about how the voices were made or the intended moods; gender and age asked separately on lines 1-5 and 6-10; accent asked once per voice on all 10 lines; delivery asked for the 3 most male-sounding voices only (budget)',
        'gate_5_rule': 'strict, fixed before results: at least 2 of 3 say the accent is real; compared with her own clip',
        'gate_6': 'speech recogniser (large multilingual model) on every line, word error rate <= 0.15 per line',
        'judge_split_note': J['verdict']['judge_split_note'],
    },
    'judge_spend_usd': {'prep': 0.0, 'build_shift': BS['venice_spend_usd_this_stage'], 'build_blend': BB['venice_usd'],
                        'judge_balance_measured': J['venice']['usd_this_stage_balance_measured'],
                        'judge_token_priced': J['venice']['usd_this_stage_token_priced'], 'pack': 0.0,
                        'total': J['venice']['usd_workflow_so_far'], 'cap': J['venice']['workflow_cap_usd'],
                        'balance_after': J['venice']['balance_after_usd']},
    'gpu': {'pod_hours_round10': PODF['pods_used_this_round']['mcqzj38h4ilxc9']['run_hours'],
            'approx_cost_usd': PODF['approx_gpu_cost_round10_usd'], 'pod_final_status': 'EXITED',
            'pod_files': '/workspace/taylor/voice10 (2.2 GB) on the network volume'},
    'files': [{'file': c['file'], 'sha256': c['sha256'], 'duration_s': c['duration_s'], 'lufs_i': c['measure']['lufs_i'],
               'true_peak_dbtp': c['measure']['true_peak_dbtp'],
               'format': f"{c['codec']} {int(c['bit_rate']) // 1000} kb/s, {c['sample_rate']} Hz, {c['channels']} ch",
               'decode_ok': True, 'not_silent': c['voiced_share'] > 0.4, 'checks_ok': c['ok']} for c in PACKR['checks']],
    'internal_records': {'pack_report': f'{V}/pack_work/pack_report.json', 'judge': f'{V}/judge/JUDGE.json',
                         'build_blend': f'{V}/build_blend/RESULTS.json', 'build_shift': f'{V}/build_shift/RESULTS.json',
                         'partner': f'{V}/partner/PROVENANCE.json', 'prep': f'{V}/PREP.json', 'pod': f'{V}/POD_FINAL.json'},
}
txt = json.dumps(prov, indent=1, ensure_ascii=False)
# builders' free text names tools: map them to the user-facing names
for a, b in [('ECAPA', 'voice-ID check 1'), ('WavLM', 'voice-ID check 2'), ('S3Gen', 'conversion'),
             ('ChatterboxVC', 'the conversion model'), ('Chatterbox', 'engine 2'), ('VoxCPM2', 'engine 1')]:
    txt = txt.replace(a, b)
# guard: no engine or embedding model names in a user file (local paths are allowed)
bad = re.findall(r'(?i)voxcpm|chatterbox|s3gen|\bt3\b|campplus|ecapa|wavlm|whisper|squim|large-v3|\bming\b|zonos|qwen|gemini|gpt|claude|hendren|fontenot|globe:|v7src',
                 txt.replace('/tmp/claude-0/-home-user-kyoko-agent/', '/tmp/'))
assert not bad, sorted(set(bad))
open(f'{V}/listen/PROVENANCE.json', 'w').write(txt)
print('written', len(txt), 'bytes')
