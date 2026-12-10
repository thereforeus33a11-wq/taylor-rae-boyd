import sys, time, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/trial_C/code')
from c_base import *
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
D=S+'/clean/trial_C'
fin=cv2.imread(S+'/new_body/detail/mouth/final_E2_MB.png')[:,:,::-1].astype(np.float32)
for name,(x0,y0,x1,y1),zb in [('c1',(860,240,1080,470),(120,300,0,300)),('c3',(130,1130,480,1460),(0,300,0,400)),('c4',(760,990,1140,1270),(0,300,200,600))]:
    win=fin[y0:y1,x0:x1]
    cub=cv2.resize(win,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
    outs=[cub]
    outs.append(base2x_v2(win,edge_gate=(45,70,6,12),broad_gate=(50,80,8,16),n_shock=0))
    outs.append(base2x_v2(win,edge_gate=(45,70,6,12),broad_gate=(50,80,8,16),n_shock=3,sig=2.0))
    a,b,c,d=zb
    z=np.concatenate([cv2.resize(o[a:b,c:d],None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST) for o in outs],1)
    cv2.imwrite(D+'/look/tryb4_%s_z4.png'%name,np.clip(z,0,255).astype(np.uint8)[:,:,::-1])
