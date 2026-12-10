"""thinbin.py - gate F measurement split per stroke region (which strokes put soft profiles in each bin)."""
import sys, os, json
import numpy as np, cv2
from PIL import Image
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
sys.path.insert(0, T+'/fix16/defs/tools')
import deflib as dl
kind=sys.argv[1]; out=sys.argv[2] if len(sys.argv)>2 else '../out'
base=dl.load_rgb(f'{T}/fix14/front/{kind}_v14.png'); comp=dl.load_rgb(f'{out}/front_{kind}_defs_composite.png')
ink=np.array(Image.open(f'{out}/front_{kind}_defs_ink.png').convert('RGBA')); inkA=ink[...,3]/255.
fm=dl.figure_masks(base)
prot=dl.protect_masks(base.shape,'front'); 
for p in [T+'/fix16/chest/measure/allowed_mask.png', T+'/fix16/defs/front/masks/protect_strand_L.png']: prot[p]=dl.load_mask(p,base.shape)
Lb,Lc=dl.luma(base.astype(float)),dl.luma(comp.astype(float)); Db,Dc=dl.darkness(Lb,9),dl.darkness(Lc,9)
new_zone=cv2.dilate((inkA>=0.25).astype(np.uint8),np.ones((3,3),np.uint8))>0
old=cv2.dilate((Db>25).astype(np.uint8),np.ones((5,5),np.uint8))>0
stronger=cv2.dilate(((Dc-Db)>8).astype(np.uint8),np.ones((3,3),np.uint8))>0
reg=new_zone&(~old|stronger)&(cv2.erode(fm['body'].astype(np.uint8),np.ones((5,5),np.uint8))>0)
for m in prot.values(): reg&=~m
m,pts,_=dl.measure_region(comp,reg,L=Lc,D=Dc,min_len=6)
ok=m['ok']; P=m['P'] if 'P' in m else None
keys=list(m.keys())
xy=m.get('xy', m.get('P'))
st=json.load(open(f'../{kind}_strokes.json'))['items']
boxes=[]
for it in st:
    if it.get('type')!='line': continue
    p=np.array(it['points']); boxes.append((it['name'],p[:,0].min()-4,p[:,1].min()-4,p[:,0].max()+4,p[:,1].max()+4))
def name_of(x,y):
    for n,x0,y0,x1,y1 in boxes:
        if x0<=x<=x1 and y0<=y<=y1: return n
    return '?'
fw=m['fwhm']; el=m['ewl']; er=m['ewr']
res={}
for i in np.nonzero(ok)[0]:
    x,y=xy[i]
    b=0 if fw[i]<1.4 else (1 if fw[i]<1.9 else (2 if fw[i]<2.6 else 3))
    res.setdefault((name_of(x,y),b),[]).extend([el[i],er[i]])
for (n,b),v in sorted(res.items(), key=lambda t:(t[0][1],t[0][0])):
    print(f'bin{b} {n:18s} n {len(v)//2:4d} median edge {np.median(v):.3f}')
