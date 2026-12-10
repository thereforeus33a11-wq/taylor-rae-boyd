"""List all sounds of a Freesound user (or a pack URL). Usage: python fs_user.py <out.json> <url_base>"""
import urllib.request, re, html, json, sys
import subprocess
def get(u):
    return subprocess.run(["curl","-s","-A","Mozilla/5.0",u],capture_output=True).stdout.decode("utf-8","replace")
def _old(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent':'Mozilla/5.0'}), timeout=60).read().decode('utf-8','replace')
out, base = sys.argv[1], sys.argv[2]
res = {}
for page in range(1, 60):
    t = get(base + ('&' if '?' in base else '?') + f'page={page}')
    bl = re.split(r'class="bw-player"', t)[1:]
    new = 0
    for b in bl:
        m = re.search(r'data-sound-id="(\d+)"', b)
        if not m or m.group(1) in res: continue
        sid = m.group(1); new += 1
        g = lambda n: (lambda mm: html.unescape(mm.group(1)) if mm else None)(re.search(n + r'="([^"]*)"', b))
        dm = re.search(r'<div class="max-h-60px-md-50px[^>]*>\s*([\s\S]*?)</div>', b)
        lm = re.search(r'title="License: ([^"]*)"', b)
        res[sid] = {'id': sid, 'user': g('data-username'), 'title': g('data-title'), 'duration': float(g('data-duration') or 0),
                    'mp3_lq': g('data-mp3'), 'desc': html.unescape(re.sub(r'<[^>]+>', ' ', dm.group(1))).strip()[:300] if dm else '',
                    'licence': lm.group(1) if lm else None}
    if new == 0: break
json.dump(res, open(out, 'w'), indent=1, ensure_ascii=False)
print(len(res), 'sounds', round(sum(x['duration'] for x in res.values())/60, 1), 'min')
