import sys, json, numpy as np
sys.path.insert(0,sys.argv[0].rsplit('/',1)[0])
from fig import *
ORIG='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/user_front_clothed_51489.png'
def crun(m,y,cx=832):
    for a,b in runs(m[y]):
        if a<=cx<b: return int(a),int(b)
def legs(m,y):
    rs=[(int(a),int(b)) for a,b in runs(m[y]) if b-a>40 and a>420 and b<1250]
    return rs
def meas(a):
    m=figure_mask(a); ys=np.where(m.any(1))[0]
    o={'top':int(ys[0]),'bottom':int(ys[-1])}
    hx=np.where(m[o['top']:488].any(0))[0]; o['head_box']=[int(hx[0]),o['top'],int(hx[-1]),488]; o['head_w']=int(hx[-1]-hx[0]); o['head_h']=488-o['top']
    r=crun(m,620); o['shoulder@620']=r[1]-r[0]
    best=min(((crun(m,y)[1]-crun(m,y)[0]),y) for y in range(860,1001) if crun(m,y))
    o['waist_min']=best[0]; o['waist_row']=best[1]
    r=crun(m,1050); o['upper_hip@1050']=r[1]-r[0]
    L=legs(m,1340); o['hip_below_skirt@1340']=L[-1][1]-L[0][0]
    for k,y in (('mid_thigh',1450),('knee',1700),('calf',1950),('ankle',2250)):
        L=legs(m,y); o[f'{k}@{y}']=(L[-1][1]-L[0][0]) if L else None; o[f'{k}_legs']=[b-a for a,b in L]
    return o,m
if __name__=='__main__':
    O=load(ORIG); base,mo=meas(O)
    fo=mo; yy=np.arange(H)[:,None]
    head_core=ndi.binary_erosion(fo&(yy<458),iterations=10)
    res={'original':base}
    for p in sys.argv[1:]:
        a=load(p); o,_=meas(a)
        o['head_core_identical_pct']=round(100*float((np.abs(a-O).max(2)==0)[head_core].mean()),3)
        res[p.split('/')[-1]]=o
    keys=['top','bottom','head_w','head_h','shoulder@620','waist_min','upper_hip@1050','hip_below_skirt@1340','mid_thigh@1450','knee@1700','calf@1950','ankle@2250']
    rows=[]
    for name,o in res.items():
        r={'name':name}
        for k in keys:
            v=o[k]; b=base[k]
            r[k]=v if name=='original' else {'px':v,'diff_px':v-b,'pct':round(100*(v-b)/b,1)}
        for k in ('mid_thigh_legs','knee_legs','calf_legs','ankle_legs','waist_row','head_box','head_core_identical_pct'):
            if k in o: r[k]=o[k]
        rows.append(r)
    print(json.dumps(rows,indent=0))
