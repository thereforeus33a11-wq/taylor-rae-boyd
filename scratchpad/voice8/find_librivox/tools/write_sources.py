import json, glob, os
F = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice8/find_librivox'
prov = json.load(open(F + '/work/prov.json'))
sj = json.load(open(F + '/judge/screen_flash.json')); mj = json.load(open(F + '/judge/minor_check.json'))
meter = {json.loads(l)['file'].split('/')[-1]: json.loads(l) for l in open(F + '/work/cand/meter.jsonl')}
asr = {json.loads(l)['file']: json.loads(l)['text'] for l in open(F + '/work/cand/asr.jsonl')}
rows = [json.loads(l) for f in sorted(glob.glob(F + '/work/screen1*.jsonl') + glob.glob(F + '/work/screen3_*.jsonl') +
        glob.glob(F + '/work/screen4.jsonl') + glob.glob(F + '/work/fix2_*.jsonl')) for l in open(f)]
CAND = {
 'lv8_iyer': dict(speaker='Anusha Iyer', cand='iyer_a', status='lineup', accent='Indian English (judge); not Southern',
   delivery='read (narrative non-fiction: Myths of the North American Indians); calm, clear', notes='Youngest-measuring voice here; clean studio-like recording. Calm rather than bubbly.'),
 'lv8_hale': dict(speaker='SaraHale', cand='hale_a', status='lineup', accent='judge heard "non-native English"; not Southern',
   delivery='read fiction with dialogue (Black Cat magazine story, 1900); dramatic, theatrical', notes='Judge: girlish=yes and breathy=yes, but its targeted under-18 check said no (confidence 2/10) and the meter shows no minor flag. Only 26 min of age-evidenced solo audio.'),
 'lv8_lipshaw': dict(speaker='Arielle Lipshaw', cand='lipshaw_b', status='lineup', accent='American / "Transatlantic" (judge heard a performed voice); not Southern',
   delivery='read first-person slangy fiction (My Actor-Husband, 1912): lively, conversational', notes='Liveliest of the four (judge liveliness 8/10) and the most material (242 min age-evidenced). Judges put her at 26-28, slightly above the 20-25 target; meter young (7.0-8.0 over 4 clips).'),
 'lv8_morabe': dict(speaker='Maria Morabe', cand='morabe_a', status='lineup', accent='Southern British (judge); not Southern US',
   delivery='read literary fiction (Woolf, A Haunted House); soft, gentle', notes='Lower pitch than the others (median F0 about 160 Hz) but the age model hears her as 22. Soft and breathy, not bubbly. 39 min age-evidenced.'),
 'lv8_kristing': dict(speaker='Kristin G.', cand='kristing_a', status='reserve (fails the judge-agreement rule)', accent='British RP (judge)',
   delivery='read children\'s fiction with dialogue (Outdoor Girls in the Saddle)', notes='Meter young (6.9-7.6) but both judge calls put her at 30. Not recommended under the brief; kept in samples_reserve/ only for comparison.'),
 'lv8_ksr': dict(speaker='Crln Yldz Ksr', cand='ksr_a', status='reserve (fails the judge-agreement rule)', accent='British RP (judge)',
   delivery='read romance fiction with dialogue (The Imperial Marriage)', notes='Meter young (6.4-7.8) but both judge calls put her at 35. Not recommended; kept in samples_reserve/ only for comparison. 507 min age-evidenced.'),
}
out_c = []
for cid, c in CAND.items():
    p = prov[cid]; rid = p['reader_id']; mt = meter[c['cand'] + '.wav']
    clips = [{'recorded': r['date'], 'file': r['url'].split('/')[-1], 'start_s': round(r['start'], 1), 'youth_score': r.get('score'),
              'verdict': r.get('verdict'), 'model_age': r.get('age'), 'p_child_max': r.get('p_child_max'), 'minor_flag': r.get('minor')}
             for r in rows if r['rid'] == rid and r.get('score') is not None]
    # drop the race-affected pass-2 rows (re-measured in fix2) by keeping the last row per (file,start)
    dd = {}
    for x in clips: dd[(x['file'], x['start_s'])] = x
    clips = sorted(dd.values(), key=lambda x: x['recorded'])
    a = sj[f'{cid}|gemini-3-5-flash|0']; b = mj[f'{cid}|gemini-3-5-flash']
    out_c.append({
        'id': cid, 'status': c['status'], 'speaker': c['speaker'], 'source': 'LibriVox (public domain), audio served by archive.org',
        'licence': 'Public domain (LibriVox public-domain dedication; archive.org licenseurl ' + str(p['sample_source']['ia_licenseurl']) + ')',
        'licence_url': 'https://librivox.org/pages/public-domain/',
        'reader_page': p['reader_page'], 'librivox_reader_id': rid,
        'age_evidence': {
            'type': 'LibriVox career span (indirect; no stated age exists for this reader)',
            'first_published_recording': p['first_published'],
            'sample_recorded': p['sample_source']['ia_publicdate'],
            'rule': 'sample and the counted minutes were recorded >= 8 years after her first published LibriVox recording, and that first-year recording itself shows no possible-minor flag on the youth meter',
            'earliest_recording_meter': [x for x in clips if x['recorded'] < float(p['first_published']['yymm'][:4]) + 1.5],
            'summary': (lambda y0, y1: f"First published LibriVox recording {p['first_published']['yymm']}; sample recorded {str(p['sample_source']['ia_publicdate'])[:7]} ({y1 - y0:.1f} years later). To be under 20 at the sample she would have had to publish her first recording at about age {20 - (y1 - y0):.0f} or younger, and that first-year recording measures as an adult voice with no minor flag.")(int(p['first_published']['yymm'][:4]) + (int(p['first_published']['yymm'][5:7]) - 1) / 12, int(str(p['sample_source']['ia_publicdate'])[:4]) + (int(str(p['sample_source']['ia_publicdate'])[5:7]) - 1) / 12)},
        'age_evidenced_minutes': p['age_evidenced_solo_minutes'], 'age_evidenced_from': p['age_evidenced_from'], 'age_evidenced_works': p['age_evidenced_works'],
        'minutes_available': p['age_evidenced_solo_minutes'],
        'accent': c['accent'], 'delivery': c['delivery'],
        'sample_wav': (F + '/samples/' if c['status'] == 'lineup' else F + '/samples_reserve/') + cid + '.wav',
        'sample': {'sha256': mt['sha256'], 'duration_s': mt['duration_s'], 'format': 'WAV mono 24 kHz 16-bit PCM', 'loudness': p['sample']['loudness'],
                   'cut_from_s': p['sample']['cut_start_s'], 'cut_to_s': p['sample']['cut_end_s'], 'transcript_asr': asr.get(c['cand'] + '.wav'),
                   'source_bytes_fetched': p['sample']['source_bytes_fetched'], 'source_range_sha256': p['sample']['source_range_sha256'],
                   'processing': 'decoded from the original 128 kb/s MP3 (byte range from file start), mono, 24 kHz, 20 ms fades, two-pass ffmpeg loudnorm I=-18 LUFS TP=-1.5 linear; no other processing'},
        'source_file': p['sample_source'],
        'youth_meter': {'sample': {'score': mt['youth_score'], 'verdict': mt['verdict'], 'model_age': mt['key_measures']['dnn_age_years'],
                                   'p_child_max': mt['dnn']['dnn_p_child_max'], 'f0_median': round(mt['key_measures']['f0_median'], 1),
                                   'hnr_db': round(mt['key_measures']['hnr_db_central'], 1), 'snr_db': mt['quality']['snr_db'], 'flags': mt['flags']},
                        'other_clips': clips},
        'judges': {'model': 'gemini-3-5-flash via Venice', 'screen_judge': {k: a.get(k) for k in ('age', 'accent_heard', 'liveliness', 'natural_talking', 'expressiveness', 'recording_quality', 'put_on', 'girlish', 'breathy', 'famous_person', 'voice_description', 'speakers')},
                   'minor_check': {k: b.get(k) for k in ('age_low', 'age_best', 'age_high', 'could_be_under_18', 'under_18_confidence', 'sounds_childlike', 'why')}},
        'retrieved': '2026-12-08', 'notes': c['notes']})
