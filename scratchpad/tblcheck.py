import sys,re
def cells(line):
    s=line.strip()
    # remove escaped pipes and pipes in backticks
    s=re.sub(r'`[^`]*`','X',s)
    s=s.replace('\\|','X')
    return s.count('|')-1
for fn in sys.argv[1:]:
    lines=open(fn,encoding='utf-8').read().split('\n')
    infence=False
    n=None
    for i,l in enumerate(lines,1):
        if l.strip().startswith('```'):
            infence=not infence; continue
        if infence: continue
        if l.strip().startswith('|'):
            c=cells(l)
            if n is None: n=c; start=i
            elif c!=n: print(f"{fn}:{i}: {c} cells vs header {n} (table from {start})")
        else:
            n=None
