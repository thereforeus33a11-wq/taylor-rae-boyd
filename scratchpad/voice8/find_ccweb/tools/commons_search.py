"""Search Wikimedia Commons files (audio/video) and fetch licence + description metadata.
Usage: python commons_search.py out.json "query1" "query2" ...
"""
import sys, json, ssl, urllib.request, urllib.parse, time, re, html

API = 'https://commons.wikimedia.org/w/api.php'
ctx = ssl.create_default_context()
UA = {'User-Agent': 'voice-licence-research/0.1 (generic research client)'}

def api(params):
    params = dict(params, format='json', formatversion='2')
    url = API + '?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=UA)
    for k in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60, context=ctx) as r:
                return json.loads(r.read())
        except Exception as e:
            time.sleep(2 + 3 * k)
    return {}

def strip(s):
    return html.unescape(re.sub(r'<[^>]+>', ' ', s or '')).strip()

out = {}
for q in sys.argv[2:]:
    res = api({'action': 'query', 'list': 'search', 'srsearch': q, 'srnamespace': 6, 'srlimit': 100})
    titles = [x['title'] for x in res.get('query', {}).get('search', [])]
    for i in range(0, len(titles), 40):
        chunk = titles[i:i + 40]
        r = api({'action': 'query', 'titles': '|'.join(chunk), 'prop': 'imageinfo',
                 'iiprop': 'url|size|mime|extmetadata|mediatype', 'iiextmetadatafilter': 'LicenseShortName|LicenseUrl|Artist|ImageDescription|DateTimeOriginal|Credit|UsageTerms|Categories'})
        for p in r.get('query', {}).get('pages', []):
            ii = (p.get('imageinfo') or [{}])[0]
            em = ii.get('extmetadata', {})
            t = p['title']
            if t in out:
                out[t]['queries'].append(q); continue
            out[t] = {'title': t, 'queries': [q], 'url': ii.get('url'), 'page': ii.get('descriptionurl'),
                      'mime': ii.get('mime'), 'size': ii.get('size'), 'duration': ii.get('duration'),
                      'licence': strip(em.get('LicenseShortName', {}).get('value')),
                      'licence_url': strip(em.get('LicenseUrl', {}).get('value')),
                      'artist': strip(em.get('Artist', {}).get('value'))[:200],
                      'credit': strip(em.get('Credit', {}).get('value'))[:300],
                      'date': strip(em.get('DateTimeOriginal', {}).get('value'))[:60],
                      'desc': strip(em.get('ImageDescription', {}).get('value'))[:600],
                      'cats': strip(em.get('Categories', {}).get('value'))[:400]}
    print(q, len(titles), flush=True)
json.dump(out, open(sys.argv[1], 'w'), indent=1)
print('total', len(out))
