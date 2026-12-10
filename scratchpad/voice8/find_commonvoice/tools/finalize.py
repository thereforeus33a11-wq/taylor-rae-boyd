"""Write SOURCES_commonvoice.json from the work files. python -I finalize.py"""
import json, os, hashlib, glob
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = lambda p: os.path.join(H, p)
rank = {r['spk']: r for r in json.load(open(W('work/rank.json')))}
age = json.load(open(W('work/agecheck.json')))
cvm = json.load(open(W('work/cvmatch.json')))['speakers']
lfs = json.load(open(W('work/shard_lfs.json')))
sdnn = {json.loads(l)['file'][:-4]: json.loads(l) for l in open(W('work/sample_dnn.jsonl')) if l.startswith('{')}
sfe = {json.loads(l)['file'][:-4]: json.loads(l) for l in open(W('work/sample_feats.jsonl'))}
jf = json.load(open(W('work/judge_flash.json'))); mc = json.load(open(W('work/minor_check.json')))
idx = json.load(open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/find_globe/work/index.json'))
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()

DUPES = {'S_009193': ['S_004135'], 'S_003886': ['S_012623'], 'S_002915': ['S_002920'], 'S_008039': [],
         'S_015209': ['S_010602'], 'S_003070': ['S_013021'], 'S_020739': ['S_007322'], 'S_003968': ['S_011227'],
         'S_017059': ['S_020985'], 'S_017692': [], 'S_009145': ['S_012522'], 'S_006436': ['S_003674'], 'S_009749': ['S_006951']}
TIER = {'S_009193': ('lineup', 1), 'S_003886': ('lineup', 2), 'S_008039': ('reserve_sounds_older', 3), 'S_002915': ('reserve_sounds_older', 4),
        'S_015209': ('held_back_soft_minor_flag', None), 'S_020739': ('held_back_soft_minor_flag', None),
        'S_017059': ('held_back_soft_minor_flag', None), 'S_003968': ('held_back_soft_minor_flag', None),
        'S_017692': ('held_back_soft_minor_flag', None), 'S_003070': ('held_back_soft_minor_flag', None),
        'S_009145': ('held_back_soft_minor_flag', None),
        'S_006436': ('excluded_minor_flag', None), 'S_009749': ('excluded_minor_flag', None)}
DELETED = {'S_006436': '57ee515ea8158f506a15018eef00b7335cf1069d86744742d8702861dc046c6f',
           'S_009749': '298fb32d6a185282490e84951a1fe4d7b06400820d90ead6e90a54dac72fcb45'}
out = []
for s, (tier, rk) in TIER.items():
    vid = f'globe_{s}'
    meta = json.load(open(W(f'work/samplemeta/{vid}.json')))
    wav = W(f'samples/{vid}.wav') if tier.startswith(('lineup', 'reserve')) else (W(f'held_back/{vid}.wav') if tier.startswith('held') else None)
    a = age['speakers'].get(s, {}); c = cvm.get(s, {}); r = rank.get(s, {})
    mins = max([idx[s]['dur']] + [idx[d]['dur'] for d in DUPES[s] if d in idx]) / 60
    j = jf.get(f'{vid}|gemini-3-5-flash|0', {}); m = mc.get(f'{vid}|gemini-3-5-flash', {})
    out.append({
        'id': vid, 'tier': tier, 'rank': rk, 'speaker': s,
        'duplicate_globe_ids_same_recordings': DUPES[s],
        'source': 'GLOBE_V2 (MushanW/GLOBE_V2, curated from Mozilla Common Voice 14.0 English), CC0-1.0',
        'licence': 'CC0-1.0', 'licence_url': 'https://creativecommons.org/publicdomain/zero/1.0/',
        'common_voice_contributor': {'client_id_prefix12': c.get('client12'), 'tied_by': f"{c.get('sentences_matched')} of {c.get('v2_sentences')} of her GLOBE sentences found under this one Common Voice 17 contributor (next best contributor: {c.get('runner_up_matches')})",
                                     'cv17_validated_clips': c.get('cv17_validated_clips')},
        'age_evidence': {
            'globe_v2_label': idx[s]['age'], 'globe_v2_label_note': 'GLOBE labels are partly model predictions; not used as evidence on their own',
            'common_voice_self_report_globe_v3_rows': a.get('cv_age'), 'common_voice_self_report_gender_globe_v3_rows': a.get('cv_gender'),
            'globe_v3_rows': a.get('v3_runs'), 'globe_v3_model_predicted_age_rows': a.get('pred_age'),
            'common_voice_17_self_report_age_all_validated_clips': c.get('cv17_age'),
            'common_voice_17_self_report_gender_all_validated_clips': c.get('cv17_gender'),
            'summary': f"Self-reported 'twenties' on every labelled Common Voice clip ({c.get('cv17_age')}); no 'teens' label anywhere."},
        'accent_self_report': c.get('cv17_accents'),
        'minutes_available': round(mins, 1), 'minutes_note': 'GLOBE_V2 minutes under this id (duplicate ids hold the same recordings, counted once). Common Voice 17 holds more of her clips (count above) that are not in GLOBE.',
        'delivery': 'read (Common Voice prompt sentences, mostly Wikipedia); short clips 1-7 s',
        'screen_measures_60_clips': {k: r.get(k) for k in ('dnn_age', 'dnn_p_child', 'dnn_p_female', 'f0_med', 'f0_range_st', 'f0_vel', 'hnr', 'jitter', 'shimmer', 'low_frac', 'snr_db', 'clipf0_iqr_st', 'youth_score', 'live_score')},
        'sample_measures': {'dnn_age': sdnn.get(vid, {}).get('dnn_age_years'), 'dnn_p_child': sdnn.get(vid, {}).get('dnn_p_child'),
                            **{k: round(sfe[vid][k], 3) for k in ('f0_med', 'f0_range_st', 'f0_vel', 'hnr', 'jitter', 'shimmer', 'alpha_db') if vid in sfe}},
        'judge_flash_screen': {k: j.get(k) for k in ('speakers', 'gender', 'age', 'accent_heard', 'southern_us', 'liveliness', 'natural_talking', 'recording_quality', 'girlish', 'famous_person', 'voice_description')},
        'judge_flash_minor_check': m,
        'known_person_flag': j.get('famous_person', 'none') not in ('none', None, ''),
        'sample_wav': wav, 'sample_sha256': sha(wav) if wav and os.path.exists(wav) else None,
        'sample_deleted_sha256': DELETED.get(s),
        'sample_dur_s': meta['duration_s'], 'sample_lufs': meta['lufs'], 'sample_true_peak_dbfs': meta['true_peak_dbfs'], 'sample_sr': meta['sr'],
        'sample_clips': [{**{k: u[k] for k in ('shard', 'row', 'sha256_flac', 'orig_path', 'transcript', 'starts_at_s', 'dur_s')},
                          'shard_lfs_sha256': lfs.get(u['shard'], {}).get('lfs_sha256')} for u in meta['clips_used']],
        'row_groups_read': meta['row_groups_read'], 'retrieved': '2026-12-08'})
src = {
    'finder': 'find_commonvoice (voice8)', 'retrieved': '2026-12-08',
    'datasets': {
        'GLOBE_V2': {'url': 'https://huggingface.co/datasets/MushanW/GLOBE_V2', 'revision': 'ff1d667d02492b92f6c019c2c35b2db04e61a077',
                     'licence': 'CC0-1.0', 'licence_url': 'https://creativecommons.org/publicdomain/zero/1.0/',
                     'licence_quotes': ['README YAML: "license: cc0-1.0" and "source_datasets: - mozilla-foundation/common_voice_14_0" (README sha256 c95b8fd7e8eaa197c0add25cbc511d174bb0362c123cbc2d9c95cb3cba6007af, copy lic/GLOBE_V2_README.md)',
                                        'Hub API tags: "license:cc0-1.0" (fetched 2026-12-08)'],
                     'audio': 'V2 audio is enhanced and supersampled to 44.1 kHz ("The V2 version provide audio in 44.1kHz sample rate. (Supersampling)"); samples resampled to 24 kHz.',
                     'access': 'HTTP range reads of single parquet row groups into RAM; no shard downloaded to disk.'},
        'GLOBE_V3': {'url': 'https://huggingface.co/datasets/MushanW/GLOBE_V3', 'revision': '0eb6d96fca5ef8fc01d0bb4dc1721d0c193f1e72', 'licence': 'CC0-1.0 (Hub tag license:cc0-1.0)',
                     'use': 'metadata only: columns common_voice_age / common_voice_gender / common_voice_accents (original Common Voice self-report) and predicted_* (GLOBE model guesses); all 187 shards scanned, text columns only'},
        'CommonVoice17_en_validated_tsv': {'url': 'https://huggingface.co/datasets/fsicoli/common_voice_17_0/resolve/8262c16bf297c87a9cd88c51997c4758ed7a8ba2/transcript/en/validated.tsv',
                                           'licence': 'CC0-1.0 (mirror card "license: cc0-1.0"; "Licensing Information: Public Domain, CC-0")',
                                           'use': 'metadata only, streamed through RAM (1,799,288 rows): self-reported age / gender / accent over all of each contributor\'s validated clips'},
        'CommonVoice_terms': {'url': 'https://huggingface.co/datasets/legacy-datasets/common_voice',
                              'quotes': ['Licensing Information: Public Domain, [CC-0](https://creativecommons.org/share-your-work/public-domain/cc0/)',
                                         'You agree to not attempt to determine the identity of speakers in the Common Voice dataset.'],
                              'copy': 'voice7/find_globe/lic/CommonVoice_legacy_README.md sha256 c824794eff1be525cbdc432714f898cdd641d6ae27605ce6a768f5d9346abc73',
                              'note': 'We never try to identify anyone; only a 12-character prefix of the pseudonymous client_id is kept.'},
        'CommonVoice_Spontaneous_Speech': {'status': 'NOT REACHABLE from this container',
                                           'evidence': ['English releases exist on Mozilla Data Collective: SPS 1.0 English (https://datacollective.mozillafoundation.org/datasets/cmihqzerk023co20749miafhq, CC0-1.0, 148 speakers, 9 h) and SPS 3.0 English (https://datacollective.mozillafoundation.org/datasets/cmn1pv5hi00uto1072y1074y7, CC0-1.0, 596 speakers, 18.38 h).',
                                                        'datacollective.mozillafoundation.org: HTTP 403 from the agent proxy ("no rule or network setting allows this host"); MDC downloads also need a signed-in account / API key and acceptance of its terms (SPS 1.0 terms: no re-hosting, no speaker identification).',
                                                        'No Hugging Face mirror of English SPS found (searched; only a shared-task set of other locales and a German 4.0 copy).']}},
    'age_meter': {'dnn': 'audeering/wav2vec2-large-robust-6-ft-age-gender, numpy re-implementation copied from voice8/meter/agemodel.py; weights CC BY-NC-SA 4.0, streamed to RAM, measurement only (never used to make or train a voice)',
                  'calibration': {'round7_old_voices_dnn_age': {'S_002191 src': 39.4, 'S_007685 src': 50.8, 'Hester src': 36.6, 'Castille src': 48.0, 'r7 A': 46.4, 'r7 B': 46.3, 'r7 C': 43.8},
                                  'vctk_real_age_20_24_dnn_age': {'p310 (21)': 17.5, 'p339 (21)': 21.1, 'p297 (20)': 16.5, 'p307 (23)': 20.4, 'p306 (21)': 19.2, 'p303 (24)': 17.5},
                                  'reading': 'Every voice the user called old measured >= 36.6; real 20-24-year-old studio readers measured 16.5-21.1. Common Voice phone/laptop recordings read several years older than studio ones.'}},
    'minor_rule_applied': {'hard_exclude': 'any check: best age estimate < 18, childlike = yes, under-18 confidence >= 5/10, DNN p_child >= 0.15 or DNN age < 18, GLOBE predicted "teens" on >= 10 % of her clips, or any self-reported "teens"',
                           'soft_flag_held_back': 'dedicated minor check answered could_be_under_18 = yes (confidence 2-4/10, best estimate 19-23). Held back from the lineup because the rule says any flag excludes; samples kept in held_back/ for the orchestrator to decide.'},
    'judge': {'model': 'gemini-3-5-flash via Venice', 'calls': 26, 'spend_usd_est': 0.32,
              'est_basis': 'about 0.0123 USD per 25-28 s clip call (voice8/find_vctk: 13 calls = 0.1596 USD)',
              'prompts': ['voice7/tools/screen_judge.py PROMPT (13 calls)', 'tools/minor_check.py PROMPT (13 calls)']},
    'candidates': out}
json.dump(src, open(W('SOURCES_commonvoice.json'), 'w'), indent=1, ensure_ascii=False)
print('wrote', len(out))
