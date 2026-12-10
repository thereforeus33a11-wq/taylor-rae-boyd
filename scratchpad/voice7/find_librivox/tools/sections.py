"""python3 -I sections.py <librivox project url> [reader_id]  -> sec | chapter | reader | time | hq mp3 url"""
import sys, re, html, subprocess
u = sys.argv[1]; want = sys.argv[2] if len(sys.argv) > 2 else None
t = subprocess.run(['curl', '-s', '-m', '90', u], capture_output=True, text=True).stdout
tb = t[t.find('class="chapter-download"'):]
tot = 0
for row in re.findall(r'<tr>([\s\S]*?)</tr>', tb):
    cells = re.findall(r'<td>([\s\S]*?)</td>', row)
    if len(cells) < 4: continue
    hq = re.search(r'href="([^"]+)" class="chapter-name">([\s\S]*?)</a>', cells[1])
    rd = re.findall(r'reader/(\d+)">([^<]*)</a>', cells[2])
    tm = re.sub(r'<[^>]+>', '', cells[3]).strip()
    if want and want not in [r[0] for r in rd]: continue
    h, m, s = ([0, 0, 0] + [int(x) for x in tm.split(':') if x.isdigit()])[-3:]
    tot += h * 3600 + m * 60 + s
    print(re.sub(r'<[^>]+>|Play', '', cells[0]).strip(), '|', html.unescape(hq.group(2)).strip() if hq else '?', '|',
          ', '.join(f'{n}#{i}' for i, n in rd), '|', tm, '|', hq.group(1) if hq else '')
print(f'TOTAL {tot/60:.1f} min')
