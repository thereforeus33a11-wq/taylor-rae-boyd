# Measure the visible freckle field (1x detector, same as the tool) in a rendered bare/clothed pair vs the clean pair.
import sys, os, json
FR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles'
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back'
sys.path.insert(0,FR)
import freckles14 as F, numpy as np, cv2
tag=sys.argv[1]
ST=D+'/stages2'
cc=F.load_rgb(f'{ST}/C_t06.png'); cb=F.load_rgb(f'{ST}/B_t06.png')
if tag.endswith('.png'):
    rb=F.load_rgb(tag); rc=F.load_rgb(tag.replace('bare','clothed'))
else:
    rb=F.load_rgb(f'{D}/work/fr/{tag}_B.png'); rc=F.load_rgb(f'{D}/work/fr/{tag}_C.png')
view=F.load_view(D+'/fmaps/back.json')
M=F.view_masks(cc,cb,view,F.no_dot_polys(view))
vb,vc,tan=M['vis_bare'],M['vis_clothed'],M['tan']
H,W=vb.shape
def det(after,before,mask):
    a=F.detect_dots(after,mask,min_contrast=8,max_d=6); b=F.detect_dots(before,mask,min_contrast=8,max_d=6)
    if b:
        p0=np.array([[d['x'],d['y']] for d in b])
        a=[d for d in a if np.min(np.hypot(p0[:,0]-d['x'],p0[:,1]-d['y']))>2.0]
    return np.array([[d['x'],d['y']] for d in a]).reshape(-1,2)
roi=np.zeros((H,W),bool); roi[900:1260,560:1100]=True
xyB=det(rb,cb,vb&roi)
roiS=np.zeros((H,W),bool); roiS[430:730,550:1120]=True
xyBS=det(rb,cb,vb&roiS)
xyC=det(rc,cc,vc&roi)
def cnt(xy,mask):
    if mask.sum()<50: return float('nan'),0
    xi=xy[:,0].astype(int); yi=xy[:,1].astype(int)
    n=int(mask[yi,xi].sum()); return n/mask.sum()*2500,int(mask.sum())
def box(x0,y0,x1,y1):
    m=np.zeros((H,W),bool); m[y0:y1,x0:x1]=True; return m
print('bare dots in butt roi:',len(xyB),' clothed:',len(xyC))
for nm,(x0,y0,x1,y1) in dict(top_L=(600,940,826,1000),top_R=(830,940,1062,1000),
        top_L_in=(700,940,826,1000),top_R_in=(830,940,960,1000),top_L_out=(600,940,700,1000),top_R_out=(960,940,1062,1000),
        rev_top=(680,938,980,1005),uin_L=(740,1000,820,1100),uin_R=(836,1000,916,1100)).items():
    m=box(x0,y0,x1,y1)&vb
    print(f'  {nm:10s} {cnt(xyB,m)[0]:6.2f} per50 (area {m.sum()})')
# distance from tan step: signed (+ above = pale)
step=M['tan_step']; dst=F.edt(step)
pale=tan<0.5
for side,xr in (('L',(560,828)),('R',(829,1100))):
    sm=box(xr[0],900,xr[1],1260)&vb
    row=[]
    for a,b_ in ((-80,-55),(-55,-35),(-35,-15),(-15,0),(0,15),(15,40),(40,70),(70,100),(100,130),(130,170),(170,230),(230,400)):
        if a<0: m=sm&~pale&(dst>=-b_)&(dst<-a)
        else: m=sm&pale&(dst>=a)&(dst<b_)
        v,n=cnt(xyB,m); row.append(f'{a}..{b_}:{v:.1f}')
    print(' ',side,' '.join(row))
# grid 50x50 visible density (bare)
print('bare 50x50 grid (rows y, cols x from 575 step 50):')
for y0 in range(925,1260,40):
    s=f'  y{y0:4d} '
    for x0 in range(575,1090,40):
        m=box(x0,y0,x0+40,y0+40)&vb
        v,n=cnt(xyB,m) if (box(x0,y0,x0+40,y0+40)&vb).sum()>600 else (float('nan'),0)
        s+=(f'{v:5.1f}' if v==v else '   . ')
    print(s)
# shoulders: covered (pale) vs exposed (tan) skin
for nm,(x0,y0,x1,y1) in dict(shL=(585,440,700,722),shR=(975,440,1090,722)).items():
    m=box(x0,y0,x1,y1)&vb
    a=m&pale; b_=m&~pale&(np.arange(H)[:,None]>560)
    print(f'  {nm} covered {cnt(xyBS,a)[0]:.2f} exposed {cnt(xyBS,b_)[0]:.2f}')
np.save(f'{D}/work/fr/{os.path.basename(tag)}_xyB.npy',xyB)
