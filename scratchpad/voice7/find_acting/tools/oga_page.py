import subprocess, re, html, sys, json
out = {}
for slug in sys.argv[2:]:
    t = subprocess.run(['curl', '-s', '-A', 'Mozilla/5.0', f'https://opengameart.org/content/{slug}'], capture_output=True).stdout.decode('utf-8', 'replace')
    open(f'web/oga/{slug[:80]}.html', 'w').write(t)
    lic = re.findall(r'class="license-name"[^>]*>([^<]*)<', t) or re.findall(r'licenses/([a-z\-]+)/', t)
    author = re.findall(r'field-name-author-submitter[\s\S]*?<a href="/users/([^"]+)"', t)[:1]
    files = re.findall(r'href="(https://opengameart.org/sites/default/files/[^"]+)"', t)
    body = re.search(r'field-name-body[\s\S]*?<div class="field-item even"[^>]*>([\s\S]*?)</div>\s*</div>', t)
    desc = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', body.group(1)))).strip() if body else ''
    out[slug] = {'licence': sorted(set(lic)), 'author': author, 'files': sorted(set(files)), 'desc': desc[:700]}
    print('==', slug, out[slug]['licence'], author); print('  ', desc[:500]); print('  ', [f.split('/')[-1] for f in files][:12])
json.dump(out, open(sys.argv[1], 'w'), indent=1)
