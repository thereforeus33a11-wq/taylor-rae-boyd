"""Assemble SOURCES_ccweb.json from fetch logs, processing JSONs, meter outputs and hand-checked evidence.
Usage: python build_sources.py <find_ccweb dir>
"""
import sys, json, hashlib, os, glob, statistics

W = sys.argv[1]
V7 = os.path.normpath(os.path.join(W, '..', '..', 'voice7', 'find_acting'))


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


fetch = {}
for l in open(f'{W}/dl/yodas/fetch_log.jsonl'):
    d = json.loads(l)
    fetch[d['audio_id']] = d

meter = {}
for fn in sorted(glob.glob(f'{W}/work/meter_*.jsonl')):
    for l in open(fn):
        try:
            d = json.loads(l)
        except Exception:
            continue
        if 'file' not in d:
            continue
        dn = d.get('dnn') or {}
        meter[os.path.basename(d['file'])] = {
            'youth_score': d['youth_score'], 'verdict': d['verdict'],
            'model_age_years': round(d['key_measures']['dnn_age_years'], 1),
            'p_female': round(dn.get('dnn_p_female', 0), 3), 'p_child_max': round(dn.get('dnn_p_child_max', 0), 3),
            'f0_median_hz': round(d['key_measures']['f0_median']), 'snr_db': d['quality']['snr_db'],
            'flags': d['flags'], 'exclude_candidate': d['exclude_candidate'], 'meter_file': os.path.basename(fn)}

YODAS_LIC = {
    'licence': 'CC BY 3.0 (YouTube Creative Commons Attribution licence on the original upload, per the dataset card); dataset redistributed as CC BY 4.0',
    'licence_url': 'https://creativecommons.org/licenses/by/3.0/',
    'dataset_licence_url': 'https://creativecommons.org/licenses/by/4.0/',
    'licence_evidence': [
        {'url': 'https://huggingface.co/datasets/espnet/yodas2/blob/main/README.md', 'quote': 'license: cc-by-4.0', 'retrieved': '2026-12-08',
         'local_copy': 'lic/yodas2_README.md', 'local_sha256': sha(f'{W}/lic/yodas2_README.md')},
        {'url': 'https://huggingface.co/datasets/espnet/yodas2/blob/main/README.md', 'quote': 'YODAS2 is the long-form dataset from YODAS dataset. The original content was released under CC BY 3.0.', 'retrieved': '2026-12-08'},
        {'url': 'https://huggingface.co/datasets/espnet/yodas2/blob/main/README.md', 'quote': 'We made sure that our dataset only consisted of videos with CC licenses during our downloading.', 'retrieved': '2026-12-08'},
        {'url': 'https://huggingface.co/datasets/espnet/yodas/blob/main/README.md', 'quote': 'license: cc-by-4.0', 'retrieved': '2026-12-08',
         'local_copy': 'lic/yodas_README.md', 'local_sha256': sha(f'{W}/lic/yodas_README.md')},
    ],
    'item_page_check': 'NOT POSSIBLE: www.youtube.com, m.youtube.com and the YouTube Data API are blocked by the proxy, and YODAS2 audio_ids are not reliable YouTube ids (several end in characters a real id cannot end in). The licence rests on the YODAS2 curators\' CC filter, not on an item page Claude could read.',
    'attribution': 'YODAS2 (espnet/yodas2, Li et al. 2024, arXiv:2406.00899); original uploader of the YouTube video (name not recorded here).',
}

