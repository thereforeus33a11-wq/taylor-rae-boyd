import sys,json,numpy as np
sys.path.insert(0,sys.argv[0].rsplit('/',1)[0] if '/' in sys.argv[0] else '.')
from fig import *
ROWS={'shoulder':620,'mid_thigh':1450,'knee':1700,'calf':1950,'ankle':2250}
def full_mask(a):
    return figure_mask(a)
    m=figure_mask(a)
    ol=ndi.binary_dilation(outline_mask(a,120),iterations=2)
    lab,n=ndi.label(~ol)
    # remove the enclosed gap between the legs
    for y in (1500,1600,1750,1900,2000,2100,2200,2300,2350):
        rs=runs(m[y]); 
        if not rs: continue
        s,e=max(rs,key=lambda r:r[1]-r[0]); cx=(s+e)//2
        l=lab[y,cx]
        if l==0: continue
        comp=lab==l; ys,xs=np.where(comp)
        if xs.max()-xs.min()<260 and ys.min()>1150 and a[comp].mean()<60: m&=~comp
    return m
def center_run(m,y,cx):
    rs=runs(m[y])
    best=None
    for s,e in rs:
        if s<=cx<e: return (int(s),int(e))
    return None
def legw(m,y,cx):
    rs=[(int(s),int(e)) for s,e in runs(m[y]) if e-s>40]
    rs=[r for r in rs if r[0]>420 and r[1]<1250]
    return rs
def measure(p):
    a=load(p); m=full_mask(a)
    ys=np.where(m.any(1))[0]; top,bot=int(ys[0]),int(ys[-1])
    xs=np.where(m[top:top+40].any(0))[0]; cx=832
    o={'top':top,'bottom':bot,'height':bot-top}
    # neck: narrowest center run 420..560
    nk=min(range(430,560),key=lambda y:(lambda r:(r[1]-r[0]) if r else 9999)(center_run(m,y,cx)))
    hm=m[top:nk]; hx=np.where(hm.any(0))[0]
    o['head_box']=[int(hx[0]),top,int(hx[-1]),nk]; o['head_w']=int(hx[-1]-hx[0]); o['head_h']=nk-top
    r=center_run(m,ROWS['shoulder'],cx); o['shoulder']=r[1]-r[0]; o['shoulder_run']=r
    best=(9999,0,None)
    for y in range(860,1040):
        r=center_run(m,y,cx)
        if r and r[1]-r[0]<best[0]: best=(r[1]-r[0],y,r)
    o['waist'],o['waist_y'],o['waist_run']=best
    best=(0,0,None)
    for y in range(1000,1320):
        r=center_run(m,y,cx)
        if r and r[1]-r[0]>best[0] and r[1]-r[0]<800: best=(r[1]-r[0],y,r)
    o['hip'],o['hip_y'],o['hip_run']=best
    for k in ('mid_thigh','knee','calf','ankle'):
        rs=legw(m,ROWS[k],cx)
        o[k+'_span']=(rs[-1][1]-rs[0][0]) if rs else None
        o[k+'_legs']=[e-s for s,e in rs]
    return a,m,o
if __name__=='__main__':
    res={}
    for p in sys.argv[1:]:
        a,m,o=measure(p); res[p]=o
    base=res[sys.argv[1]]
    keys=['top','bottom','height','head_w','head_h','shoulder','waist','hip','mid_thigh_span','knee_span','calf_span','ankle_span']
    print('%-22s'%'file'+''.join('%14s'%k for k in keys))
    for p,o in res.items():
        line='%-22s'%p.split('/')[-1][:22]
        for k in keys:
            v=o.get(k); b=base.get(k)
            if p==sys.argv[1] or v is None or not b: line+='%14s'%v
            else: line+='%14s'%('%d(%+.1f%%)'%(v,100*(v-b)/b))
        print(line)
    print(json.dumps({p.split('/')[-1]:{k:o[k] for k in ('waist_y','hip_y','mid_thigh_legs','knee_legs','ankle_legs','head_box')} for p,o in res.items()}))
