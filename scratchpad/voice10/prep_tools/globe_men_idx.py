"""Index GLOBE_V2 (CC0) adult male speakers with a plain United States English accent label, from voice6's metadata TSV
(rows in files.txt order; per-file row counts from run.log). Writes {spk: {acc, gender, age, dur, n, rows:[[path,row,dur]]}}."""
import collections, json, re, sys
G = sys.argv[1]; OUT = sys.argv[2]
files = [l.strip() for l in open(f'{G}/files.txt') if l.strip()]
cnt = {}
for l in open(f'{G}/run.log'):
    m = re.match(r'(\S+\.parquet) (\d+) rows', l)
    if m: cnt[m.group(1)] = int(m.group(2))
assert all(f in cnt for f in files), 'missing counts'
rows = [l.rstrip('\n').split('\t') for l in open(f'{G}/all.tsv')]
assert len(rows) == sum(cnt[f] for f in files), (len(rows), sum(cnt.values()))
idx = collections.defaultdict(lambda: {'acc': set(), 'gender': set(), 'age': set(), 'dur': 0.0, 'rows': []})
k = 0
for f in files:
    for r in range(cnt[f]):
        split, spk, acc, dur, gen, age = rows[k]; k += 1
        assert f.split('/')[-1].startswith(split)
        e = idx[spk]; e['acc'].add(acc); e['gender'].add(gen); e['age'].add(age); e['dur'] += float(dur); e['rows'].append([f, r, float(dur)])
sel = {}
for s, e in idx.items():
    if e['gender'] != {'male'} or not (e['age'] <= {'twenties', 'thirties'}) or len(e['age']) != 1: continue
    if e['acc'] != {'United States English'}: continue
    long = [x for x in e['rows'] if x[2] >= 2.5]
    if len(long) < 30 or e['dur'] < 150: continue
    sel[s] = {'acc': sorted(e['acc']), 'gender': sorted(e['gender']), 'age': sorted(e['age']), 'dur': round(e['dur'], 1), 'n': len(e['rows']),
              'n_ge_2p5s': len(long), 'rows': e['rows']}
print('US English adult men with >= 30 clips of >= 2.5 s:', len(sel))
for s in sorted(sel, key=lambda s: -sel[s]['dur'])[:60]:
    print(s, sel[s]['age'], sel[s]['n'], sel[s]['n_ge_2p5s'], round(sel[s]['dur'] / 60, 1), 'min')
json.dump(sel, open(OUT, 'w'))
