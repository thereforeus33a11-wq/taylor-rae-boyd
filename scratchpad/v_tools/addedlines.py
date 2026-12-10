#!/usr/bin/env python3
# for every file alive3 modified: lines alive3 added (vs base) that are not in the merged file, and lines alive3
# removed (vs base) that are back in the merged file (and not in taylor's either)
import difflib, os, sys
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
B, A, M, T = S + '/alive3/base/live', S + '/alive3/live', S + '/merge_a3/live', '/home/user/kyoko-agent/taylor/live'
files = [l.split()[2] for l in open(S + '/alive3/deliver/FILES.txt') if l.startswith('M ')]
for f in files:
    rd = lambda r: open(os.path.join(r, f), encoding='utf-8', errors='replace').read().split('\n')
    b, a, m = rd(B), rd(A), rd(M)
    t = rd(T) if os.path.exists(os.path.join(T, f)) else b
    mset = set(m)
    tset = set(t)
    added, removed = [], []
    for op in difflib.SequenceMatcher(None, b, a, autojunk=False).get_opcodes():
        tag, i1, i2, j1, j2 = op
        if tag in ('replace', 'insert'):
            added += [x for x in a[j1:j2] if x.strip()]
        if tag in ('replace', 'delete'):
            removed += [x for x in b[i1:i2] if x.strip()]
    aset = set(a)
    miss = [x for x in added if x not in mset]
    back = [x for x in removed if x in mset and x not in aset]
    if miss or back:
        print('==', f, 'added-missing:', len(miss), 'removed-back:', len(back))
        for x in miss:
            print('   MISSING+', x[:220])
        for x in back:
            print('   BACK-', x[:220], '(in taylor)' if x in tset else '')
