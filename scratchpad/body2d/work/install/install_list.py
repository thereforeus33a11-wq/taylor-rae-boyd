"""List (and with --copy, copy) the files of body2d/app that are new or changed against live. Skips data, vendor,
__pycache__, node_modules, .git, venice_key.txt and .pyc. Writes the list with sha256 of each source file.
usage: python3 install_list.py OUT_LIST [--copy]"""
import hashlib, os, shutil, sys
APP = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/body2d/app'
LIVE = '/home/user/kyoko-agent/taylor/live'
SKIP_D = {'data', 'vendor', '__pycache__', 'node_modules', '.git'}
def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def walk(root):
    out = {}
    for r, ds, fs in os.walk(root):
        rel = os.path.relpath(r, root)
        ds[:] = sorted(d for d in ds if not (d in SKIP_D and (rel == '.' or d in ('__pycache__', 'node_modules', '.git'))))
        for n in fs:
            if n == 'venice_key.txt' or n.endswith('.pyc'):
                continue
            p = os.path.join(r, n)
            out[os.path.relpath(p, root)] = p
    return out
a, l = walk(APP), walk(LIVE)
new = sorted(k for k in a if k not in l)
chg = sorted(k for k in a if k in l and sha(a[k]) != sha(l[k]))
only_live = sorted(k for k in l if k not in a)
lines = ['NEW %s %s' % (sha(a[k]), k) for k in new] + ['CHG %s %s' % (sha(a[k]), k) for k in chg]
open(sys.argv[1], 'w').write('\n'.join(lines) + '\n')
print('new', len(new), 'changed', len(chg), 'only in live', len(only_live), only_live[:10])
if '--copy' in sys.argv:
    for k in new + chg:
        d = os.path.join(LIVE, k)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copy2(a[k], d)
        assert sha(d) == sha(a[k]), k
        print('copied', k)
    print('copied', len(new) + len(chg))
