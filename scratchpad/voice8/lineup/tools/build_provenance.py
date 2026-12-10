"""Assemble LINEUP_PROVENANCE.json for the round-8 listening pack.

Usage: python -I build_provenance.py <voice8_dir>
Reads (never modifies): screen/screen.json, screen/recut/*.json, find_*/SOURCES_*.json,
lineup/work/build_report.json. Writes lineup/LINEUP_PROVENANCE.json and lineup/SHA256SUMS.txt.
"""
import hashlib, json, os, sys

V8 = sys.argv[1]
L = os.path.join(V8, 'lineup')


def load(*p):
    with open(os.path.join(V8, *p)) as f:
        return json.load(f)


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


screen = load('screen', 'screen.json')
build = load('lineup', 'work', 'build_report.json')
src = {
    'vctk': load('find_vctk', 'SOURCES_vctk.json'),
    'ami': load('find_other', 'SOURCES_other.json'),
    'lv8': load('find_librivox', 'SOURCES_librivox.json'),
    'globe': load('find_commonvoice', 'SOURCES_commonvoice.json'),
    'ia': load('find_ccweb', 'SOURCES_ccweb.json'),
}
recut = load('screen', 'recut', 'ia_es_ashleyf_recut.json')


def finder_record(vid):
    fam = vid.split('_')[0]
    d = src[fam]
    c = d['candidates']
    items = c.items() if isinstance(c, dict) else [(x.get('id'), x) for x in c]
    for k, e in items:
        if k == vid:
            return fam, e
    raise SystemExit('no finder record for ' + vid)


DATASET = {
    'vctk': {k: src['vctk'][k] for k in ('dataset', 'licence', 'licence_url', 'licence_quote', 'licence_quote_source',
                                         'purpose_quote', 'attribution', 'official_landing', 'access_route',
                                         'age_evidence_source', 'selection_rule', 'sample_processing')},
    'ami': {'dataset': 'AMI Meeting Corpus', 'dataset_url': 'https://huggingface.co/datasets/edinburghcstr/ami',
            'official_page': 'https://groups.inf.ed.ac.uk/ami/download/', 'finder_retrieved': src['ami']['retrieved']},
    'lv8': {'dataset': 'LibriVox (audio served by archive.org)', 'licence': src['lv8']['licence'],
            'method': src['lv8']['method'], 'finder_retrieved': src['lv8']['retrieved']},
    'globe': {'datasets': src['globe']['datasets'], 'minor_rule_applied': src['globe']['minor_rule_applied'],
              'finder_retrieved': src['globe']['retrieved']},
    'ia': {'dataset': 'Internet Archive (archive.org)', 'finder': src['ia']['finder'], 'finder_built': src['ia']['built']},
}

ATTRIBUTION = {
    'vctk': src['vctk']['attribution'],
    'ami': 'AMI Meeting Corpus (AMI Consortium), CC BY 4.0, https://groups.inf.ed.ac.uk/ami/ . Cite: J. Carletta et al., '
           '"The AMI Meeting Corpus: A Pre-Announcement", MLMI 2005.',
    'lv8': 'LibriVox recording (public domain); no attribution required, credit given as courtesy.',
    'globe': 'Mozilla Common Voice 14.0 English (CC0 1.0) via GLOBE_V2 (MushanW/GLOBE_V2, CC0 1.0); no attribution required.',
    'ia': 'Everyday Superhumans podcast (Houma, Louisiana), episode of 2016-05-14, https://archive.org/details/AshleyFontenot, '
          'CC BY 3.0 (archive.org licenseurl; show notes say CC BY 4.0: "use our podcast as you please as long as you give us a name drop").',
}

SCREEN_KEYS = ('speaker', 'source', 'licence', 'licence_url', 'licence_quote', 'age_evidence', 'accent_reported', 'delivery',
               'minutes_usable', 'audio_format', 'sample_sha256', 'finder_sample_sha256', 'meter_sample', 'meter_other_clips',
               'listen_proxy', 'finder_judges', 'drops', 'holds', 'notes', 'status', 'rank', 'lineup_slot', 'why', 'likeness')

