# For every line of the old doc that is gone from the new doc, look for any 30-char window of it in live tests/js/serve.py
import sys, os, re
old = open(sys.argv[1], encoding='utf-8').read().split('\n')
new = open(sys.argv[2], encoding='utf-8').read()
newlines = set(new.split('\n'))
gone = [l for l in old if l.strip() and l not in newlines]
root = sys.argv[3]
files = []
for d in ['tests', 'js']:
    for dp, dn, fn in os.walk(os.path.join(root, d)):
        for f in fn:
            if re.search(r'\.(mjs|js|py|json|html)$', f): files.append(os.path.join(dp, f))
files.append(os.path.join(root, 'serve.py'))
texts = {f: open(f, encoding='utf-8', errors='replace').read() for f in files}
hits = {}
for l in gone:
    for i in range(0, max(1, len(l) - 30), 7):
        w = l[i:i+30]
        if len(w) < 30: continue
        if w in new: continue   # still in the new doc somewhere
        for f, t in texts.items():
            if w in t:
                hits.setdefault((f, l[:70]), w)
for (f, l), w in sorted(hits.items()):
    print(os.path.relpath(f, root), '|', l, '| window:', w)
print('gone lines:', len(gone), 'hits:', len(hits))
