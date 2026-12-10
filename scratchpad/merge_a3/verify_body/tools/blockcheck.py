import sys, difflib
pre, live, merged, name = sys.argv[1:5]
a = open(pre, encoding='utf-8').read().splitlines()
b = open(live, encoding='utf-8').read().splitlines()
mtext = '\n' + open(merged, encoding='utf-8').read() + '\n'
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal' or j2 - j1 < 3: continue
    blk = '\n' + '\n'.join(b[j1:j2]) + '\n'
    print(f'{name} live {j1+1}-{j2} ({j2-j1} lines): contiguous in merged = {blk in mtext}')