C = [
    dict(id='yt_E4s6jn6rMXE', proc=f'{W}/work/cuts/yt_E4s6jn6rMXE_proc.json', audio_id='E4s6jn6rMXE',
         speaker='Bay Area commercial/industrial actress (name spoken in video; redacted here). Video: she reviews her own old self-tape auditions and gives advice.',
         accent='General American (California)', delivery='spontaneous, conversational teaching/commentary; a few lines of her own 2017 self-tape played back',
         age_evidence='Plays her own May-2017 self-tape slate: "My name is [name]. I\'m 26 years old, 5 feet 9 inches. I live in Hayward, California, and I am represented by [agency]" (Whisper small verified, 162-192 s), then says "it\'s not even that long ago, I said I\'m 26 ... so it\'s four years ago". Adult; about 30 at recording, though the meter hears 23-25.',
         age_asr_window_s=[162, 30], ownership='Her own channel: talks about her own auditions, plays her own tapes.',
         notes='Meter: young on all 3 clips (8.74 / 8.41 / 8.49), model age 23-25, p_child max 0.042. SNR 24-28 dB (meter "noisy" flag). A working actress, not a celebrity. Real age about 30.'),
    dict(id='yt_s81oXqd3-d8', proc=f'{W}/work/cuts2/yt_s81oXqd3-d8_proc.json', audio_id='s81oXqd3-d8',
         speaker='Healthy-lifestyle blogger, first name only spoken (redacted); marathon-training tips video, Paris-based.',
         accent='Probably NOT American: lives in Paris (euros, kilometres) and her English has non-native phrasing; likely a French or European accent. Check by ear.',
         delivery='spontaneous solo talk to camera, lively',
         age_evidence='"I mean, I\'m 25 years old, like if I can do that ..." (Whisper small verified, 1172-1200 s).',
         age_asr_window_s=[1172, 28], ownership='"welcome back to my channel ... my name is [name] ... check out my blog".',
         notes='Meter: young on all 3 clips (7.96 / 8.36 / 8.52), model age 23-25, p_child max 0.018. 33 min of her alone, best quantity in the lineup. Accent is the main risk for Taylor.'),
    dict(id='ia_es_ashleyf', proc=f'{W}/samples/proc/ia_es_ashleyf_proc.json', audio_id=None,
         speaker='Ashley (guest), episode "Ashley Fontenot" of the Everyday Superhumans podcast (Houma, Louisiana), 2016-05-14. Hosts excluded from the cut (guest-only runs).',
         accent='South Louisiana / Southern US (podcast is from Houma, LA); confirm by ear',
         delivery='spontaneous interview answers, warm and lively',
         age_evidence='Show notes: "she\'s an entrepreneur, philanthropist, fitness enthusiast, and a mother of three!" Clearly an adult. Real age not stated; probably 30 or older in 2016. The meter still hears her as young (model age 24-27).',
         ownership='Guest on a podcast the publisher released under CC BY; she agreed to be recorded for publication.',
         notes='Meter: young on all 3 clips (7.50 / 7.84 / 9.00), p_child max 0.171, SNR 43-48 dB (cleanest in the lineup). 20.1 min of guest-only speech. Same source file as the round-7 finder sample ia_es_ashleyf (which the user never heard; round 7 REJECTED only the A/B/C model voices).'),
    dict(id='yt_fC6RR90M2OY', proc=f'{W}/work/cuts2/yt_fC6RR90M2OY_proc.json', audio_id='fC6RR90M2OY',
         speaker='Host of a small faith-and-womanhood podcast (episode 10; host names herself; redacted), solo episode.',
         accent='African-American English; says "y\'all"; home region not stated',
         delivery='spontaneous solo podcast talk, energetic',
         age_evidence='"... first of all, I\'m 24 years old" (Whisper small verified, 486-514 s). Mentions "my son" and "when I\'m at work". Adult.',
         age_asr_window_s=[486, 28], ownership='"welcome to the [show] podcast, I am your host [name]"; calls herself an "up-and-coming podcaster".',
         notes='Meter: young / borderline / young (7.93 / 6.06 / 7.82), model age 21-28, p_child max 0.10. SNR 44-48 dB (studio-clean). Lower, warmer pitch (F0 about 165 Hz) than the others. 28.6 min of her alone.'),
    dict(id='yt_CnF5sQib3MA', proc=f'{W}/work/cuts2/yt_CnF5sQib3MA_proc.json', audio_id='CnF5sQib3MA',
         speaker='Houston lifestyle/beauty creator (handle redacted), life-update video; very small channel ("I\'m gonna grow to 100 subscribers").',
         accent='Texas / Southern (Houston, "hey y\'all"), African-American English',
         delivery='spontaneous solo talk to camera, chatty',
         age_evidence='"right after I graduated college in 2019" (Whisper small verified, 1092-1120 s); YODAS captions also: master\'s degree finished "last December", "I\'ve been out of high school for seven years", "we\'re just in our early 20s", accepted to law school. About 25. Adult.',
         age_asr_window_s=[1092, 28], ownership='"hey y\'all it\'s your girl [handle] and I\'m back with another video".',
         notes='Meter: young on all 3 clips (7.81 / 6.83 / 7.55), model age 24-29, p_child max 0.037. SNR 29-43 dB. Lower pitch (F0 about 165 Hz). Sample is -19.3 LUFS (limited by the -1.5 dB true-peak cap). 21.1 min of her alone.'),
    dict(id='yt_jhP20CQURac', proc=f'{W}/work/cuts2/yt_jhP20CQURac_proc.json', audio_id='jhP20CQURac',
         speaker='Canadian lifestyle vlogger (first name in channel intro; redacted), day-in-the-life vlog.',
         accent='Canadian English (not Southern)',
         delivery='spontaneous vlog talk, bubbly',
         age_evidence='"I\'m turning 21 on the 17th, so this is my birthday month" (Whisper small verified, 6-34 s), so 20 at recording; also celebrated her 19th birthday at clubs under her province\'s legal drinking age of 19. Adult (20).',
         age_asr_window_s=[6, 28], ownership='"hello you guys, welcome to another vlog".',
         notes='Meter: young on all 3 clips (7.08 / 6.90 / 7.43), model age 24-25, p_child max 0.068. SNR 26-31 dB. Brightest pitch in the lineup (F0 about 220-250 Hz). Her boyfriend appears briefly; his speech is excluded by speaker clustering and the F0 floor. 13.3 min of her alone.'),
    dict(id='yt_QHw3n_1Zj2y', proc=f'{W}/work/cuts2/yt_QHw3n_1Zj2y_proc.json', audio_id='QHw3n_1Zj2y',
         speaker='Austin, Texas lifestyle/haul vlogger (first name in intro; redacted), unboxing video.',
         accent='Texas (Austin), mild; "hey y\'all"; went to college in Florida',
         delivery='spontaneous solo talk to camera, upbeat',
         age_evidence='"you guys would know that I\'m planning my 25th birthday party" (Whisper small verified, 210-238 s), so 24. Adult.',
         age_asr_window_s=[210, 28], ownership='"hey y\'all, what\'s up, my name is [name], welcome to a new video ... subscribe".',
         notes='Meter: young / young / young (8.20 / 6.71 / 6.86), model age 26-28, p_child max 0.164. SNR 19-22 dB and sample dynamic range only about 19 dB: audible room or outdoor ambience under the voice. 15.4 min of her alone.'),
]

