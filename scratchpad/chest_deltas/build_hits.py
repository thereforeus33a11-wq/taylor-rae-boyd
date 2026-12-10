import os
#!/usr/bin/env python3
"""Builds chest_deltas/HITS.json and HITS.tsv from the curated list below (text files only; no images).
Entries: (source, path, line, kind[, anchor_regex]). source S = scratchpad, R = repo working tree (main),
B:<ref> = repo branch ref inside chest_deltas/_trb.git (fetched copy; the real repo is untouched)."""
import json, os, re, subprocess, sys

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
R = '/home/user/taylor-rae-boyd'
G = S + '/chest_deltas/_trb.git'
KEY = re.compile(r"flat[ -]?chest|flat,? male|flat male|soft[ -]pecs?|slight softness|softness to (?:the|his|your) pecs|"
                 r"no[- ]breasts?|not (?:the )?breasts|breasts?|\bbust\b|cleavage|under-?bust|under-?pec|a-?cup|\bAA\b|pudding|"
                 r"\bpecs?\b|pectoral|swell|chest|nipple|bandeau|mound|gland|flatter|isn.t flat|is not flat", re.I)

CUR = [l.rstrip('\n') for l in open(S + '/chest_deltas/curated.txt') if l.strip() and not l.startswith('#')]


def lines_of(src, path):
    if src == 'S':
        return open(os.path.join(S, path), encoding='utf-8', errors='replace').read().split('\n'), os.path.join(S, path)
    if src == 'R':
        return open(os.path.join(R, path), encoding='utf-8', errors='replace').read().split('\n'), os.path.join(R, path)
    if src == 'X':
        return open(path, encoding='utf-8', errors='replace').read().split('\n'), path
    ref = src.split(':', 1)[1]
    txt = subprocess.run(['git', '-C', G, 'show', f'{ref}:{path}'], capture_output=True, text=True).stdout
    names = {'W0a': 'origin work/canon-W0a 6dfc69b', 'W0b': 'origin work/canon-W0b 0c15e17', 'hs1': 'work/hands-s1 ee49e1d'}
    return txt.split('\n'), f'{R} [{names.get(ref, ref)}] {path}'


def heading(lines, i):
    for j in range(i, -1, -1):
        m = re.match(r'^(#{1,6})\s+(.*)', lines[j])
        if m:
            return m.group(2).strip()
    return ''


def snippet(line, anchor):
    rx = re.compile(anchor, re.I) if anchor else KEY
    m = rx.search(line)
    L = int(os.environ.get('SNIP', '420'))
    if len(line) <= L or not m:
        return line[:L].strip()
    a = max(0, m.start() - int(L * 0.35))
    b = min(len(line), m.end() + int(L * 0.55))
    # widen to word boundaries
    while a > 0 and line[a - 1] not in ' (|"': a -= 1
    while b < len(line) and line[b] not in ' )|"': b += 1
    return line[a:b].strip()


out = []
for row in CUR:
    parts = row.split('|')
    src, path, ln, kind = parts[0], parts[1], int(parts[2]), parts[3]
    anchor = parts[4] if len(parts) > 4 and parts[4] else None
    note = parts[5] if len(parts) > 5 else ''
    lines, shown = lines_of(src, path)
    text = lines[ln - 1]
    h = heading(lines, ln - 1) if path.endswith('.md') else ''
    where = f'L{ln}' + (f' (§ {h[:80]})' if h else '')
    if note:
        where += f' [{note}]'
    out.append(dict(file=shown, where=where, text=snippet(text, anchor), kind=kind))

json.dump(out, open(S + '/chest_deltas/' + os.environ.get('OUT', 'HITS.json'), 'w'), indent=1, ensure_ascii=False)
with open(S + '/chest_deltas/HITS.tsv', 'w') as f:
    for o in out:
        f.write('\t'.join([o['kind'], o['file'], o['where'], o['text'].replace('\t', ' ')]) + '\n')
print(len(out), 'hits')
from collections import Counter
print(Counter(o['kind'] for o in out))
