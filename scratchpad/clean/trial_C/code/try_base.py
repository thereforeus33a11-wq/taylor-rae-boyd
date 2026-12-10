import sys, time, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/trial_C/code')
from c_base import *
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
D=S+'/clean/trial_C'
fin=cv2.imread(S+'/new_body/detail/mouth/final_E2_MB.png')[:,:,::-1].astype(np.float32)
boxes={'c1_face':(860,240,1080,470),'c4_belt_navel_hem':(760,990,1140,1270)}
for k,(x0,y0,x1,y1) in boxes.items():
    win=fin[y0:y1,x0:x1]
    t=time.time(); b,g=base2x(win, return_gate=True); print(k, time.time()-t)
    cub=cv2.resize(win,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
    z=2
    sheet=np.concatenate([cub,b],1)
    sheet=cv2.resize(sheet,None,fx=z,fy=z,interpolation=cv2.INTER_NEAREST)
    cv2.imwrite(D+'/look/tryb_'+k+'.png',np.clip(sheet,0,255).astype(np.uint8)[:,:,::-1])
    cv2.imwrite(D+'/look/tryb_gate_'+k+'.png',(g*255).astype(np.uint8))
