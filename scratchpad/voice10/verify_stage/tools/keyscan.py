"""Scan a tree for the Runpod key (exact bytes) and key-like patterns. Prints file names and pattern labels only, never matched text."""
import os, re, sys
root = sys.argv[1]
key = open('/tmp/claude-0/secret/rp_key', 'rb').read().strip()
pats = {
    'rpa_': re.compile(rb'rpa_[A-Za-z0-9]{16,}'),
    'sk-': re.compile(rb'\bsk-[A-Za-z0-9_\-]{16,}'),
    'bearer_literal': re.compile(rb'Bearer\s+[A-Za-z0-9_\-\.]{20,}'),
    'venice_key': re.compile(rb'VENICE[-_][A-Z_\-]*KEY[-_][A-Za-z0-9_\-]{10,}'),
    'apikey_assign': re.compile(rb'(?i)(api[_-]?key|token|secret|authorization)\s*[:=]\s*["\']?[A-Za-z0-9_\-\.]{24,}'),
    'hf_': re.compile(rb'\bhf_[A-Za-z0-9]{20,}'),
    'aws': re.compile(rb'AKIA[0-9A-Z]{16}'),
}
n = 0; hits = 0
for dp, dn, fn in os.walk(root):
    for f in fn:
        p = os.path.join(dp, f)
        try:
            if os.path.islink(p):
                continue
            b = open(p, 'rb').read()
        except Exception as e:
            print('UNREADABLE', p, type(e).__name__); continue
        n += 1
        if key and key in b:
            print('EXACT_RUNPOD_KEY', p); hits += 1
        for lab, rx in pats.items():
            if rx.search(b):
                print('PATTERN', lab, p); hits += 1
print('files_scanned', n, 'hits', hits)
