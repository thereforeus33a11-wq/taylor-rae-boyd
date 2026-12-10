import os, re, sys
W, NS = sys.argv[1], sys.argv[2]
def conv(src, dst, subs):
    s = open(os.path.join(W, src)).read()
    s = re.sub(r'^set -e$', 'set +e', s, flags=re.M)
    s = re.sub(r'^cd "\$\(dirname "\$0"\)/[./]*"$', 'cd ' + W, s, flags=re.M)
    if subs:
        s = re.sub(r'sh tests/unit/(\w+)/run\.sh', lambda m: 'sh %s/unit_%s_run.sh' % (NS, m.group(1)), s)
    open(dst, 'w').write(s)
for d in sorted(os.listdir(os.path.join(W, 'tests/unit'))):
    if os.path.exists(os.path.join(W, 'tests/unit', d, 'run.sh')):
        conv('tests/unit/%s/run.sh' % d, os.path.join(NS, 'unit_%s_run.sh' % d), False)
conv('tests/run.sh', os.path.join(NS, 'run.sh'), True)