cands = []
for c in C:
    p = json.load(open(c['proc']))
    s_path = f"{W}/samples/{c['id']}.wav"
    clips = [f"{c['id']}.wav", f"{c['id']}_meter1.wav", f"{c['id']}_meter2.wav"]
    m = [meter[k] for k in clips if k in meter]
    rec = {
        'id': c['id'], 'speaker': c['speaker'], 'accent': c['accent'], 'delivery': c['delivery'],
        'age_evidence': c['age_evidence'], 'ownership_evidence': c['ownership'],
        'minutes_available': round(p['minutes_main_speaker'], 2),
        'minutes_in_runs_ge4s': round(p['minutes_in_runs_ge4s'], 2),
        'sample_wav': s_path, 'sample_sha256': sha(s_path),
        'sample_segments_start_dur_s': p['sample_segments'],
        'sample_method': 'liveliest single-speaker runs (CAM++ speaker clusters + F0 floor), each <=11 s, time-ordered, 0.3 s gaps, two-pass ffmpeg loudnorm I=-18 LUFS TP=-1.5 dB, mono 24 kHz; no EQ or denoise',
        'youth_meter': {'clips': m, 'median_score': statistics.median([x['youth_score'] for x in m]) if m else None,
                        'p_child_max_over_clips': max(x['p_child_max'] for x in m) if m else None},
        'notes': c['notes'], 'retrieved': '2026-12-08',
    }
    if c['audio_id']:
        f = fetch[c['audio_id']]
        rec.update({
            'source': f"YODAS2 (espnet/yodas2) {f['sub']} shard {f['shard']}, member {f['member']}",
            'dataset': 'espnet/yodas2', 'dataset_url': 'https://huggingface.co/datasets/espnet/yodas2',
            'source_url': f['shard_url'], 'audio_id': c['audio_id'], 'speaker_id': c['audio_id'],
            'transcript_url': f"https://huggingface.co/datasets/espnet/yodas2/resolve/main/data/{f['sub']}/text/{f['shard']}.json",
            'source_duration_s': f['duration_s'], 'source_wav_sha256': f['wav_sha256'],
            'local_flac': f['flac'], 'local_flac_sha256': f['flac_sha256'],
            'age_asr_check': {'tool': 'faster-whisper small int8 CPU (tools/asr_check.py)', 'window_s': c['age_asr_window_s'], 'output_file': 'work/asr_age1.txt / asr_age2.txt / asr_age3.txt'},
        })
        rec.update(YODAS_LIC)
    else:
        orig = f'{V7}/samples/ia_es_ashleyf_orig.mp3'
        rec.update({
            'source': 'Internet Archive item AshleyFontenot (Everyday Superhumans podcast, 2016-05-14)',
            'dataset': 'Internet Archive (archive.org)', 'source_url': 'https://archive.org/download/AshleyFontenot/Ashley%20Fontenot.mp3',
            'item_page': 'https://archive.org/details/AshleyFontenot', 'speaker_id': 'AshleyFontenot:guest',
            'source_file_used': orig + ' (read-only round-7 download, retrieved 2026-12-05; archive.org download hosts are blocked now)',
            'source_sha256': sha(orig), 'source_sha1_matches_archive_metadata': True,
            'licence': 'CC BY 3.0 (archive.org licenseurl); the show notes say CC BY 4.0',
            'licence_url': 'http://creativecommons.org/licenses/by/3.0/',
            'licence_evidence': [
                {'url': 'https://archive.org/metadata/AshleyFontenot', 'quote': '"licenseurl": "http://creativecommons.org/licenses/by/3.0/"', 'retrieved': '2026-12-08',
                 'local_copy': 'lic/ia_AshleyFontenot.metadata.json', 'local_sha256': sha(f'{W}/lic/ia_AshleyFontenot.metadata.json')},
                {'url': 'https://archive.org/details/AshleyFontenot', 'quote': 'Everyday Superhumans is protected under the Creative Commons Attribution 4.0 . Feel free to use our podcast as you please as long as you give us a name drop!', 'retrieved': '2026-12-05 (round 7)'},
                {'url': 'https://archive.org/metadata/AshleyFontenot', 'quote': "Ashley is superhuman in every sense of the word, she's an entrepreneur, philanthropist, fitness enthusiast, and a mother of three!", 'retrieved': '2026-12-08'},
            ],
            'item_page_check': 'Item metadata page read on 2026-12-08 (licenseurl present).',
            'attribution': 'Everyday Superhumans podcast (archive.org item AshleyFontenot), CC BY.',
        })
    cands.append(rec)

