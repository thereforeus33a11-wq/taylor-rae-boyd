"""For a LibriVox _64kb.mp3 URL, list same-section files on archive.org and print the highest-bitrate MP3 (original upload or _128kb)."""
import sys, json, re, subprocess
for u in sys.argv[1:]:
    m = re.search(r'archive\.org/download/([^/]+)/(.+)$', u)
    ident, fn = m.group(1), m.group(2)
    stem = re.sub(r'_64kb\.mp3$', '', fn)
    r = subprocess.run(['curl', '-s', '-m', '40', f'https://archive.org/metadata/{ident}/files'], capture_output=True, text=True)
    fs = json.loads(r.stdout).get('result', [])
    c = [f for f in fs if f['name'].startswith(stem) and f['name'].endswith('.mp3')]
    def br(f):
        try: return float(f.get('bitrate') or 0)
        except ValueError: return 0
    c.sort(key=lambda f: (-br(f), f['name']))
    print(json.dumps({'in': fn, 'options': [(f['name'], f.get('bitrate'), f.get('length'), f.get('size'), f.get('source')) for f in c],
                      'best': f'https://archive.org/download/{ident}/{c[0]["name"]}' if c else u}))
