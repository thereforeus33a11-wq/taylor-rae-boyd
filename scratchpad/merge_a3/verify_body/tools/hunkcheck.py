import sys, difflib, collections
pre, live, merged, name = sys.argv[1:5]
a = open(pre, encoding='utf-8', errors='replace').read().splitlines()
b = open(live, encoding='utf-8', errors='replace').read().splitlines()
m = open(merged, encoding='utf-8', errors='replace').read().splitlines()
mc = collections.Counter(m)
ms = collections.Counter(x.strip() for x in m)
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
n = 0; bad = 0
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal': continue
    n += 1
    added = [x for x in b[j1:j2] if x.strip()]
    removed = [x for x in a[i1:i2] if x.strip()]
    miss_exact = [x for x in added if mc[x] == 0]
    miss_strip = [x for x in added if ms[x.strip()] == 0]
    still = [x for x in removed if mc[x] > 0 and x not in b]
    if miss_exact or still:
        bad += 1
        print(f'--- {name} hunk {n} pre {i1+1}-{i2} live {j1+1}-{j2}: {len(miss_exact)} added lines not exact in merged ({len(miss_strip)} not even stripped), {len(still)} removed lines still in merged')
        for x in miss_exact[:12]: print('   +MISSING', x[:220])
        for x in still[:6]: print('   -STILL  ', x[:220])
print(f'== {name}: {n} hunks, {bad} flagged')
