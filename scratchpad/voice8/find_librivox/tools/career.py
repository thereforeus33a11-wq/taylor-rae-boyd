"""Career timeline of given LibriVox readers from the cached catalog: every section they read (solo or shared), with the
archive identifier's YYMM code when present. Prints first published recording and per-year solo minutes."""
import json, glob, re, sys, collections
CAT = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/find_librivox/web/catalog'
want = set(sys.argv[1:])
res = collections.defaultdict(list)
for f in glob.glob(CAT + '/c*.json'):
    try: books = json.load(open(f))['books']
    except Exception: continue
    for b in books:
        ia = b.get('url_iarchive') or ''
        m = re.search(r'_(\d{2})(\d{2})(?:\.poem)?_librivox', ia)
        ym = f'20{m.group(1)}-{m.group(2)}' if m else None
        for s in b.get('sections') or []:
            rd = s.get('readers') or []
            for r in rd:
                if r['reader_id'] in want:
                    res[r['reader_id']].append({'ym': ym, 'pid': int(b['id']), 'n_readers': len(rd), 'min': float(s.get('playtime') or 0) / 60,
                                                'title': b['title'][:40], 'url': s.get('listen_url'), 'ia': ia})
out = {}
for rid, v in res.items():
    pub = sorted([x for x in v if x['url'] and x['ym']], key=lambda x: x['ym'])
    nodate = [x for x in v if x['url'] and not x['ym']]
    unpub = [x for x in v if not x['url']]
    yr = collections.Counter()
    for x in pub:
        if x['n_readers'] == 1: yr[x['ym'][:4]] += x['min']
    out[rid] = {'first_pub': pub[0]['ym'] if pub else None, 'first_pub_item': pub[0]['ia'] if pub else None,
                'first_pub_title': pub[0]['title'] if pub else None, 'first_pub_url': pub[0]['url'] if pub else None,
                'n_pub_nodate': len(nodate), 'nodate_min_pid': min([x['pid'] for x in nodate], default=None),
                'unpub_pids': sorted({x['pid'] for x in unpub})[:5],
                'solo_min_by_year': {k: round(yr[k], 1) for k in sorted(yr)}}
    print(rid, json.dumps(out[rid]))
