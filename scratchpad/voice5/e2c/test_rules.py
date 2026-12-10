"""Tests for texas_rules.py, and the byte-for-byte check against the JS module.
Usage: python test_rules.py [<corpus.json> <js_out.json>]
  1. test_cases.json (shared with test_rules.mjs) must match exactly; every preset is idempotent; outputs stay in vocab.
  2. With a corpus and the JS module's outputs on it (test_rules.mjs), every output string must be identical, and the
     SHA-256 of the UTF-8 bytes of all outputs must agree."""
import json, sys, os, hashlib
from texas_rules import texas, PRESETS
HERE = os.path.dirname(os.path.abspath(__file__))
vocab = json.load(open('/home/user/kyoko-agent/taylor/live/vendor/kokoro/models/kokoro/tokenizer.json'))['model']['vocab']
extra = set(' |')
fail = 0
cases = json.load(open(os.path.join(HERE, 'test_cases.json')))
for p, inp, want, why in cases:
    got = texas(inp, p)
    if got != want:
        fail += 1; print(f'FAIL {p} {inp!r} -> {got!r} (want {want!r}): {why}')
    for q in PRESETS:
        once = texas(inp, q)
        if texas(once, q) != once:
            fail += 1; print(f'FAIL not idempotent {q} {inp!r}')
        for c in once:
            if c not in vocab and c not in extra:
                fail += 1; print(f'FAIL {q} writes {c} (not in vocab)')
print(f'{len(cases)} cases x {len(PRESETS)} presets: ' + (f'{fail} FAILED' if fail else 'all passed'))
if len(sys.argv) == 3:
    corpus = json.load(open(sys.argv[1])); js = json.load(open(sys.argv[2]))
    diff = 0
    for p in PRESETS:
        py = [texas(s, p) for s in corpus]
        d = [i for i, (a, b) in enumerate(zip(py, js[p])) if a != b]
        diff += len(d) + abs(len(py) - len(js[p]))
        hp = hashlib.sha256('\n'.join(py).encode()).hexdigest()[:16]
        hj = hashlib.sha256('\n'.join(js[p]).encode()).hexdigest()[:16]
        changed = sum(a != b for a, b in zip(corpus, py))
        print(f'{p:4} {len(py)} strings, {changed} changed by the rules, py sha256 {hp} js {hj} '
              + ('IDENTICAL' if (hp == hj and not d) else f'DIFFER at {d[:5]}'))
        for i in d[:3]:
            print('   in ', corpus[i]); print('   py ', py[i]); print('   js ', js[p][i])
    fail += diff
sys.exit(1 if fail else 0)
