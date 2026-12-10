import numpy as np, sys, json
sys.path.insert(0,'tools')
from figmask import figmask
from runs import runs
def leg_runs(m,y,xa,xb):
    r=[(a,b) for a,b in runs(m[y]) if b-a>25 and a<xb and b>xa]
    return r
for k,mid in [('af7',770),('fb',800)]:
    m=figmask(k)
    res={}
    # waist: narrowest torso run containing mid between y 700 and 900 (torso run = run containing mid)
    def trun(y,mx):
        for a,b in runs(m[y]):
            if a<=mx<=b: return a,b
        return None
    best=None
    for y in range(700,960,2):
        mx=mid if k=='fb' else int(797+(762-797)*(y-401)/(846-401))
        r=trun(y,mx)
        if r and (best is None or r[1]-r[0]<best[1]): best=(y,r[1]-r[0]+1,r)
    res['waist_min']=best
    # hips: widest torso run between 1050 and crotch
    cr=1162 if k=='af7' else 1176
    bh=None
    for y in range(1050,cr,2):
        mx=mid if k=='fb' else 775
        r=trun(y,mx)
        if r and (bh is None or r[1]-r[0]>bh[1]): bh=(y,r[1]-r[0]+1,r)
    res['hip_max']=bh
    # knee width at patella centre per leg, calf max, ankle min
    kn=1628 if k=='af7' else 1648
    for nm,(xa,xb) in {'R':(550,780),'L':(800,1100)}.items():
        r=leg_runs(m,kn,xa,xb); res['knee_w_'+nm]=[(a,b,b-a+1) for a,b in r]
        cm=None
        for y in range(kn+60,kn+400,4):
            rr=leg_runs(m,y,xa,xb)
            if rr:
                w=max(b-a+1 for a,b in rr)
                if cm is None or w>cm[1]: cm=(y,w)
        res['calf_max_'+nm]=cm
        am=None
        for y in range(2080,2240,2):
            rr=leg_runs(m,y,xa,xb)
            if rr:
                w=max(b-a+1 for a,b in rr)
                if am is None or w<am[1]: am=(y,w)
        res['ankle_min_'+nm]=am
        # thigh just below crotch
        rr=leg_runs(m,cr+30,xa,xb); res['thigh_w_'+nm]=[(a,b,b-a+1) for a,b in rr]
    print(k,json.dumps({kk:str(v) for kk,v in res.items()},indent=0))
