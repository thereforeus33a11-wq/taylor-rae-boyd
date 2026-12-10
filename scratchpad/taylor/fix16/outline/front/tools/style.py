import numpy as np
from PIL import Image
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/'
def prof(a,lum,y,x0,step,maxn=30):
    # walk from background x0 in direction step; return ink width (sum coverage), core colour, band width, band colour
    bgL=201.0
    xs=[x0+step*k for k in range(maxn)]
    L=np.array([lum[y,x] for x in xs]); P=np.array([a[y,x] for x in xs])
    # find ink start: first L<150
    i=0
    while i<maxn and L[i]>150: i+=1
    if i>=maxn: return None
    core=L[i:i+10].min()
    # coverage
    j=i-1 if i>0 else i
    cov=0; k=j
    while k<maxn:
        if L[k]<=150 or (k>i and L[k]<170 and P[k][2]<P[k][0]): 
            c=np.clip((bgL-L[k])/(bgL-core),0,1) if L[k]<150 else 0
            cov+=c; k+=1
        elif k==j: k+=1
        else: break
    # band: following pixels with b>r+4 and lum>140
    bstart=k; n=0; cols=[]
    while k<maxn and P[k][2]>P[k][0]+4 and L[k]>120:
        n+=1; cols.append(P[k]); k+=1
    bc=np.median(np.array(cols),0).astype(int) if cols else None
    corecol=P[i+np.argmin(L[i:i+10])]
    return dict(ink=round(float(cov),1),core=corecol.tolist(),band=n,bandcol=None if bc is None else bc.tolist())
for name in ['clothed','bare']:
    a=np.array(Image.open(B+name+'_v14.png').convert('RGB')).astype(int)
    lum=0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
    bg=np.abs(a-200).max(2)<=12
    print('==',name)
    rows=[]
    for y in range(1260,2300,40):
        r=bg[y,400:1250]
        xs=np.nonzero(~r)[0]+400
        xl,xr=xs[0],xs[-1]
        L=prof(a,lum,y,xl-3,1); R=prof(a,lum,y,xr+3,-1)
        # inner edges of legs: gap between legs around x=800
        mid=np.nonzero(bg[y,700:900])[0]+700
        if len(mid):
            il=prof(a,lum,y,mid[0]+3,-1); ir=prof(a,lum,y,mid[-1]-3,1)
        else: il=ir=None
        rows.append((y,L,R,il,ir))
        f=lambda d: '-' if d is None else '%4.1f/%2d'%(d['ink'],d['band'])
        print(y,'outerL',f(L),'innerL',f(il),'innerR',f(ir),'outerR',f(R))
    import collections
    cores=[r[1]['core'] for r in rows if r[1]]+[r[2]['core'] for r in rows if r[2]]
    bands=[r[1]['bandcol'] for r in rows if r[1] and r[1]['bandcol']]+[r[2]['bandcol'] for r in rows if r[2] and r[2]['bandcol']]
    print('core median',np.median(np.array(cores),0),'band median',np.median(np.array(bands),0))
