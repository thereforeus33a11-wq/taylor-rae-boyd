"""patch.py FILE OLDFILE NEWFILE: replace the exact text of OLDFILE (must occur once) in FILE by NEWFILE."""
import sys
f, o, n = sys.argv[1:4]
s = open(f).read()
old = open(o).read()
new = open(n).read()
k = s.count(old)
assert k == 1, 'old text occurs %d times' % k
open(f, 'w').write(s.replace(old, new))
print('patched', f)
