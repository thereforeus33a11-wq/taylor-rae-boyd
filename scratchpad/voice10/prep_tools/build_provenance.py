"""Write voice10/partner/PROVENANCE.json for the male timbre partner (VCTK p345) from the fetched metadata."""
import hashlib, json, sys, time
V = sys.argv[1]
D = f'{V}/partner/vctk_meta'
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def md5(p): return hashlib.md5(open(p, 'rb').read()).hexdigest()
head = json.load(open(f'{D}/archive_head.json'))
spk_line = [l.rstrip() for l in open(f'{D}/speaker-info.txt') if l.startswith('p345 ')][0]
header = open(f'{D}/speaker-info.txt').readline().rstrip()
upd = [l.strip() for l in open(f'{D}/update.txt') if l.startswith('p345')]
mem = [l.rstrip('\n').split('\t') for l in open(f'{D}/members_sha256.tsv')]
p345 = [m for m in mem if '/p345/' in m[0]]
man = json.load(open(f'{V}/partner/partner_manifest.json'))
f0 = json.load(open(f'{V}/partner/partner_f0.json'))
ym = [json.loads(l) for l in open(f'{V}/partner/youth_meter_p345.jsonl')]
ymc = json.loads(open(f'{V}/partner/youth_meter_p345_concat.jsonl').readline())
def yrow(d):
    return {'clip': d['file'].split('/')[-1], 'youth_score': d['youth_score'], 'verdict': d['verdict'],
            'model_age_years': round(d['dnn']['dnn_age_years'], 2), 'child_prob': round(d['dnn']['dnn_p_child'], 4),
            'p_female': round(d['dnn']['dnn_p_female'], 4), 'possible_minor_flag': any(f.startswith('POSSIBLE MINOR') for f in d['flags']),
            'flags': d['flags']}
