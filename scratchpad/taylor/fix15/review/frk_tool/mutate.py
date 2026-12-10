import sys, json, numpy as np
FR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles'
sys.path.insert(0, FR)
import freckles15 as F
v='back'
view=F.load_view(v)
c=F.load_rgb('in/back_clothed_clean.png'); b=F.load_rgb('in/back_bare_clean.png')
masks=F.view_masks15(c,b,view)
dd=F.density15(view,masks)
D0=F.dots_from_json(json.load(open('run1/back_dots.json')))
D0=F.as_dots(D0)
z=masks['zone']; dden=dd['d_den']; ps=dd['patch_share']; vis=F.freckle_visible(masks)
H,W=z.shape
template=D0[(D0[:,9]==0)][0].copy()
def mk(x,y):
    r=template.copy(); r[0]=x; r[1]=y; r[2]=2.2; r[5]=1; return r
def run(name,D):
    res=F.apply_view15(view,c,b,dots=D,masks=masks)
    st=F.stats15(view,res,detect=False)
    acc=F.acceptance15(view,res,st)
    bad=[(a['name'],a['value']) for a in acc if not a['ok']]
    print(name,': checks',len(acc),'failed',bad, flush=True)
    return res
run('baseline(dots-in)',D0)
rng=np.random.default_rng(1)
# M2: dense band along the shorts tan line on the lower buttock (patch area): add 80 dots at 4-9 px
cand=np.argwhere((z==F.Z_TAN)&vis&(dden>=4)&(dden<9)&(ps>0.9)&(masks['sil_dist']>30))
sel=cand[rng.choice(len(cand),80,replace=False)]
D2=np.concatenate([D0,np.array([mk(x+0.5,y+0.5) for y,x in sel])],0)
run('M2 +80 dots in a 4-9 px band along the shorts line (patch)',D2)
# M2b: remove all patch dots farther than 14 px from the line within 60 px band => band only near line
far=(D0[:,9]==0)
xi=np.clip(D0[:,0].astype(int),0,W-1); yi=np.clip(D0[:,1].astype(int),0,H-1)
inpatch=(ps[yi,xi]>0.9)&(dden[yi,xi]>14)&(dden[yi,xi]<40)
D2b=D0[~(far&inpatch)]
run('M2b remove patch dots 14-40 px from the line (leaves a dense line band)',D2b)
# M1: row of 8 dots parallel to the denim line on scatter skin (patch_share<0.1), 6 px apart at d=10
cand=np.argwhere((z==F.Z_TAN)&vis&(np.abs(dden-10)<0.5)&(ps<0.1)&(masks['sil_dist']>40))
y0,x0=cand[len(cand)//2]
# walk along the iso-line: pick nearest candidates in sequence
pts=[(x0,y0)]
used=set()
for k in range(7):
    px,py=pts[-1]
    d=np.hypot(cand[:,1]-px,cand[:,0]-py)
    ok=(d>5.5)&(d<7.5)
    if pts[:-1]:
        qx,qy=pts[-2]; ok&=np.hypot(cand[:,1]-qx,cand[:,0]-qy)>10
    if not ok.any(): break
    j=np.argmax(ok); pts.append((cand[j,1],cand[j,0]))
D1=np.concatenate([D0,np.array([mk(x+0.5,y+0.5) for x,y in pts])],0)
print('row pts',pts)
run('M1 +row of %d dots along the shorts line'%len(pts),D1)
# M4: empty strip: remove all freckles within 10 px of the clothed hem
occ=masks['occ_clothed']
from scipy import ndimage as ndi
docc=ndi.distance_transform_edt(~occ)
strip=(D0[:,9]==0)&(docc[yi,xi]<12)
print('dots within 12 px of a hem:',int(strip.sum()))
run('M4 remove all dots within 12 px of the clothed hems',D0[~strip])
