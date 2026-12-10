"""Write voice9/listen/PROVENANCE.json from the stage files (no model identifiers, does not name the source speaker)."""
import hashlib, json, os
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
V = f'{S}/voice9'
man = json.load(open(f'{V}/data/manifest.json'))
var = json.load(open(f'{V}/build_light/light_d85_U/variant.json'))
refmeta = json.load(open(f'{V}/build_light/res/meta/refs_d85p10.json'))
takes = json.load(open(f'{V}/build_light/res/meta/takes_d85p10.json'))
judge = json.load(open(f'{V}/judge/JUDGE.json'))
pack = json.load(open(f'{V}/pack_work/pack_report.json'))
podf = json.load(open(f'{V}/POD_FINAL.json'))
L10 = json.load(open(f'{V}/build_light/pod/lines10.json'))

LINE_REF = ['v9r_029', 'v9r_026', 'v9r_014', 'v9r_002', 'v9r_008', 'v9r_053', 'v9r_046', 'v9r_007', 'v9r_036', 'v9r_041']
clips = {c['id']: c for c in man['refs']['clips']}


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def clean(x):
    for a, b in [('(large-v3 speech recogniser)', '(speech recogniser)'), ('ECAPA embeddings', 'Speaker embeddings'),
                 ('whole-clip ECAPA', 'whole-clip speaker check'), ('ECAPA', 'speaker-embedding')]:
        x = x.replace(a, b)
    return x


refs = []
for rid in sorted(set(LINE_REF)):
    c = clips[rid]
    refs.append({'ref_id': rid, 'mood_label': c['mood'],
                 'used_for_lines': [i + 1 for i, r in enumerate(LINE_REF) if r == rid],
                 'source_start_s': c['source_start_s'], 'source_end_s': c['source_end_s'], 'dur_s': c['dur_s'],
                 'sha256_clean_clip': c['sha256'],
                 'changed_clip_location': '/workspace/taylor/voice9/build_light/refs/d85p10/' + rid + '.wav (pod volume)',
                 'f0_median_before_hz': refmeta['refs'][rid]['f0_before'],
                 'f0_median_after_hz': refmeta['refs'][rid]['f0_after'],
                 'voice_id_check_vs_her_centroid': c['ecapa_cos_her'],
                 'voice_id_check_vs_female_cohost': c['ecapa_cos_cohost_female'],
                 'voice_id_check_vs_male_host': c['ecapa_cos_host_male'],
                 'music_tag_max': c['tagger_music_max'], 'laughter_tag_max': c['tagger_laughter_max']})

line_rows = []
for i in range(10):
    l = var['lines'][str(i + 1)]
    tk = takes[l['take'][:-4]]
    line_rows.append({'line': i + 1, 'mood': L10['moods'][i], 'text': L10['lines'][i], 'reference_clip': LINE_REF[i],
                      'take_kept': f"{l['take'][:-4]} (take {tk['take'] + 1} of 3)", 'seed': tk['seed'],
                      'wer': l['wer'], 'f0_median_hz': l['f0_median'], 'youth_score': l['youth_score'],
                      'local_file': f'{V}/build_light/light_d85_U/l{i + 1:02d}.wav',
                      'sha256': sha256(f'{V}/build_light/light_d85_U/l{i + 1:02d}.wav')})

jv = judge['variants']['light_d85_U']
g = jv['gates']
anc = judge['anchors']

