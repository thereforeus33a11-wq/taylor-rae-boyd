import sys, json
sys.path.insert(0,'.')
import numpy as np
from PIL import Image
from rotgrid import rot_image
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
def lum(p): return 0.299*p[...,0]+0.587*p[...,1]+0.114*p[...,2]
def is_red(p): return (p[...,0]>95)&(p[...,1]<75)&(p[...,2]<80)&(p[...,0]>p[...,1]+50)
def is_skin(p): return (p[...,0]>150)&(p[...,0]>p[...,2]+30)&(p[...,1]>90)
def trace(A, xs, y0, y1, ink_L=75):
    out=[]
    for x in xs:
        col=A[y0:y1,x].astype(float)
        L=lum(col); red=is_red(col); skin=is_skin(col)
        # hem: find red rows
        ri=np.nonzero(red)[0]
        if len(ri)==0: out.append({'x':x}); continue
        # take the first red run
        runs=np.split(ri, np.nonzero(np.diff(ri)>3)[0]+1)
        r=runs[0]
        top=r[0]; bot=r[-1]
        # extend top through dark outline above
        t=top
        while t>0 and L[t-1]<110: t-=1
        b=bot
        while b+1<len(L) and L[b+1]<110: b+=1
        # skin after hem
        s=b+1
        while s<len(L) and not skin[s]: s+=1
        # under-curve ink: first row after s+3 with L<ink_L
        u=None
        for k in range(s+3,len(L)):
            if L[k]<ink_L: u=k; break
        # ink run
        ue=None
        if u is not None:
            ue=u
            while ue+1<len(L) and L[ue+1]<ink_L: ue+=1
        out.append({'x':x,'hem_top':y0+t,'red_top':y0+top,'red_bot':y0+bot,'hem_bot':y0+b,'skin_start':y0+s,
                    'ink_top':(y0+u) if u is not None else None,'ink_bot':(y0+ue) if ue is not None else None})
    return out
if __name__=='__main__':
    which=sys.argv[1]
    if which=='A':
        A=np.asarray(rot_image(U+'9a2d88df-image.jpg',25,(1880,800))).astype(int)
        res={'near':trace(A,range(1890,2066,2),760,880),'far':trace(A,range(1696,1860,2),760,880)}
    else:
        A=np.asarray(Image.open(U+'7570699c-image.png').convert('RGB')).astype(int)
        res={'right':trace(A,range(745,945,2),700,800),'left':trace(A,range(596,745,2),700,800)}
    json.dump(res,open(f'trace_{which}.json','w'),indent=0,default=int)
    for k,v in res.items():
        print(k)
        for d in v[::3]: print('  ',d)
