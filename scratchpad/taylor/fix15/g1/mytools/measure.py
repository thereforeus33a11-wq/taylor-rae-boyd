# measure.py: compute landmark heights (head heights from the crown) in the ORIGINAL panels.
import json, math, numpy as np, sys
D=json.load(open(sys.argv[1]))
def v(p): return np.array(p,float)
def unit(a): return a/np.linalg.norm(a)
res={}
for k in ['A','B','C','D']:
    P=D[k]; r={}
    crown,chin=v(P['crown']),v(P['chin']); eR,eL=v(P['eyeR']),v(P['eyeL'])
    el=unit(eL-eR)                         # eye line direction (image left -> right)
    up=np.array([el[1],-el[0]])            # perpendicular, pointing up
    if up[1]>0: up=-up
    if k=='C':                             # eye line 33 deg, face midline 24 deg: use 28 deg
        a=math.radians(28); up=np.array([-math.sin(a),-math.cos(a)])
    H=float(np.dot(crown-chin,up)); r['H_px']=H
    r['head_tilt_deg']=round(math.degrees(math.atan2(up[0],-up[1])),1)
    eye=(eR+eL)/2
    r['eye']=float(np.dot(crown-eye,up))/H
    r['chin']=1.0
    if 'navel' in P:
        dd=unit(v(P['navel'])-v(P['vneck']))
    else:
        nl=unit(v(P['nipL'])-v(P['nipR'])); dd=np.array([-nl[1],nl[0]])
        if dd[1]<0: dd=-dd
    r['torso_tilt_deg']=round(math.degrees(math.atan2(-dd[0],dd[1])),1)
    def ht(p): return (H+float(np.dot(v(p)-chin,dd)))/H
    r['vneck']=ht(P['vneck'])
    r['nipR']=ht(P['nipR']); r['nipL']=ht(P['nipL']); r['nipple']=(r['nipR']+r['nipL'])/2
    for s in ['shoulderR','shoulderL']:
        if s in P: r[s]=ht(P[s])
    if 'navel' in P:
        nav=v(P['navel']); r['navel']=ht(P['navel'])
        dl=unit(v(P['crotch'])-nav)
        r['lower_tilt_deg']=round(math.degrees(math.atan2(-dl[0],dl[1])),1)
        r['button']=r['navel']+float(np.dot(v(P['button'])-nav,dl))/H
        r['crotch']=r['navel']+float(np.linalg.norm(v(P['crotch'])-nav))/H
        r['chin_to_navel']=r['navel']-1; r['navel_to_button']=r['button']-r['navel']
        r['button_to_crotch']=r['crotch']-r['button']; r['navel_to_crotch']=r['crotch']-r['navel']
    if 'knee' in P:
        r['knee_projected']=r['crotch']+float(np.linalg.norm(v(P['knee'])-v(P['crotch'])))/H
        r['shin_visible_min']=float(np.linalg.norm(v(P['shin_visible_to'])-v(P['knee'])))/H
    r['chin_to_nipple']=r['nipple']-1
    res[k]=r
T=D['T']; nb=np.linalg.norm(v(T['button'])-v(T['navel'])); bc=np.linalg.norm(v(T['crotch'])-v(T['button']))
res['T']={'navel_to_button_px':float(nb),'button_to_crotch_px':float(bc),'ratio_bc_over_nb':float(bc/nb)}
for k,r in res.items():
    print(k, {a:(round(b,3) if isinstance(b,float) else b) for a,b in r.items()})
json.dump(res,open(sys.argv[2],'w'),indent=1)
