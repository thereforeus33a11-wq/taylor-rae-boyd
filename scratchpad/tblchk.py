import sys,re
def chk(path):
    L=open(path,encoding='utf-8').read().split('\n'); bad=[]
    i=0
    while i<len(L):
        if L[i].lstrip().startswith('|'):
            j=i
            while j<len(L) and L[j].lstrip().startswith('|'): j+=1
            def n(s): return len(re.findall(r'(?<!\\)\|', re.sub(r'`[^`]*`','',s)))
            hdr=n(L[i])
            for k in range(i,j):
                if n(L[k])!=hdr: bad.append((k+1,n(L[k]),hdr,L[k][:80]))
            i=j
        else: i+=1
    return bad
for p in sys.argv[1:]:
    print(p, chk(p))
