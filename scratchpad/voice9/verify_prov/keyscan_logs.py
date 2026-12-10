"""Exact-key scan of text-like files (log/txt/json/md/py/sh/out/err) under given roots. Prints file paths only."""
import os, sys
key = open('/tmp/claude-0/secret/rp_key', 'rb').read().strip()
ext = ('.log', '.txt', '.json', '.jsonl', '.md', '.py', '.sh', '.out', '.err', '.csv', '.yaml', '.yml', '.cfg', '.ini', '.env')
n = 0; hits = []
for root in sys.argv[1:]:
    for dp, dn, fn in os.walk(root):
        if '/venv' in dp or 'site-packages' in dp or '/.git' in dp: continue
        for f in fn:
            if not f.lower().endswith(ext) and '.' in f: continue
            p = os.path.join(dp, f)
            try:
                if os.path.getsize(p) > 50_000_000: continue
                b = open(p, 'rb').read()
            except Exception: continue
            n += 1
            if key in b: hits.append(p)
print('text files scanned', n)
for p in hits: print('HIT', p)
print('hits', len(hits))
