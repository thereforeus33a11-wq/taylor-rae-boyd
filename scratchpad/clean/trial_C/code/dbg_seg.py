import sys, json, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/trial_C/code')
from run_C import *
from c_metal import segment, rebuild
key=sys.argv[1]
fin = cv2.imread(S + '/new_body/detail/mouth/final_E2_MB.png')[:, :, ::-1].astype(np.float32)
bg_full, core_full = full_masks(fin)
x0, y0, x1, y1 = BOX[key]; wx0, wy0 = x0-PAD, y0-PAD
win = fin[wy0:y1+PAD, wx0:x1+PAD]; h,w=win.shape[:2]
ref = clamped_up(win, 2)
excl2 = cv2.resize((bg_full[wy0:y1+PAD, wx0:x1+PAD] | core_full[wy0:y1+PAD, wx0:x1+PAD]).astype(np.uint8), (w*2,h*2), interpolation=cv2.INTER_NEAREST) > 0
vis = ref.copy()
for it in CFG[key]['items']:
    it=dict(it,off=(wx0,wy0))
    a,c,z,info=rebuild(ref,ref,it,excl2)
    vis[a>0.5]=vis[a>0.5]*0.4+np.array([0,255,0])*0.6
    vis[z & (a<0.5)] = vis[z & (a<0.5)]*0.6+np.array([255,0,255])*0.4
    print(info)
vis=vis[(y0-wy0)*2:(y1-wy0)*2,(x0-wx0)*2:(x1-wx0)*2]
cv2.imwrite(D+'/look/dbgseg_'+key+'.png',cv2.resize(np.clip(vis,0,255).astype(np.uint8)[:,:,::-1],None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST))
