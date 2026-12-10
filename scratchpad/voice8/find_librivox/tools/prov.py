"""Provenance + age-evidence minutes for the final candidates. Writes work/prov.json.
For each reader: first published LibriVox recording (YYMM code of its archive.org identifier), the solo English minutes
recorded >= 8 years after it (the age-evidenced pool), the sample's source file with archive.org's own checksums."""
import json, glob, re, sys, subprocess, collections, hashlib, os
F = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice8/find_librivox'
CAT = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/find_librivox/web/catalog'
cands = json.load(open(F + '/work/final_cands.json'))  # id -> {rid, sample_url (archive download URL), cut}
want = {c['rid'] for c in cands.values()}
sec = collections.defaultdict(list); books = {}
for f in glob.glob(CAT + '/c*.json'):
    try: bs = json.load(open(f))['books']
    except Exception: continue
    for b in bs:
        ia = b.get('url_iarchive') or ''
        m = re.search(r'/details/([^/]+)$', ia)
        ident = m.group(1) if m else None
        mm = re.search(r'_(\d{2})(\d{2})(?:\.poem)?(?:_librivox|$)', ident or '')
        ym = (2000 + int(mm.group(1)), int(mm.group(2))) if mm else None
        for s in b.get('sections') or []:
            rd = s.get('readers') or []
            for r in rd:
                if r['reader_id'] in want:
                    sec[r['reader_id']].append({'ym': ym, 'ident': ident, 'n': len(rd), 'min': float(s.get('playtime') or 0) / 60,
                                                'lang': b.get('language'), 'url': s.get('listen_url'), 'title': b['title'],
                                                'lv': b.get('url_librivox'), 'pid': b['id'],
                                                'authors': [((a.get('first_name') or '') + ' ' + (a.get('last_name') or '')).strip() + (f" (d. {a.get('dod')})" if a.get('dod') else '') for a in b.get('authors') or []]})
def months(ym): return ym[0] * 12 + ym[1] - 1
out = {}
for cid, c in cands.items():
    rid = c['rid']; xs = sec[rid]
    pub = [x for x in xs if x['url'] and x['ym']]
    first = min(pub, key=lambda x: months(x['ym']))
    f8 = months(first['ym']) + 96
    late = [x for x in pub if x['n'] == 1 and x['lang'] == 'English' and months(x['ym']) >= f8]
    late_min = round(sum(x['min'] for x in late), 1)
    late_titles = collections.Counter()
    for x in late: late_titles[f"{x['title'][:50]} ({x['ym'][0]}-{x['ym'][1]:02d})"] += x['min']
    m = re.search(r'archive\.org/download/([^/]+)/(.+)$', c['sample_url'])
    ident, fn = m.group(1), m.group(2)
    meta = json.loads(subprocess.run(['curl', '-s', '-m', '40', f'https://archive.org/metadata/{ident}'], capture_output=True, text=True).stdout or '{}')
    fmeta = next((f for f in meta.get('files', []) if f['name'] == fn), {})
    md = meta.get('metadata', {})
    src = next((x for x in xs if x['ident'] == ident), {})
    wav = F + f'/samples/{cid}.wav' if os.path.exists(F + f'/samples/{cid}.wav') else F + f'/samples_reserve/{cid}.wav'
    out[cid] = {'reader_id': rid, 'reader_page': f'https://librivox.org/reader/{rid}',
                'first_published': {'yymm': f"{first['ym'][0]}-{first['ym'][1]:02d}", 'item': f"https://archive.org/details/{first['ident']}", 'title': first['title']},
                'age_evidenced_solo_minutes': late_min, 'age_evidenced_from': f"{(f8 // 12)}-{f8 % 12 + 1:02d}",
                'age_evidenced_works': {k: round(v, 1) for k, v in late_titles.most_common(8)},
                'sample_source': {'url': c['sample_url'], 'archive_item': f'https://archive.org/details/{ident}', 'file': fn,
                                  'librivox_project': src.get('lv'), 'title': src.get('title'), 'authors': src.get('authors'),
                                  'ia_publicdate': md.get('publicdate'), 'ia_licenseurl': md.get('licenseurl'),
                                  'ia_md5': fmeta.get('md5'), 'ia_sha1': fmeta.get('sha1'), 'ia_size': fmeta.get('size'), 'ia_length_s': fmeta.get('length')},
                'sample': {'path': wav, 'sha256': hashlib.sha256(open(wav, 'rb').read()).hexdigest() if os.path.exists(wav) else None, **c.get('cut', {})}}
    print(cid, json.dumps({k: out[cid][k] for k in ('first_published', 'age_evidenced_solo_minutes', 'age_evidenced_from')}), out[cid]['sample_source']['ia_publicdate'], out[cid]['sample_source']['ia_licenseurl'])
json.dump(out, open(F + '/work/prov.json', 'w'), indent=1)
