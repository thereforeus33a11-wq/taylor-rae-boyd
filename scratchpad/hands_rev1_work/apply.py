#!/usr/bin/env python3
"""Exact-match edits for the hands docs, rev1 fix round.
Each edit: (file, old, new). old must occur exactly once, or the whole run stops before writing anything.
Renames (regex, counted) run after the exact edits."""
import re, sys, json, os

H = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands'
P1, P2, FU = 'PHASE1_DESIGN.md', 'PHASE2_OUTLINE.md', 'FOR_THE_USER.md'
sys.path.insert(0, os.path.dirname(__file__))
from edits_p1 import EDITS as E1
from edits_p2 import EDITS as E2
from edits_fu import EDITS as E3

texts = {f: open(os.path.join(H, f), encoding='utf-8').read() for f in (P1, P2, FU)}
log = []
bad = []
for f, edits in ((P1, E1), (P2, E2), (FU, E3)):
    t = texts[f]
    for i, (tag, old, new) in enumerate(edits):
        n = t.count(old)
        if n != 1:
            bad.append(f'{f} {tag}: old matched {n} times: {old[:90]!r}')
            continue
        t = t.replace(old, new)
        log.append((f, tag))
    texts[f] = t
if bad:
    print('\n'.join(bad)); sys.exit(1)

# Renames to the safety-switch build's item names (safety/DESIGN.md), on what is left after the exact edits.
RENAMES = [
    (r'App(\s+)blocklist', r'App\1allowlist'),
    (r'(?<!home screen )Settings(\s+)look-only', r'Settings\1and home screen look-only'),
    (r'(?<!Hourly )Cost(\s+)breaker', r'Hourly\1cost breaker'),
]
counts = {}
for f in (P1, P2, FU):
    for pat, rep in RENAMES:
        t2, n = re.subn(pat, rep, texts[f])
        texts[f] = t2
        counts[f'{f} {pat}'] = n
    counts[f'{f} @@'] = texts[f].count('@@')
    texts[f] = texts[f].replace('@@', ' ')
for f in (P1, P2, FU):
    open(os.path.join(H, f), 'w', encoding='utf-8').write(texts[f])
print(json.dumps({'exact_edits': len(log), 'per_file': {f: sum(1 for x in log if x[0] == f) for f in (P1, P2, FU)},
                  'renames': counts}, indent=1))
