"""Build a per-reader table from the cached LibriVox API catalog (voice7/find_librivox/web/catalog/*.json, read-only).
For each reader: solo sections (one reader per section) with project id, archive identifier, recording date (YYMM code in
the archive identifier, else interpolated from the project id), playtime, URL. Output: work/readers.json"""
import json, glob, re, sys, os, bisect, gzip
CAT, OUT = sys.argv[1], sys.argv[2]
SPAN = float(sys.argv[3]) if len(sys.argv) > 3 else 8.0
LATE_MIN = float(sys.argv[4]) if len(sys.argv) > 4 else 20.0
books = []
for f in sorted(glob.glob(os.path.join(CAT, 'c*.json'))):
    try:
        books += json.load(open(f))['books']
    except Exception as e:
        pass
print('books', len(books))
ym = {}
for b in books:
    ia = (b.get('url_iarchive') or '')
    m = re.search(r'_(\d{2})(\d{2})(?:\.poem)?_librivox', ia)
    if m and 1 <= int(m.group(2)) <= 12 and 5 <= int(m.group(1)) <= 26:
        ym[int(b['id'])] = 2000 + int(m.group(1)) + (int(m.group(2)) - 0.5) / 12
pts = sorted(ym.items())
ids = [p[0] for p in pts]
# running median smoothing to make the id->date map monotone-ish
def date_of(pid):
    if pid in ym: return ym[pid], 'archive id YYMM'
    i = bisect.bisect_left(ids, pid)
    near = [pts[j][1] for j in range(max(0, i - 3), min(len(pts), i + 3))]
    near.sort()
    return (near[len(near) // 2] if near else None), 'interpolated from project id'
R = {}
FIRST = {}  # first PUBLISHED dated activity (solo or shared section, any language)
for b in books:
    pid = int(b['id'])
    d, how = date_of(pid)
    if not b.get('url_iarchive') or not d: continue
    for s in b.get('sections') or []:
        if not s.get('listen_url'): continue
        for rr in s.get('readers') or []:
            FIRST[rr['reader_id']] = min(FIRST.get(rr['reader_id'], 9999), d)
for b in books:
    if b.get('language') != 'English': continue
    pid = int(b['id'])
    d, how = date_of(pid)
    for s in b.get('sections') or []:
        rd = s.get('readers') or []
        if len(rd) != 1 or not s.get('listen_url'): continue
        rid = rd[0]['reader_id']
        try: pt = float(s.get('playtime') or 0)
        except ValueError: pt = 0
        r = R.setdefault(rid, {'name': rd[0].get('display_name'), 'secs': []})
        nsolo_book = len({(x.get('readers') or [{}])[0].get('reader_id') for x in b['sections'] if len(x.get('readers') or []) == 1})
        r['secs'].append({'pid': pid, 'date': round(d, 2) if d else None, 'date_how': how, 'pt': pt,
                          'url': s.get('listen_url'), 'title': b['title'][:80], 'sec': s.get('section_number'),
                          'stitle': (s.get('title') or '')[:60], 'nsec': int(b.get('num_sections') or 0),
                          'readers_in_book': nsolo_book, 'lv': b.get('url_librivox'), 'ia': b.get('url_iarchive'),
                          'dod': ';'.join(a.get('dod') or '' for a in b.get('authors') or []),
                          'author': ';'.join(((a.get('first_name') or '') + ' ' + (a.get('last_name') or '')).strip() for a in b.get('authors') or [])})
out = {}
for rid, r in R.items():
    ds = [s['date'] for s in r['secs'] if s['date']]
    if not ds: continue
    if sum(s['pt'] for s in r['secs']) < LATE_MIN * 60: continue
    # keep only readers with >= 20 min of solo audio recorded >= SPAN years after their first LibriVox recording
    first = FIRST.get(rid, min(ds))
    late = [s for s in r['secs'] if s['date'] and s['date'] >= first + SPAN]
    if sum(s['pt'] for s in late) < LATE_MIN * 60: continue
    early = sorted([s for s in r['secs'] if s['date'] and s['date'] <= first + 1], key=lambda s: s['date'])[:3]
    r['all_min'] = round(sum(s['pt'] for s in r['secs']) / 60, 1)
    r['secs'] = early + late
    for s in r['secs']:
        for k in ('lv', 'stitle', 'date_how'): s.pop(k, None)
    out[rid] = {'name': r['name'], 'all_solo_min': r['all_min'], 'late_min': round(sum(s['pt'] for s in r['secs']) / 60, 1), 'first': FIRST.get(rid, min(ds)), 'last': max(ds),
                'nproj': len({s['pid'] for s in r['secs']}), 'secs': r['secs']}
json.dump(out, gzip.open(OUT, 'wt'), separators=(',', ':'))
print('readers', len(out))
