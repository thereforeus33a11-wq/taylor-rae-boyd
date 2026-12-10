"""python3 -I proj.py title "<title prefix>"  -> projects with readers per section
   python3 -I proj.py id <project id>"""
import sys, json, subprocess, urllib.parse
def api(params):
    u = 'https://librivox.org/api/feed/audiobooks/?' + urllib.parse.urlencode(params)
    r = subprocess.run(['curl', '-s', '-m', '90', u], capture_output=True, text=True).stdout
    try: return json.loads(r).get('books', [])
    except Exception: return []
mode, arg = sys.argv[1], sys.argv[2]
books = api({'title': '^' + arg, 'format': 'json', 'extended': 1, 'limit': 20}) if mode == 'title' else api({'id': arg, 'format': 'json', 'extended': 1})
for b in books:
    print(f"P{b['id']} | {b['title']} | {b.get('url_iarchive')} | {b.get('totaltime')} | {b.get('url_librivox')}")
    agg = {}
    for s in b.get('sections', []):
        for r in s['readers']:
            k = (r['reader_id'], r['display_name']); agg.setdefault(k, [0, 0]); agg[k][0] += 1; agg[k][1] += int(s.get('playtime') or 0)
    for (rid, n), (c, t) in sorted(agg.items(), key=lambda x: -x[1][1])[:12]:
        print(f"    reader {rid} {n}: {c} sections, {t/60:.1f} min")
