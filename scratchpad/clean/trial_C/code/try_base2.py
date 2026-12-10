import sys, time, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/trial_C/code')
from c_base import *
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
D=S+'/clean/trial_C'
fin=cv2.imread(S+'/new_body/detail/mouth/final_E2_MB.png')[:,:,::-1].astype(np.float32)
x0,y0,x1,y1=860,240,1080,470
win=fin[y0:y1,x0:x1]
rows=[]
cub=cv2.resize(win,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
outs=[cub]
for gp,n,sg in [((30,60,8,16),3,2.4),((30,60,8,16),4,3.0),((40,80,10,20),4,2.4)]:
    b=base2x(win,gate_params=gp,n_iter=n,sig=sg); outs.append(b)
sheet=np.concatenate(outs,1)
cv2.imwrite(D+'/look/tryb2_c1.png',np.clip(sheet,0,255).astype(np.uint8)[:,:,::-1])
# 4x zoom on eye+nose
z=np.concatenate([cv2.resize(o[120:300,0:300],None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST) for o in outs],1)
cv2.imwrite(D+'/look/tryb2_c1_z4.png',np.clip(z,0,255).astype(np.uint8)[:,:,::-1])
