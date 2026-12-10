#!/usr/bin/env python3
"""resolve.py FILE  -- replaces the FIRST conflict block (<<<<<<< .. >>>>>>>) in FILE with stdin.
Also appends a record (file, ours, theirs, resolution) to merge_a3/conflicts.jsonl."""
import sys, json, os
path = sys.argv[1]
src = open(path, encoding='utf-8').read()
lines = src.split('\n')
s = next(i for i, l in enumerate(lines) if l.startswith('<<<<<<< '))
m = next(i for i in range(s, len(lines)) if lines[i] == '=======')
e = next(i for i in range(m, len(lines)) if lines[i].startswith('>>>>>>> '))
ours = '\n'.join(lines[s+1:m]); theirs = '\n'.join(lines[m+1:e])
res = sys.stdin.read()
if res.endswith('\n'): res = res[:-1]
new = lines[:s] + ([res] if res != '' or True else []) + lines[e+1:]
if res == '' and len(sys.argv) > 2 and sys.argv[2] == '--empty':
    new = lines[:s] + lines[e+1:]
open(path, 'w', encoding='utf-8').write('\n'.join(new))
rec = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'conflicts.jsonl')
with open(rec, 'a', encoding='utf-8') as f:
    f.write(json.dumps({'file': path.split('/merge_a3/live/')[-1], 'line': s+1, 'ours': ours, 'theirs': theirs, 'resolution': res}) + '\n')
print(f'resolved conflict at line {s+1} in {path}; remaining: {sum(1 for l in new if l.startswith("<<<<<<< "))}')