EXCLUDED = [
    ('S6el0jP0QA0', 'YODAS2 en106/126', 'POSSIBLE MINOR: meter p_child 0.509 on one clip (stated 20, born 2001). Excluded.'),
    ('C-RtF2bVqtu', 'YODAS2 en125/68', 'Stated 21 (Kentucky), meter young 9.0 with p_child 0.205; almost certainly the same person as S6el0jP0QA0 (same first name, dogs, mother, college, similar pitch). Excluded with her.'),
    ('VSsIRvJsRhI + about 12 more videos of the same vlogger (lHFESjXE87y, SgmsBKguaIM, TNdjkRF8XQ0, yEp6DyNf04y, -k85AL3OsEu, nAlj3vmnaGk, yLTiDxnj-LQ, ylQoTJ01Tb8, 7pudPLTTSSU, 0XCKGuTCNcy, W2OCunfRinQ, crOTSoPxVJM, jxzk7o9LZGg, Sp_SizJgZsU, hrWKSdrcg8y)', 'YODAS2', 'POSSIBLE MINOR: meter p_child 0.353 on VSsIRvJsRhI, despite stated ages 20-26 across her videos. Excluded.'),
    ('pPx2HqhpfHc, yVUj5JQybpU, qRs96PCwUlM, iMpmtDZsw8u, KVss5NZfN-A (one vlogger)', 'YODAS2', 'POSSIBLE MINOR: meter p_child 0.311 on a qRs96PCwUlM clip, although she says "I am 24 years old, I don\'t look 24 but I am". Excluded.'),
    ('56d81KL7ajY', 'YODAS2 en127/189', 'Stated 25 (farmer, y\'all) but POSSIBLE MINOR: p_child 0.574 on one clip. Excluded.'),
    ('sfKtBGdzsL8', 'YODAS2 en128/313', 'Stated 21 (college student, says y\'all) but POSSIBLE MINOR on all 3 clips (p_child 0.45-0.85); she says "I know that I look really young". Excluded.'),
    ('xrXBHt_Zwp0', 'YODAS2 en102/148', '21st birthday haul (Georgia) but POSSIBLE MINOR: p_child 0.886. Excluded.'),
    ('fiYG8FlcDxo', 'YODAS2', 'Stated 20 (LA), meter young, but she calls herself a creator/influencer and runs a creator agency with a Warner Bros contract; following size cannot be checked (YouTube blocked). Excluded under the no-influencer rule.'),
    ('ZMPL5bIegB4', 'YODAS2 en116/458', 'Stated 20 (LA), meter young; probably the same LA creator/agency owner as fiYG8FlcDxo. Excluded with her.'),
    ('2hVAB0Kv9fE', 'YODAS2 en111/453', 'Turning 24; personal trauma disclosure (abusive relationship) and brand trips. Skipped as sensitive.'),
    ('7ap87ee4U98', 'YODAS2 en115/309', '"26-year-old single mother" is a character in a narrated story; narrator age unknown. Excluded.'),
    ('jW5YOBapQ7k', 'YODAS2', 'Age came from a story she read. Excluded.'),
    ('RVPfdFRcNau', 'YODAS2 en123/273', 'Stated 26; meter borderline/old (6.42 / 4.64 / 5.70); live-stream vlog with music and many voices. Excluded.'),
    ('meyBP5YrzRy', 'YODAS2', 'Stated 20; meter OLD (3.52 / 2.70 / 2.36, model age 36-38). Excluded.'),
    ('dVU8ZTtqQZE', 'YODAS2', 'Meter old/borderline (4.33 / 6.27 / 4.72); 3 min. Excluded.'),
    ('NICnBAF68Ek', 'YODAS2', 'Stated 20; meter borderline (5.75 / 7.29 / 6.08); two people plus film audio. Excluded.'),
    ('zSYK1cofJg0', 'YODAS2 en109/306', 'Turning 23 (probably Australian); meter mixed (8.52 / 5.08 / 4.85); heavy music. Near miss, not in lineup.'),
    ('Xj5mOX27xZ0', 'YODAS2', 'Two women, noisy. Excluded.'),
    ('i3i6N-wLPZg', 'YODAS2', '19 at recording. Excluded.'),
    ('xbB0_Y_JzMY', 'YODAS2', 'A 16-year-old is present. Excluded.'),
    ('qB56K0c_xLI, nI_Tdh2KLyI, YVA7d2wmr9A, nWOQNTd6zXI, QRidAPlXEb0, du-bKqjeGyy', 'YODAS2', 'Male voice (meter p_female 0.0-0.11 or speaker F0 94-135 Hz). Excluded.'),
    ('HGlBVY17rF8', 'YODAS2', 'Probably a famous channel. Excluded.'),
    ('FErvqFKb-EM', 'YODAS2', 'Stated 22 (Houston) but only 3.4 min. Excluded.'),
    ('gqkgnhnrHyo, VG9KAdDdXwU', 'YODAS2', 'Sensitive health content. Skipped.'),
    ('ia_es_maegan', 'archive.org RunningforCade (CC BY 3.0)', 'Adult (mother of three, event organiser), meter young (7.57 / 8.27 / 7.81), but only 4.3 min of her speech and her sample may hold a host interjection. Reserve only; sample kept at work/reserve/ia_es_maegan.wav.'),
    ('Wikimedia Commons search results', 'commons.wikimedia.org', 'LMU campus tour (speaker is a high-school senior), Virginia Tech dorm tour (age unknown), Paige Lorenze (influencer), WMUK Hannah Jones (CC BY-SA, British, age unknown), CDC "Shana" (health topic). None qualified.'),
    ('Freesound voice clips', 'freesound.org', 'Short clips only; no profile states an age. Dead end, as in round 7.'),
]