bv = {v['slot']: v for v in build['voices']}
ver = {c['file']: c for c in build['verify']}
voices = []
for e in sorted(screen['lineup'], key=lambda x: x['slot']):
    n = e['slot']
    vid = e['id']
    fam, frec = finder_record(vid)
    cand = screen['candidates'][vid]
    mp3 = os.path.join(L, 'Voice_%02d.mp3' % n)
    b = bv[n]
    rec = {
        'voice': 'Voice %02d' % n,
        'file': 'Voice_%02d.mp3' % n,
        'file_sha256': sha256(mp3),
        'internal_id': vid,
        'screen_rank': e['rank'],
        'licence': e['licence'],
        'licence_url': e['licence_url'],
        'licence_quote': cand.get('licence_quote'),
        'attribution': ATTRIBUTION[fam],
        'age_evidence': e['age_evidence'],
        'accent': e['accent'],
        'minutes_available': e['minutes'],
        'likeness': e['likeness'],
        'retrieved': frec.get('retrieved') or src[fam].get('retrieved') or src[fam].get('built'),
        'file_chain': [
            {'step': 'upstream source audio', 'detail': 'see finder_record (URLs, shard/row ids or archive file, byte-range or LFS sha256)'},
            {'step': 'finder sample', 'path': e['sample_wav'] if vid != 'ia_es_ashleyf' else frec.get('sample_wav'),
             'sha256': cand.get('finder_sample_sha256')},
            {'step': 'screen listen file (input to this pack)', 'path': e['listen_file'], 'sha256': b['source_wav_sha256'],
             'duration_s': b['source_duration_s'], 'measure': b['source_measure']},
            {'step': 'pack pre-encode WAV (44.1 kHz float)', 'path': b['pre_encode_wav'], 'sha256': b['pre_encode_sha256'],
             'gain_db': b['gain_db'], 'measure': b['pre_encode_measure'], 'processing': build['chain']},
            {'step': 'pack MP3', 'path': mp3, 'sha256': sha256(mp3), 'verify': ver['Voice_%02d.mp3' % n]},
        ],
        'screen_record': {k: cand.get(k) for k in SCREEN_KEYS if k in cand},
        'finder_record': frec,
        'dataset_record': DATASET[fam],
    }
    if vid == 'ia_es_ashleyf':
        rec['recut'] = {'screen_recut_record': cand.get('recut'), 'recut_json': recut,
                        'note': 'The finder sample (sha256 %s) held a brief male host interjection; the screen re-cut three '
                                'guest-only stretches from the same source mp3 and left out her self-introduction. '
                                'The pack uses the re-cut.' % cand.get('finder_sample_sha256')}
        rec['file_chain'][0] = {'step': 'upstream source audio', 'url': frec.get('source_url'), 'item_page': frec.get('item_page'),
                                'local_copy': frec.get('source_file_used'), 'sha256': frec.get('source_sha256'),
                                'sha1_matches_archive_metadata': frec.get('source_sha1_matches_archive_metadata')}
    voices.append(rec)

comb = os.path.join(L, 'ALL_VOICES_lineup.mp3')
out = {
    'title': 'Taylor voice lineup, round 8: listening pack provenance',
    'built': '2026-12-08',
    'builder': 'voice8/lineup/tools/build_pack.py and build_provenance.py (CPU only; no judge calls; no downloads)',
    'input': {'screen_json': os.path.join(V8, 'screen', 'screen.json'), 'screen_json_sha256': sha256(os.path.join(V8, 'screen', 'screen.json'))},
    'processing': build['chain'],
    'mp3_format': build['mp3'],
    'target_lufs': build['target_lufs'],
    'voices': voices,
    'combined': {'file': 'ALL_VOICES_lineup.mp3', 'sha256': sha256(comb), 'layout': build['combined']['layout'],
                 'duration_s': build['combined']['duration_s'], 'timestamps': build['combined']['timestamps'],
                 'pre_encode_wav': build['combined']['pre_encode_wav'], 'pre_encode_sha256': build['combined']['pre_encode_sha256'],
                 'chapters': 'ID3v2 CHAP frames, one per voice', 'verify': ver['ALL_VOICES_lineup.mp3']},
    'not_in_pack': {'reserves': screen['reserves'], 'held_for_licence': screen['held'], 'dropped': screen['dropped']},
    'rules_applied_by_screen': screen['rules'],
}
with open(os.path.join(L, 'LINEUP_PROVENANCE.json'), 'w') as f:
    json.dump(out, f, indent=1, ensure_ascii=False)

names = ['Voice_%02d.mp3' % v['slot'] for v in build['voices']] + ['ALL_VOICES_lineup.mp3', 'ALL_VOICES_timestamps.txt',
                                                                    'LINEUP_PROVENANCE.json']
if os.path.exists(os.path.join(L, 'LINEUP.md')):
    names.append('LINEUP.md')
with open(os.path.join(L, 'SHA256SUMS.txt'), 'w') as f:
    for nm in names:
        f.write('%s  %s\n' % (sha256(os.path.join(L, nm)), nm))
print('voices', len(voices), 'bytes', os.path.getsize(os.path.join(L, 'LINEUP_PROVENANCE.json')))
