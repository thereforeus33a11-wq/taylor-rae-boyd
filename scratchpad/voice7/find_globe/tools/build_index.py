"""Map every GLOBE_V2 metadata row (voice6 scan, all.tsv) to its shard and row number, using the scan's run.log order.
Writes work/index.json: speaker -> {acc, gender, age, dur, rows: [[shard, row, dur], ...]}"""
import json, collections, sys
G = sys.argv[1]
order = [(l.split()[0], int(l.split()[1])) for l in open(G + '/run.log') if 'parquet' in l]
rows = [l.rstrip('\n').split('\t') for l in open(G + '/all.tsv', encoding='utf-8')]
assert sum(n for _, n in order) == len(rows)
spk = {}
i = 0
for path, n in order:
    for r in range(n):
        split, s, acc, dur, g, age = rows[i]; i += 1
        d = spk.setdefault(s, {'acc': set(), 'gender': set(), 'age': set(), 'dur': 0.0, 'rows': []})
        d['acc'].add(acc); d['gender'].add(g); d['age'].add(age); d['dur'] += float(dur); d['rows'].append([path, r, float(dur)])
for d in spk.values():
    for k in ('acc', 'gender', 'age'): d[k] = sorted(d[k])
json.dump(spk, open('work/index.json', 'w'))
# contiguity stats
nshards = collections.Counter(len({p for p, _, _ in d['rows']}) for d in spk.values())
nrg = collections.Counter(min(len({(p, r // 100) for p, r, _ in d['rows']}), 10) for d in spk.values() if d['dur'] > 120)
print('speakers', len(spk), 'shards per speaker', sorted(nshards.items())[:10])
print('row groups per speaker (>2 min)', sorted(nrg.items()))
