"""Exact-replacement helper: sub.py FILE SPECFILE. SPECFILE holds blocks separated by lines '@@@@', each block
'OLD\n====\nNEW'. Every OLD must occur exactly once (or with a leading '!N ' line, exactly N times)."""
import sys
path, spec = sys.argv[1], sys.argv[2]
src = open(path, encoding='utf-8').read()
blocks = open(spec, encoding='utf-8').read().split('\n@@@@\n')
for i, b in enumerate(blocks):
    if not b.strip():
        continue
    n = 1
    if b.startswith('!'):
        first, b = b.split('\n', 1)
        n = int(first[1:].strip())
    old, new = b.split('\n====\n', 1)
    if old.endswith('\n') and not new.endswith('\n'):
        pass
    c = src.count(old)
    if c != n:
        sys.exit(f'block {i}: expected {n} got {c}: {old[:120]!r}')
    src = src.replace(old, new)
open(path, 'w', encoding='utf-8').write(src)
print(f'{path}: {len([b for b in blocks if b.strip()])} blocks applied')
