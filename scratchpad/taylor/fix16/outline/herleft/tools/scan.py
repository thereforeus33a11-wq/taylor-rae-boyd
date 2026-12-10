import numpy as np, json, sys
from PIL import Image
from scipy import ndimage as ndi
from scipy.signal import savgol_filter
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft/'
O='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/herleft/census/'
def load(name):
    a=np.asarray(Image.open(B+name).convert('RGB')).astype(float)
    return a
def bgmask(a):
    # bg is neutral grey ~199-204
    r,g,b=a[...,0],a[...,1],a[...,2]
    m=(np.abs(r-g)<6)&(np.abs(g-b)<6)&(r>190)&(r<210)
    lab,n=ndi.label(m)
    sizes=ndi.sum(m,lab,range(1,n+1))
    keep=np.isin(lab,1+np.nonzero(sizes>400)[0])
    return keep
def lum(a): return 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
def scan(name,side,y0,y1):
    a=load(name); bg=bgmask(a); L=lum(a)
    res=[]
    W=a.shape[1]
    for y in range(y0,y1):
        row=bg[y]
        xs=np.nonzero(~row)[0]
        xs=xs[(xs>560)&(xs<1160)]
        if len(xs)==0: res.append(None); continue
        if side=='L':
            x=xs.min(); step=1
        else:
            x=xs.max(); step=-1
        # walk inward from first non-bg pixel
        seq=[]
        xx=x
        for k in range(0,40):
            seq.append((xx,L[y,xx],tuple(a[y,xx].astype(int))))
            xx+=step
        # outside halo: pixels from edge until first ink(<90)
        ink_start=None
        for k,(px,l,c) in enumerate(seq):
            if l<90: ink_start=k;break
        if ink_start is None:
            res.append(dict(y=y,edge=int(x),ink=0,halo=None,bandw=0,cut=True)); continue
        halo=[s for s in seq[:ink_start] if s[1]>206]
        k=ink_start; ink=0
        while k<len(seq) and seq[k][1]<90: ink+=1;k+=1
        # band: pixels after ink that are low-saturation (not skin) 
        bw=0; bl=[]
        while k<len(seq):
            c=np.array(seq[k][2]); sat=c.max()-c.min()
            if sat<45 and seq[k][1]>120: bw+=1; bl.append(seq[k][1]); k+=1
            else: break
        res.append(dict(y=y,edge=int(x),inkx=int(seq[ink_start][0]),ink=ink,halo=len(halo),haloL=max([h[1] for h in halo]) if halo else 0,bandw=bw,bandL=float(np.mean(bl)) if bl else 0,cut=False))
    return res
if __name__=='__main__':
    name,side,y0,y1=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
    r=scan(name,side,y0,y1)
    json.dump(r,open(O+f'scan_{name[:-4]}_{side}_{y0}_{y1}.json','w'))
    ys=[d['y'] for d in r if d]; ex=np.array([d.get('inkx',d['edge']) for d in r if d],float)
    sm=savgol_filter(ex,41,3)
    resid=ex-sm
    print('rows',len(r))
    prev=None
    for d,rr in zip([d for d in r if d],resid):
        flag=[]
        if d['cut']: flag.append('CUT')
        if abs(rr)>=1.5: flag.append(f'dev{rr:+.1f}')
        if d['ink']<=1: flag.append(f'thin{d["ink"]}')
        if prev and abs(d['ink']-prev['ink'])>=2: flag.append(f'wjump{prev["ink"]}->{d["ink"]}')
        if d.get('halo',0) and d['halo']>=1: flag.append(f'halo{d["halo"]}/{d["haloL"]:.0f}')
        if flag: print(d['y'],d.get('inkx'),d['ink'],d['bandw'],round(d.get('bandL',0)),' '.join(flag))
        prev=d
