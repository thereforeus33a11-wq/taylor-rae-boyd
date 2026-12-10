import json, sys, glob, gzip
F = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice8/find_librivox'
d = json.load(gzip.open(F + '/work/readers.json.gz', 'rt'))
pat = sys.argv[1] if len(sys.argv) > 1 else 'screen1*.jsonl'
thr = float(sys.argv[2]) if len(sys.argv) > 2 else 5
n = 0; rows = []
for f in sorted(glob.glob(F + '/work/' + pat)):
    for l in open(f):
        x = json.loads(l); n += 1
        rows.append(x)
print('n', n)
for x in sorted(rows, key=lambda x: -(x.get('score') or -1)):
    nm = d.get(x['rid'], {}).get('name', '?')[:18]
    if 'error' in x: print(x['rid'], nm, 'ERR', x['error']); continue
    if x['score'] is not None and x['score'] >= thr:
        print(x['rid'], nm, x['score'], x['verdict'], 'age', x['age'], 'pch', x['p_child_max'], 'pf', x['p_female'], 'f0', round(x['f0'] or 0),
              'hnr', x['hnr'], 'snr', x['snr'], 'MINOR' if x['minor'] else '', x['date'], x['url'].split('/')[-1][:40])
