"""Stream the Common Voice 17.0 English validated.tsv (CC0; HF mirror fsicoli/common_voice_17_0, pinned revision) through
RAM and list contributors whose OWN self-reported labels on every validated clip are: gender female, age 'twenties'
(no clip labelled 'teens' or any other age), with a US / Southern accent description and >= MIN clips.
Nothing but the small result JSON is written. client_id is shortened to a 12-char prefix in the output.
python -I -B cv17scan.py <out.json> [min_clips=60]"""
import sys, re, json, time, collections, requests
URL = ('https://huggingface.co/datasets/fsicoli/common_voice_17_0/resolve/8262c16bf297c87a9cd88c51997c4758ed7a8ba2/'
       'transcript/en/validated.tsv')
OUT = sys.argv[1]; MIN = int(sys.argv[2]) if len(sys.argv) > 2 else 60
SOUTH = re.compile(r'(?i)south|texas|texan|georgia|alabama|tennessee|carolina|kentucky|virginia|mississippi|louisiana|'
                   r'oklahoma|arkansas|appalach|country|drawl|twang|florida|new orleans|cajun|dixie|houston|dallas|austin')
US = re.compile(r'(?i)united states|american|\busa?\b|midwest|south|texas|california|new york|boston|georgia|carolina')
t0 = time.time()
C = {}
hdr = None; n = 0
with requests.get(URL, stream=True, timeout=600) as r:
    r.raise_for_status(); buf = b''
    for chunk in r.iter_content(1 << 20):
        buf += chunk; lines = buf.split(b'\n'); buf = lines.pop()
        for l in lines:
            f = l.decode('utf-8', 'replace').split('\t')
            if hdr is None: hdr = {k: i for i, k in enumerate(f)}; continue
            if len(f) < len(hdr): continue
            n += 1
            g = f[hdr['gender']]
            cid = f[hdr['client_id']]
            d = C.setdefault(cid, {'n': 0, 'age': collections.Counter(), 'gender': collections.Counter(), 'acc': collections.Counter(), 'paths': []})
            d['n'] += 1; d['age'][f[hdr['age']] or '(blank)'] += 1; d['gender'][g or '(blank)'] += 1
            d['acc'][f[hdr['accents']] or '(blank)'] += 1; d['paths'].append(f[hdr['path']])
print('rows', n, 'clients', len(C), round(time.time() - t0), 's', flush=True)
res = []
for cid, d in C.items():
    if d['n'] < MIN: continue
    if set(d['age']) != {'twenties'}: continue
    if not all(k.startswith('female') for k in d['gender']): continue
    acc = ' | '.join(d['acc'])
    if not US.search(acc): continue
    res.append({'client12': cid[:12], 'n_clips': d['n'], 'age': dict(d['age']), 'gender': dict(d['gender']), 'accents': dict(d['acc']),
                'southern': bool(SOUTH.search(acc)), 'paths': d['paths'] if SOUTH.search(acc) else []})
res.sort(key=lambda x: (-x['southern'], -x['n_clips']))
json.dump({'source': URL, 'retrieved': time.strftime('%Y-%m-%d'), 'rows_read': n, 'min_clips': MIN, 'clients': res},
          open(OUT, 'w'), separators=(',', ':'))
print('eligible', len(res), 'southern', sum(x['southern'] for x in res))
for x in res[:40]: print(x['client12'], x['n_clips'], x['southern'], list(x['accents'])[:3])