BLOCKED = {
    'proxy_403_or_unreachable': ['www.youtube.com', 'm.youtube.com', '*.googlevideo.com', 'www.googleapis.com (YouTube Data API v3: 403 PERMISSION_DENIED)',
                                 'vimeo.com', 'api.vimeo.com', 'soundcloud.com', 'anchor.fm', 'feeds.simplecast.com', 'podcastindex.org',
                                 'api.openverse.org', 'zenodo.org', 'openslr.org', 'commonvoice.mozilla.org', 'datasets-server.huggingface.co',
                                 'PeerTube instances tried', 'dailymotion.com',
                                 'archive.org download servers: dn710708.ca.archive.org, dn711001.ca.archive.org, dn710301.ca.archive.org, ia601406.us.archive.org, ia801406.us.archive.org (archive.org metadata and search still work)',
                                 'search engines: bing.com, duckduckgo.com, google.com, search.brave.com, mojeek.com, searx instances, yandex.com'],
    'worked': ['huggingface.co (dataset files, LFS)', 'commons.wikimedia.org API', 'freesound.org HTML', 'archive.org/metadata and advancedsearch'],
}

out = {
    'finder': 'Creative Commons videos and audio on the open web (YouTube CC-BY via YODAS2, archive.org, Wikimedia Commons, Freesound)',
    'built': '2026-12-08',
    'judge_usd': 0.0,
    'judge_note': 'No Venice LLM judge was called. Age screening used the local youth meter (voice8/meter) and local Whisper only.',
    'candidates': cands,
    'excluded': [{'ids': a, 'source': b, 'reason': r} for a, b, r in EXCLUDED],
    'blocked_hosts': BLOCKED,
    'traffic_note': 'On disk the finder stayed under 1 GB (now about 0.3 GB). Over the network it read far more: about 15,600 YODAS2 transcript JSONs (~1 MB each, about 15 GB, held in memory only) and 37 streamed audio extractions from 1.48 GB tar.gz shards (tar stops at the member, so roughly 20-30 GB). This is above the ~3 GB guide if that guide counts network reads.',
}
json.dump(out, open(f'{W}/SOURCES_ccweb.json', 'w'), indent=1)
print('wrote', len(cands), 'candidates')
for c in cands:
    print(c['id'], c['minutes_available'], c['youth_meter']['median_score'], c['youth_meter']['p_child_max_over_clips'], c['sample_sha256'][:12])
