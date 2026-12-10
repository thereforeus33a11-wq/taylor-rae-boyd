import numpy as np, cv2
from PIL import Image
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/'
O='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/front/census/'
for name in ['clothed','bare']:
    rgb=np.array(Image.open(B+name+'_v14.png').convert('RGB'))
    lab=cv2.cvtColor(rgb,cv2.COLOR_RGB2LAB).astype(float)
    # high-pass of each channel (local deviation) amplified
    out=np.zeros_like(lab)
    for c in range(3):
        bl=cv2.GaussianBlur(lab[...,c],(0,0),9)
        hp=lab[...,c]-bl
        out[...,c]=hp
    # visualise chroma deviation: a,b high-pass x6 around mid grey, L hp x2
    vis=np.zeros_like(lab)
    vis[...,0]=np.clip(128+out[...,0]*1.5,0,255)
    vis[...,1]=np.clip(128+out[...,1]*6,0,255)
    vis[...,2]=np.clip(128+out[...,2]*6,0,255)
    v=cv2.cvtColor(vis.astype(np.uint8),cv2.COLOR_LAB2RGB)
    Image.fromarray(v).save(O+'hp_%s.png'%name)
    for i,(x0,y0,x1,y1) in enumerate([(440,430,1170,1250),(440,1150,1170,1900),(440,1850,1170,2440)]):
        Image.fromarray(v[y0:y1,x0:x1]).save(O+'hp_%s_part%d.png'%(name,i))
