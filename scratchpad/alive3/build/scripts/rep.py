# tiny exact-replace helper: rep(path, [(old, new), ...]); every old must occur exactly once
import sys
def rep(path, pairs, count_ok=None):
    s = open(path, encoding='utf-8').read()
    for i, (a, b) in enumerate(pairs):
        n = s.count(a)
        if n != 1:
            raise SystemExit('%s: pair %d found %d times: %r' % (path, i, n, a[:120]))
        s = s.replace(a, b)
    open(path, 'w', encoding='utf-8').write(s)
    print('%s: %d edits' % (path, len(pairs)))
