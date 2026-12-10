# Quick density-map preview for a view json (no sampling): mean map per region + contour overlay image.
import sys, os, json
FR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles'
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back'
sys.path.insert(0,FR)
import freckles14 as F, numpy as np, cv2
vj,out=sys.argv[1],sys.argv[2]
areas=sys.argv[3].split(',') if len(sys.argv)>3 else None
view=F.load_view(vj)
cb=F.load_rgb(D+'/stages2/B_t06.png'); cc=F.load_rgb(D+'/stages2/C_t06.png')
H,W=cb.shape[:2]
cache=D+'/work/fr/masks_t06.npz'
if os.path.exists(cache):
    z=np.load(cache); M={k:z[k] for k in z.files}
else:
    M=F.view_masks(cc,cb,view,F.no_dot_polys(view)); np.savez_compressed(cache,**{k:v for k,v in M.items() if isinstance(v,np.ndarray)})
dens=np.zeros((H,W),np.float32)
for n,a in view['areas'].items():
    if areas and n not in areas: continue
    dens=np.maximum(dens,F.area_density(a,(H,W)))
vb=M['vis_bare']; tan=M['tan']; pale=tan<0.5
dst=F.edt(M['tan_step'])
def box(x0,y0,x1,y1):
    m=np.zeros((H,W),bool); m[y0:y1,x0:x1]=True; return m
for nm,(x0,y0,x1,y1) in dict(top_L=(600,940,826,1000),top_R=(830,940,1062,1000),top_L_in=(700,940,826,1000),top_R_in=(830,940,960,1000),
        uin_L=(740,1000,820,1100),uin_R=(836,1000,916,1100)).items():
    m=box(x0,y0,x1,y1)&vb
    print(f'  {nm:9s} map mean {dens[m].mean():6.2f}')
cres=pale&(dst<=12)&box(560,990,1100,1240)&M['vis_clothed']
print('  crescent(pale<=12px of step, clothed-visible) map mean %.1f'%dens[cres].mean())
for side,xr in (('L',(560,828)),('R',(829,1100))):
    sm=box(xr[0],900,xr[1],1260)&vb
    row=[]
    for a,b_ in ((-80,-55),(-55,-35),(-35,-15),(-15,0),(0,15),(15,40),(40,70),(70,100),(100,130),(130,170),(170,230),(230,400)):
        m=(sm&~pale&(dst>=-b_)&(dst<-a)) if a<0 else (sm&pale&(dst>=a)&(dst<b_))
        row.append(f'{a}..{b_}:{dens[m].mean():.0f}' if m.sum()>50 else f'{a}..{b_}:-')
    print(' ',side,' '.join(row))
# overlay
y0,y1,x0,x1=(900,1270,550,1110) if not (areas and areas[0].startswith('sh')) else (420,740,540,1120)
img=cb[y0:y1,x0:x1].astype(np.float32)
d=dens[y0:y1,x0:x1]
heat=np.clip(d/60,0,1)
col=np.stack([255*np.ones_like(heat),255*(1-heat),255*(1-heat)],-1)
o=img*(1-0.45*(heat[...,None]>0.02))+col*0.45*(heat[...,None]>0.02)
o=o.astype(np.uint8)
for lev,c in ((4,(0,160,0)),(10,(0,0,255)),(25,(255,0,255)),(50,(0,0,0))):
    m=(d>=lev).astype(np.uint8)
    cs,_=cv2.findContours(m,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(o,cs,-1,c,1)
st=M['tan_step'][y0:y1,x0:x1]
o[st]=(255,255,0)
o=cv2.resize(o,None,fx=1.5,fy=1.5,interpolation=cv2.INTER_NEAREST)
F.save_rgb(o,out)
