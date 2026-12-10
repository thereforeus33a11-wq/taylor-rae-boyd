import json
D=json.load(open('landmarks.json'))
LM=['crown','eye','chin','shoulder','nipple','hem','navel','waistband','button','crotch','knee','ankle','sole']
def h(d,k): return d['sole']-d[k] if k in d else None
def HH(d): return d['chin']-d['crown']
a,f,s=D['af7'],D['fb'],D['spec']
print('HH af7',HH(a),'fb',HH(f),'spec',HH(s),'2ce',HH(D['2ce']))
print('total crown-sole af7',h(a,'crown'),'fb',h(f,'crown'),'spec',h(s,'crown'),'2ce',h(D['2ce'],'crown'))
sc=h(f,'crown')/h(a,'crown'); se=h(f,'eye')/h(a,'eye')
print('scale sole+crown',round(sc,4),'sole+eye',round(se,4))
rows=[]
hdr=f"{'lm':10s} {'af7 y':>6s} {'af7 h':>6s} {'af7 HHc':>7s} | {'fb y':>6s} {'fb h':>6s} {'fb HHc':>6s} | {'dy fb-af7':>9s} | {'A:af7 h':>7s} {'fb-A':>5s} | {'E:af7 h':>7s} {'fb-E':>5s} | {'spec h':>6s} {'fb-spec':>7s} {'spec HHc':>8s}"
print(hdr)
out={}
for k in LM:
    ay=a.get(k); fy=f.get(k); sy=s.get(k)
    ah=h(a,k) if ay is not None else None; fh=h(f,k) if fy is not None else None; sh=h(s,k) if sy is not None else None
    aH=(ay-a['crown'])/HH(a) if ay is not None else None
    fH=(fy-f['crown'])/HH(f) if fy is not None else None
    sH=(sy-s['crown'])/HH(s) if sy is not None else None
    A=ah*sc if ah is not None else None; E=ah*se if ah is not None else None
    def fm(v,w=6,p=0): return f"{v:{w}.{p}f}" if v is not None else ' '*(w-1)+'-'
    print(f"{k:10s} {fm(ay)} {fm(ah)} {fm(aH,7,2)} | {fm(fy)} {fm(fh)} {fm(fH,6,2)} | {fm(fy-ay if (fy is not None and ay is not None) else None,9)} | {fm(A,7)} {fm(fh-A if (fh is not None and A is not None) else None,5)} | {fm(E,7)} {fm(fh-E if (fh is not None and E is not None) else None,5)} | {fm(sh)} {fm(fh-sh if (fh is not None and sh is not None) else None,7)} {fm(sH,8,2)}")
    out[k]=dict(af7_y=ay,af7_h=ah,af7_HH=aH,fb_y=fy,fb_h=fh,fb_HH=fH,regA_af7_h=A,regE_af7_h=E,spec_h=sh,spec_HH=sH)
json.dump(dict(scale_sole_crown=sc,scale_sole_eye=se,rows=out),open('registration.json','w'),indent=1)
# spec vs af7 (crown-anchored, scale 1.022)
k2=HH(s)/HH(a); print('spec/af7 HH scale',round(k2,4))
for k in LM:
    if k in a and k in s and k!='sole':
        print(f"  {k:10s} spec y {s[k]}  af7 mapped {s['crown']+(a[k]-a['crown'])*k2:7.1f}")
print('  spec sole 2382 = malleolus 2267 + 115 (0.36 HH); af7 toes map to', round(s['crown']+(a['sole']-a['crown'])*k2,1))
# segments
segs=[('crown','chin'),('chin','nipple'),('chin','navel'),('navel','crotch'),('crotch','knee'),('knee','ankle'),('ankle','sole'),('crown','crotch'),('crotch','sole')]
print('segments px (HH own):')
for p,q in segs:
    r=[]
    for nm,d in [('af7',a),('fb',f),('spec',s),('2ce',D['2ce'])]:
        if p in d and q in d: r.append(f"{nm} {d[q]-d[p]:5d} ({(d[q]-d[p])/HH(d):.2f})" if isinstance(d[q]-d[p],int) else f"{nm} {d[q]-d[p]:5.0f} ({(d[q]-d[p])/HH(d):.2f})")
    print(f"  {p}->{q}: "+' | '.join(r))
