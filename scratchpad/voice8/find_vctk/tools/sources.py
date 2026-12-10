"""Assemble SOURCES_vctk.json from the fetch records, built samples, minutes and the judge pass."""
import json, gzip, hashlib, os
B = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice8/find_vctk'
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
info = {}
for l in open(f'{B}/meta/speaker-info.txt'):
    if l.startswith('p'): info[l.split()[0]] = l.rstrip('\n')
mins = json.load(gzip.open(f'{B}/meta/minutes.json.gz'))
samples = {json.loads(l)['spk']: json.loads(l) for l in open(f'{B}/meta/samples.jsonl')}
judge = json.load(open(f'{B}/judge/screen_flash.json'))
LINEUP = ['p310', 'p339', 'p297', 'p307', 'p300', 'p303', 'p317', 'p329', 'p341']
RESERVE = ['p306', 'p330', 'p299', 'p301']
NOTE = {
 'p310': 'Top pick. Age 21, Tennessee (Southern bonus). Highest pitch movement of the set (F0 median 245 Hz, 27 st range). Judge: youthful, soft, slightly breathy; round-7 judges (find_acting) also heard 20/20/25. Breathiness lowers HNR (12.4); not rasp.',
 'p339': 'Age 21, Pennsylvania. Light, bright, clear; F0 208 Hz, good movement. Judge: youthful, light, age 22.',
 'p297': 'Age 20, New York. Clear, slightly breathy, F0 198 Hz with wide range. Judge: youthful, age 22.',
 'p307': 'Age 23, Canadian (Ontario). Highest F0 of the set (252 Hz), bright and clean. Judge guessed 28.',
 'p300': 'Age 23, California. Clear, slightly bright, F0 195 Hz, wide range (27 st). Judge: youthful, guessed 28.',
 'p303': 'Age 24, Canadian (Toronto). Soft, clear, slightly breathy; F0 217 Hz. Judge: young, guessed 28.',
 'p317': 'Age 23, Canadian (Hamilton). F0 240 Hz but measured, formal reading and a duller top end. Judge guessed 30.',
 'p329': 'Age 23, American (no region given). F0 215 Hz but a darker, warmer spectrum; judge called it soft, low-pitched, breathy, guessed 30.',
 'p341': 'Age 26, Ohio. Bright but very deliberate reading (judge liveliness 2/10), F0 200 Hz. Guessed 30.',
 'p306': 'RESERVE. Age 21, New York, but flat delivery (F0 range 7.8 st, like the round-7 sources) and lower pitch (192 Hz); judge: soft, low-pitched, hesitant.',
 'p330': 'RESERVE. Age 26, American. Low pitch (187 Hz); judge: low-pitched, warm, guessed 45. Likely to sound older than wanted.',
 'p299': 'RESERVE. Age 25, California. Lowest pitch of the set (170 Hz), dull top end; judge guessed 35.',
 'p301': 'RESERVE, not recommended. Age 23, North Carolina (Southern), but low (173 Hz) and flat (6.6 st range), close to the round-7 sources the user called old; judges heard "mature", guessed 45 here and 55/24/25 in round 7.',
}
LIC = {'licence': 'CC-BY-4.0', 'licence_url': 'https://creativecommons.org/licenses/by/4.0/legalcode',
       'licence_quote': 'COPYING This corpus is licensed under the Creative Commons License: Attribution 4.0 International http://creativecommons.org/licenses/by/4.0/legalcode',
       'licence_quote_source': 'README.txt inside DS_10283_3443.zip (CSTR VCTK Corpus 0.92, Sept 2019), copy at meta/DS_10283_3443_README.txt sha256 ' + sha(f'{B}/meta/DS_10283_3443_README.txt'),
       'purpose_quote': 'CSTR VCTK Corpus - English Multi-speaker Corpus for CSTR Voice Cloning Toolkit (Version 0.92) ... This corpus was originally aimed for HMM-based text-to-speech synthesis systems, especially for speaker-adaptive HMM-based speech synthesis ... also suitable for DNN-based multi-speaker text-to-speech synthesis',
       'attribution': 'Yamagishi, Junichi; Veaux, Christophe; MacDonald, Kirsten. CSTR VCTK Corpus: English Multi-speaker Corpus for CSTR Voice Cloning Toolkit (version 0.92). University of Edinburgh, The Centre for Speech Technology Research (CSTR), 2019. https://doi.org/10.7488/ds/2645. Licensed CC BY 4.0.',
       'official_landing': 'https://datashare.ed.ac.uk/handle/10283/3443 (DOI 10.7488/ds/2645); not reachable from this container (proxy policy), licence taken from the README in the official package.'}
