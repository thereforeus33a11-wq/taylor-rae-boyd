import re, sys
t = open(sys.argv[1]).read().split('\n')
pick = sys.argv[2:] 
i = 0
while i < len(t):
    m = re.match(r'^(\s*)not ok (\d+) - (.*)', t[i])
    if m and (not pick or m.group(2) in pick):
        ind = len(m.group(1))
        out = [t[i]]
        j = i + 1
        while j < len(t) and not re.match(r'^\s{0,%d}(ok|not ok) \d+' % ind, t[j]):
            if re.search(r'error:|expected|actual|location|at .*test\.mjs|operator|message', t[j]): out.append(t[j][:300])
            j += 1
        print('\n'.join(out[:14])); print('---')
        i = j
    else:
        i += 1
