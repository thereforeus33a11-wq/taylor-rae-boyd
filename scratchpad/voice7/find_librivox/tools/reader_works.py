"""List a LibriVox reader's catalog (uses curl): python3 -I reader_works.py <reader_id> [pages]
Prints: project title | url | meta (Complete | Solo/Collaborative/Dramatic | language)"""
import sys, json, re, html, subprocess
rid = sys.argv[1]; maxp = int(sys.argv[2]) if len(sys.argv) > 2 else 6
out = []
for p in range(1, maxp + 1):
    u = f'https://librivox.org/reader/get_results?primary_key={rid}&search_category=reader&sub_category=&search_page={p}&search_order=alpha&project_type=either'
    r = json.loads(subprocess.run(['curl', '-s', '-m', '60', '-H', 'X-Requested-With: XMLHttpRequest', u], capture_output=True, text=True).stdout)
    t = r.get('results', '')
    if not t or t == 'No results': break
    for it in re.findall(r'<li class="catalog-result">([\s\S]*?)</li>', t):
        title = re.search(r'<h3>\s*<a href="([^"]+)">([\s\S]*?)</a>', it)
        meta = re.search(r'<p class="book-meta">([\s\S]*?)</p>', it)
        out.append((html.unescape(title.group(2)).strip() if title else '?', title.group(1) if title else '',
                    re.sub(r'\s+', ' ', html.unescape(meta.group(1))).strip() if meta else ''))
    if f'>{p+1}<' not in r.get('pagination', ''): break
for t, u, m in out: print(t, '|', u, '|', m)
print('TOTAL', len(out))