out = {'dataset': 'CSTR VCTK Corpus 0.92', **LIC,
       'access_route': {'audio': 'https://huggingface.co/datasets/sanchit-gandhi/vctk (parquet of the original wav48_silence_trimmed FLACs, both mics; HTTP range reads of single row groups only, nothing bulk-downloaded); repo sha 73ef4ee7d49a6fed4ea1efd65f82b4c95faeb9de',
                        'readme_and_speaker_info': 'https://huggingface.co/datasets/duanyu027/vctk_0.92/resolve/main/DS_10283_3443.zip (official package; stream-inflated README.txt, speaker-info.txt, update.txt only)',
                        'integrity_crosscheck': 'Every fetched mic1 FLAC (1,992 files across the 13 speakers) matched by CRC32 the same file in the independent mirror https://huggingface.co/datasets/meritondd/vctk-data VCTK-Corpus-mic1.zip (0 mismatches); minutes per speaker = sum of FLAC STREAMINFO durations of every mic1 file in that zip.'},
       'age_evidence_source': 'speaker-info.txt from the official package (columns ID AGE GENDER ACCENTS REGION), sha256 ' + sha(f'{B}/meta/speaker-info.txt'),
       'selection_rule': 'All VCTK speakers with GENDER F, ACCENTS American or Canadian, AGE 20-26 (13 speakers). Other-accent speakers not fetched (none American-adjacent). Under-20 American/Canadian women excluded by rule: p308 (18, Alabama), p305 (19), p312 (19), p333 (19), p361 (19). Over 26: p343 (27), p362 (29), p318 (32), p294 (33).',
       'sample_processing': 'mic2 (Sennheiser MKH 800) 48 kHz FLAC, 5 ms edge fades, 0.35 s gaps, 60 Hz 4th-order high-pass, resample to 24 kHz, gain to -18 LUFS (ITU BS.1770, ffmpeg ebur128) with a look-ahead peak limiter at -1.5 dBFS (ffmpeg alimiter) for plosive peaks, 16-bit PCM mono WAV.',
       'judge': {'model': 'gemini-3-5-flash via Venice (voice7 screen_judge PROMPT), 1 call per sample, blind', 'spend_usd_est': judge.get('_spend_usd_est'),
                 'caveat': 'LLM age and accent guesses are not trusted (round 7); it heard Scottish/British accents on several American readers, probably cued by the Glasgow Herald sentences. Used only for the possibly-minor and famous-person checks (none flagged; lowest age guess 22).'},
       'candidates': []}
for tier, ids in (('lineup', LINEUP), ('reserve', RESERVE)):
    for rank, s in enumerate(ids, 1):
        d = json.load(gzip.open(f'{B}/work/{s}/fetch.json.gz')); sm = samples[s]; j = judge.get(f'{s}|summary', {})
        r0 = next(r for r in d['rows'] if r['mic'] == 'mic2')
        st = f'{B}/work/{s}/sametext_raw24k.flac'
        out['candidates'].append({
            'id': f'vctk_{s}', 'tier': tier, 'rank': rank, 'speaker': s, 'age': int(r0['age']), 'gender': r0['gender'],
            'accent': r0['accent'], 'region': r0['region'] or None,
            'age_evidence': f'VCTK speaker-info.txt line: "{info[s]}" (age at recording; dataset labels, also carried in the parquet rows: age={r0["age"]})',
            'minutes_available': mins[s]['minutes'], 'n_utterances': mins[s]['n_files_mic1'], 'mean_utt_s': mins[s]['mean_utt_s'],
            'delivery': 'read (newspaper sentences)', 'retrieved': d['retrieved'],
            'source_urls': sorted({'https://huggingface.co/datasets/sanchit-gandhi/vctk/resolve/main/' + p for p, g in d['row_groups']}),
            'row_groups_read': d['row_groups'], 'shard_lfs_sha256': sorted({r['shard'] + ' ' + r['shard_lfs_sha256'] for r in d['rows']}),
            'sample_wav': sm['out'], 'sample_sha256': sm['sha256'], 'sample_dur_s': sm['dur_s'], 'sample_lufs': sm['lufs'], 'sample_true_peak_dbfs': sm['true_peak_dbfs'],
            'sample_utterances': [{**u, 'src_path': f'wav48_silence_trimmed/{s}/{u["file"]}'} for u in sm['utterances']],
            'sametext_file': st if os.path.exists(st) else None, 'sametext_sha256': sha(st) if os.path.exists(st) else None,
            'sametext_note': 'elicitation paragraph + rainbow passage start (same words for every speaker), 24 kHz, not loudness-normalised' if os.path.exists(st) else 'not in the row groups read',
            'local_measures_on_sample': sm['feats'],
            'judge_flash': {k: j.get(k) for k in ('age', 'accent_heard', 'liveliness', 'natural_talking', 'recording_quality', 'girlish_yes', 'breathy_yes', 'famous', 'voice')},
            'minor_flag': False, 'known_person_flag': False, 'notes': NOTE[s]})
json.dump(out, open(f'{B}/SOURCES_vctk.json', 'w'), indent=1, ensure_ascii=False)
print('ok', len(out['candidates']), os.path.getsize(f'{B}/SOURCES_vctk.json'))
