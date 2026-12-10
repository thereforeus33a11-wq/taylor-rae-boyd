import re,sys
W='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/work/app/persona/Taylor_ID.txt'
spec=open(sys.argv[1]).read()
doc=open(W).read()
pairs=[]
for m in re.finditer(r'- Before(?: \(substring\))?: (`+)(.*?)\1\s*\n- After: (`+)(.*?)\3\s*$', spec, re.M):
    pairs.append((m.group(2).strip(), m.group(4).strip()))
m=re.search(r'Line 106, before: ``(.*?)``\s*\n- Line 106, after: ``(.*?)``', spec)
pairs.append((m.group(1).strip(), m.group(2).strip()))
m=re.search(r'\*\*D7\.[^\n]*\n- Before \(substring\): `(.*?)`\n- After: `(.*?)`', spec)
pairs.append((m.group(1),m.group(2)))
m=re.search(r'\*\*D11\.[^\n]*\n- Before \(substring\): `(.*?)`\n- After: `(.*?)`', spec)
pairs.append((m.group(1),m.group(2)))
m=re.search(r'\*\*D8\.[^\n]*\n- Before \(substring\): `(.*?)`\n- After: `(.*?)`', spec)
pairs.append((m.group(1),m.group(2)))
seen=set()
for b,a in pairs:
    if b in seen: continue
    seen.add(b)
    assert doc.count(b)==1,(b[:60],doc.count(b))
    doc=doc.replace(b,a)
print('applied',len(seen),file=sys.stderr)
# D3 insert
blk=re.search(r'six new lines:\n  ```\n(.*?)\n  ```', spec, re.S).group(1)
blk='\n'.join(l[2:] for l in blk.split('\n'))
cat='- CATTY: `that "fit" is a hostage situation. somebody check on her.`'
assert doc.count(cat)==1; doc=doc.replace(cat, cat+'\n'+blk)
# D10 insert after line containing "Never the same one twice running."
d10=re.search(r'\*\*D10\.[^\n]*\n- `(.*?)`', spec, re.S).group(1)
k='Never the same one twice running.\n'
assert doc.count(k)==1; doc=doc.replace(k, k+d10+'\n')
sys.stdout.write(doc)
