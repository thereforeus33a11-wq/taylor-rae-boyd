"""python3 -I solo_minutes.py <catalog dir> <reader id> [...]  -> minutes in English sections read by that reader alone,
split into all / dramatic-type projects (by title), with project counts."""
import sys, json, glob, collections
d, ids = sys.argv[1], set(sys.argv[2:])
res = {i: collections.Counter() for i in ids}; proj = {i: set() for i in ids}
for f in glob.glob(d + '/c*.json'):
    for b in json.load(open(f)).get('books', []):
        if b.get('language') != 'English': continue
        dram = 'dramatic' in (b.get('title') or '').lower()
        for s in b.get('sections', []):
            rs = [r['reader_id'] for r in s['readers']]
            for i in ids:
                if i in rs:
                    pt = int(s.get('playtime') or 0) / 60
                    res[i]['listed'] += pt
                    if len(rs) == 1: res[i]['solo'] += pt; proj[i].add(b['id'])
                    if dram: res[i]['dramatic_listed'] += pt
for i in ids: print(i, {k: round(v, 1) for k, v in res[i].items()}, 'solo_projects', len(proj[i]))
