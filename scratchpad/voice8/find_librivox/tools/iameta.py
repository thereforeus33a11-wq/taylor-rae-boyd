"""Print archive.org metadata (publicdate, licenseurl, title, creator) for LibriVox items given as URLs or identifiers."""
import sys, json, re, subprocess
for a in sys.argv[1:]:
    m = re.search(r'archive\.org/(?:download|details)/([^/]+)', a)
    ident = m.group(1) if m else a
    r = subprocess.run(['curl', '-s', '-m', '40', f'https://archive.org/metadata/{ident}/metadata'], capture_output=True, text=True)
    try:
        d = json.loads(r.stdout).get('result', {})
    except Exception:
        d = {}
    print(json.dumps({'id': ident, 'publicdate': d.get('publicdate'), 'licenseurl': d.get('licenseurl'),
                      'title': (d.get('title') or '')[:80], 'creator': d.get('creator')}))
