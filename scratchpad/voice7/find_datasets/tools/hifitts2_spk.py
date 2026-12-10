"""Stream HiFiTTS-2 chapters json; per LibriVox speaker id: chapters, kept utterance minutes, urls (first 5). No audio."""
import urllib.request, ssl, re, json, sys
ctx = ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
url = sys.argv[1]; outp = sys.argv[2]
r = urllib.request.urlopen(url, context=ctx, timeout=600)
spk = {}
rc = re.compile(rb'"chapter_filepath": "(\d+)/(\d+)/')
ru = re.compile(rb'"url": "([^"]+)"')
rd = re.compile(rb'"offset": [\d.]+, "duration": ([\d.]+)')
n = 0
for line in r:
    m = rc.search(line)
    if not m: continue
    s = m.group(1).decode()
    x = spk.setdefault(s, {'chapters': 0, 'utt_min': 0.0, 'books': set(), 'urls': []})
    x['chapters'] += 1; x['books'].add(m.group(2).decode())
    x['utt_min'] += sum(float(v) for v in rd.findall(line)) / 60
    if len(x['urls']) < 5: x['urls'].append(ru.search(line).group(1).decode())
    n += 1
    if n % 20000 == 0: print(n, len(spk), flush=True)
for x in spk.values(): x['books'] = sorted(x['books']); x['utt_min'] = round(x['utt_min'], 1)
json.dump(spk, open(outp, 'w'))
print('DONE', n, len(spk), flush=True)
