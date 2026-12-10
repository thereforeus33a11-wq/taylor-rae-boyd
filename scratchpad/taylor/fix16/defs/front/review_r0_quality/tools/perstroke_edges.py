import sys, json, numpy as np, cv2
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as dl
from PIL import Image
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
D=T+'/fix16/defs/front'
kind=sys.argv[1]
base=dl.load_rgb(f'{T}/fix14/front/{kind}_v14.png'); comp=dl.load_rgb(f'{D}/{kind}_v16defs.png')
ink=np.array(Image.open(f'{D}/out/front_{kind}_defs_ink.png'))
inkA=ink[...,3]/255.
fm=dl.figure_masks(base)
Lb=dl.luma(base.astype(float)); Lc=dl.luma(comp.astype(float))
Db=dl.darkness(Lb,9); Dc=dl.darkness(Lc,9)
new_zone=cv2.dilate((inkA>=0.25).astype(np.uint8),np.ones((3,3),np.uint8))>0
old_lines=cv2.dilate((Db>25).astype(np.uint8),np.ones((5,5),np.uint8))>0
stronger=cv2.dilate(((Dc-Db)>8).astype(np.uint8),np.ones((3,3),np.uint8))>0
new_reg=new_zone&(~old_lines|stronger)&(cv2.erode(fm['body'].astype(np.uint8),np.ones((5,5),np.uint8))>0)
m,pts,_=dl.measure_region(comp,new_reg,L=Lc,D=Dc,min_len=6)
j=json.load(open(f'{D}/{kind}_strokes.json'))
curves={}
for it in j['items']:
    if it['type']!='line': continue
    c=dl.curve_points(it,spacing=0.5)
    c=c[0] if isinstance(c,tuple) else c
    curves[it['name']]=np.asarray(c)[:, :2]
P=pts.astype(float)  # (y,x)? check
# pts likely (y,x) ints; detect
names=list(curves)
lab=[]
for p in P:
    best=None;bd=1e9
    for nm in names:
        c=curves[nm]
        d=np.min(np.hypot(c[:,0]-p[0],c[:,1]-p[1]))
        if d<bd: bd=d;best=nm
    lab.append(best if bd<4 else 'none')
lab=np.array(lab)
ok=m['ok']
bins=dl.EDGE_BINS
print('pts sample',P[:3],'n',len(P),'ok',ok.sum())
for nm in sorted(set(lab)):
    s=ok&(lab==nm)
    if s.sum()==0: continue
    ew=np.concatenate([m['ewl'][s],m['ewr'][s]])
    fw=m['fwhm'][s]
    line=f'{nm:16s} n{s.sum():4d} edge med {np.median(ew):.3f} p75 {np.percentile(ew,75):.3f} fwhm med {np.median(fw):.2f}'
    for b0,b1 in zip(bins[:-1],bins[1:]):
        sb=s&(m['fwhm']>=b0)&(m['fwhm']<b1)
        if sb.sum()>=3:
            e=np.concatenate([m['ewl'][sb],m['ewr'][sb]]); line+=f' | [{b0}-{b1}) n{sb.sum()} {np.median(e):.3f}'
    print(line)
print('--- thin bin (FWHM<1.4) left/right edge split, and depth')
for nm in ['oblique_L','oblique_R','rib_L_ext','rib_R_ext','hipV_L_base','hipV_R_base','collar_outer_L','ab_centre']:
    s=ok&(lab==nm)&(m['fwhm']<1.4)
    if s.sum()<3: continue
    ys=P[s][:,1]
    keys=[k for k in m.keys()]
    dl_=m.get('depthl',m.get('depth_l')); dr_=m.get('depthr',m.get('depth_r'))
    print(f"{nm:15s} n{s.sum()} ewl med {np.median(m['ewl'][s]):.3f} ewr med {np.median(m['ewr'][s]):.3f} y-range {ys.min():.0f}-{ys.max():.0f}", 'keys' if nm=='oblique_L' else '', keys if nm=='oblique_L' else '')
