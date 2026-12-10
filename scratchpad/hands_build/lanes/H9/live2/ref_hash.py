import hashlib, sys
sys.path.insert(0, sys.argv[1])
from hands import patterns as P
h = hashlib.sha256()
for k in P.KINDS:
    for a in P.ANGLES:
        for s in (4, 5, 7, 13, 24, 37, 60, 99, 120):
            for seed in ((None, 0, 1, 77, 4242) if k == 'leopard' else (None,)):
                r = {'kind': k, 'scale': s, 'angle': a}
                if seed is not None:
                    r['seed'] = seed
                lines, p = P.rows(r)
                h.update(b''.join(lines)); h.update(str(p).encode())
print(h.hexdigest())