excluded = {
 'judge_flagged_possible_minor (sample deleted)': [
   {'speaker': 'Jane Park', 'reader_id': '7262', 'why': 'minor-check judge: could_be_under_18 = yes (confidence 4/10, best guess 21) although meter young 7.0-8.1 and career span 12 years (first published 2012-08, sample 2024-09)', 'deleted_sample_sha256': '4ef4bbddeb417afc326029e4c8093b0526eea8fecd0d6cf919ed5b0c07eacdc2'},
   {'speaker': 'Joanna Dębicka', 'reader_id': '10611', 'why': 'minor-check judge: could_be_under_18 = yes (confidence 3/10); screen judge heard 45 and flat; meter borderline 6.35 on the sample', 'deleted_sample_sha256': 'ba8a87429a7040e2c48f112295578e8028fdfda059523d9b6c67efe831f08201'}],
 'meter_flagged_possible_minor': ['Jennie Hughes (1977)', 'Rachel (7356)', 'skoval (3848)', 'Rosslyn Carlyle (9331)', 'Esther ben Simonid (8886)', 'Miriam Esther Gold (3994)', 'Woolly Bee (8012)', 'Jessie Yun (9508, on her earliest recording)'],
 'age_evidence_too_short (first published recording < 8 years before her young-sounding recordings)': [
   {'speaker': 'MaybeCordelia', 'reader_id': '14580', 'why': 'first published 2020-06; meter young 7.2-8.6 on children\'s fiction (673 min 2022-2026). A 2014 section claim exists only in an unfinished project, which can be claimed at any time, so it is not dated evidence. Strongest lively voice found, but held back under "when in doubt, exclude".'},
   {'speaker': 'Elsie Selwyn', 'reader_id': '13257', 'why': 'first published 2019-04; meter young 6.8-7.9; same unfinished-project issue'},
   {'speaker': 'Helen Cole', 'reader_id': '17863', 'why': 'first published 2023-01 (an earlier date was a catalog artefact); meter 4.7-7.4'},
   {'speaker': 'Annie Hendren', 'reader_id': '18759', 'why': 'RE-CHECKED as asked: 6 clips of her Black-Eyed Susan dialogue sections (2023) score 3.8-7.5, median about 4.8 (old/borderline), model age 29-36. She does not clearly sound young-adult, and her whole LibriVox career is two months (2023-09/10), so there is no age evidence either. Excluded.'},
   {'speaker': 'Savannah (7708), Emily Jarmard (3083), lv_andi', 'why': 'meter young in round 7 but careers of 0-3 years and no stated age: no age evidence'}],
 'meter_old_or_borderline': 'about 140 other women with long careers scored old or borderline on their latest recording (work/screen1_*.jsonl, screen5_*, screen7_*), e.g. Hester and Castille were not re-screened (rejected by the user).',
 'not_used': ['LibriTTS-R (CC BY 4.0): its audio comes from LibriSpeech, i.e. LibriVox recordings made before about 2014, and it has no age labels. For every candidate here the age-evidenced recordings are from 2016 or later, so LibriTTS-R cannot supply age-evidenced audio for them; its per-speaker gender list (SPEAKERS.txt on openslr.org) was also unreachable (host blocked).',
              'Very prolific or widely known LibriVox narrators (over about 20,000 solo minutes, plus well-known names such as Kara Shallenberg, Karen Savage, Cori Samuel, Ruth Golding, Annie Coleman Rothenberg) were not screened.']}
