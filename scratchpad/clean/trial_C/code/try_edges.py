import sys, time, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/trial_C/code')
from c_base import *; from c_edges import *
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
D=S+'/clean/trial_C'
fin=cv2.imread(S+'/new_body/detail/mouth/final_E2_MB.png')[:,:,::-1].astype(np.float32)
for name,(x0,y0,x1,y1),zb,r in [('c1',(860,240,1080,470),(120,300,0,300),4),('c3',(130,1130,480,1460),(0,300,0,400),5),('c4',(760,990,1140,1270),(0,300,200,600),7)]:
    win=fin[y0:y1,x0:x1]; h,w=win.shape[:2]
    cub=cv2.resize(win,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
    b=base2x_v2(win,edge_gate=(45,70,6,12),n_shock=0)
    thin=cv2.resize(thin_map(lum(win)).astype(np.float32),(w*2,h*2),interpolation=cv2.INTER_LINEAR)
    t=time.time(); e,g=rerender_edges(b,clamped_up(win,2),1-thin,r); print(name,time.time()-t)
    outs=[cub,b,e]
    a,bb,c,d=zb
    z=np.concatenate([cv2.resize(o[a:bb,c:d],None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST) for o in outs],1)
    cv2.imwrite(D+'/look/trye_%s_z4.png'%name,np.clip(z,0,255).astype(np.uint8)[:,:,::-1])
    cv2.imwrite(D+'/look/trye_%s_full.png'%name,np.clip(np.concatenate(outs,1),0,255).astype(np.uint8)[:,:,::-1])
    cv2.imwrite(D+'/look/trye_%s_gate.png'%name,(g*255).astype(np.uint8))
