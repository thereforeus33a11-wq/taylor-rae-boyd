import sys, numpy as np, cv2, time
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles')
import freckles14 as F
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix13/'
v=sys.argv[1]; box=[int(x) for x in sys.argv[2].split(',')]
view=F.load_view(v)
c=F.load_rgb(T+v+'/clothed_v13.png'); b=F.load_rgb(T+v+'/bare_v13.png')
t=time.time(); cc,cb,rc,rb=F.erase_view(view,c,b); print('erase s',time.time()-t, 'removed px bare',rb.sum(),'clothed',rc.sum())
x0,y0,x1,y1=box
def up(a,k=3): return cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_NEAREST)
ov=cb.copy(); ov[rb]=(ov[rb]*0.5+np.array([0,255,0])*0.5).astype(np.uint8)
row1=np.concatenate([b[y0:y1,x0:x1],cb[y0:y1,x0:x1],ov[y0:y1,x0:x1]],1)
row2=np.concatenate([c[y0:y1,x0:x1],cc[y0:y1,x0:x1],np.clip(128+3*(cb.astype(int)-b.astype(int)),0,255).astype(np.uint8)[y0:y1,x0:x1]],1)
F.save_rgb(up(np.concatenate([row1,row2],0),2),'work/erase_'+v+'.png')
np.save('work/clean_'+v+'_bare.npy',cb); np.save('work/clean_'+v+'_clothed.npy',cc)
