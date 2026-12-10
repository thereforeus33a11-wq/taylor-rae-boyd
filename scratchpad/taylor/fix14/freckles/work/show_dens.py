import sys, numpy as np, cv2
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles')
import freckles14 as F
W='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles/work/'
v=sys.argv[1]; box=[int(t) for t in sys.argv[2].split(',')]; k=float(sys.argv[3]) if len(sys.argv)>3 else 1.5
view=F.load_view(v)
img=np.load(W+'clean_'+v+'_bare.npy') if len(sys.argv)<5 else np.load(sys.argv[4])
H,Wd=img.shape[:2]
tot=np.zeros((H,Wd),np.float32)
for name,a in view['areas'].items():
    tot+=F.area_density(a,(H,Wd))
x0,y0,x1,y1=box
sub=img[y0:y1,x0:x1].astype(np.float32)
d=tot[y0:y1,x0:x1]
VM=float(__import__("os").environ.get("VMAX","45")); col=cv2.applyColorMap(np.clip(d/VM*255,0,255).astype(np.uint8),cv2.COLORMAP_JET)[...,::-1].astype(np.float32)
ov=np.where((d>0.2)[...,None],sub*0.45+col*0.55,sub)
# iso lines every 5
for lev in ([1,2,3,4,6,8,10,12] if VM<20 else range(5,50,5)):
    m=(d>=lev).astype(np.uint8); cnts,_=cv2.findContours(m,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(ov,cnts,-1,(255,255,255) if lev in (2,6,10,20,30,40) else (40,40,40),1)
for name,a in view['areas'].items():
    for key,c in [('tan_line',(255,0,255)),('hem',(0,0,255)),('fold',(0,255,0)),('cleft',(255,255,0))]:
        if a.get(key):
            p=np.array(a[key],np.float32)-[x0,y0]; cv2.polylines(ov,[p.astype(np.int32)],False,c,1)
ov=cv2.resize(ov,None,fx=k,fy=k,interpolation=cv2.INTER_NEAREST)
F.save_rgb(ov,W+'dens_'+v+'.png')
print('max',tot.max())