P = {
 'role': 'Male timbre partner for the round-10 blend recipe (his voice quality only; accent, cadence and inflection come from the Southern source). Not a stranger in the distinctness set; the same distinctness bounds apply against him.',
 'written_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
 'speaker': {'corpus_id': 'p345', 'speaker_info_header': header, 'speaker_info_line': spk_line,
             'age': 22, 'gender': 'M', 'accent': 'American', 'region': 'Florida',
             'anonymous': 'yes: the corpus identifies speakers only by number; no name or other identity is published',
             'age_evidence': 'corpus metadata (speaker-info.txt in the archive): age 22 at recording; adult',
             'corpus_update_notes_for_this_speaker': upd,
             'backup_considered': 'p311 (21, M, American, Iowa) verified in the same file; not needed, kept as a stranger instead'},
 'corpus': {'name': 'CSTR VCTK Corpus: English Multi-speaker Corpus for CSTR Voice Cloning Toolkit, version 0.92 (Sept 2019)',
            'publisher': 'Centre for Speech Technology Research (CSTR), University of Edinburgh',
            'landing_page': 'https://datashare.ed.ac.uk/handle/10283/3443', 'doi': 'https://doi.org/10.7488/ds/2645',
            'archive_url': head['url'], 'archive_file': 'VCTK-Corpus-0.92.zip', 'archive_size_bytes': head['size_bytes'],
            'archive_md5_listed_by_datashare': '8a6ba2946b36fcbef0212cad601f4bfa',
            'archive_etag_from_server': head['headers'].get('ETag'), 'archive_last_modified': head['headers'].get('Last-Modified'),
            'archive_downloaded_in_full': False,
            'how_fetched': 'Only the needed members were read from the remote zip by HTTP range requests (central directory, then one range per file); every member was CRC-32 checked against the zip directory and its sha256 recorded. The whole 11.7 GB archive was never downloaded, so its MD5 was not recomputed (the server ETag equals the listed MD5).',
            'members_fetched': 'p345 all 397 sentences x mic1+mic2 and their transcripts; strangers p311 (all), p363, p226, p245, p256, p326, p347, p374 (40 each, mic1+mic2); speaker-info.txt, update.txt, wav48_silence_trimmed/log.txt',
            'pod_dir': '/workspace/taylor/voice10/dl/vctk'},
 'licence': {'name': 'Creative Commons Attribution 4.0 International (CC BY 4.0)', 'url': 'http://creativecommons.org/licenses/by/4.0/legalcode',
             'evidence': ['README.txt section COPYING: "This corpus is licensed under the Creative Commons License: Attribution 4.0 International"',
                          'license_text.txt published with the item: "Creative Commons License: Attribution 4.0 International"',
                          'DataShare item record dc.rights: "Creative Commons Attribution 4.0 International Public License"'],
             'readme_txt': {'url': 'https://datashare.ed.ac.uk/server/api/core/bitstreams/bb7edd96-5d96-4c0e-8989-1e45597e7b72/content',
                            'md5': md5(f'{D}/README.txt'), 'md5_listed': '31b61beec43565e27237dbb738566a7a', 'sha256': sha(f'{D}/README.txt')},
             'license_text_txt': {'url': 'https://datashare.ed.ac.uk/server/api/core/bitstreams/956a1688-0b59-428c-8a2f-10837433dde3/content',
                                  'md5': md5(f'{D}/license_text.txt'), 'md5_listed': '2946b37a07baeba80cea628909e28cae', 'sha256': sha(f'{D}/license_text.txt')},
             'attribution_to_use': 'Contains speech from the CSTR VCTK Corpus (version 0.92), Christophe Veaux, Junichi Yamagishi, Kirsten MacDonald, Centre for Speech Technology Research, University of Edinburgh, https://doi.org/10.7488/ds/2645, licensed CC BY 4.0. Modified.',
             'conditions': 'Credit the corpus as above and say it was modified; no endorsement implied. The newspaper sentences are from the Herald Glasgow, used with permission by the corpus authors.'},
 'files': {'speaker_info_sha256': sha(f'{D}/speaker-info.txt'), 'update_txt_sha256': sha(f'{D}/update.txt'),
           'p345_members_fetched': len(p345), 'p345_member_sha256_tsv_local': f'{D}/members_sha256.tsv',
           'p345_member_sha256_tsv_pod': '/workspace/taylor/voice10/dl/vctk/members_sha256.tsv'},
 'mic_choice': {'used': man.get('mic'), 'why': 'mic2 (Sennheiser MKH 800) is cleaner for this speaker: median SNR 47.5 dB, noise floor -65.5 dBFS vs mic1 (DPA 4035) 34.7 dB, -54.2 dBFS; the corpus notes mic1 has low-frequency noise'},
 'partner_clips': {'pod_dir': '/workspace/taylor/voice10/partner', 'sentences_dir': '/workspace/taylor/voice10/partner/sents (397 single sentences, 24 kHz)',
                   'clips_dir': '/workspace/taylor/voice10/partner/clips (10 reference clips)', 'manifest_pod': '/workspace/taylor/voice10/partner/manifest.json',
                   'processing': man['processing'],
                   'clips': [{k: c[k] for k in ('id', 'dur_s', 'text', 'sentences', 'sha256')} for c in man['clips']],
                   'n_sentences': len(man['sents']), 'sentence_minutes': round(sum(s['dur_s'] for s in man['sents']) / 60, 2)},
 'f0_10_clips': {'method': f0['method'], 'pooled': f0['pooled'], 'per_clip_median_hz': {k: v['median_hz'] for k, v in f0['clips'].items()}},
 'youth_meter': {'note': 'meter calibrated on women; for a man its age and minor flag are necessary checks, not sufficient',
                 'per_clip': [yrow(d) for d in ym], 'concat_3_clips_29_9s': yrow(ymc)},
}
json.dump(P, open(f'{V}/partner/PROVENANCE.json', 'w'), indent=1, ensure_ascii=False)
print('written', f'{V}/partner/PROVENANCE.json')