src = {
 'finder': 'voice8 find_librivox (LibriVox / LibriTTS-R)', 'retrieved': '2026-12-08',
 'licence': {'name': 'Public domain (LibriVox)', 'url': 'https://librivox.org/pages/public-domain/',
             'quotes': [{'url': 'https://librivox.org/pages/public-domain/', 'quote': 'LibriVox recordings are in the public domain, which means people can do anything they like with them.'},
                        {'url': 'https://librivox.org/pages/public-domain/', 'quote': 'LibriVox records only texts that are in the public domain (in the USA – see below for why ), and all our recordings are public domain (definitely in the USA, and maybe in your country as well, see below ).'},
                        {'url': 'https://librivox.org/pages/about-librivox/', 'quote': 'All our audio is in the public domain, so you may use it for whatever purpose you wish.'},
                        {'url': 'archive.org item metadata (each source_file below)', 'quote': 'licenseurl: http://creativecommons.org/publicdomain/mark/1.0/ (Kristin G. item: https://creativecommons.org/publicdomain/zero/1.0/)'}],
             'caveat': 'Public domain in the USA; the underlying texts used in the samples are by authors who died in 1955 or earlier (or are anonymous/1900 magazine pieces), so they are also out of copyright under life+70.'},
 'method': {
   'pool': 'Cached LibriVox API catalog (22,537 projects, voice7/find_librivox/web/catalog). Women with at least 8-20 min of solo English audio recorded >= 8 years after their first published LibriVox recording (YYMM code in the archive.org identifier). About 195 women screened.',
   'youth_meter': 'voice8/meter/youth_meter.py 1.0 (age model + HNR + H1-H2; calibrated so round-7 voices are old). 45 s of her latest solo section, then 2 more late clips, her earliest recording and the final sample. Audio streamed by HTTP range into memory; only tiny temp WAVs, deleted after scoring.',
   'judges': 'Venice gemini-3-5-flash, 2 blind calls per final sample: voice7/tools/screen_judge.py PROMPT (via tools/judge_flash.py) and voice8/find_commonvoice/tools/minor_check.py PROMPT. 8 samples x 2 = 16 calls.',
   'judge_usd_estimate': 0.2, 'judge_usd_basis': 'about 0.0123 USD per flash call on a 22-25 s clip (find_vctk measured 13 calls = 0.1596 USD)',
   'bug_fixed': 'Pass-2 meter runs had a temp-file name collision between parallel shards; all finalists were re-measured with the fixed script (work/fix2_*.jsonl). Only Lipshaw\'s Princess Pourquoi clip changed (8.6 -> 7.0).'},
 'candidates': out_c, 'excluded': excluded}
json.dump(src, open(F + '/SOURCES_librivox.json', 'w'), indent=1, ensure_ascii=False)
for c in out_c: print(c['id'], c['status'], c['age_evidenced_minutes'], c['youth_meter']['sample']['score'], c['judges']['screen_judge']['age'], c['judges']['minor_check']['age_best'], len(c['youth_meter']['other_clips']), [x['file'][:25] for x in c['age_evidence']['earliest_recording_meter']])
