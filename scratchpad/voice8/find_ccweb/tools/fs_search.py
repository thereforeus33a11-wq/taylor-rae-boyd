"""Scrape Freesound web search (no login) for CC0 / Attribution sounds.
Usage: python fs_search.py <out.json> <query> [<query> ...]
Writes {sound_id: {...}} merged into out.json."""
import json, sys, os, re, html, time, urllib.request, urllib.parse

OUT = sys.argv[1]
QUERIES = sys.argv[2:]
LICS = ['Creative Commons 0', 'Attribution']
res = json.load(open(OUT)) if os.path.exists(OUT) else {}


def get(url):
    r = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (research client)'})
    return urllib.request.urlopen(r, timeout=60).read().decode('utf-8', 'replace')


def attr(block, name):
    m = re.search(name + r'="([^"]*)"', block)
    return html.unescape(m.group(1)) if m else None


for q in QUERIES:
    for lic in LICS:
        for page in (1, 2, 3):
            f = f'license:"{lic}"'
            url = 'https://freesound.org/search/?' + urllib.parse.urlencode({'q': q, 'f': f, 'g': '0', 'page': page})
            try:
                t = get(url)
            except Exception as e:
                print('ERR', q, lic, page, e); break
            blocks = t.split('class="bw-search__result"')[1:]
            n = 0
            for b in blocks:
                sid = attr(b, 'data-sound-id')
                if not sid: continue
                n += 1
                lm = re.search(r'title="License: ([^"]*)"', b)
                pm = re.search(r'title="Pack: ([^"]*)"', b)
                dm = re.search(r'<div class="max-h-60px-md-50px[^>]*>\s*([\s\S]*?)</div>', b)
                tags = re.findall(r'href="/browse/tags/([^/]+)/"', b)
                d = res.setdefault(sid, {})
                d.update({'id': sid, 'user': attr(b, 'data-username'), 'title': attr(b, 'data-title'),
                          'duration': float(attr(b, 'data-duration') or 0), 'mp3_lq': attr(b, 'data-mp3'),
                          'licence': html.unescape(lm.group(1)) if lm else None,
                          'pack': html.unescape(pm.group(1)) if pm else None,
                          'desc': html.unescape(re.sub(r'<[^>]+>', ' ', dm.group(1))).strip()[:400] if dm else '',
                          'tags': tags, 'page': f"https://freesound.org/people/{attr(b, 'data-username')}/sounds/{sid}/"})
                d.setdefault('queries', [])
                if q not in d['queries']: d['queries'].append(q)
            print(f'{q!r} {lic} p{page}: {n}')
            if n < 15: break
            time.sleep(0.5)
json.dump(res, open(OUT, 'w'), indent=1, ensure_ascii=False)
print('total', len(res))
