"""Scan files for the Runpod key (exact + prefix/suffix fragments) and generic key-like patterns.
Prints ONLY file paths and pattern labels, never any matched value."""
import os, re, sys
roots = sys.argv[1:]
key = open('/tmp/claude-0/secret/rp_key', 'rb').read().strip()
assert len(key) >= 10
frags = {'rp_exact': key, 'rp_head10': key[:10], 'rp_tail10': key[-10:]}
pats = {
    'rpa_token': re.compile(rb'rpa_[A-Za-z0-9]{16,}'),
    'bearer_literal': re.compile(rb'Bearer\s+[A-Za-z0-9_\-\.]{20,}'),
    'sk_token': re.compile(rb'\bsk-[A-Za-z0-9_\-]{20,}'),
    'venice_key_assign': re.compile(rb'(?i)venice[_-]?(api[_-]?)?key\s*[=:]\s*["\']?[A-Za-z0-9_\-]{16,}'),
    'api_key_assign': re.compile(rb'(?i)(api[_-]?key|secret|token)\s*["\']?\s*[=:]\s*["\'][A-Za-z0-9_\-]{24,}["\']'),
    'authorization_hdr': re.compile(rb'(?i)authorization["\']?\s*[:=]\s*["\']?(bearer|basic)\s+[A-Za-z0-9_\-\.=]{16,}'),
}
nfiles = 0; hits = []
for root in roots:
    for dp, dn, fn in os.walk(root):
        for f in fn:
            p = os.path.join(dp, f)
            try: b = open(p, 'rb').read()
            except Exception as e: print('UNREADABLE', p, type(e).__name__); continue
            nfiles += 1
            for lab, fr in frags.items():
                if fr in b: hits.append((p, lab))
            for lab, rx in pats.items():
                if rx.search(b): hits.append((p, lab))
print('files scanned', nfiles)
for p, lab in hits: print('HIT', lab, p)
print('hits', len(hits))
