"""Build provenance records for kept LibriVox candidates and merge them into voice7/SOURCES.json and CREDITS.md.
python3 -I provenance.py <cands.json> <screen out dir> <find_librivox dir> <voice7 dir>
cands.json: list of {id, reader_id, speaker_label, project_url, file_url, author, author_dod, sample_start, sample_dur,
                     orig, solo_minutes, notes}"""
import sys, json, os, hashlib, subprocess, glob, datetime

LIC_EVIDENCE = [
    {'url': 'https://librivox.org/pages/public-domain/',
     'quote': 'LibriVox recordings are in the public domain, which means people can do anything they like with them. ... '
              'they can: sell them (for instance on ebay), broadcast them, put them in commercials, ... chop them up, remix them'},
    {'url': 'https://librivox.org/pages/public-domain/',
     'quote': 'if you record for LibriVox, all your recordings will be donated to the public domain'},
    {'url': 'https://librivox.org/pages/about-librivox/',
     'quote': 'All our audio is in the public domain, so you may use it for whatever purpose you wish.'},
    {'url': '(every LibriVox catalog page footer)',
     'quote': 'LibriVox recordings are Public Domain in the USA. If you are not in the USA, please verify the copyright status '
              'of these works in your own country before downloading'},
]


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout.strip())


def main():
    cands = json.load(open(sys.argv[1])); sdir, fdir, v7 = sys.argv[2:5]
    screens = {}
    for f in glob.glob(os.path.join(sdir, 'out*.json')):
        for k, v in json.load(open(f)).items():
            if k.endswith('|summary'): screens[k[:-8]] = v
    today = datetime.date.today().isoformat()
    recs = []
    for c in cands:
        wav = os.path.join(fdir, 'samples', c['id'] + '.wav'); orig = os.path.join(fdir, 'samples', c['orig'])
        r = {'id': c['id'], 'kind': 'real_person_recording', 'collection': 'LibriVox (via archive.org)',
             'speaker_label': c['speaker_label'], 'reader_page': f"https://librivox.org/reader/{c['reader_id']}",
             'project_url': c['project_url'], 'url': c['file_url'],
             'licence': 'Public domain (LibriVox public-domain dedication; archive.org licenseurl creativecommons.org/licenses/publicdomain/)',
             'licence_evidence': LIC_EVIDENCE,
             'text_author': c['author'], 'text_author_died': c['author_dod'],
             'retrieved': today, 'original_file': orig, 'original_sha256': sha(orig), 'original_duration_s': round(dur(orig), 2),
             'sample_wav': wav, 'sample_sha256': sha(wav), 'sample_duration_s': round(dur(wav), 2),
             'sample_cut': {'start_s': c['sample_start'], 'dur_s': c['sample_dur'], 'format': '16 kHz mono PCM16'},
             'minutes_available_solo': c['solo_minutes'], 'screen_summary': screens.get(c['id']),
             'extra_screens': {k: screens.get(k) for k in c.get('extra_screen_ids', [])},
             'notes': c.get('notes', ''), 'found_by': 'find_librivox'}
        recs.append(r)
    json.dump(recs, open(os.path.join(fdir, 'SOURCES_librivox.json'), 'w'), indent=1, ensure_ascii=False)
    # merge into shared SOURCES.json (list or dict keyed by id), never dropping other finders' entries
    sp = os.path.join(v7, 'SOURCES.json')
    cur = json.load(open(sp)) if os.path.exists(sp) else []
    if isinstance(cur, dict) and 'sources' in cur: lst = cur['sources']
    elif isinstance(cur, list): lst = cur
    else: lst = None
    if lst is None:  # dict keyed by id
        for r in recs: cur[r['id']] = r
    else:
        ids = {r['id'] for r in recs}
        lst[:] = [x for x in lst if not (isinstance(x, dict) and x.get('id') in ids)] + recs
    json.dump(cur, open(sp, 'w'), indent=1, ensure_ascii=False)
    # CREDITS.md: public domain needs no attribution, but add courtesy lines once
    cp = os.path.join(v7, 'CREDITS.md')
    txt = open(cp).read() if os.path.exists(cp) else '# Credits\n'
    if '## LibriVox (public domain)' not in txt:
        txt = txt.rstrip() + '\n\n## LibriVox (public domain)\nNo attribution is required for public-domain LibriVox recordings. Courtesy credits:\n'
    for r in recs:
        line = f"- {r['id']}: LibriVox recording read by \"{r['speaker_label']}\" ({r['reader_page']}), public domain. Source: {r['project_url']}"
        if r['id'] + ':' not in txt: txt = txt.rstrip() + '\n' + line + '\n'
    open(cp, 'w').write(txt)
    print('wrote', len(recs), 'records')


if __name__ == '__main__':
    main()