prov = {
    'title': 'Taylor voice round 9: listening pack provenance',
    'built_utc': pack['built_utc'],
    'attribution': 'Source recordings: Everyday Superhumans podcast (2016), Internet Archive, CC BY.',
    'note_on_names': 'The source speaker is a real private person and is not named in this pack. The Internet Archive item id, '
                     'its URL and the original file name are kept in the internal data manifest '
                     f'({V}/data/manifest.json). No model identifiers appear in this file; the exact engine build is in the '
                     f'internal build file ({V}/build_light/light_d85_U/variant.json).',
    'source': {
        'what': 'one episode of the Everyday Superhumans podcast (Houma, Louisiana), published 2016-05-14 on the Internet Archive',
        'audio': 'MP3, 44.1 kHz stereo, 128 kb/s, 2154.97 s',
        'sha256': man['source']['sha256'],
        'checksums_match_archive_metadata': man['source']['ia_md5_sha1_match'],
        'licence': 'CC BY 3.0 on the archive item; the show notes say CC BY 4.0: "use our podcast as you please as long as you give us a name drop"',
        'licence_url': 'http://creativecommons.org/licenses/by/3.0/',
        'speaker_used': 'the episode guest only (lineup Voice 02): an adult woman (the 2016 show notes describe her as a business owner and a parent); South Louisiana / Southern US accent',
        'speaker_not_used': 'the two hosts (one male, one female), music, laughter overlaps and crosstalk',
        'speaker_conditions': 'CC BY covers the recording, not her identity: the built voice must pass the distinctness checks against her and she is never named in anything user-facing',
    },
    'segments_used': {
        'reference_clips_for_building': {
            'count': len(refs), 'seconds_total': round(sum(r['dur_s'] for r in refs), 2),
            'rule': 'one reference clip per test line, chosen by mood; none is her self-introduction, none names her, her family, her business or her charity, and none comes from the race/charity part',
            'clips': refs},
        'clean_dataset_for_checks_only': {
            'count': man['dataset']['n_clips'], 'minutes': man['dataset']['minutes'],
            'use': 'her side of the distinctness check (10-clip means); not used to build the voice',
            'ranges': f'source_start_s/source_end_s per clip in {V}/data/dataset_manifest.jsonl'},
        'excluded_time_ranges_s': [[0, 205.5, 'intro by the hosts, music'], [276.0, 292.5, 'her self-introduction'],
                                   [1394.0, 1700.0, 'personal and charity topics'], [2068.5, 2155, 'outro by the hosts, music']],
        'how_her_speech_was_isolated': [clean(x) for x in man['how_her_speech_was_isolated']],
    },
    'processing': [
        {'step': 1, 'what': 'clean cut of each reference clip from the source MP3',
         'params': clean(man['dataset']['processing'])},
        {'step': 2, 'what': 'timbre change of the 10 reference clips (the only change to her voice)',
         'tool': 'WORLD vocoder (pyworld 0.3.5: harvest F0 75-600 Hz, CheapTrick envelope, D4C aperiodicity, synthesize), frame period 5 ms, 24 kHz',
         'params': {'formant_scale': 0.85, 'formant_direction': 'down (spectral envelope frequency axis x0.85)',
                    'pitch_shift_semitones': 1.0, 'pitch_range_scale': 1.0, 'aperiodicity_gamma': 1.0,
                    'level': 'output RMS matched to the input clip; peak capped at 0.95'},
         'why_this_much': 'smallest step on the downward ladder (x0.95, 0.92, 0.89, 0.87, 0.85) that passes the outlier rule in this mode; every upward step (x1.03 to x1.12) set off the age checker\'s possible-minor flag, so up was not used'},
        {'step': 3, 'what': 'speech generation of the 10 test lines',
         'engine': 'open-weights text-to-speech model with voice prompting (name and version in the internal build file)',
         'engine_licence': 'Apache-2.0',
         'mode': 'prompt continuation: the changed reference clip and its own words are given as the start, so her cadence and inflection carry over',
         'params': {'guidance': 2.0, 'steps': 10, 'takes_per_line': 3, 'output_rate_hz': 48000,
                    'seed_rule': 'fixed per line and take (listed per line below)'}},
        {'step': 4, 'what': 'take choice per line',
         'rule': 'keep takes with word error 0.15 or less; prefer median pitch 165-280 Hz; among those, the take the youth meter scores youngest; no take with a possible-minor flag'},
        {'step': 5, 'what': 'line export', 'params': '48 kHz -> 24 kHz (soxr very high quality); each line set to -18 LUFS; peak capped at -1 dBFS (gain only)'},
        {'step': 6, 'what': 'listening pack', 'params': pack['files']['Taylor_A.mp3']['steps'],
         'gain_db': pack['files']['Taylor_A.mp3']['gain_db'],
         'peak_guard_applied': pack['files']['Taylor_A.mp3']['peak_guard_applied'],
         'same_samples_as_judged_montage': pack['files']['Taylor_A.mp3']['same_samples_as_judged_montage']},
    ],
    'no_other_processing': 'no EQ, no denoise, no reverb, no pitch-range stretch, no added breath, no blending with any other voice',
    'lines': line_rows,
    'gates': {
        'voice': 'Taylor A (internal id light_d85_U)',
        '1_distinct_from_source': {
            'pass': g['g1_distinct']['pass'],
            'method': '10-clip mean vs 10-clip mean, 200 random draws, fresh embeddings, 3 seeds; people compared: her 69 clean clips and 38 anonymous strangers (the round-7 set); run on the exact files in this pack',
            'voice_id_check_1_vs_her': g['g1_distinct']['ecapa_vs_her'], 'voice_id_check_1_limit': 0.512,
            'voice_id_check_1_by_seed': g['g1_distinct']['seeds_her_ecapa'],
            'voice_id_check_2_vs_her': g['g1_distinct']['wavlm_vs_her'], 'voice_id_check_2_limit': 0.96,
            'her_outlier_z_check_1': g['g1_distinct']['her_z_ecapa'], 'her_outlier_z_by_seed': g['g1_distinct']['seeds_her_z_ecapa'],
            'her_outlier_z_check_2': g['g1_distinct']['her_z_wavlm'], 'outlier_limit': 3.0,
            'note': 'thin margin on the outlier rule (2.80 vs 3); she is the nearest person on check 1 only; a plain copy of her voice fails clearly (0.900, z 4.93, check 2 0.992)',
            'second_voice': 'none blended'},
        '2_adult': {
            'pass': g['g2_adult']['pass'],
            'youth_meter_score': g['g2_adult']['meter_score'], 'meter_verdict': g['g2_adult']['meter_verdict'],
            'meter_model_age': g['g2_adult']['meter_model_age'], 'meter_possible_minor_flag': g['g2_adult']['meter_minor_flag'],
            'meter_halves': {k: {'score': v['youth_score'], 'model_age': v['model_age'], 'minor_flag': v['possible_minor_flag']}
                             for k, v in g['g2_adult']['meter_halves'].items()},
            'blind_judges_could_be_under_18': g['g2_adult']['judge_minor_yes'],
            'blind_judges_sounds_under_20': g['g2_adult']['judge_under20_yes'],
            'heard_ages': jv['age']['lines_1_5']['age_years'] + jv['age']['lines_6_10']['age_years'],
            'heard_age_mean': jv['age']['age_mean_all6']},
        '3_not_old': {'pass': g['g3_not_old']['pass'], 'meter_verdict': g['g3_not_old']['meter_verdict'],
                      'blind_judges_yes': g['g3_not_old']['judge_yes']},
        '4_accent': {
            'taylor_a_southern_0_10': jv['accent']['southern_us'], 'taylor_a_southern_mean': jv['accent']['southern_mean'],
            'taylor_a_heard_as_real_accent': f"{jv['accent']['real_votes']} of 3",
            'her_lineup_clip_southern': anc['her_original_clip']['accent']['southern_us'],
            'her_lineup_clip_southern_mean': anc['her_original_clip']['accent']['southern_mean'],
            'her_second_clip_southern_mean': 3.0,
            'her_clips_mean_over_6_calls': g['g4_accent']['anchor_southern_mean'],
            'her_clips_heard_as_real': g['g4_accent']['anchor_real_votes'],
            'earlier_cheaper_screen': {'judges': 'one AI listener, asked 3 times (build stage)', 'her_clip': 7.33, 'taylor_a_lines_1_3': 6.0, 'taylor_a_lines_1_4_5_10': 3.33,
                                       'her_unchanged_voice_through_the_engine_lines_1_3': 8.33,
                                       'her_unchanged_voice_through_the_engine_lines_1_4_5_10': 1.0},
            'reading': 'accent ratings depend strongly on the judge set and on which lines are heard; the engine flattens the accent on some lines even with her voice unchanged, so the timbre change is not what costs the accent'},
        '5_words_read_right': {'pass': g['g5_text']['pass'], 'worst_line_wer': g['g5_text']['wer_max'],
                               'mean_wer': g['g5_text']['wer_mean'], 'limit': 0.15},
        'performance': {'naturalness_0_10': jv['perf']['naturalness_mean'], 'liveliness_0_10': jv['perf']['liveliness_mean'],
                        'real_person_0_10': jv['perf']['real_person_mean'],
                        'mood_read_right_share': jv['perf']['emotion_correct_rate'],
                        'lines_where_most_judges_got_the_mood': jv['perf']['lines_most_judges_right'],
                        'famous_person_named': '1 of 12 calls named a well-known audiobook narrator; no other call named anyone',
                        'note': 'the three judges disagree widely on naturalness (one gives 8-9, one 3-4, one 1-2 to every built voice)'},
        'old_control_for_reference': {'what': 'round-7 voice A (rejected as an old lady voice)',
                                      'heard_age_mean': anc['round7_voice_A_old_control']['age']['age_mean'],
                                      'matronly': '3 of 3'},
        'blind_method': 'random clip codes, level-matched, 16 kHz, no file names, shuffled order, judges told nothing about the source or the moods; 3 independent AI judge calls per clip per question set (three different audio models); age questions asked separately on lines 1-5 and 6-10',
    },
    'not_in_pack': {
        'light_d87_C': 'failed check 3 (2 of 3 judges heard matronly, 40, on lines 6-10; 1 of 3 heard 19 on lines 1-5)',
        'light_f112_C': 'age checker possible-minor flag',
        'post_d85p10': 'diagnostic build; too close to her (outlier z 3.02) and borderline age reading',
        'blend_A30': 'too close to the blend partner (check 1: 0.604 vs 0.512)',
        'blend_A35g': 'too close to her (check 2: 0.980 vs 0.960)'},
    'judge_spend_usd': {'data': 0.0, 'build_light': 0.4261, 'build_blend': 0.1237, 'judge': 0.9518, 'pack': 0.0,
                        'total': 1.5016, 'cap': 3.0},
    'gpu': {'pod_hours_round9': podf['pods_used_this_round']['mcqzj38h4ilxc9']['run_hours'],
            'approx_cost_usd': podf['approx_gpu_cost_round9_usd'], 'pod_final_status': 'EXITED'},
    'files': [{'file': c['file'], 'sha256': c['sha256'], 'duration_s': c['duration_s'], 'lufs_i': c['measure']['lufs_i'],
               'true_peak_dbtp': c['measure']['true_peak_dbtp'], 'format': f"{c['codec']} {int(c['bit_rate']) // 1000} kb/s, {c['sample_rate']} Hz, {c['channels']} ch",
               'decode_ok': True, 'not_silent': c['voiced_share'] > 0.4, 'checks_ok': c['ok']} for c in pack['checks']],
    'internal_records': {'pack_report': f'{V}/pack_work/pack_report.json', 'judge': f'{V}/judge/JUDGE.json',
                         'build': f'{V}/build_light/RESULTS.json', 'data': f'{V}/data/manifest.json',
                         'pod': f'{V}/POD_FINAL.json',
                         'pod_files': '/workspace/taylor/voice9/build_light (takes, changed refs) on network volume pzgwdzite9'},
}

txt = json.dumps(prov, indent=1, ensure_ascii=False)
for bad in ['VoxCPM', 'voxcpm', 'ECAPA', 'ecapa', 'WavLM', 'wavlm', 'Whisper', 'whisper', 'large-v3', 'gemini', 'Gemini', 'gpt', 'GPT',
            'Venice', 'Fontenot', 'Ashley', 'ashley', 'Zeller', 'openbmb', 'Chatterbox', 'Ming', 'ZONOS']:
    assert bad not in txt, bad
open(f'{V}/listen/PROVENANCE.json', 'w').write(txt)
print('ok', len(txt))
