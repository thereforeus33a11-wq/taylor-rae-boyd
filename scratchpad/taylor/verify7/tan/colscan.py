import sys
from PIL import Image
f=sys.argv[1]; y0=int(sys.argv[2]); y1=int(sys.argv[3]); xs=[int(v) for v in sys.argv[4].split(',')]
axis=sys.argv[5] if len(sys.argv)>5 else 'col'
im=Image.open(f).convert('RGB'); p=im.load()
def cls(c):
    r,g,b=c
    if r<90 and g<90 and b<90: return '#'   # ink
    if b>r: return 'D'  # denim / bg grey-blue
    if abs(r-g)<12 and abs(g-b)<12: return 'g' # grey bg
    if r-g<=52 and r>=185: return 'P'
    if r-g<=52: return 'p'  # pale-ish dark
    return 't'
for x in xs:
    s=''.join(cls(p[x,y]) if axis=='col' else cls(p[y,x]) for y in range(y0,y1))
    # runs
    runs=[];cur=s[0];n=0;start=y0
    for i,ch in enumerate(s):
        if ch==cur: n+=1
        else: runs.append((cur,start,n)); cur=ch; start=y0+i; n=1
    runs.append((cur,start,n))
    print(axis,x,' '.join('%s%d@%d'%(c,n,st) for c,st,n in runs if n>=2))
