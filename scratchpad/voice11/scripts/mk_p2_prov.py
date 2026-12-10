import json, hashlib, statistics as st, time, sys
S = sys.argv[1]
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
man = json.load(open(f'{S}/partner2/p301_manifest.json'))
meas = json.load(open(f'{S}/partner2/p301_clips_measures.json'))
scr = json.load(open(f'{S}/partner2/SCREEN.json'))
yl = [json.loads(l) for l in open(f'{S}/partner2/youth_meter_p301.jsonl')]
info_line = [l.rstrip() for l in open(f'{S}/pulled/vctk_meta_dl/speaker-info.txt') if l.startswith('p301 ')][0]
upd = [l.rstrip() for l in open(f'{S}/pulled/vctk_meta_dl/update.txt') if 'p301' in l]
mrows = [l.split('\t') for l in open(f'{S}/partner2/p301_members_sha256.tsv') if l.strip()]
byc = {c['id']: c for c in meas['clips']}
P = {
 'role': 'Optional second timbre partner for round 11 (a lower-pitched adult Southern woman), for blends toward a low, ambiguous voice. Voice quality only; same distinctness bounds apply against her. Not a stranger in the distinctness set.',
 'written_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
 'speaker': {'corpus_id': 'p301', 'speaker_info_header': 'ID  AGE  GENDER  ACCENTS  REGION COMMENTS', 'speaker_info_line': info_line,
             'age': 23, 'gender': 'F', 'accent': 'American', 'region': 'North Carolina',
             'anonymous': 'yes: the corpus identifies speakers only by number; no name or other identity is published',
             'age_evidence': 'corpus metadata (speaker-info.txt read from the archive itself on 8 Dec 2026, sha256 ee6447ed..., identical to the round-10 copy): age 23 at recording; adult',
             'corpus_update_notes_for_this_speaker': upd or ['none (update.txt has no p301 entry)'],
             'southern_note': 'North Carolina is a Southern US state per the metadata; the read newspaper sentences may not carry much regional accent (not judged yet).'},
 'why_chosen': {'screen': 'adult (>= 21) American VCTK speakers; 6 screened on 3 mic2 sentences each (p310, p301, p294, p318, p362, p330: the two Southern speakers, then the four oldest adult women; men other than p311 and p345 are all under 21)',
                'rule': scr['rule'], 'result': [{k: r[k] for k in ('speaker', 'f0_median_hz', 'hnr_db', 'cpps_db', 'shimmer_pct', 'naturally_low_and_husky', 'southern_region')} for r in scr['speakers']],
                'candidates_hnr_median_db': scr['candidates_hnr_median_db'], 'pick': scr['pick'],
                'honest_read': 'p301 is the lowest-pitched candidate (about 170 Hz, vs her about 200 Hz) and somewhat breathy by CPPS (8.6 dB vs her 10.6), but NOT strongly husky: her HNR (14.4 dB) is higher (clearer) than her own clips (13.0 dB). Low and Southern by metadata, only mildly husky.'},
 'corpus': {'name': 'CSTR VCTK Corpus: English Multi-speaker Corpus for CSTR Voice Cloning Toolkit, version 0.92', 'publisher': 'Centre for Speech Technology Research (CSTR), University of Edinburgh',
            'landing_page': 'https://datashare.ed.ac.uk/handle/10283/3443', 'doi': 'https://doi.org/10.7488/ds/2645',
            'archive_url': 'https://datashare.ed.ac.uk/server/api/core/bitstreams/535f4286-e54c-4038-838c-a02285e32cb2/content', 'archive_file': 'VCTK-Corpus-0.92.zip',
            'archive_size_bytes': 11747302977, 'archive_etag_from_server': '"8a6ba2946b36fcbef0212cad601f4bfa"', 'archive_last_modified': 'Mon, 11 Nov 2019 06:30:58 GMT',
            'archive_downloaded_in_full': False,
            'how_fetched': 'Only p301 members read from the remote zip by HTTP range requests on the pod (dl venv, python -I), each CRC-32 checked against the zip directory and sha256 recorded; into a new empty dir.',
            'members_fetched': f'p301: {sum(1 for r in mrows if r[0].endswith(".flac"))} mic2 FLACs + {sum(1 for r in mrows if r[0].endswith(".txt"))} transcripts ({round(sum(int(r[1]) for r in mrows)/1e6,1)} MB)',
            'pod_dir': '/workspace/taylor/voice11/dl/vctk_p2_p301', 'members_sha256_tsv_local': f'{S}/partner2/p301_members_sha256.tsv',
            'members_sha256_tsv_sha256': sha(f'{S}/partner2/p301_members_sha256.tsv')},
 'licence': {'name': 'Creative Commons Attribution 4.0 International (CC BY 4.0)', 'url': 'http://creativecommons.org/licenses/by/4.0/legalcode',
             'evidence': ['README.txt section COPYING: "This corpus is licensed under the Creative Commons License: Attribution 4.0 International" (re-fetched 8 Dec 2026, sha256 ba814954..., md5 31b61bee... = DataShare listing)',
                          'license_text.txt published with the item: "Creative Commons License: Attribution 4.0 International" (re-fetched 8 Dec 2026, sha256 b34e1710..., md5 2946b37a... = DataShare listing)'],
             'readme_txt_url': 'https://datashare.ed.ac.uk/server/api/core/bitstreams/bb7edd96-5d96-4c0e-8989-1e45597e7b72/content',
             'license_text_url': 'https://datashare.ed.ac.uk/server/api/core/bitstreams/956a1688-0b59-428c-8a2f-10837433dde3/content',
             'attribution_to_use': 'Contains speech from the CSTR VCTK Corpus (version 0.92), Christophe Veaux, Junichi Yamagishi, Kirsten MacDonald, Centre for Speech Technology Research, University of Edinburgh, https://doi.org/10.7488/ds/2645, licensed CC BY 4.0. Modified.',
             'conditions': 'Credit the corpus as above and say it was modified; no endorsement implied.'},
 'partner_clips': {'pod_dir': '/workspace/taylor/voice11/partner2', 'mic': 'mic2', 'sr': man['sr'], 'processing': man['processing'],
                   'n_sentences': len(man['sents']), 'sentence_minutes': round(sum(r.get('dur_s', 0) for r in man['sents']) / 60, 2),
                   'clips': [{'id': c['id'], 'file': c['file'], 'dur_s': c['dur_s'], 'sentences': c['sentences'], 'sha256': c['sha256'], 'text': c['text'],
                              'f0_median_hz': byc[c['id']]['f0_median'], 'hnr_db': byc[c['id']]['hnr_db'], 'cpps_db': byc[c['id']]['cpps_db']} for c in man['clips']],
                   'manifest_local': f'{S}/partner2/p301_manifest.json'},
 'clip_measures_10': {'set_medians': meas['set_medians'], 'her_69_clip_medians_for_comparison': json.load(open(f'{S}/prep/her_low_husky_clips.json'))['set_medians']},
 'youth_meter_3_clips': {'note': 'meter calibrated on adult women; age model used only as a measuring tool', 'per_clip': [
     {'clip': y['file'].split('/')[-1], 'youth_score': y['youth_score'], 'verdict': y['verdict'], 'model_age_years': y['dnn']['dnn_age_years'],
      'child_prob': y['dnn']['dnn_p_child'], 'p_female': y['dnn']['dnn_p_female'], 'possible_minor_flag': any('minor' in f for f in y['flags'])} for y in yl],
     'caution': 'Model age 19.2-20.8 (listed age 23): she SOUNDS young. No possible-minor flag. Gate 2 needs built variants at model age >= 20, so keep her weight low and meter every blend that uses her.'},
}
json.dump(P, open(f'{S}/partner2/PROVENANCE.json', 'w'), indent=1, ensure_ascii=False)
print('ok', P['corpus']['members_fetched'], P['partner_clips']['n_sentences'], P['partner_clips']['sentence_minutes'])
