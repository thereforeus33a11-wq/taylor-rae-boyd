"""Group GLOBE_V2 speaker ids that share many transcripts (the same recordings under two ids). Writes work/dupes.json."""
import json, os, collections
T = {}
for s in os.listdir('dl'):
    if os.path.exists(f'dl/{s}/meta.json'): T[s] = {c['transcript'] for c in json.load(open(f'dl/{s}/meta.json'))['clips']}
inv = collections.defaultdict(set)
for s, ts in T.items():
    for t in ts: inv[t].add(s)
pair = collections.Counter()
for t, ss in inv.items():
    ss = sorted(ss)
    for i in range(len(ss)):
        for j in range(i + 1, len(ss)): pair[(ss[i], ss[j])] += 1
par = {s: s for s in T}
def f(x):
    while par[x] != x: x = par[x]
    return x
links = []
for (a, b), n in pair.items():
    if n >= 0.3 * min(len(T[a]), len(T[b])) and n >= 5:
        par[f(a)] = f(b); links.append([a, b, n, len(T[a]), len(T[b])])
g = collections.defaultdict(list)
for s in T: g[f(s)].append(s)
groups = [sorted(v) for v in g.values() if len(v) > 1]
print('ids', len(T), 'unique people (est.)', len(g), 'dup groups', len(groups), 'sizes', collections.Counter(len(x) for x in groups))
json.dump({'groups': groups, 'links': links}, open('work/dupes.json', 'w'), indent=1)
